import requests
import json
import base64
from datetime import datetime
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MpesaClient:
    """Real M-Pesa API Client for STK Push"""
    
    def __init__(self):
        self.consumer_key = settings.MPESA_CONSUMER_KEY
        self.consumer_secret = settings.MPESA_CONSUMER_SECRET
        self.shortcode = settings.MPESA_SHORTCODE
        self.passkey = settings.MPESA_PASSKEY
        self.callback_url = settings.MPESA_CALLBACK_URL
        
        if settings.MPESA_ENVIRONMENT == 'sandbox':
            self.base_url = 'https://sandbox.safaricom.co.ke'
            print("💰 M-Pesa SANDBOX mode - Testing only")
        else:
            self.base_url = 'https://api.safaricom.co.ke'
            print("💰 M-Pesa PRODUCTION mode - Real payments")
    
    def get_access_token(self):
        """Get OAuth access token"""
        url = f"{self.base_url}/oauth/v1/generate?grant_type=client_credentials"
        
        # Encode credentials
        auth_string = f"{self.consumer_key}:{self.consumer_secret}"
        auth_bytes = auth_string.encode('ascii')
        auth_base64 = base64.b64encode(auth_bytes).decode('ascii')
        
        headers = {
            'Authorization': f'Basic {auth_base64}',
            'Content-Type': 'application/json'
        }
        
        try:
            print(f"🔄 Getting access token...")
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                token = result.get('access_token')
                print(f"✅ Access token obtained successfully")
                return token
            else:
                print(f"❌ Error {response.status_code}: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return None
    
    def stk_push(self, phone_number, amount, account_reference, transaction_desc):
        """Initiate STK Push to customer's phone"""
        access_token = self.get_access_token()
        if not access_token:
            return {'ResponseCode': '1', 'ResponseDescription': 'Failed to get access token'}
        
        # Format phone number (remove 0 or +254)
        phone_number = self.format_phone_number(phone_number)
        
        # Generate timestamp
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        
        # Generate password
        password_str = f"{self.shortcode}{self.passkey}{timestamp}"
        password = base64.b64encode(password_str.encode()).decode()
        
        url = f"{self.base_url}/mpesa/stkpush/v1/processrequest"
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'BusinessShortCode': int(self.shortcode),
            'Password': password,
            'Timestamp': timestamp,
            'TransactionType': 'CustomerPayBillOnline',
            'Amount': int(amount),
            'PartyA': int(phone_number),
            'PartyB': int(self.shortcode),
            'PhoneNumber': int(phone_number),
            'CallBackURL': self.callback_url,
            'AccountReference': account_reference[:12],
            'TransactionDesc': transaction_desc[:13]
        }
        
        print(f"\n📱 Sending STK Push:")
        print(f"   Phone: {phone_number}")
        print(f"   Amount: KES {amount}")
        print(f"   Reference: {account_reference}")
        print(f"   Description: {transaction_desc}")
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            result = response.json()
            
            if result.get('ResponseCode') == '0':
                print(f"✅ STK Push sent successfully!")
                print(f"   CheckoutRequestID: {result.get('CheckoutRequestID')}")
                print(f"   CustomerMessage: {result.get('CustomerMessage')}")
            else:
                print(f"❌ STK Push failed: {result.get('ResponseDescription')}")
            
            return result
        except Exception as e:
            print(f"❌ Error: {e}")
            return {'ResponseCode': '1', 'ResponseDescription': str(e)}
    
    def query_status(self, checkout_request_id):
        """Query STK Push transaction status"""
        access_token = self.get_access_token()
        if not access_token:
            return {'ResultCode': '1', 'ResultDesc': 'Failed to get access token'}
        
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        password_str = f"{self.shortcode}{self.passkey}{timestamp}"
        password = base64.b64encode(password_str.encode()).decode()
        
        url = f"{self.base_url}/mpesa/stkpushquery/v1/query"
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'BusinessShortCode': int(self.shortcode),
            'Password': password,
            'Timestamp': timestamp,
            'CheckoutRequestID': checkout_request_id
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            return response.json()
        except Exception as e:
            print(f"❌ Query error: {e}")
            return {'ResultCode': '1', 'ResultDesc': str(e)}
    
    def format_phone_number(self, phone):
        """Format phone to 254XXXXXXXXX"""
        # Remove any non-digit characters
        phone = ''.join(filter(str.isdigit, phone))
        
        # Remove leading 0 or 254 if present, then add 254
        if phone.startswith('0'):
            phone = '254' + phone[1:]
        elif phone.startswith('254'):
            phone = phone
        else:
            phone = '254' + phone
        
        return phone