from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error

from api.routes.external import router as external_router
from api.routes.departments import router as departments_router
from api.routes.projects import router as projects_router
from api.routes.users import router as users_router
from api.services.errors import ServiceError

app = FastAPI(
    title="EcoTech Solutions API",
    description=(
        "API para operaciones de usuarios y consultas externas de EcoTech. "
        "La autenticación HTTP Basic debe usarse sobre HTTPS en despliegues."
    ),
)


@app.exception_handler(Error)
async def handle_database_error(_request: Request, _error: Error) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"detail": "La base de datos no está disponible."},
    )


@app.exception_handler(ServiceError)
async def handle_service_error(_request: Request, error: ServiceError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status_code,
        content={"detail": str(error)},
    )


app.include_router(users_router)
app.include_router(external_router)
app.include_router(departments_router)
app.include_router(projects_router)