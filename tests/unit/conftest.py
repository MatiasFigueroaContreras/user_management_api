import pytest
from unittest.mock import Mock, MagicMock
from sqlalchemy.orm import Session

from app.services.user_service import UserService
from app.models.user import User


@pytest.fixture
def mock_db():
    """Provide a mocked database session."""
    db = Mock(spec=Session)
    return db


@pytest.fixture
def user_service(mock_db):
    """Provide a UserService with mocked database."""
    return UserService(db_session=mock_db)


@pytest.fixture
def mock_user():
    """Create a mock User object."""
    user = Mock(spec=User)
    user.id = 1
    user.username = "john_doe"
    user.email = "john@example.com"
    user.first_name = "John"
    user.last_name = "Doe"
    user.role = "user"
    user.active = True
    return user
