<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akquant · page 9 Visualization and Reporting · fetched 2026-11-12 -->

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/74_indicator_scripts.py](examples/74_indicator_scripts.py)
- [python/akquant/backtest/_viz.py](python/akquant/backtest/_viz.py)
- [python/akquant/chart/__init__.py](python/akquant/chart/__init__.py)
- [python/akquant/chart/_normalize.py](python/akquant/chart/_normalize.py)
- [python/akquant/chart/d3kline.py](python/akquant/chart/d3kline.py)
- [python/akquant/lwc/_drawings.py](python/akquant/lwc/_drawings.py)
- [python/akquant/lwc/_payload.py](python/akquant/lwc/_payload.py)
- [python/akquant/lwc/_template.py](python/akquant/lwc/_template.py)
- [python/akquant/lwc/review.py](python/akquant/lwc/review.py)
- [python/akquant/plot/indicator.py](python/akquant/plot/indicator.py)
- [scripts/check_docs_api_examples.py](scripts/check_docs_api_examples.py)
- [tests/test_chart_d3kline.py](tests/test_chart_d3kline.py)
- [tests/test_chart_normalize.py](tests/test_chart_normalize.py)
- [tests/test_indicator_dual_stream.py](tests/test_indicator_dual_stream.py)
- [tests/test_lwc_drawings.py](tests/test_lwc_drawings.py)
- [tests/test_lwc_review.py](tests/test_lwc_review.py)
- [tests/test_viz_namespace.py](tests/test_viz_namespace.py)

</details>



The purpose of this page is to provide a high-level overview of `akquant`'s visualization, reporting, charting, drawing, and indicator streaming capabilities. The framework aggregates these features under the `result.viz` namespace and specialized modules such as `akquant.lwc` and `akquant.chart`, keeping heavy plotting dependencies optional via lazy imports [python/akquant/backtest/_viz.py:1-10](), [python/akquant/chart/__init__.py:1-6]().

For deep technical details, implementation specifics, and template assets, please refer to the child pages:
- [Reports and Dashboards](#9.1)
- [Lightweight Charts Review](#9.2)
- [Drawing API and Indicator Streaming](#9.3)

---

```mermaid
graph TD
    A["BacktestResult"] --> B["VizNamespace"]
    B --> C["plot_dashboard"]
    B --> D["plot_indicators"]
    B --> E["plot_report"]
    B --> F["quantstats"]
    B --> G["plot_kline_review"]
    
    subgraph "Code Entity Space"
    B["python/akquant/backtest/_viz.py: VizNamespace"]
    G["python/akquant/lwc/review.py: plot_kline_review"]
    end
```
*Figure 1: Visualization Architecture Namespace Mapping*

Sources: [python/akquant/backtest/_viz.py:22-30](), [python/akquant/lwc/review.py:30-43]()

---

## 9.1 Reports and Dashboards

The `VizNamespace` class serves as the unified entry point for all post-backtest reporting, exposed directly on `BacktestResult` instances via `result.viz` [python/akquant/backtest/_viz.py:22-30](). It provides methods to generate interactive Plotly dashboards, multi-panel indicator history charts, native static HTML reports optimized for Chinese market conventions and audit trails, and industry-standard QuantStats layout reports [python/akquant/backtest/_viz.py:39-192]().

Each reporting method manages its own lazy import checks, printing informative installation hints if optional dependencies like `plotly` or `quantstats` are missing [python/akquant/backtest/_viz.py:50-57](), [python/akquant/backtest/_viz.py:175-182](). For detailed documentation on report builders, benchmark alignment, and custom metrics, see [Reports and Dashboards](#9.1).

Sources: [python/akquant/backtest/_viz.py:22-192]()

---

## 9.2 Lightweight Charts Review

The `akquant.lwc` module provides offline, self-contained interactive candlestick reviews powered by TradingView's Lightweight Charts library [python/akquant/lwc/review.py:30-43](). By combining `BacktestResult` trade records with OHLCV market data via `build_review_payload()`, the module produces clean JSON payloads containing candles, volume histograms with directional flags, trade execution markers, and strategy drawings [python/akquant/lwc/_payload.py:1-80](), [python/akquant/lwc/_payload.py:123-165]().

The rendering pipeline escapes HTML titles and sanitizes JSON strings to prevent script injection vulnerabilities while supporting dynamic light/dark theme toggling without DOM reconstruction [python/akquant/lwc/_template.py:1-10](), [python/akquant/lwc/_template.py:102-104](). For detailed instructions on template configuration, payload structure, and the `review()` workflow, see [Lightweight Charts Review](#9.2).

---

```mermaid
graph TD
    A["BacktestResult"] --> B["build_review_payload"]
    C["MarketDataDataFrame"] --> B
    B --> D["_template.py render_review_html"]
    D --> E["plot_kline_review HTML File"]
    
    subgraph "Code Entity Space"
    B["python/akquant/lwc/_payload.py: build_review_payload"]
    D["python/akquant/lwc/_template.py: render_review_html"]
    E["python/akquant/lwc/review.py: plot_kline_review"]
    end
```
*Figure 2: LWC Review Pipeline Mapping*

Sources: [python/akquant/lwc/_payload.py:191-192](), [python/akquant/lwc/_template.py:1-10](), [python/akquant/lwc/review.py:30-43]()

Sources: [python/akquant/lwc/_payload.py:1-192](), [python/akquant/lwc/_template.py:1-104](), [python/akquant/lwc/review.py:30-91]()

---

## 9.3 Drawing API and Indicator Streaming

Strategies can visually annotate charts during execution using the `self.draw` primitive namespace [tests/test_lwc_drawings.py:65-68](). Supported geometric primitives include lines, boxes, labels, polylines, Fibonacci retracement levels, and 9-grid HTML tables [python/akquant/chart/_drawing.py:8-32](). 

The `akquant.chart` module acts as the single source of truth for stateless normalization—converting pane identifiers into integer row indices, standardizing render types, and mapping timestamps to epoch milliseconds [python/akquant/chart/_normalize.py:1-18](). These normalized drawing objects and indicator streams are processed by `to_lwc_drawings()` for alignment against bar indexes [python/akquant/lwc/_drawings.py:68-75](). For complete documentation on drawing primitives, validation rules, and real-time streaming sinks, see [Drawing API and Indicator Streaming](#9.3).

Sources: [python/akquant/chart/__init__.py:1-32](), [python/akquant/chart/_normalize.py:1-128](), [python/akquant/lwc/_drawings.py:68-141]()

---

