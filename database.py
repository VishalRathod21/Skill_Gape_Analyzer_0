import sqlite3
import os

DB_NAME = "skill_gap.db"


def get_connection():
    """Return a connection to the SQLite database."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, DB_NAME)
    return sqlite3.connect(db_path)


def setup_database():
    """
    Create the job_roles table (if not exists) and populate
    it with sample job roles and their required skills.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # ── Create table ──────────────────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_roles (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name       TEXT    NOT NULL,
            required_skills TEXT    NOT NULL
        )
    """)

    # ── Seed data (only if table is empty) ────────────────────────────────────
    cursor.execute("SELECT COUNT(*) FROM job_roles")
    if cursor.fetchone()[0] == 0:
        roles = [
            ("Data Scientist",
             "Python, SQL, Machine Learning, Statistics, Pandas, NumPy, Data Visualization"),

            ("Data Analyst",
             "Excel, SQL, Python, Data Visualization, Statistics, Tableau, Power BI"),

            ("ML Engineer",
             "Python, Deep Learning, TensorFlow, Docker, APIs, Kubernetes, MLflow, PyTorch"),

            ("Backend Developer",
             "Python, Django, APIs, Databases, REST, PostgreSQL, Redis, Git"),

            ("Frontend Developer",
             "HTML, CSS, JavaScript, React, TypeScript, Git, Responsive Design"),

            ("DevOps Engineer",
             "Linux, Docker, Kubernetes, CI/CD, AWS, Terraform, Git, Bash"),

            ("Full Stack Developer",
             "Python, JavaScript, React, Django, APIs, Databases, Git, HTML, CSS"),

            ("AI Research Engineer",
             "Python, Deep Learning, PyTorch, Mathematics, Research, NLP, Computer Vision"),
        ]

        cursor.executemany(
            "INSERT INTO job_roles (role_name, required_skills) VALUES (?, ?)",
            roles
        )
        print(f"[DB] Seeded {len(roles)} job roles into '{DB_NAME}'.")
    else:
        print(f"[DB] '{DB_NAME}' already populated — skipping seed.")

    conn.commit()
    conn.close()


def fetch_all_roles():
    """
    Return all job roles as a list of dicts:
        [{"id": 1, "role_name": "...", "required_skills": [...]}, ...]
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, role_name, required_skills FROM job_roles")
    rows = cursor.fetchall()
    conn.close()

    roles = []
    for row in rows:
        roles.append({
            "id":               row[0],
            "role_name":        row[1],
            "required_skills":  [s.strip().lower() for s in row[2].split(",")]
        })
    return roles


def fetch_role_by_name(role_name: str):
    """Return a single role dict by exact role_name (case-insensitive)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, role_name, required_skills FROM job_roles "
        "WHERE LOWER(role_name) = LOWER(?)",
        (role_name,)
    )
    row = cursor.fetchone()
    conn.close()

    if row:
        return {
            "id":               row[0],
            "role_name":        row[1],
            "required_skills":  [s.strip().lower() for s in row[2].split(",")]
        }
    return None


# ── Self-test ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    setup_database()
    roles = fetch_all_roles()
    print(f"\n[DB] {len(roles)} roles loaded:")
    for r in roles:
        print(f"  • {r['role_name']}: {r['required_skills']}")