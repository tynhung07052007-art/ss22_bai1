from fastapi import FastAPI
from app.db.database import Base, engine
from app.models.user import User
from app.routers.auth import router_auth
app = FastAPI(
    title="Manager DevConnect"
)
Base.metadata.create_all(bind=engine)
app.include_router(router_auth)
@app.get("/")
def get_root():
    return {
        "message": "Sever dang khoi chay"
    }