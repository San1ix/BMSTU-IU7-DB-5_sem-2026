from fastapi import FastAPI

from routers.db import router as db_router
from routers.documents import router as documents_router
from routers.objects import router as objects_router


app = FastAPI(title="COFFEE SHOP")
app.include_router(objects_router)
app.include_router(documents_router)
app.include_router(db_router)
