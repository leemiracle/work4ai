<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/population-dynamics · page 4 Benchmark Datasets · fetched 2026-11-24 -->

# Benchmark Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of the benchmark datasets included in the Population Dynamics Foundation Model (PDFM) repository. These datasets serve as ground truth data for evaluating and demonstrating the capabilities of PDFM Embeddings across various geospatial and temporal prediction tasks.

For information about using these datasets with specific applications, see [Application Demonstrations](#3) and its subpages on [Nowcasting](#3.1), [Superresolution](#3.2), [Forecasting](#3.3), and [Earth Engine Integration](#3.4).

## Benchmark Datasets Overview

The repository includes three primary benchmark datasets, each designed to support different types of predictive tasks:

1. **CONUS27** (`conus27.csv`): A multi-purpose dataset for interpolation, superresolution, and extrapolation tasks containing health indicators and geographic features across the contiguous United States.

2. **County Unemployment** (`county_unemployment.csv`): Monthly county-level unemployment data from 1990 to 2024, designed for temporal forecasting and nowcasting applications.

3. **ZCTA Poverty** (`zcta_poverty.csv`): Annual poverty estimates at ZIP Code Tabulation Area (ZCTA) level from 2011 to 2022, supporting fine-grained spatial analysis and superresolution.

These datasets are integrated with the PDFM Embeddings to enable evaluation across various prediction tasks and geographical scales.

### Benchmark Datasets and Their Applications

```mermaid
flowchart TD
    subgraph "Benchmark Datasets"
        B1["conus27.csv"]
        B2["county_unemployment.csv"]
        B3["zcta_poverty.csv"]
    end
    
    subgraph "Prediction Tasks"
        T1["Interpolation: Filling gaps in spatial data"]
        T2["Superresolution: County → ZIP level prediction"]
        T3["Extrapolation: Projecting over missing regions"]
        T4["Forecasting: Temporal prediction"]
        T5["Nowcasting: Current-period prediction"]
    end
    
    subgraph "Demo Applications"
        D1["pdfm_nowcasting.ipynb"]
        D2["pdfm_superresolution_and_imputation.ipynb"]
        D3["pdfm_timesfm_forecasting_final.ipynb"]
        D4["pdfm_earth_engine.ipynb"]
    end
    
    B1 --> T1
    B1 --> T2
    B1 --> T3
    B1 --> T5
    
    B2 --> T4
    B2 --> T5
    
    B3 --> T2
    B3 --> T4
    
    T1 --> D1
    T2 --> D2
    T3 --> D1
    T4 --> D3
    T5 --> D1
    
    B1 --> D4
```

Sources: [README.md:58-80]()

## Data Sources and Attribution

All benchmark datasets included in the repository are compiled from publicly available sources, primarily accessed through the Data Commons API and Google Earth Engine API.

### Source Breakdown by Dataset

```mermaid
flowchart TD
    subgraph "Benchmark Datasets"
        B1["conus27.csv"]
        B2["county_unemployment.csv"]
        B3["zcta_poverty.csv"]
    end
    
    subgraph "Data Commons Sources"
        DC1["CDC PLACES 2022: Health variables"]
        DC2["bls.gov: Unemployment data"]
        DC3["census.gov: Poverty estimates"]
    end
    
    subgraph "Google Earth Engine Sources"
        GEE1["TIGER/2010/ZCTA5: ZCTA boundaries"]
        GEE2["TIGER/2016/Counties: County boundaries"]
        GEE3["ESA/WorldCover/v100: Tree cover"]
        GEE4["NOAA/VIIRS/DNB/ANNUAL_V22: Night lights"]
        GEE5["USGS/SRTMGL1_003: Elevation"]
    end
    
    DC1 --> B1
    DC2 --> B2
    DC3 --> B3
    
    GEE1 --> B1
    GEE1 --> B3
    GEE2 --> B1
    GEE2 --> B2
    GEE3 --> B1
    GEE4 --> B1
    GEE5 --> B1
    
    REL["ZCTA to County relationship file"] --> B1
    REL --> B3
```

Sources: [README.md:67-80]()

## CONUS27 Dataset

The CONUS27 dataset (`conus27.csv`) is designed to support multiple geospatial prediction tasks, including interpolation, superresolution, and extrapolation. It covers locations across the contiguous United States (CONUS).

### Dataset Composition

This dataset contains:

1. **Geographical identifiers**: Place names, county, state, latitude, and longitude
2. **Population health indicators**: Various health metrics from CDC PLACES 2022
3. **Geographic features**:
   - Tree cover percentages
   - Elevation data
   - Nighttime lights intensity

### Supported Tasks

| Task | Description | Use Case Example |
|------|-------------|------------------|
| Interpolation | Filling in gaps in existing spatial data | Predicting health indicators for counties with missing data |
| Superresolution | Increasing spatial resolution from county to ZIP code level | Generating ZIP-level predictions based on county-level training |
| Extrapolation | Projecting data across large missing regions | Predicting values for entire regions with limited sample data |

For details on the specific fields and structure of this dataset, see [CONUS27 Dataset](#4.1).

Sources: [README.md:60-63]()

## County Unemployment Dataset

The county unemployment dataset (`county_unemployment.csv`) contains monthly unemployment statistics for counties across the contiguous United States from 1990 to 2024. This longitudinal dataset is particularly valuable for temporal prediction tasks.

### Dataset Composition

This dataset contains:

1. **Geographical identifiers**: County and state identifiers
2. **Temporal data**: Monthly unemployment rates spanning from 1990 to 2024
3. **Source attribution**: Data sourced from the U.S. Bureau of Labor Statistics (bls.gov)

### Supported Tasks

| Task | Description | Use Case Example |
|------|-------------|------------------|
| Forecasting | Predicting future unemployment rates based on historical patterns | Projecting county unemployment trends for upcoming months |
| Nowcasting | Estimating current-period unemployment using partial data | Predicting unemployment in counties with reporting delays |
| Temporal Analysis | Analyzing seasonal patterns and long-term trends | Identifying counties with recurring unemployment cycles |

For details on the specific fields and structure of this dataset, see [County Unemployment Dataset](#4.2).

Sources: [README.md:63-65]()

## ZCTA Poverty Dataset

The ZCTA poverty dataset (`zcta_poverty.csv`) provides annual poverty estimates at the ZIP Code Tabulation Area (ZCTA) level from 2011 to 2022. This dataset enables fine-grained spatial analysis at the ZIP code level.

### Dataset Composition

This dataset contains:

1. **Geographical identifiers**: ZCTA codes and related geographic information
2. **Temporal data**: Annual poverty estimates from 2011 to 2022
3. **Source attribution**: Data sourced from U.S. Census Bureau (census.gov)

### Supported Tasks

| Task | Description | Use Case Example |
|------|-------------|------------------|
| Superresolution | Training on county-level data to predict at ZCTA level | Generating ZIP-level poverty estimates from county-level indicators |
| Temporal Forecasting | Predicting future poverty rates based on historical patterns | Projecting poverty trends for upcoming years |
| Socioeconomic Analysis | Analyzing spatial distribution of poverty | Identifying areas with persistent poverty challenges |

For details on the specific fields and structure of this dataset, see [ZCTA Poverty Dataset](#4.3).

Sources: [README.md:63-65]()

## Integration with PDFM Embeddings

The benchmark datasets are designed to work seamlessly with PDFM Embeddings in various prediction workflows. Here's how they integrate with the overall system:

```mermaid
flowchart LR
    subgraph "Input Data"
        PD["PDFM Embeddings"]
        BD["Benchmark Datasets"]
    end
    
    subgraph "Prediction Models"
        M1["GBDT"]
        M2["MLP"]
        M3["Linear Model"]
        M4["TimesFM"]
    end
    
    subgraph "Prediction Tasks"
        T1["Interpolation"]
        T2["Superresolution"]
        T3["Extrapolation"]
        T4["Forecasting"]
        T5["Nowcasting"]
    end
    
    PD --> M1
    PD --> M2
    PD --> M3
    PD --> M4
    
    BD --> T1
    BD --> T2
    BD --> T3
    BD --> T4
    BD --> T5
    
    M1 --> T1
    M1 --> T2
    M1 --> T3
    M1 --> T5
    
    M2 --> T1
    M2 --> T2
    M2 --> T3
    M2 --> T5
    
    M3 --> T1
    M3 --> T2
    M3 --> T3
    M3 --> T5
    
    M4 --> T4
```

Sources: [README.md:45-56]()

## Using the Benchmark Datasets

The benchmark datasets are used in the demo notebooks to showcase the capabilities of PDFM Embeddings. Here's a brief overview of how each dataset is utilized:

### Nowcasting Demo

The nowcasting demo uses the CONUS27 and county unemployment datasets to predict current-period values in counties with missing or delayed data.

**Key Integration Points:**
- Uses PDFM county-level embeddings as features
- Trains on partial data to predict for remaining areas
- Demonstrates spatial interpolation capabilities

### Superresolution and Imputation Demo

This demo uses primarily the ZCTA poverty dataset to demonstrate predicting fine-grained poverty statistics at the ZIP code level from county-level data.

**Key Integration Points:**
- Trains models at county level to predict at ZIP code level
- Demonstrates imputation by training on 20% of ZIP codes and predicting for the remaining 80%
- Leverages the spatial relationships captured in PDFM Embeddings

### Forecasting with TimesFM Demo

The forecasting demo uses the county unemployment dataset to showcase temporal forecasting capabilities.

**Key Integration Points:**
- Combines TimesFM (a univariate forecasting model) with PDFM Embeddings
- Uses embeddings to adjust for errors in the forecasts
- Demonstrates improved accuracy in spatiotemporal predictions

### Earth Engine Integration Demo

This demo uses the CONUS27 dataset, particularly the nighttime lights data, to demonstrate integration with Google Earth Engine.

**Key Integration Points:**
- Predicts Earth Engine data (e.g., nighttime lights) using PDFM Embeddings
- Enhances geospatial understanding through environmental variables
- Shows applications for environmental and socioeconomic forecasting

Sources: [README.md:49-56]()

---

