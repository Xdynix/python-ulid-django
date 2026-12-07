from django.db import models
from ulid import ULID

from ulid_django.models import ULIDField


class Item(models.Model):
    id = ULIDField(primary_key=True, default=ULID, editable=False)
    name = models.CharField(max_length=100, blank=True)
    etag = ULIDField(default=ULID, blank=True, null=True)

    class Meta:
        indexes = (models.Index(fields=["etag"]),)

    def __str__(self) -> str:
        return f"Item: {self.name or '(blank)'}"


class Note(models.Model):
    id = ULIDField(primary_key=True, default=ULID, editable=False)
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name="notes")
    external_id = ULIDField()

    def __str__(self) -> str:
        return f"Note: {self.external_id}"
