<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/population-dynamics · page 1 PDFM Embeddings Overview · fetched 2026-11-24 -->

# PDFM Embeddings Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Population Dynamics Foundation Model (PDFM) Embeddings system, explaining what these embeddings are, how they are generated, and their architectural design. It serves as the foundation for understanding the PDFM ecosystem before exploring more specific aspects such as usage patterns and applications.

For detailed information about key terminology and concepts, see [Key Concepts and Terminology](#1.1). For a deeper dive into the technical architecture, refer to [System Architecture](#1.2).

## What are PDFM Embeddings?

PDFM Embeddings are condensed vector representations designed to capture complex, multidimensional interactions among human behaviors, environmental factors, and local contexts at specific geographical locations. These embeddings transform diverse aggregated data sources into a unified vector space that preserves crucial spatial relationships while ensuring privacy.

At their core, PDFM Embeddings provide a rich, location-specific snapshot of population dynamics that can serve as powerful features for geospatial prediction tasks across various domains.

Sources: [README.md:1-3]()

## Generation Process and Data Sources

PDFM Embeddings are generated using a Graph Neural Network (GNN) model trained on a diverse set of aggregated features:

```mermaid
flowchart TD
    A["Raw Data Collection"] --> B["Data Aggregation"]
    B --> C["GNN Model Training"]
    C --> D["PDFM Embeddings Generation"]
    
    subgraph "Data Sources"
    DS1["Aggregated Search Trends"]
    DS2["Aggregated Maps Data"]
    DS3["Aggregated Busyness Patterns"]
    DS4["Weather & Air Quality Data"]
    end
    
    DS1 --> A
    DS2 --> A
    DS3 --> A
    DS4 --> A
    
    D --> E1["County-Level Embeddings"]
    D --> E2["ZIP Code-Level Embeddings"]
```

**Diagram: PDFM Embeddings Generation Process**

Sources: [README.md:7-13]()

The GNN model processes these input data sources to create embeddings at two geographic granularities:
1. **County-level embeddings**: Covering all counties in the contiguous United States
2. **ZIP code-level embeddings**: Covering all ZIP codes in the contiguous United States

These embeddings are generated through spatial and temporal aggregation that preserves privacy while maintaining the rich contextual information needed for predictive modeling.

Sources: [README.md:13-15]()

## System Architecture

The PDFM Embeddings system is designed as a foundation model that can be integrated into various downstream applications and prediction tasks.

```mermaid
flowchart LR
    A["PDFM Embeddings"] --> B["Usage Pathways"]
    
    subgraph "Usage Pathways"
        B1["Enhance Existing Models"]
        B2["Build New Models"]
    end
    
    B1 --> C1["Prepare Ground Truth"]
    C1 --> D1["Use as Geospatial Covariates"]
    D1 --> E1["Train Adapter Model"]
    
    B2 --> C2["Choose Prediction Model"]
    C2 --> D2["Use Embeddings as Features"]
    D2 --> E2["Train Model on Target Variable"]
    
    subgraph "Application Domains"
        F1["Population Health Analysis"]
        F2["Socioeconomic Modeling"]
        F3["Retail Location Optimization"]
        F4["Marketing and Sales"]
    end
    
    E1 --> F1
    E1 --> F2
    E1 --> F3
    E1 --> F4
    
    E2 --> F1
    E2 --> F2
    E2 --> F3
    E2 --> F4
```

**Diagram: PDFM Embeddings Usage Architecture**

Sources: [README.md:36-47]()

The system architecture supports two primary usage patterns:

1. **Enhancing Existing Models**: Integrating PDFM Embeddings as geospatial covariates to improve the performance of existing prediction models.

2. **Building New Models**: Using PDFM Embeddings as primary input features for new prediction models, potentially combined with other relevant data.

Both approaches leverage the rich contextual information captured in the embeddings to improve geospatial prediction tasks.

Sources: [README.md:41-47]()

## Relationship to Demo Applications

The repository includes several demonstration notebooks that showcase different applications of PDFM Embeddings:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Demo Applications"]
    
    subgraph "Demo Applications"
        B1["Nowcasting"]
        B2["Superresolution & Imputation"]
        B3["Forecasting with TimesFM"]
        B4["Earth Engine Integration"]
    end
    
    B1 --> C1["County-level prediction using\npartial present-day data"]
    B2 --> C2["Predicting ZIP-level from\ncounty-level training"]
    B3 --> C3["Spatiotemporal forecasting\nwith time series model"]
    B4 --> C4["Predicting geospatial data\nlike nighttime lights"]
    
    subgraph "Implementation Notebooks"
        D1["pdfm_nowcasting.ipynb"]
        D2["pdfm_superresolution_and_imputation.ipynb"]
        D3["pdfm_timesfm_forecasting_final.ipynb"]
        D4["pdfm_earth_engine.ipynb"]
    end
    
    C1 --> D1
    C2 --> D2
    C3 --> D3
    C4 --> D4
```

**Diagram: PDFM Embeddings Demo Applications**

Sources: [README.md:49-56]()

These demo applications illustrate the versatility of PDFM Embeddings across different geospatial prediction tasks:

| Application | Purpose | Notebook |
|-------------|---------|----------|
| Nowcasting | Predicting current outcomes using partial present-day data | pdfm_nowcasting.ipynb |
| Superresolution & Imputation | Converting county-level insights to ZIP-level predictions | pdfm_superresolution_and_imputation.ipynb |
| Temporal Forecasting | Combining with TimesFM for spatiotemporal prediction | pdfm_timesfm_forecasting_final.ipynb |
| Earth Engine Integration | Predicting geospatial data such as nighttime lights | pdfm_earth_engine.ipynb |

Sources: [README.md:53-56]()

## Applications and Use Cases

PDFM Embeddings are designed to support a wide range of geospatial prediction tasks across multiple domains:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Application Domains"]
    
    subgraph "Application Domains"
        B1["Population Health"]
        B2["Socioeconomic Analysis"]
        B3["Retail Analytics"]
        B4["Marketing Optimization"]
    end
    
    B1 --> C1["Disease prevalence prediction"]
    B1 --> C2["Population health risk assessment"]
    
    B2 --> D1["Economic indicator modeling"]
    B2 --> D2["Living condition analysis"]
    
    B3 --> E1["Store location optimization"]
    B3 --> E2["Market expansion planning"]
    B3 --> E3["Demand forecasting"]
    
    B4 --> F1["Region characterization"]
    B4 --> F2["Similar area identification"]
    B4 --> F3["Marketing campaign optimization"]
```

**Diagram: PDFM Embeddings Application Domains**

Sources: [README.md:23-30]()

The embeddings are particularly valuable for applications that benefit from understanding the complex interplay between human behaviors, environmental factors, and local contexts. By capturing these multidimensional relationships, PDFM Embeddings can improve prediction accuracy for various geospatial tasks.

Sources: [README.md:23-30]()

## Integration with Benchmark Datasets

The repository includes benchmark datasets that can be used alongside PDFM Embeddings to evaluate performance across various prediction tasks:

```mermaid
flowchart LR
    A["PDFM Embeddings"] --> B["Benchmark Tasks"]
    
    subgraph "Benchmark Tasks"
        B1["Interpolation"]
        B2["Superresolution"]
        B3["Extrapolation"]
        B4["Forecasting"]
    end
    
    subgraph "Benchmark Datasets"
        C1["conus27.csv"]
        C2["county_unemployment.csv"]
        C3["zcta_poverty.csv"]
    end
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    B4 --> C2
    B4 --> C3
    
    C1 --> D1["Health & geographic indicators"]
    C2 --> D2["County unemployment (1990-2024)"]
    C3 --> D3["ZCTA poverty estimates (2011-2022)"]
```

**Diagram: PDFM Embeddings Benchmark Integration**

Sources: [README.md:60-66]()

These benchmark datasets enable users to:
1. Evaluate embedding performance on standard prediction tasks
2. Compare against baseline approaches
3. Reproduce research results
4. Develop and test new applications

The diversity of benchmarks reflects the versatility of PDFM Embeddings across different spatial scales, temporal frequencies, and prediction tasks.

Sources: [README.md:60-66]()

## Conclusion

PDFM Embeddings provide a powerful foundation for geospatial prediction tasks by capturing the complex interactions between human behaviors, environmental factors, and local contexts. Their versatility enables applications across multiple domains, from public health to retail analytics, while their architecture supports integration with both existing and new prediction models.

The next sections in this wiki will delve deeper into key concepts and terminology ([Key Concepts and Terminology](#1.1)), provide more detailed information about the system architecture ([System Architecture](#1.2)), and guide you through accessing and using the embeddings ([Getting Started](#2)).

---

