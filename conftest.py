from __future__ import annotations

import socket
import threading
from contextlib import closing

import allure
import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
from wsgiref.simple_server import make_server

from config.settings import AppSettings, load_settings
from corba.corba_client import FakeCorbaClient
from db.db_client import DBClient
from db.order_repository import OrderRepository
from demo_app.app import create_app
from pages.login_page import LoginPage
from pages.order_page import OrderPage


def _get_free_port() -> int:
    with closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="session")
def settings() -> AppSettings:
    load_dotenv()
    current = load_settings()
    return AppSettings(
        base_url=f"http://127.0.0.1:{_get_free_port()}",
        headless=current.headless,
        postgres_host=current.postgres_host,
        postgres_port=current.postgres_port,
        postgres_db=current.postgres_db,
        postgres_user=current.postgres_user,
        postgres_password=current.postgres_password,
        secret_key=current.secret_key,
    )


@pytest.fixture(scope="session")
def db_client(settings: AppSettings):
    client = DBClient(settings.db_config)
    yield client
    client.close()


@pytest.fixture(scope="session")
def order_repository(db_client: DBClient):
    repository = OrderRepository(db_client)
    repository.create_schema()
    yield repository


@pytest.fixture
def clean_orders(order_repository: OrderRepository):
    order_repository.truncate()
    yield


@pytest.fixture(scope="session")
def app_server(settings: AppSettings, order_repository: OrderRepository):
    app = create_app(settings=settings, order_repository=order_repository)
    host = "127.0.0.1"
    port = int(settings.base_url.rsplit(":", 1)[1])
    server = make_server(host, port, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield
    server.shutdown()
    thread.join(timeout=5)


@pytest.fixture
def page(settings: AppSettings, app_server, clean_orders):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=settings.headless)
        page = browser.new_page()
        yield page
        browser.close()


@pytest.fixture
def login_page(page, settings: AppSettings):
    return LoginPage(page=page, base_url=settings.base_url)


@pytest.fixture
def order_page(page, settings: AppSettings):
    return OrderPage(page=page, base_url=settings.base_url)


@pytest.fixture
def corba_client(order_repository: OrderRepository):
    return FakeCorbaClient(order_repository=order_repository)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or report.passed:
        return
    page = item.funcargs.get("page")
    if page is None:
        return
    screenshot = page.screenshot()
    allure.attach(
        screenshot,
        name=f"{item.name}-failure",
        attachment_type=allure.attachment_type.PNG,
    )
