#!/usr/bin/env python3
"""
BookHub -- Online Bookstore
SE369 Software Component Design Project

Run:
    python main.py

Demo account:  username=demo   password=demo123
"""

from shop.catalog          import Catalog
from shop.payment          import PaymentFactory
from shop.notification     import EmailNotifier, SMSNotifier, PlainTextFormatter, HTMLFormatter
from shop.categories       import BookCategory, BookItem
from shop.product_wrappers import BaseBook, GiftWrapDecorator, DiscountDecorator, ExpressShippingDecorator
from shop.cart             import Cart, AddToCartCommand, RemoveFromCartCommand, CommandHistory
from shop.sorting          import BookSorter, SortByName, SortByPriceAsc, SortByPriceDesc, SortByRating
from shop.order            import Order, EmailObserver, InventoryObserver, ActivityLogObserver
from shop.checkout         import build_checkout_chain


# ---- helpers ---------------------------------------------------------------

SEP = "=" * 56

def banner(title):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)

def prompt(msg):
    return input(f"  {msg}: ").strip()

def menu(title, options: dict):
    print(f"\n  --- {title} ---")
    for k, v in options.items():
        print(f"  [{k}]  {v}")
    return input("\n  Your choice: ").strip()


# ---- main app class --------------------------------------------------------

