"""Deterministic financial planning scenarios; no tax, fees or volatility."""
from math import expm1, log1p, fsum
from . import _number


def _nonnegative(value):
    value = _number(value)
    if value < 0:
        raise ValueError('Amounts must be nonnegative')
    return value


def _months(months):
    if type(months) is not int or months < 0:
        raise ValueError('Months must be a nonnegative integer')
    return months


def _monthly(annual_rate):
    annual_rate = _number(annual_rate)
    if annual_rate <= -1:
        raise ValueError('Annual rate must exceed -100%')
    return expm1(log1p(annual_rate) / 12)


def swp(initial, monthly_withdrawal, annual_return, months, *, annual_inflation=0):
    """Month-end withdrawals; unmet withdrawals are tracked, never borrowed."""
    balance = _nonnegative(initial)
    withdrawal = _nonnegative(monthly_withdrawal)
    rate, inflation = _monthly(annual_return), _monthly(annual_inflation)
    rows = []
    for month in range(1, _months(months) + 1):
        opening = balance
        growth = opening * rate
        available = max(0, opening + growth)
        requested = withdrawal * (1 + inflation) ** (month - 1)
        paid = min(available, requested)
        balance = available - paid
        rows.append(dict(month=month, opening=opening, growth=growth,
                         requested=requested, paid=paid, shortfall=requested-paid,
                         closing=balance))
    return rows


def stp(initial_source, monthly_transfer, source_return, target_return, months,
        *, initial_target=0):
    """Both accounts grow first, then source transfers to target at month end."""
    source, target = map(_nonnegative, (initial_source, initial_target))
    transfer = _nonnegative(monthly_transfer)
    sr, tr = _monthly(source_return), _monthly(target_return)
    rows = []
    for month in range(1, _months(months) + 1):
        source *= 1 + sr
        target *= 1 + tr
        paid = min(source, transfer)
        source -= paid
        target += paid
        rows.append(dict(month=month, transferred=paid, source=source,
                         target=target, total=source+target))
    return rows


def retirement_corpus(monthly_expense_today, months_until_retirement,
                      retirement_months, inflation, retirement_return):
    """PV at retirement of inflation-linked month-end spending.

    First retirement withdrawal equals today's expense inflated until
    retirement. No pension, terminal bequest, tax, or fees are included.
    """
    expense = _nonnegative(monthly_expense_today)
    wait = _months(months_until_retirement)
    horizon = _months(retirement_months)
    inf, ret = _monthly(inflation), _monthly(retirement_return)
    first = expense * (1 + inf) ** wait
    return fsum(first * (1 + inf) ** i / (1 + ret) ** (i+1)
                for i in range(horizon))
