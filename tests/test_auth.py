"""认证接口：登录换 token、携带 token 访问受保护接口、刷新 token。"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    allure.epic("dummyjson API"),
    allure.feature("认证"),
    allure.severity(allure.severity_level.CRITICAL),
]


@pytest.mark.smoke
def test_login_with_valid_credentials_returns_tokens(client):
    resp = client.login("emilys", "emilyspass")

    assert resp.status_code == 200
    body = resp.json()
    assert body["accessToken"]
    assert body["refreshToken"]
    assert body["username"] == "emilys"


@allure.title("错误凭据应返回 Invalid credentials：{username}")
@pytest.mark.parametrize(
    "username, password",
    [("emilys", "wrong"), ("nobody", "whatever")],
)
def test_login_with_bad_credentials_returns_reason(client, username, password):
    resp = client.login(username, password)

    # 这个接口的错误凭据用 400 + message 表达失败，不是常见的 401
    assert resp.status_code == 400
    assert resp.json() == {"message": "Invalid credentials"}


@pytest.mark.smoke
def test_me_returns_current_user(client, token, current_user):
    resp = client.me(token)

    assert resp.status_code == 200
    assert resp.json() == current_user
    assert current_user["username"] == "emilys"


def test_me_without_token_returns_401(client):
    resp = client.me(None)

    assert resp.status_code == 401
    assert resp.json()["message"] == "Access Token is required"


def test_refresh_returns_new_token_pair(client, refresh_token):
    resp = client.refresh(refresh_token)

    assert resp.status_code == 200
    body = resp.json()
    assert body["accessToken"]
    assert body["refreshToken"]


def test_refresh_with_invalid_token_returns_403(client):
    resp = client.refresh("not-a-real-token")

    assert resp.status_code == 403
    assert resp.json() == {"message": "Invalid refresh token"}
