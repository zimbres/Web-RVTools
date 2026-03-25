from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import upload, source, dashboard, tabs, vcenter

app = FastAPI(title="Web RVTools")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router)
app.include_router(source.router)
app.include_router(dashboard.router)
app.include_router(tabs.router)
app.include_router(vcenter.router)


@app.get("/health")
def health():
    return {"status": "ok"}
