<!-- source: DeepWiki mcp.deepwiki.com · repo eugeneyan/applied-ml · page 2 Data Infrastructure · fetched 2026-11-19 -->

# Data Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Data Infrastructure provides the foundational data components necessary for building and maintaining machine learning systems in production. This page outlines the core components of data infrastructure that support the entire ML lifecycle, from raw data collection to model deployment. For specific implementation details of ML techniques and applications, see [Machine Learning Techniques](#3) and [ML Applications](#4). For operational aspects, see [MLOps & Infrastructure](#5).

## Overview

Data infrastructure serves as the backbone for any production ML system, enabling reliable data processing, quality assurance, discovery, and feature management. A robust data infrastructure ensures that high-quality data is available to ML models in a timely and efficient manner.

```mermaid
flowchart TD
    A["Raw Data Sources"] --> B["Data Engineering"]
    B --> C["Data Quality"]
    B --> D["Data Discovery"]
    B --> E["Feature Stores"]
    C --> E
    D --> E
    E --> F["Machine Learning Models"]
    F --> G["Deployment & Monitoring"]
    G -->|"Feedback"| A
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Data Infrastructure Components and Flow**

Sources: [README.md:51-122]()

## Core Components

Data infrastructure consists of four main components that work together to transform raw data into ML-ready features:

### Data Engineering

Data engineering focuses on building scalable systems for collecting, storing, and processing large volumes of data. It includes ETL (Extract, Transform, Load) pipelines, data lakes, and streaming data processing systems.

Key functions:
- Data collection and storage
- Data transformation and processing
- Data pipeline orchestration
- Scalable data access

For detailed resources on data engineering implementations, see [Data Engineering](#2.1).

### Data Quality

Data quality ensures that the data used for machine learning is accurate, complete, and consistent. It involves processes for data validation, monitoring, and remediation.

Key functions:
- Data validation frameworks
- Quality monitoring
- Anomaly detection
- Data lineage tracking

For comprehensive resources on data quality implementations, see [Data Quality](#2.2).

### Data Discovery

Data discovery enables data scientists and engineers to find, understand, and use the organization's data assets. It includes metadata management, data catalogs, and search capabilities.

Key functions:
- Metadata management
- Data catalogs
- Search and exploration
- Data documentation

For detailed information on data discovery systems, see [Data Discovery](#2.3).

### Feature Stores

Feature stores are specialized data systems that store, manage, and serve features for machine learning models. They bridge the gap between data engineering and model training/serving.

Key functions:
- Feature computation and storage
- Feature versioning
- Point-in-time accurate feature retrieval
- Online/offline feature serving

For in-depth resources on feature store implementations, see [Feature Stores](#2.4).

Sources: [README.md:51-122]()

## Architecture Patterns

Different organizations have implemented various patterns for their data infrastructure. Here's a diagram illustrating common architectural patterns:

```mermaid
graph TD
    subgraph "Data Sources"
        S1["User Events"]
        S2["Transactional Data"]
        S3["External Data"]
    end

    subgraph "Data Engineering Layer"
        E1["Batch Processing"]
        E2["Stream Processing"]
        E3["Data Lake"]
        E4["Data Warehouse"]
    end

    subgraph "Data Quality Layer"
        Q1["Data Validation"]
        Q2["Anomaly Detection"]
        Q3["Quality Monitoring"]
    end

    subgraph "Data Discovery Layer"
        D1["Metadata Store"]
        D2["Data Catalog"]
        D3["Search Index"]
    end

    subgraph "Feature Store Layer"
        F1["Feature Registry"]
        F2["Offline Store"]
        F3["Online Store"]
        F4["Feature Service API"]
    end

    subgraph "ML Model Layer"
        M1["Training Pipeline"]
        M2["Inference Service"]
    end

    S1 --> E2
    S2 --> E1
    S3 --> E1
    E1 --> E3
    E2 --> E3
    E3 --> E4
    E4 --> Q1
    E4 --> D1
    E3 --> D1
    Q1 --> Q3
    Q3 --> F1
    D1 --> D2
    D2 --> D3
    D3 --> F1
    E4 --> F2
    F1 --> F2
    F1 --> F3
    F2 --> M1
    F3 --> M2
    F2 --> F3
    F3 --> F4
    F4 --> M2
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Detailed Data Infrastructure Architecture**

Sources: [README.md:61-76](), [README.md:97-122]()

## Real-world Implementations

Many organizations have developed sophisticated data infrastructure systems to support their ML workflows. Here are some notable implementations referenced in the repository:

### Data Engineering Systems

| Company | System | Key Features |
|---------|--------|-------------|
| Airbnb | Zipline | Declarative feature engineering framework |
| Airbnb | Sputnik | Apache Spark framework for data engineering |
| Netflix | Metaflow | Workflow orchestration for data science |
| DoorDash | Fabricator | Declarative feature engineering framework |
| Uber | Real-time Data Infrastructure | Event streaming and processing |
| Stitch Fix | Hamilton | Microframework for dataframe generation |

Sources: [README.md:61-76]()

### Data Quality Systems

| Company | System | Key Features |
|---------|--------|-------------|
| Airbnb | Data Ingestion | Reliable scalable data ingestion |
| Uber | DQM | Monitoring data quality at scale |
| Amazon | Data Quality Verification | Automated large-scale verification |
| Gojek | Hodor | Upstream data quality tool |
| Netflix | Data Quality for Personalization | Accuracy improvement for recommendations |

