# Django PayPal Payment Gateway Integration

This tutorial will teach you how to integrate paypal payment into a django application

### Tutorial video
[![Django Paypal Payment Gateway Integration](https://markdown-videos-api.jorgenkh.no/url?url=https://youtu.be/Sb8doOIMc70)](https://youtu.be/Sb8doOIMc70)

### Base Project Demo

- Show a demo of the base project

### 1. Confirgure Environment Variables in settings

- Install decouple to setup environment variables:
    ```shell
    pip install python-decouple
    ```

- import at top of `settings.py` file:
    ```python
    from decouple import config
    ```

- Create a ```.env``` file in your peoject's root directory and type the following:
    ```env
    PAYPAL_CLIENT_ID=
    PAYPAL_CLIENT_SECRET=
    ```

- Create a new variable to store client id and secret in `settings.py` file:
    ```python
    PAYPAL_CLIENT_ID = config('PAYPAL_CLIENT_ID')
    PAYPAL_CLIENT_SECRET = config('PAYPAL_CLIENT_SECRET')
    ```

- We will get the values for the client id and secret in `step 4`

### 2. Creating Sandbox Accounts
- What is a sandbox account?
- We need to create 2 sandbox accounts. One business account and one personal account. These will help us test our integration

- Visit `https://developer.paypal.com/dashboard/`

- Click `Testing Tools > Sandbox Accounts`

- Create Personal account:
    - Click the `Create account`buttn
    - Select `Personal` as account type
    - Leave `Country/Region` as default `United States of America`
    - Click create

- Create Business account:
    - Click the `Create account`buttn
    - Select `Business` as account type
    - Leave `Country/Region` as default `United States of America`
    - Click create

### 3. Log into the sandbox business account

- Click the business account to open it
- Scroll to `Login Info` and observe the given credentials
- Copy the `Sandbox URL` and open it in a different browser
- Login with the email and password provided in developer dashboard

### 4. Create an App in Business Account

- What is an app?
- In developer dashboard, in opened business, scroll down to `REST API apps`
- Click `Create App`
- Provide a name for your app and click `Create App`
- Copy the `client ID` and `Secret` and paste in your `.env` file:
    
    ```env
    PAYPAL_CLIENT_ID=AeYr3v9MPO-Hy96kmOoP18CYPV1ztt4KOt3FwB.....
    PAYPAL_CLIENT_SECRET=EFSsLld-I3ml1c-7fphbk7nV-MWCVTfmO2eMS6.....
    ```

### 5. Open Documentation

- `https://developer.paypal.com/sdk/js/reference/`

### 6. Add PayPal's SDK
- Add the Javascript sdk and button container div to render out PayPal checkout buttons to your checkout page:
    
    - Paste at top of page:
        ```html
        <script src="https://www.paypal.com/sdk/js?client-id={{paypal_client_id}}&currency=USD"></script>

        ```

    - Paste below sdk:
        ```html
        <div id="paypal-button-container"></div>
        ```

- Pass the `paypal_client_id` into context of checkout view:

    - Import setings in views
        ```python
        from django.conf import settings
        ```

    - Add the client id to context:
        ```python
        context = {
            ...
            'paypal_client_id': settings.PAYPAL_CLIENT_ID
        }
        ```

### 7. Initialise PayPal Button

- Add this to the bottom of your checkout page:

    ```html
    <script>
        paypal.Buttons({
            style: {
                shape: "rect",
                layout: "horizontal",
                color: "gold",
                label: "paypal",
            },

        }).render('#paypal-button-container');
    </script>
    ```

- Refresh the web page and observe the buttons

- You can change button syles by checking documentation here:
    - `http://developer.paypal.com/sdk/js/reference/#style`


### 8. The createorder callback function

- In the PayPal JavaScript SDK, createOrder is a built-in callback function (acting as an event listener) that triggers automatically when a buyer clicks the PayPal checkout button. Its primary job is to initialize the transaction details and return a valid PayPal Order ID

- Add the following:

    ```html
    <script>
        function getCookie(name) {
            let cookieValue = null;
            if (document.cookie && document.cookie !== '') {
                const cookies = document.cookie.split(';');
                for (let cookie of cookies) {
                    cookie = cookie.trim();
                    if (cookie.startsWith(name + '=')) {
                        cookieValue = decodeURIComponent(
                            cookie.substring(name.length + 1)
                        );
                        break;
                    }
                }
            }
            return cookieValue;
        }

        paypal.Buttons({
            style: {
                shape: "rect",
                layout: "horizontal",
                color: "gold",
                label: "paypal",
            },

            async createOrder() {
                const response = await fetch("backend-endpoint-here/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": getCookie("csrftoken")
                    },
                    body: JSON.stringify({
                        cart_id: '{{cart.id}}',
                    })
                });

                const order = await response.json();
                console.log(`order id: ${order.id}`)
                
                return order.id;
            },

        }).render('#paypal-button-container');
    </script>
    ```

### 9. Order Creation Endpoint

- Add these to your `settings.py` file:
    ```python
    PAYPAL_CHECKOUT_URL = 'https://api-m.sandbox.paypal.com/v2/checkout/orders'
    PAYPAL_ACCESS_TOKEN_ENDPOINT = 'https://api-m.sandbox.paypal.com/v1/oauth2/token'
    ```

- Next, we need to write an  order creation/checkout view

- Create the view:
    ```python
    import json 
        
    @login_required
    def create_paypal_order(request):
        
        data = json.loads(request.body)
    
        cart_id = data.get('cart_id')
        cart = Cart.objects.get(id=cart_id)
    ```

- Create utility functions to handle order creation:

    - Create a `utils.py` file in your app
    - Add function to request access token:
        ```python
        import requests
        from django.conf import settings

        def get_paypal_access_token():
            url = settings.PAYPAL_ACCESS_TOKEN_ENDPOINT

            response = requests.post(
                url,
                auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
                data={"grant_type": "client_credentials"}
            )

            token_data = response.json()
            return token_data.get("access_token")
        ```
    - Add function to create new order:
        ```python
        def create_order(cart_id, reference_id, amount):
            url = settings.PAYPAL_CHECKOUT_URL

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {get_paypal_access_token()}",
            }

            payload = {
                "purchase_units": [
                    {
                        "amount": {
                            "currency_code": "USD",
                            "value": amount
                        },
                        "reference_id": reference_id,
                        "custom_id": cart_id
                    }
                ],
                "intent": "CAPTURE"
            }
            
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30
            )

            response.raise_for_status()
            return response.json()
        ```
    - Call `create_order` function in views:
        ```python
        import uuid
        from .utils import create_order
        from django.http import JsonResponse

        @login_required
        def create_paypal_order(request):

            data = json.loads(request.body)
            
            cart_id = data.get('cart_id')
            cart = Cart.objects.get(id=cart_id)
            
            reference_id = str(uuid.uuid4())

            order = create_order(
                cart_id = cart_id, 
                amount = str(cart.checkout_price),
                reference_id = reference_id
            )

            print(order)

            order_id = order.get('id')
            
            return JsonResponse({
                'id': order_id
            })

        ```

    - Map view to url in `urls.py` file:
        ```python
        path('checkout/order/', views.create_paypal_order, name='create_paypal_order'),
        ```

    - Update fetch endpoint url in checkout page:
        - Replace: `backend-endpoint-here/` with `{% url 'create_paypal_order' %}`
        
    - Test the code by clicking the checkout button
    - Observe the popup that shows, prevent this by adding the following in `settings.py`
        ```python
        SECURE_CROSS_ORIGIN_OPENER_POLICY = 'same-origin-allow-popups'
        ```

### 10. The onApprove callback function

- The onApprove function in the PayPal JavaScript SDK is a critical callback event handler that executes automatically after a buyer authorizes a transaction using their PayPal account.

- Its primary job is to intercept the successful client-side approval and initiate the final step of the transaction which is capturing the funds.

- Add the following:

    ```html
    <script>
        async onApprove(data) {
            // Capture the funds from the transaction.
            const response = await fetch("my-backend-endpoint/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCookie("csrftoken")
            },
            body: JSON.stringify({
                order_id: data.orderID
            })
            })

            const data = await response.json();
            if (data.success) {
                window.location.href = data.redirect_url;
            } else {
                alert(data.message)
            }
        }
    </script>
    ```

### 11. Order Capture Endpoint

- Create the view:
    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')
    ```

- Create utility function to handle order capture:
    - In `utils.py`, add the following:
        ```python
        def capture_order(order_id):
            url = f"{settings.PAYPAL_CHECKOUT_URL}/{order_id}/capture"

            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {get_paypal_access_token()}",
                "Prefer": "return=minimal",
            }

            response = requests.post(
                url,
                headers=headers,
                timeout=30
            )

            response.raise_for_status()
            return response.json()
                ```

- Call `capture_order` function in view:

    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )

    ```

- Extract data from response:

    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )
        
        order_status = result.get('status')
        order_id = result.get("id")
        
        capture = result["purchase_units"][0]["payments"]["captures"][0]
        capture_status = capture.get("status")
    ```

- If order is completed successfully, retrieve cart id:
    ```python
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )
        
        order_status = result.get('status')
        order_id = result.get("id")
        
        capture = result["purchase_units"][0]["payments"]["captures"][0]
        capture_status = capture.get("status")
        
        if order_status == "COMPLETED" and capture_status == "COMPLETED":

            cart_id = capture.get("custom_id")
            cart = Cart.objects.get(id=cart_id)
    ```

- Create new payment entry:
    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )
        
        order_status = result.get('status')
        order_id = result.get("id")
        
        capture = result["purchase_units"][0]["payments"]["captures"][0]
        capture_status = capture.get("status")
        
        if order_status == "COMPLETED" and capture_status == "COMPLETED":

            cart_id = capture.get("custom_id")
            cart = Cart.objects.get(id=cart_id)

            payment = Payment.objects.create(
                user = request.user,
                payment_id = order_id,
                amount = cart.checkout_price
            )

            payment.products.set(cart.products.all())
            payment.save()

            # Email user and perform processing 
    ```

