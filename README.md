# FIN360 AI • Module 07 — Wealth Management & Financial Planning

Independent educational research, using a fictional household with agricultural-income seasonality. Connects Agriculture and postgraduate Finance; no real client data or regulated investment advice. Extends Module 3 historical sources to household planning rather than repeating efficient-frontier research.

## Core findings (default assumptions)
| Metric | Value |
|---|---:|
| Monthly surplus | INR 30,000 |
| Emergency reserve gap | INR 180,000 |
| Raw risk score | 16/25 |
| Equity/debt/cash after capacity cap | 25/65/10% |
| Required initial total SIPs | INR 55,948.36 |
| Required monthly SIP affordability gap | INR 25,948.36 |
| Retirement target corpus | INR 7.61396 crore |
| Retirement projected corpus | INR 3.25123 crore |
| Monte Carlo step-up median | INR 2.7373 crore |
| Monte Carlo accumulation success | 0 of 3,000 per scenario |
| Simulated target-corpus retirement success | 132 of 3,000 (4.4%) |

## Architecture
```mermaid
flowchart TD
 A[Historical source CSVs] --> C[Python planning engine]
 B[Illustrative household JSON] --> C
 C --> D[23 CSV tables and SQLite]
 C --> E[Offline dashboard]
 B --> F[Independent Excel formula workbook]
 A --> F
 C --> G[Cached reconciliation]
 F --> G
 D --> H[SQL reports and native Power BI]
 H --> I[Modern FIN360 launcher]
 E --> I
 F --> I
```

## Twelve stages
Data provenance, cash flow, risk profile, goals, SIP, SWP/STP, retirement, asset allocation, fund analytics, tax/insurance, bootstrap simulation, reporting and validation. See `docs/LEARNING_GUIDE.md` for worked examples, `docs/INTERVIEW.md` for CV and Q&A, `docs/INSTALL.md` for local execution.

## Source register
- Historical monthly total return indices: inherited M3 data, March 2024–June 2026. Individual sources listed per row. Fresh spot checks only, not new full source audit. https://www.niftyindices.com/reports/index-dashboard
- July 2026 published UTI fund factsheet and SIP data: https://www.utimf.com/static/digitalfactsheet/august2026/Index-fund/UTI-NIFTY-50-INDEX-FUND.html
- Historical July 2024 equity tax reform teaching example: https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=2036604&lang=2&reg=48

## Reproduction and limitations
The full local ZIP contains source data and prebuilt Excel model. A public source-only portfolio deliberately omits the raw inputs, workbook, database and generated data. Power BI refresh requires the locally generated CSVs. Python standard library is sufficient at runtime. The workbook contains fixed default schedule lengths and cached simulation snapshots; JSON edits do not change Excel automatically. The 28-month equity series is too short for reliable long-horizon probability estimates; debt, cash, inflation, tax examples and all household positions are explicit assumptions. Fund data is dated, not current rankings. No fund recommendation, policy recommendation, tax filing or real client advice. Power BI structural validation is not actual native rendering validation. Review data and code rights before public publishing.

## Public portfolio scope
Source-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.

<!-- FIN360-M7-POWERBI-GALLERY:START -->
## Actual Power BI dashboards
Eleven pages rendered from the local Power BI Desktop export. The household and projections are illustrative, and the historical equity sample and fund factsheets are dated. The model shows funding gaps; simulated success frequencies are not probability forecasts. The export reports 86 passing implementation checks and zero failures. Some scrollable tables and long labels are clipped in the original PDF.

### 1. Household cash flow and financial readiness
![Household cash flow and financial readiness](docs/screenshots/powerbi-cash-flow.png)

### 2. Risk profile and asset allocation
![Risk profile and asset allocation](docs/screenshots/powerbi-risk-profile.png)

### 3. Goal-based financial planning
![Goal-based financial planning](docs/screenshots/powerbi-goals.png)

### 4. Retirement accumulation and withdrawals
![Retirement accumulation and withdrawals](docs/screenshots/powerbi-retirement.png)

### 5. SIP and published fund performance
![SIP and published fund performance](docs/screenshots/powerbi-sip.png)

### 6. SWP and STP mechanics
![SWP and STP mechanics](docs/screenshots/powerbi-swp-stp.png)

### 7. Historical proxy and rebalancing
![Historical proxy and rebalancing](docs/screenshots/powerbi-rebalancing.png)

### 8. Mutual fund and ETF analytics
![Mutual fund and ETF analytics](docs/screenshots/powerbi-funds.png)

### 9. Historical tax examples and insurance needs
![Historical tax examples and insurance needs](docs/screenshots/powerbi-tax-insurance.png)

### 10. Monte Carlo and suitability
![Monte Carlo and suitability](docs/screenshots/powerbi-monte-carlo.png)

### 11. Validation and source register
![Validation and source register](docs/screenshots/powerbi-validation.png)

<!-- FIN360-M7-POWERBI-GALLERY:END -->
