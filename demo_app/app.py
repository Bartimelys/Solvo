from __future__ import annotations

from http import HTTPStatus
from http.cookies import SimpleCookie
from typing import Callable
from urllib.parse import parse_qs

from config.settings import AppSettings
from db.order_repository import OrderRepository

VALID_USERS = {
    "operator": "operator_pwd",
    "manager": "manager_pwd",
}

COOKIE_NAME = "order_system_user"


def _html_response(
    start_response: Callable,
    body: str,
    status: HTTPStatus = HTTPStatus.OK,
    headers: list[tuple[str, str]] | None = None,
) -> list[bytes]:
    response_headers = [("Content-Type", "text/html; charset=utf-8")]
    if headers:
        response_headers.extend(headers)
    start_response(f"{status.value} {status.phrase}", response_headers)
    return [body.encode("utf-8")]


def _redirect_response(start_response: Callable, location: str, headers: list[tuple[str, str]] | None = None) -> list[bytes]:
    response_headers = [("Location", location)]
    if headers:
        response_headers.extend(headers)
    start_response(f"{HTTPStatus.FOUND.value} {HTTPStatus.FOUND.phrase}", response_headers)
    return [b""]


def _parse_form(environ: dict) -> dict[str, str]:
    content_length = int(environ.get("CONTENT_LENGTH") or 0)
    payload = environ["wsgi.input"].read(content_length).decode("utf-8")
    parsed = parse_qs(payload)
    return {key: values[0] for key, values in parsed.items()}


def _render_login(error_message: str | None = None) -> str:
    error_block = f'<div id="error-message">{error_message}</div>' if error_message else ""
    return f"""
<!doctype html>
<html lang="en">
<head><meta charset="UTF-8"><title>Order System Login</title></head>
<body>
  <main>
    <h1>Order System</h1>
    {error_block}
    <form method="post" action="/login">
      <label for="username">Username</label>
      <input id="username" name="username" type="text">
      <label for="password">Password</label>
      <input id="password" name="password" type="password">
      <button id="login-button" type="submit">Login</button>
    </form>
  </main>
</body>
</html>
"""


def _render_orders(username: str, created_order_id: int | None = None) -> str:
    created_order_block = ""
    if created_order_id is not None:
        created_order_block = f'<section id="created-order"><span id="order-id">{created_order_id}</span></section>'
    return f"""
<!doctype html>
<html lang="en">
<head><meta charset="UTF-8"><title>Orders</title></head>
<body>
  <main>
    <h1>Orders</h1>
    <p id="logged-user">{username}</p>
    <form method="post" action="/orders">
      <label for="customer-name">Customer name</label>
      <input id="customer-name" name="customer_name" type="text">
      <button id="create-order-button" type="submit">Create order</button>
    </form>
    {created_order_block}
  </main>
</body>
</html>
"""


def _get_username(environ: dict) -> str | None:
    raw_cookie = environ.get("HTTP_COOKIE", "")
    cookie = SimpleCookie()
    cookie.load(raw_cookie)
    if COOKIE_NAME not in cookie:
        return None
    return cookie[COOKIE_NAME].value


def create_app(settings: AppSettings, order_repository: OrderRepository):
    def application(environ: dict, start_response: Callable) -> list[bytes]:
        path = environ.get("PATH_INFO", "/")
        method = environ.get("REQUEST_METHOD", "GET").upper()

        if path == "/":
            return _redirect_response(start_response, "/login")

        if path == "/login" and method == "GET":
            return _html_response(start_response, _render_login())

        if path == "/login" and method == "POST":
            form_data = _parse_form(environ)
            username = form_data.get("username", "")
            password = form_data.get("password", "")
            if VALID_USERS.get(username) == password:
                cookie = SimpleCookie()
                cookie[COOKIE_NAME] = username
                cookie[COOKIE_NAME]["path"] = "/"
                headers = [("Set-Cookie", cookie.output(header="").strip())]
                return _redirect_response(start_response, "/orders", headers=headers)
            return _html_response(start_response, _render_login(error_message="Invalid credentials"), status=HTTPStatus.UNAUTHORIZED)

        if path == "/orders":
            username = _get_username(environ)
            if username is None:
                return _redirect_response(start_response, "/login")
            if method == "GET":
                return _html_response(start_response, _render_orders(username=username))
            if method == "POST":
                form_data = _parse_form(environ)
                customer_name = form_data.get("customer_name", "")
                created_order_id = order_repository.create_order(customer_name=customer_name, status="New")
                return _html_response(start_response, _render_orders(username=username, created_order_id=created_order_id))

        start_response(f"{HTTPStatus.NOT_FOUND.value} {HTTPStatus.NOT_FOUND.phrase}", [("Content-Type", "text/plain; charset=utf-8")])
        return [b"Not Found"]

    return application
