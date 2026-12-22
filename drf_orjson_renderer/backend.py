"""
Selects the JSON library used by the renderer and the parser.

Neither library is a hard dependency; users choose one by installing an extra:

    pip install "drf_orjson_renderer[meteorjson]"
    pip install "drf_orjson_renderer[orjson]"

meteorjson is a fork of orjson with the same API. If both are installed
meteorjson is used, because orjson is often present only as a dependency of
some other package and has unpatched vulnerabilities.

Import `orjson` from this module to get whichever library is in use.
"""

from django.core.exceptions import ImproperlyConfigured


__all__ = ["orjson"]


try:
    import meteorjson as orjson  # type: ignore[import-not-found]
except ModuleNotFoundError as meteorjson_error:
    # Don't hide a meteorjson that is installed but broken.
    if meteorjson_error.name != "meteorjson":
        raise
    try:
        import orjson  # type: ignore[import-not-found,no-redef]
    except ModuleNotFoundError as orjson_error:
        if orjson_error.name != "orjson":
            raise
        raise ImproperlyConfigured(
            "drf_orjson_renderer needs a JSON library. Install "
            '"drf_orjson_renderer[meteorjson]" (recommended, requires '
            'Python 3.10+) or "drf_orjson_renderer[orjson]".'
        ) from orjson_error
