# Comprehensive Test Suite for User Registration REST API

## Test Structure Overview

```
tests/
├── unit/
│   ├── domain/
│   │   ├── test_user_entity.py
│   │   └── test_errors.py
│   ├── application/
│   │   └── test_user_registration_use_case.py
│   └── infrastructure/
│       ├── test_email_validator.py
│       ├── test_bcrypt_password_hasher.py
│       └── test_postgres_user_repository.py
├── integration/
│   ├── test_registration_flow.py
│   └── test_database_operations.py
├── functional/
│   └── test_registration_api.py
├── fixtures/
│   ├── __init__.py
│   ├── database_fixtures.py
│   ├── mock_fixtures.py
│   └── test_data.py
└── conftest.py
```

---

## 1. Unit Tests

### `tests/unit/domain/test_user_entity.py`

```python
"""
Unit tests for User entity
Tests: Entity creation, immutability, business logic
"""
import pytest
from datetime import datetime
from uuid import UUID
from src.domain.entities.user import User


class TestUserEntity:
    """Test suite for User entity"""
    
    def test_create_user_with_valid_data(self):
        """
        Given: Valid user data
        When: Creating a new user
        Then: User is created with correct properties
        """
        # Arrange
        email = "test@example.com"
        password_hash = "hashed_password_123"
        created_at = datetime.now()
        
        # Act
        user = User.create(
            email=email,
            password_hash=password_hash,
            created_at=created_at
        )
        
        # Assert
        assert user.id is not None
        assert isinstance(UUID(user.id), UUID)
        assert user.email == "test@example.com"
        assert user.password_hash == password_hash
        assert user.created_at == created_at
        assert user.is_active is True
    
    def test_create_user_normalizes_email(self):
        """
        Given: Email with mixed case and whitespace
        When: Creating a user
        Then: Email is normalized to lowercase and trimmed
        """
        # Arrange
        email = "  Test@EXAMPLE.COM  "
        
        # Act
        user = User.create(
            email=email,
            password_hash="hash",
            created_at=datetime.now()
        )
        
        # Assert
        assert user.email == "test@example.com"
    
    def test_create_user_generates_unique_ids(self):
        """
        Given: Multiple user creation calls
        When: Creating users
        Then: Each user has a unique ID
        """
        # Act
        user1 = User.create(
            email="user1@example.com",
            password_hash="hash1",
            created_at=datetime.now()
        )
        user2 = User.create(
            email="user2@example.com",
            password_hash="hash2",
            created_at=datetime.now()
        )
        
        # Assert
        assert user1.id != user2.id
    
    def test_reconstitute_user_from_database(self):
        """
        Given: User data from database
        When: Reconstituting a user
        Then: User is created with exact data provided
        """
        # Arrange
        user_data = {
            'id': '123e4567-e89b-12d3-a456-426614174000',
            'email': 'existing@example.com',
            'password_hash': 'stored_hash',
            'created_at': datetime(2024, 1, 1, 12, 0, 0),
            'is_active': True
        }
        
        # Act
        user = User.reconstitute(**user_data)
        
        # Assert
        assert user.id == user_data['id']
        assert user.email == user_data['email']
        assert user.password_hash == user_data['password_hash']
        assert user.created_at == user_data['created_at']
        assert user.is_active == user_data['is_active']
    
    def test_deactivate_user(self):
        """
        Given: An active user
        When: Deactivating the user
        Then: New user instance is created with is_active=False
        """
        # Arrange
        user = User.create(
            email="test@example.com",
            password_hash="hash",
            created_at=datetime.now()
        )
        
        # Act
        deactivated_user = user.deactivate()
        
        # Assert
        assert user.is_active is True  # Original unchanged
        assert deactivated_user.is_active is False
        assert deactivated_user.id == user.id
        assert deactivated_user.email == user.email
    
    def test_user_immutability(self):
        """
        Given: A user instance
        When: Attempting to modify properties
        Then: Properties cannot be modified (readonly)
        """
        # Arrange
        user = User.create(
            email="test@example.com",
            password_hash="hash",
            created_at=datetime.now()
        )
        
        # Act & Assert
        with pytest.raises(AttributeError):
            user.email = "newemail@example.com"
        
        with pytest.raises(AttributeError):
            user.is_active = False


class TestUserEntityEdgeCases:
    """Edge cases and boundary conditions for User entity"""
    
    def test_create_user_with_minimum_email(self):
        """Test with shortest valid email format"""
        user = User.create(
            email="a@b.c",
            password_hash="hash",
            created_at=datetime.now()
        )
        assert user.email == "a@b.c"
    
    def test_create_user_with_long_email(self):
        """Test with very long email"""
        long_email = "a" * 64 + "@" + "b" * 63 + ".com"
        user = User.create(
            email=long_email,
            password_hash="hash",
            created_at=datetime.now()
        )
        assert user.email == long_email.lower()
    
    def test_create_user_with_special_characters_in_email(self):
        """Test email with allowed special characters"""
        email = "user.name+tag@example-domain.co.uk"
        user = User.create(
            email=email,
            password_hash="hash",
            created_at=datetime.now()
        )
        assert user.email == email.lower()
    
    def test_create_user_with_unicode_email(self):
        """Test email with unicode characters (internationalized domains)"""
        email = "用户@例え.jp"
        user = User.create(
            email=email,
            password_hash="hash",
            created_at=datetime.now()
        )
        assert user.email == email.lower()
```

