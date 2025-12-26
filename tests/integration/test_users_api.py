from fastapi.testclient import TestClient


# CREATE TESTS
def test_create_user_success(client: TestClient):
    """Test successful user creation."""
    user_data = {
        "username": "api_user",
        "email": "api@example.com",
        "first_name": "API",
        "last_name": "User",
        "role": "user",
        "active": True
    }
    
    response = client.post("/api/v1/users", json=user_data)
    
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "api_user"
    assert data["email"] == "api@example.com"
    assert data["first_name"] == "API"
    assert data["last_name"] == "User"
    assert data["id"] is not None


def test_create_user_duplicate_username(client: TestClient):
    """Test creating user with duplicate username fails."""
    user_data = {
        "username": "duplicate",
        "email": "dup1@example.com",
        "first_name": "Duplicate",
        "last_name": "User",
    }
    
    client.post("/api/v1/users", json=user_data)
    
    user_data["email"] = "dup2@example.com"
    response = client.post("/api/v1/users", json=user_data)
    
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_create_user_duplicate_email(client: TestClient):
    """Test creating user with duplicate email fails."""
    user_data = {
        "username": "dup_email_1",
        "email": "duplicate@example.com",
        "first_name": "Dup",
        "last_name": "Email",
    }
    
    client.post("/api/v1/users", json=user_data)
    
    user_data["username"] = "dup_email_2"
    response = client.post("/api/v1/users", json=user_data)
    
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_create_user_invalid_email(client: TestClient):
    """Test creating user with invalid email fails."""
    user_data = {
        "username": "invalid_email",
        "email": "not-an-email",
        "first_name": "Invalid",
        "last_name": "Email",
    }
    
    response = client.post("/api/v1/users", json=user_data)
    
    assert response.status_code == 422


# GET ALL TESTS
def test_get_users_multiple(client: TestClient):
    """Test getting multiple users."""
    for i in range(3):
        user_data = {
            "username": f"list_user{i}",
            "email": f"list{i}@example.com",
            "first_name": f"List{i}",
            "last_name": "User",
        }
        client.post("/api/v1/users", json=user_data)
    
    response = client.get("/api/v1/users")
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3


def test_get_users_pagination(client: TestClient):
    """Test pagination parameters."""
    for i in range(5):
        user_data = {
            "username": f"paginated{i}",
            "email": f"paginated{i}@example.com",
            "first_name": f"Paginated{i}",
            "last_name": "User",
        }
        client.post("/api/v1/users", json=user_data)
    
    response = client.get("/api/v1/users?skip=0&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2
    
    response = client.get("/api/v1/users?skip=2&limit=2")
    assert response.status_code == 200
    assert len(response.json()) == 2


# GET BY ID TESTS
def test_get_user_by_id_success(client: TestClient):
    """Test getting user by id."""
    user_data = {
        "username": "getbyid",
        "email": "getbyid@example.com",
        "first_name": "Get",
        "last_name": "ById",
    }
    
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    get_response = client.get(f"/api/v1/users/{user_id}")
    
    assert get_response.status_code == 200
    data = get_response.json()
    assert data["id"] == user_id
    assert data["username"] == "getbyid"


def test_get_nonexistent_user(client: TestClient):
    """Test getting nonexistent user returns 404."""
    response = client.get("/api/v1/users/999")
    
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


# UPDATE TESTS
def test_update_user_success(client: TestClient):
    """Test successful user update."""
    user_data = {
        "username": "update_user",
        "email": "update@example.com",
        "first_name": "Original",
        "last_name": "Name",
    }
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    update_data = {
        "first_name": "Updated",
        "last_name": "NewName",
    }
    response = client.patch(f"/api/v1/users/{user_id}", json=update_data)
    
    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Updated"
    assert data["last_name"] == "NewName"
    assert data["username"] == "update_user"


def test_update_user_username(client: TestClient):
    """Test updating user username."""
    user_data = {
        "username": "old_name",
        "email": "username@example.com",
        "first_name": "Username",
        "last_name": "Test",
    }
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    update_data = {"username": "new_name"}
    response = client.patch(f"/api/v1/users/{user_id}", json=update_data)
    
    assert response.status_code == 200
    assert response.json()["username"] == "new_name"


def test_update_user_email(client: TestClient):
    """Test updating user email."""
    user_data = {
        "username": "email_update",
        "email": "old@example.com",
        "first_name": "Email",
        "last_name": "Update",
    }
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    update_data = {"email": "new@example.com"}
    response = client.patch(f"/api/v1/users/{user_id}", json=update_data)
    
    assert response.status_code == 200
    assert response.json()["email"] == "new@example.com"


def test_update_nonexistent_user(client: TestClient):
    """Test updating nonexistent user returns 404."""
    update_data = {"first_name": "Test"}
    response = client.patch("/api/v1/users/999", json=update_data)
    
    assert response.status_code == 404


def test_update_user_duplicate_username(client: TestClient):
    """Test updating to duplicate username fails."""
    user1_data = {
        "username": "unique1",
        "email": "unique1@example.com",
        "first_name": "Unique",
        "last_name": "One",
    }
    client.post("/api/v1/users", json=user1_data)
    
    user2_data = {
        "username": "unique2",
        "email": "unique2@example.com",
        "first_name": "Unique",
        "last_name": "Two",
    }
    user2_response = client.post("/api/v1/users", json=user2_data)
    user2_id = user2_response.json()["id"]
    
    update_data = {"username": "unique1"}
    response = client.patch(f"/api/v1/users/{user2_id}", json=update_data)
    
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


def test_update_user_duplicate_email(client: TestClient):
    """Test updating to duplicate email fails."""
    user1_data = {
        "username": "user1_dup",
        "email": "user1@example.com",
        "first_name": "User",
        "last_name": "One",
    }
    client.post("/api/v1/users", json=user1_data)
    
    user2_data = {
        "username": "user2_dup",
        "email": "user2@example.com",
        "first_name": "User",
        "last_name": "Two",
    }
    user2_response = client.post("/api/v1/users", json=user2_data)
    user2_id = user2_response.json()["id"]
    
    update_data = {"email": "user1@example.com"}
    response = client.patch(f"/api/v1/users/{user2_id}", json=update_data)
    
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]


# DELETE TESTS
def test_delete_user_success(client: TestClient):
    """Test successful user deletion."""
    user_data = {
        "username": "delete_me",
        "email": "delete@example.com",
        "first_name": "Delete",
        "last_name": "Me",
    }
    create_response = client.post("/api/v1/users", json=user_data)
    user_id = create_response.json()["id"]
    
    response = client.delete(f"/api/v1/users/{user_id}")
    
    assert response.status_code == 204
    
    get_response = client.get(f"/api/v1/users/{user_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_user(client: TestClient):
    """Test deleting nonexistent user returns 404."""
    response = client.delete("/api/v1/users/999")
    
    assert response.status_code == 404
