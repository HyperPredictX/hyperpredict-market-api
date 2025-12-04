# pylint: disable=unused-import

import asyncio
import pytest
import pytest_asyncio
from faker import Faker


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
def faker():
    return Faker()
