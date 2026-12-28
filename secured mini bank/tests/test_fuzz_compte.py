from hypothesis import given
from hypothesis import strategies as st

from services.domain import Compte


@given(st.integers(min_value=1, max_value=10**12), st.integers(min_value=0, max_value=10**12))
def test_transfer_conserves_money(amount, destination):
    source, target = Compte(amount), Compte(destination)
    before = source.solde + target.solde
    source.debit(amount)
    target.credit(amount)
    assert source.solde >= 0 and target.solde >= 0
    assert source.solde + target.solde == before
