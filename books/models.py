from django.conf import settings
from django.core.validators import MaxValueValidator, MinLengthValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from .validators import validate_isbn


class Book(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    class Mode(models.TextChoices):
        LEND = "lend", "Lend"
        SWAP = "swap", "Swap"

    class Category(models.TextChoices):
        TEXTBOOK = "textbook", "Textbook"
        REFERENCE = "reference", "Reference manual"
        EXAM = "exam", "Exam guide"

    class Condition(models.TextChoices):
        LIKE_NEW = "like_new", "Like new"
        GOOD = "good", "Good"
        WORN = "worn", "Well-loved"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=200, validators=[MinLengthValidator(2)])
    author = models.CharField(max_length=120, validators=[MinLengthValidator(2)])
    isbn = models.CharField("ISBN", max_length=17, validators=[validate_isbn])
    edition = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(50)])
    copies = models.PositiveSmallIntegerField("Copies available", default=1,
                                              validators=[MinValueValidator(1), MaxValueValidator(20)])
    category = models.CharField(max_length=12, choices=Category.choices, default=Category.TEXTBOOK)
    mode = models.CharField("Exchange type", max_length=5, choices=Mode.choices, default=Mode.LEND)
    condition = models.CharField(max_length=10, choices=Condition.choices, default=Condition.GOOD)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.AVAILABLE)
    description = models.TextField(blank=True, max_length=800)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return f"{self.title} ({self.owner})"

    def get_absolute_url(self):
        return reverse("book_detail", args=[self.pk])

    @property
    def spine_hue(self):
        """Stable colour per title so every book gets its own 'cover'."""
        return (sum(map(ord, self.title)) * 7) % 360


class BookRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="requests")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="book_requests")
    message = models.CharField(max_length=300, validators=[MinLengthValidator(5)])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.requester} → {self.book.title} [{self.status}]"
