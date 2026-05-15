# ============================================================
#  notification.py  --  BRIDGE PATTERN
#
#  Why Bridge?
#    We need to send notifications via Email OR SMS, and each
#    message can be formatted as plain text OR HTML.  Without
#    Bridge we would need EmailPlainNotifier, EmailHTMLNotifier,
#    SMSPlainNotifier, SMSHTMLNotifier -- 2x2 = 4 classes, and
#    adding one channel or one format doubles the count again.
#
#    Bridge separates the two dimensions into independent
#    hierarchies joined by a reference:
#
#      Abstraction  (Notifier)         -- what channel to use
#      Implementor  (MessageFormatter) -- how to format the text
#
#    Notifier holds a formatter and delegates formatting to it.
#    Any Notifier works with any Formatter at runtime.
#
#  Classes:
#    MessageFormatter (ABC), PlainTextFormatter, HTMLFormatter
#    Notifier (ABC),         EmailNotifier,      SMSNotifier
# ============================================================

from abc import ABC, abstractmethod


# ---- Implementor hierarchy -----------------------------------------

class MessageFormatter(ABC):
    """Implementor -- defines how a message is formatted."""

    @abstractmethod
    def format(self, subject: str, body: str) -> str:
        pass


class PlainTextFormatter(MessageFormatter):
    def format(self, subject: str, body: str) -> str:
        return (
            f"Subject : {subject}\n"
            f"{'─' * 40}\n"
            f"{body}\n"
        )


class HTMLFormatter(MessageFormatter):
    def format(self, subject: str, body: str) -> str:
        return (
            f"<html><body>"
            f"<h2>{subject}</h2>"
            f"<p>{body}</p>"
            f"</body></html>"
        )


# ---- Abstraction hierarchy -----------------------------------------

class Notifier(ABC):
    """
    Abstraction -- holds a reference to a MessageFormatter
    (the implementor) and delegates formatting to it.
    """

    def __init__(self, formatter: MessageFormatter):
        self._formatter = formatter

    def set_formatter(self, formatter: MessageFormatter):
        """Swap formatter at runtime -- no subclassing required."""
        self._formatter = formatter

    @abstractmethod
    def send(self, recipient: str, subject: str, body: str):
        pass


class EmailNotifier(Notifier):
    def send(self, recipient: str, subject: str, body: str):
        message = self._formatter.format(subject, body)
        print(f"\n  [EMAIL to {recipient}]")
        for line in message.splitlines():
            print(f"  {line}")


class SMSNotifier(Notifier):
    def send(self, recipient: str, subject: str, body: str):
        # SMS strips HTML and keeps it short
        message = self._formatter.format(subject, body)
        snippet = message.replace("<html>","").replace("</html>","") \
                         .replace("<body>","").replace("</body>","") \
                         .replace("<h2>","").replace("</h2>","") \
                         .replace("<p>","").replace("</p>","")
        print(f"\n  [SMS to {recipient}]  {snippet[:120]}")
