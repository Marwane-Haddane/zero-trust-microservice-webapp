import pytest

from services.domain import Compte


@pytest.mark.parametrize("value", [True, False, -1, 1.2, float("nan"), float("inf"), "1", None])
def test_invalid_balance(value):
    with pytest.raises(ValueError):
        Compte(value)


def test_debit_cannot_create_money_or_overdraw():
    account = Compte(100)
    for value in (0, -1, True, 101):
        with pytest.raises(ValueError):
            account.debit(value)
        assert account.solde == 100
    account.debit(100)
    assert account.solde == 0
    assert "100" not in repr(account)
