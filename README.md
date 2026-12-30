# Canadian Rent vs. Buy 20-Year Wealth Simulator (+ Local LM Studio Advisor)

[![CI](https://github.com/TurkeyKai/canadian-rent-vs-buy-wealth-sim/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/canadian-rent-vs-buy-wealth-sim/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Toronto/Ontario Double LTT, Semi-Annual Mortgage, PRE Tax-Free Sale vs. ETF Opportunity Cost (EN + 中文详解)**  
> Zero-dependency Canadian housing decision simulator modeling **Ontario + City of Toronto Land Transfer Tax**, Canadian semi-annual mortgage compounding, property tax, maintenance, 5% selling friction, Primary Residence Exemption (PRE), and disciplined rent-and-invest ETF wealth, paired with a **local LM Studio** advisor.  
> 加拿大“租房投资 vs. 贷款买房”20 年净资产模拟器：精确计入安省与多伦多双重土地转让税（LTT）、半年复利房贷、房产税与维护费、5% 卖房佣金与自住房免资本利得税，对比“租房+定投 ETF”的复利机会成本，并接入本地 LM Studio 输出购房决策建议。

```bash
PYTHONPATH=src python3 -m rent_vs_buy --price 950000 --rent 3100 --horizon 20 --report docs/sample_report.html
PYTHONPATH=src python3 -m rent_vs_buy --lm-studio
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
