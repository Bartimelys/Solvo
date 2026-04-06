from __future__ import annotations

import allure
from playwright.sync_api import expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    @allure.step("Open login page")
    def open(self) -> None:
        super().open("/login")

    @allure.step("Login as {username}")
    def login(self, username: str, password: str) -> None:
        self.page.locator("#username").fill(username)
        self.page.locator("#password").fill(password)
        self.page.locator("#login-button").click()

    @allure.step("Verify login page is displayed")
    def should_be_open(self) -> None:
        expect(self.page.locator("#login-button")).to_be_visible()
