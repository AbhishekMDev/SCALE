import sys


def test_python_version():
    """Verify that SCALE runs on Python 3.14 or newer."""
    assert sys.version_info >= (3, 14)


def test_project_environment():
    """Verify that the Python interpreter is accessible."""
    assert sys.executable is not None
    assert len(sys.executable) > 0
