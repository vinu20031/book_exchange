from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookForm, BookRequestForm
from .models import Book, BookRequest

PER_PAGE = 6


def catalog(request):
    books = Book.objects.select_related("owner", "owner__profile")
    q = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    status = request.GET.get("status", "")
    if q:
        books = books.filter(Q(title__icontains=q) | Q(author__icontains=q) | Q(isbn__icontains=q.replace("-", "")))
    if category in Book.Category.values:
        books = books.filter(category=category)
    if status in Book.Status.values:
        books = books.filter(status=status)

    paginator = Paginator(books, PER_PAGE)
    # get_page() safely handles non-integer, negative and out-of-range values
    page_obj = paginator.get_page(request.GET.get("page"))
    raw = request.GET.get("page")
    if raw and raw != str(page_obj.number):
        messages.info(request, f"That page doesn't exist — showing page {page_obj.number}.")

    params = request.GET.copy()
    params.pop("page", None)
    qs = params.urlencode()
    return render(request, "books/catalog.html", {
        "page_obj": page_obj,
        "page_range": list(paginator.get_elided_page_range(page_obj.number, on_each_side=1, on_ends=1)),
        "ellipsis": paginator.ELLIPSIS,
        "qs": qs + "&" if qs else "",
        "q": q, "category": category, "status": status,
        "categories": Book.Category.choices, "statuses": Book.Status.choices,
        "stats": {"books": Book.objects.count(),
                  "available": Book.objects.filter(status=Book.Status.AVAILABLE).count(),
                  "members": User.objects.count()},
        "filtered": bool(q or category or status),
    })


def _render_detail(request, book, request_form=None):
    user = request.user
    is_owner = user.is_authenticated and book.owner_id == user.id
    has_pending = user.is_authenticated and book.requests.filter(requester=user, status="pending").exists()
    return render(request, "books/book_detail.html", {
        "book": book, "is_owner": is_owner, "has_pending": has_pending,
        "can_request": user.is_authenticated and not is_owner and book.status == Book.Status.AVAILABLE and not has_pending,
        "request_form": request_form or BookRequestForm(),
        "incoming": book.requests.select_related("requester", "requester__profile") if is_owner else None,
    })


def book_detail(request, pk):
    return _render_detail(request, get_object_or_404(Book.objects.select_related("owner", "owner__profile"), pk=pk))


@login_required
def book_create(request):
    form = BookForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, "Your book is now on the shelf! 🎉")
        return redirect(book)
    return render(request, "books/book_form.html", {"form": form, "heading": "List a book"})


@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        raise PermissionDenied
    form = BookForm(request.POST or None, instance=book)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Listing updated.")
        return redirect(book)
    return render(request, "books/book_form.html", {"form": form, "heading": "Edit listing", "book": book})


@login_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner != request.user:
        raise PermissionDenied
    if request.method == "POST":
        book.delete()
        messages.success(request, "Listing deleted.")
        return redirect("my_books")
    return render(request, "books/book_confirm_delete.html", {"book": book})


@login_required
@require_POST
def request_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner == request.user:
        messages.error(request, "You can't request your own book.")
        return redirect(book)
    if book.status != Book.Status.AVAILABLE:
        messages.error(request, "This book isn't available right now.")
        return redirect(book)
    if book.requests.filter(requester=request.user, status="pending").exists():
        messages.info(request, "You already have a pending request for this book.")
        return redirect(book)
    form = BookRequestForm(request.POST)
    if form.is_valid():
        req = form.save(commit=False)
        req.book, req.requester = book, request.user
        req.save()
        messages.success(request, "Request sent! The owner will review it.")
        return redirect(book)
    return _render_detail(request, book, form)


@login_required
@require_POST
def respond_request(request, pk, action):
    req = get_object_or_404(BookRequest.objects.select_related("book"), pk=pk)
    if req.book.owner != request.user:
        raise PermissionDenied
    if req.status != BookRequest.Status.PENDING or action not in ("accept", "decline"):
        messages.error(request, "That request can't be changed.")
        return redirect("my_books")
    if action == "accept":
        req.status = BookRequest.Status.ACCEPTED
        req.book.status = Book.Status.RESERVED
        req.book.save()
        messages.success(request, f"Reserved for {req.requester.username}.")
    else:
        req.status = BookRequest.Status.DECLINED
        messages.info(request, "Request declined.")
    req.save()
    return redirect("my_books")


@login_required
def my_books(request):
    return render(request, "books/my_books.html", {
        "books": Book.objects.filter(owner=request.user),
        "incoming": BookRequest.objects.filter(book__owner=request.user, status="pending")
                    .select_related("book", "requester", "requester__profile"),
        "outgoing": BookRequest.objects.filter(requester=request.user).select_related("book", "book__owner"),
    })
