from alembic import op
import sqlalchemy as sa

revision = "0002_rejected_applications"
down_revision = "0001_foundation"
branch_labels = None
depends_on = None


def upgrade():
    inspector = sa.inspect(op.get_bind())
    if inspector.has_table("rejected_applications"):
        columns = {c["name"] for c in inspector.get_columns("rejected_applications")}
        expected = {"id", "candidate_name", "candidate_email", "identified_skills",
                    "ai_match_percentage", "devops_match_percentage", "rejection_reason",
                    "rejected_at", "expires_at"}
        if columns != expected:
            raise RuntimeError("Unknown rejection layout requires offline review.")
        op.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_rejected_applications_email ON rejected_applications(candidate_email)")
        op.execute("CREATE INDEX IF NOT EXISTS idx_rejected_applications_expires ON rejected_applications(expires_at)")
        return
    op.create_table(
        "rejected_applications",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("candidate_name", sa.String(100), nullable=False),
        sa.Column("candidate_email", sa.String(254), nullable=False),
        sa.Column("identified_skills", sa.Text(), nullable=False),
        sa.Column("ai_match_percentage", sa.Float(), nullable=False),
        sa.Column("devops_match_percentage", sa.Float(), nullable=False),
        sa.Column("rejection_reason", sa.String(255), nullable=False),
        sa.Column("rejected_at", sa.String(40), nullable=False),
        sa.Column("expires_at", sa.String(40), nullable=False),
    )
    op.create_index("idx_rejected_applications_email", "rejected_applications", ["candidate_email"], unique=True)
    op.create_index("idx_rejected_applications_expires", "rejected_applications", ["expires_at"], unique=False)


def downgrade():
    if op.get_bind().exec_driver_sql("SELECT 1 FROM rejected_applications LIMIT 1").first():
        raise RuntimeError("Cannot downgrade populated rejection records")
    op.drop_index("idx_rejected_applications_expires", table_name="rejected_applications")
    op.drop_index("idx_rejected_applications_email", table_name="rejected_applications")
    op.drop_table("rejected_applications")
