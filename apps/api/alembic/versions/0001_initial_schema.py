"""Initial schema

Revision ID: 0001
Revises: 
Create Date: 2025-08-28 17:04:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create campaigns table
    op.create_table('campaigns',
    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('name', sa.String(), nullable=False),
    sa.Column('brief', sa.Text(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
    
    # Create leads table
    op.create_table('leads',
    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('email', sa.String(), nullable=False),
    sa.Column('company', sa.String(), nullable=True),
    sa.Column('industry', sa.String(), nullable=True),
    sa.Column('company_size', sa.Integer(), nullable=True),
    sa.Column('pain_point', sa.String(), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
    
    # Create variants table
    op.create_table('variants',
    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('campaign_id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('segment', sa.String(), nullable=False),
    sa.Column('subject', sa.String(), nullable=False),
    sa.Column('body', sa.Text(), nullable=False),
    sa.Column('model', sa.String(), nullable=False),
    sa.Column('prompt_hash', sa.String(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.ForeignKeyConstraint(['campaign_id'], ['campaigns.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    
    # Create assignments table
    op.create_table('assignments',
    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('variant_id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['variant_id'], ['variants.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    
    # Create events table
    op.create_table('events',
    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('lead_id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('variant_id', postgresql.UUID(as_uuid=True), nullable=False),
    sa.Column('type', sa.String(), nullable=False),
    sa.Column('ts', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
    sa.Column('extra', postgresql.JSON(astext_type=sa.Text()), nullable=True),
    sa.CheckConstraint("type IN ('open', 'click')", name='check_event_type'),
    sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['variant_id'], ['variants.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes
    op.create_index('idx_assignments_sent_at', 'assignments', ['sent_at'], unique=False)
    op.create_index('idx_assignments_unique', 'assignments', ['lead_id', 'variant_id'], unique=True)
    op.create_index('idx_events_variant_ts', 'events', ['variant_id', 'ts'], unique=False)
    op.create_index('idx_events_lead_ts', 'events', ['lead_id', 'ts'], unique=False)


def downgrade() -> None:
    # Drop indexes
    op.drop_index('idx_events_lead_ts', table_name='events')
    op.drop_index('idx_events_variant_ts', table_name='events')
    op.drop_index('idx_assignments_unique', table_name='assignments')
    op.drop_index('idx_assignments_sent_at', table_name='assignments')
    
    # Drop tables in reverse order
    op.drop_table('events')
    op.drop_table('assignments')
    op.drop_table('variants')
    op.drop_table('leads')
    op.drop_table('campaigns')
