# ============================================================
#  categories.py  --  COMPOSITE PATTERN
#
#  Why Composite?
#    A catalog has categories that can contain sub-categories
#    (e.g. Technology > Classics).  Without Composite we need
#    different code to iterate leaves vs. composites.
#    Composite lets client code treat a single BookItem and an
#    entire BookCategory identically through CatalogNode.
#
#    Operations like display() and book_count() work
#    recursively: a category delegates to its children, and
#    each child either computes its own value (leaf) or
#    recurses further (composite).
#
#  Classes:
#    CatalogNode (ABC) -- component interface
#    BookItem          -- leaf
#    BookCategory      -- composite
# ============================================================

from abc import ABC, abstractmethod
from .models import Book


class CatalogNode(ABC):
    """Component interface -- shared by leaves and composites."""

    @abstractmethod
    def display(self, indent: int = 0):
        pass

    @abstractmethod
    def book_count(self) -> int:
        pass


class BookItem(CatalogNode):
    """Leaf -- represents a single book in the hierarchy."""

    def __init__(self, book: Book):
        self._book = book

    def display(self, indent: int = 0):
        pad = "  " * indent
        print(f"{pad}  📖  {self._book.title:<32}  "
              f"${self._book.price:>6.2f}  ★ {self._book.rating}")

    def book_count(self) -> int:
        return 1


class BookCategory(CatalogNode):
    """
    Composite -- contains other CatalogNodes (leaves or
    nested categories).  Recursively delegates display() and
    book_count() to its children.
    """

    def __init__(self, name: str, description: str = ""):
        self._name        = name
        self._description = description
        self._children: list[CatalogNode] = []

    def add(self, node: CatalogNode) -> "BookCategory":
        """Fluent -- returns self so callers can chain .add() calls."""
        self._children.append(node)
        return self

    def remove(self, node: CatalogNode):
        self._children.remove(node)

    def display(self, indent: int = 0):
        pad = "  " * indent
        desc = f"  ({self._description})" if self._description else ""
        print(f"{pad}📁  {self._name}{desc}  [{self.book_count()} book(s)]")
        for child in self._children:
            child.display(indent + 1)

    def book_count(self) -> int:
        return sum(child.book_count() for child in self._children)
