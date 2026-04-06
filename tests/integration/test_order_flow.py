from __future__ import annotations

import allure
import pytest


@allure.feature("Order processing")
@allure.story("Create order in UI, verify DB status, process via CORBA")
@pytest.mark.integration
@pytest.mark.parametrize(
    ("username", "password", "customer_name"),
    [
        ("operator", "operator_pwd", "Alice Smith"),
        ("manager", "manager_pwd", "Bob Stone"),
    ],
)
def test_order_flow(login_page, order_page, order_repository, corba_client, username, password, customer_name):
    with allure.step("Authorize in the UI"):
        login_page.open()
        login_page.should_be_open()
        login_page.login(username=username, password=password)
        order_page.should_be_open()

    with allure.step("Create a new order in the UI"):
        order_id = order_page.create_order(customer_name=customer_name)

    with allure.step("Verify order is stored in PostgreSQL with status New"):
        assert order_repository.get_order(order_id) is not None
        assert order_repository.get_order_status(order_id) == "New"

    with allure.step("Prepare order via CORBA"):
        corba_client.prepare_order(order_id)

    with allure.step("Verify order status changed to Ready"):
        assert order_repository.get_order_status(order_id) == "Ready"
