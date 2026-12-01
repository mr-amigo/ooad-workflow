"""Extra tests of my own (the given tests are unchanged)."""

import pytest

from workflow.atm import ATM, CannotDispenseError, InsufficientFundsError, Tray
from workflow.stamping import Group, GroupIdStampingVisitor, Signature


def add(a, b):
    return a + b


def test_backtracking_goes_deeper_than_one_tray():
    # greedy takes 100 + 50 and is left with 10; backtracking skips the 50:
    atm = ATM({100: 1, 50: 1, 20: 3})
    assert atm.withdraw(160) == {100: 1, 20: 3}
    assert atm.notes() == {100: 0, 50: 1, 20: 0}


def test_insufficient_funds_takes_nothing():
    atm = ATM({100: 1})
    with pytest.raises(InsufficientFundsError):
        atm.withdraw(200)
    assert atm.notes() == {100: 1}


@pytest.mark.parametrize("amount", [-50, 1.5, "100", True])
def test_withdraw_rejects_bad_amounts(amount):
    with pytest.raises(ValueError):
        ATM({100: 1}).withdraw(amount)


def test_plan_without_next_tray():
    with pytest.raises(CannotDispenseError):
        Tray(50, 1).plan(70)


def test_empty_atm_cannot_dispense():
    with pytest.raises(InsufficientFundsError):
        ATM({}).withdraw(10)


def test_nested_group_applied_alone_uses_its_own_id():
    inner = Group(Signature(add, 1, 2))
    assert inner.apply() == [3]
    assert inner.headers["group_id"] == inner.id


def test_restamping_does_not_duplicate_header_names():
    sig = Signature(add, 1, 1)
    group = Group(sig)
    group.stamp(GroupIdStampingVisitor("a"))
    group.stamp(GroupIdStampingVisitor("b"))
    assert sig.headers["group_id"] == "b"
    assert sig.headers["stamped_headers"] == ["group_id"]


def test_len_counts_direct_tasks_only():
    assert len(Group(Signature(add, 1, 1), Group(Signature(add, 1, 1), Signature(add, 1, 1)))) == 2


def test_group_rejects_non_tasks():
    with pytest.raises(TypeError):
        Group(add)
