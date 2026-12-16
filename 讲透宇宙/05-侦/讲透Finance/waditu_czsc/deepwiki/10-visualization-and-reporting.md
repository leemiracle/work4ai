<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 10 Visualization and Reporting · fetched 2026-11-12 -->

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.serena/.gitignore](.serena/.gitignore)
- [.serena/project.yml](.serena/project.yml)
- [czsc/utils/backtest_report.py](czsc/utils/backtest_report.py)
- [czsc/utils/echarts_plot.py](czsc/utils/echarts_plot.py)
- [czsc/utils/pdf_report_builder.py](czsc/utils/pdf_report_builder.py)
- [examples/develop/test_trading_view_kline.py](examples/develop/test_trading_view_kline.py)
- [test/test_pdf_report.py](test/test_pdf_report.py)
- [test/test_weights_components.py](test/test_weights_components.py)

</details>



This page provides an overview of the visualization and reporting infrastructure in czsc. It covers the report generation pipeline, the HTML and PDF builder classes, and the plotting utility layer. For details on specific subsystems, see:

- [Backtest Report Generation](#10.1) — `generate_backtest_report`, `generate_html_backtest_report`, `generate_pdf_backtest_report`
- [HTML Report Builder](#10.2) — `HtmlReportBuilder` chainable API
- [PDF Report Builder](#10.3) — `PdfReportBuilder`, reportlab integration
- [Streamlit Components (SVC)](#10.4) — interactive Streamlit visualization components
- [K-line Charting Utilities](#10.5) — `KlineChart`, `kline_pro`, `trading_view_kline`
- [Document Generation](#10.6) — `WordWriter` for `.docx` output

---

## Module Layout

The visualization and reporting code is organized across three main locations:

| Path | Contents |
|---|---|
| `czsc/utils/backtest_report.py` | Top-level report generation functions |
| `czsc/utils/html_report_builder.py` | `HtmlReportBuilder` class |
| `czsc/utils/pdf_report_builder.py` | `PdfReportBuilder` class |
| `czsc/utils/plotting/` | Plotly-based charting primitives |
| `czsc/utils/plotting/backtest.py` | Backtest-specific chart functions |
| `czsc/utils/plotting/weight.py` | Weight distribution chart functions |
| `czsc/utils/plotting/kline.py` | `KlineChart` class |
| `czsc/utils/plotting/common.py` | Shared constants and utilities |
| `czsc/svc/` | Streamlit visualization components |

Sources: [czsc/utils/plotting/__init__.py:1-84](), [czsc/utils/backtest_report.py:1-25]()

---

## Architecture Overview

**Component hierarchy diagram**

```mermaid
graph TD
    A["generate_backtest_report()"] --> B["generate_html_backtest_report()"]
    A --> C["generate_pdf_backtest_report()"]

    B --> D["HtmlReportBuilder"]
    C --> E["PdfReportBuilder"]

    B --> F["WeightBacktest"]
    C --> F

    B --> G["czsc/utils/plotting/backtest.py"]
    C --> G
    C --> H["LongShortComparisonChart"]

    G --> I["plot_backtest_stats()"]
    G --> J["plot_long_short_comparison()"]
    G --> K["get_performance_metrics_cards()"]
    G --> L["plot_colored_table()"]

    D --> M["Bootstrap 5 HTML"]
    E --> N["reportlab PDF\n(STSong-Light font)"]

    H --> F
```

Sources: [czsc/utils/backtest_report.py:1-50](), [czsc/utils/plotting/__init__.py:1-84]()

---

## Report Generation Pipeline

The unified entry point is `generate_backtest_report()` in `czsc/utils/backtest_report.py`. It dispatches to HTML or PDF generation based on the file extension of `output_path`.

**Data flow diagram**

```mermaid
flowchart LR
    IN["DataFrame\ndt,symbol,weight,price"] --> VAL["_validate_input_data()"]
    VAL --> CFG["_prepare_config()"]
    CFG --> WB["WeightBacktest\n(rs_czsc or czsc.py)"]
    WB --> STATS["wb.stats"]
    WB --> DAILY["wb.daily_return"]

    STATS --> METRICS["get_performance_metrics_cards()"]
    DAILY --> CHARTS["_generate_charts() / _generate_pdf_figures()"]

    METRICS --> BUILDER["HtmlReportBuilder\nor PdfReportBuilder"]
    CHARTS --> BUILDER

    BUILDER --> FILE["output_path\n(.html or .pdf)"]
```

Sources: [czsc/utils/backtest_report.py:80-161](), [czsc/utils/backtest_report.py:795-840]()

### Input Data Format

Both report functions require a `DataFrame` with exactly these columns:

| Column | Type | Description |
|---|---|---|
| `dt` | datetime | Timestamp of the bar |
| `symbol` | str | Instrument identifier |
| `weight` | float | Position weight (positive = long, negative = short) |
| `price` | float | Price at time `dt` |

The `_validate_input_data()` function [czsc/utils/backtest_report.py:27-43]() raises `ValueError` if any required column is missing, the DataFrame is empty, or `weight`/`price` contain `NaN`.

### Configuration Parameters

`_prepare_config()` [czsc/utils/backtest_report.py:46-61]() merges user kwargs with defaults:

| Parameter | Default | Description |
|---|---|---|
| `fee_rate` | `0.0002` | One-way transaction cost |
| `digits` | `2` | Decimal precision for weights |
| `weight_type` | `"ts"` | Weight type passed to `WeightBacktest` |
| `yearly_days` | `252` | Trading days per year |
| `n_jobs` | `1` | Parallel worker count |

---

## Plotting Primitives

The `czsc/utils/plotting/` subpackage provides reusable Plotly-based chart functions. All functions return `plotly.graph_objects.Figure` objects.

**Plotting functions by module**

```mermaid
graph LR
    subgraph "plotting/backtest.py"
        PCS["plot_cumulative_returns()"]
        PDA["plot_drawdown_analysis()"]
        PDRD["plot_daily_return_distribution()"]
        PMH["plot_monthly_heatmap()"]
        PBS["plot_backtest_stats()"]
        PCT["plot_colored_table()"]
        PLS["plot_long_short_comparison()"]
        GPMC["get_performance_metrics_cards()"]
    end

    subgraph "plotting/weight.py"
        CTS["calculate_turnover_stats()"]
        CWS["calculate_weight_stats()"]
        PWHK["plot_weight_histogram_kde()"]
        PWCDF["plot_weight_cdf()"]
        PTO["plot_turnover_overview()"]
        PTCA["plot_turnover_cost_analysis()"]
    end

    subgraph "plotting/kline.py"
        KC["KlineChart"]
    end

    subgraph "plotting/common.py"
        FTH["figure_to_html()"]
        AYBL["add_year_boundary_lines()"]
        CONSTS["Color constants\nQuantile constants"]
    end
```

Sources: [czsc/utils/plotting/__init__.py:1-84]()

### Key Charting Functions

| Function | Description |
|---|---|
| `plot_backtest_stats()` | Multi-panel chart: cumulative returns, drawdown, yearly stats, monthly heatmap |
| `plot_long_short_comparison()` | Side-by-side cumulative return curves for long, short, and benchmark strategies |
| `get_performance_metrics_cards()` | Converts `wb.stats` dict into a list of `{"label", "value", "is_positive"}` dicts for metric card rendering |
| `plot_colored_table()` | Renders a DataFrame as a color-coded Plotly table (green = good, red = bad) |
| `add_year_boundary_lines()` | Adds vertical year boundary markers to any Figure |

---

## HtmlReportBuilder

`HtmlReportBuilder` [czsc/utils/html_report_builder.py:13-671]() generates self-contained Bootstrap 5 HTML files. All methods return `self` to enable method chaining.

**HtmlReportBuilder API diagram**

```mermaid
classDiagram
    class HtmlReportBuilder {
        +title: str
        +theme: str
        +sections: list
        +custom_css: list
        +custom_scripts: list
        +chart_count: int
        +add_header(params, subtitle) HtmlReportBuilder
        +add_metrics(metrics, title) HtmlReportBuilder
        +add_chart_tab(name, chart_html, icon, active) HtmlReportBuilder
        +add_charts_section(title) HtmlReportBuilder
        +add_table(df, title, max_rows) HtmlReportBuilder
        +add_section(title, content, icon) HtmlReportBuilder
        +add_footer(text) HtmlReportBuilder
        +add_custom_css(css) HtmlReportBuilder
        +add_custom_script(script) HtmlReportBuilder
        +render() str
        +save(file_path) str
    }
```

Sources: [czsc/utils/html_report_builder.py:13-50]()

### Section Types

Internally, `sections` is a list of `(type, content)` tuples. The recognized types are:

| Type string | Produced by | Description |
|---|---|---|
| `"header"` | `add_header()` | Title, subtitle, parameter badge bar |
| `"metrics"` | `add_metrics()` | Row of metric cards with positive/negative color coding |
| `"chart_tab"` | `add_chart_tab()` | Single tab entry (button + pane); collected by `add_charts_section()` |
| `"charts_section"` | `add_charts_section()` | Tabbed chart container assembled from all `chart_tab` entries |
| `"table"` | `add_table()` | Bootstrap-styled HTML table from a DataFrame |
| `"custom"` | `add_section()` | Free-form HTML section with a header |
| `"footer"` | `add_footer()` | Page footer with generation timestamp |

Sources: [czsc/utils/html_report_builder.py:375-568]()

### Metrics Format

`add_metrics()` accepts a list of dicts:

```
[
    {"label": "年化收益率", "value": "15.3%", "is_positive": True},
    {"label": "最大回撤",   "value": "-8.5%", "is_positive": False},
    {"label": "夏普比率",   "value": "1.85",  "is_positive": True},
]
```

`is_positive=True` → green `metric-positive` CSS class; `is_positive=False` → red `metric-negative`.

Sources: [czsc/utils/html_report_builder.py:378-410]()

### External Dependencies

The generated HTML file requires CDN resources at render time:

- Bootstrap 5.3.0 CSS and JS (`cdn.jsdelivr.net`)
- Bootstrap Icons 1.11.0 (`cdn.jsdelivr.net`)
- Plotly.js (inlined via `fig.to_html(include_plotlyjs=True)` for the first chart)

---

## PdfReportBuilder

`PdfReportBuilder` [czsc/utils/pdf_report_builder.py:193-668]() generates A4 landscape PDF files using `reportlab`. Plotly figures are converted to PNG via `kaleido` before embedding.

**PdfReportBuilder API diagram**

```mermaid
classDiagram
    class PdfReportBuilder {
        +title: str
        +author: str
        +created_at: str
        -_styles: dict
        -_elements: list
        -_toc_entries: list
        -_temp_files: list
        +add_header(params, subtitle) PdfReportBuilder
        +add_metrics(metrics, title) PdfReportBuilder
        +add_chart(fig_or_image, title, height, fit_page, aspect_ratio) PdfReportBuilder
        +add_table(df, title, max_rows) PdfReportBuilder
        +add_section(title, content) PdfReportBuilder
        +add_toc(title) PdfReportBuilder
        +insert_toc_after_header(title, add_page_break) PdfReportBuilder
        +add_page_break() PdfReportBuilder
        +add_footer(text) PdfReportBuilder
        +render() bytes
        +save(file_path) str
    }
```

Sources: [czsc/utils/pdf_report_builder.py:193-230]()

### Page Layout

| Constant | Value | Description |
|---|---|---|
| `PAGE_SIZE` | `landscape(A4)` | Page orientation |
| `MARGIN_TOP/BOTTOM` | `1.5 cm` | Top/bottom margins |
| `MARGIN_LEFT/RIGHT` | `2 cm` | Side margins |
| `FONT_NAME` | `"STSong-Light"` | CID font for Chinese text support |
| `CM_TO_PX` | `37.795` | Conversion factor (96 DPI) |

Sources: [czsc/utils/pdf_report_builder.py:54-65]()

### Figure Embedding

`add_chart()` [czsc/utils/pdf_report_builder.py:424-481]() accepts either a Plotly `Figure` object or an image file path:

- If a Plotly Figure is passed, `_fig_to_image_bytes()` calls `fig.to_image(format="png", scale=2)` via kaleido, writing a temporary PNG file.
- With `fit_page=True`, the image height is calculated to fill the available page content area minus estimated title height (~58 pt).
- Temporary PNG files are cleaned up after `save()` or `render()` via `_cleanup_temp_files()`.

Sources: [czsc/utils/pdf_report_builder.py:136-144](), [czsc/utils/pdf_report_builder.py:424-481]()

### Table of Contents

`_toc_entries` is populated automatically each time `add_chart()`, `add_table()`, or `add_section()` calls `_add_bookmark_and_title()` [czsc/utils/pdf_report_builder.py:410-422](). `insert_toc_after_header()` [czsc/utils/pdf_report_builder.py:308-356]() inserts the TOC block into `_elements` immediately after the first `HRFlowable` (the header separator), which means the TOC appears on the first page with the metrics rather than on its own page when `add_page_break=False`.

---

## Backtest Report Sections

When `generate_html_backtest_report()` or `generate_pdf_backtest_report()` runs, it assembles reports with the following standard sections:

**HTML report layout**

```mermaid
flowchart TD
    H["Header\n(date range, fee rate, digits, yearly_days, symbol count)"]
    M["Metrics Cards\n(年化, 夏普, 卡玛, 最大回撤, 年化波动率, 交易胜率, ...)"]
    T1["Tab: 回测统计\nplot_backtest_stats()"]
    T2["Tab: 多空对比\nplot_long_short_comparison()"]
    F["Footer"]

    H --> M --> T1
    T1 --> T2 --> F
```

**PDF report layout (page sequence)**

```mermaid
flowchart TD
    P1["Page 1: Title + Params + TOC + Metrics Cards"]
    P2["Page 2: 回撤分析\n(_create_pdf_drawdown)"]
    P3["Page 3: 日收益分布\n(_create_pdf_daily_distribution)"]
    P4["Page 4: 月度收益热力图\n(_create_pdf_monthly_heatmap)"]
    P5["Page 5: 多空累计收益曲线\n(_create_long_short_curves_figure)"]
    P6["Page 6: 波动率调整后收益\n(_create_long_short_adjusted_figure)"]
    P7["Page 7: 多空绩效指标对比\n(_create_long_short_table_figure)"]

    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7
```

Sources: [czsc/utils/backtest_report.py:164-195](), [czsc/utils/backtest_report.py:736-792]()

---

## LongShortComparisonChart

`LongShortComparisonChart` [czsc/utils/backtest_report.py:225-336]() is a helper class that runs four separate `WeightBacktest` instances to compare strategy decompositions:

| Strategy name | Weight transformation |
|---|---|
| `"原始策略"` | Unchanged weights |
| `"策略多头"` | `weight.clip(lower=0)` — long-only |
| `"策略空头"` | `weight.clip(upper=0)` — short-only |
| `"基准等权"` | All weights set to `1` with `weight_type="ts"` |

Daily returns from all four strategies are pivoted into a single DataFrame and passed to `plot_long_short_comparison()`.

Sources: [czsc/utils/backtest_report.py:225-336]()

---

## Streamlit Components

The `czsc/svc/` module contains Streamlit-based components for interactive analysis. These are documented in detail in [Streamlit Components Library (SVC)](#10.4). The weight-related components (`show_weight_ts`, `show_weight_dist`, `show_weight_cdf`, `show_weight_abs`) rely on the same `czsc/utils/plotting/weight.py` functions used in the report builders.

Sources: [test/test_weights_components.py:14-15]()

---

## Quick Usage Reference

### Generate HTML report

```python
from czsc.utils.backtest_report import generate_backtest_report

generate_backtest_report(
    df,                          # DataFrame with dt, symbol, weight, price
    output_path="report.html",
    title="策略回测报告",
    fee_rate=0.0002,
    yearly_days=252
)
```

### Generate PDF report

```python
from czsc.utils.backtest_report import generate_backtest_report

generate_backtest_report(
    df,
    output_path="report.pdf",   # .pdf extension triggers PDF path
    title="策略回测报告",
)
```

### Custom HTML report with HtmlReportBuilder

```python
from czsc.utils.html_report_builder import HtmlReportBuilder

builder = (
    HtmlReportBuilder(title="自定义报告")
    .add_header({"日期": "2024-01-01"}, subtitle="副标题")
    .add_metrics([{"label": "年化", "value": "15%", "is_positive": True}])
    .add_chart_tab("收益图", plotly_fig.to_html(...), active=True)
    .add_charts_section()
    .add_footer()
)
builder.save("custom.html")
```

Sources: [examples/use_backtest_report.py:1-80](), [examples/use_html_report_builder.py:13-68]()

---

