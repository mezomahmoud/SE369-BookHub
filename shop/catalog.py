# ============================================================
#  catalog.py  --  SINGLETON PATTERN
#
#  Why Singleton?
#    The catalog is the single source of truth for all books,
#    users, orders, and the activity log.  If two Catalog
#    objects existed they could hold different data, causing
#    inconsistencies (e.g. stock reduced in one instance but
#    not the other).  Singleton guarantees every part of the
#    app shares the same object.
#
#    Implementation: override __new__ to return the same
#    instance every time.  First call creates it; subsequent
#    calls return the existing one.
# ============================================================

from .models import Book, User


class Catalog:
    """
    Singleton catalog -- one instance holds all data.
    Access it anywhere with:  catalog = Catalog()
    """

    _instance = None        # class-level reference to the single object

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return                  # already set up -- skip
        self._initialized = True

        self._books:  dict[str, Book] = {}
        self._users:  dict[str, User] = {}
        self._orders: list            = []
        self._log:    list[str]       = []

        self._seed_books()

    # ---- book helpers --------------------------------------------------

    def _seed_books(self):
        sample = [
            Book("B001", "Clean Code",               "Robert C. Martin",  35.99, "Programming", 4.8, 25),
            Book("B002", "Design Patterns",           "Gang of Four",      45.00, "Programming", 4.9, 15),
            Book("B003", "The Pragmatic Programmer",  "Hunt & Thomas",     39.99, "Programming", 4.7, 20),
            Book("B004", "Python Crash Course",       "Eric Matthes",      29.99, "Programming", 4.6, 30),
            Book("B005", "Dune",                      "Frank Herbert",     14.99, "Sci-Fi",      4.8, 50),
            Book("B006", "1984",                      "George Orwell",     12.99, "Fiction",     4.7, 40),
            Book("B007", "The Great Gatsby",          "F. Scott Fitzgerald",11.99,"Fiction",     4.3, 35),
            Book("B008", "Brave New World",           "Aldous Huxley",     13.99, "Fiction",     4.5, 28),
            Book("B009", "Atomic Habits",             "James Clear",       18.99, "Self-Help",   4.9, 60),
            Book("B010", "Sapiens",                   "Yuval Noah Harari", 17.99, "Non-Fiction", 4.8, 45),
            Book("B011", "Thinking, Fast and Slow",   "Daniel Kahneman",   16.99, "Non-Fiction", 4.6, 33),
            Book("B012", "The Hitchhiker's Guide",    "Douglas Adams",     11.99, "Sci-Fi",      4.7, 55),
        ]
        for b in sample:
            self._books[b.book_id] = b

    def get_all_books(self) -> list:
        return list(self._books.values())

    def get_book(self, book_id: str):
        return self._books.get(book_id.upper())

    def get_books_by_genre(self, genre: str) -> list:
        return [b for b in self._books.values() if b.genre == genre]

    def reduce_stock(self, book_id: str, qty: int):
        book = self._books.get(book_id.upper())
        if book:
            book.stock = max(0, book.stock - qty)

    # ---- user helpers --------------------------------------------------

    def register_user(self, username: str, password: str, email: str):
        if not username or not password or not email:
            return False, "All fields are required."
        if username in self._users:
            return False, f"Username '{username}' is already taken."
        self._users[username] = User(username, password, email)
        return True, f"Account '{username}' created successfully"

    def login_user(self, username: str, password: str):
        user = self._users.get(username)
        if user and user.password == password:
            return True, user
        return False, None

    # ---- order helpers -------------------------------------------------

    def add_order(self, order):
        self._orders.append(order)

    def get_orders(self) -> list:
        return list(self._orders)

    # ---- activity log --------------------------------------------------

    def log_action(self, message: str):
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._log.append(f"[{timestamp}]  {message}")

    def get_log(self) -> list:
        return list(self._log)
