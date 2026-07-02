"""add_recommendation_traceability

Revision ID: 080b0829c3a8
Revises: 8c064580fbb9
Create Date: 2026-07-02 23:19:10.592393

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '080b0829c3a8'
down_revision: Union[str, Sequence[str], None] = '8c064580fbb9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add confidence, reasoning, knowledge_source, evidence columns to recommendations."""
    with op.batch_alter_table('recommendations') as batch_op:
        batch_op.add_column(sa.Column('confidence', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('reasoning', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('knowledge_source', sa.String(length=255), nullable=True))
        batch_op.add_column(sa.Column('evidence', sa.Text(), nullable=True))


def downgrade() -> None:
    """Remove traceability columns from recommendations."""
    with op.batch_alter_table('recommendations') as batch_op:
        batch_op.drop_column('evidence')
        batch_op.drop_column('knowledge_source')
        batch_op.drop_column('reasoning')
        batch_op.drop_column('confidence')
