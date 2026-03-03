import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import (
    Conversation,
    Department,
    Product,
    SPOC,
    Message,
)
from app.config import settings

logger = logging.getLogger(__name__)


class ConversationState:
    """Conversation state constants"""
    GREETING = "greeting"
    DEPARTMENT_SELECTION = "department_selection"
    PRODUCT_SELECTION = "product_selection"
    SPOC_DISPLAY = "spoc_display"
    COMPLETED = "completed"


class ConversationManager:
    """Manage conversation state and flow"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.session_timeout_hours = settings.session_timeout_hours
        self.max_retries = settings.max_retries

    async def get_or_create_conversation(self, phone_number: str) -> Conversation:
        """Get existing active conversation or create new one"""
        # Check for existing active conversation
        query = select(Conversation).where(
            and_(
                Conversation.user_phone_number == phone_number,
                Conversation.is_active == True,
            )
        )
        result = await self.db.execute(query)
        conversation = result.scalar_one_or_none()

        if conversation:
            # Check if session has expired
            if conversation.is_session_expired(self.session_timeout_hours):
                logger.info(f"Session expired for {phone_number}, creating new conversation")
                conversation.is_active = False
                await self.db.commit()
                return await self._create_conversation(phone_number)
            return conversation
        else:
            return await self._create_conversation(phone_number)

    async def _create_conversation(self, phone_number: str) -> Conversation:
        """Create new conversation"""
        conversation = Conversation(
            user_phone_number=phone_number,
            current_state=ConversationState.GREETING,
            is_active=True,
        )
        self.db.add(conversation)
        await self.db.commit()
        logger.info(f"Created new conversation for {phone_number}")
        return conversation

    async def update_conversation_state(
        self, conversation_id: UUID, new_state: str, department_id: Optional[UUID] = None, product_id: Optional[UUID] = None
    ) -> Conversation:
        """Update conversation state"""
        query = select(Conversation).where(Conversation.id == conversation_id)
        result = await self.db.execute(query)
        conversation = result.scalar_one()

        conversation.current_state = new_state
        conversation.last_interaction_time = datetime.utcnow()
        conversation.retry_count = "0"  # Reset retry count on state change

        if department_id:
            conversation.selected_department_id = department_id
        if product_id:
            conversation.selected_product_id = product_id

        await self.db.commit()
        logger.info(f"Updated conversation {conversation_id} to state: {new_state}")
        return conversation

    async def get_departments(self) -> List[Department]:
        """Get all active departments"""
        query = select(Department).where(Department.is_active == True)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_products_by_department(self, department_id: UUID) -> List[Product]:
        """Get all active products for a department"""
        query = select(Product).where(
            and_(Product.department_id == department_id, Product.is_active == True)
        )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_spoc_by_product(self, product_id: UUID) -> Optional[SPOC]:
        """Get SPOC for a product (first active one)"""
        query = select(SPOC).where(
            and_(SPOC.product_id == product_id, SPOC.is_active == True)
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def save_message(
        self,
        conversation_id: UUID,
        message_type: str,
        sender_phone: str,
        content: str,
        metadata: Optional[str] = None,
        whatsapp_message_id: Optional[str] = None,
    ) -> Message:
        """Save message to database"""
        message = Message(
            conversation_id=conversation_id,
            message_type=message_type,
            sender_phone=sender_phone,
            content=content,
            meta=metadata,
            whatsapp_message_id=whatsapp_message_id,
        )
        self.db.add(message)
        await self.db.commit()
        return message

    async def get_next_response(self, conversation: Conversation, user_input: str) -> Dict:
        """Determine next message based on conversation state"""
        current_state = conversation.current_state

        if current_state == ConversationState.GREETING:
            return await self._handle_greeting(conversation, user_input)
        elif current_state == ConversationState.DEPARTMENT_SELECTION:
            return await self._handle_department_selection(conversation, user_input)
        elif current_state == ConversationState.PRODUCT_SELECTION:
            return await self._handle_product_selection(conversation, user_input)
        elif current_state == ConversationState.SPOC_DISPLAY:
            return await self._handle_spoc_display(conversation, user_input)
        else:
            return await self._handle_greeting(conversation, user_input)

    async def _handle_greeting(self, conversation: Conversation, user_input: str) -> Dict:
        """Handle initial greeting and show department selection"""
        if user_input.lower().strip() not in ["hi", "hello", "hey", "start"]:
            return {
                "type": "text",
                "body": f"I didn't understand that. Please reply with 'Hi' to get started!",
                "next_state": ConversationState.GREETING,
            }

        # Get departments
        departments = await self.get_departments()

        if not departments:
            return {
                "type": "text",
                "body": "Sorry, no departments available at the moment. Please try again later.",
                "next_state": ConversationState.GREETING,
            }

        # Create button options for departments (max 3 per message)
        buttons = []
        for dept in departments[:3]:
            buttons.append(
                {
                    "type": "reply",
                    "reply": {"id": str(dept.id), "title": dept.name[:20]},  # Limit to 20 chars
                }
            )

        return {
            "type": "interactive_buttons",
            "header": "NPCI Departments",
            "body": "Please select a department:",
            "buttons": buttons,
            "next_state": ConversationState.DEPARTMENT_SELECTION,
        }

    async def _handle_department_selection(self, conversation: Conversation, user_input: str) -> Dict:
        """Handle department selection and show products"""
        try:
            department_id = UUID(user_input.strip())
        except (ValueError, AttributeError):
            retry_count = int(conversation.retry_count) if conversation.retry_count else 0
            retry_count += 1

            if retry_count >= self.max_retries:
                return {
                    "type": "text",
                    "body": "Maximum retries exceeded. Please reply with 'Hi' to start over.",
                    "next_state": ConversationState.GREETING,
                }

            conversation.retry_count = str(retry_count)
            await self.db.commit()

            return {
                "type": "text",
                "body": f"Invalid selection. Please select a valid department. (Attempt {retry_count}/{self.max_retries})",
                "next_state": ConversationState.DEPARTMENT_SELECTION,
            }

        # Get the selected department
        dept_query = select(Department).where(Department.id == department_id)
        result = await self.db.execute(dept_query)
        department = result.scalar_one_or_none()

        if not department:
            return {
                "type": "text",
                "body": "Department not found. Please try again.",
                "next_state": ConversationState.DEPARTMENT_SELECTION,
            }

        # Update conversation with selected department
        await self.update_conversation_state(
            conversation.id, ConversationState.PRODUCT_SELECTION, department_id=department_id
        )

        # Get products for this department
        products = await self.get_products_by_department(department_id)

        if not products:
            return {
                "type": "text",
                "body": f"No products available for {department.name}. Please select another department.",
                "next_state": ConversationState.DEPARTMENT_SELECTION,
            }

        # Create button options for products
        buttons = []
        for prod in products[:3]:
            buttons.append(
                {
                    "type": "reply",
                    "reply": {"id": str(prod.id), "title": prod.name[:20]},
                }
            )

        return {
            "type": "interactive_buttons",
            "header": f"{department.name} Products",
            "body": f"Products in {department.name}:\nPlease select a product:",
            "buttons": buttons,
            "next_state": ConversationState.PRODUCT_SELECTION,
        }

    async def _handle_product_selection(self, conversation: Conversation, user_input: str) -> Dict:
        """Handle product selection and show SPOC details"""
        try:
            product_id = UUID(user_input.strip())
        except (ValueError, AttributeError):
            retry_count = int(conversation.retry_count) if conversation.retry_count else 0
            retry_count += 1

            if retry_count >= self.max_retries:
                return {
                    "type": "text",
                    "body": "Maximum retries exceeded. Please reply with 'Hi' to start over.",
                    "next_state": ConversationState.GREETING,
                }

            conversation.retry_count = str(retry_count)
            await self.db.commit()

            return {
                "type": "text",
                "body": f"Invalid selection. Please select a valid product. (Attempt {retry_count}/{self.max_retries})",
                "next_state": ConversationState.PRODUCT_SELECTION,
            }

        # Get the selected product
        prod_query = select(Product).where(Product.id == product_id)
        result = await self.db.execute(prod_query)
        product = result.scalar_one_or_none()

        if not product:
            return {
                "type": "text",
                "body": "Product not found. Please try again.",
                "next_state": ConversationState.PRODUCT_SELECTION,
            }

        # Get SPOC for this product
        spoc = await self.get_spoc_by_product(product_id)

        if not spoc:
            return {
                "type": "text",
                "body": f"No SPOC available for {product.name}. Please try another product.",
                "next_state": ConversationState.PRODUCT_SELECTION,
            }

        # Update conversation with selected product
        await self.update_conversation_state(
            conversation.id, ConversationState.SPOC_DISPLAY, product_id=product_id
        )

        # Format SPOC details
        spoc_text = f"""
📋 *SPOC Details for {product.name}*

*Name:* {spoc.name}
*Email:* {spoc.email}
*Phone:* {spoc.phone or 'N/A'}
*Designation:* {spoc.designation or 'N/A'}

Would you like to select another product? Reply with 'Hi' to start over.
        """

        return {
            "type": "text",
            "body": spoc_text.strip(),
            "next_state": ConversationState.SPOC_DISPLAY,
        }

    async def _handle_spoc_display(self, conversation: Conversation, user_input: str) -> Dict:
        """Handle SPOC display state - offer to restart or select another"""
        if user_input.lower().strip() in ["hi", "hello", "hey", "start"]:
            return await self._handle_greeting(conversation, user_input)
        else:
            return {
                "type": "text",
                "body": "Reply with 'Hi' to select another department, or contact the SPOC for more information.",
                "next_state": ConversationState.SPOC_DISPLAY,
            }


async def get_conversation_manager(db: AsyncSession) -> ConversationManager:
    """Dependency injection for conversation manager"""
    return ConversationManager(db)
