"""Adopt compatible existing local application tables without replacing rows."""
from alembic import op
import sqlalchemy as sa
from app.db.runtime import TABLES, assessments

revision = "0003_runtime"
down_revision = "0002_rejected_applications"
branch_labels = depends_on = None


def upgrade():
    conn = op.get_bind()
    for table in TABLES:
        inspector = sa.inspect(conn)
        if not inspector.has_table(table.name):
            table.create(conn)
            continue
        columns = {c["name"]: c["type"]._type_affinity for c in inspector.get_columns(table.name)}
        if any(columns.get(c.name) != c.type._type_affinity for c in table.columns):
            raise RuntimeError("Incompatible runtime columns. Review offline before migration.")
        if inspector.get_pk_constraint(table.name)["constrained_columns"] != ["id"]:
            raise RuntimeError("Incompatible runtime primary key.")
        if table.name == "applicants":
            unique = inspector.get_unique_constraints(table.name)
            if not any(c["column_names"] == ["user_id"] for c in unique):
                raise RuntimeError("Applicant ownership constraint missing.")
    if conn.exec_driver_sql("PRAGMA foreign_key_check").first():
        raise RuntimeError("Orphan references require review.")
    for index in assessments.indexes:
        index.create(conn, checkfirst=True)
    conn.exec_driver_sql("INSERT OR IGNORE INTO stats(id) VALUES(1)")


def downgrade():
    conn = op.get_bind()
    for table in TABLES:
        if table.name != "stats" and conn.execute(sa.select(table.c.id).limit(1)).first():
            raise RuntimeError("Cannot downgrade populated application tables")
    if conn.exec_driver_sql("SELECT 1 FROM stats WHERE uploads<>0 OR rejected<>0").first():
        raise RuntimeError("Cannot downgrade populated statistics")
    for table in reversed(TABLES):
        table.drop(conn)
