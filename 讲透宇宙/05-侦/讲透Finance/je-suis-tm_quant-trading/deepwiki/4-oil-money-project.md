<!-- source: DeepWiki mcp.deepwiki.com · repo je-suis-tm/quant-trading · page 4 Oil Money Project · fetched 2026-11-12 -->

# Oil Money Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Oil Money project/oil production/oil production choropleth.csv](Oil Money project/oil production/oil production choropleth.csv)
- [Oil Money project/oil production/oil production choropleth.py](Oil Money project/oil production/oil production choropleth.py)
- [Oil Money project/preview/cop vs gold.png](Oil Money project/preview/cop vs gold.png)
- [Oil Money project/preview/cop vs mxn.png](Oil Money project/preview/cop vs mxn.png)
- [Oil Money project/preview/cop vs usd vs mxn.png](Oil Money project/preview/cop vs usd vs mxn.png)
- [Oil Money project/preview/cop vs usd.png](Oil Money project/preview/cop vs usd.png)
- [Oil Money project/preview/rub stepwise1.png](Oil Money project/preview/rub stepwise1.png)
- [Oil Money project/preview/rub stepwise2.png](Oil Money project/preview/rub stepwise2.png)

</details>



This document covers the Oil Money Project, which analyzes relationships between oil production and currencies in various countries. The project examines how currencies of oil-producing nations correlate with each other and with commodities like gold.

## Overview

The Oil Money Project consists of two main components:

1. Oil Production Visualization - Creates choropleth maps to display global oil production
2. Currency Analysis - Examines relationships between currencies and commodities with a focus on oil-producing nations

## Components

### Oil Production Visualization

This component creates interactive choropleth maps of global oil production using the `folium` library. The implementation visualizes oil production data geographically, helping to identify major oil-producing countries and their relative output levels.

```mermaid
graph TD
    subgraph "Oil Production Visualization"
        A["load_production_data()"] --> B["normalize_data()"]
        B --> C["create_folium_map()"]
        C --> D["add_choropleth_layer()"]
        D --> E["add_layer_controls()"]
        E --> F["display_map()"]
    end
    
    A --> A1["oil_production_choropleth.csv"]
    D --> D1["worldmapshape.json"]
```

The primary implementation is in [Oil Money project/oil production/oil production choropleth.py](). Key features include:

1. Loading oil production data from a CSV file
2. Normalizing production values by dividing by 1000
3. Creating a map centered at coordinates (30, 50) with zoom level 4
4. Adding a choropleth layer using a GeoJSON file for country shapes
5. Configuring color scale and threshold values for production data
6. Adding interactive layer controls

Sources: `Oil Money project/oil production/oil production choropleth.py`

### Currency Analysis

Based on the preview files, this component analyzes relationships between currencies and commodities, with a particular focus on:

1. Comparative analysis of currencies from oil-producing countries
2. Correlation between currencies and commodities like gold
3. Stepwise analysis of specific currencies (e.g., Russian Ruble)

```mermaid
graph TD
    subgraph "Currency Analysis"
        A["collect_currency_data()"] --> B["process_currency_data()"]
        C["collect_commodity_data()"] --> D["process_commodity_data()"]
        
        B --> E["generate_currency_comparisons()"]
        D --> F["generate_currency_commodity_comparisons()"]
        
        E --> G["cop_vs_mxn_analysis"]
        E --> H["cop_vs_usd_vs_mxn_analysis"]
        
        F --> I["cop_vs_gold_analysis"]
        
        J["collect_rub_data()"] --> K["perform_stepwise_analysis()"]
        K --> L["generate_rub_stepwise_plots()"]
    end
```

The currency analysis examines:

- **Colombian Peso (COP) vs Mexican Peso (MXN)**: Comparing currencies of two oil-producing countries
- **COP vs USD vs MXN**: Adding USD as a reference currency
- **COP vs Gold**: Examining correlation with a commodity
- **Russian Ruble (RUB) Stepwise Analysis**: Detailed analysis of a major oil producer's currency

