# Customer Support Ticketing System

A portfolio-ready customer support application built with Python, FastAPI, SQLAlchemy and SQLite. Create and track customer tickets, prioritize issues, assign support agents, filter the queue and maintain a ticket conversation history.

## Features
- Create, list, view, update and delete support tickets.
- Track status: Open, In Progress, Waiting on Customer, Resolved, Closed.
- Priorities: Low, Medium, High, Urgent.
- Assign tickets to support agents and categorize requests.
- Search by subject, customer, email or description.
- Add comments / conversation updates to tickets.
- Dashboard status counters and ticket detail panel.
- REST API with Swagger documentation.
- SQLite persistence and Docker support.

## Architecture
`Customer request -> Ticket API -> Validation -> Service layer -> SQLAlchemy -> SQLite -> Support dashboard`

## Windows setup (PowerShell)
Python 3.11 or 3.12 recommended.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Dashboard: http://127.0.0.1:8000  
Swagger: http://127.0.0.1:8000/docs

If PowerShell blocks activation in the current terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Tests
```powershell
pytest -v
```

## Docker
```powershell
docker compose up --build
```
The local `./data` folder stores the SQLite database.

## API examples
Create a ticket:
```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/tickets" -H "Content-Type: application/json" -d "{\"subject\":\"Cannot access account\",\"customer_name\":\"Asha Patil\",\"customer_email\":\"asha@example.com\",\"category\":\"Account\",\"priority\":\"High\",\"description\":\"Customer cannot sign in after password reset.\"}"
```
List tickets:
```powershell
curl.exe "http://127.0.0.1:8000/api/tickets"
```
Update ticket:
```powershell
curl.exe -X PATCH "http://127.0.0.1:8000/api/tickets/1" -H "Content-Type: application/json" -d "{\"status\":\"In Progress\",\"assigned_to\":\"Agent A\"}"
```
Add a comment:
```powershell
curl.exe -X POST "http://127.0.0.1:8000/api/tickets/1/comments" -H "Content-Type: application/json" -d "{\"author\":\"Support Agent\",\"message\":\"We are investigating this issue.\"}"
```


