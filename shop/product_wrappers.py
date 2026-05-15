# ============================================================
#  product_wrappers.py  --  DECORATOR PATTERN
#
#  Why Decorator?
#    A book can have optional add-ons: gift wrap, a discount,
#    or express shipping.  These can be combined freely
#    (gift-wrapped AND discounted).  Without Decorator we
#    would need a subclass for every combination:
#      GiftWrappedDiscountedBook, ExpressGiftWrappedBook, ...
#    That explodes to 2^n subclasses for n features.
#
#    Decorator wraps an existing object with a new one that
#    adds behaviour while still satisfying the same interface.
#    Wrappers can be stacked in any order:
#      BaseBook -> GiftWrapDecorator -> DiscountDecorator
#
#  Classes:
#    BookComponent (ABC), BaseBook (leaf),
#    BookDecorator (abstract wrapper),
#    GiftWrapDecorator, DiscountDecorator, ExpressShippingDecorator
# ============================================================

from abc import ABC, abstractmethod
from .models import Book


class BookComponent(ABC):
    """Component interface -- shared by leaf and all decorators."""

    @abstractmethod
    def get_title(self) -> str:
        pass

    @abstractmethod
    def get_price(self) -> float:
        pass

    @abstractmethod
    def get_description(self) -> str:
        pass


class BaseBook(BookComponent):
    """Leaf -- wraps a raw Book data object."""

    def __init__(self, book: Book):
        self._book = book

    def get_title(self) -> str:
        return self._book.title

    def get_price(self) -> float:
        return self._book.price

    def get_description(self) -> str:
        return f"{self._book.title} by {self._book.author}"


class BookDecorator(BookComponent, ABC):
    """
    Abstract Decorator -- holds a reference to any BookComponent
    and delegates calls to it before (or after) adding its own
    behaviour.
    """

    def __init__(self, component: BookComponent):
        self._component = component

    def get_title(self) -> str:
        return self._component.get_title()

    def get_price(self) -> float:
        return self._component.get_price()

    def get_description(self) -> str:
        return self._component.get_description()


class GiftWrapDecorator(BookDecorator):
    """Adds gift wrapping (+$2.99) and a personal message."""

    GIFT_FEE = 2.99

    def __init__(self, component: BookComponent, message: str = "Happy Reading!"):
        super().__init__(component)
        self._message = message

    def get_price(self) -> float:
        return round(self._component.get_price() + self.GIFT_FEE, 2)

    def get_description(self) -> str:
        return (f"{self._component.get_description()} "
                f"[Gift Wrapped: \"{self._message}\"] (+${self.GIFT_FEE:.2f})")


class DiscountDecorator(BookDecorator):
    """Applies a percentage discount."""

    def __init__(self, component: BookComponent, discount_pct: float):
        super().__init__(component)
        self._pct = discount_pct

    def get_price(self) -> float:
        original = self._component.get_price()
        return round(original * (1 - self._pct / 100), 2)

    def get_description(self) -> str:
        return (f"{self._component.get_description()} "
                f"[{self._pct:.0f}% Discount Applied]")


class ExpressShippingDecorator(BookDecorator):
    """Adds express shipping (+$4.99)."""

    EXPRESS_FEE = 4.99

    def get_price(self) -> float:
        return round(self._component.get_price() + self.EXPRESS_FEE, 2)

    def get_description(self) -> str:
        return (f"{self._component.get_description()} "
                f"[Express Shipping] (+${self.EXPRESS_FEE:.2f})")
