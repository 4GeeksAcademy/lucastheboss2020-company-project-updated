from fastapi import HTTPException
import pytest
from backend import main
from backend.models import UserCreate, LoginRequest


def test_public_registration_cannot_enter_backoffice(auth_environment):
    payload = UserCreate(email="unapproved@example.com", password="synthetic-password-123")
    registered = main.register_user(payload)
    assert registered["is_active"] is False
    with pytest.raises(HTTPException) as error:
        main.login(LoginRequest(email=payload.email, password=payload.password))
    assert error.value.status_code == 403


def test_approved_account_can_sign_in(auth_environment):
    from backend.approve_user import approve
    payload = UserCreate(email="approved@example.com", password="synthetic-password-123")
    main.register_user(payload)
    approve(payload.email)
    assert main.login(LoginRequest(email=payload.email, password=payload.password)).access_token
