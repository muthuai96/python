from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, UUID, Index, func
from sqlalchemy.orm import relationship
from datetime import datetime, timedelta
import uuid
from app.database import Base


class Department(Base):
    __tablename__ = "departments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False, unique=True, index=True)
    description = Column(Text)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    products = relationship("Product", back_populates="department", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="department")

    def __repr__(self):
        return f"<Department {self.name}>"


class Product(Base):
    __tablename__ = "products"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    department = relationship("Department", back_populates="products")
    spocs = relationship("SPOC", back_populates="product", cascade="all, delete-orphan")
    conversations = relationship("Conversation", back_populates="product")

    __table_args__ = (
        Index("ix_product_department", "department_id"),
    )

    def __repr__(self):
        return f"<Product {self.name}>"


class SPOC(Base):
    __tablename__ = "spocs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False)
    phone = Column(String(20))
    designation = Column(String(100))
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    product = relationship("Product", back_populates="spocs")

    __table_args__ = (
        Index("ix_spoc_product", "product_id"),
    )

    def __repr__(self):
        return f"<SPOC {self.name}>"


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_phone_number = Column(String(20), nullable=False)
    current_state = Column(String(50), nullable=False, default="greeting")
    selected_department_id = Column(UUID(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"))
    selected_product_id = Column(UUID(as_uuid=True), ForeignKey("products.id", ondelete="SET NULL"))
    retry_count = Column(String(50), default="0")  # For tracking retry attempts
    session_start_time = Column(DateTime, default=datetime.utcnow)
    last_interaction_time = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")
    department = relationship("Department", back_populates="conversations")
    product = relationship("Product", back_populates="conversations")

    __table_args__ = (
        Index("ix_conversation_phone_active", "user_phone_number", "is_active"),
    )

    def __repr__(self):
        return f"<Conversation {self.user_phone_number}>"

    def is_session_expired(self, session_timeout_hours: int = 2) -> bool:
        """Check if session has expired based on last interaction time"""
        expiry_time = self.last_interaction_time + timedelta(hours=session_timeout_hours)
        return datetime.utcnow() > expiry_time


class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    message_type = Column(String(20))  # 'inbound', 'outbound'
    sender_phone = Column(String(20))
    content = Column(Text)
    meta = Column("metadata", Text)  # Store as JSON string
    whatsapp_message_id = Column(String(100), unique=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    conversation = relationship("Conversation", back_populates="messages")

    __table_args__ = (
        Index("ix_message_conversation", "conversation_id"),
    )

    def __repr__(self):
        return f"<Message {self.whatsapp_message_id}>"
