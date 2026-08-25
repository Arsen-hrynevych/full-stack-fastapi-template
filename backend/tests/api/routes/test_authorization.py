from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.authorization import UserRole
from app.core.config import settings
from app.models import UserCreate
from tests.utils.user import user_authentication_headers
from tests.utils.utils import random_email, random_lower_string


def authentication_headers_for_role(
    *, client: TestClient, db: Session, role: UserRole
) -> dict[str, str]:
    email = random_email()
    password = random_lower_string()
    user_in = UserCreate(email=email, password=password, role=role)
    crud.create_user(session=db, user_create=user_in)
    return user_authentication_headers(client=client, email=email, password=password)


def test_member_cannot_list_users(client: TestClient, db: Session) -> None:
    headers = authentication_headers_for_role(
        client=client, db=db, role=UserRole.member
    )
    response = client.get(f"{settings.API_V1_STR}/users/", headers=headers)
    assert response.status_code == 403


def test_manager_can_list_users_but_cannot_create_user(
    client: TestClient, db: Session
) -> None:
    headers = authentication_headers_for_role(
        client=client, db=db, role=UserRole.manager
    )
    list_response = client.get(f"{settings.API_V1_STR}/users/", headers=headers)
    assert list_response.status_code == 200

    create_response = client.post(
        f"{settings.API_V1_STR}/users/",
        headers=headers,
        json={"email": random_email(), "password": random_lower_string()},
    )
    assert create_response.status_code == 403


def test_admin_can_create_user(
    client: TestClient, admin_token_headers: dict[str, str]
) -> None:
    response = client.post(
        f"{settings.API_V1_STR}/users/",
        headers=admin_token_headers,
        json={"email": random_email(), "password": random_lower_string()},
    )
    assert response.status_code == 200
    assert response.json()["role"] == "member"


def test_metrics_access_by_role(client: TestClient, db: Session) -> None:
    member_headers = authentication_headers_for_role(
        client=client, db=db, role=UserRole.member
    )
    manager_headers = authentication_headers_for_role(
        client=client, db=db, role=UserRole.manager
    )
    member_response = client.get(
        f"{settings.API_V1_STR}/metrics/", headers=member_headers
    )
    assert member_response.status_code == 403

    manager_response = client.get(
        f"{settings.API_V1_STR}/metrics/", headers=manager_headers
    )
    assert manager_response.status_code == 200
    assert "user_count" in manager_response.json()
    assert "item_count" in manager_response.json()


def test_member_can_update_own_profile_but_not_another_user(
    client: TestClient, db: Session
) -> None:
    member_email = random_email()
    member_password = random_lower_string()
    member = crud.create_user(
        session=db,
        user_create=UserCreate(
            email=member_email, password=member_password, role=UserRole.member
        ),
    )
    other_user = crud.create_user(
        session=db,
        user_create=UserCreate(
            email=random_email(), password=random_lower_string(), role=UserRole.member
        ),
    )
    headers = user_authentication_headers(
        client=client, email=member_email, password=member_password
    )

    me_response = client.patch(
        f"{settings.API_V1_STR}/users/me",
        headers=headers,
        json={"full_name": "Updated Member"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["full_name"] == "Updated Member"
    assert member.id is not None
    assert other_user.id is not None

    other_response = client.patch(
        f"{settings.API_V1_STR}/users/{other_user.id}",
        headers=headers,
        json={"full_name": "Hijacked"},
    )
    assert other_response.status_code == 403


def test_invalid_jwt_returns_401(client: TestClient) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/users/me",
        headers={"Authorization": "Bearer not-a-jwt"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Could not validate credentials"
