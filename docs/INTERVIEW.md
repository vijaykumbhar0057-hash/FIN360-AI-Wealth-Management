# Module 7 | CV, HR and technical interview preparation

## CV (select only what you can explain and demonstrate)
**FIN360 AI – Wealth Management & Financial Planning Analytics**
- Modelled investor risk profiling, seasonal household cash flows, emergency reserves and goal-based financial planning.
- Evaluated SIP, SWP, STP, retirement funding and asset allocation using transparent financial assumptions and historical NSE TRI data.
- Analysed published mutual fund performance, tracking differences, illustrative tax and insurance needs, and seeded Monte Carlo scenarios.
- Implemented AI-assisted Excel, Python, SQL and SQLite analytics with automated financial model validation. Add Power BI after local rendering is verified.

## 60-second introduction
Good morning, and thank you for the opportunity. I am Vijay Kumbhar, currently pursuing MMS in Finance at Welingkar Institute of Management, with a B.Sc. (Hons.) Agriculture background. My treasury and forex internship helped me understand financial analysis, reporting and currency exposure. Through my AI-assisted FIN360 project, I have implemented research workflows covering corporate valuation, credit, asset management, treasury, FP&A, transaction advisory and wealth planning. In the wealth planning module, I used a fictional agricultural-income household to analyse liquidity, goal funding, risk capacity, mutual funds and retirement simulations. I learnt that a high expected return cannot substitute for an affordable and suitable financial plan. I am looking to apply this financial and analytical understanding in an entry-level finance role.

