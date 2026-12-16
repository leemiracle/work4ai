<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · extra page Data Pipeline Scripts · fetched 2026-11-17 -->

# Data Pipeline Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/01_Market_Research_Agent/scripts/README.md](Agents/01_Market_Research_Agent/scripts/README.md)
- [Agents/01_Market_Research_Agent/scripts/make_sample.py](Agents/01_Market_Research_Agent/scripts/make_sample.py)
- [Agents/01_Market_Research_Agent/scripts/market_metrics.py](Agents/01_Market_Research_Agent/scripts/market_metrics.py)
- [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py](Agents/01_Market_Research_Agent/scripts/shaduola_parser.py)

</details>



This page details the scripts responsible for data acquisition, normalization, and metric calculation within the Market Research Agent module. These scripts ensure that raw market data, often inconsistent and messy, is transformed into a standardized, clean, and enriched format suitable for consumption by subsequent agents and human analysis. The core principle is to perform deterministic calculations via scripts, reserving LLM reasoning for interpretation and strategic decision-making [Agents/01_Market_Research_Agent/scripts/README.md:3-6]().

The data pipeline consists of three main scripts:
1.  `make_sample.py`: Generates synthetic market data for testing and demonstration purposes.
2.  `shaduola_parser.py`: Standardizes raw market data from various platforms into a consistent JSON schema.
3.  `market_metrics.py`: Calculates key market metrics and insights from the normalized data.

## 1. `make_sample.py` — Synthetic Data Generation

The `make_sample.py` script creates a synthetic CSV file representing a category export table, intentionally including "dirty data" formats. This allows immediate validation of the data pipeline scripts without needing real-world data [Agents/01_Market_Research_Agent/scripts/make_sample.py:4-7]().

### Implementation Details

The script generates data for various fields, including:
*   **Brands**: A mix of prominent brands and generic/no-name brands to simulate market conditions [Agents/01_Market_Research_Agent/scripts/make_sample.py:20-23]().
*   **Sellers**: Designed to naturally form a CR10 concentration with a few large sellers and many small ones [Agents/01_Market_Research_Agent/scripts/make_sample.py:26-29]().
*   **Product Configurations**: Power, load, and foldable attributes are generated, with `500W` and `150kg` being mainstream [Agents/01_Market_Research_Agent/scripts/make_sample.py:31-33]().
*   **Price and Sales**: A price range (1500–3200) is defined, with sales concentrated between 1800–2400 to create identifiable valleys for price band detection [Agents/01_Market_Research_Agent/scripts/make_sample.py:36-39]().
*   **Config-Price Correlation**: Product configurations are assigned based on price tiers. This is crucial to ensure that "opportunity configurations" identified by `market_metrics.py` are meaningful, reflecting real-world correlations where higher power often correlates with higher price [Agents/01_Market_Research_Agent/scripts/make_sample.py:54-61]().

### Data Dirtiness Simulation

The `dirty()` function [Agents/01_Market_Research_Agent/scripts/make_sample.py:69-90]() randomly applies various formatting issues to numerical values, such as:
*   Currency symbols (`R$`, `¥`, `USD`)
*   Thousands separators (dots, commas)
*   European decimal formats (comma as decimal)

The `age_dirty()` function [Agents/01_Market_Research_Agent/scripts/make_sample.py:93-101]() similarly introduces varied formats for listing age (e.g., "30天", "2个月", "2025-06-15").

### Example Usage

```bash
python make_sample.py
```

This command generates `sample_patinete_eletrico.csv` in the `../samples/` directory [Agents/01_Market_Research_Agent/scripts/make_sample.py:105-106]().

