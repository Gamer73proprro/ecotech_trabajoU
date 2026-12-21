from fastapi import APIRouter, Depends, HTTPException, Path, status

from api.dependencies import get_current_user, get_user_management_user, get_user_service
from api.schemas.users import (
    UserCreateRequest,
    UserCreateResponse,
    UserResponse,
    UserStateResponse,
    UserUpdateRequest,
)
from api.services.user_service import UserService
from models.accounts.user import User
from security.auth.pass_hasher import PassHasher

router = APIRouter(prefix="/users", tags=["users"])


def _user_response(user: User, user_id: int | None = None) -> UserResponse:
    return UserResponse(
        user_id=user_id,
        username=user.get_username(),
        email=user.get_email(),
        employee_id=user.get_employee_id(),
        role_name=user.get_role().get_name(),
        account_enabled=user.is_enabled(),
    )


@router.get("/me", response_model=UserResponse, response_model_exclude_none=True)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    return _user_response(current_user)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(get_user_management_user)],
)
def get_user(
    user_id: int = Path(gt=0),
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    user = user_service.get_user(user_id=user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="No se encontró el usuario.")
    return _user_response(user, user_id)


@router.post(
    "",
    response_model=UserCreateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(get_user_management_user)],
)
def create_user(
    request: UserCreateRequest,
    user_service: UserService = Depends(get_user_service),
) -> UserCreateResponse:
    try:
        user_id = user_service.create_user(
            username=request.username,
            email=request.email,
            employee_id=request.employee_id,
            password_hash=PassHasher.hash_password(request.password),
            role_id=request.role_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo crear el usuario por un conflicto con datos existentes.",
        ) from error
    return UserCreateResponse(user_id=user_id)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    dependencies=[Depends(get_user_management_user)],
)
def update_user(
    request: UserUpdateRequest,
    user_id: int = Path(gt=0),
    user_service: UserService = Depends(get_user_service),
) -> UserResponse:
    password_hash = (
        PassHasher.hash_password(request.password)
        if request.password is not None
        else None
    )
    try:
        updated = user_service.update_user(
            user_id=user_id,
            username=request.username,
            email=request.email,
            password_hash=password_hash,
            role_id=request.role_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo actualizar el usuario por un conflicto con datos existentes.",
        ) from error

    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró el usuario o no hubo cambios.",
        )

    user = user_service.get_user(user_id=user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="No se encontró el usuario.")
    return _user_response(user, user_id)


@router.post(
    "/{user_id}/deactivate",
    response_model=UserStateResponse,
    dependencies=[Depends(get_user_management_user)],
)
def deactivate_user(
    user_id: int = Path(gt=0),
    user_service: UserService = Depends(get_user_service),
) -> UserStateResponse:
    if not user_service.deactivate_user(user_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo desactivar el usuario; puede que no exista o ya esté inactivo.",
        )
    return UserStateResponse(user_id=user_id, account_enabled=False)


@router.post(
    "/{user_id}/activate",
    response_model=UserStateResponse,
    dependencies=[Depends(get_user_management_user)],
)
def activate_user(
    user_id: int = Path(gt=0),
    user_service: UserService = Depends(get_user_service),
) -> UserStateResponse:
    if not user_service.activate_user(user_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo activar el usuario; puede que no exista o ya esté activo.",
        )
    return UserStateResponse(user_id=user_id, account_enabled=True)
