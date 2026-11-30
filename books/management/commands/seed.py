from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from books.models import Book


def isbn13(n):
    d = "978000000" + f"{n:03d}"
    check = (10 - sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(d)) % 10) % 10
    return d + str(check)


DATA = [
    ("Introduction to Algorithms", "Cormen, Leiserson, Rivest, Stein", "textbook", "lend", "available", 4),
    ("Operating System Concepts", "Silberschatz, Galvin", "textbook", "lend", "borrowed", 10),
    ("Database System Concepts", "Silberschatz, Korth", "textbook", "swap", "available", 7),
    ("Computer Networks", "Andrew S. Tanenbaum", "textbook", "lend", "reserved", 5),
    ("Clean Code", "Robert C. Martin", "reference", "lend", "available", 1),
    ("The C Programming Language", "Kernighan & Ritchie", "reference", "swap", "available", 2),
    ("Python Crash Course", "Eric Matthes", "reference", "lend", "available", 3),
    ("Discrete Mathematics", "Kenneth Rosen", "textbook", "lend", "available", 7),
    ("GATE CSE Master Guide", "Made Easy Publications", "exam", "swap", "available", 1),
    ("Artificial Intelligence: A Modern Approach", "Russell & Norvig", "textbook", "lend", "borrowed", 4),
    ("Design Patterns", "Gamma, Helm, Johnson, Vlissides", "reference", "lend", "available", 1),
    ("Data Science from Scratch", "Joel Grus", "reference", "swap", "available", 2),
    ("Quantitative Aptitude Handbook", "R. S. Aggarwal", "exam", "lend", "reserved", 3),
    ("Linear Algebra Done Right", "Sheldon Axler", "textbook", "lend", "available", 3),
]


class Command(BaseCommand):
    help = "Load demo users and books (users: asha/ravi/meera, password demo12345)"

    def handle(self, *args, **opts):
        if Book.objects.exists():
            self.stdout.write("Books already exist — skipping seed.")
            return
        users = [User.objects.create_user(n, f"{n}@example.com", "demo12345") for n in ("asha", "ravi", "meera")]
        for i, (t, a, cat, mode, status, ed) in enumerate(DATA):
            Book.objects.create(owner=users[i % 3], title=t, author=a, isbn=isbn13(i + 1), edition=ed,
                                copies=1 + i % 3, category=cat, mode=mode, status=status,
                                condition=["like_new", "good", "worn"][i % 3],
                                description="Clean copy, light highlighting. Great for semester prep.")
        self.stdout.write(self.style.SUCCESS("Seeded 3 users and %d books." % len(DATA)))
