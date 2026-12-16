<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Anomaly Detection and Data Visualization · fetched 2026-11-17 -->

# Anomaly Detection and Data Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers production-grade tools for detecting anomalies in machine learning systems and visualizing ML data, models, and metrics. These tools are essential for maintaining model quality, debugging production issues, and communicating insights to stakeholders.

For tools related to model performance monitoring and evaluation, see [Evaluation and Monitoring](#2.6.1). For explainability-focused visualization, see [Explainability and Fairness](#2.6.2).

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

## Anomaly Detection Tool Categories

Production ML systems require continuous monitoring for data quality issues, outliers, distribution shifts, and concept drift. The following categories represent specialized tools for different anomaly detection scenarios.

### Data Quality Validation Tools

| Tool | Framework | Primary Use Case | Key Capability |
|------|-----------|------------------|----------------|
| `Deequ` | Apache Spark | Large-scale data validation | Unit tests for data quality metrics |
| `TFDV` | TensorFlow | TF pipeline validation | Schema inference and statistical validation |

**Deequ** provides a declarative API for defining data quality constraints and executing them at scale on Apache Spark. It measures completeness, uniqueness, and custom metrics across petabyte-scale datasets.

**TFDV (TensorFlow Data Validation)** automatically infers schemas from training data and validates production data against those schemas, detecting missing features, type mismatches, and distribution anomalies.

### Statistical Outlier Detection

**PyOD (Python Outlier Detection)** is a comprehensive toolkit providing 40+ algorithms for unsupervised and supervised outlier detection, including:
- Proximity-based methods (KNN, LOF)
- Linear models (PCA, MCD)
- Probabilistic models (ABOD, COPOD)
- Neural network-based detectors (AutoEncoder, VAE)
- Ensemble methods

### Adversarial and Drift Detection

**Alibi Detect** specializes in three critical detection scenarios:

1. **Outlier Detection**: Identifies out-of-distribution samples using methods like Isolation Forest, Mahalanobis Distance, and Variational Autoencoders
2. **Adversarial Detection**: Detects adversarial examples that attempt to fool ML models
3. **Concept Drift Detection**: Monitors distribution shifts in features and predictions using statistical tests (KS test, MMD) and learned drift detectors

### Time Series Anomaly Detection

**Darts** provides a unified API for time series forecasting and anomaly detection, supporting:
- Classical statistical models (ARIMA, Exponential Smoothing)
- Deep learning models (RNN, TCN, Transformer)
- Anomaly scoring based on forecast residuals
- Multiple seasonality handling

**Sources:** [README.md:381-387]()

---

## Anomaly Detection Pipeline Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        TrainingData["Training Data<br/>(Historical)"]
        ProductionData["Production Data<br/>(Live Stream)"]
        ModelPredictions["Model Predictions"]
    end
    
    subgraph "Schema & Quality Validation"
        TFDV["TFDV<br/>Schema Inference<br/>& Validation"]
        Deequ["Deequ<br/>Data Quality<br/>Constraints"]
    end
    
    subgraph "Anomaly Detection Engines"
        PyOD["PyOD<br/>Statistical Outliers<br/>40+ Algorithms"]
        AlibiDetect["Alibi Detect<br/>Drift Detection<br/>Adversarial Examples"]
        Darts["Darts<br/>Time Series<br/>Anomaly Scoring"]
    end
    
    subgraph "Alert & Visualization Layer"
        Alerts["Alert System"]
        VisualizationDashboard["Visualization<br/>Dashboard"]
    end
    
    TrainingData --> TFDV
    ProductionData --> TFDV
    ProductionData --> Deequ
    
    TFDV --> PyOD
    Deequ --> PyOD
    
    ProductionData --> AlibiDetect
    ModelPredictions --> AlibiDetect
    
    ProductionData --> Darts
    
    PyOD --> Alerts
    AlibiDetect --> Alerts
    Darts --> Alerts
    
    PyOD --> VisualizationDashboard
    AlibiDetect --> VisualizationDashboard
    Darts --> VisualizationDashboard
```

**Description:** This diagram illustrates how different anomaly detection tools process various data sources in a production ML pipeline. Schema validation tools (TFDV, Deequ) act as first-line defense, while specialized detectors (PyOD, Alibi Detect, Darts) identify different anomaly types. Results feed both alerting systems and visualization dashboards.

**Sources:** [README.md:381-387]()

---

## Visualization Tool Categories

Production ML systems require diverse visualization capabilities ranging from exploratory data analysis to real-time model monitoring and stakeholder communication.

### Static Plotting Libraries

| Library | Language | Strength | Typical Use Case |
|---------|----------|----------|------------------|
| `matplotlib` | Python | Publication-quality figures | Research papers, reports |
| `seaborn` | Python | Statistical graphics | EDA, correlation analysis |
| `ggplot2` | R | Grammar of graphics | Statistical analysis, academic work |

**matplotlib** is the foundational Python plotting library, providing fine-grained control over every visual element. Most other Python visualization libraries build on matplotlib.

**seaborn** extends matplotlib with high-level statistical plotting functions, automatically handling aesthetics like color palettes and plot styles.

**ggplot2** implements the grammar of graphics paradigm in R, enabling declarative plot construction through layered components.

### Interactive Visualization Frameworks

| Framework | Architecture | Backend | Key Feature |
|-----------|-------------|---------|-------------|
| `Plotly` | Client-side | JavaScript | WebGL acceleration |
| `Bokeh` | Server-side | Python/Tornado | Streaming data support |
| `Apache ECharts` | Client-side | JavaScript/Canvas | Rich chart types (100+) |
| `Perspective` | Client-side | WebAssembly | Streaming pivot tables |

**Plotly** generates interactive JavaScript visualizations from Python, with support for 3D plots, maps, and animations. Its `plotly.graph_objects` API provides programmatic chart construction.

**Bokeh** maintains a Python server that streams data updates to browser-based visualizations, ideal for real-time dashboards.

**Apache ECharts** provides enterprise-grade charting with extensive customization, commonly used in production BI applications.

**Perspective** uses WebAssembly for high-performance streaming pivot visualization, handling millions of rows in the browser.

### ML-Specific Visualization Tools

**TensorBoard** is TensorFlow's native visualization toolkit, tracking:
- Scalar metrics (loss, accuracy) over training steps
- Weight/gradient histograms and distributions  
- Embedding projections (t-SNE, UMAP)
- Computational graph structure
- Image/audio/text samples

**tensorboardX** provides TensorBoard logging for PyTorch and other frameworks through a unified API.

**Netron** visualizes neural network architectures from model files (ONNX, TensorFlow, PyTorch, etc.), displaying layer connectivity, tensor shapes, and operator parameters.

**Transformer Explainer** provides interactive visualizations of Transformer model internals, including attention patterns and token flow.

### Dashboard and Application Frameworks

| Framework | Deployment Model | Primary Language | Reactive Updates |
|-----------|-----------------|------------------|------------------|
| `Streamlit` | Server-side Python | Python | Automatic on code change |
| `Gradio` | Server-side Python | Python | Event-driven |
| `Apache Superset` | Web application | Python/React | SQL-based |
| `Redash` | Web application | Python/React | Query-based |

**Streamlit** converts Python scripts into interactive web applications with minimal boilerplate. Changes to the script automatically trigger UI updates, supporting rapid prototyping.

**Gradio** specializes in ML model demos, providing pre-built UI components for common input types (images, audio, text) and automatic API generation.

**Apache Superset** is an enterprise BI platform with drag-and-drop dashboard creation, SQL Lab for ad-hoc queries, and extensive database connectivity.

**Redash** focuses on data query and visualization, supporting multiple data sources and collaborative query sharing.

### Data Exploration Tools

**ydata-profiling** (formerly pandas-profiling) generates comprehensive HTML reports from dataframes, including:
- Univariate statistics for each column
- Missing value patterns
- Correlation matrices
- Duplicate row detection
- Dataset warnings (high cardinality, skewness)

**Spotlight** enables interactive exploration of computer vision datasets, with clustering, embedding visualization, and side-by-side model comparison for identifying failure modes.

**Kangas** provides DataFrame-like logging with built-in visualization for multimedia data (images, video, audio), enabling complex queries across large-scale datasets.

**Data Formulator** uses AI to iteratively transform data and generate visualizations through natural language interaction.

**Sources:** [README.md:502-523]()

---

## Visualization Tool Stack by Use Case

```mermaid
graph TB
    subgraph "Research & Exploration"
        JupyterNotebook["Jupyter Notebook"]
        matplotlib["matplotlib"]
        seaborn["seaborn"]
        ydataprofiling["ydata-profiling<br/>EDA Reports"]
        
        JupyterNotebook --> matplotlib
        JupyterNotebook --> seaborn
        JupyterNotebook --> ydataprofiling
    end
    
    subgraph "Training Monitoring"
        TrainingScript["Training Script<br/>(PyTorch/TF)"]
        TensorBoard["TensorBoard<br/>Metrics & Graphs"]
        tensorboardX["tensorboardX<br/>Cross-framework"]
        WandB["Weights & Biases<br/>(External)"]
        
        TrainingScript --> TensorBoard
        TrainingScript --> tensorboardX
        TrainingScript --> WandB
    end
    
    subgraph "Model Inspection"
        SavedModel["Saved Model<br/>(.onnx, .pt, .pb)"]
        Netron["Netron<br/>Architecture<br/>Visualization"]
        TransformerExplainer["Transformer Explainer<br/>Attention Patterns"]
        
        SavedModel --> Netron
        SavedModel --> TransformerExplainer
    end
    
    subgraph "Interactive Dashboards"
        ProductionMetrics["Production<br/>Metrics DB"]
        Streamlit["Streamlit App<br/>Python Backend"]
        Plotly["Plotly Dash<br/>Interactive Charts"]
        Bokeh["Bokeh Server<br/>Streaming Data"]
        
        ProductionMetrics --> Streamlit
        ProductionMetrics --> Plotly
        ProductionMetrics --> Bokeh
    end
    
    subgraph "Enterprise BI"
        DataWarehouse["Data Warehouse"]
        Superset["Apache Superset<br/>Dashboards"]
        Redash["Redash<br/>SQL Queries"]
        
        DataWarehouse --> Superset
        DataWarehouse --> Redash
    end
    
    subgraph "Model Demos"
        MLModel["ML Model API"]
        Gradio["Gradio UI<br/>Auto-generated"]
        
        MLModel --> Gradio
    end
```

**Description:** This diagram maps visualization tools to their primary use cases in the ML development lifecycle. Research phases use static plotting in notebooks, training uses TensorBoard-family tools, production monitoring uses dashboard frameworks, and enterprise analytics uses BI platforms.

**Sources:** [README.md:502-523]()

---

## Integration Pattern: Anomaly Detection to Visualization

The following diagram shows how anomaly detection outputs integrate with visualization tools for actionable monitoring.

```mermaid
graph LR
    subgraph "Detection Layer"
        AlibiDrift["Alibi Detect<br/>drift_detector.predict()"]
        PyODModel["PyOD<br/>clf.decision_function()"]
        DeequCheck["Deequ<br/>VerificationSuite.run()"]
    end
    
    subgraph "Data Storage"
        MetricsDB["Time Series DB<br/>(InfluxDB/Prometheus)"]
        AnomalyLog["Anomaly Log<br/>(JSON/Parquet)"]
    end
    
    subgraph "Visualization Frontends"
        StreamlitDash["Streamlit Dashboard<br/>st.line_chart()<br/>st.dataframe()"]
        TensorBoardScalars["TensorBoard<br/>summary.scalar()"]
        PlotlyDash["Plotly Dash<br/>dcc.Graph()"]
        SupersetChart["Superset Chart<br/>SQL Query"]
    end
    
    AlibiDrift --> MetricsDB
    PyODModel --> AnomalyLog
    DeequCheck --> MetricsDB
    
    MetricsDB --> StreamlitDash
    MetricsDB --> TensorBoardScalars
    AnomalyLog --> PlotlyDash
    MetricsDB --> SupersetChart
```

**Description:** Anomaly detection tools output scores or classifications that are stored in time series databases or structured logs. Visualization frameworks query these stores to render dashboards. Common patterns include TensorBoard for training-time anomalies, Streamlit/Plotly for custom dashboards, and Superset for enterprise-wide reporting.

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

## Tool Selection Decision Matrix

### Anomaly Detection Tool Selection

| Scenario | Recommended Tool | Reason |
|----------|-----------------|--------|
| Validating schema of TensorFlow pipelines | `TFDV` | Native TensorFlow integration, automatic schema inference |
| Large-scale data quality checks (Spark) | `Deequ` | Distributed execution, declarative constraints |
| Univariate/multivariate outlier detection | `PyOD` | 40+ algorithms, sklearn-compatible API |
| Detecting distribution drift in production | `Alibi Detect` | Specialized drift detectors, online/offline modes |
| Time series anomaly scoring | `Darts` | Unified forecasting + anomaly API, deep learning support |
| Adversarial example detection | `Alibi Detect` | Adversarial detectors, defense mechanisms |

### Visualization Tool Selection

| Scenario | Recommended Tool | Reason |
|----------|-----------------|--------|
| Quick EDA in Jupyter notebook | `matplotlib` + `seaborn` | Familiar API, publication-quality output |
| Automated EDA report generation | `ydata-profiling` | One-liner comprehensive reports |
| Training metrics visualization | `TensorBoard` / `tensorboardX` | Native framework integration, experiment comparison |
| Interactive model demos | `Gradio` | Auto-generated UI from function signature |
| Real-time streaming dashboard | `Bokeh` | Server-push architecture, WebSocket support |
| Enterprise BI dashboards | `Apache Superset` | Multi-user, role-based access, SQL Lab |
| Custom ML monitoring dashboard | `Streamlit` | Rapid Python-only development, auto-refresh |
| Model architecture inspection | `Netron` | Multi-framework support, portable viewer |
| Multimedia dataset exploration | `Kangas` | Native image/video support, complex queries |
| High-performance pivot tables | `Perspective` | WebAssembly performance, streaming updates |

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

## Example Integration Code Pattern

While this repository contains no code, a typical integration pattern between anomaly detection and visualization follows this structure:

### Pattern 1: PyOD + Streamlit Dashboard

```python
# Detection component
from pyod.models.knn import KNN
detector = KNN()
detector.fit(X_train)
anomaly_scores = detector.decision_function(X_production)

# Visualization component  
import streamlit as st
st.line_chart(anomaly_scores)
st.dataframe(X_production[anomaly_scores > threshold])
```

### Pattern 2: Alibi Detect + TensorBoard

```python
# Detection component
from alibi_detect.cd import TabularDrift
drift_detector = TabularDrift(X_ref, p_val=0.05)
drift_prediction = drift_detector.predict(X_test)

# Visualization component
from torch.utils.tensorboard import SummaryWriter
writer = SummaryWriter()
writer.add_scalar('drift/p_value', drift_prediction['data']['p_val'])
```

### Pattern 3: Deequ + Plotly Visualization

```python
# Detection component (Scala/Spark)
val verificationResult = VerificationSuite()
  .onData(dataset)
  .addCheck(Check(CheckLevel.Error, "unit tests")
    .hasCompleteness("feature", _ >= 0.95))
  .run()

# Visualization component (Python)
import plotly.express as px
df_metrics = parse_verification_result(verificationResult)
fig = px.line(df_metrics, x='timestamp', y='completeness')
```

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

## Production Deployment Considerations

### Scalability Characteristics

| Tool | Scalability Model | Typical Throughput |
|------|------------------|-------------------|
| `Deequ` | Distributed (Spark) | TB-PB scale |
| `TFDV` | Distributed (Beam) | GB-TB scale |
| `PyOD` | Single-node | MB-GB in-memory |
| `Alibi Detect` | Single-node/distributed | Model-dependent |
| `Darts` | Single-node | Time series length limited |

### Visualization Performance Considerations

| Tool | Data Handling | Update Frequency |
|------|---------------|------------------|
| `TensorBoard` | Event files on disk | Periodic polling |
| `Streamlit` | Full script re-execution | On code/data change |
| `Plotly Dash` | Callback-based | Event-driven |
| `Bokeh` | Server-side Python | Real-time streaming |
| `Apache Superset` | Database queries | Scheduled/on-demand |
| `Perspective` | WebAssembly in-browser | Real-time streaming |

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

## Related Tools in Other Categories

- **Monitoring & Evaluation** ([#2.6.1](#2.6.1)): Evidently, Phoenix, NannyML provide production model monitoring with built-in anomaly detection
- **Explainability** ([#2.6.2](#2.6.2)): SHAP, LIME provide visualization of feature importance and model explanations
- **Data Science Notebooks** ([#2.8](#2.8)): Jupyter, Marimo provide interactive environments where visualization tools are commonly used
- **Experiment Tracking** ([#2.4.1](#2.4.1)): Weights & Biases, MLflow, Neptune include visualization capabilities for experiments

**Sources:** [README.md:381-387](), [README.md:502-523]()

---

