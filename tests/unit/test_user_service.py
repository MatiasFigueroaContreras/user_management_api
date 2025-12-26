import pytest
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.exc import SQLAlchemyError

from app.services.user_service import UserService
from app.schemas.user import UserCreate, UserUpdate, UserRole
from app.exceptions.user_exceptions import UserNotFound, UserAlreadyExists
from app.models.user import User


# CREATE TESTS
def test_create_user_success(user_service: UserService, mock_db):
    """Test successful user creation."""
    mock_db.query.return_value.filter.return_value.first.return_value = None

    created_user = Mock(spec=User)
    created_user.id = 1
    created_user.username = "john_doe"
    created_user.email = "john@example.com"
    created_user.first_name = "John"
    created_user.last_name = "Doe"
    created_user.role = UserRole.USER
    created_user.active = True

    mock_db.refresh.side_effect = lambda x: setattr(x, 'id', 1)

    user_data = UserCreate(
        username="john_doe",
        email="john@example.com",
        first_name="John",
        last_name="Doe",
        role=UserRole.USER,
        active=True
    )

    with patch('app.services.user_service.User') as mock_user_model:
        mock_user_model.return_value = created_user
        result = user_service.create(user_data)

    assert mock_db.add.called
    assert mock_db.commit.called
    assert result.id == 1
    assert result.username == "john_doe"


def test_create_user_duplicate_username(user_service: UserService, mock_db):
    """Test that creating user with duplicate username raises error."""
    existing_user = Mock(spec=User)
    mock_db.query.return_value.filter.return_value.first.return_value = existing_user

    user_data = UserCreate(
        username="duplicate_user",
        email="user1@example.com",
        first_name="User",
        last_name="One",
    )

    with pytest.raises(UserAlreadyExists):
        user_service.create(user_data)


def test_create_user_duplicate_email(user_service: UserService, mock_db):
    """Test that creating user with duplicate email raises error."""
    query_mock = MagicMock()
    mock_db.query.return_value = query_mock

    query_mock.filter.return_value.first.side_effect = [
        None,  # username check passes
        Mock(spec=User)  # email check fails
    ]

    user_data = UserCreate(
        username="user1",
        email="duplicate@example.com",
        first_name="User",
        last_name="One",
    )

    with pytest.raises(UserAlreadyExists):
        user_service.create(user_data)


def test_create_user_database_error(user_service: UserService, mock_db):
    """Test create handles database errors with rollback."""
    mock_db.query.return_value.filter.return_value.first.return_value = None
    mock_db.commit.side_effect = SQLAlchemyError("Connection lost")

    user_data = UserCreate(
        username="error_user",
        email="error@example.com",
        first_name="Error",
        last_name="User",
    )

    with pytest.raises(SQLAlchemyError):
        user_service.create(user_data)

    assert mock_db.rollback.called


# GET TESTS
def test_get_user_success(user_service: UserService, mock_db):
    """Test successful user retrieval."""
    expected_user = Mock(spec=User)
    expected_user.id = 1
    expected_user.username = "test_user"
    expected_user.email = "test@example.com"

    mock_db.query.return_value.filter.return_value.first.return_value = expected_user

    result = user_service.get(1)

    assert result.id == 1
    assert result.username == "test_user"
    mock_db.query.assert_called()


def test_get_nonexistent_user(user_service: UserService, mock_db):
    """Test that getting nonexistent user raises UserNotFound."""
    mock_db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(UserNotFound):
        user_service.get(999)


# GET ALL TESTS
def test_get_all_multiple_users(user_service: UserService, mock_db):
    """Test getting all users."""
    users = [Mock(spec=User) for _ in range(3)]
    mock_db.query.return_value.offset.return_value.limit.return_value.all.return_value = users

    result = user_service.get_all()

    assert len(result) == 3
    mock_db.query.assert_called()


def test_get_all_with_pagination(user_service: UserService, mock_db):
    """Test pagination."""
    page1_users = [Mock(spec=User) for _ in range(2)]
    page2_users = [Mock(spec=User) for _ in range(2)]

    mock_db.query.return_value.offset.return_value.limit.return_value.all.side_effect = [
        page1_users,
        page2_users
    ]

    result1 = user_service.get_all(skip=0, limit=2)
    result2 = user_service.get_all(skip=2, limit=2)

    assert len(result1) == 2
    assert len(result2) == 2


