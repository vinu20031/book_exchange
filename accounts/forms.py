from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.files.uploadedfile import UploadedFile

from .models import Profile
from .validators import validate_avatar


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    avatar = forms.ImageField(required=False, help_text="Optional · JPG/PNG/WEBP · max 2 MB")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if isinstance(avatar, UploadedFile):
            validate_avatar(avatar)
        return avatar

    def save(self, commit=True):
        user = super().save(commit=True)
        avatar = self.cleaned_data.get("avatar")
        if avatar:
            user.profile.avatar = avatar
            user.profile.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("avatar", "bio", "residence")
        widgets = {"bio": forms.TextInput(attrs={"placeholder": "e.g. M.Tech CSE · loves algorithms"}),
                   "residence": forms.TextInput(attrs={"placeholder": "e.g. Block C, 204"})}

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if isinstance(avatar, UploadedFile):  # only validate NEW uploads
            validate_avatar(avatar)
        return avatar
