# Column headers and unit mapping (Chinese → English)

This file maps the Chinese headers in the CSV and Excel materials to English so the data files
can be read without translating the numeric columns. Values, units and row order are unchanged.
File names stay in Chinese because the task statement and rubric refer to them.

## 1. Closing prices — `公开披露/行情_收盘价_neodata.csv`

| Column | English | Unit |
|---|---|---|
| ticker | ticker | — |
| name | security name | — |
| trade_date | trade date | — |
| open / high / low / close | open / high / low / close | USD |
| volume | volume | shares |
| source | source (NeoData quote and K-line, unadjusted) | — |

## 2. Holdings and constraints — `持仓与约束.xlsx`

Sheet `说明` = Notes: position snapshot at the 2026-10-20 close; reference price USD 694.25; fund
NAV in USD; next earnings release after the US close on 2026-10-21; single-stock cap 5% of fund
NAV; long stock only, no derivatives, trading costs ignored.

Sheet `持仓` = Holdings:

| Chinese | English |
|---|---|
| 当前持仓与约束 | Current holdings and constraints |
| 项目 / 数值 / 单位 | item / value / unit |
| 持股数量 | shares held |
| 持仓成本（每股） | cost per share (USD) |
| 持仓成本合计 | total cost (USD) |
| 当前价格 | current price (USD) |
| 持仓市值 | position value (USD) |
| 基金资产净值 | fund NAV (USD) |
| 占基金净值比例 | weight in fund NAV (fraction) |

## 3. Legacy model — `旧模型_年度与季度预测.xlsx`

Sheet `说明` = Notes: subject company A legacy model v4.2, last updated 2026-07-30; USD millions
unless stated; records annual and quarterly forecasts for review before the next release; price
reference 2026-10-20 close; profit measures shown on both a GAAP and a company-adjusted basis.

### Sheet `年度预测` = Annual forecast

| Chinese | English | Unit |
|---|---|---|
| 财年 | fiscal year | — |
| 性质 | nature (`实际` = actual, `预测` = forecast) | — |
| 收入 | revenue | USD mn |
| 营业利润 | operating income | USD mn |
| 营业利润率 | operating margin | ratio |
| 每股收益 | EPS | USD |
| 资本开支 | capex | USD mn |
| 经营现金流 | operating cash flow | USD mn |
| 自由现金流 | free cash flow | USD mn |
| 日均活跃人数(十亿) | daily active people (billions) | bn |

### Sheet `季度预测` = Quarterly forecast

Same columns, with `季度` = quarter replacing `财年` = fiscal year. Rows 2025Q3 and 2025Q4 are
actuals; 2026Q3 and 2026Q4 are forecasts.

### Sheet `一次性费用` = One-off items

| Chinese | English |
|---|---|
| 一次性与非现金项目（金额为合成模型取值，供口径复核） | One-off and non-cash items (amounts are synthetic model values, for basis review) |
| 项目 | item |
| 所属季度 | quarter |
| 会计确认金额 | amount recognised for accounting (USD mn) |
| 现金支付年度 | year of cash payment |
| 现金支付金额 | cash payment (USD mn) |
| 口径处理 | basis treatment |

Items: `法律程序相关费用` = legal-proceeding costs; `遣散费用` = severance costs;
`税收估值备抵计提` = tax valuation-allowance charge; `税收利益` = tax benefit.
Treatment text: `调整口径加回；现金按支付安排扣减` = added back in the adjusted basis; cash deducted
per the payment schedule; `非现金；不影响经营现金流` = non-cash; no effect on operating cash flow.

### Sheet `驱动假设` = Driver assumptions

| Chinese | English |
|---|---|
| 驱动项 | driver |
| 2025 实际 | 2025 actual |
| 2026E / 2027E / 2028E | 2026E / 2027E / 2028E |
| 说明 | note |
| 广告展示量同比 | advertising impressions, YoY |
| 单条广告价格同比 | price per ad, YoY |
| 日均活跃人数同比 | daily active people, YoY |
| 其他收入占收入比 | other revenue as a share of revenue |
| 前沿技术部门亏损占收入比 | frontier-technology division loss as a share of revenue |
| 有效税率 | effective tax rate |
| 折旧占收入比 | depreciation as a share of revenue |

## 4. Sell-side detail (synthetic) — `卖方预测明细_合成.xlsx`

Sheet `说明` = Notes: synthetic material. Per-broker estimates and sample sizes are not publicly
available; the task author generated them with a fixed random seed. Consensus, single-broker views
and third-party high-frequency data that appeared in public coverage before the cut-off are real
public information (see the snapshot). Unit: USD millions; per-share data in USD; growth rates
year over year; daily active people in billions, September average. Each broker's operating income
and EPS are shown on both a GAAP and a broker-adjusted basis, as published by the broker. Data as
of before the 2026-10-20 close.

Sheet `卖方预测明细` = Sell-side detail:

| Chinese | English |
|---|---|
| 【合成】卖方预测明细（取数日期 2026-10-20 收盘前） | [Synthetic] sell-side detail (data as of before the 2026-10-20 close) |
| 券商 | broker |
| 预测更新日期 | estimate update date |
| 2026Q3 收入 | 2026Q3 revenue |
| 2026Q3 营业利润（公认会计准则） | 2026Q3 operating income (GAAP) |
| 2026Q3 营业利润（调整后） | 2026Q3 operating income (adjusted) |
| 2026Q3 稀释每股收益（公认会计准则） | 2026Q3 diluted EPS (GAAP) |
| 2026Q3 稀释每股收益（调整后） | 2026Q3 diluted EPS (adjusted) |
| 2026Q3 资本开支（含融资租赁本金） | 2026Q3 capex (including finance-lease principal) |
| 2026 全年资本开支（含融资租赁本金） | FY2026 capex (including finance-lease principal) |
| 2026Q3 广告展示量同比 | 2026Q3 advertising impressions, YoY |
| 2026Q3 单条广告价格同比 | 2026Q3 price per ad, YoY |
| 2026Q3 日均活跃人数 | 2026Q3 daily active people (billions) |
| 性质 | nature (`合成` = synthetic) |

Brokers are labelled `券商A` … `券商H` (Broker A … Broker H) in the file.
