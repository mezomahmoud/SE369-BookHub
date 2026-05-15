# ============================================================
#  payment.py  --  FACTORY PATTERN
#
#  Why Factory?
#    The checkout flow needs a Payment object but should not
#    hard-code which type to create.  Without Factory we write:
#
#      if choice == "1": p = CreditCardPayment()
#      elif choice == "2": p = PayPalPayment(email)
#      ...
#
#    This if/elif block must be duplicated everywhere a payment
#    is created, and adding a new method means touching every
#    copy.  Factory centralises creation: one static method
#    maps a key to the right class and passes the right args.
#    Callers only know the abstract Payment interface.
#
#  Classes:
#    Payment (ABC), CreditCardPayment, PayPalPayment,
#    CashOnDelivery, PaymentFactory
# ============================================================

from abc import ABC, abstractmethod


class Payment(ABC):
    """Abstract product -- defines the payment interface."""

    @abstractmethod
    def process(self, amount: float) -> bool:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass


class CreditCardPayment(Payment):
    def process(self, amount: float) -> bool:
        print(f"  Processing credit card payment of ${amount:.2f} ...")
        print("  Credit card charged successfully.")
        return True

    def get_name(self) -> str:
        return "Credit Card"


class PayPalPayment(Payment):
    def __init__(self, email: str = ""):
        self._email = email

    def process(self, amount: float) -> bool:
        print(f"  Processing PayPal payment of ${amount:.2f} "
              f"for {self._email} ...")
        print("  PayPal payment approved.")
        return True

    def get_name(self) -> str:
        return "PayPal"


class CashOnDelivery(Payment):
    def process(self, amount: float) -> bool:
        print(f"  Cash on Delivery selected. ${amount:.2f} due on arrival.")
        return True

    def get_name(self) -> str:
        return "Cash on Delivery"


class PaymentFactory:
    """
    Factory -- maps a string key to a concrete Payment class.
    Adding a new payment method = adding one entry to _registry.
    """

    _registry = {
        "1": (CreditCardPayment, {}),
        "2": (PayPalPayment,     {}),
        "3": (CashOnDelivery,    {}),
    }

    @staticmethod
    def create(choice: str, **kwargs) -> Payment:
        entry = PaymentFactory._registry.get(choice)
        if not entry:
            raise ValueError(f"Unknown payment option: {choice!r}")
        cls, defaults = entry
        params = {**defaults, **kwargs}
        return cls(**params)

    @staticmethod
    def available_options() -> dict:
        labels = {
            "1": "Credit Card",
            "2": "PayPal",
            "3": "Cash on Delivery",
        }
        return labels
