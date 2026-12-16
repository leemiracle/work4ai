<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 6 Module 5: Monitoring · fetched 2026-11-19 -->

# Module 5: Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05-monitoring/README.md](05-monitoring/README.md)
- [05-monitoring/images/thumbnail-5-01.jpg](05-monitoring/images/thumbnail-5-01.jpg)
- [05-monitoring/images/thumbnail-5-02.jpg](05-monitoring/images/thumbnail-5-02.jpg)
- [05-monitoring/images/thumbnail-5-03.jpg](05-monitoring/images/thumbnail-5-03.jpg)
- [05-monitoring/images/thumbnail-5-04.jpg](05-monitoring/images/thumbnail-5-04.jpg)
- [05-monitoring/images/thumbnail-5-05.jpg](05-monitoring/images/thumbnail-5-05.jpg)
- [05-monitoring/images/thumbnail-5-06.jpg](05-monitoring/images/thumbnail-5-06.jpg)
- [05-monitoring/images/thumbnail-5-07.jpg](05-monitoring/images/thumbnail-5-07.jpg)
- [05-monitoring/images/thumbnail-5-08.jpg](05-monitoring/images/thumbnail-5-08.jpg)
- [05-monitoring/meta.json](05-monitoring/meta.json)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/03-orchestration/homework.md](cohorts/2024/03-orchestration/homework.md)
- [cohorts/2024/05-monitoring/homework.md](cohorts/2024/05-monitoring/homework.md)

</details>



This module covers the implementation of a comprehensive monitoring system for machine learning models, focusing on batch prediction workflows. We explore techniques to track model performance, detect data drift, and monitor data quality over time using a combination of open-source tools.

## 1. Introduction to ML Monitoring

Machine learning monitoring is essential for maintaining the reliability of models in production. Unlike traditional software, ML models can degrade silently as input data distributions change over time. Effective monitoring helps detect:

- **Data drift**: Changes in the statistical properties of input features
- **Concept drift**: Changes in the relationship between inputs and target variable
- **Data quality issues**: Missing values, outliers, or schema changes
- **Performance degradation**: Declining model accuracy metrics

In this module, we implement a batch monitoring solution using:

- **Evidently**: An open-source Python library for ML model monitoring and evaluation
- **PostgreSQL**: Database for storing monitoring metrics
- **Grafana**: Visualization tool for creating monitoring dashboards

```mermaid
flowchart TD
    subgraph "Batch Monitoring System"
        A["ML Model"] --> B["Batch Predictions"]
        B --> C["Evidently Metrics"]
        C --> D["PostgreSQL Database"]
        D --> E["Grafana Dashboard"]
        F["Reference Data"] --> C
        G["Current Data Batch"] --> C
    end
```

Sources: [05-monitoring/README.md:3-10]()

## 2. Monitoring System Architecture

The monitoring system architecture consists of several components working together to track model performance over time.

```mermaid
flowchart TD
    subgraph "Data Flow"
        A["Reference Dataset"] --> |"used as baseline"| B["Evidently"]
        C["Current Batch"] --> |"compared against reference"| B
        B --> |"calculates metrics"| D["Metrics"]
        D --> |"stored in"| E["PostgreSQL"]
        E --> |"visualized by"| F["Grafana Dashboard"]
    end
    
    subgraph "Components"
        G["python scripts"] --> |"executes"| B
        H["docker-compose"] --> |"runs"| E
        H --> |"runs"| F
    end
```

Key components:

1. **Evidently**: Calculates metrics to detect data drift and monitor model performance
2. **PostgreSQL**: Stores time-series metrics data
3. **Grafana**: Provides visualizations and dashboards for monitoring
4. **Python scripts**: Orchestrate the monitoring process

Sources: [05-monitoring/README.md:92-121]()

## 3. Environment Setup

### 3.1 Prerequisites

Before setting up the monitoring environment, you need:
- Docker and Docker Compose
- Python virtual environment with required packages

### 3.2 Docker Compose Configuration

The monitoring system uses Docker Compose to run the required services:

```mermaid
flowchart LR
    A["docker-compose.yml"] --> B["db (PostgreSQL)"]
    A --> C["adminer"]
    A --> D["grafana"]
    
    B --> |"stores metrics"| E["metrics data"]
    C --> |"manages"| B
    D --> |"queries"| B
```