class BookHubApp:

    def __init__(self):
        self.catalog  = Catalog()           # Singleton
        self.cart     = Cart()
        self.history  = CommandHistory()    # Command invoker
        self.sorter   = BookSorter()        # Strategy context
        self.user     = None                # currently logged-in User

        # Bridge pattern: notifiers with swappable formatters
        self.email_notifier = EmailNotifier(PlainTextFormatter())
        self.sms_notifier   = SMSNotifier(PlainTextFormatter())

        # Chain of Responsibility
        self.checkout_chain = build_checkout_chain(self.catalog)

        # Pre-register demo account
        self.catalog.register_user("demo", "demo123", "demo@bookhub.com")
        self.catalog.log_action("Application started")

    # ---- run loop ----------------------------------------------------------

    def run(self):
        banner("Welcome to BookHub  --  Online Bookstore")
        print("  Tip: demo account  ->  username: demo   password: demo123\n")

        while True:
            status = f"Logged in as: {self.user.username}" if self.user else "Not logged in"
            print(f"\n  ({status})")

            choice = menu("MAIN MENU", {
                "1": "Browse & add books",
                "2": "Browse by category",
                "3": "View cart",
                "4": "Checkout",
                "5": "My orders",
                "6": "Activity log",
                "7": "Register",
                "8": "Login",
                "0": "Exit",
            })

            actions = {
                "1": self._browse,
                "2": self._browse_categories,
                "3": self._view_cart,
                "4": self._checkout,
                "5": self._my_orders,
                "6": self._activity_log,
                "7": self._register,
                "8": self._login,
                "0": None,
            }

            if choice == "0":
                print("\n  Thanks for visiting BookHub!  Goodbye.\n")
                break
            fn = actions.get(choice)
            if fn:
                fn()
            else:
                print("  Invalid option -- try again.")

    # ---- 1. Browse ---------------------------------------------------------

    def _browse(self):
        banner("Browse Books")

        sort_options = {
            "1": ("Title (A-Z)",         SortByName()),
            "2": ("Price low  to high",  SortByPriceAsc()),
            "3": ("Price high to low",   SortByPriceDesc()),
            "4": ("Rating (best first)", SortByRating()),
        }
        print(f"  Current sort: {self.sorter.current_label()}")
        sc = menu("Sort by", {k: v[0] for k, v in sort_options.items()})
        if sc in sort_options:
            self.sorter.set_strategy(sort_options[sc][1])

        books = self.sorter.sort(self.catalog.get_all_books())

        print(f"\n  {'ID':<6}  {'TITLE':<30}  {'PRICE':>7}  {'RATING':>6}  {'STOCK':>5}")
        print(f"  {'-'*58}")
        for b in books:
            print(f"  {b.book_id:<6}  {b.title[:30]:<30}  ${b.price:>6.2f}  "
                  f"{b.rating:>6.1f}  {b.stock:>5}")
        print(f"  {'-'*58}")

        bid = prompt("Enter Book ID to add to cart (or Enter to go back)").upper()
        if not bid:
            return
        book = self.catalog.get_book(bid)
        if not book:
            print("  Book not found.")
            return

        # ---- Decorator options ----
        print(f"\n  Selected: {book.title}  --  ${book.price:.2f}")
        wrapper_choice = menu("Add extras? (Decorator pattern)", {
            "1": "Gift wrap  (+$2.99)",
            "2": "10% discount",
            "3": "Express shipping  (+$4.99)",
            "4": "No extras",
        })

        component = BaseBook(book)
        if wrapper_choice == "1":
            msg = prompt("Gift message (Enter for default)") or "Happy Reading!"
            component = GiftWrapDecorator(component, msg)
        elif wrapper_choice == "2":
            component = DiscountDecorator(component, 10)
        elif wrapper_choice == "3":
            component = ExpressShippingDecorator(component)

        qty_str = prompt("Quantity (Enter for 1)")
        qty = int(qty_str) if qty_str.isdigit() and int(qty_str) > 0 else 1

        cmd = AddToCartCommand(self.cart, book, qty,
                               None if wrapper_choice == "4" else component)
        self.history.execute(cmd)

        uname = self.user.username if self.user else "guest"
        self.catalog.log_action(f"User '{uname}' added '{book.title}' x{qty} to cart")
        print(f"\n  Added '{book.title}' x{qty} to your cart.")

    # ---- 2. Browse by category ---------------------------------------------

    def _browse_categories(self):
        banner("Browse by Category  (Composite Pattern)")

        # Build composite tree
        root = BookCategory("BookHub Catalog", "All available books")

        tech = BookCategory("Technology & Programming")
        tech_classics = BookCategory("Classics", "Essential reads for every developer")
        for b in self.catalog.get_books_by_genre("Programming"):
            if b.title in ("Clean Code", "Design Patterns"):
                tech_classics.add(BookItem(b))
            else:
                tech.add(BookItem(b))
        tech.add(tech_classics)

        fiction = BookCategory("Fiction & Sci-Fi")
        for b in self.catalog.get_books_by_genre("Fiction"):
            fiction.add(BookItem(b))
        for b in self.catalog.get_books_by_genre("Sci-Fi"):
            fiction.add(BookItem(b))

        nonfic = BookCategory("Non-Fiction & Self-Help")
        for b in self.catalog.get_books_by_genre("Non-Fiction"):
            nonfic.add(BookItem(b))
        for b in self.catalog.get_books_by_genre("Self-Help"):
            nonfic.add(BookItem(b))

        root.add(tech).add(fiction).add(nonfic)

        print(f"\n  Total books: {root.book_count()}")
        root.display()
        input("\n  Press Enter to go back...")

    # ---- 3. View cart ------------------------------------------------------

    def _view_cart(self):
        banner("Shopping Cart")
        self.cart.display()

        if self.cart.is_empty():
            return

        choice = menu("Cart actions  (Command pattern)", {
            "1": "Remove an item",
            "2": "Undo last action",
            "3": "View action history",
            "0": "Back",
        })

        if choice == "1":
            bid = prompt("Book ID to remove").upper()
            items = self.cart.items
            if bid in items:
                title = items[bid]["book"].title
                cmd = RemoveFromCartCommand(self.cart, bid, title)
                self.history.execute(cmd)
                print(f"  Removed '{title}' from cart.")
            else:
                print("  That book is not in your cart.")

        elif choice == "2":
            undone = self.history.undo_last()
            if undone:
                print(f"  Undone: {undone}")
            else:
                print("  Nothing to undo.")

        elif choice == "3":
            hist = self.history.history_list()
            print("\n  Cart action history:")
            if hist:
                for i, h in enumerate(hist, 1):
                    print(f"    {i}. {h}")
            else:
                print("    (no actions yet)")

    # ---- 4. Checkout -------------------------------------------------------

    def _checkout(self):
        banner("Checkout  (Chain of Responsibility + Factory + Observer + State)")

        print("\n  Running checkout validation chain...\n")
        ok, msg = self.checkout_chain.handle(self.cart, self.user)

        if not ok:
            print(f"\n  Checkout blocked: {msg}")
            return

        print("\n  All validation checks passed!")
        self.cart.display()

        # Factory: create payment object from user choice
        opts = PaymentFactory.available_options()
        choice = menu("Select payment method  (Factory pattern)", opts)

        try:
            kwargs = {}
            if choice == "2":
                kwargs["email"] = self.user.email
            payment = PaymentFactory.create(choice, **kwargs)
        except ValueError:
            print("  Invalid payment option.")
            return

        total = self.cart.total()
        ok    = payment.process(total)

        if not ok:
            print("  Payment failed. Please try again.")
            return

        # Build order
        items = [{"book": v["book"], "quantity": v["quantity"]}
                 for v in self.cart.items.values()]
        order = Order(self.user, items, total, payment.get_name())

        # Attach observers (Observer pattern)
        order.attach(EmailObserver(self.email_notifier))
        order.attach(InventoryObserver(self.catalog))
        order.attach(ActivityLogObserver(self.catalog))

        # Place the order -- notifies all observers
        order.notify_observers("placed")

        self.catalog.add_order(order)
        self.user.orders.append(order)

        # Reset cart
        self.cart    = Cart()
        self.history = CommandHistory()

        print(f"\n  Order {order.order_id} placed successfully!")
        print(f"  Confirmation sent to {self.user.email}")

        # Demonstrate State transitions
        input("\n  Press Enter to advance order to 'Processing'...")
        order.advance()
        input("  Press Enter to mark as 'Shipped'...")
        order.advance()

    # ---- 5. My orders ------------------------------------------------------

    def _my_orders(self):
        banner("My Orders  (State pattern)")
        if not self.user:
            print("  Please log in first.")
            return
        if not self.user.orders:
            print("  You have no orders yet.")
            return
        for order in self.user.orders:
            order.display()
            if order.can_cancel():
                adv = prompt("Advance order status? [y/n]").lower()
                if adv == "y":
                    order.advance()

    # ---- 6. Activity log ---------------------------------------------------

    def _activity_log(self):
        banner("Activity Log  (Singleton catalog log)")
        log = self.catalog.get_log()
        if not log:
            print("  (empty)")
        else:
            for entry in log[-25:]:
                print(f"  {entry}")
        input("\n  Press Enter to go back...")

    # ---- 7. Register -------------------------------------------------------

    def _register(self):
        banner("Create Account")
        username = prompt("Username")
        password = prompt("Password")
        email    = prompt("Email")

        ok, msg = self.catalog.register_user(username, password, email)
        if ok:
            self.catalog.log_action(f"New account registered: {username}")
            print(f"  {msg}. You can now log in.")
        else:
            print(f"  Registration failed: {msg}")

    # ---- 8. Login ----------------------------------------------------------

    def _login(self):
        banner("Login")
        username = prompt("Username")
        password = prompt("Password")

        ok, user = self.catalog.login_user(username, password)
        if ok:
            self.user = user
            self.catalog.log_action(f"User logged in: {username}")
            print(f"  Welcome back, {username}!")
        else:
            print("  Incorrect username or password.")


# ---- entry point -----------------------------------------------------------

if __name__ == "__main__":
    app = BookHubApp()
    app.run()
