<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/population-dynamics · page 3 Application Demonstrations · fetched 2026-11-24 -->

# Application Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the various demonstrations showcasing how Population Dynamics Foundation Model (PDFM) Embeddings can be applied to real-world geospatial prediction tasks. These demonstrations serve as practical examples and starting points for incorporating PDFM Embeddings into your own applications.

For information about accessing the embeddings, see [Getting Started](#2). For guidance on incorporating embeddings into your models, see [Using Embeddings with Existing Models](#2.2) and [Building New Models with Embeddings](#2.3).

## Overview of Demonstration Notebooks

The repository contains four primary demonstration notebooks, each highlighting a different application of PDFM Embeddings:

| Notebook | Primary Task | Description |
|----------|--------------|-------------|
| `pdfm_nowcasting.ipynb` | Nowcasting | Uses past and partial present-day data for a target variable at county level to predict outcomes for remaining counties |
| `pdfm_superresolution_and_imputation.ipynb` | Superresolution & Imputation | Uses embeddings to train a model at the county level on a target variable to predict at the ZIP code level; demonstrates imputation by training on 20% of ZIP codes and predicting for the remaining 80% |
| `pdfm_timesfm_forecasting_final.ipynb` | Forecasting | Incorporates TimesFM (a Univariate Forecasting Model) to perform spatiotemporal forecasting, using embeddings to adjust for errors and improve accuracy |
| `pdfm_earth_engine.ipynb` | Geospatial Analysis | Illustrates how Earth Engine data (like nighttime lights) can be predicted from embeddings, enhancing geospatial understanding for environmental and socioeconomic forecasting |

### Application Demonstration Architecture

This diagram illustrates how the demonstration notebooks relate to the embeddings and their primary tasks:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["pdfm_nowcasting.ipynb"]
    A --> C["pdfm_superresolution_and_imputation.ipynb"]
    A --> D["pdfm_timesfm_forecasting_final.ipynb"]
    A --> E["pdfm_earth_engine.ipynb"]
    
    subgraph "Tasks Demonstrated"
        F["Nowcasting\nCounty-level prediction"]
        G["Superresolution\nCounty to ZIP level"]
        H["Forecasting\nTemporal prediction"]
        I["Geospatial Analysis\nNighttime lights"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
    
    subgraph "Data Sources"
        J["PDFM County Embeddings"]
        K["PDFM ZIP Code Embeddings"]
        L["Benchmark Datasets"]
    end
    
    J --> B
    J --> C
    J --> D
    J --> E
    K --> C
    L --> B
    L --> C
    L --> D
    L --> E
```

Sources: README.md

## Benchmark Data Integration

The demonstration notebooks utilize several benchmark datasets to evaluate the performance of PDFM Embeddings on various prediction tasks:

```mermaid
flowchart TD
    A["Benchmark Datasets"] --> B1["conus27.csv"]
    A --> B2["county_unemployment.csv"]
    A --> B3["zcta_poverty.csv"]
    
    B1 --> C1["Interpolation"]
    B1 --> C2["Superresolution"]
    B1 --> C3["Extrapolation"]
    
    B2 --> D1["County-level Unemployment\n1990-2024"]
    
    B3 --> E1["ZCTA-level Poverty\n2011-2022"]
    
    subgraph "Demo Applications"
        F1["pdfm_nowcasting.ipynb"]
        F2["pdfm_superresolution_and_imputation.ipynb"]
        F3["pdfm_timesfm_forecasting_final.ipynb"]
        F4["pdfm_earth_engine.ipynb"]
    end
    
    C1 --> F1
    C2 --> F2
    C3 --> F1
    D1 --> F1
    D1 --> F3
    E1 --> F2
```

Sources: README.md

## Nowcasting

The notebook `pdfm_nowcasting.ipynb` demonstrates how to predict current outcomes for counties where data is not yet available by using historical data and partial present-day information.

### Nowcasting Workflow

```mermaid
flowchart TD
    A["Historical Target Data"] --> B["Select Training Counties"]
    C["PDFM County Embeddings"] --> D["Feature Engineering"]
    B --> E["Train Prediction Model"]
    D --> E
    E --> F["Apply Model to Test Counties"]
    F --> G["Generate Nowcast Predictions"]
    G --> I["Model Performance Analysis"]
```

Sources: README.md

### Key Features

- Uses past and partial present-day data at county level
- Leverages spatial relationships captured in embeddings
- Demonstrates practical approach for predicting outcomes before complete data is available
- Includes evaluation methodology against ground truth data

This demonstration is particularly valuable for applications requiring real-time insights in public health monitoring, economic analysis, or resource allocation.

## Superresolution and Imputation

The notebook `pdfm_superresolution_and_imputation.ipynb` showcases two key capabilities:

1. **Superresolution**: Training a model at the county level and applying it to predict at the more granular ZIP code level
2. **Imputation**: Filling in missing values by training on a subset of ZIP codes (20%) and predicting for the remaining areas (80%)

### Superresolution and Imputation Workflow

```mermaid
flowchart TD
    A["County-level Target Data"] --> B["Train County-level Model"]
    C["PDFM County Embeddings"] --> B
    D["PDFM ZIP Code Embeddings"] --> E["Apply Model to ZIP Codes"]
    B --> E
    E --> F["ZIP Code-level Predictions"]
    
    G["Subset of ZIP Code Data (20%)"] --> H["Train Imputation Model"]
    D --> H
    H --> I["Predict for Remaining ZIP Codes (80%)"]
    I --> J["Complete ZIP Code Coverage"]
```

Sources: README.md

### Key Features

- Demonstrates cross-scale prediction from county to ZIP code level
- Shows how to leverage embeddings to bridge different geographic scales
- Provides methodology for addressing data gaps
- Illustrates techniques for extending predictions to areas without direct training data

This demonstration addresses critical challenges in working with geospatial data at different resolutions and with incomplete coverage.

## Forecasting with TimesFM

The notebook `pdfm_timesfm_forecasting_final.ipynb` combines PDFM Embeddings with TimesFM (a Univariate Forecasting Model) to perform spatiotemporal forecasting. 

### Forecasting Workflow

```mermaid
flowchart TD
    A["Historical Time Series Data"] --> B["TimesFM Base Forecast"]
    C["PDFM County Embeddings"] --> D["Spatial Context Integration"]
    B --> E["Initial Forecast"]
    D --> F["Error Correction Model"]
    E --> F
    F --> G["Improved Spatiotemporal Forecast"]
    G --> H["Evaluation Against Ground Truth"]
```

Sources: README.md

### Key Features

- Integrates PDFM Embeddings with TimesFM for temporal forecasting
- Uses embeddings to adjust for errors in the forecasts and improve accuracy
- Demonstrates how spatial context enhances temporal predictions
- Provides framework for comprehensive spatiotemporal prediction tasks

This experimental approach shows how PDFM Embeddings can improve existing time series forecasting methods by incorporating spatial context.

## Integration with Earth Engine

The notebook `pdfm_earth_engine.ipynb` illustrates how PDFM Embeddings can predict environmental data available through Google Earth Engine, such as nighttime lights.

### Earth Engine Integration Workflow

```mermaid
flowchart TD
    A["PDFM County Embeddings"] --> B["Feature Engineering"]
    C["Earth Engine Data\n(Nighttime Lights)"] --> D["Target Variable Preparation"]
    B --> E["Prediction Model"]
    D --> E
    E --> F["Predicted Environmental Metrics"]
    F --> G["Visualization on Maps"]
    F --> H["Evaluation Against Ground Truth"]
```

Sources: README.md

### Key Features

- Demonstrates Earth Engine data prediction using PDFM Embeddings
- Shows practical integration with Google Earth Engine
- Provides methodology for environmental and socioeconomic forecasting
- Includes visualization techniques for geospatial predictions

This demonstration showcases the versatility of PDFM Embeddings for environmental applications and highlights their potential for sustainability research.

## Usage Guidance

Each demonstration notebook is accessible via Google Colab and includes step-by-step instructions. To get started:

1. Access PDFM Embeddings as described in [Accessing the Embeddings](#2.1)
2. Select the appropriate demonstration notebook based on your use case
3. Follow the notebook instructions to understand implementation details
4. Adapt the code for your specific application needs

For detailed implementation guidance on specific applications, refer to these subsections:
- [Nowcasting with PDFM](#3.1)
- [Superresolution and Imputation](#3.2)
- [Forecasting with TimesFM](#3.3)
- [Integration with Earth Engine](#3.4)

The demonstrations are designed as starting points that you can modify and extend according to your specific requirements and datasets.

Sources: README.md

---

