"""Historical analytics using user-supplied NAV and total-return index data."""
from datetime import date
from csv import DictReader
from math import fsum
from . import _number, cagr, portfolio_weights


def _series(observations):
    result = {}
    for day, value in observations:
        if isinstance(day, str):
            day = date.fromisoformat(day)
        if type(day) is not date or day in result:
            raise ValueError('Use unique ISO dates or date objects')
        value = _number(value)
        if value <= 0:
            raise ValueError('NAV/index levels must be strictly positive')
        result[day] = value
    if len(result) < 2:
        raise ValueError('At least two observations required')
    return dict(sorted(result.items()))


def read_levels(file, *, date_column='date', level_column='level'):
    """Read a CSV text stream, not a URL. Dates must be YYYY-MM-DD."""
    reader = DictReader(file)
    if not reader.fieldnames or not {date_column, level_column} <= set(reader.fieldnames):
        raise ValueError('Required CSV columns missing')
    return _series((row[date_column], row[level_column]) for row in reader)


def historical_stats(observations):
    """Point-to-point returns and observed maximum drawdown, no cash flows."""
    series = _series(observations)
    days, values = list(series), list(series.values())
    peak, worst = values[0], 0.0
    for value in values:
        peak = max(peak, value)
        worst = min(worst, value / peak - 1)
    elapsed = (days[-1] - days[0]).days
    return dict(start=days[0], end=days[-1], total_return=values[-1]/values[0]-1,
                annualized_return=cagr(values[0], values[-1], elapsed/365),
                max_drawdown=worst)


def benchmark_compare(fund, benchmark):
    """Compare exact common dates; benchmark must be a total-return series.

    Drawdown uses common observations only; missing dates are not filled.
    """
    fund, benchmark = _series(fund), _series(benchmark)
    common = sorted(fund.keys() & benchmark.keys())
    if len(common) < 2:
        raise ValueError('At least two common dates required')
    f = historical_stats((d, fund[d]) for d in common)
    b = historical_stats((d, benchmark[d]) for d in common)
    return dict(fund=f, benchmark=b, common_observations=len(common),
                excess_total_return=f['total_return']-b['total_return'],
                excess_annualized_return=f['annualized_return']-b['annualized_return'])


def portfolio_snapshot(holdings):
    """Summarize (name, purchase cost, current value) tuples, long-only.

    Absolute gain is not time-weighted return or XIRR.
    """
    rows = []
    seen = set()
    for name, cost, value in holdings:
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError('Holding names must be nonempty and unique')
        seen.add(name)
        cost, value = map(_number, (cost, value))
        if min(cost, value) < 0:
            raise ValueError('Long-only costs and values must be nonnegative')
        rows.append(dict(name=name, cost=cost, value=value, gain=value-cost,
                         absolute_return=value/cost-1 if cost else None))
    weights = portfolio_weights(r['value'] for r in rows)
    for row, weight in zip(rows, weights):
        row['weight'] = weight
    cost, value = fsum(r['cost'] for r in rows), fsum(r['value'] for r in rows)
    return dict(cost=cost, value=value, gain=value-cost,
                absolute_return=value/cost-1 if cost else None,
                holdings=sorted(rows, key=lambda r: r['weight'], reverse=True))
