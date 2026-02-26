from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from auth.router import router as auth_router
from tasks.router import router as tasks_router

app = FastAPI(
    title="Task Management API",
    description="JWT korumalı modüler Task Management REST API",
    version="2.0.0",
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


app.include_router(auth_router)
app.include_router(tasks_router)
