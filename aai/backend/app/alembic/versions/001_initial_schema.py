"""Initial schema - users, clients, conversations, messages, tasks

Revision ID: 001
Revises:
Create Date: 2026-02-19

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, JSONB

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum types
    op.execute("CREATE TYPE userrole AS ENUM ('admin', 'accountant')")
    op.execute("CREATE TYPE conversationstatus AS ENUM ('active', 'closed', 'analyzed')")
    op.execute("CREATE TYPE sentiment AS ENUM ('positive', 'neutral', 'negative', 'urgent')")
    op.execute("CREATE TYPE messagedirection AS ENUM ('inbound', 'outbound')")
    op.execute("CREATE TYPE messagetype AS ENUM ('text', 'voice', 'image', 'document')")
    op.execute("CREATE TYPE transcriptionstatus AS ENUM ('pending', 'done', 'failed')")
    op.execute("CREATE TYPE taskpriority AS ENUM ('low', 'medium', 'high', 'urgent')")
    op.execute("CREATE TYPE taskstatus AS ENUM ('open', 'in_progress', 'done')")

    # Users table
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.Enum("admin", "accountant", name="userrole", create_type=False), nullable=False, server_default="accountant"),
        sa.Column("is_active", sa.Boolean, nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    # Clients table
    op.create_table(
        "clients",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("phone_number", sa.String(20), unique=True, nullable=False),
        sa.Column("display_name", sa.String(255), nullable=True),
        sa.Column("company_name", sa.String(255), nullable=True),
        sa.Column("assigned_user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("risk_score", sa.Integer, nullable=False, server_default=sa.text("0")),
        sa.Column("last_contact_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_clients_phone_number", "clients", ["phone_number"], unique=True)
    op.create_index("ix_clients_assigned_user_id", "clients", ["assigned_user_id"])

    # Conversations table
    op.create_table(
        "conversations",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("client_id", UUID(as_uuid=True), sa.ForeignKey("clients.id"), nullable=False),
        sa.Column("status", sa.Enum("active", "closed", "analyzed", name="conversationstatus", create_type=False), nullable=False, server_default="active"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("last_message_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("summary", sa.Text, nullable=True),
        sa.Column("sentiment", sa.Enum("positive", "neutral", "negative", "urgent", name="sentiment", create_type=False), nullable=True),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("ai_raw_response", JSONB, nullable=True),
        sa.Column("message_count", sa.Integer, nullable=False, server_default=sa.text("0")),
    )
    op.create_index("ix_conversations_client_status", "conversations", ["client_id", "status"])
    op.create_index("ix_conversations_last_message_at", "conversations", ["last_message_at"])

    # Messages table
    op.create_table(
        "messages",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("conversation_id", UUID(as_uuid=True), sa.ForeignKey("conversations.id"), nullable=False),
        sa.Column("client_id", UUID(as_uuid=True), sa.ForeignKey("clients.id"), nullable=False),
        sa.Column("wa_message_id", sa.String(100), unique=True, nullable=False),
        sa.Column("direction", sa.Enum("inbound", "outbound", name="messagedirection", create_type=False), nullable=False),
        sa.Column("message_type", sa.Enum("text", "voice", "image", "document", name="messagetype", create_type=False), nullable=False),
        sa.Column("body", sa.Text, nullable=True),
        sa.Column("media_url", sa.String(500), nullable=True),
        sa.Column("transcription", sa.Text, nullable=True),
        sa.Column("transcription_status", sa.Enum("pending", "done", "failed", name="transcriptionstatus", create_type=False), nullable=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )
    op.create_index("ix_messages_conversation_timestamp", "messages", ["conversation_id", "timestamp"])

    # Tasks table
    op.create_table(
        "tasks",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("gen_random_uuid()")),
        sa.Column("conversation_id", UUID(as_uuid=True), sa.ForeignKey("conversations.id"), nullable=False),
        sa.Column("client_id", UUID(as_uuid=True), sa.ForeignKey("clients.id"), nullable=False),
        sa.Column("assigned_user_id", UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("category", sa.String(100), nullable=True),
        sa.Column("priority", sa.Enum("low", "medium", "high", "urgent", name="taskpriority", create_type=False), nullable=False, server_default="medium"),
        sa.Column("status", sa.Enum("open", "in_progress", "done", name="taskstatus", create_type=False), nullable=False, server_default="open"),
        sa.Column("due_date", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_tasks_assigned_user_status", "tasks", ["assigned_user_id", "status"])
    op.create_index("ix_tasks_client_id", "tasks", ["client_id"])


def downgrade() -> None:
    op.drop_table("tasks")
    op.drop_table("messages")
    op.drop_table("conversations")
    op.drop_table("clients")
    op.drop_table("users")
    op.execute("DROP TYPE taskstatus")
    op.execute("DROP TYPE taskpriority")
    op.execute("DROP TYPE transcriptionstatus")
    op.execute("DROP TYPE messagetype")
    op.execute("DROP TYPE messagedirection")
    op.execute("DROP TYPE sentiment")
    op.execute("DROP TYPE conversationstatus")
    op.execute("DROP TYPE userrole")
