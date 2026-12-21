from fastapi.testclient import TestClient
from app.main import app,limiter
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from database import get_db
from models import Base, User
import pytest

SQLALCHEMY_DATABASE_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)




def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()




@pytest.fixture
def isolated_client():
    limiter._storage.reset()
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)
        Base.metadata.drop_all(bind=engine)


def test_database_connection(isolated_client):
    db = TestingSessionLocal()
    try:
        users = db.query(User).all()
        assert users == []
    finally:
        db.close()


def add(a, b):
    return a + b
def test_add():
    assert add(2, 3) == 5


def test_root(isolated_client):
    response = isolated_client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Personal Expense Tracker API"}

def test_register_user(isolated_client):
    response = isolated_client.post(
        "/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert response.status_code == 200
    assert response.json()["user"]["email"] == "test@example.com"
    assert response.json()["user"]["id"] == 1



def test_login_user(isolated_client):
     
    register_response = isolated_client.post(
            "/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "testpassword123"
            }
        )
    assert register_response.status_code == 200
        
    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )

    assert login_response.status_code == 200
    assert "access_token" in login_response.json()
    assert login_response.json()["token_type"] == "bearer"


def test_login_invalid_password(isolated_client):

    register_response = isolated_client.post(
                "/register",
                json={
                    "username": "testuser",
                    "email": "test@example.com",
                    "password": "testpassword123"
                }
            )
    assert register_response.status_code == 200
            
    response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_get_expenses_without_token(isolated_client):
    response = isolated_client.get("/expenses")
    assert response.status_code == 401

def test_get_expenses_with_token(isolated_client):
    register_response = isolated_client.post(
                "/register",
                json={
                    "username": "testuser",
                    "email": "test@example.com",
                    "password": "testpassword123"
                }
            )
    assert register_response.status_code == 200

    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
    
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    
    response = isolated_client.get(
        "/expenses",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    assert response.status_code == 200
    assert response.json() == []



def test_create_expense(isolated_client):
    register_response = isolated_client.post(
                    "/register",
                    json={
                        "username": "testuser",
                        "email": "test@example.com",
                        "password": "testpassword123"
                    }
                )
    assert register_response.status_code == 200
                
    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    response = isolated_client.post(
        "/expenses",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Lunch",
            "amount": 150,
            "category": "Food",
            "date": "2026-12-19"
        }
    )
    assert response.status_code == 200
    assert response.json()["expense"]["title"] == "Lunch"
    assert response.json()["expense"]["amount"] == 150
    assert response.json()["expense"]["category"] == "Food"


def test_get_expenses(isolated_client):
     register_response = isolated_client.post(
                    "/register",
                    json={
                        "username": "testuser",
                        "email": "test@example.com",
                        "password": "testpassword123"
                    }
                )
     assert register_response.status_code == 200
     login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
     assert login_response.status_code == 200
     token = login_response.json()["access_token"]
     create_response = isolated_client.post(
            "/expenses",
            headers={
                "Authorization": f"Bearer {token}"
            },
            json={
                "title": "Lunch",
                "amount": 150,
                "category": "Food",
                "date": "2026-12-19"
            }
        )
     assert create_response.status_code == 200
    
     response = isolated_client.get(
        "/expenses",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
     assert response.status_code == 200
     assert len(response.json()) == 1
     assert response.json()[0]["title"] == "Lunch"


def test_get_expense_by_id(isolated_client):
     register_response = isolated_client.post(
                        "/register",
                        json={
                            "username": "testuser",
                            "email": "test@example.com",
                            "password": "testpassword123"
                        }
                    )
     assert register_response.status_code == 200
     
     login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
     assert login_response.status_code == 200
     token = login_response.json()["access_token"]

     create_response = isolated_client.post(
                 "/expenses",
                 headers={
                     "Authorization": f"Bearer {token}"
                 },
                 json={
                     "title": "Lunch",
                     "amount": 150,
                     "category": "Food",
                     "date": "2026-12-19"
                 }
             )
     assert create_response.status_code == 200
     expense_id = create_response.json()["expense"]["id"]

     response = isolated_client.get(
        f"/expenses/{expense_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
     assert response.status_code == 200
     assert response.json()["title"] == "Lunch"

def test_get_nonexistent_expense(isolated_client):
    
    
    register_response = isolated_client.post(
                            "/register",
                            json={
                                "username": "testuser",
                                "email": "test@example.com",
                                "password": "testpassword123"
                            }
                        )
    assert register_response.status_code == 200
         
    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    
    response = isolated_client.get(
        "/expenses/999",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Expense not found"


def test_update_expense(isolated_client):
    register_response = isolated_client.post(
            "/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "testpassword123"
            }
    )
    assert register_response.status_code == 200

    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    create_response = isolated_client.post(
        "/expenses",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Lunch",
            "amount": 150,
            "category": "Food",
            "date": "2026-12-19"
        }
    )
    assert create_response.status_code == 200
    expense_id = create_response.json()["expense"]["id"]
    
    response = isolated_client.put(
        f"/expenses/{expense_id}",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Dinner",
            "amount": 250,
            "category": "Food",
            "date": "2026-12-19"
        }
    )
    assert response.status_code == 200
    assert response.json()["expense"]["title"] == "Dinner"
    assert response.json()["expense"]["amount"] == 250


def test_delete_expense(isolated_client):

    register_response = isolated_client.post(
        "/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpassword123"
    }
)
    assert register_response.status_code == 200

    login_response = isolated_client.post(
        "/login",
        data={
            "username": "test@example.com",
            "password": "testpassword123"
        }
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    create_response = isolated_client.post(
        "/expenses",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "title": "Lunch",
            "amount": 150,
            "category": "Food",
            "date": "2026-12-19"
        }
    )
    assert create_response.status_code == 200
    expense_id = create_response.json()["expense"]["id"]

    response = isolated_client.delete(
        f"/expenses/{expense_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )
    assert response.status_code == 200
    assert response.json()["message"] == "Expense deleted successfully"

    check_response = isolated_client.get(
        f"/expenses/{expense_id}",
        headers={
        "Authorization": f"Bearer {token}"
      }
    )
    assert check_response.status_code == 404