"""Dependency-free financial mathematics for education and analysis."""
from datetime import date
from math import fsum, isfinite, expm1, log1p

__version__ = '0.2.0'


def _number(value):
    value = float(value)
    if not isfinite(value):
        raise ValueError('Inputs must be finite numbers')
    return value


def cagr(initial, final, years):
    """Annualized compound return as a decimal, with positive initial value."""
    initial, final, years = map(_number, (initial, final, years))
    if initial <= 0 or final < 0 or years <= 0:
        raise ValueError('Require initial > 0, final >= 0, years > 0')
    return (final / initial) ** (1 / years) - 1


def sip_future_value(monthly, annual_return, months, *, beginning=False):
    """Projected value using effective annual return and monthly contributions."""
    monthly, annual_return = map(_number, (monthly, annual_return))
    if monthly < 0 or annual_return <= -1 or not isinstance(months, int) or months < 0:
        raise ValueError('Invalid contribution, return or month count')
    rate = expm1(log1p(annual_return) / 12)
    factor = months if rate == 0 else expm1(months * log1p(rate)) / rate
    return monthly * factor * (1 + rate if beginning else 1)


def _flows(cashflows):
    combined = {}
    for when, amount in cashflows:
        if isinstance(when, str):
            when = date.fromisoformat(when)
        if type(when) is not date:
            raise ValueError('Dates must be date objects or ISO YYYY-MM-DD strings')
        combined.setdefault(when, []).append(_number(amount))
    return sorted((d, fsum(a)) for d, a in combined.items() if fsum(a) != 0)


def xnpv(rate, cashflows):
    """Present value of dated cash flows, actual days / 365."""
    rate = _number(rate)
    if rate <= -1:
        raise ValueError('Rate must exceed -100%')
    flows = _flows(cashflows)
    if not flows:
        return 0.0
    first = flows[0][0]
    return fsum(a / (1 + rate) ** ((d - first).days / 365) for d, a in flows)


def xirr(cashflows, *, lower=-0.99, upper=10.0):
    """Solve conventional dated cash flows with one sign change, using bisection.

    Rates outside the supplied bracket are not solved. Nonconventional flows
    are rejected rather than silently selecting one of multiple possible roots.
    """
    flows = _flows(cashflows)
    if len(flows) < 2 or sum((a > 0) != (b > 0) for (_, a), (_, b) in zip(flows, flows[1:])) != 1:
        raise ValueError('XIRR requires dated cash flows with exactly one sign change')
    lower, upper = map(_number, (lower, upper))
    if not -1 < lower < upper:
        raise ValueError('Invalid rate bracket')
    scale = max(abs(a) for _, a in flows)
    normalized = [(d, a / scale) for d, a in flows]
    lo, hi = xnpv(lower, normalized), xnpv(upper, normalized)
    if lo == 0: return lower
    if hi == 0: return upper
    if (lo > 0) == (hi > 0):
        raise ValueError('No root bracketed; try wider rate bounds')
    for _ in range(200):
        mid = (lower + upper) / 2
        val = xnpv(mid, normalized)
        if val == 0 or upper - lower < 1e-12:
            return mid
        if (val > 0) == (lo > 0):
            lower, lo = mid, val
        else:
            upper = mid
    raise ArithmeticError('XIRR did not converge')


def portfolio_weights(values):
    """Return long-only allocation weights in input order."""
    values = [_number(v) for v in values]
    total = fsum(values)
    if not values or min(values) < 0 or total <= 0:
        raise ValueError('Require nonnegative holdings and positive total')
    return [v / total for v in values]


def weighted_return(start_values, asset_returns):
    """Single-period buy-and-hold return without external cash flows."""
    weights = portfolio_weights(start_values)
    returns = [_number(r) for r in asset_returns]
    if len(weights) != len(returns) or any(r < -1 for r in returns):
        raise ValueError('Require one valid return per holding')
    return fsum(w * r for w, r in zip(weights, returns))
