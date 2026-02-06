from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import db
from models.org import Org
from modules.evidence.router import router as evidence_router
from modules.sop.router import router as sop_router
from modules.users.router import router as users_router

app = FastAPI()

# ✅ set your frontend URLs here
origins = [
    "http://localhost:3000",  # React (CRA)
    "http://localhost:5173",  # Vite
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # or ["*"] for temporary local dev
    allow_credentials=True,         # if using cookies/auth headers
    allow_methods=["*"],            # GET/POST/PUT/DELETE...
    allow_headers=["*"],            # Authorization, Content-Type...
)

app.include_router(evidence_router)
app.include_router(sop_router)
app.include_router(users_router)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.on_event("startup")
def startup_db_check():
    try:
        with db.engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")
        print("DB OK")
    except Exception as exc:
        raise RuntimeError("Database connection failed. Check DATABASE_URL.") from exc


@app.post("/orgs/check")
def org_check():
    with db.SessionLocal() as session:
        org = Org(name="Test Org")
        session.add(org)
        session.commit()
        session.refresh(org)
        fetched = session.get(Org, org.id)
        return {
            "id": str(fetched.id),
            "name": fetched.name,
            "timezone": fetched.timezone,
            "created_at": fetched.created_at.isoformat(),
        }
