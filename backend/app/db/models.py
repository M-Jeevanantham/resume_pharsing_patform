from datetime import datetime
from uuid import UUID, uuid4

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        sa.CheckConstraint("length(id) = 32 AND id NOT GLOB '*[^0-9a-f]*'", name="user_uuid"),
        sa.CheckConstraint("length(trim(google_subject)) BETWEEN 1 AND 255 AND google_subject = trim(google_subject)", name="subject_length"),
        sa.CheckConstraint("role IN ('candidate', 'admin')", name="user_role"),
    )

    id: Mapped[UUID] = mapped_column(sa.Uuid(), primary_key=True, default=uuid4)
    google_subject: Mapped[str] = mapped_column(sa.String(255), unique=True)
    role: Mapped[str] = mapped_column(sa.String(9))
    created_at: Mapped[datetime] = mapped_column(server_default=sa.func.current_timestamp())


class RecruitmentStatistics(Base):
    __tablename__ = "recruitment_statistics"
    __table_args__ = (
        sa.CheckConstraint("id = 1", name="single_statistics_row"),
        sa.CheckConstraint("typeof(resume_uploaded_count) = 'integer' AND resume_uploaded_count >= 0", name="valid_upload_count"),
        sa.CheckConstraint("typeof(rejected_count) = 'integer' AND rejected_count >= 0", name="valid_rejection_count"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    resume_uploaded_count: Mapped[int] = mapped_column(server_default=sa.text("0"))
    rejected_count: Mapped[int] = mapped_column(server_default=sa.text("0"))
    updated_at: Mapped[datetime] = mapped_column(
        server_default=sa.func.current_timestamp(), onupdate=sa.func.current_timestamp()
    )


class RejectedApplication(Base):
    __tablename__ = "rejected_applications"
    __table_args__ = (
        sa.Index("idx_rejected_applications_email","candidate_email",unique=True),
        sa.Index("idx_rejected_applications_expires","expires_at"),
    )

    id: Mapped[str] = mapped_column(sa.String(32), primary_key=True)
    candidate_name: Mapped[str] = mapped_column(sa.String(100), nullable=False)
    candidate_email: Mapped[str] = mapped_column(sa.String(254), nullable=False)
    identified_skills: Mapped[str] = mapped_column(sa.Text(), nullable=False)
    ai_match_percentage: Mapped[float] = mapped_column(nullable=False)
    devops_match_percentage: Mapped[float] = mapped_column(nullable=False)
    rejection_reason: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    rejected_at: Mapped[str] = mapped_column(sa.String(40), nullable=False)
    expires_at: Mapped[str] = mapped_column(sa.String(40), nullable=False)
