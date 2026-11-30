from django.contrib import admin
from .models import Book, BookRequest


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "owner", "status", "mode", "created_at")
    list_filter = ("status", "category", "mode")
    search_fields = ("title", "author", "isbn")


admin.site.register(BookRequest)