Sources:
*   `Agents/01_Market_Research_Agent/scripts/make_sample.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## 2. `shaduola_parser.py` — Data Normalization

The `shaduola_parser.py` script is responsible for standardizing raw category export data (CSV/XLSX) into a consistent JSON format. It handles various "dirty data" scenarios and column name variations [Agents/01_Market_Research_Agent/scripts/README.md:33-34]().

### Data Flow

1.  **Input**: Raw market data file (CSV, TSV, XLSX) [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:143-187]().
2.  **Column Mapping**: Identifies and maps raw column names to a standard set of field names using `DEFAULT_MAPPING` [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:30-43]() and optional custom mappings [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:189-201]().
3.  **Data Cleaning and Type Conversion**:
    *   `_to_number()`: Converts various numerical formats (currency, thousands separators, Chinese units like "万", "亿") into standard floats [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:65-113]().
    *   `_to_days()`: Converts listing age strings (e.g., "30天", "2个月", "2025-06-15") into an integer number of days [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:115-137]().
    *   Handles common null markers like `-`, `N/A`, `暂无` [Agents/01_Market_Research_Agent/scripts/shaduola_parser.py:81-82]().
    *   Calculates `monthly_revenue` if missing, using `price × monthly_sales` [Agents/01_Market_Research_Agent/scripts/README.md:50]().
4.  **Output**: A JSON file with a standardized schema [Agents/01_Market_Research_Agent/scripts/README.md:65-81]().

### Supported Dirty Data Scenarios

The script handles a wide range of dirty data formats [Agents/01_Market_Research_Agent/scripts/README.md:38-50]():

| Situation          | Example                     | Processed Result |
| :----------------- | :-------------------------- | :--------------- |
| Currency Symbols   | `R$ 2.199,90` / `¥1,234.56` | `2199.90`        |
| Thousands (dot)    | `1.234`                     | `1234`           |
| Thousands (comma)  | `1,234`                     | `1234`           |
| European Decimal   | `1.234,56`                  | `1234.56`        |
| Chinese Units      | `1.2万` / `3000+`           | `12000` / `3000` |
| Null Markers       | `-` / `N/A` / `暂无`        | `None`           |
| Listing Age        | `30天` / `2个月`            | Days (integer)   |
| Missing Revenue    | —                           | `Price × Sales`  |

### Output Schema

The normalized JSON output follows a strict schema [Agents/01_Market_Research_Agent/scripts/README.md:65-81]():

```json
{
  "meta": {
    "source_file": "data.csv",
    "row_count_raw": 50,
    "row_count_kept": 50,
    "column_map": { "price": "价格", "monthly_sales": "月销量" }
  },
  "items": [
    {
      "title": "...", "price": 2199.0, "monthly_sales": 210,
      "monthly_revenue": 461790.0,
      "seller": "...", "brand": "...", "rating": 4.6,
      "review_count": 126, "listing_age_days": 420,
      "url": "...", "category": null
    }
  ]
}
```

### Example Usage

```bash
# Profile column recognition (first time with new data source)
python shaduola_parser.py ../samples/sample_patinete_eletrico.csv --profile

# Convert and normalize
python shaduola_parser.py ../samples/sample_patinete_eletrico.csv
```

Sources:
*   `Agents/01_Market_Research_Agent/scripts/shaduola_parser.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## 3. `market_metrics.py` — Metric Calculation

The `market_metrics.py` script takes the normalized JSON data as input and calculates various market metrics, generating both a machine-readable JSON and a human-readable Markdown report [Agents/01_Market_Research_Agent/scripts/README.md:28-29](). This script implements deterministic calculations, ensuring consistency and freeing the LLM agent to focus on interpretation [Agents/01_Market_Research_Agent/scripts/market_metrics.py:6-8]().

### Data Flow

1.  **Input**: Normalized JSON file from `shaduola_parser.py`.
2.  **Metric Calculation**: Computes various market metrics.
3.  **Output**:
    *   `<name>.metrics.json`: Structured JSON output for agents/downstream scripts.
    *   `<name>.metrics.md`: Human-readable Markdown report, serving as primary input for the Agent.

### Key Functions and Metrics

The script calculates metrics across several categories, aligning with SOP sections [Agents/01_Market_Research_Agent/scripts/README.md:89-97]():

#### 3.1. Market Capacity (`market_capacity`)

Calculates overall market size indicators [Agents/01_Market_Research_Agent/scripts/market_metrics.py:49-67]():
*   `item_count`: Number of items.
*   `total_monthly_sales`: Total monthly sales volume.
*   `total_monthly_revenue`: Total monthly revenue.
*   `avg_price`, `median_price`, `price_min`, `price_max`: Price distribution.
*   `avg_monthly_sales_per_item`: Average sales per product.
*   `implied_avg_price`: Total revenue / total sales.

#### 3.2. Concentration (`_concentration`)

Calculates brand and seller concentration using CR-n (Concentration Ratio) and HHI (Herfindahl-Hirschman Index) [Agents/01_Market_Research_Agent/scripts/market_metrics.py:73-126]():
*   `subject_count`: Number of unique brands/sellers.
*   `crN`: Concentration ratio for the top N entities (default N=10).
*   `cr3`: Concentration ratio for the top 3 entities.
*   `hhi`: Herfindahl-Hirschman Index, indicating market concentration (higher value = more concentrated).
*   `top_list`: List of top N brands/sellers by revenue, including their share of revenue, sales, and item count.

**CR-n Trap**: The script automatically detects when the number of subjects is less than or equal to `n` for CR-n, in which case CR-n is always 100% and meaningless. It then suggests using CR3 and HHI instead [Agents/01_Market_Research_Agent/scripts/market_metrics.py:93-100]().

#### 3.3. Price Bands and Valley Detection (`price_bands`)

