from django.urls import path
from . import views

urlpatterns = [
    path("", views.catalog, name="catalog"),
    path("my-shelf/", views.my_books, name="my_books"),
    path("book/new/", views.book_create, name="book_create"),
    path("book/<int:pk>/", views.book_detail, name="book_detail"),
    path("book/<int:pk>/edit/", views.book_update, name="book_update"),
    path("book/<int:pk>/delete/", views.book_delete, name="book_delete"),
    path("book/<int:pk>/request/", views.request_book, name="request_book"),
    path("request/<int:pk>/<str:action>/", views.respond_request, name="respond_request"),
]
