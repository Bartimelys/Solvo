from __future__ import annotations

import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class OrderPage(BasePage):
    @allure.step("Verify orders page is displayed")
    def should_be_open(self) -> None:
        expect(self.page.locator("#create-order-button")).to_be_visible()

    @allure.step("Create order for customer {customer_name}")
    def create_order(self, customer_name: str) -> int:
        self.page.locator("#customer-name").fill(customer_name)
        self.page.locator("#create-order-button").click()
        order_id = self.page.locator("#order-id").inner_text()
        return int(order_id)
