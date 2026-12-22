import runpy
import sys
from io import BytesIO
from types import ModuleType
from unittest import mock

import pytest
from django.core.exceptions import ImproperlyConfigured

from drf_orjson_renderer import backend
from drf_orjson_renderer.parsers import ORJSONParser


def load_backend(**modules):
    """Run backend.py with the given modules; None means not installed."""
    with mock.patch.dict(sys.modules, modules):
        return runpy.run_path(backend.__file__)["orjson"]


def test_meteorjson_is_preferred_when_both_are_installed():
    meteorjson, orjson = ModuleType("meteorjson"), ModuleType("orjson")
    assert load_backend(meteorjson=meteorjson, orjson=orjson) is meteorjson


def test_orjson_is_used_when_meteorjson_is_not_installed():
    orjson = ModuleType("orjson")
    assert load_backend(meteorjson=None, orjson=orjson) is orjson


def test_helpful_error_when_neither_is_installed():
    with pytest.raises(ImproperlyConfigured, match=r"\[meteorjson\]"):
        load_backend(meteorjson=None, orjson=None)


@pytest.mark.skipif(
    backend.orjson.__name__ != "meteorjson",
    reason="orjson has no fix for CVE-2026-111182",
)
def test_parser_keeps_keys_with_colliding_hashes():
    """A colliding key must not be read as `admin` (CVE-2026-111182)."""
    parser = ORJSONParser()
    parser.parse(BytesIO(b'{"admin":false}'))
    body = b'{"group:tkim2bobgfja6gmln7n":true}'
    assert parser.parse(BytesIO(body)) == {"group:tkim2bobgfja6gmln7n": True}
