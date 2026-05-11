
from database import fetch_all_roles

# ─────────────────────────────────────────────────────────────────────────────
# LEARNING ROADMAP  (hardcoded dictionary — extend freely)
# Keys are lowercase skill names; values are step-by-step guidance strings.
# ─────────────────────────────────────────────────────────────────────────────
ROADMAP = {
    # ── Programming ───────────────────────────────────────────────────────────
    "python":
        "① Learn syntax & data types (variables, loops, functions)\n"
        "② Practice on HackerRank / LeetCode\n"
        "③ Build 3 mini-projects (calculator, to-do app, web scraper)\n"
        "④ Study OOP concepts and file handling\n"
        "📚 Resources: Python.org docs, Automate the Boring Stuff (free book)",

    "javascript":
        "① Learn ES6+ syntax (let/const, arrow functions, promises)\n"
        "② DOM manipulation & event listeners\n"
        "③ Build interactive projects (quiz app, weather widget)\n"
        "④ Study async/await and Fetch API\n"
        "📚 Resources: javascript.info, MDN Web Docs",

    # ── Web / Frameworks ──────────────────────────────────────────────────────
    "django":
        "① Install Django and understand MTV architecture\n"
        "② Build a blog app (models, views, templates)\n"
        "③ Add authentication and forms\n"
        "④ Deploy on Railway or Render (free tier)\n"
        "📚 Resources: Official Django docs, Django Girls tutorial",

    "react":
        "① Learn JSX, props, and state (useState, useEffect)\n"
        "② Build a task manager with component hierarchy\n"
        "③ Study React Router and Context API\n"
        "④ Integrate with a REST API\n"
        "📚 Resources: react.dev (official), Scrimba React course",

    "html":
        "① Learn semantic tags (header, nav, section, article)\n"
        "② Build a personal portfolio page\n"
        "③ Study forms, tables, and accessibility basics\n"
        "📚 Resources: MDN Web Docs, freeCodeCamp",

    "css":
        "① Learn box model, flexbox, and CSS Grid\n"
        "② Clone a real website layout for practice\n"
        "③ Study animations and responsive design (media queries)\n"
        "📚 Resources: css-tricks.com, Kevin Powell YouTube",

    "typescript":
        "① Understand types, interfaces, and generics\n"
        "② Convert a JavaScript project to TypeScript\n"
        "③ Study type narrowing and utility types\n"
        "📚 Resources: TypeScript Handbook (official)",

    # ── Data & ML ─────────────────────────────────────────────────────────────
    "sql":
        "① Learn SELECT, WHERE, ORDER BY, GROUP BY\n"
        "② Practice JOINs and subqueries on real datasets\n"
        "③ Study window functions and CTEs\n"
        "④ Work on a capstone project with a public dataset (Kaggle)\n"
        "📚 Resources: SQLZoo, Mode Analytics SQL Tutorial",

    "machine learning":
        "① Study supervised vs. unsupervised learning concepts\n"
        "② Implement Linear/Logistic Regression from scratch\n"
        "③ Use scikit-learn on Kaggle datasets\n"
        "④ Learn model evaluation metrics and cross-validation\n"
        "📚 Resources: fast.ai, Andrew Ng Coursera course",

    "deep learning":
        "① Understand neural network architecture (layers, activations)\n"
        "② Build a CNN for image classification\n"
        "③ Study RNNs / Transformers\n"
        "④ Experiment on Google Colab (free GPU)\n"
        "📚 Resources: fast.ai, Deep Learning Specialization (Coursera)",

    "tensorflow":
        "① Learn Keras Sequential API for simple models\n"
        "② Build and train a classification model\n"
        "③ Study model saving, loading, and TF-Lite\n"
        "📚 Resources: tensorflow.org tutorials",

    "pytorch":
        "① Understand Tensors and autograd\n"
        "② Build and train a simple neural net\n"
        "③ Implement a transfer-learning project\n"
        "📚 Resources: pytorch.org tutorials, PyTorch Lightning docs",

    "pandas":
        "① Learn DataFrame creation, indexing, and slicing\n"
        "② Practice groupby, merge, and pivot operations\n"
        "③ Clean a messy real-world CSV dataset\n"
        "📚 Resources: pandas.pydata.org docs, Kaggle Pandas course (free)",

    "numpy":
        "① Learn arrays, broadcasting, and vectorised operations\n"
        "② Implement matrix operations without loops\n"
        "③ Use NumPy in a data pipeline project\n"
        "📚 Resources: numpy.org quickstart guide",

    "statistics":
        "① Study descriptive stats (mean, median, std, variance)\n"
        "② Learn probability distributions (normal, binomial)\n"
        "③ Study hypothesis testing and p-values\n"
        "④ Apply stats in a data analysis project\n"
        "📚 Resources: StatQuest YouTube, Khan Academy Statistics",

    # ── Data Visualisation ────────────────────────────────────────────────────
    "data visualization":
        "① Learn Matplotlib basics (line, bar, scatter, histogram)\n"
        "② Practice Seaborn for statistical plots\n"
        "③ Build an interactive dashboard with Plotly / Dash\n"
        "📚 Resources: matplotlib.org gallery, Seaborn official docs",

    "tableau":
        "① Learn connecting to data sources and basic charts\n"
        "② Build calculated fields and LOD expressions\n"
        "③ Create and publish an interactive dashboard\n"
        "📚 Resources: Tableau Public (free), Tableau official training videos",

    "power bi":
        "① Learn data import and Power Query editor\n"
        "② Study DAX basics (SUM, CALCULATE, FILTER)\n"
        "③ Build a multi-page dashboard and publish online\n"
        "📚 Resources: Microsoft Learn Power BI path (free)",

    "excel":
        "① Master formulas: VLOOKUP, INDEX-MATCH, IF, SUMIF\n"
        "② Learn PivotTables and PivotCharts\n"
        "③ Automate tasks with basic Macros (VBA)\n"
        "📚 Resources: ExcelJet.net, Chandoo.org",

    # ── Infrastructure / DevOps ───────────────────────────────────────────────
    "docker":
        "① Understand images, containers, and Dockerfile syntax\n"
        "② Containerise a Python Flask or Django app\n"
        "③ Learn Docker Compose for multi-service setups\n"
        "📚 Resources: Docker official docs, TechWorld YouTube",

    "kubernetes":
        "① Learn Pods, Deployments, Services concepts\n"
        "② Set up Minikube locally\n"
        "③ Deploy a containerised app end-to-end\n"
        "📚 Resources: kubernetes.io tutorials, KodeKloud free labs",

    "aws":
        "① Understand core services: EC2, S3, RDS, Lambda\n"
        "② Deploy a simple web app on EC2\n"
        "③ Study IAM, VPC, and cost management basics\n"
        "④ Aim for AWS Cloud Practitioner certification\n"
        "📚 Resources: AWS Skill Builder (free tier), A Cloud Guru",

    "linux":
        "① Learn file system navigation and essential commands\n"
        "② Practice permissions, processes, and package management\n"
        "③ Write Bash scripts to automate tasks\n"
        "📚 Resources: linuxcommand.org, OverTheWire: Bandit",

    "bash":
        "① Learn variables, conditionals, and loops in shell\n"
        "② Write scripts for file automation and backups\n"
        "③ Study cron jobs and process management\n"
        "📚 Resources: shellscript.sh, Bash Academy",

    "git":
        "① Learn init, add, commit, push, pull\n"
        "② Practice branching, merging, and resolving conflicts\n"
        "③ Contribute to an open-source repo on GitHub\n"
        "📚 Resources: learngitbranching.js.org (interactive), Pro Git book (free)",

    "terraform":
        "① Learn HCL syntax and core concepts (providers, resources)\n"
        "② Provision an AWS EC2 instance with Terraform\n"
        "③ Study state management and modules\n"
        "📚 Resources: Terraform official learn.hashicorp.com",

    "ci/cd":
        "① Understand pipeline stages (build, test, deploy)\n"
        "② Set up a GitHub Actions workflow for a Python project\n"
        "③ Add automated tests and deployment steps\n"
        "📚 Resources: GitHub Actions docs, CircleCI getting-started",

    # ── APIs & Backend ─────────────────────────────────────────────────────────
    "apis":
        "① Understand REST principles (CRUD, status codes, JSON)\n"
        "② Consume public APIs with Python requests library\n"
        "③ Build your own API with FastAPI or Flask\n"
        "④ Study authentication (API keys, JWT)\n"
        "📚 Resources: restfulapi.net, FastAPI official docs",

    "rest":
        "① Study REST constraints and HTTP verbs\n"
        "② Design a RESTful API schema for a real use case\n"
        "③ Implement it with Django REST Framework\n"
        "📚 Resources: DRF official docs, HTTPie (API testing tool)",

    "databases":
        "① Learn relational DB concepts (tables, keys, normalisation)\n"
        "② Practice SQL on PostgreSQL\n"
        "③ Explore NoSQL with MongoDB basics\n"
        "④ Study indexing and query optimisation\n"
        "📚 Resources: PostgreSQL Tutorial, MongoDB University (free)",

    "postgresql":
        "① Install PostgreSQL locally and use psql CLI\n"
        "② Study transactions, indexes, and EXPLAIN ANALYZE\n"
        "③ Integrate with a Python app using psycopg2 or SQLAlchemy\n"
        "📚 Resources: postgresql.org tutorial",

    "redis":
        "① Learn Redis data structures (strings, hashes, lists, sets)\n"
        "② Use Redis for caching in a Python/Django project\n"
        "③ Study Pub/Sub and session management\n"
        "📚 Resources: try.redis.io (interactive), Redis University (free)",

    "mlflow":
        "① Understand experiment tracking concepts\n"
        "② Log metrics, params, and artifacts in a scikit-learn project\n"
        "③ Study model registry and deployment via MLflow\n"
        "📚 Resources: mlflow.org docs",

    # ── AI / NLP / CV ──────────────────────────────────────────────────────────
    "nlp":
        "① Learn tokenisation, stemming, and TF-IDF\n"
        "② Build a text classifier with scikit-learn\n"
        "③ Study word embeddings (Word2Vec, GloVe)\n"
        "④ Fine-tune a Hugging Face Transformer model\n"
        "📚 Resources: NLTK book (free), Hugging Face course",

    "computer vision":
        "① Learn image processing with OpenCV\n"
        "② Build a CNN for image classification\n"
        "③ Study object detection (YOLO, SSD)\n"
        "📚 Resources: OpenCV docs, Papers With Code",

    "mathematics":
        "① Review linear algebra (matrices, eigenvalues)\n"
        "② Study calculus (derivatives, chain rule) for ML\n"
        "③ Practice probability and statistics\n"
        "📚 Resources: 3Blue1Brown YouTube, Khan Academy",

    "research":
        "① Learn to read and summarise ML papers (Arxiv)\n"
        "② Reproduce a published result in code\n"
        "③ Write a short technical blog post on a paper\n"
        "📚 Resources: Arxiv.org, Papers With Code",

    "responsive design":
        "① Learn CSS media queries and breakpoints\n"
        "② Build a mobile-first layout with CSS Grid + Flexbox\n"
        "③ Test with Chrome DevTools device emulator\n"
        "📚 Resources: css-tricks.com, Google Web Fundamentals",
}

