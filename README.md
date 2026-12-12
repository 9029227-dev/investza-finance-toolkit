# Investza Finance Toolkit

A small, dependency-free Python library for reproducible financial calculations. Intended for financial professionals, developers, educators and investors who want transparent formulas rather than opaque calculators.

**Status:** Initial prototype, version 0.1.0. Review before production use.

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

Rates are decimals (0.12 means 12%). Currency units may be INR or any consistent currency. Projections are hypothetical, not guaranteed. This project does not fetch live market data, calculate taxes, or recommend investments. Do not upload client data to public repositories or issues.

## Roadmap

Potential additions, subject to review: historical NAV ingestion from licensed or authorized sources, total-return benchmark comparison, independently validated India-specific tax modules, and cash-flow-aware performance reports. These are not implemented yet.

## Contributing

Please open issues with a reproducible example using synthetic data; submit changes with tests. See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).
