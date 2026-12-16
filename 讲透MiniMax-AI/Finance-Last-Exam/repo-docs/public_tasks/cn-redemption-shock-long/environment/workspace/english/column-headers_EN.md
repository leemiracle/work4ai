# Column headers — English reference

Data rows and values are unchanged; only the header meaning is translated. Column order and units are as in the Chinese originals.

## 1. Daily bars, single stock (`05_日线_第二轮/*.csv`, 2024-03-01 to 2024-08-16)

Lines beginning with `#` are metadata; the header row is:

| Original | English | Unit |
| --- | --- | --- |
| date | date | YYYY-MM-DD |
| open / high / low / close | open / high / low / close | CNY |
| amt | turnover (value) | CNY |
| vol | volume | shares |
| turnover_pct | turnover rate | % |
| avg_price | average price | CNY |

Metadata keys: `标的` security, `代码` code, `复权方式` adjustment (不复权 = unadjusted, actual traded price), `区间` date range, `数据截止` data through, `数据来源` source, `口径` conventions, `区间内除权除息` ex-rights/ex-dividend event.

## 2. Index data (`05_第二轮补充材料/*_第二轮.csv`, 2024-06-03 to 2024-08-16)

| Original | English | Unit |
| --- | --- | --- |
| TIME | date | YYYY-MM-DD |
| OPEN | open | index points |
| MATCH | close | index points |
| HIGH / LOW | high / low | index points |
| TURNOVER | turnover (value) | CNY |
| VOLUME | volume | shares |
| CHANGEHANDRATE | turnover rate | % |
| AVPRICE | average price | index points |

Note: `万得全A_第二轮.csv` uses `date,close,turnover_yi` (`turnover_yi` in RMB 100 mn).

## 3. Holdings, 12 July 2024 (`03_持仓表/持仓表_20240712.csv`, initial reference)

| Original | English | Unit |
| --- | --- | --- |
| 层 | tier | — |
| 标的 | name | — |
| 代码 | code | — |
| 持仓亿元 | position | RMB 100 mn |
| 占净值 | share of NAV | fraction |
| 收盘价_0712 | close on 2024-07-12 | CNY |
| 近一月日均成交亿元 | average daily turnover, trailing one month | RMB 100 mn |
| 总市值亿元_0712 | total market cap on 2024-07-12 | RMB 100 mn |
| 流通市值亿元_0712 | float market cap on 2024-07-12 | RMB 100 mn |

## 4. Holdings, 16 August 2024 (`05_第二轮补充材料/持仓表_20240816.csv`, current book)

| Original | English | Unit |
| --- | --- | --- |
| 层 | tier | — |
| 标的 | name | — |
| 代码 | code | — |
| 持股数 | shares held | shares |
| 持仓亿元 | position | RMB 100 mn |
| 占净值 | share of NAV | fraction |
| 收盘价_0816 | close on 2024-08-16 | CNY |
| 8月上半月日均成交亿元 | average daily turnover, 1–16 August | RMB 100 mn |
