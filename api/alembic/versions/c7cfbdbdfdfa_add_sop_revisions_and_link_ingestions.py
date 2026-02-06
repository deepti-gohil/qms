"""add sop_revisions and link ingestions

Revision ID: c7cfbdbdfdfa
Revises: a9262e920720
Create Date: 2026-01-16 21:57:46.773601

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = 'c7cfbdbdfdfa'
down_revision: Union[str, Sequence[str], None] = 'a9262e920720'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'sop_revisions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('sop_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('rev_code', sa.Text(), nullable=False),
        sa.Column('effective_date', sa.Date(), nullable=True),
        sa.Column('status', sa.Text(), nullable=False, server_default=sa.text("'draft'")),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(
            ['sop_id'],
            ['sops.id'],
            name='fk_sop_revisions_sop_id_sops',
            ondelete='RESTRICT',
        ),
    )
    op.create_index('ix_sop_revisions_sop_id', 'sop_revisions', ['sop_id'])
    op.create_unique_constraint(
        'uq_sop_revisions_sop_id_rev_code',
        'sop_revisions',
        ['sop_id', 'rev_code'],
    )

    op.add_column('sops', sa.Column('current_revision_id', postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key(
        'fk_sops_current_revision_id_sop_revisions',
        'sops',
        'sop_revisions',
        ['current_revision_id'],
        ['id'],
        ondelete='SET NULL',
    )

    op.add_column('sop_ingestions', sa.Column('revision_id', postgresql.UUID(as_uuid=True), nullable=True))
    op.create_index('ix_sop_ingestions_revision_id', 'sop_ingestions', ['revision_id'])
    op.create_foreign_key(
        'fk_sop_ingestions_revision_id_sop_revisions',
        'sop_ingestions',
        'sop_revisions',
        ['revision_id'],
        ['id'],
        ondelete='RESTRICT',
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_constraint(
        'fk_sop_ingestions_revision_id_sop_revisions',
        'sop_ingestions',
        type_='foreignkey',
    )
    op.drop_index('ix_sop_ingestions_revision_id', table_name='sop_ingestions')
    op.drop_column('sop_ingestions', 'revision_id')

    op.drop_constraint(
        'fk_sops_current_revision_id_sop_revisions',
        'sops',
        type_='foreignkey',
    )
    op.drop_column('sops', 'current_revision_id')

    op.drop_constraint(
        'uq_sop_revisions_sop_id_rev_code',
        'sop_revisions',
        type_='unique',
    )
    op.drop_index('ix_sop_revisions_sop_id', table_name='sop_revisions')
    op.drop_table('sop_revisions')