---

### `tests/unit/domain/test_errors.py`

```python
"""
Unit tests for custom domain errors
"""
import pytest
from src.domain.errors.validation_error import ValidationError
from src.domain.errors.duplicate_email_error import DuplicateEmailError


class TestValidationError:
    """Test suite for ValidationError"""
    
    def test_validation_error_creation(self):
        """Test ValidationError can be created with message and field"""
        # Act
        error = ValidationError("Invalid email format", "email")
        
        # Assert
        assert str(error) == "Invalid email format"
        assert error.field == "email"
        assert error.name == "ValidationError"
    
    def test_validation_error_is_exception(self):
        """Test ValidationError is a proper Exception"""
        error = ValidationError("Test error", "test_field")
        assert isinstance(error, Exception)
    
    def test_validation_error_can_be_raised_and_caught(self):
        """Test ValidationError can be raised and caught"""
        with pytest.raises(ValidationError) as exc_info:
            raise ValidationError("Test message", "test_field")
        
        assert exc_info.value.field == "test_field"
        assert str(exc_info.value) == "Test message"


class TestDuplicateEmailError:
    """Test suite for DuplicateEmailError"""
    
    def test_duplicate_email_error_creation(self):
        """Test DuplicateEmailError can be created"""
        # Act
        error = DuplicateEmailError("Email already registered")
        
        # Assert
        assert str(error) == "Email already registered"
        assert error.name == "DuplicateEmailError"
    
    def test_duplicate_email_error_is_exception(self):
        """Test DuplicateEmailError is a proper Exception"""
        error = DuplicateEmailError("Test error")
        assert isinstance(error, Exception)
    
    def test_duplicate_email_error_can_be_raised_and_caught(self):
        """Test DuplicateEmailError can be raised and caught"""
        with pytest.raises(DuplicateEmailError) as exc_info:
            raise DuplicateEmailError("Duplicate found")
        
        assert str(exc_info.value) == "Duplicate found"
```

---

### `tests/unit/application/test_user_registration_use_case.py`

