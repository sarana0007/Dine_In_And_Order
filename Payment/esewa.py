"""
eSewa Payment Gateway Integration
Handles all eSewa payment processing, verification, and callbacks
Official docs: https://developer.esewa.com.np/pages/Epay-V2
"""

import os
import hmac
import hashlib
import base64
import json
import logging
import requests
from decimal import Decimal
from django.conf import settings
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ESewaPaymentHandler:
    """
    eSewa Payment Gateway Handler — ePay V2
    Gateway:  https://rc-epay.esewa.com.np/api/epay/main/v2/form  (test)
    Verify:   https://uat.esewa.com.np/api/epay/transaction/status/ (test)
    """

    MERCHANT_CODE   = os.getenv('ESEWA_MERCHANT_CODE', 'EPAYTEST')
    MERCHANT_SECRET = os.getenv('ESEWA_MERCHANT_SECRET', '8gBm/:&EnhH.1/q')

    # Updated URLs — uat.esewa.com.np/epay/main is retired
    PAYMENT_GATEWAY_URL = 'https://rc-epay.esewa.com.np/api/epay/main/v2/form'
    VERIFY_URL = 'https://rc-epay.esewa.com.np/api/epay/transaction/status/'

    @staticmethod
    def generate_signature(total_amount, transaction_uuid, product_code):
        """
        Generate HMAC-SHA256 Base64 signature.
        Formula: HMAC_SHA256(
            "total_amount=X,transaction_uuid=Y,product_code=Z",
            secret_key
        ) → Base64
        """
        message = (
            f"total_amount={total_amount},"
            f"transaction_uuid={transaction_uuid},"
            f"product_code={product_code}"
        )
        secret = ESewaPaymentHandler.MERCHANT_SECRET.encode('utf-8')
        sig = hmac.new(secret, message.encode('utf-8'), hashlib.sha256).digest()
        return base64.b64encode(sig).decode('utf-8')

    @staticmethod
    def initiate_payment(order_id, amount, transaction_uuid, success_url, failure_url):
        """
        Prepare payment form data for eSewa ePay V2 gateway.
        """
        try:
            product_code = ESewaPaymentHandler.MERCHANT_CODE
            total_amount = float(amount)

            signature = ESewaPaymentHandler.generate_signature(
                total_amount=total_amount,
                transaction_uuid=transaction_uuid,
                product_code=product_code,
            )

            payment_data = {
                'amount':                   str(total_amount),
                'tax_amount':               '0',
                'total_amount':             str(total_amount),
                'transaction_uuid':         transaction_uuid,
                'product_code':             product_code,
                'product_service_charge':   '0',
                'product_delivery_charge':  '0',
                'success_url':              success_url,
                'failure_url':              failure_url,
                'signed_field_names':       'total_amount,transaction_uuid,product_code',
                'signature':                signature,
            }

            logger.info(
                f"eSewa payment initiated — Order: {order_id}, "
                f"Amount: {amount}, UUID: {transaction_uuid}"
            )

            return {
                'success':          True,
                'payment_data':     payment_data,
                'gateway_url':      ESewaPaymentHandler.PAYMENT_GATEWAY_URL,
                'transaction_uuid': transaction_uuid,
            }

        except Exception as e:
            logger.error(f"Error initiating eSewa payment: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}

    @staticmethod
    def verify_payment(transaction_uuid, amount):
        """
        Verify payment status via eSewa transaction status API.
        GET /api/epay/transaction/status/?product_code=X&total_amount=Y&transaction_uuid=Z
        """
        try:
            params = {
                'product_code':     ESewaPaymentHandler.MERCHANT_CODE,
                'total_amount':     float(amount),
                'transaction_uuid': transaction_uuid,
            }

            response = requests.get(
                ESewaPaymentHandler.VERIFY_URL,
                params=params,
                timeout=15,
            )
            response.raise_for_status()
            data = response.json()

            status = data.get('status', '')
            if status == 'COMPLETE':
                logger.info(f"eSewa payment verified — UUID: {transaction_uuid}")
                return {
                    'success':          True,
                    'verified':         True,
                    'transaction_code': data.get('refId'),
                    'status':           status,
                    'response_data':    data,
                }
            else:
                logger.warning(
                    f"eSewa payment not complete — UUID: {transaction_uuid}, status: {status}"
                )
                return {
                    'success':       False,
                    'verified':      False,
                    'status':        status,
                    'response_data': data,
                }

        except requests.exceptions.RequestException as e:
            logger.error(f"eSewa API request error: {e}", exc_info=True)
            return {'success': False, 'error': f'API request failed: {e}'}
        except Exception as e:
            logger.error(f"Error verifying eSewa payment: {e}", exc_info=True)
            return {'success': False, 'error': str(e)}

    @staticmethod
    def format_transaction_data(verification_response):
        """Format eSewa verification response for the Payment model."""
        return {
            'transaction_id':   verification_response.get('transaction_code'),
            'payment_gateway':  'eSewa',
            'gateway_response': json.dumps(
                verification_response.get('response_data', {})
            ),
        }


class ESewaSDKConfig:
    """Legacy SDK config — kept for compatibility."""
    CLIENT_ID     = os.getenv('ESEWA_CLIENT_ID', '')
    CLIENT_SECRET = os.getenv('ESEWA_CLIENT_SECRET', '')

