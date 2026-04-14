import pytest


@pytest.fixture(autouse=True)
def reset_structlog():
    import structlog

    structlog.reset_defaults()
    yield
