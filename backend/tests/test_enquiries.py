import pytest

from app.config import Settings, get_settings
from app.email_service import send_enquiry_notification
from app.models import Enquiry
from app import email_service

VALID_ENQUIRY = {
    "name": "Asha Kumar",
    "company": "Acme Construction",
    "email": "asha@example.com",
    "phone": "+91 98765 43210",
    "requirements": "Mobile crane for rooftop HVAC installation",
    "location": "Pune",
    "details": "Site access is available from the east gate.",
    "website": "",
}


def test_health_endpoint(client):
    http, _ = client
    response = http.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_reports_database_unavailable(client, monkeypatch):
    http, _ = client
    def unavailable(*_args, **_kwargs):
        raise OSError

    monkeypatch.setattr("sqlalchemy.orm.Session.execute", unavailable)
    response = http.get("/health")
    assert response.status_code == 503
    assert response.json() == {"detail": {"status": "ok", "database": "unavailable"}}


def test_submits_and_persists_enquiry(client):
    http, session_factory = client
    response = http.post("/api/enquiries", json=VALID_ENQUIRY)
    assert response.status_code == 201
    assert response.json()["message"] == "Thanks. Your enquiry has been received."
    with session_factory() as session:
        saved = session.get(Enquiry, response.json()["id"])
        assert saved.email == VALID_ENQUIRY["email"]
        assert saved.notification_status == "sent"


def test_invalid_email_is_rejected(client):
    http, _ = client
    response = http.post("/api/enquiries", json={**VALID_ENQUIRY, "email": "not-an-email"})
    assert response.status_code == 422
    assert response.json() == {"detail": "Please check the submitted fields."}


def test_invalid_phone_is_rejected(client):
    http, _ = client
    response = http.post("/api/enquiries", json={**VALID_ENQUIRY, "phone": "call me maybe"})
    assert response.status_code == 422
    assert response.json() == {"detail": "Please check the submitted fields."}


def test_honeypot_is_accepted_without_database_write(client):
    http, session_factory = client
    response = http.post("/api/enquiries", json={**VALID_ENQUIRY, "website": "spam"})
    assert response.status_code == 201
    assert response.json()["id"] == 0
    with session_factory() as session:
        assert session.query(Enquiry).count() == 0


def test_email_failure_keeps_enquiry(client, monkeypatch):
    http, session_factory = client
    monkeypatch.setattr("app.services.enquiry_service.send_enquiry_notification", lambda _enquiry: False)
    response = http.post("/api/enquiries", json=VALID_ENQUIRY)
    assert response.status_code == 201
    with session_factory() as session:
        saved = session.get(Enquiry, response.json()["id"])
        assert saved is not None
        assert saved.notification_status == "failed"


def test_rate_limit_rejects_sixth_enquiry(client):
    http, _ = client
    responses = [http.post("/api/enquiries", json=VALID_ENQUIRY) for _ in range(6)]
    assert [response.status_code for response in responses] == [201] * 5 + [429]


def test_production_settings_reject_example_values(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    for name, value in {
        "DATABASE_URL": "postgresql+psycopg://jumbo:replace-me@localhost:5432/jumbo",
        "ALLOWED_ORIGINS": "http://localhost:5173",
        "SMTP_HOST": "smtp.example.com",
        "SMTP_USERNAME": "replace-me",
        "SMTP_PASSWORD": "replace-me",
        "EMAIL_FROM": "website@example.com",
        "BUSINESS_EMAIL": "business@example.com",
    }.items():
        monkeypatch.setenv(name, value)

    get_settings.cache_clear()
    with pytest.raises(ValueError, match="DATABASE_URL.*ALLOWED_ORIGINS.*SMTP_HOST"):
        get_settings()
    get_settings.cache_clear()


def test_production_settings_allow_smtp_without_auth(monkeypatch):
    for name, value in {
        "APP_ENV": "production",
        "DATABASE_URL": "postgresql+psycopg://db/jumbo",
        "ALLOWED_ORIGINS": "https://jumbo.example.org",
        "SMTP_HOST": "smtp.provider.invalid",
        "EMAIL_FROM": "website@jumbo.example.org",
        "BUSINESS_EMAIL": "business@jumbo.example.org",
        "SMTP_USERNAME": "",
        "SMTP_PASSWORD": "",
    }.items():
        monkeypatch.setenv(name, value)

    get_settings.cache_clear()
    settings = get_settings()
    assert settings.smtp_username == settings.smtp_password == ""
    get_settings.cache_clear()


@pytest.mark.parametrize(("username", "password"), [("mailer-user", ""), ("", "mailer-pass")])
def test_production_settings_reject_incomplete_smtp_auth_pair(monkeypatch, username, password):
    for name, value in {
        "APP_ENV": "production",
        "DATABASE_URL": "postgresql+psycopg://db/jumbo",
        "ALLOWED_ORIGINS": "https://jumbo.example.org",
        "SMTP_HOST": "smtp.provider.invalid",
        "EMAIL_FROM": "website@jumbo.example.org",
        "BUSINESS_EMAIL": "business@jumbo.example.org",
        "SMTP_USERNAME": username,
        "SMTP_PASSWORD": password,
    }.items():
        monkeypatch.setenv(name, value)

    get_settings.cache_clear()
    with pytest.raises(ValueError, match="SMTP_USERNAME and SMTP_PASSWORD must be configured together"):
        get_settings()
    get_settings.cache_clear()


def test_email_notification_skips_login_without_smtp_auth(monkeypatch):
    class FakeSMTP:
        sent_message = False

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return None

        def send_message(self, _message):
            self.sent_message = True

        def login(self, *_args):
            raise AssertionError("SMTP login should be skipped when both credentials are omitted")

    smtp = FakeSMTP()
    monkeypatch.setattr(
        email_service,
        "settings",
        Settings(
            database_url="sqlite://",
            allowed_origins="https://jumbo.example.org",
            smtp_host="smtp.provider.invalid",
            smtp_port=587,
            smtp_username="",
            smtp_password="",
            smtp_use_tls=False,
            email_from="website@jumbo.example.org",
            business_email="business@jumbo.example.org",
            app_env="production",
            log_level="INFO",
        ),
    )
    monkeypatch.setattr(email_service.smtplib, "SMTP", lambda *_args, **_kwargs: smtp)
    enquiry = Enquiry(id=1, name="Asha Kumar", email="asha@example.com", requirements="Crane rental")

    assert send_enquiry_notification(enquiry) is True
    assert smtp.sent_message is True
