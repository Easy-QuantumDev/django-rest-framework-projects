# Task Manager API

A REST API for managing personal tasks, built with Django and Django REST Framework.

## Features

- JWT authentication with Simple JWT
- Task creation, retrieval, updates, and deletion
- Per-user task ownership
- Filtering by status and priority
- Search by title and description
- Pagination and request throttling
- Swagger UI and OpenAPI schema
- Automated API tests

## Setup

Clone the repository and open the project directory (the directory containing `manage.py`).

Create and activate a virtual environment on Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set your own `SECRET_KEY`. For local development, set `DEBUG=True`. Do not commit `.env` or share your secret key.

Run migrations and start the server:

```powershell
python manage.py migrate
python manage.py runserver
```

## API documentation

- Swagger UI: http://127.0.0.1:8000/api/docs/
- OpenAPI schema: http://127.0.0.1:8000/api/schema/

## Authentication

Obtain an access token and a refresh token by sending a `POST` request to `/api/token/` with your account credentials:

```json
{
  "email": "user@example.com",
  "password": "your-password"
}
```

Send the access token in the `Authorization` header for task requests:

```http
Authorization: Bearer <access_token>
```

To refresh an access token, send a `POST` request to `/api/token/refresh/` with the refresh token:

```json
{
  "refresh": "<refresh_token>"
}
```

## Task endpoints

All task endpoints require authentication. Users can access only their own tasks.

| Method | Endpoint | Action |
| --- | --- | --- |
| GET | `/api/tasks/` | List tasks |
| POST | `/api/tasks/` | Create a task |
| GET | `/api/tasks/<id>/` | Retrieve a task |
| PUT | `/api/tasks/<id>/` | Update a task |
| PATCH | `/api/tasks/<id>/` | Partially update a task |
| DELETE | `/api/tasks/<id>/` | Delete a task |

Example request body for `POST /api/tasks/`:

```json
{
  "title": "Practice Django",
  "description": "Review API endpoints",
  "status": "pending",
  "priority": "high"
}
```

### Filtering, search, and pagination

Combine query parameters to narrow the results:

```http
GET /api/tasks/?status=pending&priority=high&search=django&page=1
```

## Throttling

The default limits are 10 requests per minute for anonymous clients and 100 requests per minute for authenticated users. Requests exceeding the applicable limit receive `429 Too Many Requests`.

## Tests

Run the API test suite:

```powershell
python manage.py test tasks.tests.test_api -v 2
```