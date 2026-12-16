# Page: PDFM Embeddings Overview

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

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the core concepts, terminology, and components of the Population Dynamics Foundation Model (PDFM) Embeddings system. It serves as a foundational reference for understanding the technical infrastructure, data types, and methodologies used in the PDFM system. For information about the overall system architecture, see [System Architecture](#1.2).

## PDFM Embeddings Defined

PDFM Embeddings are condensed vector representations that encapsulate the complex, multidimensional interactions among human behaviors, environmental factors, and local contexts at specific geographic locations. These embeddings are designed to capture patterns in aggregated data while ensuring privacy preservation.

```mermaid
flowchart LR
    subgraph "PDFM Embedding Properties"
        A["Vector Representation"]
        B["Spatially Aware"]
        C["Privacy Preserving"]
        D["Context Rich"]
    end
    
    E["PDFM Embedding Vector"] --- A
    E --- B
    E --- C
    E --- D
```

Sources: [README.md:3-3]()

## Geographic Coverage and Resolution

PDFM Embeddings are available at two primary geographic resolutions across the contiguous United States:

1. **County Level**: Embeddings that represent population dynamics at the county scale
2. **ZIP Code Level**: More granular embeddings that capture dynamics at the postal code level

| Geographic Unit | Resolution | Coverage | Primary Use Cases |
|----------------|------------|----------|-------------------|
| County | Lower resolution | Contiguous US | Regional trends, large-scale patterns, nowcasting |
| ZIP Code | Higher resolution | Contiguous US | Local patterns, super-resolution, fine-grained analysis |

Sources: [README.md:13-15]()

## Data Source Components

The PDFM Embeddings derive their contextual richness from multiple aggregated data sources that capture different aspects of human behavior and environmental conditions.

```mermaid
flowchart TD
    A["Input Data Sources"] --> B["Aggregation & Processing"]
    B --> C["PDFM Embeddings"]
    
    subgraph "Primary Data Sources"
        D1["Aggregated Search Trends"]
        D2["Aggregated Maps Data"]
        D3["Aggregated Busyness Data"]
        D4["Weather & Air Quality Data"]
    end
    
    D1 --> A
    D2 --> A
    D3 --> A
    D4 --> A
    
    subgraph "Characteristics"
        E1["Search Trends: Regional interests and concerns"]
        E2["Maps Data: Geospatial and contextual information"]
        E3["Busyness: Human activity density and frequency"]
        E4["Environmental: Climate and air quality metrics"]
    end
    
    D1 --- E1
    D2 --- E2
    D3 --- E3
    D4 --- E4
```

Sources: [README.md:7-13]()

## Model Architecture

The PDFM Embeddings are generated using a Graph Neural Network (GNN) model that processes the aggregated data sources. The GNN architecture enables the model to capture complex spatial relationships and interdependencies between locations.

```mermaid
flowchart LR
    subgraph "GNN Architecture Components"
        A["Graph Structure"] --- B["Node Features"]
        B --- C["Message Passing"]
        C --- D["Embedding Generation"]
    end
    
    subgraph "Spatial Representation"
        E["Counties/ZIP Codes as Nodes"]
        F["Proximity as Edges"]
        G["Data Sources as Features"]
    end
    
    A --- E
    A --- F
    B --- G
```

Sources: [README.md:7-7]()

## PDFM Embeddings Usage Patterns

The PDFM Embeddings can be utilized in two primary ways, each with distinct workflows and applications.

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Usage Patterns"]
    
    B --> C["Option 1: Enhance Existing Models"]
    B --> D["Option 2: Build New Models"]
    
    C --> C1["Prepare Existing Model-Based Ground Truth"]
    C1 --> C2["Use Embeddings as Geospatial Covariates"]
    C2 --> C3["Train Adapter Model"]
    
    D --> D1["Choose Prediction Model (GBDT, MLP, Linear)"]
    D1 --> D2["Use Embeddings as Input Features"]
    D2 --> D3["Train Model on Target Variable"]
    
    C3 --> E["Applications"]
    D3 --> E
    
    subgraph "Application Domains"
        E1["Population Health Analysis"]
        E2["Socioeconomic Modeling"]
        E3["Retail Analysis"]
        E4["Marketing Optimization"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

Sources: [README.md:38-47]()

## Key Demonstration Applications

The PDFM Embeddings system supports four primary demonstration applications, each showcasing different capabilities of the embeddings in geospatial prediction and analysis.

### 1. Nowcasting

Nowcasting refers to the use of past and partial present-day data to predict current outcomes for areas with missing data. In the PDFM context, this typically involves predicting county-level outcomes based on patterns observed in other counties.

### 2. Superresolution and Imputation

Superresolution involves training a model using county-level data to predict outcomes at the more granular ZIP code level. Imputation is the related task of filling in missing values in datasets, such as predicting outcomes for 80% of ZIP codes based on 20% with available data.

### 3. Forecasting with TimesFM

This application combines PDFM Embeddings with TimesFM (a Univariate Forecasting Model) to perform spatiotemporal forecasting. The embeddings help adjust for errors in the forecasts, improving overall accuracy for temporal predictions.

### 4. Earth Engine Integration

This application demonstrates how PDFM Embeddings can be used to predict geospatial data available through Google Earth Engine, such as nighttime lights. This integration enhances the system's capabilities for environmental and socioeconomic forecasting.

```mermaid
flowchart LR
    A["PDFM Embeddings"] --> B["Demo Applications"]
    
    B --> C["pdfm_nowcasting.ipynb"]
    B --> D["pdfm_superresolution_and_imputation.ipynb"]
    B --> E["pdfm_timesfm_forecasting_final.ipynb"]
    B --> F["pdfm_earth_engine.ipynb"]
    
    C --> C1["County-level prediction using partial data"]
    D --> D1["County to ZIP level prediction & missing data imputation"]
    E --> E1["Temporal forecasting with error correction"]
    F --> F1["Nighttime lights prediction using Earth Engine"]
```

Sources: [README.md:53-56]()

## Benchmark Datasets

The PDFM system includes several benchmark datasets that serve as ground truth for evaluating embedding performance across various tasks:

### CONUS27 Dataset

A versatile dataset supporting interpolation, superresolution, and extrapolation tasks. Contains detailed location information and health indicators along with geographic features.

### County Unemployment Dataset

County-level unemployment data spanning from 1990 to 2024 on a monthly basis, used for temporal forecasting evaluation.

### ZCTA Poverty Dataset

Annual poverty estimates at the ZIP Code Tabulation Area (ZCTA) level from 2011 to 2022, providing socioeconomic indicators at a finer spatial resolution.

```mermaid
flowchart TD
    A["Benchmark Datasets"] --> B["conus27.csv"]
    A --> C["county_unemployment.csv"]
    A --> D["zcta_poverty.csv"]
    
    B --> B1["Interpolation Tasks"]
    B --> B2["Superresolution Tasks"]
    B --> B3["Extrapolation Tasks"]
    
    C --> C1["Temporal Forecasting (1990-2024)"]
    C1 --> C2["Monthly County-level Unemployment"]
    
    D --> D1["Socioeconomic Analysis (2011-2022)"]
    D1 --> D2["Annual ZIP-level Poverty Estimates"]
```

Sources: [README.md:60-66]()

## Data Aggregation Concepts

A key aspect of the PDFM system is its approach to data aggregation, which ensures both usability and privacy protection:

### Spatial Aggregation

Data is aggregated at postal code and county levels to provide localized context while preserving individual privacy.

### Temporal Aggregation

Data is aggregated across time periods to identify stable patterns while removing temporal noise and protecting privacy.

### Feature Aggregation

Multiple data sources are combined to create rich, multidimensional representations of locations, capturing diverse aspects of population dynamics.

Sources: [README.md:13-13]()

## Technical Implementation Context

The PDFM Embeddings system connects with several technical systems and APIs to enhance its capabilities:

### Data Commons Integration

Provides access to various public datasets including CDC PLACES health variables, BLS unemployment data, and Census poverty statistics.

### Google Earth Engine Integration

Enables access to geospatial datasets including TIGER boundaries, tree cover, night lights, and elevation data.

### TimesFM Integration

Allows for temporal forecasting capabilities by combining PDFM Embeddings with TimesFM univariate forecasting model.

Sources: [README.md:69-79]()

## Access and Licensing Terms

The PDFM Embeddings are released under specific terms that govern their usage:

- **Access Process**: Requires completion of an intake form
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Usage Rights**: Users are free to share and adapt the data while providing appropriate attribution
- **Terms of Service**: Subject to Google's Terms of Service

Sources: [README.md:34-34](), [README.md:85-85]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the internal architecture of the Population Dynamics Foundation Model (PDFM) Embeddings system. It explains the core components, data flow, model architecture, and integration points that enable the generation and application of PDFM embeddings. For information about how to access and use these embeddings in your projects, see [Getting Started](#2).

## High-Level System Architecture

The PDFM Embeddings system transforms diverse aggregated data sources into rich vector representations that capture spatial relationships and population dynamics patterns. The following diagram illustrates the overall architecture of the system:

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        A1["Aggregated Search Trends"]
        A2["Aggregated Maps Data"]
        A3["Aggregated Busyness"]
        A4["Weather & Air Quality"]
    end

    subgraph "Core Processing Pipeline"
        B["Data Aggregation & Preprocessing"]
        C["GNN Model"]
        D["Embedding Generation"]
    end

    subgraph "Output Embeddings"
        E1["County-Level Embeddings"]
        E2["ZIP Code-Level Embeddings"]
    end

    subgraph "Integration & Applications"
        F1["Direct Model Input"]
        F2["Adapter Models"]
        F3["TimesFM Integration"]
        F4["Earth Engine Integration"]
    end

    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    
    B --> C
    C --> D
    
    D --> E1
    D --> E2
    
    E1 --> F1
    E1 --> F2
    E1 --> F3
    E1 --> F4
    E2 --> F1
    E2 --> F2
```

Sources: [README.md:7-14]()

## Data Processing Pipeline

The PDFM system ingests multiple data sources and processes them through several stages to generate meaningful embeddings.

### Input Data Sources

The system uses four primary data sources, all aggregated to preserve privacy:

1. **Aggregated Search Trends**: Captures regional interests and concerns reflected in search data
2. **Aggregated Maps Data**: Provides geospatial and contextual information about locations
3. **Aggregated Busyness**: Represents activity levels in specific areas, indicating density and frequency of human presence
4. **Weather and Air Quality**: Includes climate-related metrics such as temperature and air quality indicators

These data sources are aggregated at both postal code and county levels to generate localized, context-aware representations.

Sources: [README.md:7-13]()

### Data Aggregation and Preprocessing

The data from various sources undergo aggregation and preprocessing before being fed into the model:

```mermaid
flowchart LR
    subgraph "Raw Data Intake"
        A1["Search Trends"]
        A2["Maps Data"]
        A3["Busyness Data"]
        A4["Environmental Data"]
    end

    subgraph "Preprocessing"
        B1["Temporal Aggregation"]
        B2["Spatial Aggregation"]
        B3["Feature Normalization"]
        B4["Missing Value Handling"]
    end

    subgraph "Feature Engineering"
        C1["Geospatial Feature Extraction"]
        C2["Temporal Pattern Extraction"]
        C3["Cross-Source Feature Correlation"]
    end

    A1 --> B1 & B2
    A2 --> B1 & B2
    A3 --> B1 & B2
    A4 --> B1 & B2
    
    B1 & B2 & B3 & B4 --> C1 & C2 & C3
    
    C1 & C2 & C3 --> D["Processed Features for GNN"]
```

Sources: [README.md:7-14]()

## GNN Model Architecture

The PDFM system uses a Graph Neural Network (GNN) to generate embeddings. This approach allows the model to capture spatial relationships and complex interactions between regions.

```mermaid
flowchart TD
    A["Processed Input Features"] --> B["Graph Construction"]
    
    B --> C["GNN Model"]
    
    subgraph "GNN Architecture"
        C1["Graph Convolutional Layers"]
        C2["Message Passing Mechanism"]
        C3["Aggregation Functions"]
        C4["Update Functions"]
    end
    
    C --> C1 --> C2 --> C3 --> C4
    
    C4 --> D["Node Embeddings"]
    
    D --> E["Location-Specific Embeddings"]
```

The GNN model processes locations (counties and ZIP codes) as nodes in a graph, with edges representing geographic adjacency and other relationships. This enables the model to:

1. Capture spatial dependencies between regions
2. Learn interactions between different data sources
3. Generate embeddings that encode rich contextual information about each location

Sources: [README.md:7]()

## Embedding Generation and Structure

The output of the PDFM system is a set of vector embeddings for each location (county or ZIP code). These embeddings encapsulate multidimensional interactions among human behaviors, environmental factors, and local contexts.

```mermaid
flowchart LR
    subgraph "Embedding Generation Process"
        A["GNN Model Output"] --> B["Vector Embeddings"]
        B --> C1["County-Level Embeddings"]
        B --> C2["ZIP Code-Level Embeddings"]
    end
    
    subgraph "Embedding Properties"
        D1["Spatial Context"]
        D2["Temporal Patterns"]
        D3["Demographic Information"]
        D4["Environmental Factors"]
    end
    
    C1 & C2 --> D1 & D2 & D3 & D4
```

The embeddings exhibit several important properties:

1. **Spatial context**: Capture geographic relationships and dependencies
2. **Temporal patterns**: Encode time-based variations and trends
3. **Demographic information**: Represent population characteristics and behaviors
4. **Environmental factors**: Include climate and geographic conditions

These embeddings serve as condensed representations of the multidimensional aspects of each location, enabling various downstream applications.

Sources: [README.md:3-4]()

## Integration Points

The PDFM Embeddings system integrates with various external components and systems to enable different applications:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B1["Direct Model Input"]
    A --> B2["Adapter Models"]
    A --> B3["TimesFM Integration"]
    A --> B4["Earth Engine Integration"]
    
    subgraph "Integration Methods"
        B1 --> C1["Feature Inputs to GBDT/MLP/Linear Models"]
        B2 --> C2["Enhancement of Existing Models"]
        B3 --> C3["Spatiotemporal Forecasting"]
        B4 --> C4["Geospatial Analysis"]
    end
    
    C1 --> D1["Population Health Models"]
    C1 --> D2["Socioeconomic Models"]
    C2 --> D3["Enhanced Existing Predictive Systems"]
    C3 --> D4["Time Series Forecasting"]
    C4 --> D5["Environmental Analysis"]
```

Key integration points include:

1. **Direct Model Input**: PDFM Embeddings can be used as input features for various machine learning models (GBDT, MLP, linear models)
2. **Adapter Models**: Embeddings can enhance existing models through adapter architectures
3. **TimesFM Integration**: Combination with TimesFM for spatiotemporal forecasting
4. **Earth Engine Integration**: Connection to Google Earth Engine for geospatial analysis

Sources: [README.md:41-47](), [README.md:53-56]()

## Application Framework

The PDFM system supports several application frameworks, demonstrated through example notebooks:

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B1["Nowcasting Framework"]
    A --> B2["Superresolution Framework"]
    A --> B3["Forecasting Framework"]
    A --> B4["Earth Engine Framework"]
    
    subgraph "Application Tasks"
        B1 --> C1["County-Level Prediction with Partial Data"]
        B2 --> C2["ZIP Code Prediction from County Data"]
        B2 --> C3["Missing Value Imputation"]
        B3 --> C4["Temporal Forecasting"]
        B4 --> C5["Nighttime Lights Prediction"]
    end
    
    C1 & C2 & C3 & C4 & C5 --> D["Application-Specific Models"]
```

The four primary application frameworks are:

1. **Nowcasting**: Using past and partial present-day data to predict outcomes for remaining counties
2. **Superresolution and Imputation**: Training a model at the county level to predict at the ZIP code level, and imputing missing values
3. **Forecasting with TimesFM**: Incorporating TimesFM for spatiotemporal forecasting
4. **Earth Engine Integration**: Predicting Earth Engine data such as nighttime lights

Sources: [README.md:53-56]()

## Evaluation Framework

The PDFM system includes a comprehensive evaluation framework using benchmark datasets:

```mermaid
flowchart LR
    subgraph "Benchmark Datasets"
        A1["CONUS27"]
        A2["County Unemployment"]
        A3["ZCTA Poverty"]
    end
    
    subgraph "Evaluation Tasks"
        B1["Interpolation"]
        B2["Superresolution"]
        B3["Extrapolation"]
        B4["Temporal Forecasting"]
    end
    
    A1 --> B1 & B2 & B3
    A2 --> B4
    A3 --> B4
    
    B1 & B2 & B3 & B4 --> C["Performance Metrics"]
```

The benchmark datasets support various evaluation tasks:

1. **CONUS27**: Used for interpolation, superresolution, and extrapolation tasks
2. **County Unemployment**: Monthly unemployment data from 1990 to 2024 for forecasting evaluation
3. **ZCTA Poverty**: Annual poverty estimates at the ZIP Code level from 2011 to 2022

These benchmarks allow for comprehensive evaluation of the system's performance across different geospatial and temporal prediction tasks.

Sources: [README.md:60-65]()

## Code Organization

The codebase is primarily organized around demonstration notebooks that showcase different applications of the PDFM Embeddings:

```mermaid
flowchart TD
    A["Population Dynamics Repository"] --> B1["Notebooks Directory"]
    A --> B2["Benchmark Data"]
    
    subgraph "Application Notebooks"
        B1 --> C1["pdfm_nowcasting.ipynb"]
        B1 --> C2["pdfm_superresolution_and_imputation.ipynb"]
        B1 --> C3["pdfm_timesfm_forecasting_final.ipynb"]
        B1 --> C4["pdfm_earth_engine.ipynb"]
    end
    
    subgraph "Benchmark Files"
        B2 --> D1["conus27.csv"]
        B2 --> D2["county_unemployment.csv"]
        B2 --> D3["zcta_poverty.csv"]
    end
    
    C1 & C2 & C3 & C4 --> E["Application-Specific Models"]
    D1 & D2 & D3 --> F["Evaluation Framework"]
```

Each notebook demonstrates a specific application of the PDFM Embeddings and provides code examples for implementation.

Sources: [README.md:53-56](), [README.md:60-65]()

## Summary

The PDFM Embeddings system architecture consists of a data processing pipeline that ingests multiple data sources, a GNN model that generates vector embeddings, and various integration points and application frameworks. The system is designed to be flexible and extensible, supporting a wide range of geospatial prediction tasks and applications.

---

# Page: Getting Started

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

# Page: Accessing the Embeddings

# Accessing the Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed instructions on how to request, obtain, and prepare Population Dynamics Foundation Model (PDFM) Embeddings for use. For information about using the embeddings with existing models, see [Using Embeddings with Existing Models](#2.2), and for building new models with embeddings, see [Building New Models with Embeddings](#2.3).

## Embeddings Availability

PDFM Embeddings are available for all counties and ZIP codes within the contiguous United States. The embeddings represent each geographic unit as dense vector representations that capture patterns in aggregated data such as search trends, busyness trends, environmental conditions, and local contexts.

```mermaid
graph TD
    subgraph "Geographic Coverage"
        A["PDFM Embeddings"]
        B["Contiguous US Counties\n(All counties available)"]
        C["Contiguous US ZIP Codes\n(All ZIP codes available)"]
    end
    
    A --> B
    A --> D["Additional Coverage\n(Upon request)"]
    A --> C
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
```

For requirements beyond the contiguous United States, additional coverage may be requested by contacting the PDFM team.

Sources: [README.md:15-15]()

## Access Request Process

Access to PDFM Embeddings follows a straightforward process that ensures proper usage and compliance with licensing terms.

```mermaid
flowchart LR
    A["User"] -->|"Submits Request"| B["Google Intake Form"]
    B -->|"Review Process"| C["Access Granted"]
    C -->|"Download"| D["Embedding Files"]
    D -->|"Preparation"| E["Ready for Use"]
    
    subgraph "Required Agreement"
        F["Google Terms of Service"]
        G["Creative Commons Attribution 4.0 License"]
    end
    
    B -.-> F
    C -.-> G
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

To request access to the PDFM Embeddings:

1. Complete the [intake form](https://docs.google.com/forms/d/e/1FAIpQLSeZLIqTCIx1-OiBzUnqXZpu_k5M223ZvMmqwQhMZ_0TkaWhEQ/viewform?usp=dialog) provided by Google.
2. Agree to Google's Terms of Service.
3. Once approved, you will receive download instructions for the embeddings and associated files.

The embeddings are released under the Creative Commons Attribution 4.0 International (CC BY 4.0) license, which allows free sharing and adaptation of the data with appropriate attribution.

Sources: [README.md:32-34](), [README.md:84-86]()

## Embedding File Structure

After receiving access, you will gain access to several important files containing the PDFM Embeddings and related data.

```mermaid
graph TD
    A["PDFM Embedding Files"] --> B["County-level Embeddings"]
    A --> C["ZIP Code-level Embeddings"]
    A --> D["Benchmark Files"]
    
    D --> E["conus27.csv\n(Interpolation, Superresolution, Extrapolation)"]
    D --> F["county_unemployment.csv\n(1990-2024)"]
    D --> G["zcta_poverty.csv\n(2011-2022)"]
    
    subgraph "Embedding Features"
        H["Generated from GNN Model"]
        I["Captures aggregated data:"]
        J["- Search Trends"]
        K["- Maps Data"]
        L["- Busyness"]
        M["- Weather & Air Quality"]
    end
    
    B -.-> H
    C -.-> H
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
    style L fill:white
    style M fill:white
```

The embedding files provide vector representations for each geographic unit, capturing the complex multidimensional interactions among human behaviors, environmental factors, and local contexts. The benchmark files contain ground truth data that can be used to evaluate the embeddings' performance across various geospatial and temporal prediction tasks.

Sources: [README.md:7-13](), [README.md:60-65]()

## Geographic Identifiers and Matching

When working with the embeddings, you'll need to match them with your own target data using standard geographic identifiers.

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["County-level Embeddings"]
    A --> C["ZIP Code-level Embeddings"]
    
    B --> D["FIPS Codes\n(County identifiers)"]
    C --> E["ZIP Codes\n(USPS postal codes)"]
    
    F["User Ground Truth Data"] --> G["Join by Geographic ID"]
    
    D --> G
    E --> G
    
    G --> H["Combined Dataset\nready for modeling"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

The embeddings are organized by standard geographic identifiers:
- County-level embeddings are indexed by FIPS (Federal Information Processing Standards) codes
- ZIP Code-level embeddings are indexed by standard USPS ZIP codes

When incorporating these embeddings into your projects, you'll need to join them with your target data using these identifiers.

Sources: [README.md:38-39]()

## Next Steps After Access

After gaining access to the PDFM Embeddings, you can proceed with integrating them into your analysis or prediction tasks.

```mermaid
flowchart LR
    A["PDFM Embeddings Access"] --> B{"Ground Truth Data"}
    B --> C["Option 1: Enhance Existing Model"]
    B --> D["Option 2: Build New Model"]
    
    C --> E["Use embeddings as\ngeospatial covariates"]
    C --> F["Train adapter model"]
    
    D --> G["Choose prediction model\n(GBDT, MLP, Linear, etc.)"]
    D --> H["Use embeddings as\ninput features"]
    
    E --> I["Applications"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Population Health Analysis"]
    I --> K["Socioeconomic Modeling"]
    I --> L["Retail Analysis"]
    I --> M["Marketing Optimization"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
    style K fill:white
    style L fill:white
    style M fill:white
```

With the embeddings in hand, you have two main options:

1. **Incorporate the embeddings into an existing model**:
   - Add the embeddings as geospatial covariates to enhance your current model
   - Train an adapter model to improve existing predictions

2. **Build new models with the embeddings**:
   - Choose a prediction model (e.g., Gradient Boosted Decision Trees, Multi-Layer Perceptron, linear models)
   - Use the embeddings as input features, potentially alongside other contextual data

For detailed guidance on these approaches, see [Using Embeddings with Existing Models](#2.2) and [Building New Models with Embeddings](#2.3).

Sources: [README.md:36-47]()

## Contact Information

For questions about accessing the embeddings or requests for additional coverage beyond the contiguous United States, contact the PDFM team at [pdfm-embeddings@google.com](mailto:pdfm-embeddings@google.com).

Sources: [README.md:15-15](), [README.md:95-95]()

## Citation Requirements

When using PDFM Embeddings in your research or applications, please cite the original work using the following BibTeX citation:

```
@article{agarwal2024pdfm,
  title={General Geospatial Inference with a Population Dynamics Foundation Model},
  author={Mohit Agarwal, Mimi Sun, Chaitanya Kamath, Arbaaz Muslim, Prithul Sarker, Joydeep Paul, Hector Yee, Marcin Sieniek, Kim Jablonski, Yael Mayer, David Fork, Sheila de Guia, Jamie McPike, Adam Boulanger, Tomer Shekel, David Schottlander, Yao Xiao, Manjit Chakravarthy Manukonda, Yun Liu, Neslihan Bulut, Sami Abu-el-haija, Arno Eigenwillig, Parth Kothari, Bryan Perozzi, Monica Bharel, Von Nguyen, Luke Barrington, Niv Efron, Yossi Matias, Greg Corrado, Krish Eswaran, Shruthi Prabhakara, Shravya Shetty, Gautam Prasad},
  journal={arXiv preprint arXiv:2411.07207},
  year={2024}
}
```

Sources: [README.md:87-94]()

---

# Page: Using Embeddings with Existing Models

# Using Embeddings with Existing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides detailed guidance on incorporating PDFM Embeddings into your existing model pipelines to enhance geospatial predictions. It covers preparing ground truth data, using embeddings as geospatial covariates, and training adapter models to integrate these embeddings with your current systems. For information about building completely new models with embeddings, see [Building New Models with Embeddings](#2.3).

Sources: [README.md:36-44]()

## Prerequisites

Before incorporating PDFM Embeddings into your existing models, ensure you have:

1. Accessed the PDFM Embeddings datasets (see [Accessing the Embeddings](#2.1))
2. Prepared your existing model and associated ground truth data
3. Basic understanding of your target prediction task (nowcasting, superresolution, or forecasting)

## Integration Workflow Overview

### Integration Workflow Diagram

```mermaid
flowchart LR
    A["Existing Model"] --> B["Ground Truth Data"]
    C["PDFM Embeddings"] --> D["Geospatial Covariates"]
    
    B --> E["Data Fusion Layer"]
    D --> E
    
    E --> F["Adapter Model"]
    F --> G["Enhanced Predictions"]
    
    subgraph "Data Requirements"
        H["County-level Data"]
        I["ZIP-level Data"]
    end
    
    H -.-> B
    I -.-> B
```

Sources: [README.md:36-44]()

## Preparing Ground Truth Data

The first step in integrating PDFM Embeddings with your existing models is to prepare appropriate ground truth data at either the postal code (ZIP) or county level.

### Data Requirements

Your ground truth data should include:

| Requirement | Description |
|-------------|-------------|
| Geospatial identifiers | Valid FIPS county codes or 5-digit ZIP codes |
| Target variables | The outcome you're trying to predict (e.g., unemployment rates, health metrics) |
| Temporal information | Timestamps or periods for time-series data |
| Data completeness | Sufficient coverage of your region of interest |

### Data Format Example

```
county_fips,target_variable,timestamp
06001,5.2,2023-01-01
06003,6.7,2023-01-01
...
```

Sources: [README.md:38-39]()

## Embedding Integration Approach

### Embedding Integration Architecture

```mermaid
flowchart TD
    A["Existing Model"] --> B["Original Predictions"]
    
    C["PDFM Embeddings"] --> D["Feature Extraction"]
    D --> E["Adapter Layer"]
    
    B --> E
    E --> F["Enhanced Predictions"]
    
    subgraph "Adapter Model Components"
        G["Feature Selection"]
        H["Weighting Mechanism"]
        I["Calibration Layer"]
    end
    
    G --> E
    H --> E
    I --> F
```

Sources: [README.md:41-44]()

## Integration Methods

There are two primary approaches to integrating PDFM Embeddings with your existing models:

### 1. Direct Feature Augmentation

In this approach, embeddings are added directly as additional features to your existing model input.

1. Load your existing model and input features
2. Extract relevant embedding vectors for your geospatial regions
3. Concatenate or join embeddings with your existing features
4. Retrain your model with the expanded feature set

This approach works well when:
- Your existing model can be retrained
- The model architecture supports additional input features
- Your prediction target strongly correlates with spatial patterns

### 2. Adapter Model Architecture

An adapter model acts as an intermediary layer between your embeddings and existing model:

1. Keep your existing model as-is (potentially frozen)
2. Train a separate adapter model that:
   - Takes PDFM Embeddings as input
   - Outputs corrections or refinements to your original model's predictions
3. Combine the adapter output with your original model predictions

This approach is preferable when:
- Your existing model is complex or cannot be easily retrained
- You want to preserve the original model's behavior
- You need to isolate the impact of the embeddings

Sources: [README.md:41-44]()

## Implementation Steps

### Step 1: Data Preparation

```mermaid
flowchart LR
    A["Ground Truth Data"] --> B["Data Cleaning"]
    B --> C["Geospatial Mapping"]
    C --> D["Temporal Alignment"]
    D --> E["Train/Test Split"]
    
    F["PDFM Embeddings"] --> G["Embedding Selection"]
    G --> H["Dimension Matching"]
    
    E --> I["Integration Ready Data"]
    H --> I
```

1. Clean and standardize your existing model's ground truth data
2. Ensure proper geospatial identifiers (FIPS codes or ZIP codes)
3. Align temporal dimensions if working with time-series data
4. Split data into training and evaluation sets

Sources: [README.md:38-39]()

### Step 2: Adapter Model Development

When training an adapter model to integrate embeddings with your existing model:

1. Choose an appropriate model architecture (linear, GBDT, MLP, etc.)
2. Use embeddings as features and model corrections as targets
3. Implement cross-validation to prevent overfitting
4. Evaluate the adapter's performance against baseline

```python
# Conceptual example of adapter model training
def train_adapter_model(embeddings, original_predictions, ground_truth):
    # Calculate the error in original predictions
    prediction_errors = ground_truth - original_predictions
    
    # Train adapter to predict these errors using embeddings
    adapter_model = create_model()  # Choose appropriate architecture
    adapter_model.train(embeddings, prediction_errors)
    
    return adapter_model

# Using the adapter to enhance predictions
def enhanced_prediction(embeddings, original_predictions, adapter_model):
    # Predict corrections using the adapter
    predicted_corrections = adapter_model.predict(embeddings)
    
    # Apply corrections to original predictions
    enhanced_predictions = original_predictions + predicted_corrections
    
    return enhanced_predictions
```

Sources: [README.md:41-44]()

## Case Study: Enhancing County-Level Unemployment Forecasts

The nowcasting notebook demonstrates how PDFM Embeddings can enhance existing models for predicting current unemployment rates using partial data:

1. Start with a simple baseline model trained on historical unemployment data
2. Incorporate PDFM Embeddings as geospatial covariates
3. Train an adapter model to improve predictions for counties with missing data
4. Evaluate improvements in accuracy metrics (RMSE, MAE)

This approach demonstrates how embeddings can capture spatial relationships and improve predictions across geographically related areas.

Sources: [README.md:53]()

## Best Practices

1. **Feature Selection**: Not all embedding dimensions may be relevant for your task. Consider feature selection techniques to identify the most informative dimensions.

2. **Regularization**: When integrating high-dimensional embeddings, use appropriate regularization techniques to prevent overfitting.

3. **Ablation Testing**: Measure the impact of embeddings by comparing performance with and without them.

4. **Model Explainability**: Use techniques like SHAP values to understand how embeddings contribute to predictions.

5. **Cross-Validation**: Implement rigorous cross-validation to ensure improvements generalize across different regions.

## Integration with Specific Applications

The following table summarizes how to integrate embeddings for different application types:

| Application Type | Embedding Integration Strategy | Example Use Case |
|------------------|--------------------------------|------------------|
| Nowcasting | Use embeddings to predict current conditions in areas with missing data | County-level unemployment prediction |
| Superresolution | Use county-level embeddings to train models that predict at finer ZIP level | ZIP-level poverty estimation |
| Forecasting | Combine embeddings with temporal models (like TimesFM) | Future unemployment rate prediction |
| Geospatial Analysis | Use embeddings as features for predicting Earth Engine data | Nighttime lights prediction |

Sources: [README.md:53-56]()

For detailed implementation examples of these applications, refer to the demonstration notebooks in the repository.

---

# Page: Building New Models with Embeddings

# Building New Models with Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to develop new prediction models using PDFM Embeddings as primary input features. For information about integrating embeddings into existing models, see [Using Embeddings with Existing Models](#2.2).

## Purpose and Scope

Population Dynamics Foundation Model (PDFM) Embeddings can serve as powerful input features for new prediction models across various domains. This guide covers:
- The approach for building models from scratch with embeddings
- Model selection considerations and recommendations
- Step-by-step process for model development
- Best practices for feature engineering
- Example applications from the repository

Sources: [README.md:45-47]()

## Overview of Building New Models with Embeddings

Building new models with PDFM Embeddings provides a direct approach to leveraging the rich spatial information encoded in these vectors. This approach is ideal when you don't have an existing model for your prediction task or when you want to explore the predictive capabilities of the embeddings directly.

```mermaid
flowchart LR
    A["PDFM Embeddings"]
    B["Ground Truth Data"]
    C["Feature Engineering"]
    D["Model Selection"]
    E["Model Training"]
    F["Evaluation"]
    G["Deployment"]
    
    A --> C
    B --> C
    C --> E
    D --> E
    E --> F
    F -->|"Iterate if needed"| C
    F -->|"Performance satisfactory"| G
```

Sources: [README.md:45-47]()

## Model Selection

PDFM Embeddings can serve as input features for various machine learning models. Your choice depends on your specific task, data characteristics, and performance requirements.

### Recommended Model Types

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Model Selection"]
    
    B --> C["Gradient Boosted Decision Trees"]
    B --> D["Neural Networks"]
    B --> E["Linear Models"]
    
    subgraph "GBDT Options"
        C --> C1["XGBoost"]
        C --> C2["LightGBM"]
        C --> C3["CatBoost"]
    end
    
    subgraph "Neural Network Options"
        D --> D1["MLP"]
        D --> D2["ResNet-style"]
        D --> D3["Custom Architectures"]
    end
    
    subgraph "Linear Model Options"
        E --> E1["Ridge Regression"]
        E --> E2["Lasso"]
        E --> E3["Elastic Net"]
    end
    
    C -.-> F["Best for:\n- Tabular data\n- Non-linear relationships\n- Feature importance analysis"]
    D -.-> G["Best for:\n- Complex patterns\n- Large datasets\n- When embeddings need further transformation"]
    E -.-> H["Best for:\n- Interpretability\n- Simpler relationships\n- Limited data scenarios"]
```

### Model Selection Guidelines

| Model Type | Advantages | Best Use Cases | Considerations |
|------------|------------|----------------|----------------|
| **GBDT (XGBoost, LightGBM)** | - Handles non-linear relationships<br>- Feature importance analysis<br>- Robust to outliers | - Tabular data prediction<br>- County-level health metrics<br>- Economic indicators | - May require fewer hyperparameters than neural networks<br>- Good balance of performance and interpretability |
| **MLP / Neural Networks** | - Captures complex patterns<br>- Flexible architecture<br>- Can incorporate temporal aspects | - Complex relationship modeling<br>- When combining with other data types<br>- Forecasting applications | - Requires more data<br>- More hyperparameters to tune<br>- May be computationally intensive |
| **Linear Models** | - Highly interpretable<br>- Computationally efficient<br>- Less prone to overfitting | - Simple relationships<br>- When interpretability is critical<br>- Baseline models | - May miss complex non-linear patterns<br>- May underperform for complex tasks |

Sources: [README.md:46]()

## Step-by-Step Process

### 1. Prepare Your Ground Truth Data

Begin by preparing your target variable data at the postal code or county level, matching the geographic granularity of the embeddings you'll be using.

```mermaid
flowchart LR
    A["Raw Target Data"] --> B["Data Cleaning"]
    B --> C["Geographic Matching"]
    C --> D["Feature Engineering"]
    D --> E["Train/Test Split"]
    
    subgraph "Key Considerations"
        F["Temporal Alignment"]
        G["Geographic Resolution"]
        H["Missing Values"]
    end
    
    C --- F
    C --- G
    B --- H
```

### 2. Load and Preprocess Embeddings

```mermaid
flowchart LR
    A["PDFM Embeddings CSV"] --> B["Load Embeddings"]
    B --> C["Match to Ground Truth"]
    C --> D["Feature Matrix"]
    
    subgraph "Embedding Processing"
        E["Filter by Geography"]
        F["Handle Missing Values"]
        G["Normalize if Needed"]
    end
    
    B --> E
    C --> F
    F --> G
```

### 3. Build and Train Your Model

Choose a model architecture appropriate for your task and train it using the embeddings as features.

```python
# Pseudocode example
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split

# Prepare data
X = pdfm_embeddings  # Your embedding features
y = target_variable  # Your ground truth target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train model
model = GradientBoostingRegressor()
model.fit(X_train, y_train)

# Evaluate
score = model.score(X_test, y_test)
```

### 4. Evaluate and Iterate

Assess model performance using appropriate metrics for your task (RMSE, MAE, R², etc.) and refine as needed.

Sources: [README.md:45-47]()

## Best Practices for Feature Engineering

When using PDFM Embeddings as features in your models, consider these techniques to enhance performance:

### 1. Combining Embeddings with Other Features

```mermaid
flowchart TD
    A["Feature Sources"] --> B["Feature Integration"]
    
    subgraph "Feature Sources"
        A1["PDFM Embeddings"]
        A2["Census Data"]
        A3["Domain-Specific Features"]
        A4["Temporal Indicators"]
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    A4 --> A
    
    B --> C["Feature Selection"]
    C --> D["Feature Transformation"]
    D --> E["Final Feature Matrix"]
    
    subgraph "Transformation Methods"
        D1["PCA"]
        D2["Feature Interactions"]
        D3["Polynomial Features"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

### 2. Dimensionality Reduction

Consider using techniques like PCA or t-SNE to reduce embedding dimensions while preserving important information:

| Technique | When to Use | Implementation Complexity |
|-----------|-------------|---------------------------|
| **PCA** | For linear relationships, general dimensionality reduction | Low |
| **t-SNE** | For visualizing high-dimensional data | Medium |
| **UMAP** | For preserving both local and global structure | Medium |
| **Autoencoder** | For non-linear dimensionality reduction | High |

### 3. Handling Geographic Scales

Match the geographic resolution of your embeddings to your prediction task:

- County-level embeddings for county-level predictions
- ZIP code embeddings for more granular analysis
- Consider aggregation or disaggregation techniques when needed

Sources: [README.md:38-47]()

## Example Applications

The repository includes several demonstration notebooks that show how to build models using PDFM Embeddings:

### Nowcasting Example

The nowcasting notebook demonstrates how to use embeddings to predict current outcomes for counties using partial data.

Key implementation points:
- Uses XGBoost with embeddings as features
- Demonstrates prediction of health metrics like obesity rates
- Shows how to evaluate model performance

### Superresolution Example

This example shows how to train a model at county level and predict at ZIP code level:

- Uses embeddings to bridge different geographic scales
- Demonstrates imputation by training on 20% of locations and predicting for the remaining 80%
- Employs neural network architecture optimized for spatial predictions

Sources: [README.md:53-54]()

## Troubleshooting and Common Pitfalls

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| **Overfitting** | Too many embedding dimensions relative to sample size | Use regularization, dimensionality reduction, or simpler models |
| **Poor generalization to new regions** | Limited geographic diversity in training data | Ensure training data covers diverse regions; consider spatial cross-validation |
| **Computational bottlenecks** | High-dimensional embedding processing | Consider dimensionality reduction or chunked processing for large datasets |
| **Geographic misalignment** | Mismatch between embedding geography and target variable | Ensure consistent geographic identifiers; consider crosswalks between different geographic systems |

## Conclusion

Building new models with PDFM Embeddings provides a powerful approach to spatially-aware prediction. By following the guidelines in this document, you can leverage these embeddings to create effective prediction models for a wide range of applications from public health to economic forecasting.

For specific application examples, see the [Application Demonstrations](#3) section of the wiki.

Sources: [README.md:23-30](), [README.md:45-47]()

---

# Page: Application Demonstrations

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

# Page: Nowcasting with PDFM

# Nowcasting with PDFM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/pdfm_nowcasting.ipynb](notebooks/pdfm_nowcasting.ipynb)

</details>



## Overview

This document explains how to use Population Dynamics Foundation Model (PDFM) embeddings for nowcasting applications. Nowcasting refers to the process of using past and partial present-day data to predict current outcomes for locations where recent data is not yet available. For information about forecasting future periods, see [Forecasting with TimesFM](#3.3).

PDFM embeddings provide a powerful spatial context that can significantly improve nowcasting accuracy, especially when historical data is limited.

Sources: [README.md:53-54](), [notebooks/pdfm_nowcasting.ipynb:242-245]()

## Nowcasting Process

Nowcasting with PDFM follows a straightforward workflow that combines historical data with PDFM embeddings to predict current values for locations with missing data.

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Model Training"]
    B --> C["Prediction"]
    C --> D["Evaluation"]
    
    subgraph "Data Preparation"
        A1["Load PDFM\nCounty Embeddings"]
        A2["Acquire Historical\nTarget Data"]
        A3["Split Counties into\nTrain/Test Sets"]
    end
    
    subgraph "Model Training"
        B1["Feature Set Selection"]
        B2["LightGBM Model\nInitialization"]
        B3["Model Fitting"]
    end
    
    subgraph "Prediction"
        C1["Apply Model to\nTest Counties"]
    end
    
    subgraph "Evaluation"
        D1["Calculate MAE"]
        D2["Calculate MAPE"]
    end
    
    A --> A1
    A --> A2
    A --> A3
    
    B --> B1
    B --> B2
    B --> B3
    
    C --> C1
    
    D --> D1
    D --> D2
    
    A1 -.-> |"330-dimensional\nvectors"| B1
    A2 -.-> |"Historical time\nseries data"| B1
    A3 -.-> |"Train counties with\ncomplete data"| B3
    B3 -.-> |"Trained model"| C1
    A3 -.-> |"Test counties for\nprediction"| C1
    C1 -.-> |"Predicted values"| D1
    C1 -.-> |"Predicted values"| D2
```

Sources: [notebooks/pdfm_nowcasting.ipynb:252-298](), [notebooks/pdfm_nowcasting.ipynb:242-245]()

## Data Preparation

### Loading County Embeddings

The first step is to load the PDFM county embeddings, which are 330-dimensional vectors that represent the socioeconomic and activity characteristics of each county.

```mermaid
flowchart LR
    A["county_embeddings.csv"] --> B["pandas.read_csv()"]
    B --> C["county_embeddings\nDataFrame"]
    
    C --> D["place\n(county identifier)"]
    C --> E["feature0...feature329\n(330 dimensions)"]
```

Each county embedding captures complex, multidimensional interactions among human behaviors, environmental factors, and local contexts, providing rich spatial representation that can inform predictions.

Sources: [notebooks/pdfm_nowcasting.ipynb:78-84](), [README.md:3-13]()

### Acquiring Target Data

For demonstration purposes, the notebook uses county-level unemployment data from Data Commons:

```mermaid
flowchart LR
    A["Data Commons API"] --> B["build_time_series_dataframe()"]
    B --> C["Unemployment Rate\nTime Series"]
    
    C --> D["Historical Months\n(e.g., 2024-02 to 2024-07)"]
    C --> E["Target Month\n(e.g., 2024-08)"]
```

Sources: [notebooks/pdfm_nowcasting.ipynb:119-136](), [notebooks/pdfm_nowcasting.ipynb:316-322]()

## Model Implementation

The notebook implements a nowcasting solution using a LightGBM (Light Gradient Boosting Machine) model, which works well with the high-dimensional embedding data.

### Feature Set Configuration

Three different feature set configurations are evaluated:

| Feature Set | Description | Components |
|-------------|-------------|------------|
| Past Unemployment | Uses only historical unemployment data | 6 months of historical unemployment rates |
| Embeddings Only | Uses only PDFM embeddings | 330 embedding dimensions |
| Embeddings + Past Unemployment | Combines both data sources | 330 embedding dimensions + historical unemployment |

Sources: [notebooks/pdfm_nowcasting.ipynb:332-340]()

### Model Training and Evaluation

The implementation uses a train-test split approach where:
1. 1,000 counties are randomly selected for training
2. The remaining counties are used for testing (simulating counties with missing current data)
3. The model is trained to predict the unemployment rate for the test month
4. Performance is evaluated using Mean Absolute Error (MAE) and Mean Absolute Percentage Error (MAPE)

```mermaid
flowchart TD
    A["Model Training"] --> B["LGBMRegressor"]
    B --> C["train_and_evaluate()"]
    
    C --> D["evaluate_model()"]
    D --> E["Performance Metrics"]
    
    subgraph "Model Parameters"
        P1["min_child_samples: 10"]
        P2["num_leaves: 23"]
        P3["max_bin: 100"]
        P4["n_estimators: 100"]
        P5["learning_rate: 0.1"]
    end
    
    P1 --> B
    P2 --> B
    P3 --> B
    P4 --> B
    P5 --> B
    
    subgraph "Evaluation Metrics"
        E1["MAE: Mean Absolute Error"]
        E2["MAPE: Mean Absolute\nPercentage Error"]
    end
    
    E --> E1
    E --> E2
```

Sources: [notebooks/pdfm_nowcasting.ipynb:253-298](), [notebooks/pdfm_nowcasting.ipynb:342-352]()

## Performance Analysis

The notebook demonstrates that PDFM embeddings can significantly improve nowcasting performance, particularly when historical data is limited.

### With Substantial Historical Data

When using 6 months of historical unemployment data (from 2024-02 to 2024-07 to predict 2024-08), the embeddings still provide measurable improvement:

| Feature Set | MAE | MAPE |
|-------------|-----|------|
| Past Unemployment | Lower | Lower |
| Embeddings Only | Medium | Medium |
| Embeddings + Past Unemployment | Lowest | Lowest |

### With Limited Historical Data

The advantage of using PDFM embeddings becomes more pronounced when historical data is limited. When using only 1 month of historical data (2024-07 to predict 2024-08):

| Feature Set | MAE | MAPE |
|-------------|-----|------|
| Past Unemployment (MinHist) | Highest | Highest |
| Embeddings Only | Medium | Medium |
| Embeddings + Past Unemployment (MinHist) | Lowest | Lowest |

The relative performance improvement from adding embeddings is substantially greater when historical data is sparse.

Sources: [notebooks/pdfm_nowcasting.ipynb:362-364](), [notebooks/pdfm_nowcasting.ipynb:414-416]()

## Visualization Capabilities

The notebook also demonstrates how to visualize both embeddings and prediction results geographically:

```mermaid
flowchart TD
    A["GeoPandas\nIntegration"] --> B["Spatial Visualization"]
    
    subgraph "Geographic Data"
        G1["county.geojson"]
        G2["County Embeddings"]
    end
    
    G1 --> A
    G2 --> A
    
    B --> V1["Visualize Embedding\nDimensions"]
    B --> V2["Visualize Prediction\nResults"]
    B --> V3["Compare Actual vs.\nPredicted Values"]
    
    V1 --> R1["Regional Patterns\nin Embeddings"]
    V2 --> R2["Spatial Distribution\nof Predictions"]
    V3 --> R3["Spatial Error\nAnalysis"]
```

Sources: [notebooks/pdfm_nowcasting.ipynb:181-185](), [notebooks/pdfm_nowcasting.ipynb:215-229]()

## Implementation Steps

To implement nowcasting with PDFM embeddings in your own application:

1. **Obtain PDFM Embeddings**: Request access through the intake form mentioned in [Accessing the Embeddings](#2.1).

2. **Prepare Target Data**: Gather historical data for your target variable (e.g., unemployment rates, health metrics, economic indicators).

3. **Data Integration**:
   ```python
   # Join embeddings with ground truth data
   data = county_embeddings.join(target_data[historical_dates + [target_date]])
   ```

4. **Model Training**:
   ```python
   # Split data for training and testing
   train_data = data.sample(n=1000, random_state=42)
   test_data = data.drop(train_data.index)
   
   # Define feature sets
   feature_sets = {
       'Historical Only': historical_dates,
       'Embeddings Only': embedding_features,
       'Combined': embedding_features + historical_dates,
   }
   
   # Train and evaluate models
   results = train_and_evaluate(
       train_data=train_data,
       test_data=test_data,
       feature_sets=feature_sets,
       test_date=target_date
   )
   ```

5. **Deploy for Production**:
   - Train on all available data except for counties with missing current values
   - Use the model to predict values for counties with missing data
   - Update predictions as new ground truth data becomes available

Sources: [notebooks/pdfm_nowcasting.ipynb:308-359]()

## Conclusion

Nowcasting with PDFM embeddings offers a powerful approach to predict current conditions in locations where data is not yet available. The 330-dimensional embeddings capture complex socioeconomic and behavioral patterns that significantly improve prediction accuracy, especially when historical data is limited.

The implementation provided in the repository demonstrates this capability using unemployment data, but the same approach can be applied to various geospatial prediction tasks including population health outcomes, economic indicators, retail analysis, and marketing optimization.

Sources: [README.md:23-30](), [notebooks/pdfm_nowcasting.ipynb:372-374]()

---

# Page: Superresolution and Imputation

# Superresolution and Imputation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/pdfm_superresolution_and_imputation.ipynb](notebooks/pdfm_superresolution_and_imputation.ipynb)

</details>



## Purpose and Scope

This document details the superresolution and imputation capabilities of the Population Dynamics Foundation Model (PDFM) Embeddings system. Superresolution refers to the process of using county-level data to predict outcomes at finer spatial resolutions (ZIP code level), while imputation involves filling in missing data points across geographical areas. For information about temporal forecasting, see [Forecasting with TimesFM](#3.3), and for nowcasting applications, see [Nowcasting with PDFM](#3.1).

## Overview

Superresolution and imputation are critical techniques for enhancing geospatial analysis by:
1. Increasing spatial resolution from coarser (county) to finer (ZIP code) geographic units
2. Filling gaps in geospatial datasets where observations are missing

The PDFM Embeddings enable these capabilities by capturing rich, multidimensional interactions among human behaviors, environmental factors, and local contexts at specific locations.

Sources: [README.md:53-55]()

## System Architecture

### Superresolution and Imputation Workflow

```mermaid
flowchart TD
    A["County-level Data"] --> B["County-level PDFM Embeddings"]
    C["Target Variable Training Data<br>(e.g., Poverty Rates)"] --> D["Model Training"]
    B --> D
    D --> E["Trained Model"]
    
    F["ZIP-level PDFM Embeddings"] --> G["Model Inference"]
    E --> G
    
    G --> H["High-resolution ZIP-level Predictions"]
    G --> I["Imputed Values for Missing Locations"]
    
    subgraph "Data Sources"
        J["ZCTA Poverty Dataset<br>(zcta_poverty.csv)"]
        K["CONUS27 Dataset<br>(conus27.csv)"]
    end
    
    J --> C
    K --> C
```

The superresolution and imputation system leverages the PDFM Embeddings to transition from county-level to ZIP-level predictions and fill in missing data points. The embeddings function as feature vectors that capture the complex spatial relationships between different geographic areas.

Sources: [README.md:53-55](), [README.md:61-65]()

## Technical Implementation

### Superresolution Process

```mermaid
flowchart LR
    A["County-level Target<br>Variable Data"] --> B["Feature Engineering"]
    C["County PDFM Embeddings"] --> B
    B --> D["Train Model at<br>County Level"]
    D --> E["Trained Model"]
    
    F["ZIP PDFM Embeddings"] --> G["Apply Model at<br>ZIP Level"]
    E --> G
    G --> H["ZIP-level<br>Predictions"]
    
    subgraph "Model Evaluation"
        I["Ground Truth<br>ZIP Data"]
        H --> J["Evaluation<br>Metrics"]
        I --> J
    end
```

Superresolution involves:

1. **Model Training**: A predictive model is trained using county-level data and PDFM embeddings to learn the relationship between embeddings and the target variable
2. **Cross-Scale Application**: The trained model is then applied to ZIP-level PDFM embeddings to generate predictions at a finer spatial resolution
3. **Validation**: The predictions are validated against available ZIP-level ground truth data (where available)

The high-dimensional nature of PDFM embeddings preserves spatial relationships that enable the model to effectively translate predictions across different geographic scales.

Sources: [README.md:54-55]()

### Imputation Technique

The imputation capability demonstrates how PDFM embeddings can fill in missing data across geographic areas:

1. The system trains on a subset of available data (approximately 20% of ZIP codes)
2. It then predicts values for the remaining 80% of ZIP codes
3. This approach leverages the spatial relationships encoded in the embeddings to make accurate predictions for areas without direct observations

This technique is particularly valuable for generating complete geospatial datasets when collecting comprehensive data would be impractical or cost-prohibitive.

Sources: [README.md:54-55]()

## Data Sources and Benchmarks

The superresolution and imputation system uses several key datasets:

| Dataset | Description | Use Case |
|---------|-------------|----------|
| PDFM County Embeddings | Vector representations of counties | Source domain for superresolution |
| PDFM ZIP Code Embeddings | Vector representations of ZIP codes | Target domain for superresolution |
| CONUS27 Dataset | Contains various population health indicators and geographic features | Benchmark for superresolution tasks |
| ZCTA Poverty Dataset | Annual poverty estimates at ZIP Code level (2011-2022) | Training and evaluation for superresolution |

The system's performance can be evaluated using metrics like Mean Absolute Error (MAE) and Root Mean Square Error (RMSE) between predicted and actual values at the ZIP code level.

Sources: [README.md:61-65]()

## Embedding Utilization

```mermaid
flowchart TD
    subgraph "County Level"
        A["County PDFM Embeddings"]
        B["County-level<br>Ground Truth"]
    end
    
    subgraph "Model Architecture"
        C["Feature Extraction"]
        D["Model Training<br>(GBDT/MLP/Linear)"]
        E["Model Weights"]
    end
    
    subgraph "ZIP Level"
        F["ZIP PDFM Embeddings"]
        G["ZIP-level<br>Prediction"]
        H["Optional: Partial<br>ZIP-level Ground Truth"]
    end
    
    A --> C
    B --> D
    C --> D
    D --> E
    
    F --> I["Feature Extraction"]
    E --> J["Inference"]
    I --> J
    J --> G
    
    H --> K["Validation<br>(when available)"]
    G --> K
```

The embeddings contain rich information about:
- Aggregated search trends
- Aggregated maps data
- Aggregated busyness patterns
- Weather and air quality

This encoded information allows models to identify patterns that transcend geographic scales and fill in missing data points.

Sources: [README.md:7-13]()

## Practical Applications

The superresolution and imputation capabilities support numerous real-world applications:

1. **Public Health Analysis**: Generating ZIP-level health risk indicators when only county-level data is available
2. **Economic Forecasting**: Creating complete poverty or unemployment datasets by filling gaps in official statistics
3. **Retail Site Selection**: Identifying promising store locations using complete, high-resolution demographic data
4. **Marketing Optimization**: Developing ZIP-level targeting strategies based on county-level success patterns

Sources: [README.md:23-30]()

## Using the Superresolution and Imputation Demo

The repository includes a demonstration notebook that showcases the superresolution and imputation capabilities:

- **Demo Location**: `notebooks/pdfm_superresolution_and_imputation.ipynb`
- **Access Method**: Available via [Google Colab](https://colab.sandbox.google.com/github/google-research/population-dynamics/blob/master/notebooks/pdfm_superresolution_and_imputation.ipynb)
- **Demonstration**: Shows how to train a model at county level to predict at ZIP code level, and how to use 20% of ZIP codes to predict the remaining 80%

The notebook provides a practical example of implementing these techniques with PDFM embeddings.

Sources: [README.md:54-55]()

## Best Practices

When using PDFM embeddings for superresolution and imputation:

1. **Validate When Possible**: Use a subset of known ZIP-level data to validate the model's accuracy before applying to areas without ground truth
2. **Consider Geography Type**: Different geographic relationships may exist in urban versus rural areas
3. **Target Variable Selection**: Some variables may be more amenable to superresolution than others based on their spatial distribution characteristics
4. **Model Selection**: Experiment with different prediction models (GBDT, MLP, linear) as performance may vary depending on the target variable

Sources: [README.md:45-47]()

## Related Documentation

- For temporal forecasting applications, see [Forecasting with TimesFM](#3.3)
- For predicting current outcomes using partial data, see [Nowcasting with PDFM](#3.1)
- For information about benchmark datasets, see [Benchmark Datasets](#4)

---

# Page: Forecasting with TimesFM

# Forecasting with TimesFM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/pdfm_timesfm_forecasting_final.ipynb](notebooks/pdfm_timesfm_forecasting_final.ipynb)

</details>



## Purpose and Scope

This document explains how to leverage PDFM Embeddings in combination with TimesFM to perform spatiotemporal forecasting tasks. TimesFM (Temporal Forecasting Model) is a univariate forecasting model that, when integrated with PDFM Embeddings, enables more accurate predictions of time series data across geographic regions. For information about nowcasting applications, see [Nowcasting with PDFM](#3.1). For information about spatial resolution enhancement, see [Superresolution and Imputation](#3.2).

## Overview of TimesFM Forecasting

TimesFM forecasting represents an experimental yet powerful approach for predicting future values of socioeconomic and health indicators across geographic regions. The system combines the strengths of two complementary components:

1. **TimesFM**: A univariate time series forecasting model that captures temporal patterns
2. **PDFM Embeddings**: Location-specific vector representations that encode rich geospatial context

The primary innovation in this approach is using PDFM Embeddings to adjust forecasting errors from the TimesFM model, leading to more accurate spatiotemporal predictions.

```mermaid
flowchart TD
    A["Historical Time Series Data"] --> B["TimesFM Forecasting Model"]
    B --> C["Initial Forecasts"]
    D["PDFM Embeddings"] --> E["Error Correction Model"]
    C --> E
    E --> F["Adjusted Forecasts"]
    
    subgraph "TimesFM Component"
        B
    end
    
    subgraph "PDFM Component"
        D
        E
    end
```

Sources: [README.md:55-55]()

## System Architecture

The TimesFM forecasting system follows a two-stage prediction architecture that combines time series forecasting with spatial context adjustment.

```mermaid
flowchart LR
    A["Input Data Sources"] --> B["Data Preparation"]
    B --> C["Feature Engineering"]
    
    subgraph "Stage 1: TimesFM Forecasting"
        C --> D["TimesFM Model"]
        D --> E["Base Forecasts"]
    end
    
    subgraph "Stage 2: PDFM Adjustment"
        E --> F["Error Analysis"]
        G["PDFM Embeddings"] --> H["Adjustment Model"]
        F --> H
        H --> I["Final Adjusted Forecasts"]
    end
    
    J["Benchmark Datasets"] --> B
    J --> K["Evaluation"]
    I --> K
```

The architecture consists of two main stages:

1. **Base Forecasting**: TimesFM generates initial predictions based solely on historical time series patterns
2. **Error Adjustment**: PDFM Embeddings are used to train a model that corrects systematic errors in the base forecasts by incorporating spatial context

Sources: [README.md:55-55](), [README.md:63-65]()

## Data Requirements and Preparation

The TimesFM forecasting system requires two primary types of data:

1. **Historical Time Series Data**: Temporal sequences of the target variable (e.g., unemployment rates, poverty rates) organized by geographic region
2. **PDFM Embeddings**: Vector representations for the corresponding geographic regions

### Benchmark Datasets

The repository includes benchmark datasets specifically designed for evaluating forecasting capabilities:

| Dataset | Description | Time Range | Geographic Level | 
|---------|-------------|------------|------------------|
| `county_unemployment.csv` | Monthly unemployment rates | 1990-2024 | County |
| `zcta_poverty.csv` | Annual poverty estimates | 2011-2022 | ZIP Code Tabulation Area (ZCTA) |

These datasets can be used to train and evaluate TimesFM forecasting models.

Sources: [README.md:63-65]()

## Implementation Workflow

The TimesFM forecasting implementation follows this general workflow:

```mermaid
flowchart TD
    A["Load Historical Data"] --> B["Prepare Time Series"]
    B --> C["Train TimesFM Model"]
    C --> D["Generate Base Forecasts"]
    D --> E["Compute Forecast Errors"]
    E --> F["Extract PDFM Embeddings"]
    F --> G["Train Error Adjustment Model"]
    G --> H["Apply Adjustment to New Forecasts"]
    H --> I["Evaluate Final Predictions"]
    
    subgraph "Data Preparation Phase"
        A
        B
    end
    
    subgraph "Base Forecasting Phase"
        C
        D
    end
    
    subgraph "Error Adjustment Phase"
        E
        F
        G
        H
    end
    
    subgraph "Evaluation Phase"
        I
    end
```

Sources: [README.md:55-55]()

## Key Components

### 1. TimesFM Base Model

TimesFM serves as the foundation for temporal forecasting. It:

- Processes univariate time series data
- Identifies temporal patterns, seasonality, and trends
- Generates base forecasts for future time periods
- Works independently for each geographic region

### 2. Error Adjustment with PDFM Embeddings

The error adjustment component:

- Calculates the difference between TimesFM predictions and actual values in training data
- Uses PDFM Embeddings as features to learn systematic error patterns
- Builds a model (typically gradient boosting or neural network) that correlates embeddings with prediction errors
- Applies learned adjustments to new TimesFM forecasts

### 3. Combined Prediction System

The final system:

- Integrates temporal and spatial context for more accurate predictions
- Leverages the complementary strengths of both components
- Produces forecasts that account for both time series patterns and location-specific factors

## Usage Example

Below is a conceptual example of how the TimesFM forecasting system is implemented:

1. **Prepare historical data**: Organize time series data by geographic region
2. **Train TimesFM model**: Build univariate forecasting model on historical data
3. **Generate initial forecasts**: Apply TimesFM to predict future values
4. **Calculate error patterns**: Compare TimesFM predictions to ground truth in training periods
5. **Train adjustment model**: Use PDFM Embeddings to predict error patterns
6. **Apply combined model**: Generate TimesFM forecasts and apply adjustments

The system works particularly well for economic indicators like unemployment rates and poverty estimates, which have both temporal patterns (business cycles, seasonal variations) and spatial dependencies (regional economic conditions).

## Performance and Evaluation

The TimesFM forecasting system can be evaluated using standard time series metrics:

| Metric | Description |
|--------|-------------|
| Mean Absolute Error (MAE) | Average absolute difference between predictions and actual values |
| Root Mean Square Error (RMSE) | Root of the average squared differences |
| Mean Absolute Percentage Error (MAPE) | Average percentage difference |
| R² Score | Proportion of variance explained by the model |

The benchmark datasets provided in the repository allow for comprehensive evaluation across different:

- Geographic levels (county, ZIP code)
- Time periods
- Socioeconomic indicators

## Limitations and Considerations

When using the TimesFM forecasting approach, consider the following limitations:

1. **Temporal depth**: The model performs best with sufficient historical data (multiple years)
2. **Spatial coverage**: Results may vary in regions with limited data representation
3. **Sudden shifts**: Like most forecasting methods, the approach may struggle with unprecedented events or structural breaks
4. **Computational requirements**: The two-stage approach requires more computational resources than standalone forecasting

Sources: [README.md:55-55](), [README.md:63-65]()

## Integration with Other PDFM Components

The TimesFM forecasting system is designed to work seamlessly with other components of the PDFM ecosystem. It can be integrated with:

- **Nowcasting**: Combine TimesFM forecasts with nowcasting for comprehensive temporal coverage
- **Superresolution**: Apply forecasting at higher geographic resolution after superresolution
- **Earth Engine Integration**: Incorporate additional geospatial variables from Earth Engine

```mermaid
flowchart TD
    A["TimesFM Forecasting"] --- B["Nowcasting"]
    A --- C["Superresolution"]
    A --- D["Earth Engine Integration"]
    
    E["PDFM Embeddings"] --> A
    E --> B
    E --> C
    E --> D
    
    subgraph "PDFM Application Ecosystem"
        A
        B
        C
        D
    end
```

Sources: [README.md:50-56]()

## Conclusion

TimesFM forecasting represents an innovative approach to spatiotemporal prediction by combining traditional time series forecasting with the rich contextual information captured in PDFM Embeddings. This approach is particularly valuable for predicting socioeconomic indicators across geographic regions, where both temporal patterns and spatial contexts are important factors. By leveraging the adjustment capabilities of PDFM Embeddings, the system can overcome many limitations of traditional univariate forecasting models.

For a practical implementation example, refer to the demonstration notebook: `pdfm_timesfm_forecasting_final.ipynb`.

---

# Page: Integration with Earth Engine

# Integration with Earth Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/pdfm_earth_engine.ipynb](notebooks/pdfm_earth_engine.ipynb)

</details>



## Purpose and Scope

This document outlines how to integrate Population Dynamics Foundation Model (PDFM) Embeddings with Google Earth Engine for geospatial analysis and prediction. It covers the architecture of the integration, implementation details, and demonstrates how to use PDFM embeddings to predict Earth Engine data such as nighttime lights. This integration enables enhanced geospatial understanding and applications for environmental and socioeconomic forecasting.

For information about other application demonstrations, see [Application Demonstrations](#3).

Sources: [README.md:56-57]()

## Overview of Earth Engine Integration

Google Earth Engine is a cloud-based platform for planetary-scale geospatial analysis that brings Google's computational capabilities to bear on a variety of high-impact societal issues including deforestation, drought, disaster, disease, food security, water management, climate monitoring, and environmental protection. The integration of PDFM Embeddings with Earth Engine allows for sophisticated predictions of geospatial variables using the rich contextual information captured in the embeddings.

```mermaid
flowchart LR
    A["PDFM Embeddings"] --> B["Integration Layer"]
    C["Google Earth Engine Data"] --> B
    B --> D["Prediction Models"]
    D --> E["Geospatial Predictions"]
    
    subgraph "Earth Engine Data Types"
        C1["ZCTA/County Boundaries"]
        C2["Tree Cover"]
        C3["Night Lights"]
        C4["Elevation"]
    end
    
    C1 --> C
    C2 --> C
    C3 --> C
    C4 --> C
    
    subgraph "Prediction Applications"
        E1["Environmental Monitoring"]
        E2["Socioeconomic Analysis"]
        E3["Urban Development"]
        E4["Resource Planning"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

Sources: [README.md:74-78]()

## Architecture

The integration architecture allows PDFM embeddings to be used as input features for predicting Earth Engine data. The system leverages the spatial relationships encoded in the embeddings to make predictions about geospatial variables available through Earth Engine.

```mermaid
flowchart TD
    A["PDFM Embeddings"] --> B["Feature Preparation"]
    C["Earth Engine API"] --> D["Geospatial Data Retrieval"]
    D --> E["Data Processing"]
    B --> F["Prediction Model"]
    E --> F
    F --> G["Predicted Geospatial Variables"]
    G --> H["Visualization & Analysis"]
    
    subgraph "PDFM Data Sources"
        A1["County Embeddings"]
        A2["ZIP Code Embeddings"]
    end
    
    A1 --> A
    A2 --> A
    
    subgraph "Model Types"
        F1["Linear Regression"]
        F2["Random Forest"]
        F3["Neural Networks"]
    end
    
    F --> F1
    F --> F2
    F --> F3
```

Sources: [README.md:56-57]()

## Implementation Process

The process of integrating PDFM embeddings with Earth Engine data involves several key steps:

1. **Access PDFM Embeddings**: Obtain access to the embeddings as described in [Accessing the Embeddings](#2.1)
2. **Access Earth Engine Data**: Use the Earth Engine API to retrieve relevant geospatial data
3. **Align Spatial References**: Ensure consistent geographic references between embeddings and Earth Engine data
4. **Feature Engineering**: Combine embeddings with additional features if necessary
5. **Model Training**: Train a prediction model using the embeddings as input features
6. **Prediction**: Generate predictions for the target geospatial variable
7. **Visualization**: Visualize results on maps for analysis

### Data Preparation

To properly integrate PDFM embeddings with Earth Engine, the data must be spatially aligned. This typically involves:

1. Matching geographic identifiers (county FIPS codes, ZIP codes)
2. Ensuring consistent coordinate systems
3. Aggregating or disaggregating data to match spatial resolutions

### Model Training

The following table outlines recommended model approaches based on the prediction task:

| Prediction Task | Recommended Model | Key Features |
|-----------------|-------------------|--------------|
| Continuous Variables (e.g., nighttime lights intensity) | Linear Regression, Random Forest | PDFM embeddings, geographic coordinates, time variables |
| Categorical Variables (e.g., land cover types) | Random Forest, Neural Networks | PDFM embeddings, elevation, existing land cover |
| Time Series (e.g., changes in nighttime lights) | LSTM, TimesFM | PDFM embeddings, historical values, temporal features |

Sources: [README.md:56-57](), [README.md:74-78]()

## Nighttime Lights Prediction Use Case

One of the primary demonstrations of Earth Engine integration is the prediction of nighttime lights. This use case showcases how PDFM embeddings can be used to predict VIIRS nighttime lights data available through Earth Engine.

```mermaid
sequenceDiagram
    participant User
    participant PDFM as "PDFM Embeddings"
    participant EarthEngine as "Earth Engine API"
    participant Model as "Prediction Model"
    participant Visualization as "Visualization Tools"
    
    User->>PDFM: Load county/ZIP embeddings
    User->>EarthEngine: Request nighttime lights data
    EarthEngine-->>User: Return VIIRS DNB data
    User->>Model: Train model (embeddings → nighttime lights)
    Model-->>User: Return trained model
    User->>Model: Generate predictions
    Model-->>User: Return predicted nighttime lights
    User->>Visualization: Create maps of predictions
    User->>Visualization: Compare predictions to actual values
    Visualization-->>User: Display evaluation metrics
```

### Example Analysis Flow

The typical workflow for nighttime lights prediction includes:

1. **Data Acquisition**:
   - Load PDFM embeddings
   - Retrieve nighttime lights data from NOAA/VIIRS/DNB/ANNUAL_V22 through Earth Engine
   
2. **Data Processing**:
   - Aggregate nighttime lights data to match embedding geography (county or ZIP level)
   - Split data into training and testing sets
   
3. **Model Training**:
   - Train regression model using embeddings to predict nighttime light intensity
   
4. **Evaluation**:
   - Calculate metrics (RMSE, R²)
   - Visualize predicted vs. actual values
   
5. **Applications**:
   - Use predictions for economic activity assessment
   - Monitor development patterns
   - Identify areas of growth or decline

Sources: [README.md:56-57](), [README.md:74-78]()

## Additional Earth Engine Data Sources

Beyond nighttime lights, the integration supports prediction and analysis of various Earth Engine datasets:

1. **Land Cover and Vegetation**:
   - Tree cover from ESA/WorldCover/v100
   - Vegetation indices
   - Land use classification
   
2. **Terrain**:
   - Elevation data from USGS/SRTMGL1_003
   - Slope and aspect
   - Watershed boundaries
   
3. **Administrative Boundaries**:
   - ZCTA and county boundaries from TIGER datasets
   - Census tracts
   - Political boundaries

Sources: [README.md:74-78]()

## Best Practices and Considerations

When integrating PDFM embeddings with Earth Engine, consider the following best practices:

1. **Spatial Resolution Matching**:
   - Ensure that the spatial resolution of Earth Engine data is appropriately matched to embedding geography
   - Consider spatial aggregation or disaggregation techniques

2. **Temporal Alignment**:
   - Match the timeframe of Earth Engine data with the temporal context of embeddings
   - For time series analysis, ensure consistent temporal intervals

3. **Validation Approaches**:
   - Use cross-validation with spatial awareness to account for spatial autocorrelation
   - Evaluate predictions across different geographic contexts

4. **Computational Efficiency**:
   - Utilize Earth Engine's computational capabilities for large-scale operations
   - Process and aggregate data in Earth Engine before integration with embeddings

5. **Data Access Requirements**:
   - Ensure you have appropriate access to Earth Engine (requires Google Earth Engine account)
   - Follow usage policies for both PDFM embeddings and Earth Engine data

Sources: [README.md:56-57](), [README.md:74-78]()

## Limitations

When working with the Earth Engine integration, be aware of these limitations:

1. **Data Currency**:
   - Earth Engine datasets have varying update frequencies
   - Consider the temporal alignment with PDFM embeddings

2. **Geographic Coverage**:
   - PDFM embeddings are currently available for the contiguous United States
   - Earth Engine data may have global coverage but quality varies by region

3. **Resolution Differences**:
   - Earth Engine datasets often have higher spatial resolution than county or ZIP-level embeddings
   - Downscaling techniques may introduce uncertainties

Sources: [README.md:15](), [README.md:74-78]()

## Case Study: Socioeconomic Analysis with Nighttime Lights

Nighttime lights data serves as a proxy for economic activity and development. By integrating PDFM embeddings with nighttime lights data from Earth Engine, researchers can:

1. Identify areas with economic activity not captured in official statistics
2. Track recovery after natural disasters
3. Monitor urban expansion and development patterns
4. Assess electrification and infrastructure development
5. Correlate population behaviors with economic indicators

The integration enables analysis that combines the rich behavioral and contextual information in PDFM embeddings with objective satellite measurements of human activity.

Sources: [README.md:56-57]()

---

# Page: Benchmark Datasets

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

# Page: CONUS27 Dataset

# CONUS27 Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/benchmarks/conus27.csv](data/benchmarks/conus27.csv)

</details>



## Purpose and Scope

The CONUS27 dataset serves as a comprehensive benchmark dataset for evaluating and demonstrating the capabilities of Population Dynamics Foundation Model (PDFM) Embeddings across multiple geospatial prediction tasks. This document details the structure, contents, and usage of the CONUS27 dataset specifically. For information about other benchmark datasets, see [County Unemployment Dataset](#4.2) and [ZCTA Poverty Dataset](#4.3).

Sources: [README.md:60-62]()

## Dataset Overview

CONUS27 is a versatile benchmark dataset covering the Contiguous United States (CONUS) with multiple health, demographic, and geographic variables. The dataset is designed specifically to support three key geospatial inference tasks:

1. **Interpolation**: Filling in gaps within geographic regions
2. **Superresolution**: Predicting outcomes at finer spatial scales (e.g., county to ZIP code level)
3. **Extrapolation**: Projecting data over large missing regions

The dataset is stored in CSV format as `conus27.csv` and contains location identifiers along with health indicators and geographic features.

```mermaid
flowchart LR
    subgraph "CONUS27 Dataset"
        A["conus27.csv"]
    end
    
    A --> B["Geospatial Tasks"]
    
    subgraph "Geospatial Tasks"
        B1["Interpolation"]
        B2["Superresolution"]
        B3["Extrapolation"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    subgraph "Applications"
        C1["Nowcasting Demo"]
        C2["Superresolution Demo"]
        C3["Earth Engine Demo"]
    end
    
    B1 --> C1
    B2 --> C2
    B3 --> C1
    B3 --> C3
```

Sources: [README.md:61-62]()

## Dataset Structure

The CONUS27 dataset contains a rich set of variables organized into several categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Location Identifiers | Geographic identifiers at multiple levels | Place, county, state |
| Spatial Coordinates | Precise geographic positioning | Latitude, longitude |
| Health Indicators | Population health metrics from CDC PLACES | Disease prevalence, health behaviors |
| Geographic Features | Physical and environmental characteristics | Tree cover, elevation, nighttime lights |

```mermaid
erDiagram
    CONUS27 {
        string place
        string county
        string state
        float latitude
        float longitude
        float health_indicators
        float geographic_features
    }
    
    LOCATION-IDENTIFIERS ||--|| CONUS27 : contains
    HEALTH-INDICATORS ||--|| CONUS27 : contains
    GEOGRAPHIC-FEATURES ||--|| CONUS27 : contains
    
    LOCATION-IDENTIFIERS {
        string place
        string county
        string state
    }
    
    HEALTH-INDICATORS {
        float disease_prevalence
        float health_behaviors
    }
    
    GEOGRAPHIC-FEATURES {
        float tree_cover
        float elevation
        float nighttime_lights
    }
```

Sources: [README.md:62]()

## Data Sources

The CONUS27 dataset aggregates information from multiple publicly available sources:

### Health Variables
- **CDC PLACES 2022**: Provides community-level health indicator data at county and ZIP code levels
  - Source: [CDC PLACES 2022](https://data.cdc.gov/500-Cities-Places/PLACES-ZCTA-Data-GIS-Friendly-Format-2022-release/c76y-7pzg/about_data)

### Geographic Features
- **TIGER/2010/ZCTA5 and TIGER/2016/Counties**: Geographic boundary files for ZIP Code Tabulation Areas and counties
- **ESA/WorldCover/v100**: Tree cover data
- **NOAA/VIIRS/DNB/ANNUAL_V22**: Nighttime lights imagery
- **USGS/SRTMGL1_003**: Elevation data

All geographic feature data is accessed through Google Earth Engine APIs.

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["CDC PLACES 2022"]
        B["Google Earth Engine Data"]
    end
    
    B --> B1["TIGER Geographic Boundaries"]
    B --> B2["ESA WorldCover (Tree Cover)"]
    B --> B3["NOAA VIIRS (Night Lights)"]
    B --> B4["USGS SRTM (Elevation)"]
    
    A --> C["CONUS27 Dataset"]
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    
    C --> D["Benchmark Applications"]
```

Sources: [README.md:69-78]()

## Integration with PDFM Embeddings

The CONUS27 dataset is designed to work seamlessly with PDFM Embeddings across multiple geospatial prediction tasks. The integration follows this general workflow:

```mermaid
flowchart LR
    A["CONUS27 Dataset"] --> B["Ground Truth Data"]
    C["PDFM Embeddings"] --> D["Feature Vectors"]
    
    B --> E["Training Process"]
    D --> E
    
    E --> F["Model"]
    
    F --> G["Geospatial Tasks"]
    
    G --> G1["Interpolation"]
    G --> G2["Superresolution"]
    G --> G3["Extrapolation"]
    
    subgraph "Demo Applications"
        H1["Nowcasting Demo"]
        H2["Superresolution Demo"]
        H3["Earth Engine Integration"]
    end
    
    G1 --> H1
    G2 --> H2
    G3 --> H1
    G3 --> H3
```

### Usage in Benchmark Applications

The CONUS27 dataset serves as ground truth data for several demonstration notebooks:

1. **Nowcasting** - Using the dataset for predicting current outcomes using partial data
   - Implements both interpolation and extrapolation techniques

2. **Superresolution and Imputation** - Using county-level data to predict at ZIP code level
   - Demonstrates the ability to enhance spatial resolution

3. **Earth Engine Integration** - Predicting geospatial features like nighttime lights
   - Showcases extrapolation capabilities with environmental data

Sources: [README.md:52-56]()

## Accessing the Dataset

The CONUS27 dataset is available alongside PDFM Embeddings after completing the access request process. To obtain the dataset:

1. Complete the [intake form](https://docs.google.com/forms/d/e/1FAIpQLSeZLIqTCIx1-OiBzUnqXZpu_k5M223ZvMmqwQhMZ_0TkaWhEQ/viewform?usp=dialog) referenced in the documentation
2. After approval, download the benchmark files including `conus27.csv`
3. The dataset is provided under the terms specified in the license section of the repository

Sources: [README.md:34]()

## Technical Usage Example

When working with the CONUS27 dataset for benchmark tasks, the typical workflow involves:

1. Loading the dataset alongside PDFM Embeddings
2. Joining the dataset with embeddings based on geographic identifiers
3. Splitting data appropriately for the intended task:
   - For interpolation: Random masking of regions
   - For superresolution: Using county data to predict ZIP-level outcomes
   - For extrapolation: Masking entire geographic regions

The demonstration notebooks in the repository provide practical examples of these workflows.

```mermaid
flowchart TD
    A["Load CONUS27 Dataset"] --> B["Load PDFM Embeddings"]
    B --> C["Join Data by Geographic ID"]
    C --> D["Task-Specific Data Split"]
    
    D --> D1["Interpolation Split"]
    D --> D2["Superresolution Split"]
    D --> D3["Extrapolation Split"]
    
    D1 --> E1["Random Masking"]
    D2 --> E2["County-to-ZIP Transformation"]
    D3 --> E3["Regional Masking"]
    
    E1 --> F["Model Training"]
    E2 --> F
    E3 --> F
    
    F --> G["Evaluation"]
    G --> H["Performance Metrics"]
```

Sources: [README.md:52-56]()

---

# Page: County Unemployment Dataset

# County Unemployment Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/benchmarks/county_unemployment.csv](data/benchmarks/county_unemployment.csv)

</details>



This document provides a detailed technical description of the county-level unemployment dataset used as a benchmark in the Population Dynamics Foundation Model (PDFM) Embeddings system. This dataset is specifically designed for temporal forecasting applications and serves as ground truth data for evaluating model performance. For information about other benchmark datasets, see [Benchmark Datasets](#4) or specific datasets like [CONUS27 Dataset](#4.1) and [ZCTA Poverty Dataset](#4.3).

## 1. Dataset Overview

The County Unemployment Dataset (`county_unemployment.csv`) contains monthly unemployment rates for counties across the contiguous United States from 1990 to 2024. This long-term temporal coverage makes it particularly valuable for evaluating time-series forecasting models and tracking employment trends over extended periods.

```mermaid
flowchart LR
    A["county_unemployment.csv"] --> B["Data Properties"]
    
    subgraph "Data Properties"
        B1["Temporal: 1990-2024"]
        B2["Spatial: County-level"]
        B3["Frequency: Monthly"]
        B4["Variable: Unemployment Rate"]
    end
    
    A --> C["Primary Applications"]
    
    subgraph "Primary Applications"
        C1["Nowcasting"]
        C2["Temporal Forecasting"]
        C3["TimesFM Integration"]
    end
```

Sources: [README.md:64-65]()

## 2. Data Structure and Format

The dataset is provided as a CSV file with a structured format that includes geographic identifiers, temporal information, and unemployment metrics.

### 2.1 File Format

| Field | Description | Data Type | Example |
|-------|-------------|-----------|---------|
| county_fips | FIPS code uniquely identifying each US county | String | "06037" |
| county_name | Full name of the county | String | "Los Angeles County" |
| state | State abbreviation | String | "CA" |
| year | Year of observation | Integer | 2020 |
| month | Month of observation | Integer | 3 |
| unemployment_rate | Percentage of workforce unemployed | Float | 4.5 |

### 2.2 Dataset Coverage Characteristics

- **Geographic Coverage**: All counties in the contiguous United States
- **Temporal Range**: January 1990 through the most recent available month in 2024
- **Granularity**: Monthly observations
- **Missing Values**: Some counties may have missing values for certain time periods
- **File Size**: Approximately 5.3 million data points (3,000+ counties × 12 months × 34+ years)

```mermaid
flowchart TD
    A["county_unemployment.csv"] --> B["Data Integration Flow"]
    
    B --> C["Time Series Preprocessing"]
    C --> D["Data Splitting"]
    
    subgraph "Data Splitting"
        D1["Training Data\n(Historical)"]
        D2["Validation Data\n(Intermediate)"]
        D3["Test Data\n(Recent)"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    
    D1 --> E["Model Training"]
    D2 --> F["Hyperparameter Tuning"]
    D3 --> G["Performance Evaluation"]
    
    E --> H["PDFM+TimesFM\nForecasting Model"]
    F --> H
    H --> G
```

Sources: [README.md:63-65]()

## 3. Data Source and Preprocessing

The unemployment dataset is derived from the Bureau of Labor Statistics (BLS) and accessed through the Data Commons API. This ensures consistency, reliability, and standard definitions of unemployment metrics across different geographic regions.

### 3.1 Original Data Source

- **Primary Source**: Bureau of Labor Statistics (bls.gov)
- **Acquisition Method**: Data Commons API
- **Definition**: The unemployment rate represents the number of unemployed people as a percentage of the labor force (the labor force is the sum of the employed and unemployed)

### 3.2 Data Processing Pipeline

1. Raw data extraction from BLS via Data Commons
2. Standardization of county FIPS codes
3. Temporal alignment and normalization
4. Missing value handling (if applicable)
5. Format conversion to CSV for benchmark usage

Sources: [README.md:69-72]()

## 4. Integration with PDFM Embeddings

The County Unemployment Dataset serves as a key benchmark for evaluating the predictive capabilities of PDFM Embeddings, particularly for temporal forecasting applications.

```mermaid
flowchart LR
    A["PDFM County\nEmbeddings"] --> B["Forecasting Applications"]
    C["county_unemployment.csv"] --> B
    
    subgraph "Forecasting Applications"
        B1["Nowcasting Demo"]
        B2["TimesFM Forecasting"]
    end
    
    B --> B1
    B --> B2
    
    B1 --> D["Current Period\nPrediction"]
    B2 --> E["Future Period\nPrediction"]
    
    subgraph "Model Evaluation"
        F["Training Error"]
        G["Validation Error"]
        H["Test Error"]
    end
    
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> H
```

Sources: [README.md:53-56]()

## 5. Usage in Demonstration Notebooks

The County Unemployment Dataset is primarily utilized in two demonstration notebooks within the PDFM Embeddings ecosystem:

### 5.1 Nowcasting Demonstration

The dataset serves as ground truth for the nowcasting notebook, which demonstrates how to use PDFM Embeddings to predict current-period unemployment rates for counties with missing or delayed data.

**Notebook**: `pdfm_nowcasting.ipynb`

Key features of this demonstration:
- Training on historical unemployment data
- Using PDFM Embeddings to enhance prediction accuracy
- Predicting current-period unemployment for counties with missing data
- Evaluating performance against actual observed values

### 5.2 Forecasting with TimesFM

The dataset is also used in the TimesFM forecasting demonstration, which illustrates how PDFM Embeddings can be combined with temporal forecasting models to predict future unemployment rates.

**Notebook**: `pdfm_timesfm_forecasting_final.ipynb`

Key features of this demonstration:
- Integration of TimesFM (a Univariate Forecasting Model) with PDFM Embeddings
- Spatiotemporal forecasting of unemployment rates
- Using embeddings to adjust for errors in the forecasts
- Comparing performance with and without PDFM Embeddings

Sources: [README.md:53-56]()

## 6. Technical Considerations and Limitations

When working with the County Unemployment Dataset, consider the following technical aspects:

1. **Temporal Alignment**: Ensure proper alignment between the unemployment data timestamps and PDFM Embeddings (which may have different temporal coverage)

2. **Geographic Matching**: Use FIPS codes to properly match county unemployment data with the corresponding county embeddings

3. **Seasonality**: The dataset contains seasonal patterns that may need to be addressed in modeling approaches

4. **Structural Changes**: Economic recessions, policy changes, and other structural shifts can affect unemployment patterns over the 30+ year span

5. **Missing Data**: Some counties, particularly those with small populations, may have incomplete data for certain time periods

Sources: [README.md:63-65]()

## 7. Example Application Workflow

Below is a typical workflow for using the County Unemployment Dataset with PDFM Embeddings:

```mermaid
flowchart TD
    A["Load county_unemployment.csv"] --> B["Preprocess Data"]
    C["Load PDFM County Embeddings"] --> D["Merge Datasets"]
    B --> D
    
    D --> E["Split Data"]
    E --> F["Train Model"]
    F --> G["Evaluate Performance"]
    G --> H["Generate Predictions"]
    
    subgraph "Model Types"
        I["Simple: Linear Regression"]
        J["Medium: GBDT"]
        K["Advanced: Neural Network"]
        L["Specialized: TimesFM Integration"]
    end
    
    F --> I
    F --> J
    F --> K
    F --> L
    
    subgraph "Prediction Tasks"
        M["Nowcasting\nCurrent Period"]
        N["Short-term Forecasting\n1-3 Months"]
        O["Long-term Forecasting\n4-12 Months"]
    end
    
    H --> M
    H --> N
    H --> O
```

Sources: [README.md:37-48](), [README.md:53-56]()

## 8. Summary

The County Unemployment Dataset is a comprehensive benchmark resource that spans over three decades of monthly unemployment data across all U.S. counties. It serves as an essential ground truth dataset for evaluating the temporal forecasting capabilities of PDFM Embeddings, particularly in nowcasting and forecasting applications. The dataset's long temporal range, consistent geographic coverage, and standardized metrics make it particularly valuable for understanding how PDFM Embeddings can enhance predictions of socioeconomic indicators over time.

Sources: [README.md:63-65](), [README.md:53-56]()

---

# Page: ZCTA Poverty Dataset

# ZCTA Poverty Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/benchmarks/zcta_poverty.csv](data/benchmarks/zcta_poverty.csv)

</details>



## Purpose and Scope

This document provides a technical description of the ZCTA Poverty Dataset (`zcta_poverty.csv`), a benchmark dataset included in the Population Dynamics Foundation Model (PDFM) Embeddings repository. This dataset contains annual poverty estimates at the ZIP Code Tabulation Area (ZCTA) level from 2011 to 2022 and is primarily used for superresolution tasks and socioeconomic forecasting. For information about other benchmark datasets in the repository, see [CONUS27 Dataset](#4.1) and [County Unemployment Dataset](#4.2).

Sources: [README.md:64-65]()

## Dataset Overview

The ZCTA Poverty Dataset provides poverty estimates at the ZIP Code Tabulation Area level, offering a higher spatial resolution compared to county-level data. This dataset serves as ground truth for evaluating PDFM Embeddings performance in tasks that involve fine-grained socioeconomic prediction and forecasting.

```mermaid
flowchart TD
    A["zcta_poverty.csv"]
    B["Dataset Characteristics"]
    C["Primary Applications"]
    
    A --> B
    A --> C
    
    subgraph "Dataset Characteristics"
        B1["Temporal Range: 2011-2022"]
        B2["Spatial Resolution: ZCTA level"]
        B3["Variable: Poverty estimates"]
        B4["Coverage: Contiguous United States"]
    end
    
    subgraph "Primary Applications"
        C1["Superresolution Tasks"]
        C2["Socioeconomic Forecasting"]
        C3["Spatial Pattern Analysis"]
        C4["Model Evaluation"]
    end
```

Sources: [README.md:64-65](), [README.md:72]()

## Data Structure and Content

The ZCTA Poverty Dataset contains annual poverty estimates organized by ZIP Code Tabulation Areas. These estimates track the percentage of the population living below the poverty line for each ZCTA across multiple years, enabling temporal analysis of socioeconomic trends at a fine spatial scale.

```mermaid
flowchart LR
    A["zcta_poverty.csv"] --> B["Data Structure"]
    
    subgraph "Data Structure"
        B1["ZCTA Identifier"]
        B2["Geographic Metadata"]
        B3["Annual Poverty Estimates"]
        B4["Temporal Indicators"]
    end
    
    B1 --> C1["5-digit ZCTA codes"]
    B2 --> C2["Location information"]
    B3 --> C3["Poverty percentages"]
    B4 --> C4["Years (2011-2022)"]
```

Sources: [README.md:64-65]()

## Data Source and Acquisition

The ZCTA Poverty Dataset is compiled from publicly available data provided by the U.S. Census Bureau, specifically from the American Community Survey (ACS). The data is accessed via the Data Commons API, which aggregates and standardizes public datasets for easier consumption.

```mermaid
flowchart TD
    A["Raw Data Sources"] --> B["Data Collection"]
    B --> C["Data Processing"]
    C --> D["zcta_poverty.csv"]
    
    subgraph "Raw Data Sources"
        A1["U.S. Census Bureau"]
        A2["American Community Survey (ACS)"]
    end
    
    subgraph "Data Collection"
        B1["Data Commons API"]
    end
    
    subgraph "Data Processing"
        C1["Standardization"]
        C2["Temporal Alignment"]
        C3["Spatial Joining"]
    end
```

Sources: [README.md:67-72]()

## Integration with PDFM Embeddings

The ZCTA Poverty Dataset serves as an important benchmark for evaluating PDFM Embeddings performance in spatial superresolution tasks. It provides ground truth data at the ZIP code level that can be used to train models on county-level data and predict outcomes at the finer ZCTA level.

```mermaid
flowchart LR
    A["PDFM Embeddings"] --> B["Model Training"]
    C["zcta_poverty.csv"] --> B
    B --> D["Superresolution Tasks"]
    
    subgraph "Model Training"
        B1["County-level Training"]
        B2["ZCTA-level Prediction"]
    end
    
    subgraph "Superresolution Tasks"
        D1["County → ZCTA Prediction"]
        D2["Spatial Pattern Discovery"]
        D3["Socioeconomic Analysis"]
    end
    
    B --> E["Model Evaluation"]
    
    subgraph "Model Evaluation"
        E1["Accuracy Metrics"]
        E2["Spatial Error Analysis"]
        E3["Performance Benchmarking"]
    end
```

Sources: [README.md:52-56]()

## Application in Demonstration Notebooks

The ZCTA Poverty Dataset is primarily used in the Superresolution and Imputation demonstration notebook. This notebook showcases how PDFM Embeddings can be used to train models at the county level on a target variable and then predict at the ZIP code level, effectively demonstrating spatial superresolution capabilities.

```mermaid
flowchart TD
    A["zcta_poverty.csv"] --> B["Superresolution Demo Notebook"]
    C["PDFM Embeddings"] --> B
    
    B --> D["Demonstration Tasks"]
    
    subgraph "Demonstration Tasks"
        D1["Train on County-level Data"]
        D2["Predict at ZCTA level"]
        D3["Imputation (20% → 80%)"]
        D4["Performance Evaluation"]
    end
    
    D --> E["Applications"]
    
    subgraph "Applications"
        E1["Socioeconomic Analysis"]
        E2["Policy Planning"]
        E3["Resource Allocation"]
        E4["Demographic Studies"]
    end
```

Sources: [README.md:54-55]()

## Data Preparation for Custom Analysis

To use the ZCTA Poverty Dataset with PDFM Embeddings for your own analysis, follow these steps:

1. Access the dataset through the repository after completing the intake form
2. Align the ZCTA identifiers with the corresponding PDFM ZIP code embeddings
3. Determine the temporal range of interest (within 2011-2022)
4. Prepare training and evaluation splits based on your specific task requirements
5. For superresolution tasks, align with county-level embeddings and county-to-ZCTA mapping

```mermaid
flowchart TD
    A["Access ZCTA Poverty Dataset"] --> B["Data Preparation"]
    C["Access PDFM Embeddings"] --> B
    
    B --> D["Model Development"]
    D --> E["Evaluation"]
    
    subgraph "Data Preparation"
        B1["Temporal Alignment"]
        B2["Spatial Alignment"]
        B3["Feature Engineering"]
        B4["Train/Test Split"]
    end
    
    subgraph "Model Development"
        D1["Select Model Architecture"]
        D2["Integrate PDFM Embeddings"]
        D3["Hyperparameter Tuning"]
        D4["Training Execution"]
    end
    
    subgraph "Evaluation"
        E1["Accuracy Metrics"]
        E2["Spatial Error Analysis"]
        E3["Temporal Stability"]
        E4["Benchmark Comparison"]
    end
```

Sources: [README.md:38-47]()

## Relationship to Other Benchmark Datasets

The ZCTA Poverty Dataset complements other benchmark datasets in the repository, providing fine-grained socioeconomic data at the ZIP code level. While the County Unemployment Dataset offers temporal depth (1990-2024) at the county level, and CONUS27 provides diverse health indicators, the ZCTA Poverty Dataset uniquely enables evaluation of spatial superresolution capabilities.

| Dataset | Spatial Resolution | Temporal Range | Primary Variables | Main Applications |
|---------|-------------------|---------------|-------------------|-------------------|
| ZCTA Poverty | ZIP Code (ZCTA) | 2011-2022 | Poverty estimates | Superresolution, Socioeconomic analysis |
| County Unemployment | County | 1990-2024 | Unemployment rates | Forecasting, Temporal analysis |
| CONUS27 | County and Place | Point-in-time | Health indicators, Geographic features | Interpolation, Extrapolation |

Sources: [README.md:60-65]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides guidelines and instructions for contributing to the Population Dynamics Foundation Model (PDFM) Embeddings project. It outlines the requirements, process, and best practices for making successful contributions to the codebase.

## Contribution Requirements

Before contributing to the PDFM project, there are several key requirements you need to be aware of:

### Contributor License Agreement

All contributions to the PDFM project must be accompanied by a Contributor License Agreement (CLA). This legal document establishes that you are entitled to contribute the code/documentation to the project and are willing to have it used in distributions and derivative works.

Key points about the CLA:
- You must sign the CLA at https://cla.developers.google.com/
- If you've already submitted a CLA for another Google project, you likely don't need to sign it again
- The CLA gives permission to use and redistribute your contributions as part of the project

Sources: [CONTRIBUTING.md:6-16]()

### Code Reviews

All submissions to the PDFM project, including those from project members, require review. The project uses GitHub pull requests for this purpose.

Sources: [CONTRIBUTING.md:18-23]()

### Community Guidelines

This project follows Google's Open Source Community Guidelines. All contributors are expected to adhere to these guidelines when participating in the project.

Sources: [CONTRIBUTING.md:25-28]()

## Contribution Process

The following diagram illustrates the standard contribution workflow for the PDFM project:

### Contribution Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Submit Pull Request"]
    D --> E["Code Review"]
    E --> F{"Approved?"}
    F -->|"Yes"| G["Merge to main"]
    F -->|"No"| H["Address Feedback"]
    H --> E
    Z["Sign CLA"] --> D
```

Sources: [CONTRIBUTING.md:1-28]()

## Types of Contributions

The PDFM project welcomes several types of contributions that map to specific components of the codebase:

```mermaid
flowchart TD
    C1["Notebook Contributions"] --> N["Demo Notebooks"]
    C2["Benchmark Data Contributions"] --> D["Benchmark Datasets"]
    C3["Documentation Improvements"] --> DC["Documentation Files"]
    C4["Bug Fixes"] --> E["Core PDFM Code"]
    
    N --> N1["pdfm_nowcasting.ipynb"]
    N --> N2["pdfm_superresolution_and_imputation.ipynb"]
    N --> N3["pdfm_timesfm_forecasting_final.ipynb"]
    N --> N4["pdfm_earth_engine.ipynb"]
    
    D --> D1["conus27.csv"]
    D --> D2["county_unemployment.csv"]
    D --> D3["zcta_poverty.csv"]
```

### Demo Notebook Contributions

The repository contains several demonstration notebooks that showcase different applications of PDFM Embeddings:

| Notebook Filename | Purpose |
|-------------------|---------|
| `pdfm_nowcasting.ipynb` | Demonstrates county-level prediction using PDFM Embeddings |
| `pdfm_superresolution_and_imputation.ipynb` | Shows how to enhance spatial resolution from county to ZIP level |
| `pdfm_timesfm_forecasting_final.ipynb` | Illustrates temporal prediction with PDFM Embeddings |
| `pdfm_earth_engine.ipynb` | Showcases integration with Google Earth Engine for geospatial analysis |

Contributions that improve these notebooks or create new demonstrations are welcome.

### Benchmark Dataset Contributions

The repository includes benchmark datasets used for evaluation:

| Dataset Filename | Purpose |
|------------------|---------|
| `conus27.csv` | Used for interpolation, superresolution, and extrapolation tasks |
| `county_unemployment.csv` | County-level unemployment data from 1990-2024 |
| `zcta_poverty.csv` | ZIP Code Tabulation Area poverty estimates from 2011-2022 |

Contributions that enhance existing benchmark datasets or add new ones are valuable.

### Documentation Improvements

Documentation is essential for the project's usability. Contributions that:
- Improve clarity or coverage of existing documentation
- Fix errors or outdated information
- Add tutorials or usage examples

are highly appreciated.

### Bug Fixes

Bug fixes for any part of the codebase are valuable contributions. When submitting a bug fix, please include:
- A clear description of the bug
- Steps to reproduce the issue
- Your solution approach

## Contribution Best Practices

To ensure your contributions are accepted smoothly:

1. **Test thoroughly**: Verify your changes work as expected
2. **Follow existing coding styles**: Maintain consistency with the codebase
3. **Document your changes**: Update or add documentation as needed
4. **Keep changes focused**: Address one issue per pull request
5. **Provide context**: Explain the rationale behind your changes
6. **Be responsive**: Address review feedback promptly

## License Information

The PDFM project is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same license.

```mermaid
flowchart TD
    A["Contribution"] --> B["CLA Signature"]
    B --> C["Apache License 2.0"]
    C --> D["Terms for Distribution"]
    C --> E["Terms for Modification"]
    C --> F["Attribution Requirements"]
    
    subgraph "Key License Provisions"
        D
        E
        F
        G["Patent Grant"]
        H["Redistribution Requirements"]
    end
```

Sources: [LICENSE:1-201]()

## Getting Help

If you have questions about contributing that aren't covered in this guide:

1. Check existing GitHub issues to see if your question has been addressed
2. Open a new issue with the "question" label
3. Be specific about what you're trying to contribute and where you need guidance

By following these guidelines, you can help improve the PDFM project for everyone in the research and practitioner community.