Sources: `Oil Money project/preview/cop vs mxn.png`, `Oil Money project/preview/cop vs usd vs mxn.png`, `Oil Money project/preview/cop vs gold.png`, `Oil Money project/preview/rub stepwise1.png`, `Oil Money project/preview/rub stepwise2.png`

## Project Architecture

The overall architecture of the Oil Money Project integrates the oil production visualization with currency analysis components:

```mermaid
graph TD
    subgraph "Oil Money Project"
        A["Data Collection"] --> B["Data Processing"]
        B --> C["Visualization & Analysis"]
        
        A --> A1["oil_production_data"]
        A --> A2["currency_exchange_data"]
        A --> A3["commodity_price_data"]
        
        B --> B1["production_data_processing"]
        B --> B2["currency_data_processing"]
        B --> B3["commodity_data_processing"]
        
        C --> C1["choropleth_map_generation"]
        C --> C2["currency_comparison_plots"]
        C --> C3["currency_commodity_plots"]
        C --> C4["stepwise_analysis_plots"]
    end
```

The project follows a typical data analysis workflow:

1. **Data Collection**: Gathering oil production data, currency exchange rates, and commodity prices
2. **Data Processing**: Normalizing data and preparing it for visualization
3. **Visualization & Analysis**: Creating choropleth maps and comparative plots
4. **Insight Generation**: Identifying patterns and correlations

Sources: `Oil Money project/oil production/oil production choropleth.py`, `Oil Money project/preview/cop vs mxn.png`, `Oil Money project/preview/cop vs usd vs mxn.png`, `Oil Money project/preview/cop vs gold.png`, `Oil Money project/preview/rub stepwise1.png`, `Oil Money project/preview/rub stepwise2.png`

## Implementation Example: Oil Production Choropleth Map

The choropleth map implementation demonstrates how the project visualizes global oil production:

```python
# Create base map
m = folium.Map(location=(30, 50), zoom_start=4)

# Add choropleth layer
m.choropleth(
  geo_data=(open("worldmapshape.json", encoding="utf_8_sig").read()),
  name='choropleth',
  data=df,
  columns=['Country', 'Oil Production'],
  key_on='properties.name',
  fill_color='YlOrRd',
  fill_opacity=0.7,
  line_opacity=0.2,
  legend_name='Oil Production Thousand Barrels/Day',
  threshold_scale=[0.0, 1.0, 150.0, 800.0, 2000.0, 4000.0]
)

# Add layer control for interactivity
folium.LayerControl().add_to(m)
```

The code:
1. Creates a `folium.Map` centered at coordinates (30, 50)
2. Adds a choropleth layer using country shape data from a GeoJSON file
3. Links the visual representation to oil production data from a pandas DataFrame
4. Configures visualization parameters including color scale and thresholds
5. Adds interactive layer controls to the map

Sources: `Oil Money project/oil production/oil production choropleth.py`

## Potential Applications

The Oil Money Project provides insights that can be valuable for:

1. **Economic Analysis**: Understanding how oil production relates to currency values
2. **Investment Strategies**: Identifying patterns in currency movements for oil-producing countries
3. **Commodity-Currency Relationships**: Examining how currencies correlate with commodities like gold
4. **Comparative Analysis**: Studying relative economic impacts across different oil-producing nations

By visualizing oil production globally and analyzing currency relationships, the project offers a framework for understanding the complex interactions between oil markets and currency values.

Sources: `Oil Money project/oil production/oil production choropleth.py`, `Oil Money project/preview/cop vs mxn.png`, `Oil Money project/preview/cop vs usd vs mxn.png`, `Oil Money project/preview/cop vs gold.png`, `Oil Money project/preview/rub stepwise1.png`, `Oil Money project/preview/rub stepwise2.png`

---

