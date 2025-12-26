import logging
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.exceptions.user_exceptions import UserAlreadyExists, UserNotFound
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate

logger = logging.getLogger(__name__)


class UserService:
    """Service layer for user management operations."""
    def __init__(self, db_session: Session):
        self.db = db_session

    def get(self, user_id: int) -> User:
        """Retrieve a user by ID.
        Args:
            user_id (int): The ID of the user to retrieve.
        Returns:
            User: The user object.
        Raises:
            UserNotFound: If the user with the given ID does not exist.
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            logger.warning(f"User with id {user_id} not found")
            raise UserNotFound(user_id)
        return user

    def get_all(self, skip: int = 0, limit: int = 20) -> list[User]:
        """Retrieve all users with pagination.
        Args:
            skip (int): Number of records to skip.
            limit (int): Maximum number of records to return.
        Returns:
            list[User]: List of user objects.
        """
        return self.db.query(User).offset(skip).limit(limit).all()

    def ensure_username_available(self, username: str):
        """Check if the username is available.
        Args:
            username (str): The username to check.
        Raises:
            UserAlreadyExists: If the username is already taken.
        """
        if (
            self.db.query(User)
            .filter(User.username == username)
            .first()
        ):
            logger.warning(f"Username '{username}' already exists")
            raise UserAlreadyExists("username", username)

    def ensure_email_available(self, email: str):
        """Check if the email is available.
        Args:
            email (str): The email to check.
        Raises:
            UserAlreadyExists: If the email is already taken.
        """
        if (
            self.db.query(User)
            .filter(User.email == email)
            .first()
        ):
            logger.warning(f"Email '{email}' already exists")
            raise UserAlreadyExists("email", email)

    def create(self, user: UserCreate) -> User:
        """Create a new user.
        Args:
            user (UserCreate): The user data to create.
        Returns:
            User: The created user object.
        Raises:
            UserAlreadyExists: If the username or email is already taken.
        """
        self.ensure_username_available(user.username)
        self.ensure_email_available(user.email)

        db_user = User(
            username=user.username,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role,
            active=user.active
        )
        self.db.add(db_user)

        try:
            self.db.commit()
            self.db.refresh(db_user)
            return db_user
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"Database error while creating user: {str(e)}")
            raise

    def update(self, user_id: int, user: UserUpdate) -> User:
        """Update an existing user.
        Args:
            user_id (int): The ID of the user to update.
            user (UserUpdate): The user data to update.
        Returns:
            User: The updated user object.
        Raises:
            UserNotFound: If the user with the given ID does not exist.
            UserAlreadyExists: If the new username or email is already taken.
        """
        db_user = self.get(user_id)

        if user.username and user.username != db_user.username:
            self.ensure_username_available(user.username)
        if user.email and user.email != db_user.email:
            self.ensure_email_available(user.email)

        update_data = user.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)

        try:
            self.db.commit()
            self.db.refresh(db_user)
            return db_user
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(
                f"Database error while updating user {user_id}: {str(e)}")
            raise

    def delete(self, user_id: int) -> None:
        """Delete a user by ID.
        Args:
            user_id (int): The ID of the user to delete.
        Raises:
            UserNotFound: If the user with the given ID does not exist.
        """
        user = self.get(user_id)
        self.db.delete(user)
        try:
            self.db.commit()
            return None
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(
                f"Database error while deleting user {user_id}: {str(e)}")
            raise
