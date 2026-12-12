"""Configurable tax arithmetic, NOT an Indian statutory tax engine.

Users must supply independently verified rates, taxable bases and deductions.
No built-in slabs, rebate, surcharge, loss setoff, grandfathering or residency rules.
"""
from math import fsum
from . import _number


def progressive_tax(taxable_income, brackets):
    """Compute marginal tax for (upper_limit, rate) brackets, last limit None.

    Thresholds and income are in the same currency; rates are decimals.
    """
    income = _number(taxable_income)
    if income < 0:
        raise ValueError('Taxable income must be nonnegative')
    brackets = list(brackets)
    if not brackets or brackets[-1][0] is not None:
        raise ValueError('Final bracket must be unbounded (None)')
    lower, tax = 0.0, []
    for i, (upper, rate) in enumerate(brackets):
        rate = _number(rate)
        if not 0 <= rate <= 1:
            raise ValueError('Tax rates must be between 0 and 1')
        if upper is None:
            if i != len(brackets)-1:
                raise ValueError('Only final bracket may be unbounded')
            upper = float('inf')
        else:
            upper = _number(upper)
        if upper <= lower:
            raise ValueError('Bracket limits must increase')
        tax.append(max(0, min(income, upper)-lower)*rate)
        lower = upper
    return fsum(tax)


def flat_gain_tax(taxable_gain, rate, *, unused_exemption=0):
    """Illustrative flat tax after a caller-supplied eligible exemption.

    Negative gains yield zero tax, not a tax credit.
    """
    gain, rate, exemption = map(_number, (taxable_gain, rate, unused_exemption))
    if not 0 <= rate <= 1 or exemption < 0:
        raise ValueError('Invalid rate or exemption')
    return max(0, gain-exemption)*rate
