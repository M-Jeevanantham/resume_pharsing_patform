"""Permanent account and aggregate foundations (D034)."""
from alembic import op
import sqlalchemy as sa

revision = "0001_foundation"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("google_subject", sa.String(255), nullable=False, unique=True),
        sa.Column("role", sa.String(9), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint("length(id) = 32 AND id NOT GLOB '*[^0-9a-f]*'", name="user_uuid"),
        sa.CheckConstraint("length(trim(google_subject)) BETWEEN 1 AND 255 AND google_subject = trim(google_subject)", name="subject_length"),
        sa.CheckConstraint("role IN ('candidate', 'admin')", name="user_role"),
    )
    stats = op.create_table(
        "recruitment_statistics",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=False),
        sa.Column("resume_uploaded_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("rejected_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.current_timestamp()),
        sa.CheckConstraint("id = 1", name="single_statistics_row"),
        sa.CheckConstraint("typeof(resume_uploaded_count) = 'integer' AND resume_uploaded_count >= 0", name="valid_upload_count"),
        sa.CheckConstraint("typeof(rejected_count) = 'integer' AND rejected_count >= 0", name="valid_rejection_count"),
    )
    op.bulk_insert(stats, [{"id": 1}])
    op.execute("""CREATE TRIGGER protect_statistics BEFORE DELETE ON recruitment_statistics
                  BEGIN SELECT RAISE(ABORT, 'Cannot delete aggregate row'); END""")


def downgrade():
    connection = op.get_bind()
    if connection.exec_driver_sql("SELECT 1 FROM users LIMIT 1").first() or connection.exec_driver_sql(
        "SELECT 1 FROM recruitment_statistics WHERE resume_uploaded_count != 0 OR rejected_count != 0"
    ).first():
        raise RuntimeError("Refusing to drop a populated foundation")
    op.drop_table("recruitment_statistics")
    op.drop_table("users")
