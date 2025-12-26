
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService


DOC_EXAMPLE_USER = {
    "id": 1,
    "username": "juan_perez",
    "email": "juan.perez@example.com",
    "first_name": "Juan",
    "last_name": "Perez",
    "role": "user",
    "created_at": "2025-12-25T10:30:00.123456",
    "updated_at": "2025-12-25T10:30:00.123456",
    "active": True,
}

router = APIRouter(tags=["users"], prefix="/users")


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db_session=db)


@router.get(
    "",
    response_model=list[UserResponse],
    summary="List all users",
    description="Retrieve all users with pagination support. Returns a paginated list of users.",
    status_code=status.HTTP_200_OK,
    responses={
        200: {
            "description": "List of users",
            "content": {"application/json": {"example": [DOC_EXAMPLE_USER]}},
        }
    },
)
def get_users(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(
        20, ge=1, le=100, description="Maximum number of records to return"),
    service: UserService = Depends(get_user_service),
):
    return service.get_all(skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Retrieve a specific user by their ID.",
    responses={
        200: {
            "description": "User found",
            "content": {"application/json": {"example": DOC_EXAMPLE_USER}},
        },
        404: {"description": "User not found"},
    },
)
def get_user(user_id: int, service: UserService = Depends(get_user_service)):
    return service.get(user_id)


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user with validation. Username and email must be unique.",
    responses={
        201: {
            "description": "User created successfully",
            "content": {"application/json": {"example": DOC_EXAMPLE_USER}},
        },
        400: {"description": "Username or email already exists"}
    },
)
def create_user(user: UserCreate, service: UserService = Depends(get_user_service)):
    return service.create(user)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update one or more fields of an existing user.",
    responses={
        200: {
            "description": "User updated successfully",
            "content": {"application/json": {"example": DOC_EXAMPLE_USER}},
        },
        400: {"description": "Username or email already exists"},
        404: {"description": "User not found"},
    },
)
def update_user(
    user_id: int,
    user: UserUpdate,
    service: UserService = Depends(get_user_service),
):
    return service.update(user_id, user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Delete an existing user by ID.",
    responses={
        204: {"description": "User deleted successfully"},
        404: {"description": "User not found"},
    },
)
def delete_user(user_id: int, service: UserService = Depends(get_user_service)):
    return service.delete(user_id)
