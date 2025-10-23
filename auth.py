# Obtaining the token for APIs

import requests # to make HTTP requests
from dotenv import load_dotenv # Load environment variables
import os # to access environment variables

load_dotenv()  # Load environment variables from .env file


# Read configuration from environment variables
USERNAME_MAIL = os.getenv("USERNAME_MAIL")
PASSWORD = os.getenv("PASSWORD")
TENANT_CODE = os.getenv("TENANT_CODE")
LOGIN_URL = os.getenv("DEALER_LOGIN_URL")

# Debug print to verify environment variables are loaded correctly
print("DEBUG ENV:", USERNAME_MAIL, PASSWORD, TENANT_CODE, LOGIN_URL)


def get_token():
    """
    Login to Finekra API and obtain an authentication token.
    Returns the token as a string if successful, otherwise None.
    """
    payload = { # The thing we send to the API as body. Body in the request
        "email": USERNAME_MAIL,
        "password": PASSWORD,
        "tenantCode": TENANT_CODE,
        "screenOption": 0
    }
    
    headers = {
    "Content-Type": "application/json",
    "Accept": "*/*",  
    "User-Agent": "PostmanRuntime/7.37.0",
    "Cache-Control": "no-cache"
    }


    try:
        response = requests.post(LOGIN_URL, json=payload, headers=headers)

        print("[DEBUG] Status:", response.status_code) # Debug print for status code
        print("[DEBUG] Response:", response.text[:500])  # Print first 500 chars of response

        response.raise_for_status()  # Raise an error for bad status codes

        data = response.json() # Parse the JSON response

        if data.get("success") and "token" in data["data"]:
            token = data["data"]["token"]
            expiration = data["data"]["expiration"]
            print(f"[TOKEN ALINDI] Geçerlilik: {expiration}") 
            return token
        else:
            print("[TOKEN ALINAMADI] Yanıt beklenen formatta değil.")
            print("Cevap:", data)
            return None

    except requests.exceptions.RequestException as e: # Catch any request-related errors
        print("[HATA] Finekra API'ye bağlanırken hata oluştu:", e)
        return None

# Run the function if this file is executed directly
if __name__ == "__main__":
    token_print = get_token()
    if token_print:
        print("Alınan Token:", token_print) 