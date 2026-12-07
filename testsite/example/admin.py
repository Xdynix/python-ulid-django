from django.contrib import admin

from example.models import Item, Note


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin[Item]):
    pass


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin[Note]):
    pass
