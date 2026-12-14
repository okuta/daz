import platform

import pytest

import daz


def pytest_addoption(parser):
    # CI specifies the mode. Local runs default to the platform's usual mode.
    arm64 = platform.machine().lower() in ('aarch64', 'arm64')
    parser.addoption('--controls', choices=('independent', 'shared'),
                     default='shared' if arm64 else 'independent',
                     help='Expected DAZ and FTZ controls for this test run')


def pytest_configure(config):
    # Run all portable tests plus the specified hardware contract.
    mode = config.getoption('controls')
    config.addinivalue_line('python_files', mode + '.py')


@pytest.fixture(autouse=True)
def reset_modes():
    with daz.DAZ(False, False):
        yield
