"""add sop ingestion idempotency

Revision ID: e1b2c3d4e5f6
Revises: d5eba80aa049
Create Date: 2026-01-15 17:45:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "d5eba80aa049"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("sop_ingestions", sa.Column("raw_sha256", sa.Text(), nullable=True))
    op.create_index(
        "ix_sop_ingestions_sop_id_sha256",
        "sop_ingestions",
        ["sop_id", "raw_sha256"],
        unique=False,
    )

    op.add_column("sop_steps", sa.Column("ingestion_id", sa.UUID(), nullable=True))
    op.create_index(
        "ix_sop_steps_ingestion_id", "sop_steps", ["ingestion_id"], unique=False
    )
    op.create_foreign_key(
        "fk_sop_steps_ingestion_id",
        "sop_steps",
        "sop_ingestions",
        ["ingestion_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.add_column("sop_rules", sa.Column("ingestion_id", sa.UUID(), nullable=True))
    op.create_index(
        "ix_sop_rules_ingestion_id", "sop_rules", ["ingestion_id"], unique=False
    )
    op.create_foreign_key(
        "fk_sop_rules_ingestion_id",
        "sop_rules",
        "sop_ingestions",
        ["ingestion_id"],
        ["id"],
        ondelete="CASCADE",
    )

    op.execute(
        """
        WITH latest AS (
            SELECT DISTINCT ON (sop_id) id, sop_id
            FROM sop_ingestions
            ORDER BY sop_id, created_at DESC
        )
        UPDATE sop_steps s
        SET ingestion_id = latest.id
        FROM latest
        WHERE s.sop_id = latest.sop_id
          AND s.ingestion_id IS NULL
        """
    )
    op.execute(
        """
        WITH latest AS (
            SELECT DISTINCT ON (sop_id) id, sop_id
            FROM sop_ingestions
            ORDER BY sop_id, created_at DESC
        )
        UPDATE sop_rules r
        SET ingestion_id = latest.id
        FROM latest
        WHERE r.sop_id = latest.sop_id
          AND r.ingestion_id IS NULL
        """
    )

    op.alter_column("sop_steps", "ingestion_id", nullable=False)
    op.alter_column("sop_rules", "ingestion_id", nullable=False)

    op.drop_constraint(
        "uq_sop_steps_sop_id_step_no", "sop_steps", type_="unique"
    )
    op.create_unique_constraint(
        "uq_sop_steps_ingestion_step_no",
        "sop_steps",
        ["ingestion_id", "step_no"],
    )

    op.drop_constraint(
        "uq_sop_rules_sop_id_rule_no", "sop_rules", type_="unique"
    )
    op.create_unique_constraint(
        "uq_sop_rules_ingestion_rule_no",
        "sop_rules",
        ["ingestion_id", "rule_no"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_sop_rules_ingestion_rule_no", "sop_rules", type_="unique"
    )
    op.create_unique_constraint(
        "uq_sop_rules_sop_id_rule_no", "sop_rules", ["sop_id", "rule_no"]
    )

    op.drop_constraint(
        "uq_sop_steps_ingestion_step_no", "sop_steps", type_="unique"
    )
    op.create_unique_constraint(
        "uq_sop_steps_sop_id_step_no", "sop_steps", ["sop_id", "step_no"]
    )

    op.drop_constraint("fk_sop_rules_ingestion_id", "sop_rules", type_="foreignkey")
    op.drop_index("ix_sop_rules_ingestion_id", table_name="sop_rules")
    op.drop_column("sop_rules", "ingestion_id")

    op.drop_constraint("fk_sop_steps_ingestion_id", "sop_steps", type_="foreignkey")
    op.drop_index("ix_sop_steps_ingestion_id", table_name="sop_steps")
    op.drop_column("sop_steps", "ingestion_id")

    op.drop_index("ix_sop_ingestions_sop_id_sha256", table_name="sop_ingestions")
    op.drop_column("sop_ingestions", "raw_sha256")
