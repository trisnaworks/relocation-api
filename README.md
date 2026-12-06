# Relocation Case API

A REST API for managing employee relocations. Built to practice backend skills with Python, Django, and Django REST Framework.

## Tech stack

- Python 3.12, Django, Django REST Framework
- PostgreSQL (via Docker)
- JWT authentication (SimpleJWT)
- django-filter, drf-spectacular (Swagger docs)
- pytest, ruff, GitHub Actions (CI)

## Features

- Companies, employees, relocation cases, and tasks
- JWT login with two roles: admin (staff) and employee
- Employees only see their own cases and tasks
- Case workflow: `draft → in_progress → visa_pending → completed`
- Filtering, search, and pagination
- Nested tasks per case: `/api/cases/{id}/tasks/`
- Auto-generated API docs at `/api/docs/`

## Run locally

```bash
git clone https://github.com/trisnaworks/relocation-api.git
cd relocation-api
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
docker compose up -d db
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://localhost:8000/api/docs/

## Run tests

```bash
pytest
ruff check .
```

## Main endpoints

| Method   | URL                           | Description                                       |
| -------- | ----------------------------- | ------------------------------------------------- |
| POST     | `/api/token/`                 | Log in, get JWT                                   |
| GET/POST | `/api/cases/`                 | List / create cases                               |
| POST     | `/api/cases/{id}/transition/` | Change status (body: `{"status": "in_progress"}`) |
| GET/POST | `/api/cases/{id}/tasks/`      | List / add tasks for a case                       |
| GET      | `/health/`                    | Health check                                      |

Example:

```bash
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "yourpassword"}'
```

## Design decisions

- **Status is read-only in the serializer.** It can only change through `transition_to`, so workflow rules can't be bypassed.
- **Workflow logic lives in the model.** It is easy to test without HTTP and the view stays thin.
- **Security in `get_queryset`.** Non-staff users are filtered by `employee__user`, so other people's data returns 404.
- **`select_related`** is used on list queries to avoid N+1 queries.
- **Settings read from environment variables**, so no secrets are in the code.
