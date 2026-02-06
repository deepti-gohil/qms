# FastAPI Minimal Backend

## Requirements
- Python 3.11

 python -m venv .venv
$ .venv\Scripts\activate
$ pip install -r requirements.txt
$ uvicorn main:app --reload --port 8000

## Setup and Run (Windows PowerShell)
```powershell
cd C:\Users\kingk\my-developments\qms\api
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/health`.

## Migrations (Windows PowerShell)
Create a new migration (autogenerate):
```powershell
cd C:\Users\kingk\my-developments\qms\api
alembic revision --autogenerate -m "your message"
```

Apply migrations:
```powershell
cd C:\Users\kingk\my-developments\qms\api
alembic upgrade head
```

.venv\Scripts\python.exe -m uvicorn main:app --reload
