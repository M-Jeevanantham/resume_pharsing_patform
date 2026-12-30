"""SQLite runtime mappings shared by the local service and the adoption checks."""
import sqlalchemy as sa
from .models import Base


def required(name, kind=sa.Text, **kwargs):
    return sa.Column(name, kind, nullable=False, **kwargs)


def identifier():
    return sa.Column("id", sa.Text, primary_key=True)


accounts = sa.Table("app_users", Base.metadata, identifier(),
    sa.Column("email", sa.Text(collation="NOCASE"), unique=True), required("display_name"),
    sa.Column("password_hash", sa.Text), sa.Column("google_sub", sa.Text, unique=True),
    required("role"), required("created_at"), sa.CheckConstraint("role IN ('candidate','admin')"))
applicants = sa.Table("applicants", Base.metadata, identifier(),
    sa.Column("user_id", sa.Text, sa.ForeignKey("app_users.id"), nullable=False, unique=True),
    required("resume_path"), required("extracted_json"), required("skills_json"),
    required("ai_score", sa.REAL), required("devops_score", sa.REAL), required("eligible_roles"),
    required("status"), required("created_at"))
assessments = sa.Table("assessments", Base.metadata, identifier(),
    sa.Column("applicant_id", sa.Text, sa.ForeignKey("applicants.id"), nullable=False),
    required("question_order"), required("question_snapshot", server_default="[]"),
    required("answers_json", server_default="{}"), required("violations", sa.Integer, server_default="0"),
    required("started_at", sa.REAL), required("deadline", sa.REAL),
    sa.Column("submitted_at", sa.REAL), sa.Column("score", sa.Integer),
    required("status"), sa.Column("submission_reason", sa.Text),
    sa.Index("uq_assessments_applicant", "applicant_id", unique=True),
    sa.Index("ix_assessments_expiry", "status", "deadline"))
stats = sa.Table("stats", Base.metadata, sa.Column("id", sa.Integer, primary_key=True),
    required("uploads", sa.Integer, server_default="0"), required("rejected", sa.Integer, server_default="0"),
    sa.CheckConstraint("id=1"))
TABLES = (accounts, applicants, assessments, stats)
