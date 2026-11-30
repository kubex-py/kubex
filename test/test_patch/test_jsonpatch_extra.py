"""The JSON Patch and JSON Pointer names come from the optional `jsonpatch` extra."""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pydantic_jsonpatcher
import pydantic_jsonpointer
import pytest

from kubex.core import patch as patch_module
from kubex.core.patch import Patch

LIBRARY_NAMES = patch_module._LIBRARY_NAMES

HINT = r"pip install kubex\[jsonpatch\]"


@pytest.mark.parametrize("name", LIBRARY_NAMES)
def test_names_are_the_library_objects(name: str) -> None:
    library = pydantic_jsonpointer if name == "JsonPointer" else pydantic_jsonpatcher
    assert getattr(patch_module, name) is getattr(library, name)


def test_all_lists_every_lazy_name() -> None:
    assert set(LIBRARY_NAMES) <= set(patch_module.__all__)


def test_json_patch_is_a_patch() -> None:
    patch: Patch = patch_module.JsonPatch().add("/a", 1)
    assert patch.content_type_header == "application/json-patch+json"
    assert patch.serialize() == '[{"op":"add","path":"/a","value":1}]'


def test_unknown_attribute() -> None:
    with pytest.raises(AttributeError, match="'kubex.core.patch' has no attribute"):
        getattr(patch_module, "Nope")


@pytest.mark.parametrize("name", LIBRARY_NAMES)
def test_missing_extra(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    # `None` makes the import fail the way a package that isn't installed does.
    monkeypatch.setitem(sys.modules, "pydantic_jsonpatcher", None)
    monkeypatch.setitem(sys.modules, "pydantic_jsonpointer", None)
    with pytest.raises(ImportError, match=HINT):
        getattr(patch_module, name)


def test_missing_extra_in_a_from_import(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "pydantic_jsonpatcher", None)
    with pytest.raises(ImportError, match=HINT):
        from kubex.core.patch import JsonPatch  # noqa: F401


def test_another_missing_module_is_not_reported_as_the_extra(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def broken(name: str) -> None:
        raise ModuleNotFoundError("No module named 'other'", name="other")

    monkeypatch.setattr(patch_module, "import_module", broken)
    with pytest.raises(ModuleNotFoundError, match="No module named 'other'"):
        getattr(patch_module, "JsonPatch")


def test_kubex_imports_and_works_without_the_extra() -> None:
    """In a fresh interpreter, where nothing has imported the libraries yet."""
    code = """
        import sys

        sys.modules["pydantic_jsonpatcher"] = None
        sys.modules["pydantic_jsonpointer"] = None

        import kubex.api
        import kubex.client
        from kubex.core.patch import ApplyPatch, MergePatch, StrategicMergePatch
        from kubex_core.models.metadata import ObjectMetadata

        body = ObjectMetadata(labels={"a": "b"})
        for patch_type in (ApplyPatch, MergePatch, StrategicMergePatch):
            assert patch_type(body).serialize()
        """
    subprocess.run([sys.executable, "-c", textwrap.dedent(code)], check=True)
