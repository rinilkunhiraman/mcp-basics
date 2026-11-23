
import pytest

from developer_utility import tools


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (10, 20, 30),
        (-10, 5, -5),
        (0, 0, 0),
        (-10, -5, -15),
    ],
)
def test_add(a, b, expected):
    assert tools.add(a, b) == expected


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (20, 10, 10),
        (10, 20, -10),
        (0, 5, -5),
        (-10, -5, -5),
    ],
)
def test_subtract(a, b, expected):
    assert tools.subtract(a, b) == expected


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (10, 20, 200),
        (-10, 5, -50),
        (0, 100, 0),
        (-10, -5, 50),
    ],
)
def test_multiply(a, b, expected):
    assert tools.multiply(a, b) == expected


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (10, 4, 2.5),
        (7, 2, 3.5),
        (-10, 4, -2.5),
        (0, 5, 0.0),
    ],
)
def test_divide(a, b, expected):
    assert tools.divide(a, b) == expected


def test_divide_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        tools.divide(10, 0)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("MCP is interesting", 3),
        ("Hello world", 2),
        ("One", 1),
        ("", 0),
        ("   ", 0),
        ("  multiple   spaces  ", 2),
    ],
)
def test_word_count(text, expected):
    assert tools.word_count(text) == expected
