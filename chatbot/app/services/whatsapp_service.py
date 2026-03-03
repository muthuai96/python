import requests
import logging
import json
from typing import Dict, List, Optional
from app.config import settings

logger = logging.getLogger(__name__)


class WhatsAppService:
    """Service for handling WhatsApp Cloud API interactions"""

    def __init__(self):
        self.access_token = settings.whatsapp_access_token
        self.phone_number_id = settings.whatsapp_phone_number_id
        self.api_version = settings.whatsapp_api_version
        self.base_url = settings.whatsapp_api_base_url
        self.endpoint = f"{self.base_url}/{self.api_version}/{self.phone_number_id}/messages"
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

    async def send_text_message(self, phone_number: str, message_text: str) -> bool:
        """Send text message to user"""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": phone_number,
                "type": "text",
                "text": {"body": message_text},
            }
            response = requests.post(
                self.endpoint, json=payload, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            logger.info(f"Message sent to {phone_number}: {message_text}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send message to {phone_number}: {str(e)}")
            return False

    async def send_interactive_buttons_message(
        self, phone_number: str, header_text: str, body_text: str, buttons: List[Dict]
    ) -> bool:
        """Send interactive message with button options"""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": phone_number,
                "type": "interactive",
                "interactive": {
                    "type": "button",
                    "header": {"type": "text", "text": header_text},
                    "body": {"text": body_text},
                    "action": {"buttons": buttons},
                },
            }
            response = requests.post(
                self.endpoint, json=payload, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            logger.info(f"Interactive message sent to {phone_number}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send interactive message to {phone_number}: {str(e)}")
            return False

    async def send_interactive_list_message(
        self, phone_number: str, header_text: str, body_text: str, button_text: str, sections: List[Dict]
    ) -> bool:
        """Send interactive list message"""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "recipient_type": "individual",
                "to": phone_number,
                "type": "interactive",
                "interactive": {
                    "type": "list",
                    "header": {"type": "text", "text": header_text},
                    "body": {"text": body_text},
                    "footer": {"text": "Select an option"},
                    "action": {
                        "button": button_text,
                        "sections": sections,
                    },
                },
            }
            response = requests.post(
                self.endpoint, json=payload, headers=self.headers, timeout=10
            )
            response.raise_for_status()
            logger.info(f"List message sent to {phone_number}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send list message to {phone_number}: {str(e)}")
            return False

    def parse_webhook_payload(self, payload: dict) -> Optional[Dict]:
        """Parse incoming WhatsApp webhook payload"""
        try:
            # Support multiple webhook shapes:
            # 1) Standard: { "entry": [{ "changes": [{ "value": { ... } }] }] }
            # 2) Field/value shape: { "field": "messages", "value": { ... } }
            # 3) Direct shape: { "messages": [...], "contacts": [...] }

            value = None

            if "entry" in payload:
                entry = payload.get("entry", [{}])[0]
                change = entry.get("changes", [{}])[0]
                value = change.get("value", {})
            elif payload.get("field") == "messages" and "value" in payload:
                value = payload.get("value", {})
            elif "messages" in payload:
                # Direct shape where payload itself contains messages and contacts
                value = payload

            if not value:
                return None

            messages = value.get("messages", [])
            if not messages:
                return None

            message = messages[0]
            # contacts may be under value or payload depending on shape
            contact = (value.get("contacts") or payload.get("contacts") or [{}])[0]

            return {
                "phone_number": message.get("from"),
                "message_id": message.get("id"),
                "timestamp": message.get("timestamp"),
                "message_type": message.get("type"),
                "text": message.get("text", {}).get("body") if message.get("type") == "text" else None,
                "button_reply": message.get("button", {}).get("payload") if message.get("type") == "button" else None,
                "interactive_reply": message.get("interactive", {}).get("button_reply", {}).get("id") if message.get("type") == "interactive" else None,
                "contact_name": contact.get("profile", {}).get("name"),
            }
        except (KeyError, IndexError, TypeError) as e:
            logger.error(f"Error parsing webhook payload: {str(e)}")
            return None

    def validate_webhook_signature(self, request_body: str, signature: str) -> bool:
        """Validate webhook signature using app secret"""
        import hmac
        import hashlib

        expected_signature = hmac.new(
            settings.whatsapp_access_token.encode("utf-8"),
            msg=request_body.encode("utf-8"),
            digestmod=hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(signature, expected_signature)


whatsapp_service = WhatsAppService()
