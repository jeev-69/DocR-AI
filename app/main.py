from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import upload, jobs

app = FastAPI(title="Doc AI MVP")

# -------------------------------
# CORS CONFIG (VERY IMPORTANT)
# -------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------
# ROUTES
# -------------------------------
app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])

# -------------------------------
# ROOT HEALTH CHECK
# -------------------------------
@app.get("/")
def root():
    return {"message": "Doc AI API is running"}
