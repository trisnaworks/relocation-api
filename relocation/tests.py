import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

from .models import Company, Employee, RelocationCase


def auth(user):
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def staff_user(db):
    return User.objects.create_user("admin", password="pass1234", is_staff=True)


@pytest.fixture
def maria(db):
    company = Company.objects.create(name="Acme")
    user = User.objects.create_user("maria", password="pass1234")
    employee = Employee.objects.create(
        company=company, user=user, full_name="Maria Silva", email="maria@acme.com"
    )
    case = RelocationCase.objects.create(
        employee=employee, origin_country="Brazil", destination_country="Portugal"
    )
    return user, employee, case


def test_login_returns_token(maria):
    response = APIClient().post(
        "/api/token/", {"username": "maria", "password": "pass1234"}
    )
    assert response.status_code == 200
    assert "access" in response.data


def test_unauthenticated_gets_401(db):
    assert APIClient().get("/api/cases/").status_code == 401


def test_employee_sees_only_own_cases(maria):
    user, employee, case = maria
    other = Employee.objects.create(
        company=employee.company, full_name="Joao", email="joao@acme.com"
    )
    RelocationCase.objects.create(
        employee=other, origin_country="Spain", destination_country="Germany"
    )
    response = auth(user).get("/api/cases/")
    assert response.data["count"] == 1
    assert response.data["results"][0]["id"] == case.id


def test_employee_cannot_create_case(maria):
    user, employee, _ = maria
    response = auth(user).post(
        "/api/cases/",
        {"employee": employee.id, "origin_country": "A", "destination_country": "B"},
    )
    assert response.status_code == 403


def test_staff_can_create_case_in_draft(staff_user, maria):
    _, employee, _ = maria
    response = auth(staff_user).post(
        "/api/cases/",
        {"employee": employee.id, "origin_country": "Brazil", "destination_country": "Spain"},
    )
    assert response.status_code == 201
    assert response.data["status"] == "draft"


def test_valid_transition(staff_user, maria):
    _, _, case = maria
    response = auth(staff_user).post(
        f"/api/cases/{case.id}/transition/", {"status": "in_progress"}
    )
    assert response.status_code == 200
    assert response.data["status"] == "in_progress"


def test_invalid_transition_returns_400(staff_user, maria):
    _, _, case = maria
    response = auth(staff_user).post(
        f"/api/cases/{case.id}/transition/", {"status": "completed"}
    )
    assert response.status_code == 400


def test_model_blocks_skipping_steps(maria):
    _, _, case = maria
    with pytest.raises(ValueError):
        case.transition_to("completed")


def test_create_and_list_nested_tasks(staff_user, maria):
    _, _, case = maria
    client = auth(staff_user)
    response = client.post(f"/api/cases/{case.id}/tasks/", {"title": "Apply for visa"})
    assert response.status_code == 201
    assert len(client.get(f"/api/cases/{case.id}/tasks/").data) == 1