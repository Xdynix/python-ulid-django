"""Static checks of ULIDField's typing; mypy is the only runner.

Nothing here is called. A coded ``type: ignore`` asserts that mypy reports that
error: strict mode flags the comment as unused once the error stops occurring.
"""

from typing import assert_type
from uuid import UUID

from ulid import ULID

from example.models import Item, Note
from tests.data import ULID_INT, ULID_STR, ULID_UUID, ULID_VALUE
from ulid_django.models import ULIDField


def check_reads(item: Item, note: Note) -> None:
    assert_type(item.id, ULID)
    assert_type(item.pk, ULID)
    assert_type(item.etag, ULID | None)
    assert_type(note.external_id, ULID)
    assert_type(note.item, Item)
    assert_type(note.item_id, ULID)


def check_writes(item: Item, note: Note) -> None:
    item.etag = None
    note.external_id = ULID_VALUE
    note.external_id = ULID_UUID
    note.external_id = ULID_STR
    note.external_id = ULID_INT
    note.external_id = None  # type: ignore[assignment]
    note.external_id = 1.5  # type: ignore[assignment]
    note.external_id = b""  # type: ignore[assignment]


def check_constructor() -> None:
    assert_type(ULIDField(), ULIDField[ULID | UUID | str | int, ULID])
    assert_type(
        ULIDField(null=True),
        ULIDField[ULID | UUID | str | int | None, ULID | None],
    )
    ULIDField(nul=True)  # type: ignore[call-overload]
    ULIDField(blank="yes")  # type: ignore[call-overload]


def check_queries() -> None:
    Item.objects.filter(etag=ULID_VALUE)
    Item.objects.filter(etag=ULID_STR)
    Item.objects.filter(etag=1.5)  # type: ignore[misc]
    assert_type(Item.objects.create(etag=None), Item)
    assert_type(Note.objects.values_list("external_id", flat=True).get(), ULID)
