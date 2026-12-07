from typing import TYPE_CHECKING, Any, cast, override
from uuid import UUID

from django.core.exceptions import ValidationError
from django.db import models
from django.db.backends.base.base import BaseDatabaseWrapper
from django.forms import ChoiceField, Field
from django.utils.translation import gettext_lazy as _
from ulid import ULID

from ulid_django.forms import ULIDField as ULIDFormField

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from typing import Literal, TypedDict, Unpack, overload

    from django.utils.functional import _StrOrPromise

    # typing.TypeVar takes `default` only from Python 3.13, and typing_extensions
    # is not a runtime dependency.
    from typing_extensions import TypeVar, deprecated

    # django-stubs ships this as FieldInitKwargs only from 6.1.3.
    class _FieldKwargs(TypedDict, total=False):
        unique: bool
        blank: bool
        db_index: bool
        default: Any
        editable: bool
        serialize: bool
        unique_for_date: str | None
        unique_for_month: str | None
        unique_for_year: str | None
        choices: Any
        help_text: _StrOrPromise
        db_column: str | None
        db_tablespace: str | None
        auto_created: bool
        validators: Iterable[Any]
        error_messages: Mapping[str, Any] | None
        db_comment: str | None

    _ST = TypeVar("_ST", contravariant=True, default=ULID | UUID | str | int)
    _GT = TypeVar("_GT", covariant=True, default=ULID)
    _ULIDFieldBase = models.UUIDField[_ST, _GT]
else:
    from typing import TypeVar

    _ST = TypeVar("_ST", contravariant=True)
    _GT = TypeVar("_GT", covariant=True)

    # Django fields are not subscriptable without django_stubs_ext.monkeypatch().
    class _ULIDFieldBase(models.UUIDField):
        def __class_getitem__(cls, _item: Any) -> type:
            return cls


# Subscripting the base is what binds the parameters to Field.__get__: via
# Generic the descriptor still yields Any. The self-annotated overload gives the
# null=True types, which neither a type checker without the mypy plugin nor the
# plugin before django-stubs 6.1.3 widens on its own.
class ULIDField(_ULIDFieldBase[_ST, _GT]):
    """Django model field for ULID type.

    Check below for more details:

    - https://github.com/ulid/spec
    - https://github.com/mdomke/python-ulid
    """

    # django-stubs before 6.1.3 types `pk` and foreign key attributes from these
    # two; later versions declare neither, hence unused-ignore.
    _pyi_private_set_type: (  # type: ignore[assignment, unused-ignore]
        ULID | UUID | str | int
    )
    _pyi_private_get_type: ULID  # type: ignore[assignment, unused-ignore]
    _pyi_lookup_exact_type: ULID | UUID | str | int  # type: ignore[assignment]

    if TYPE_CHECKING:

        @overload
        def __init__(
            self,
            verbose_name: _StrOrPromise | None = None,
            *,
            name: str | None = None,
            null: Literal[False] = False,
            primary_key: bool = False,
            max_length: int | None = None,
            db_default: Any = ...,
            **kwargs: Unpack[_FieldKwargs],
        ) -> None: ...
        @overload
        def __init__(
            self: "ULIDField[ULID | UUID | str | int | None, ULID | None]",
            verbose_name: _StrOrPromise | None = None,
            *,
            name: str | None = None,
            null: Literal[True],
            primary_key: bool = False,
            max_length: int | None = None,
            db_default: Any = ...,
            **kwargs: Unpack[_FieldKwargs],
        ) -> None: ...
        @overload
        @deprecated(
            "`null` must be a literal `True` or `False` "
            "for the field type to be inferred"
        )
        def __init__(
            self,
            verbose_name: _StrOrPromise | None = None,
            *,
            name: str | None = None,
            null: bool,
            primary_key: bool = False,
            max_length: int | None = None,
            db_default: Any = ...,
            **kwargs: Unpack[_FieldKwargs],
        ) -> None: ...
        def __init__(self, *args: Any, **kwargs: Any) -> None: ...

    description = _("Universally unique lexicographically sortable identifier")

    @override
    def to_python(self, value: Any) -> ULID | None:
        if value is None or isinstance(value, ULID):
            return value
        try:
            if isinstance(value, str) and len(value) == 26:
                return ULID.from_str(value)
            else:
                value = super().to_python(value)
                return ULID.from_uuid(value)
        except (ValueError, ValidationError) as err:
            raise ValidationError(
                _("%(value)r is not a valid ULID."),
                code="invalid",
                params={"value": value},
            ) from err

    def from_db_value(
        self,
        value: Any,
        _expression: Any,
        _connection: BaseDatabaseWrapper,
    ) -> ULID | None:
        return self.to_python(value)

    @override
    def get_prep_value(self, value: Any) -> UUID | None:
        value = super().get_prep_value(value)
        value = self.to_python(value)
        if value is None:
            return value
        return cast(UUID, value.to_uuid())

    @override
    def get_db_prep_value(
        self,
        value: Any,
        connection: BaseDatabaseWrapper,
        prepared: bool = False,
    ) -> Any:
        value = self.get_prep_value(value)
        return super().get_db_prep_value(value, connection, prepared)

    @override
    def formfield(
        self,
        form_class: type[Field] | None = None,
        choices_form_class: type[ChoiceField] | None = None,
        **kwargs: Any,
    ) -> Field | None:
        return super().formfield(
            form_class=form_class or ULIDFormField,
            choices_form_class=choices_form_class,
            **kwargs,
        )
