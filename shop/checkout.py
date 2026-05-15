# ============================================================
#  checkout.py  --  CHAIN OF RESPONSIBILITY PATTERN
#
#  Why Chain of Responsibility?
#    Checkout must pass through several independent checks:
#      1. Cart must not be empty
#      2. User must be logged in
#      3. All items must be in stock
#      4. Order value must meet the minimum
#    Without CoR all of these live in one big function:
#
#      def checkout(cart, user):
#          if cart.is_empty(): ...
#          if user is None: ...
#          for item in cart: if out_of_stock: ...
#          if cart.total() < 5: ...
#          process_payment(...)
#
#    This function grows every time we add a rule.  It is also
#    impossible to reorder or skip steps without editing it.
#    With CoR, each check is its own class; we wire them into a
#    chain once and new rules are just new classes added anywhere
#    in the chain.
#
#  Classes:
#    CheckoutHandler (ABC),
#    CartNotEmptyHandler, UserAuthHandler,
#    StockCheckHandler, MinimumOrderHandler
# ============================================================

from abc import ABC, abstractmethod


class CheckoutHandler(ABC):
    """Handler interface."""

    def __init__(self):
        self._next = None

    def set_next(self, handler):
        """Wire the next handler.  Returns handler for fluent chaining."""
        self._next = handler
        return handler

    @abstractmethod
    def handle(self, cart, user) -> tuple:
        """
        Returns (True, "ok") to continue, or (False, "reason") to stop.
        Concrete handlers call self._forward(cart, user) to pass along.
        """
        pass

    def _forward(self, cart, user) -> tuple:
        if self._next:
            return self._next.handle(cart, user)
        return True, "All checks passed"


class CartNotEmptyHandler(CheckoutHandler):
    def handle(self, cart, user):
        if cart.is_empty():
            return False, "Your cart is empty. Add at least one book before checking out."
        print("  [check 1/4] Cart is not empty ... OK")
        return self._forward(cart, user)


class UserAuthHandler(CheckoutHandler):
    def handle(self, cart, user):
        if user is None:
            return False, "You must be logged in to checkout."
        print(f"  [check 2/4] User authenticated ({user.username}) ... OK")
        return self._forward(cart, user)


class StockCheckHandler(CheckoutHandler):
    def __init__(self, catalog):
        super().__init__()
        self._catalog = catalog

    def handle(self, cart, user):
        for entry in cart.items.values():
            book = self._catalog.get_book(entry["book"].book_id)
            if book and book.stock < entry["quantity"]:
                return (False,
                        f"'{book.title}' has only {book.stock} copies left "
                        f"but you ordered {entry['quantity']}.")
        print("  [check 3/4] All items in stock ... OK")
        return self._forward(cart, user)


class MinimumOrderHandler(CheckoutHandler):
    MINIMUM = 5.00

    def handle(self, cart, user):
        if cart.total() < self.MINIMUM:
            return (False,
                    f"Minimum order amount is ${self.MINIMUM:.2f}. "
                    f"Your cart total is ${cart.total():.2f}.")
        print(f"  [check 4/4] Order total ${cart.total():.2f} meets minimum ... OK")
        return self._forward(cart, user)


def build_checkout_chain(catalog) -> CheckoutHandler:
    """Assemble the chain and return the first handler."""
    h1 = CartNotEmptyHandler()
    h2 = UserAuthHandler()
    h3 = StockCheckHandler(catalog)
    h4 = MinimumOrderHandler()

    h1.set_next(h2).set_next(h3).set_next(h4)
    return h1
