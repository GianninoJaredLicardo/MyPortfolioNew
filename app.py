from flask import Flask, render_template

app = Flask(__name__)

# ── Portfolio Data ────────────────────────────────────────────────────────────
PORTFOLIO = {
    "name": "Gian Licardo",
    "title": "Software Developer",
    "tagline": "Building scalable systems and clean code.",
    "email": "gianlicardo@gmail.com",
    "github": "https://github.com/GianninoJaredLicardo",
    "linkedin": "https://www.linkedin.com/in/gian-licardo-0bb5273a0/",
    "about": (
        "I'm a software developer with 5+ years of experience designing and "
        "building backend systems, APIs, and full-stack web applications. "
        "I thrive in collaborative environments and love solving complex "
        "engineering challenges with elegant, maintainable solutions."
    ),
    "skills": [
        {"category": "Languages",    "techs": ["Python", "JavaScript", "TypeScript", "Go", "SQL"]},
        {"category": "Frameworks",   "techs": ["Flask", "FastAPI", "React", "Node.js", "Django"]},
        {"category": "Cloud & DevOps","techs": ["AWS", "Docker", "Kubernetes", "GitHub Actions", "Terraform"]},
        {"category": "Databases",    "techs": ["PostgreSQL", "Redis", "MongoDB", "Elasticsearch"]},
    ],
    "projects": [
        {
            "title": "DataPipe",
            "description": "High-throughput ETL pipeline processing 10M+ records/day using Python, Kafka, and PostgreSQL.",
            "tech": ["Python", "Kafka", "PostgreSQL", "Docker"],
            "link": "#",
        },
        {
            "title": "SwiftAPI",
            "description": "RESTful microservices framework with automatic OpenAPI docs, JWT auth, and rate limiting.",
            "tech": ["FastAPI", "Redis", "AWS Lambda"],
            "link": "#",
        },
        {
            "title": "DevBoard",
            "description": "Internal developer dashboard aggregating CI/CD metrics, alerts, and deployment history.",
            "tech": ["React", "TypeScript", "Node.js", "PostgreSQL"],
            "link": "#",
        },
        {
            "title": "SecureVault",
            "description": "Secrets management CLI tool with AES-256 encryption and team-sharing capabilities.",
            "tech": ["Go", "SQLite", "Docker"],
            "link": "#",
        },
    ],
}


@app.route("/")
def index():
    return render_template("index.html", p=PORTFOLIO)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
