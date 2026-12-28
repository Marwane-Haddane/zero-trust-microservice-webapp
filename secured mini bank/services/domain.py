"""Money invariants; amounts are integer cents to avoid floating point rounding."""
class Compte:
    def __init__(self, solde: int):
        self.solde = solde

    @property
    def solde(self) -> int:
        return self._solde

    @solde.setter
    def solde(self, value: int) -> None:
        if type(value) is not int or value < 0:
            raise ValueError("Balance must be non-negative integer cents")
        self._solde = value

    def debit(self, cents: int) -> None:
        self._amount(cents)
        self.solde = self.solde - cents

    def credit(self, cents: int) -> None:
        self._amount(cents)
        self.solde = self.solde + cents

    @staticmethod
    def _amount(cents: int) -> None:
        if type(cents) is not int or cents <= 0:
            raise ValueError("Amount must be positive integer cents")

    def __repr__(self) -> str:
        return "Compte(balance=<redacted>)"
