# Mini-framework for order processing integration tests

Прототип покрывает интеграционный сценарий:

1. Авторизация в UI.
2. Создание заказа.
3. Проверка записи в PostgreSQL со статусом `New`.
4. Инициирование подготовки заказа через CORBA.
5. Проверка смены статуса на `Ready`.

## Стек

- Python 3.10+
- Pytest
- Playwright
- PostgreSQL
- Allure
- omniORBpy для реального ORB/CORBA-подключения

## Структура проекта

- `config/` - загрузка настроек окружения.
- `demo_app/` - локальное demo-приложение, используемое как UI-стенд.
- `pages/` - Page Object Model.
- `db/` - DB-клиент и repository-слой.
- `corba/` - CORBA-адаптеры и IDL-контракт.
- `tests/` - интеграционные сценарии и фикстуры.
- `.github/workflows/github-actions.yml` - CI-пайплайн.

## Слои

- UI layer: `pages/login_page.py`, `pages/order_page.py`
- Data access layer: `db/db_client.py`, `db/order_repository.py`
- Integration layer: `corba/corba_client.py`

## Запуск локально

1. Поднять PostgreSQL.
2. Создать и активировать виртуальное окружение.
3. Установить зависимости:

```bash
pip install -r requirements.txt
playwright install chromium
```

Для подключения к настоящему CORBA-стенду дополнительно поставить:

```bash
pip install omniORBpy
```

4. Настроить переменные окружения по `.env.example`.
5. Запустить тесты:

```bash
pytest --alluredir=allure-results
```

6. Построить отчет Allure:

```bash
allure serve allure-results
```

## CORBA / ORB

В качестве Python-библиотеки для подключения к ORB использован `omniORBpy`. В репозитории добавлен пример IDL-контракта: [corba/idl/order_service.idl](/home/barti/PycharmProjects/PythonProject/corba/idl/order_service.idl).

Пример фикстуры для реального подключения к ORB:

```python
import pytest
from omniORB import CORBA

from corba.corba_client import OmniOrbCorbaClient


@pytest.fixture(scope="session")
def orb():
    orb_instance = CORBA.ORB_init([], CORBA.ORB_ID)
    yield orb_instance
    orb_instance.destroy()


@pytest.fixture
def corba_client(orb):
    ior = "IOR:010000001d00000049444c3a4f72646572732f4f7264657250726f636573736f723a312e3000000000010000000000000074"
    return OmniOrbCorbaClient(orb=orb, ior=ior)
```

Если на стенде используется компиляция IDL в Python-stub'ы, типовой шаг выглядит так:

```bash
omniidl -bpython corba/idl/order_service.idl
```

В самом тестовом прогоне используется `FakeCorbaClient`: он имитирует удаленный вызов и меняет статус заказа через repository-слой, но оставляет реальную точку расширения под подключение к настоящему ORB.

## Allure

- Основные действия обернуты в `allure.step`.
- При падении UI-теста автоматически прикладывается screenshot.

## CI/CD

GitHub Actions workflow:

- поднимает PostgreSQL service container;
- ставит зависимости и браузер Chromium;
- запускает `pytest --alluredir=allure-results`;
- публикует `allure-results` и сгенерированный `allure-report` как артефакты.
