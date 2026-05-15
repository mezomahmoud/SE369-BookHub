# ============================================================
#  cart.py  --  COMMAND PATTERN
#
#  Why Command?
#    Users need to undo cart actions (e.g. accidentally added
#    the wrong book).  Without Command, undo means storing a
#    snapshot of the entire cart state before every change --
#    memory-heavy and fragile.
#    Command encapsulates each action (add / remove) as an
#    object with execute() and undo().  CommandHistory stores
#    the executed commands; undo_last() calls the last command's
#    undo() method.  Adding new undoable actions (e.g. apply
#    coupon) just means adding a new Command subclass.
#
#  Roles:
#    Command (ABC)         -- command interface
#    AddToCartCommand      -- concrete command (add)
#    RemoveFromCartCommand -- concrete command (remove)
#    Cart                  -- receiver (holds the cart state)
#    CommandHistory        -- invoker (executes & tracks commands)
# ============================================================

from abc import ABC, abstractmethod
from .models import Book


# ---- Receiver ------------------------------------------------------

class Cart:
    """
    Receiver -- the object that actually changes when a command
    executes.  Commands call add_item() / remove_item() here.
    """

    def __init__(self):
        # items: { book_id -> {"book": Book, "quantity": int, "wrapper": component|None} }
        self.items: dict = {}

    def add_item(self, book: Book, quantity: int = 1, wrapper=None):
        if book.book_id in self.items:
            self.items[book.book_id]["quantity"] += quantity
        else:
            self.items[book.book_id] = {
                "book":     book,
                "quantity": quantity,
                "wrapper":  wrapper,
            }

    def remove_item(self, book_id: str):
        return self.items.pop(book_id.upper(), None)

    def total(self) -> float:
        total = 0.0
        for entry in self.items.values():
            wrapper = entry.get("wrapper")
            if wrapper:
                total += wrapper.get_price() * entry["quantity"]
            else:
                total += entry["book"].price * entry["quantity"]
        return round(total, 2)

    def is_empty(self) -> bool:
        return len(self.items) == 0

    def display(self):
        if self.is_empty():
            print("  Cart is empty.")
            return
        print(f"\n  {'─'*58}")
        print(f"  {'BOOK':<32}  {'QTY':>3}  {'UNIT':>7}  {'SUBTOTAL':>9}")
        print(f"  {'─'*58}")
        for entry in self.items.values():
            book    = entry["book"]
            qty     = entry["quantity"]
            wrapper = entry.get("wrapper")
            unit    = wrapper.get_price() if wrapper else book.price
            print(f"  {book.title[:32]:<32}  {qty:>3}  ${unit:>6.2f}  ${unit*qty:>8.2f}")
        print(f"  {'─'*58}")
        print(f"  {'TOTAL':>47}  ${self.total():>8.2f}")
        print(f"  {'─'*58}")


# ---- Command interface ---------------------------------------------

class Command(ABC):
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def undo(self):
        pass

    @abstractmethod
    def description(self) -> str:
        pass


# ---- Concrete Commands ---------------------------------------------

class AddToCartCommand(Command):
    def __init__(self, cart: Cart, book: Book, quantity: int = 1, wrapper=None):
        self._cart     = cart
        self._book     = book
        self._quantity = quantity
        self._wrapper  = wrapper

    def execute(self):
        self._cart.add_item(self._book, self._quantity, self._wrapper)

    def undo(self):
        entry = self._cart.items.get(self._book.book_id)
        if entry:
            entry["quantity"] -= self._quantity
            if entry["quantity"] <= 0:
                self._cart.remove_item(self._book.book_id)

    def description(self) -> str:
        return f"Add '{self._book.title}' x{self._quantity}"


class RemoveFromCartCommand(Command):
    def __init__(self, cart: Cart, book_id: str, title: str = ""):
        self._cart    = cart
        self._book_id = book_id
        self._title   = title
        self._backup  = None          # saved for undo

    def execute(self):
        self._backup = self._cart.remove_item(self._book_id)

    def undo(self):
        if self._backup:
            self._cart.items[self._book_id] = self._backup

    def description(self) -> str:
        return f"Remove '{self._title or self._book_id}'"


# ---- Invoker -------------------------------------------------------

class CommandHistory:
    """
    Invoker -- executes commands and keeps a stack for undo.
    The Cart (receiver) knows nothing about history.
    """

    def __init__(self):
        self._history: list[Command] = []

    def execute(self, command: Command):
        command.execute()
        self._history.append(command)

    def undo_last(self):
        if not self._history:
            return None
        cmd = self._history.pop()
        cmd.undo()
        return cmd.description()

    def history_list(self) -> list:
        return [cmd.description() for cmd in self._history]
