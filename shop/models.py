# ============================================================
#  models.py  --  Plain data classes (no design pattern)
#
#  Book and User are simple data containers used across all
#  modules.  Keeping them separate avoids circular imports.
# ============================================================

from dataclasses import dataclass, field


@dataclass
class Book:
    book_id:  str
    title:    str
    author:   str
    price:    float
    genre:    str
    rating:   float
    stock:    int

    def __str__(self):
        return f"{self.title} by {self.author} (${self.price:.2f})"


@dataclass
class User:
    username: str
    password: str
    email:    str
    orders:   list = field(default_factory=list)

    def __str__(self):
        return self.username
