"""共享 fixture：客户端、登录 token、当前用户、环境信息。"""
from __future__ import annotations

import os
import platform
from importlib.metadata import version
from pathlib import Path

import pytest

from client.dummyjson_client import DummyJsonClient

BASE_URL = os.getenv("DUMMYJSON_BASE_URL", "https://dummyjson.com")
USERNAME = "emilys"
PASSWORD = "emilyspass"


def pytest_sessionstart(session):
    """有 --alluredir 时，顺手写入报告的环境信息。"""
    allure_dir = getattr(session.config.option, "allure_report_dir", None)
    if not allure_dir:
        return

    out_dir = Path(allure_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lines = [
        f"OS={platform.platform()}",
        f"Python={platform.python_version()}",
        f"pytest={version('pytest')}",
        f"requests={version('requests')}",
        f"API_BASE_URL={BASE_URL}",
        f"API_USER={USERNAME}",
    ]
    (out_dir / "environment.properties").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def client(base_url):
    c = DummyJsonClient(base_url)
    yield c
    c.close()


@pytest.fixture(scope="session")
def login_response(client):
    """整个会话只登录一次；dummyjson 的 token 有效期约 1 小时，够跑完一轮。"""
    resp = client.login(USERNAME, PASSWORD)
    assert resp.status_code == 200, f"登录失败：{resp.status_code} {resp.text}"
    return resp.json()


@pytest.fixture(scope="session")
def token(login_response):
    return login_response["accessToken"]


@pytest.fixture(scope="session")
def refresh_token(login_response):
    return login_response["refreshToken"]


@pytest.fixture(scope="session")
def current_user(client, token):
    resp = client.me(token)
    assert resp.status_code == 200, f"获取当前用户失败：{resp.status_code} {resp.text}"
    return resp.json()
