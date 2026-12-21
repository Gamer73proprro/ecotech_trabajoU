from fastapi import APIRouter, Depends, Path, status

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
    user = user_service.require_user(user_id=user_id)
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
    user_id = user_service.create_user(
        username=request.username,
        email=request.email,
        employee_id=request.employee_id,
        password=request.password,
        role_id=request.role_id,
    )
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
    user = user_service.update_user(
        user_id=user_id,
        username=request.username,
        email=request.email,
        password=request.password,
        role_id=request.role_id,
    )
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
    user_service.deactivate_user(user_id)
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
    user_service.activate_user(user_id)
    return UserStateResponse(user_id=user_id, account_enabled=True)