Sources: [README.md:51-59]()

### Data Discovery Systems

| Company | System | Key Features |
|---------|--------|-------------|
| Twitter | Analytics Discovery | Discovery and consumption of analytics data |
| Airbnb | Data Discovery | Democratizing data access |
| Uber | Databook | Metadata management for big data |
| Netflix | Metacat | Making big data discoverable |
| Lyft | Amundsen | Data discovery and metadata engine |
| LinkedIn | DataHub | Generalized metadata search & discovery |
| Facebook | Nemo | Data discovery at scale |

Sources: [README.md:78-95]()

### Feature Store Systems

| Company | System | Key Features |
|---------|--------|-------------|
| Netflix | Feature Store | Distributed time travel for feature generation |
| Airbnb | Zipline | ML data management platform |
| Gojek/Google | Feast | Open source feature store |
| Uber | Michelangelo Palette | Feature engineering platform |
| Twitter | Feature Store | Architecture for feature storage |
| DoorDash | Feature Store | Scalable ML feature store with Redis |
| LinkedIn | Feature Store | Typed AI features for feed |
| Lyft | Feature Serving | ML feature serving infrastructure |

Sources: [README.md:97-122]()

## Integration Between Components

The relationship between the four main components is critical for an effective ML infrastructure. Here's how they typically integrate:

```mermaid
flowchart LR
    subgraph "Data Engineering"
        DE1["ETL Pipelines"]
        DE2["Data Processing"]
        DE3["Data Storage"]
    end

    subgraph "Data Quality"
        DQ1["Validation Rules"]
        DQ2["Monitoring"]
        DQ3["Alerting"]
    end

    subgraph "Data Discovery"
        DD1["Metadata Management"]
        DD2["Data Catalog"]
        DD3["Search"]
    end

    subgraph "Feature Store"
        FS1["Feature Registry"]
        FS2["Feature Computation"]
        FS3["Feature Serving"]
    end

    DE1 --> DE2
    DE2 --> DE3
    
    DE3 -->|"Validates data"| DQ1
    DQ1 --> DQ2
    DQ2 --> DQ3
    DQ3 -->|"Quality alerts"| DE1
    
    DE3 -->|"Registers metadata"| DD1
    DD1 --> DD2
    DD2 --> DD3
    
    DE3 -->|"Supplies data"| FS2
    DD3 -->|"Discovers features"| FS1
    DQ2 -->|"Validates features"| FS2
    FS1 --> FS2
    FS2 --> FS3
    
    classDef default stroke:#333,stroke-width:1px;
```

**Diagram: Component Integration in Data Infrastructure**

Sources: [README.md:51-122]()

## Key Challenges and Solutions

Data infrastructure for ML introduces several challenges that organizations must address:

### Scale and Performance

ML systems often require processing and storing massive amounts of data while maintaining low-latency access for model training and inference.

**Solutions:**
- Distributed processing frameworks (Spark, Flink)
- Optimization of data storage formats
- Caching layers for frequently accessed features
- Separation of online and offline stores

### Data Consistency

Ensuring consistency between training and serving data is critical to prevent training-serving skew.

**Solutions:**
- Feature stores with point-in-time correctness
- Versioned features
- Reproducible feature transformations
- Data lineage tracking

### Organizational Complexity

As data infrastructure spans multiple teams and systems, coordination becomes essential.

**Solutions:**
- Centralized metadata management
- Self-service data platforms
- Clear ownership and governance policies
- Standardized interfaces between components

Sources: [README.md:61-76](), [README.md:97-122]()

## Best Practices

Based on the resources in the repository, here are some best practices for building effective data infrastructure:

1. **Adopt declarative feature engineering** - Like Airbnb's Zipline and DoorDash's Fabricator, use declarative approaches to define features for consistency and reusability.

2. **Separate storage from compute** - Decouple data storage from processing to allow independent scaling.

3. **Implement comprehensive monitoring** - Monitor data quality at all stages of the pipeline, as demonstrated by Uber's data quality monitoring system.

4. **Invest in data discovery** - Make data and features discoverable through metadata management and search, following examples like Lyft's Amundsen and LinkedIn's DataHub.

5. **Design for both batch and real-time** - Support both batch processing for training and real-time processing for serving, as shown in Uber's real-time data infrastructure.

6. **Automate data protection** - Implement automated data protection mechanisms like those described in Airbnb's approach.

7. **Build for point-in-time correctness** - Ensure features can be retrieved as they were at any point in time to prevent data leakage.

Sources: [README.md:51-122]()

## Conclusion

A robust data infrastructure is fundamental to the success of any ML system in production. By integrating data engineering, data quality, data discovery, and feature stores, organizations can build a foundation that supports the entire ML lifecycle, from data collection to model deployment and monitoring.

Each component plays a vital role in ensuring that high-quality data is available for ML models, and the integration between these components is critical for an effective ML infrastructure. As ML systems continue to evolve, data infrastructure will remain a key factor in their success.

For more detailed information on specific components, see:
- [Data Engineering](#2.1)
- [Data Quality](#2.2)
- [Data Discovery](#2.3)
- [Feature Stores](#2.4)

---