- Empty cart and return successful payment url:
    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )
        
        order_status = result.get('status')
        order_id = result.get("id")
        
        capture = result["purchase_units"][0]["payments"]["captures"][0]
        capture_status = capture.get("status")
        
        if order_status == "COMPLETED" and capture_status == "COMPLETED":

            cart_id = capture.get("custom_id")
            cart = Cart.objects.get(id=cart_id)

            payment = Payment.objects.create(
                user = request.user,
                payment_id = order_id,
                amount = cart.checkout_price
            )

            payment.products.set(cart.products.all())
            payment.save()

            # Email user and perform processing 

            # empty cart
            cart.products.clear()
            cart.checkout_price = 0
            cart.save()

            return JsonResponse({
                "success": True,
                "redirect_url": reverse("payment_success", kwargs={"payment_id": order_id}),
            })
    ```

- If payment is not successful, return an error message:

    ```python
    @login_required
    def capture_paypal_order(request):

        data = json.loads(request.body)
        order_id = data.get('order_id')

        result = capture_order(
            order_id=order_id
        )
        
        order_status = result.get('status')
        order_id = result.get("id")
        
        capture = result["purchase_units"][0]["payments"]["captures"][0]
        capture_status = capture.get("status")
        
        if order_status == "COMPLETED" and capture_status == "COMPLETED":

            cart_id = capture.get("custom_id")
            cart = Cart.objects.get(id=cart_id)

            payment = Payment.objects.create(
                user = request.user,
                payment_id = order_id,
                amount = cart.checkout_price
            )

            payment.products.set(cart.products.all())
            payment.save()

            # Email user and perform processing 

            # empty cart
            cart.products.clear()
            cart.checkout_price = 0
            cart.save()

            return JsonResponse({
                "success": True,
                "redirect_url": reverse("payment_success", kwargs={"payment_id": order_id}),
            })
        
        print(result)

        return JsonResponse({
            "success": False,
            "message": "An error occured!"
        })
    ```

- Map `capture_paypal_order` view to url:
    ```python
    path('checkout/order/capture/', views.capture_paypal_order, name='capture_paypal_order'),
    ```

- Update fetch endpoint url in checkout page:
    - Replace: `backend-endpoint-here/` with `{% url 'capture_paypal_order' %}`
        

- In a different browser:
    - Test your checkout functionality using the personal account you created in step 2

### 12. Webhook documentation

- `https://developer.paypal.com/api/rest/webhooks/`

### 13. Official docs:
- `https://developer.paypal.com/sdk/js/reference/`
- `https://developer.paypal.com/studio/checkout/standard/integrate`