from typing import Any, ClassVar, override

from django import forms
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from ulid import ULID


class ULIDField(forms.CharField):
    default_error_messages: ClassVar[dict[str, Any]] = {
        "invalid": _("Enter a valid ULID."),
    }

    @override
    def prepare_value(self, value: Any) -> Any:
        if isinstance(value, ULID):
            return str(value)
        return value

    @override
    def to_python(self, value: Any) -> ULID | None:  # type: ignore[override]
        text = super().to_python(value)
        if text in self.empty_values:
            return None
        try:
            return ULID.parse(text)
        except ValueError as err:
            raise ValidationError(
                self.error_messages["invalid"],
                code="invalid",
            ) from err