# Fallback roadmap for skills not in the dictionary
DEFAULT_ROADMAP = (
    "① Search for official documentation or a reputable tutorial\n"
    "② Follow a structured beginner course (YouTube / Udemy / Coursera)\n"
    "③ Build a small hands-on project using this skill\n"
    "④ Find a community (Discord / Reddit) for support\n"
    "📚 Resources: Google it! 'Learn {skill} for beginners'"
)


# ─────────────────────────────────────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def parse_student_skills(raw_input: str) -> list[str]:
    """
    Convert raw comma-separated skill string → clean lowercase list.
    E.g. "  Python, SQL , pandas " → ["python", "sql", "pandas"]
    """
    if not raw_input.strip():
        return []
    return [s.strip().lower() for s in raw_input.split(",") if s.strip()]


def compare_with_role(student_skills: list[str], role: dict) -> dict:
    """
    Compare student skills against one job role.

    Returns a dict:
    {
        "role_name":       str,
        "required_skills": list[str],
        "matching":        list[str],
        "missing":         list[str],
        "match_score":     float,   # 0.0 – 1.0
        "match_percent":   int,     # 0 – 100
    }
    """
    required = set(role["required_skills"])
    student  = set(student_skills)

    matching = sorted(required & student)
    missing  = sorted(required - student)

    total        = len(required)
    match_score  = len(matching) / total if total > 0 else 0.0
    match_percent = round(match_score * 100)

    return {
        "role_name":       role["role_name"],
        "required_skills": sorted(role["required_skills"]),
        "matching":        matching,
        "missing":         missing,
        "match_score":     match_score,
        "match_percent":   match_percent,
    }


