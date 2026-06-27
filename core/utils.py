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
    print(token_data)
    return token_data.get("access_token")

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