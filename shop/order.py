# ============================================================
#  order.py  --  STATE PATTERN  +  OBSERVER PATTERN
#
#  --- STATE ---
#  Why State?
#    An Order behaves differently depending on its current
#    status.  In "Pending" you can still cancel it; once
#    "Shipped" you cannot.  Without State we write:
#
#      def cancel(self):
#          if self.status == "Pending": ...
#          elif self.status == "Processing": ...
#          elif self.status == "Shipped":
#              raise Exception("Cannot cancel shipped order")
#
#    Every method on Order duplicates this if/elif wall.
#    State moves each status into its own class so Order
#    just delegates: self._state.cancel(self).
#    Adding a new status (e.g. "ReturnRequested") adds one
#    class -- no existing code changes.
#
#  Classes: OrderState (ABC), PendingState, ProcessingState,
#           ShippedState, DeliveredState, Order (context)
#
#  --- OBSERVER ---
#  Why Observer?
#    When an order is placed, THREE things must happen:
#      - Customer gets a confirmation e-mail
#      - Inventory reduces the stock count
#      - Activity log records the event
#    Without Observer we call all three directly from Order,
#    making Order tightly coupled to email, inventory, and
#    logging.  Adding a fourth reaction (e.g. SMS) means
#    editing the Order class itself -- that is fragile.
#    Observer lets Order just fire notify_observers("placed")
#    and each subscriber reacts on its own.
#
#  Classes: OrderObserver (ABC), EmailObserver,
#           InventoryObserver, ActivityLogObserver
# ============================================================

from abc import ABC, abstractmethod
from datetime import datetime


# ===========================================================
#  OBSERVER PATTERN
# ===========================================================

class OrderObserver(ABC):
    @abstractmethod
    def update(self, order, event: str):
        pass


class EmailObserver(OrderObserver):
    """Sends an email when the order changes state."""

    _MESSAGES = {
        "placed": (
            "Order Confirmed!",
            "Thank you for your order. We have received it and are preparing it for you.",
        ),
        "processing": (
            "Your Order is Being Processed",
            "Great news -- your order is now being prepared and will ship soon.",
        ),
        "shipped": (
            "Your Order Has Shipped!",
            "Your books are on their way! Estimated delivery: 3-5 business days.",
        ),
        "delivered": (
            "Order Delivered",
            "Your order has been delivered. Enjoy your books! "
            "Leave a review to help other readers.",
        ),
    }

    def __init__(self, notifier):
        self._notifier = notifier

    def update(self, order, event: str):
        if event in self._MESSAGES:
            subject, body = self._MESSAGES[event]
            full_body = (f"Order #{order.order_id} -- ${order.total:.2f} "
                         f"({order.payment_method})\n{body}")
            self._notifier.send(order.user.email, subject, full_body)


class InventoryObserver(OrderObserver):
    """Reduces book stock when the order is first placed."""

    def __init__(self, catalog):
        self._catalog = catalog

    def update(self, order, event: str):
        if event == "placed":
            for item in order.items:
                self._catalog.reduce_stock(item["book"].book_id, item["quantity"])
                self._catalog.log_action(
                    f"Stock updated: '{item['book'].title}' "
                    f"qty -{item['quantity']}"
                )


class ActivityLogObserver(OrderObserver):
    """Writes every order event to the catalog activity log."""

    def __init__(self, catalog):
        self._catalog = catalog

    def update(self, order, event: str):
        self._catalog.log_action(
            f"Order #{order.order_id} | event='{event}' | "
            f"user='{order.user.username}' | total=${order.total:.2f}"
        )


# ===========================================================
#  STATE PATTERN
# ===========================================================

class OrderState(ABC):
    """State interface -- each concrete state defines its own behaviour."""

    @abstractmethod
    def advance(self, order):
        """Move to the next logical state."""
        pass

    @abstractmethod
    def status_name(self) -> str:
        pass

    @abstractmethod
    def can_cancel(self) -> bool:
        pass


class PendingState(OrderState):
    def advance(self, order):
        order._set_state(ProcessingState())
        order.notify_observers("processing")
        print("  >> Order is now PROCESSING.")

    def status_name(self):
        return "Pending"

    def can_cancel(self):
        return True


class ProcessingState(OrderState):
    def advance(self, order):
        order._set_state(ShippedState())
        order.notify_observers("shipped")
        print("  >> Order has been SHIPPED.")

    def status_name(self):
        return "Processing"

    def can_cancel(self):
        return True


class ShippedState(OrderState):
    def advance(self, order):
        order._set_state(DeliveredState())
        order.notify_observers("delivered")
        print("  >> Order has been DELIVERED.")

    def status_name(self):
        return "Shipped"

    def can_cancel(self):
        return False    # too late to cancel once shipped


class DeliveredState(OrderState):
    def advance(self, order):
        print("  >> Order is already DELIVERED -- no further transitions.")

    def status_name(self):
        return "Delivered"

    def can_cancel(self):
        return False


# ===========================================================
#  ORDER  (context for State  +  subject for Observer)
# ===========================================================

class Order:
    """
    Order is both the State context and the Observable subject.
    It delegates behaviour to the current state object and
    notifies all attached observers when something changes.
    """

    _counter = 0

    def __init__(self, user, items: list, total: float, payment_method: str):
        Order._counter += 1
        self.order_id       = f"ORD-{Order._counter:04d}"
        self.user           = user
        self.items          = items          # list of {book, quantity}
        self.total          = total
        self.payment_method = payment_method
        self.created_at     = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._state         = PendingState()
        self._observers     = []

    # ---- Observer methods ----
    def attach(self, observer: OrderObserver):
        self._observers.append(observer)

    def detach(self, observer: OrderObserver):
        self._observers.remove(observer)

    def notify_observers(self, event: str):
        for obs in self._observers:
            obs.update(self, event)

    # ---- State methods ----
    def _set_state(self, state: OrderState):
        self._state = state

    def advance(self):
        self._state.advance(self)

    def status(self) -> str:
        return self._state.status_name()

    def can_cancel(self) -> bool:
        return self._state.can_cancel()

    # ---- Display ----
    def display(self):
        print(f"\n    Order ID : {self.order_id}")
        print(f"    Date     : {self.created_at}")
        print(f"    Status   : {self.status()}")
        print(f"    Payment  : {self.payment_method}")
        print(f"    Total    : ${self.total:.2f}")
        print(f"    Items    :")
        for item in self.items:
            print(f"             - {item['book'].title}  x{item['quantity']}")
