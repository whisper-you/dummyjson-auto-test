"""dummyjson.com 的接口客户端。

URL 拼接、超时、鉴权头都收在这里，测试文件只表达业务语义。
注意：dummyjson 是模拟接口，POST/PUT/DELETE 的结果不会真正落库。
"""
from __future__ import annotations

from typing import Any

import allure
import requests

TIMEOUT = 40  # 公网接口偶发抖动，给足超时


class DummyJsonClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers["Accept"] = "application/json"

    def close(self) -> None:
        self.session.close()

    @staticmethod
    def _auth_headers(token: str | None) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"} if token else {}

    # ---- 认证 ----

    @allure.step("登录换取 token：{username}")
    def login(self, username: str, password: str) -> requests.Response:
        resp = self.session.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password},
            timeout=TIMEOUT,
        )
        # 登录会顺手下发 cookie；这里清掉，鉴权统一走 Bearer 头。
        # 否则"不带 token"的用例会被残留 cookie 放行，测不出 401。
        self.session.cookies.clear()
        return resp

    @allure.step("用 refreshToken 换发新 token")
    def refresh(self, refresh_token: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/auth/refresh",
            json={"refreshToken": refresh_token},
            timeout=TIMEOUT,
        )

    @allure.step("查询当前登录用户")
    def me(self, token: str | None) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/auth/me",
            headers=self._auth_headers(token),
            timeout=TIMEOUT,
        )

    # ---- 商品 ----

    @allure.step("查询商品列表 limit={limit} skip={skip}")
    def list_products(
        self, limit: int | None = None, skip: int | None = None
    ) -> requests.Response:
        params = {
            key: value
            for key, value in {"limit": limit, "skip": skip}.items()
            if value is not None
        }
        return self.session.get(
            f"{self.base_url}/products", params=params or None, timeout=TIMEOUT
        )

    @allure.step("搜索商品：{query}")
    def search_products(
        self, query: str, limit: int | None = None
    ) -> requests.Response:
        params: dict[str, Any] = {"q": query}
        if limit is not None:
            params["limit"] = limit
        return self.session.get(
            f"{self.base_url}/products/search", params=params, timeout=TIMEOUT
        )

    @allure.step("按分类查询商品：{category}")
    def products_by_category(
        self, category: str, limit: int | None = None
    ) -> requests.Response:
        params = {"limit": limit} if limit is not None else None
        return self.session.get(
            f"{self.base_url}/products/category/{category}",
            params=params,
            timeout=TIMEOUT,
        )

    @allure.step("查询商品 {product_id}")
    def get_product(self, product_id: int) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/products/{product_id}", timeout=TIMEOUT
        )

    # ---- 购物车 ----

    @allure.step("创建购物车：userId={user_id}")
    def add_cart(
        self, user_id: int, products: list[dict[str, Any]]
    ) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/carts/add",
            json={"userId": user_id, "products": products},
            timeout=TIMEOUT,
        )

    @allure.step("查询购物车 {cart_id}")
    def get_cart(self, cart_id: int) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/carts/{cart_id}", timeout=TIMEOUT
        )

    @allure.step("更新购物车 {cart_id}（merge={merge}）")
    def update_cart(
        self, cart_id: int, products: list[dict[str, Any]], merge: bool = True
    ) -> requests.Response:
        return self.session.put(
            f"{self.base_url}/carts/{cart_id}",
            json={"merge": merge, "products": products},
            timeout=TIMEOUT,
        )

    @allure.step("删除购物车 {cart_id}")
    def delete_cart(self, cart_id: int) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/carts/{cart_id}", timeout=TIMEOUT
        )
