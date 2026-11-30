from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from books.models import Book, BookRequest
from .forms import ProfileForm, SignupForm


def signup(request):
    if request.user.is_authenticated:
        return redirect("catalog")
    form = SignupForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome to PageSwap, {user.username}! 📚")
        return redirect("catalog")
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    ctx = {
        "my_books": Book.objects.filter(owner=request.user)[:6],
        "listed": Book.objects.filter(owner=request.user).count(),
        "requests_made": BookRequest.objects.filter(requester=request.user).count(),
    }
    return render(request, "accounts/profile.html", ctx)


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user.profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "accounts/profile_edit.html", {"form": form})