```python
"""
Unit tests for UserRegistrationUseCase
Tests: Business logic, validation, orchestration
"""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from src.application.use_cases.user_registration_use_case import UserRegistrationUseCase
from src.application.dto.registration_input import RegistrationInput
from src.domain.entities.user import User
from src.domain.errors.validation_error import ValidationError
from src.domain.errors.duplicate_email_error import DuplicateEmailError


@pytest.fixture
def mock_user_repository():
    """Mock user repository"""
    repository = Mock()
    repository.find_by_email = AsyncMock()
    repository.save = AsyncMock()
    return repository


@pytest.fixture
def mock_password_hasher():
    """Mock password hasher"""
    hasher = Mock()
    hasher.hash = AsyncMock(return_value="hashed_password_123")
    return hasher


@pytest.fixture
def mock_email_validator():
    """Mock email validator"""
    validator = Mock()
    validator.is_valid = Mock(return_value=True)
    return validator


@pytest.fixture
def mock_logger():
    """Mock logger"""
    logger = Mock()
    logger.info = Mock()
    logger.warn = Mock()
    logger.error = Mock()
    return logger


@pytest.fixture
def use_case(mock_user_repository, mock_password_hasher, 
             mock_email_validator, mock_logger):
    """Create UserRegistrationUseCase with mocked dependencies"""
    return UserRegistrationUseCase(
        user_repository=mock_user_repository,
        password_hasher=mock_password_hasher,
        email_validator=mock_email_validator,
        logger=mock_logger
    )


class TestUserRegistrationUseCaseSuccess:
    """Test successful registration scenarios"""
    
    @pytest.mark.asyncio
    async def test_successful_user_registration(
        self, use_case, mock_user_repository, mock_password_hasher,
        mock_email_validator, mock_logger
    ):
        """
        AC-001: Successful User Registration
        Given: Valid email and password
        When: User submits registration
        Then: User is created, password is hashed, and success is returned
        """
        # Arrange
        input_data = RegistrationInput(
            email="newuser@example.com",
            password="SecurePass123!"
        )
        
        mock_user_repository.find_by_email.return_value = None
        
        created_user = User.create(
            email="newuser@example.com",
            password_hash="hashed_password_123",
            created_at=datetime.now()
        )
        mock_user_repository.save.return_value = created_user
        
        # Act
        result = await use_case.execute(input_data)
        
        # Assert
        assert result.user_id == created_user.id
        assert result.email == "newuser@example.com"
        
        # Verify interactions
        mock_email_validator.is_valid.assert_called_once_with("newuser@example.com")
        mock_user_repository.find_by_email.assert_called_once_with("newuser@example.com")
        mock_password_hasher.hash.assert_called_once_with("SecurePass123!")
        mock_user_repository.save.assert_called_once()
        mock_logger.info.assert_called()
    
    @pytest.mark.asyncio
    async def test_registration_normalizes_email(
        self, use_case, mock_user_repository
    ):
        """
        Given: Email with mixed case
        When: User registers
        Then: Email is normalized before storage
        """
        # Arrange
        input_data = RegistrationInput(
            email="Test@EXAMPLE.COM",
            password="password123"
        )
        mock_user_repository.find_by_email.return_value = None
        
        created_user = User.create(
            email="test@example.com",
            password_hash="hash",
            created_at=datetime.now()
        )
        mock_user_repository.save.return_value = created_user
        
        # Act
        result = await use_case.execute(input_data)
        
        # Assert
        assert result.email == "test@example.com"
    
    @pytest.mark.asyncio
    async def test_password_is_hashed_before_storage(
        self, use_case, mock_password_hasher, mock_user_repository
    ):
        """
        AC-005: Password Hashing
        Given: Plain text password
        When: User registers
        Then: Password is hashed using secure algorithm
        """
        # Arrange
        input_data = RegistrationInput(
            email="user@example.com",
            password="PlainTextPassword"
        )
        mock_user_repository.find_by_email.return_value = None
        
        # Act
        await use_case.execute(input_data)
        
        # Assert
        mock_password_hasher.hash.assert_called_once_with("PlainTextPassword")
        
        # Verify saved user has hashed password, not plain text
        save_call_args = mock_user_repository.save.call_args[0][0]
        assert save_call_args.password_hash == "hashed_password_123"
        assert save_call_args.password_hash != "PlainTextPassword"


class TestUserRegistrationUseCaseValidation:
    """Test validation scenarios"""
    
    @pytest.mark.asyncio
    async def test_missing_email_raises_validation_error(self, use_case):
        """
        AC-003: Missing Required Fields
        Given: Registration without email
        When: Validation occurs
        Then: ValidationError is raised for missing email
        """
        # Arrange
        input_data = RegistrationInput(email="", password="password123")
        
        # Act & Assert
        with pytest.raises(ValidationError) as exc_info:
            await use_case.execute(input_data)
        
        assert exc_info.value.field == "email"
        assert "Missing required field: email" in str(exc_info.value)
    
    @pytest.mark.asyncio
    async def test_missing_password_raises_validation_error(self, use_case):
        """
        AC-003: Missing Required Fields
        Given: Registration without password
        When: Validation occurs
        Then: ValidationError is raised for missing password
        """
        # Arrange
        input_data = RegistrationInput(
            email="user@example.com",
            password=""
        )
        
        