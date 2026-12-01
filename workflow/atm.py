"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        """Link the next handler and return it (so that a.set_next(b).set_next(c) works)."""
        if tray is self:
            raise ValueError("a tray cannot be its own next handler")
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take as many notes as possible from this tray and pass the rest to ``self.next``. If the
        rest of the chain cannot make what is left, try again with one note fewer, and so on
        (plain greedy fails on 60 from one 50 and three 20s). Raise CannotDispenseError if no
        choice works.
        """
        if amount < 0:
            raise ValueError("amount must not be negative")
        if amount == 0:
            return {}
        most = min(self.count, amount // self.denomination)
        for take in range(most, -1, -1):
            rest = amount - take * self.denomination
            mine = {self.denomination: take} if take else {}
            if rest == 0:
                return mine
            if self.next is None:
                continue
            try:
                return mine | self.next.plan(rest)
            except CannotDispenseError:
                continue
        raise CannotDispenseError(f"{amount} cannot be made from the notes left")


class ATM:
    """Builds the chain of trays, largest denomination first.

    withdraw() is all or nothing: the chain plans first, and notes leave the trays only when the
    whole amount can be paid.
    """

    def __init__(self, cash: dict[int, int]):
        self.trays = [Tray(denomination, count) for denomination, count in sorted(cash.items(), reverse=True)]
        for current, following in zip(self.trays, self.trays[1:]):
            current.set_next(following)
        self.head: Tray | None = self.trays[0] if self.trays else None

    @property
    def balance(self) -> int:
        return sum(tray.denomination * tray.count for tray in self.trays)

    def notes(self) -> dict[int, int]:
        return {tray.denomination: tray.count for tray in self.trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError(f"amount must be a positive whole number, got {amount!r}")
        if amount > self.balance:
            raise InsufficientFundsError(f"requested {amount}, the ATM holds {self.balance}")
        if self.head is None:
            raise CannotDispenseError("the ATM has no trays")
        plan = self.head.plan(amount)
        for tray in self.trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan
