# Investza Finance Toolkit

A small, dependency-free Python library for reproducible financial calculations. Intended for financial professionals, developers, educators and investors who want transparent formulas rather than opaque calculators.

**Status:** Development prototype, version 0.3.0. Review before production use.

## Browser dashboard

Open `docs/index.html` locally (no server or install required), or enable GitHub Pages from the main branch /docs folder. Five calculators support monthly tables and downloadable CSV reports: SIP, SWP, STP, retirement and portfolio snapshots. No client inputs are sent to the server. No live quotes or statutory tax rules are included. Browser calculation checks: `node tests/browser.test.cjs` (Node.js 22).

## Quick start

Python 3.10 or newer. From the repository directory:

```sh
python -m unittest discover -s tests -v
```

```python
from investza_finance import xirr, sip_future_value, weighted_return

print(xirr([('2025-01-01', -100000), ('2026-01-01', 112000)])) # ~0.12
print(sip_future_value(10000, 0.12, 120))
print(weighted_return([75000, 25000], [0.10, -0.10])) # 0.05
```

## Supported calculations

- CAGR: compound annual growth rate.
- SIP projection: constant monthly contribution, effective annual return, end-of-month by default; beginning-of-month optional.
- XNPV and XIRR: actual days/365; XIRR supports one sign change and a configurable search bracket only.
- Allocation weights and weighted single-period returns: long-only, starting values, no interim cash flows.

- Planning: monthly SWP with inflation-linked spending and shortfalls, STP transfers between two accounts, retirement corpus.
- Performance: CSV NAV/index ingestion, historical CAGR and observed drawdown, exact-common-date benchmark comparison, long-only portfolio snapshot.
- Tax arithmetic: caller-supplied progressive brackets and flat gains tax; no statutory rates or rules are included.

Rates are decimals (0.12 means 12%). Currency units may be INR or any consistent currency. Projections are hypothetical, not guaranteed; fees, taxes and volatility are excluded from planning scenarios. Do not upload client data to public repositories or issues. This project does not fetch live market data or recommend investments. Tax arithmetic is not a statutory tax calculator.

## Roadmap

Potential additions, subject to review: authorized live NAV and total-return index feeds, independently validated India-specific tax rules with dated sources, cash-flow-aware performance reports, and expanded interactive dashboard features. These are not implemented yet.

## Version 0.2 examples

```python
from investza_finance.planning import swp, stp, retirement_corpus
from investza_finance.performance import read_levels, benchmark_compare, portfolio_snapshot
from investza_finance.tax_math import progressive_tax

# All values and rates here are illustrative.
rows = swp(1000000, 10000, 0.07, 120, annual_inflation=0.05)
print(rows[-1])
print(stp(500000, 50000, 0.05, 0.10, 12)[-1])
print(retirement_corpus(50000, 240, 300, 0.05, 0.07))
with open('examples/synthetic_nav.csv') as f:
    nav = read_levels(f)
with open('examples/synthetic_benchmark.csv') as f:
    index = read_levels(f)
print(benchmark_compare(nav.items(), index.items()))
print(portfolio_snapshot([('Example A', 100000, 120000), ('Example B', 50000, 55000)]))
print(progressive_tax(350, [(100, 0), (200, .10), (None, .20)]))
```

The CSV files are synthetic, not actual market history. Use growth NAVs or appropriately adjusted data and a licensed total-return benchmark with matching dates and currency. Benchmark excess return here is a simple difference, not risk-adjusted alpha. Drawdown is based only on observed levels; sparse data can understate it. Portfolio absolute gain is not XIRR. Historical CAGR uses actual days/365.

Tax brackets in the example are fictional, not Indian law. Verify relevant rates, exemptions, taxable amounts and all other statutory rules independently before use.

## Contributing

Please open issues with a reproducible example using synthetic data; submit changes with tests. See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).