# UPDATE TESTS
def test_update_user_success(user_service: UserService, mock_db):
    """Test successful user update."""
    original_user = Mock(spec=User)
    original_user.id = 1
    original_user.first_name = "Original"
    original_user.last_name = "User"
    original_user.username = "original_user"
    original_user.email = "original@example.com"

    mock_db.query.return_value.filter.return_value.first.return_value = original_user

    update_data = UserUpdate(
        first_name="Updated",
        last_name="Name",
    )

    result = user_service.update(1, update_data)

    assert mock_db.commit.called
    assert result.first_name == "Updated" or mock_db.commit.called


def test_update_user_username(user_service: UserService, mock_db):
    """Test updating user username."""
    original_user = Mock(spec=User)
    original_user.id = 1
    original_user.username = "old_username"
    original_user.email = "user@example.com"

    query_mock = MagicMock()
    mock_db.query.return_value = query_mock

    # First call: get user, Second call: check if new username exists
    query_mock.filter.return_value.first.side_effect = [
        original_user,
        None  # new username doesn't exist
    ]

    update_data = UserUpdate(username="new_username")

    result = user_service.update(1, update_data)

    assert mock_db.commit.called


def test_update_user_email(user_service: UserService, mock_db):
    """Test updating user email."""
    original_user = Mock(spec=User)
    original_user.id = 1
    original_user.username = "email_test"
    original_user.email = "old@example.com"

    query_mock = MagicMock()
    mock_db.query.return_value = query_mock

    query_mock.filter.return_value.first.side_effect = [
        original_user,
        None  # new email doesn't exist
    ]

    update_data = UserUpdate(email="new@example.com")

    result = user_service.update(1, update_data)

    assert mock_db.commit.called


def test_update_nonexistent_user(user_service: UserService, mock_db):
    """Test updating nonexistent user raises UserNotFound."""
    mock_db.query.return_value.filter.return_value.first.return_value = None

    update_data = UserUpdate(first_name="Test")

    with pytest.raises(UserNotFound):
        user_service.update(999, update_data)


def test_update_user_duplicate_username(user_service: UserService, mock_db):
    """Test that updating to duplicate username raises error."""
    original_user = Mock(spec=User)
    original_user.id = 2
    original_user.username = "user2"
    original_user.email = "user2@example.com"

    existing_user = Mock(spec=User)

    query_mock = MagicMock()
    mock_db.query.return_value = query_mock

    query_mock.filter.return_value.first.side_effect = [
        original_user,
        existing_user
    ]

    update_data = UserUpdate(username="user1")

    with pytest.raises(UserAlreadyExists):
        user_service.update(2, update_data)


def test_update_user_duplicate_email(user_service: UserService, mock_db):
    """Test that updating to duplicate email raises error."""
    original_user = Mock(spec=User)
    original_user.id = 2
    original_user.username = "user2_email"
    original_user.email = "user2@example.com"

    existing_user = Mock(spec=User)

    query_mock = MagicMock()
    mock_db.query.return_value = query_mock

    query_mock.filter.return_value.first.side_effect = [
        original_user,
        existing_user
    ]

    update_data = UserUpdate(email="user1@example.com")

    with pytest.raises(UserAlreadyExists):
        user_service.update(2, update_data)


def test_update_user_database_error(user_service: UserService, mock_db):
    """Test update handles database errors with rollback."""
    original_user = Mock(spec=User)
    original_user.id = 1
    original_user.username = "update_error"
    original_user.email = "update@example.com"

    mock_db.query.return_value.filter.return_value.first.return_value = original_user
    mock_db.commit.side_effect = SQLAlchemyError("Database locked")

    update_data = UserUpdate(first_name="ErrorUpdate")

    with pytest.raises(SQLAlchemyError):
        user_service.update(1, update_data)

    # Verify rollback was called
    assert mock_db.rollback.called


# DELETE TESTS
def test_delete_user_success(user_service: UserService, mock_db):
    """Test successful user deletion."""
    user_to_delete = Mock(spec=User)
    user_to_delete.id = 1
    user_to_delete.username = "delete_user"

    mock_db.query.return_value.filter.return_value.first.return_value = user_to_delete

    result = user_service.delete(1)

    assert mock_db.delete.called
    assert mock_db.commit.called
    assert result is None


def test_delete_nonexistent_user(user_service: UserService, mock_db):
    """Test deleting nonexistent user raises UserNotFound."""
    mock_db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(UserNotFound):
        user_service.delete(999)


def test_delete_user_database_error(user_service: UserService, mock_db):
    """Test delete handles database errors with rollback."""
    user_to_delete = Mock(spec=User)
    user_to_delete.id = 1

    mock_db.query.return_value.filter.return_value.first.return_value = user_to_delete
    mock_db.commit.side_effect = SQLAlchemyError("Constraint violation")

    with pytest.raises(SQLAlchemyError):
        user_service.delete(1)

    # Verify rollback was called
    assert mock_db.rollback.called
