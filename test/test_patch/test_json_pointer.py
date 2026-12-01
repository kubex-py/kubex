"""Cases of pydantic-jsonpointer's `JsonPointer` that its own tests don't cover yet.

They came with kubex's former `JsonPointer`; kubex-py/kubex#59 moves them out.
"""

from __future__ import annotations

import pytest
from pydantic import BaseModel, ValidationError
from pydantic_jsonpointer import JsonPointer


class _PointerModel(BaseModel):
    path: JsonPointer


@pytest.mark.parametrize("path", ["no-slash", "/bad~2", 123])
def test_pydantic_rejects_invalid(path: object) -> None:
    with pytest.raises(ValidationError):
        _PointerModel.model_validate({"path": path})


@pytest.mark.parametrize("path", ["/~0~1", "/foo~01"])
def test_accepts_consecutive_escapes(path: str) -> None:
    assert JsonPointer(path) == path
