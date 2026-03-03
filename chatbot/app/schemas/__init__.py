from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class DepartmentBase(BaseModel):
    name: str
    description: Optional[str] = None


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentResponse(DepartmentBase):
    id: UUID
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None


class ProductCreate(ProductBase):
    department_id: UUID


class ProductResponse(ProductBase):
    id: UUID
    department_id: UUID
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class SPOCBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    designation: Optional[str] = None


class SPOCCreate(SPOCBase):
    product_id: UUID


class SPOCResponse(SPOCBase):
    id: UUID
    product_id: UUID
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MessageBase(BaseModel):
    content: str


class MessageCreate(MessageBase):
    message_type: str
    sender_phone: str
    whatsapp_message_id: Optional[str] = None


class MessageResponse(MessageBase):
    id: UUID
    conversation_id: UUID
    message_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationBase(BaseModel):
    user_phone_number: str


class ConversationCreate(ConversationBase):
    pass


class ConversationResponse(ConversationBase):
    id: UUID
    current_state: str
    selected_department_id: Optional[UUID] = None
    selected_product_id: Optional[UUID] = None
    is_active: bool
    created_at: datetime
    last_interaction_time: datetime

    class Config:
        from_attributes = True


class WhatsAppMessagePayload(BaseModel):
    messaging_product: str = "whatsapp"
    to: str
    type: str = "text"
    text: Optional[dict] = None
    interactive: Optional[dict] = None


class WhatsAppWebhookPayload(BaseModel):
    object: str
    entry: List[dict]
