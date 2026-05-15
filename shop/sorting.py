# ============================================================
#  sorting.py  --  STRATEGY PATTERN
#
#  Why Strategy?
#    Users want to sort books in different ways: by name,
#    by price (low->high or high->low), or by rating.
#    Without Strategy we would write:
#
#      if sort == "name":
#          books.sort(key=lambda b: b.title)
#      elif sort == "price_asc":
#          books.sort(key=lambda b: b.price)
#      ...
#
#    This block must be duplicated everywhere sorting happens.
#    Adding "Sort by new releases" means touching every copy.
#    Strategy encapsulates each algorithm in its own class.
#    BookSorter holds ONE strategy reference and calls sort()
#    -- no if/elif needed, and adding a new strategy is just
#    adding one class.
#
#  Classes:
#    SortStrategy (ABC), SortByName, SortByPriceAsc,
#    SortByPriceDesc, SortByRating, BookSorter (context)
# ============================================================

from abc import ABC, abstractmethod


class SortStrategy(ABC):
    """Strategy interface -- all concrete algorithms implement this."""

    @abstractmethod
    def sort(self, books: list) -> list:
        pass

    @abstractmethod
    def label(self) -> str:
        pass


class SortByName(SortStrategy):
    def sort(self, books):
        return sorted(books, key=lambda b: b.title.lower())

    def label(self):
        return "Title (A -> Z)"


class SortByPriceAsc(SortStrategy):
    def sort(self, books):
        return sorted(books, key=lambda b: b.price)

    def label(self):
        return "Price (Low -> High)"


class SortByPriceDesc(SortStrategy):
    def sort(self, books):
        return sorted(books, key=lambda b: b.price, reverse=True)

    def label(self):
        return "Price (High -> Low)"


class SortByRating(SortStrategy):
    def sort(self, books):
        return sorted(books, key=lambda b: b.rating, reverse=True)

    def label(self):
        return "Rating (Best First)"


class BookSorter:
    """
    Context -- holds a SortStrategy and delegates sorting to it.
    The UI calls sorter.sort(books) and never cares which algorithm
    is active.  Switch strategy at runtime with set_strategy().
    """

    def __init__(self, strategy: SortStrategy = None):
        self._strategy = strategy or SortByName()

    def set_strategy(self, strategy: SortStrategy):
        self._strategy = strategy

    def sort(self, books: list) -> list:
        return self._strategy.sort(books)

    def current_label(self) -> str:
        return self._strategy.label()
