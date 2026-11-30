"""pydantic-jsonpatcher's `JsonPatch` with kubex, which does not depend on it.

The request bodies built from a `JsonPatch` are tested in `test_request_builder`.
"""

from __future__ import annotations

import subprocess
import sys
import textwrap

from pydantic_jsonpatcher import JsonPatch

from kubex.core.patch import Patch


def test_json_patch_is_a_patch() -> None:
    patch: Patch = JsonPatch().add("/a", 1)
    assert patch.content_type_header == "application/json-patch+json"
    assert patch.serialize() == '[{"op":"add","path":"/a","value":1}]'


def test_kubex_imports_without_the_json_patch_libraries() -> None:
    """Every module of kubex, in a fresh interpreter that cannot import the libraries."""
    code = """
        import sys

        # `None` makes the import fail the way a package that isn't installed does.
        sys.modules["pydantic_jsonpatcher"] = None
        sys.modules["pydantic_jsonpointer"] = None

        from importlib import import_module
        from pkgutil import walk_packages

        for name in ("api", "client", "configuration", "core"):
            package = import_module(f"kubex.{name}")
            for module in walk_packages(package.__path__, f"{package.__name__}."):
                import_module(module.name)

        assert "kubex.core.request_builder._patch_body" in sys.modules
        """
    subprocess.run([sys.executable, "-c", textwrap.dedent(code)], check=True)
