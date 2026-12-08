"""商品查询：分页、搜索、按分类过滤、单条查询与 404。"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    allure.epic("dummyjson API"),
    allure.feature("商品查询"),
    allure.severity(allure.severity_level.NORMAL),
]


@pytest.mark.smoke
def test_list_products_honors_pagination(client):
    resp = client.list_products(limit=5, skip=10)

    assert resp.status_code == 200
    body = resp.json()
    assert body["limit"] == 5
    assert body["skip"] == 10
    assert len(body["products"]) == 5
    assert body["total"] >= 15

    ids = [product["id"] for product in body["products"]]
    assert len(ids) == len(set(ids))


def test_consecutive_pages_do_not_overlap(client):
    first_page = client.list_products(limit=5, skip=0).json()["products"]
    second_page = client.list_products(limit=5, skip=5).json()["products"]

    assert {p["id"] for p in first_page}.isdisjoint({p["id"] for p in second_page})


def test_search_returns_matching_products(client):
    resp = client.search_products("essence")

    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] >= 1
    # 站点数据里标题含 Essence 的正是 1 号商品
    assert any(product["id"] == 1 for product in body["products"])


def test_products_by_category_only_contain_that_category(client):
    resp = client.products_by_category("smartphones", limit=3)

    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] > 0
    assert 1 <= len(body["products"]) <= 3
    assert all(p["category"] == "smartphones" for p in body["products"])


@pytest.mark.smoke
def test_get_product_returns_expected_fields(client):
    resp = client.get_product(1)

    assert resp.status_code == 200
    product = resp.json()
    assert product["id"] == 1
    for field in ("title", "price", "category", "stock"):
        assert field in product


def test_missing_product_returns_404(client):
    resp = client.get_product(999999)

    assert resp.status_code == 404
    assert resp.json() == {"message": "Product with id '999999' not found"}
