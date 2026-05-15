# BookHub -- Online Bookstore
### SE369 Software Component Design Project

---

## How to Run

**Requirements:** Python 3.7 or newer (no extra libraries needed)

```bash
python main.py
```

That's it. No installation, no database, no server.

---

## Demo Account

A demo account is pre-loaded when the app starts:

| Field    | Value           |
|----------|-----------------|
| Username | `demo`          |
| Password | `demo123`       |
| Email    | demo@bookhub.com |

---

## What the App Does

BookHub is a command-line online bookstore where customers can:

1. **Register and log in**
2. **Browse books** sorted by title, price, or rating
3. **Browse by category** (categories inside categories)
4. **Add books to cart** with optional gift wrap, discount, or express shipping
5. **Undo cart actions** (add/remove)
6. **Checkout** -- validates cart, chooses payment, places order
7. **Track orders** through states: Pending -> Processing -> Shipped -> Delivered
8. **View the activity log** (every action is recorded)

---

## Project Structure

```
bookhub/
├── main.py                  <- Entry point / UI
├── README.md
└── shop/
    ├── __init__.py
    ├── models.py            <- Book, User (plain data classes)
    ├── catalog.py           <- SINGLETON pattern
    ├── payment.py           <- FACTORY pattern
    ├── notification.py      <- BRIDGE pattern
    ├── product_wrappers.py  <- DECORATOR pattern
    ├── categories.py        <- COMPOSITE pattern
    ├── cart.py              <- COMMAND pattern
    ├── sorting.py           <- STRATEGY pattern
    ├── order.py             <- STATE + OBSERVER patterns
    └── checkout.py          <- CHAIN OF RESPONSIBILITY pattern
```

---

## Design Patterns Used

| # | Pattern                  | File                   | Where it appears              |
|---|--------------------------|------------------------|-------------------------------|
| 1 | Singleton                | catalog.py             | Catalog class                 |
| 2 | Factory                  | payment.py             | PaymentFactory                |
| 3 | Bridge                   | notification.py        | Notifier + MessageFormatter   |
| 4 | Decorator                | product_wrappers.py    | BookDecorator hierarchy       |
| 5 | Composite                | categories.py          | BookCategory + BookItem       |
| 6 | Command                  | cart.py                | AddToCartCommand + history    |
| 7 | Strategy                 | sorting.py             | SortStrategy + BookSorter     |
| 8 | State                    | order.py               | OrderState hierarchy          |
| 9 | Observer                 | order.py               | OrderObserver hierarchy       |
|10 | Chain of Responsibility  | checkout.py            | CheckoutHandler chain         |

---

## Team

| Name            | Student ID  |
|-----------------|-------------|
| Hamza Mahmoud   | 231003751   |
| Mahmoud Khaled  | 231012115   |
| Radwa Ahmed     | 221002964   |