## Technical questions and cross-questions
1. **What is wealth management?** A process of organising assets, liabilities, goals, investment risk and financial protection. **Cross: Is it just selling mutual funds?** No. Client needs, suitability, liquidity, costs, monitoring and compliance are central.
2. **How do you calculate household surplus?** Income less essential, discretionary and debt servicing costs. Here ₹1 lakh − ₹70,000 = ₹30,000. **Cross: Is all surplus investable?** No; emergency needs, irregular expenses and insurance may need priority.
3. **Why emergency fund first?** Liquid reserves can prevent forced asset sales during adverse cash flow. **Cross: Six months always sufficient?** No, depends on income stability, obligations and access to support.
4. **What is risk capacity?** Financial ability to bear losses; tolerance is willingness. **Cross: What if tolerance is high and capacity low?** Do not increase risk purely because willingness is high.
5. **What did your score mean?** 16/25 raw Balanced, but stability score 2 capped equity at 25% under a fictional rule. **Cross: Regulatory score?** No, teaching rule only.
6. **How did you choose the sample?** Fictional agricultural-income household to connect my degree and finance. **Cross: Actual farmer client?** No, independent academic case.
7. **Why adjust goal cost for inflation?** Future purchasing power changes. ₹3 lakh at 6% for three years is ₹3.573 lakh. **Cross: Is 6% actual CPI?** No, illustrative planning rate.
8. **SIP formula?** End-month annuity FV = SIP × [(1+m)^n−1]/m. **Cross: Zero return?** FV is contribution × months; opening assets added separately.
9. **Monthly rate?** Effective annual rate converted by (1+r)^(1/12)−1. **Cross: Why not always r/12?** That is a different nominal convention.
10. **SIP vs lump sum?** SIP spreads entry dates; lump sum invests upfront. **Cross: Does SIP eliminate risk?** No, it changes timing exposure, not underlying market risk.
11. **What is step-up SIP?** Increase periodic amount annually. **Cross: Is a 5% step-up always affordable?** No; budget and income must support it.
12. **What is SWP?** Periodic redemption. **Cross: Is it guaranteed income?** No, it can consume capital; the model records unpaid withdrawals.
13. **What is STP?** Periodic transfer from one holding to another. **Cross: Why can tax arise?** Transfer may involve redeeming source units.
14. **Why use a retirement corpus?** Present value at retirement of projected retirement expenses. **Cross: How did you calculate ₹7.61 crore?** Inflate current spending to retirement, then discount 30 rising annual payments at assumed retirement return.
15. **What is real return?** (1+nominal)/(1+inflation)−1. **Cross: At 7% and 6%?** ≈0.94%.
16. **What is sequence risk?** Timing of market gains/losses affects results when cash is withdrawn. **Cross: Same CAGR guarantees same SWP outcome?** No, different return ordering can deplete funds differently.
17. **Why asset allocation?** Distribute risk among asset classes aligned with objectives. **Cross: Is your 25/65/10 a recommendation?** No, illustration under the capacity rule.
18. **What is rebalancing?** Restore intended weights after market moves. **Cross: Does it guarantee more return?** No; costs and taxes can outweigh benefits.
19. **What is TRI?** Index includes reinvested dividends. **Cross: Can you trade TRI?** No, it is a benchmark; funds may track it with differences.
20. **What is tracking difference?** Fund return minus benchmark return. **Cross: Tracking error?** Standard deviation of periodic active returns, not measured here due to unavailable aligned NAV history.
21. **Why compare TER?** Expense ratios reduce fund asset value. **Cross: Deduct TER from published NAV returns again?** No, they already reflect fund-level expenses.
22. **ETF vs mutual fund?** ETF units trade on exchange, ordinary open-end fund units typically transact at applicable NAV. **Cross: Is NAV ETF market price?** Not necessarily; spreads and premiums may exist.
23. **CAGR vs XIRR?** CAGR assumes one start/end investment; XIRR uses dated cash flows. **Cross: Can you compute SIP XIRR from invested amount and final value alone?** Not exactly without dates and amounts.
24. **What is tax-aware planning?** Consider eligible holding periods, gains, costs, exemptions and tax year. **Cross: Is every withdrawal taxed fully?** No, tax treatment generally depends on gains and rules. The project is a historical simplified gain-only example.
25. **Explain life cover gap.** PV of survivor support plus obligations less existing cover; default ₹95.25 lakh. **Cross: Should I buy this much?** No, actual household needs, assets and terms must be reviewed.
26. **What is Monte Carlo?** Repeated sampling to examine possible outcomes. **Cross: Why seed?** Reproducibility of research, not certainty.
27. **Why 0% simulated accumulation success?** Given these assumptions, sample and savings, all 3,000 paths miss target. **Cross: Does that prove no possible success?** No, only within the sample simulation.
28. **Why compare paired paths?** Same return draws isolate differences from contributions. **Cross: Does step-up necessarily beat flat in the real world?** Only conditional on assumptions and ability to contribute.
29. **Why did target-corpus drawdown also show low success?** Constant-return target uses 7%, while bootstrap uses observed equity and assumed debt/cash rates. Sequence and lower effective sample returns matter. **Cross: Forecast probability?** No, educational scenario with short sample.
30. **How did you validate?** Independent workbook formulas, Python identities, tests and SQL checks. **Cross: Are passing checks proof of suitability?** No; implementation validation is not advisory approval.

## HR scenarios
**Client insists on guaranteed 20% return:** Explain risks and uncertainty in plain language, do not promise returns, document goals, refer to approved product materials and compliance process.
**Client with inadequate surplus:** Discuss essential liquidity and realistic savings before products, revise target or horizon, escalate as appropriate. Do not manipulate model return to make goals appear funded.
**Why finance after Agriculture?** My degree gives context on seasonality, input costs and agricultural businesses; postgraduate finance adds valuation, risk and financial planning skills. I want to connect sector understanding and rigorous financial analysis.
**Your project contribution?** I implemented and executed an AI-assisted academic workflow, reviewed source provenance and model outputs, and studied formulas. I did not advise real clients or claim independent authorship of all generated code.
**Weakness and improvement?** I am building practical finance experience. I practise explaining the calculations without relying on the dashboard and seek feedback on assumptions.

## Five-minute demo
0:00–0:40: explain fictional household and verified-versus-assumed data. 0:40–1:20: show cash surplus and reserve gap. 1:20–2:00: risk cap and two goals. 2:00–2:45: retirement corpus and shortfall. 2:45–3:30: SIP/SWP/STP schedules and fund snapshot. 3:30–4:15: tax example and protection gap. 4:15–5:00: bootstrap results, controls and limitations. Emphasise negative outcomes honestly.