def find_best_match(student_skills: list[str]) -> dict | None:
    """
    Compare student skills against ALL roles and return the best match.
    Returns None if no roles exist in the database.
    """
    roles = fetch_all_roles()
    if not roles:
        return None

    results = [compare_with_role(student_skills, role) for role in roles]
    best    = max(results, key=lambda r: r["match_score"])
    return best


def analyse_all_roles(student_skills: list[str]) -> list[dict]:
    """
    Return comparison results for ALL roles, sorted best → worst match.
    """
    roles   = fetch_all_roles()
    results = [compare_with_role(student_skills, role) for role in roles]
    return sorted(results, key=lambda r: r["match_score"], reverse=True)


def get_roadmap(missing_skills: list[str]) -> dict[str, str]:
    """
    Build a roadmap dict: { skill_name: roadmap_text } for each missing skill.
    Falls back to DEFAULT_ROADMAP for unknown skills.
    """
    roadmap = {}
    for skill in missing_skills:
        if skill in ROADMAP:
            roadmap[skill] = ROADMAP[skill]
        else:
            roadmap[skill] = DEFAULT_ROADMAP.replace("{skill}", skill)
    return roadmap


def is_job_ready(result: dict) -> bool:
    """Return True if student has ALL required skills for the given role."""
    return len(result["missing"]) == 0


# ─────────────────────────────────────────────────────────────────────────────
# Self-test
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from database import setup_database
    setup_database()

    test_input = "Python, SQL, Pandas, Statistics"
    skills     = parse_student_skills(test_input)
    print(f"\n[TEST] Student skills: {skills}")

    best = find_best_match(skills)
    if best:
        print(f"\n✅ Best match : {best['role_name']} ({best['match_percent']}%)")
        print(f"   Matching   : {best['matching']}")
        print(f"   Missing    : {best['missing']}")

        rm = get_roadmap(best["missing"])
        print("\n📘 Roadmap for missing skills:")
        for skill, steps in rm.items():
            print(f"\n  🔹 {skill.title()}:\n{steps}")