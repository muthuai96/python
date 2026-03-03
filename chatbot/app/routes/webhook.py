import logging
from fastapi import APIRouter, Query, Body, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.whatsapp_service import whatsapp_service
from app.services.conversation_service import get_conversation_manager, ConversationState
from app.config import settings
from typing import Any, Dict

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.get("/messages")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
):
    """
    Webhook verification endpoint for WhatsApp
    WhatsApp sends a GET request with verification token
    """
    logger.info(f"Webhook verification request received")

    print("WEBHOOK VERIFY TOKEN:", settings.webhook_verify_token)
    print("WHATSAPP TOKEN:", settings.whatsapp_access_token)

    if hub_mode != "subscribe":
        logger.warning("Invalid hub.mode received")
        raise HTTPException(status_code=403, detail="Invalid mode")

    if hub_verify_token != settings.webhook_verify_token:
        logger.warning(f"hub.verify_token is {hub_verify_token}, expected {settings.webhook_verify_token}")
        logger.warning(f"Invalid verify token: {hub_verify_token}")
        raise HTTPException(status_code=403, detail="Invalid verify token")

    logger.info("Webhook verification successful")
    return int(hub_challenge)


@router.post("/messages")
async def receive_message(
    payload: Dict[str, Any] = Body(...), db: AsyncSession = Depends(get_db)
):
    """
    Webhook endpoint to receive messages from WhatsApp
    """
    try:
        logger.info(f"Webhook payload received: {payload}")

        # Parse the webhook payload (accept raw dict to match WhatsApp formats)
        message_data = whatsapp_service.parse_webhook_payload(payload)

        if not message_data:
            logger.info("No message data in payload")
            return {"status": "ok"}

        phone_number = message_data.get("phone_number")
        message_id = message_data.get("message_id")
        message_text = (
            message_data.get("text")
            or message_data.get("button_reply")
            or message_data.get("interactive_reply")
        )

        if not phone_number or not message_text:
            logger.warning("Missing phone number or message text")
            return {"status": "ok"}

        logger.info(f"Processing message from {phone_number}: {message_text}")

        # Get or create conversation
        conversation_manager = await get_conversation_manager(db)
        conversation = await conversation_manager.get_or_create_conversation(phone_number)

        # Save inbound message
        await conversation_manager.save_message(
            conversation_id=conversation.id,
            message_type="inbound",
            sender_phone=phone_number,
            content=message_text,
            whatsapp_message_id=message_id,
        )

        # Get next response based on conversation state
        response_data = await conversation_manager.get_next_response(
            conversation, message_text
        )

        # Update conversation state if specified
        if response_data.get("next_state"):
            if response_data["next_state"] != conversation.current_state:
                await conversation_manager.update_conversation_state(
                    conversation.id, response_data["next_state"]
                )

        # Send response back to WhatsApp
        response_type = response_data.get("type", "text")

        if response_type == "text":
            success = await whatsapp_service.send_text_message(
                phone_number, response_data.get("body")
            )
        elif response_type == "interactive_buttons":
            success = await whatsapp_service.send_interactive_buttons_message(
                phone_number,
                response_data.get("header"),
                response_data.get("body"),
                response_data.get("buttons"),
            )
        else:
            logger.error(f"Unknown response type: {response_type}")
            success = await whatsapp_service.send_text_message(
                phone_number, "An error occurred. Please try again."
            )

        if success:
            # Save outbound message
            await conversation_manager.save_message(
                conversation_id=conversation.id,
                message_type="outbound",
                sender_phone=settings.whatsapp_phone_number_id,
                content=response_data.get("body") or response_data.get("header", ""),
            )

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}", exc_info=True)
        return {"status": "error", "message": str(e)}
