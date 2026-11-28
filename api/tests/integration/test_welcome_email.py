import pytest

USER = {"email": "awa@example.com", "password": "MotDePasse123", "name": "Awa", "surname": "Diallo"}
def register(client):
    r = client.post("/api/auth/register", json=USER)
    assert r.status_code == 201, r.json()
    return r

def verify(client, code):
    return client.post("/api/auth/verify-email", json={"email": USER["email"], "code": code})


def test_welcome_email_sent_after_verification(client, db, mailbox):
    register(client)
    assert mailbox.welcome == []  # rien à l'inscription

    _, code = mailbox.verification[-1]
    assert verify(client, code).status_code == 200
    assert mailbox.welcome == [(USER["email"], "Awa")]


def test_no_welcome_email_with_wrong_code(client, db, mailbox):
    register(client)
    _, code = mailbox.verification[-1]
    wrong = "00000" if code != "00000" else "11111"

    assert verify(client, wrong).status_code == 400
    assert mailbox.welcome == []


def test_welcome_email_sent_only_once(client, db, mailbox):
    register(client)
    _, code = mailbox.verification[-1]
    verify(client, code)
    assert verify(client, code).status_code == 400  # code à usage unique
    assert len(mailbox.welcome) == 1


def test_account_is_activated_even_if_welcome_email_fails(client, db, monkeypatch):
    sent = []
    monkeypatch.setattr(
        "app.services.auth_service.send_verification_email",
        lambda email, code: sent.append(code),
    )

    def boom(*args, **kwargs):
        raise OSError("SMTP indisponible")

    monkeypatch.setattr("app.services.email_service.send_email", boom)

    register(client)
    assert verify(client, sent[-1]).status_code == 200

    login = client.post("/api/auth/login", json={"email": USER["email"], "password": USER["password"]})
    assert login.status_code == 200