Implements SOP 1.4 for identifying price bands by detecting "valleys" in the sales distribution curve [Agents/01_Market_Research_Agent/scripts/market_metrics.py:133-229]().
*   **Equal-width bins**: Divides the price range into `n_bins` (default 10) and aggregates sales/revenue per bin [Agents/01_Market_Research_Agent/scripts/market_metrics.py:157-172]().
*   **Valley Detection**: Identifies local minima in the sales curve.
    *   **No Smoothing**: Detects valleys on the raw sales curve to avoid smoothing out sharp, real valleys [Agents/01_Market_Research_Agent/scripts/market_metrics.py:108-110]().
    *   **Significance Filter**: Filters out noise by requiring a minimum drop percentage (default 15%) relative to neighboring bins [Agents/01_Market_Research_Agent/scripts/market_metrics.py:176-187]().
    *   **Max Bands**: Limits the number of suggested price bands (default 5), prioritizing deeper valleys if more are found [Agents/01_Market_Research_Agent/scripts/market_metrics.py:200-206]().

#### 3.4. Configuration Cross-Tables (`config_cross_table`)

Analyzes product configurations (e.g., "功率", "承重") to identify market demand and competitive landscape for each configuration value [Agents/01_Market_Research_Agent/scripts/market_metrics.py:235-340]().
*   **Configuration Extraction**:
    *   Reads directly from specified `--config-fields` if available [Agents/01_Market_Research_Agent/scripts/README.md:135]().
    *   Attempts to extract configurations from product titles using regex (e.g., `500W`, `150kg`) if fields are not present [Agents/01_Market_Research_Agent/scripts/README.md:136]().
*   **Metrics per Config Value**: For each unique configuration value, it calculates:
    *   `item_count`, `item_share`
    *   `total_sales`, `sales_share`
    *   `avg_sales_per_item`
*   **Four-Dimensional Judgment (SOP 1.5)**: Automatically tags each configuration value based on predefined conditions [Agents/01_Market_Research_Agent/scripts/README.md:143-152]():
    *   `总销量高→需求大` (High total sales → High demand): Sales share ≥ 25%.
    *   `单品效率高` (High single-item efficiency): Average sales > overall average × 1.2.
    *   `主流配置→竞争激烈` (Mainstream config → Fierce competition): Item share > overall share × 1.5.
    *   `★机会配置` (Opportunity config): Item count ≤ 30% AND average sales > overall average × 1.2 (low supply, high efficiency).

### Example Usage

```bash
python market_metrics.py ../samples/sample_patinete_eletrico.normalized.json \
    --bins 10 --config-fields "功率,承重"
```

Sources:
*   `Agents/01_Market_Research_Agent/scripts/market_metrics.py`
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## Data Pipeline Overview

The following diagram illustrates the flow of data through the scripts:

```mermaid
graph TD
    A[Raw Market Data<br>(CSV/XLSX)] --> B(shaduola_parser.py);
    B -- "Normalized JSON" --> C(market_metrics.py);
    C -- "Metrics JSON" --> D[Agent Input<br>(01_Market_Research_Agent)];
    C -- "Metrics Markdown" --> D;
    E[make_sample.py] --> F[Synthetic Raw Data<br>(CSV)];
    F --> B;

    subgraph "Data Pipeline Scripts"
        B; C; E;
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Data Pipeline Flow**

Sources:
*   `Agents/01_Market_Research_Agent/scripts/README.md`

## Script Interactions and Outputs

```mermaid
graph TD
    subgraph "Input Data"
        RawCSV[Raw CSV/XLSX File]
        SyntheticCSV[Synthetic CSV File<br>(sample_patinete_eletrico.csv)]
    end

    subgraph "Scripts"
        MakeSample[make_sample.py]
        ShaduolaParser[shaduola_parser.py]
        MarketMetrics[market_metrics.py]
    end

    subgraph "Output Data"
        NormalizedJSON[Normalized JSON File<br>(*.normalized.json)]
        MetricsJSON[Metrics JSON File<br>(*.metrics.json)]
        MetricsMD[Metrics Markdown File<br>(*.metrics.md)]
    end

    MakeSample --> SyntheticCSV;
    RawCSV --> ShaduolaParser;
    SyntheticCSV --> ShaduolaParser;
    ShaduolaParser -- "Standardized Data" --> NormalizedJSON;
    NormalizedJSON --> MarketMetrics;
    MarketMetrics -- "Structured Metrics" --> MetricsJSON;
    MarketMetrics -- "Human-Readable Report" --> MetricsMD;

    style RawCSV fill:#fff,stroke:#333,stroke-width:2px
    style SyntheticCSV fill:#fff,stroke:#333,stroke-width:2px
    style NormalizedJSON fill:#fff,stroke:#333,stroke-width:2px
    style MetricsJSON fill:#fff,stroke:#333,stroke-width:2px
    style MetricsMD fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Script Interaction and Data Artifacts**

Sources:
*   `Agents/01_Market_Research_Agent/scripts/README.md`

---

