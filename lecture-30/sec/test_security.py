import httpx

def test_auth_requires_token():
    with httpx.Client(
        base_url="http://127.0.0.1:8080", timeout=5.0
    ) as client:
        response = client.get("/auth/me")
    assert response.status_code == 401


# Дополнительные утверждения (вопрос 37): в теле нет сведений о пользователе
def test_auth_no_profile_in_body():
    with httpx.Client(base_url="http://127.0.0.1:8080", timeout=5.0) as client:
        response = client.get("/auth/me")
    body = response.text.lower()
    for field in ("username", "email", "roles", "permissions", "password"):
        assert field not in body
