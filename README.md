# Automated CI/CD Pipeline for Cloud-Based Web Application Deployment

A final year project demonstrating a complete CI/CD pipeline using **GitHub Actions**, **Docker**, **Flask**, and **SQLite**.

## Project Overview

This project implements an automated Continuous Integration / Continuous Deployment (CI/CD) pipeline that builds, tests, and deploys a Flask-based Task Manager web application. Every code push to the GitHub repository automatically triggers the pipeline, ensuring code quality and deployment reliability.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Web Framework | Python Flask 3.0 |
| Database | SQLite + SQLAlchemy ORM |
| Frontend | HTML5 + CSS3 + JavaScript |
| Testing | Pytest + pytest-cov |
| Code Quality | Flake8 |
| Containerization | Docker + Docker Compose |
| CI/CD | GitHub Actions |
| Web Server | Gunicorn |

## Project Structure

```
cicd-project/
├── app/                        # Flask application source code
│   ├── __init__.py
│   ├── app.py                  # Main Flask app + REST API
│   └── templates/
│       └── index.html          # Web UI
├── tests/                      # Automated unit tests
│   ├── __init__.py
│   └── test_app.py             # 14 pytest test cases
├── .github/
│   └── workflows/
│       └── ci-cd.yml           # GitHub Actions pipeline definition
├── Dockerfile                  # Container build instructions
├── docker-compose.yml          # Local Docker orchestration
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

## Running Locally

### Option 1 - Using Docker (Recommended)

```bash
# Build and run the container
docker-compose up --build

# Open in browser
http://localhost:5000
```

To stop:
```bash
docker-compose down
```

### Option 2 - Without Docker (Native Python)

```bash
# 1. Create a virtual environment
python -m venv venv
source venv/bin/activate          # Linux/Mac
venv\Scripts\activate             # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the application
python -m app.app

# 4. Open in browser
http://localhost:5000
```

## Running the Tests

```bash
# Install dependencies first
pip install -r requirements.txt

# Run all tests with verbose output and coverage
pytest tests/ -v --cov=app --cov-report=term-missing
```

Expected output: **14 passing tests**.

## REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web UI home page |
| GET | `/health` | Health check (used by CI/CD) |
| GET | `/api/tasks` | Get all tasks |
| GET | `/api/tasks/<id>` | Get a single task |
| POST | `/api/tasks` | Create a new task |
| PUT | `/api/tasks/<id>` | Update a task |
| DELETE | `/api/tasks/<id>` | Delete a task |

### Example API Usage

```bash
# Create a task
curl -X POST http://localhost:5000/api/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Learn Docker", "description": "Read the docs"}'

# List all tasks
curl http://localhost:5000/api/tasks

# Mark as completed
curl -X PUT http://localhost:5000/api/tasks/1 \
     -H "Content-Type: application/json" \
     -d '{"completed": true}'
```

## CI/CD Pipeline Stages

The GitHub Actions workflow runs automatically on every push:

1. **Stage 1 - Lint**: flake8 checks the Python code for style/quality issues
2. **Stage 2 - Test**: pytest runs all unit tests with coverage report
3. **Stage 3 - Build**: Docker image is built and smoke-tested
4. **Stage 4 - Deploy**: Application is deployed (simulated, with real deploy steps shown as commented examples)

If any stage fails, subsequent stages are skipped — preventing broken code from reaching production.

## Database Schema

A single `tasks` table managed by SQLAlchemy ORM:

| Column | Type | Constraints |
|--------|------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT |
| title | VARCHAR(120) | NOT NULL |
| description | VARCHAR(500) | DEFAULT '' |
| completed | BOOLEAN | DEFAULT FALSE |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP |

## Author

Final Year Project — MCA / BCA / MSc(DS)
Industry partner: **Pinsout, Noida**

## License

Academic / Educational use.
