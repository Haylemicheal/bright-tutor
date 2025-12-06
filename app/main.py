from fastapi import FastAPI
from .routers import health
from .routers import contents, questions, student
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Adaptive Learning API",
    version="0.1.0",
)

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
    "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(health.router)
app.include_router(contents.router)
app.include_router(questions.router)
app.include_router(student.router)


@app.get("/")
def root():
    return {"message": "API is alive", "service": "adaptive-learning"}