The `docker-compose.yml` file defines three services:
- `db`: PostgreSQL database for storing metrics
- `adminer`: Web-based database management tool
- `grafana`: Visualization platform for metrics

To start the monitoring infrastructure:

```bash
docker-compose up
```

### 3.3 Python Environment

Create a Python virtual environment and install the required packages:

```bash
python -m venv venv
source ./venv/bin/activate  # On Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

Sources: [05-monitoring/README.md:94-115](), [05-monitoring/meta.json:1-47]()

## 4. Reference Dataset and Model Preparation

Before monitoring a model, you need to:
1. Train a baseline model
2. Create a reference dataset for comparison

### 4.1 Baseline Model

The notebook `baseline_model_nyc_taxi_data.ipynb` prepares the baseline model using NYC Taxi trip data:

```mermaid
flowchart TD
    A["NYC Taxi Dataset"] --> B["Data Preprocessing"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> E["Baseline Model"]
    B --> F["Reference Dataset"]
    F --> |"saved for comparison"| G["monitoring reference"]
    E --> |"saved for predictions"| H["prediction model"]
```

The baseline model:
- Uses NYC Yellow Taxi data
- Predicts trip duration
- Is trained using linear regression
- Serves as the model to be monitored

### 4.2 Reference Dataset

The reference dataset:
- Contains data with the same structure as production data
- Serves as a baseline for comparison to detect drift
- Is created from a subset of the training data
- Contains both feature values and target values

Sources: [05-monitoring/README.md:106](), [05-monitoring/meta.json:17-21]()

## 5. Evidently Metrics Calculation

Evidently is used to calculate various monitoring metrics by comparing current data with the reference dataset.

### 5.1 Types of Metrics

```mermaid
flowchart TD
    A["Evidently Metrics"] --> B["Data Drift"]
    A --> C["Model Performance"]
    A --> D["Data Quality"]
    
    B --> B1["Statistical Tests"]
    B --> B2["Distribution Metrics"]
    
    C --> C1["RMSE"]
    C --> C2["MAE"]
    
    D --> D1["Missing Values"]
    D --> D2["Type Consistency"]
```

Evidently provides several metric categories:
- **Data Drift**: Detects changes in feature distributions using statistical tests
- **Model Performance**: Monitors prediction quality (RMSE, MAE, etc.)
- **Data Quality**: Checks for issues like missing values or type inconsistencies

### 5.2 Implementation

The metrics calculation is implemented in `evidently_metrics_calculation.py`. This script:
1. Loads the reference dataset
2. For each batch of current data:
   - Calculates metrics using Evidently
   - Stores the metrics in PostgreSQL

The script simulates batch monitoring by processing one batch every 10 seconds, calculating metrics, and inserting them into the database.

Sources: [05-monitoring/README.md:123-130](), [05-monitoring/meta.json:22-26]()

## 6. PostgreSQL for Metrics Storage

PostgreSQL serves as the time-series database for storing monitoring metrics.

### 6.1 Database Structure

The database stores:
- Timestamps for each measurement
- Metric values calculated by Evidently
- Additional metadata about the batches

### 6.2 Data Insertion

Metrics are inserted into PostgreSQL using SQL queries in the `evidently_metrics_calculation.py` script. The script:

1. Establishes a connection to the database
2. Formats the metrics as JSON
3. Executes INSERT statements to store the metrics

The database is accessible via:
- Direct SQL queries
- Adminer (web interface) at `localhost:8080`
- Grafana dashboards

Sources: [05-monitoring/README.md:118-119](), [05-monitoring/meta.json:27-31]()

## 7. Grafana Dashboards

Grafana provides visualization capabilities for the metrics stored in PostgreSQL.

### 7.1 Dashboard Setup

```mermaid
flowchart TD
    A["PostgreSQL"] --> |"datasource"| B["Grafana"]
    B --> C["New Dashboard"]
    C --> D["Data Drift Panels"]
    C --> E["Performance Metrics Panels"]
    C --> F["Data Quality Panels"]
```

To access the Grafana dashboard:
1. Open a browser and navigate to `localhost:3000`
2. Log in with default username and password (`admin`)
3. Navigate to "General/Home" menu and click on "Home"
4. Select "New Dashboard" in the "General" folder

### 7.2 Dashboard Panels

The Grafana dashboard includes several panels:
- **Time Series**: Shows how metrics change over time
- **Gauge Panels**: Indicate current metric values against thresholds
- **Tables**: Display detailed metric information

### 7.3 Saving Dashboards

Grafana dashboards can be saved for future use:
1. Click on the "Save dashboard" button
2. Provide a name for the dashboard
3. Export as JSON for version control

Sources: [05-monitoring/README.md:132-140](), [05-monitoring/meta.json:37-41]()

## 8. Advanced Monitoring Techniques

### 8.1 Dummy Monitoring

The dummy monitoring implementation provides a simplified workflow to understand the monitoring system:
1. Generate synthetic predictions
2. Calculate basic metrics
3. Visualize in Grafana

This simplified approach helps understand the core concepts before implementing more complex monitoring.

### 8.2 Data Quality Monitoring

Data quality monitoring focuses on detecting issues in the input data:

```mermaid
flowchart TD
    A["Data Quality Monitoring"] --> B["Missing Values Detection"]
    A --> C["Outlier Detection"]
    A --> D["Schema Change Detection"]
    A --> E["Type Consistency Checks"]
    
    B --> F["PostgreSQL"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Grafana Alerts"]
```

Data quality metrics help detect:
- Missing values in critical columns
- Outliers that could affect model performance
- Changes in data schema or column types
- Inconsistencies in feature values

### 8.3 Debugging with Test Suites and Reports

Evidently provides two powerful debugging tools:

1. **Test Suites**:
   - Define expected behavior and thresholds
   - Run tests on current data
   - Get pass/fail results for different conditions

2. **Reports**:
   - Generate comprehensive visual reports
   - Analyze distributions and correlations
   - Export as HTML for sharing

The notebook `debugging_nyc_taxi_data.ipynb` demonstrates how to use these tools for in-depth analysis of monitoring issues.

Sources: [05-monitoring/README.md:141-143](), [05-monitoring/meta.json:31-46]()

## 9. Complete Monitoring Workflow

The full monitoring workflow combines all components into a comprehensive system:

```mermaid
sequenceDiagram
    participant A as Reference Data
    participant B as New Data Batch
    participant C as Evidently
    participant D as PostgreSQL
    participant E as Grafana
    
    Note over A,B: Preparation Phase
    A->>C: Load reference dataset
    
    loop For each batch
        B->>C: Process new data batch
        C->>C: Calculate metrics
        C->>D: Store metrics
        D->>E: Query for visualization
        E->>E: Update dashboard
    end
    
    Note over C,E: Debugging Phase
    C->>C: Generate test suites
    C->>C: Create reports
```

This workflow creates a robust monitoring system that:
1. Detects data drift early
2. Tracks model performance over time
3. Identifies data quality issues
4. Provides visualizations for easy interpretation
5. Enables detailed debugging when issues arise

Sources: [05-monitoring/README.md:92-151](), [05-monitoring/meta.json:1-47]()

## 10. Practical Application

To understand how monitoring works in practice, the module provides a hands-on example:

1. Run `baseline_model_nyc_taxi_data.ipynb` to create the reference dataset and model
2. Start the monitoring infrastructure with `docker-compose up`
3. Run `evidently_metrics_calculation.py` to simulate batch monitoring
4. Access Grafana at `localhost:3000` to view the monitoring dashboard
5. Run `debugging_nyc_taxi_data.ipynb` to explore debugging techniques

This practical workflow demonstrates the complete monitoring lifecycle, from setup to debugging.

Sources: [05-monitoring/README.md:106-143](), [cohorts/2024/05-monitoring/homework.md:1-56]()

## Summary

This module introduces a comprehensive approach to ML monitoring using a combination of open-source tools. The batch monitoring solution implemented here can be adapted to various ML use cases, providing early detection of model degradation and data quality issues.

By combining Evidently, PostgreSQL, and Grafana, we create a robust monitoring system that helps maintain model reliability in production environments, a critical component of the MLOps lifecycle.

---

