# Data sources and transformations

## v0.3 fresh holdouts

US Treasury daily ten-year nominal par yields and Coin Metrics Community BTC USD prices cover 2019–2025. The year 2025 was reserved for final one-step evaluation. [Frozen extracts, source terms and SHA-256 manifest](datasets/v03/README.md).

## v0.2 additions

The GBP/EUR and JPY/EUR observations quote units of each currency per EUR on ECB fixing dates. The US alternative is an annual nominal broad-equity total-return series from JST R6. Source vintage, date boundaries, attributions, transformations, redistribution terms and SHA-256 digests accompany the extracts. [Dataset notes](datasets/v02/README.md) · [Manifest](datasets/v02/manifest.json).

| Input | Scope | Permissions and processing |
| --- | --- | --- |
| Original SPY notebooks | Adjusted daily USD closes requested from 2005-01-01 with no end date. Colab saved 5,341 changes. The exact vintage, final raw observation date and complete calendar cannot be reconstructed. | User supplied the notebooks and authorized public research recovery. Release includes sanitized code, original aggregate evidence and plots. Individual vendor price outputs were excluded. See archive/ledger.json. |
| ECB USD per EUR | 2,305 fixings, 2016-01-04 through 2024-12-31, collected 2026-12-05. SHA-256 of the extracted CSV is b293915bf31f03cdd9526ec9fdb3632dca4b5e28fd8cad1a684ee95816ee738a. | Source is the European Central Bank. Project extracts two fields from its historical download and computes direction, trends, drawdowns and log changes. Fixing calendar is ECB working days excluding TARGET closing days. No interpolation or corporate actions. Analysis is across consecutive published nonmissing fixings, with no exchange trading calendar imposed. |
| Eight synthetic generators | 1,200 binary observations per generator, seeds 731–738 in the order listed in experiments/study.py | Project-generated. Each CSV records the conditional probability before drawing the symbol. Numeric time is observation index. |
| OrderFlow | Commit 073ac22f38819fa205a4d81418ac2931dc9bb865, Unexpected News, seed 731, horizon 850. | MIT-licensed simulator run in a separate checkout. Integer simulator price ticks, simulator milliseconds and original event IDs retained. Use trade events only, preserving event order for ties. No corporate actions or actual financial returns. |

The ECB permits free reuse subject to accurate attribution and explicit identification of modifications. See THIRD_PARTY_NOTICES.md for conditions and free public access. No third-party equity history was fetched. The FX series was selected as a permission-verified historical instrument and cannot replicate a SPY study. [ECB exchange rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html) · [ECB terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html).

Run the following from the repository root. An ECB revision can change the extracted checksum. Retain the committed vintage for reproducing the paper.

~~~sh
python scripts/ecb.py
git clone https://github.com/medhanshxverma/orderflow.git ../orderflow-research
git -C ../orderflow-research checkout 073ac22f38819fa205a4d81418ac2931dc9bb865
python scripts/orderflow.py ../orderflow-research
~~~

The v0.4 data directory contains the Coin Metrics Community response and its 3,103-row ETH extract. The C Fund retrieval failed. [Rights and origins](datasets/v04/README.md) · [SHA-256 values](datasets/v04/manifest.json).
