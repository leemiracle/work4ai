<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/population-dynamics · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive guidance for accessing and using the Population Dynamics Foundation Model (PDFM) Embeddings in your projects. It covers the access request process, integration approaches, and practical implementation steps to help you quickly leverage these embeddings for geospatial prediction tasks.

For conceptual background on PDFM Embeddings and their purpose, see [PDFM Embeddings Overview](#1). For technical details about the system architecture, see [System Architecture](#1.2).

## Accessing PDFM Embeddings

To begin working with PDFM Embeddings, you must first request access through Google's official channels.

```mermaid
flowchart LR
    A["User"] -->|"Complete Intake Form"| B["Google Access Request"]
    B -->|"Review Process"| C["Access Granted"]
    C -->|"Download"| D["Embedding Files"]
    D -->|"Available For"| E["All Counties and ZIP codes\nin contiguous US"]
```

Sources: [README.md:31-34]()

### Request Process

1. **Complete the Intake Form**: Visit the [intake form](https://docs.google.com/forms/d/e/1FAIpQLSeZLIqTCIx1-OiBzUnqXZpu_k5M223ZvMmqwQhMZ_0TkaWhEQ/viewform?usp=dialog) to request access
2. **Terms Acceptance**: Access is subject to Google's Terms of Service
3. **Download Files**: Once approved, you'll receive instructions to download the embeddings and associated files

### Embedding Coverage

PDFM Embeddings are available for:
- All counties in the contiguous United States
- All ZIP codes in the contiguous United States

For additional geographic coverage needs, contact [pdfm-embeddings@google.com](mailto:pdfm-embeddings@google.com).

Sources: [README.md:15](), [README.md:31-34]()

## Working with PDFM Embeddings

There are two primary approaches to utilizing PDFM Embeddings in your projects:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Integration Approaches"]
    
    B --> C["Approach 1:\nEnhance Existing Models"]
    B --> D["Approach 2:\nBuild New Models"]
    
    C --> E["Prepare Existing\nModel-Based Ground Truth"]
    E --> F["Use Embeddings as\nGeospatial Covariates"]
    F --> G["Train Adapter Model"]
    
    D --> H["Choose Prediction Model\n(GBDT, MLP, Linear, etc.)"]
    H --> I["Use Embeddings as\nInput Features"]
    I --> J["Train Model on\nTarget Variable"]
    
    G --> K["Application Deployment"]
    J --> K
```

Sources: [README.md:37-47]()

### Approach 1: Enhance Existing Models

If you already have an established model or prediction system:

1. **Prepare Ground Truth Data**: Organize your target variable data (e.g., health statistics, economic indicators) at county or ZIP code level
2. **Use Embeddings as Covariates**: Integrate the embeddings into your model as additional geospatial predictors
3. **Train an Adapter Component**: Develop a connection layer between the embeddings and your existing model framework

### Approach 2: Build New Prediction Models

For creating new prediction models leveraging PDFM Embeddings:

1. **Choose a Model Architecture**: Select an appropriate model type such as:
   - Gradient Boosted Decision Trees (GBDT)
   - Multilayer Perceptron (MLP)
   - Linear regression/classification
   - Other machine learning frameworks

2. **Feature Integration**: Use the embeddings as direct input features, potentially alongside other contextual data
3. **Model Training**: Train your model on the target variable using the embeddings as predictors

Sources: [README.md:38-47]()

## Available Demonstrations

The repository includes several demonstration notebooks showing different applications of PDFM Embeddings:

```mermaid
flowchart TD
    A["PDFM Embeddings\nDemonstration Notebooks"] --> B["pdfm_nowcasting.ipynb"]
    A --> C["pdfm_superresolution_and_imputation.ipynb"]
    A --> D["pdfm_timesfm_forecasting_final.ipynb"]
    A --> E["pdfm_earth_engine.ipynb"]
    
    subgraph "Applications"
    B --> F["County-level\nNowcasting"]
    C --> G["ZIP-level\nSuperresolution"]
    C --> H["Data\nImputation"]
    D --> I["Spatiotemporal\nForecasting"]
    E --> J["Earth Engine\nIntegration"]
    end
```

Sources: [README.md:49-56]()

### Demo Notebook Overview

| Notebook | Application | Description | Link |
|----------|-------------|-------------|------|
| `pdfm_nowcasting.ipynb` | Nowcasting | Predict current outcomes using past and partial present-day data at county level | [Colab](https://colab.sandbox.google.com/github/google-research/population-dynamics/blob/master/notebooks/pdfm_nowcasting.ipynb) |
| `pdfm_superresolution_and_imputation.ipynb` | Superresolution & Imputation | Train at county level to predict at ZIP code level; demonstrates training on 20% of ZIP codes to predict remaining 80% | [Colab](https://colab.sandbox.google.com/github/google-research/population-dynamics/blob/master/notebooks/pdfm_superresolution_and_imputation.ipynb) |
| `pdfm_timesfm_forecasting_final.ipynb` | Temporal Forecasting | Combine PDFM Embeddings with TimesFM for spatiotemporal forecasting | [Colab](https://colab.sandbox.google.com/github/google-research/population-dynamics/blob/master/notebooks/pdfm_timesfm_forecasting_final.ipynb) |
| `pdfm_earth_engine.ipynb` | Geospatial Analysis | Predict Earth Engine data (e.g., nighttime lights) using embeddings | [Colab](https://colab.sandbox.google.com/github/google-research/population-dynamics/blob/master/notebooks/pdfm_earth_engine.ipynb) |

Sources: [README.md:49-56]()

## Practical Implementation Workflow

The following diagram illustrates the typical workflow for implementing PDFM Embeddings in your projects:

```mermaid
flowchart TD
    A["Request Access\nto PDFM Embeddings"] --> B["Receive Embedding Files"]
    B --> C["Prepare Ground\nTruth Data"]
    C --> D["Choose Integration\nApproach"]
    
    D --> E["Enhance Existing Model"]
    D --> F["Build New Model"]
    
    E --> G["Add Embeddings as\nGeospatial Covariates"]
    G --> H["Train Adapter\nComponents"]
    
    F --> I["Select Model Architecture\n(GBDT/MLP/Linear)"]
    I --> J["Use Embeddings\nas Features"]
    J --> K["Train Model on\nTarget Variable"]
    
    H --> L["Evaluate Performance\nUsing Benchmarks"]
    K --> L
    
    L --> M["Deploy Solution"]
    
    subgraph "Benchmark Datasets"
    N["conus27.csv\n(Interpolation/Superresolution)"]
    O["county_unemployment.csv\n(Temporal Forecasting)"]
    P["zcta_poverty.csv\n(ZIP-level Poverty)"]
    end
    
    N --> L
    O --> L
    P --> L
```

Sources: [README.md:31-47](), [README.md:58-65]()

## Recommended Application Areas

PDFM Embeddings are particularly well-suited for the following application domains:

| Domain | Application Examples | Spatial Granularity |
|--------|---------------------|---------------------|
| Population Health | Disease prevalence, health risks, healthcare utilization | County, ZIP code |
| Socioeconomic Analysis | Economic indicators, living conditions, poverty rates | County, ZIP code |
| Retail | Store location planning, market expansion, demand forecasting | ZIP code |
| Marketing & Sales | Region characterization, market targeting, sales optimization | County, ZIP code |

Sources: [README.md:21-30]()

## Next Steps

After getting started with PDFM Embeddings, you can explore specific implementation approaches:

- For detailed guidance on enhancing existing models with PDFM Embeddings, see [Using Embeddings with Existing Models](#2.2)
- For information on building new models with these embeddings, see [Building New Models with Embeddings](#2.3)
- To explore specific application examples, see [Application Demonstrations](#3)

For any questions or additional support, contact [pdfm-embeddings@google.com](mailto:pdfm-embeddings@google.com).

Sources: [README.md:95]()

---

