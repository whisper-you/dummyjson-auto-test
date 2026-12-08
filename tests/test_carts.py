"""购物车：创建（金额计算）、合并更新、删除标记、404 路径。

dummyjson 的写操作不会落库：创建返回的 id 查不到，更新/删除只体现在响应里。
所以这里断言的是接口"应该返回什么"，而不是"数据库里剩下什么"。
"""
import allure
import pytest

pytestmark = [
    pytest.mark.api,
    allure.epic("dummyjson API"),
    allure.feature("购物车"),
    allure.severity(allure.severity_level.CRITICAL),
]


@pytest.mark.smoke
def test_create_cart_calculates_totals(client):
    price = client.get_product(1).json()["price"]

    resp = client.add_cart(user_id=1, products=[{"id": 1, "quantity": 2}])

    # 这个接口创建成功返回 201，不是常见的 200
    assert resp.status_code == 201
    cart = resp.json()
    assert cart["userId"] == 1
    assert cart["totalProducts"] == 1
    assert cart["totalQuantity"] == 2
    assert cart["total"] == pytest.approx(price * 2, abs=0.01)
    assert cart["discountedTotal"] <= cart["total"]


def test_created_cart_is_simulated_not_persisted(client):
    cart_id = client.add_cart(1, [{"id": 1, "quantity": 2}]).json()["id"]

    # 模拟接口不落库：同一个 id 再查是 404，这是站点设计，不是缺陷
    assert client.get_cart(cart_id).status_code == 404


def test_update_cart_merges_new_products(client):
    before = client.get_cart(1).json()

    resp = client.update_cart(1, [{"id": 1, "quantity": 3}], merge=True)

    assert resp.status_code == 200
    after = resp.json()
    assert after["id"] == 1
    # merge=true 表示在原购物车上追加，数量是"原有 + 3"
    assert after["totalQuantity"] == before["totalQuantity"] + 3


def test_delete_cart_marks_it_deleted(client):
    resp = client.delete_cart(2)

    assert resp.status_code == 200
    body = resp.json()
    assert body["id"] == 2
    assert body["isDeleted"] is True
    assert body["deletedOn"]


def test_update_missing_cart_returns_404(client):
    resp = client.update_cart(999999, [{"id": 1, "quantity": 1}])

    assert resp.status_code == 404
    assert resp.json() == {"message": "Cart with id '999999' not found"}
