from django import forms
from .models import Book, BookRequest
from .validators import normalize_isbn


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ["title", "author", "isbn", "edition", "copies", "category", "mode",
                  "condition", "status", "description"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Introduction to Algorithms", "required": True,
                                            "minlength": 2, "maxlength": 200}),
            "author": forms.TextInput(attrs={"placeholder": "e.g. Cormen, Leiserson, Rivest, Stein",
                                             "required": True, "minlength": 2}),
            "isbn": forms.TextInput(attrs={"placeholder": "978-0-262-03384-8", "required": True,
                                           "pattern": r"[0-9Xx\- ]{10,17}", "id": "id_isbn",
                                           "title": "10 or 13 digits; hyphens allowed"}),
            "edition": forms.NumberInput(attrs={"min": 1, "max": 50}),
            "copies": forms.NumberInput(attrs={"min": 1, "max": 20}),
            "description": forms.Textarea(attrs={"rows": 4, "maxlength": 800,
                                                 "placeholder": "Notes, highlights, which course it suits…"}),
        }

    def clean_title(self):
        t = " ".join(self.cleaned_data["title"].split())
        if not t:
            raise forms.ValidationError("Title cannot be empty.")
        return t

    def clean_author(self):
        a = " ".join(self.cleaned_data["author"].split())
        if not a:
            raise forms.ValidationError("Author cannot be empty.")
        return a

    def clean_isbn(self):
        return normalize_isbn(self.cleaned_data["isbn"])  # stored without hyphens


class BookRequestForm(forms.ModelForm):
    class Meta:
        model = BookRequest
        fields = ["message"]
        labels = {"message": "Message to the owner"}
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "required": True, "minlength": 5, "maxlength": 300,
                                                    "placeholder": "Hi! I'd love to borrow this for my exam prep…"})}

    def clean_message(self):
        m = self.cleaned_data["message"].strip()
        if len(m) < 5:
            raise forms.ValidationError("Please write at least 5 characters.")
        return m
