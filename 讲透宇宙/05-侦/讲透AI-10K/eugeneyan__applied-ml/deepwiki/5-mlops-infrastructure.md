<!-- source: DeepWiki mcp.deepwiki.com · repo eugeneyan/applied-ml · page 5 MLOps & Infrastructure · fetched 2026-11-19 -->

# MLOps & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of MLOps (Machine Learning Operations) and the infrastructure components essential for deploying and maintaining machine learning systems in production. It covers validation and A/B testing frameworks, model management systems, efficiency optimization techniques, and MLOps platforms as documented in industry implementations.

For information about specific ML applications, see [ML Applications](#4). For details on the underlying data foundation, see [Data Infrastructure](#2). For organizational aspects of ML implementation, refer to [Team & Process](#6).

## MLOps Lifecycle Overview

MLOps bridges the gap between ML model development and production deployment, establishing standardized processes for the entire ML system lifecycle. The diagram below illustrates the key components and their relationships.

### ML System Lifecycle Diagram

```mermaid
flowchart TD
    DataEng["Data Engineering"] -->|"Processes data"| FeatureStore["Feature Store"]
    FeatureStore -->|"Provides features"| ModelDev["Model Development"]
    ModelDev -->|"Training"| ModelTrain["Model Training"]
    ModelTrain -->|"Evaluation"| Validation["Validation & A/B Testing"]
    Validation -->|"Deployment"| ModelMgmt["Model Management"]
    ModelMgmt -->|"Monitoring"| PerfMonitor["Performance Monitoring"]
    PerfMonitor -->|"Feedback"| DataEng
    
    MLOpsPlatform["MLOps Platform"] -->|"Orchestrates"| DataEng
    MLOpsPlatform -->|"Manages"| FeatureStore
    MLOpsPlatform -->|"Tracks"| ModelTrain
    MLOpsPlatform -->|"Automates"| Validation
    MLOpsPlatform -->|"Monitors"| ModelMgmt
```

Sources: [README.md:510-541](), [README.md:587-616]()

## Enterprise MLOps Platforms

Organizations have built specialized platforms to standardize and streamline their ML workflows. The diagram below highlights some prominent industry MLOps platforms and their core components.

### Industry MLOps Platforms Architecture

```mermaid
graph TD
    Michelangelo["Michelangelo (Uber)"] --> UberFeatureStore["Feature Store"]
    Michelangelo --> UberModelTraining["Model Training"]
    Michelangelo --> UberModelDeployment["Model Deployment"]
    
    Metaflow["Metaflow (Netflix)"] --> NetflixWorkflow["Workflow Management"]
    Metaflow --> AWSStepFunctions["AWS Step Functions"]
    Metaflow --> NetflixDataVersioning["Data Versioning"]
    
    Flyte["Flyte (Lyft)"] --> LyftK8s["Kubernetes Native"]
    Flyte --> LyftDAG["DAG Execution"]
    Flyte --> LyftResourceMgmt["Resource Management"]
    
    DARWIN["DARWIN (LinkedIn)"] --> LinkedInDataDiscovery["Data Discovery"]
    DARWIN --> LinkedInNotebooks["Notebook Integration"]
    DARWIN --> LinkedInCollabDS["Collaborative Data Science"]
    
    Merlin["Merlin (Shopify)"] --> ShopifyModelServing["Model Serving"]
    Merlin --> ShopifyModelMonitoring["Model Monitoring"]
    Merlin --> ShopifyABTesting["A/B Testing"]
```

Sources: [README.md:587-616]()

### Notable MLOps Platforms Comparison

| Platform | Organization | Key Components | Integration Points |
|----------|--------------|----------------|-------------------|
| Michelangelo | Uber | Feature Store, Model Training, Deployment | Spark, HDFS, Docker |
| Metaflow | Netflix | Workflow Mgmt, AWS Integration, Versioning | AWS Step Functions, S3, Kubernetes |
| Flyte | Lyft | K8s-native, DAG Execution, Resource Mgmt | Kubernetes, Docker, Python/Spark |
| DARWIN | LinkedIn | Data Discovery, Notebook Integration | Hadoop, Spark, TensorFlow |
| Merlin | Shopify | Model Serving, Monitoring, A/B Testing | Ruby on Rails, GCP |
| Runway | Netflix | Model Lifecycle, Health Monitoring | AWS, Spark |
| ZMLOps | Zalando | Experiment Tracking, Model Registry | Kubernetes, AWS |
| Looper | Meta | Optimization Platform, Hyperparameter Tuning | PyTorch, CUDA |

Sources: [README.md:587-616]()

## Validation and A/B Testing Infrastructure

Robust experimentation frameworks are critical for validating model effectiveness in production. The diagram shows the architecture of enterprise A/B testing platforms.

### Experimentation Platform Architecture

```mermaid
graph TD
    ExpPlatform["Experimentation Platform"] --> ExpDesign["Experiment Design"]
    ExpPlatform --> TrafficAlloc["Traffic Allocation"]
    ExpPlatform --> MetricsColl["Metrics Collection"]
    ExpPlatform --> StatsAnalysis["Statistical Analysis"]
    
    GoogleOEI["Google Overlapping Experiment Infrastructure"] --> LayeredExp["Layered Experiments"]
    GoogleOEI --> ParamExp["Parameterized Experiments"]
    
    NetflixABout["Netflix A/Bout"] --> UserAssign["User Assignment"]
    NetflixABout --> MetricsComp["Metrics Computation"]
    
    UberXP["Uber Experimentation Platform"] --> BayesOpt["Bayesian Optimization"]
    UberXP --> PyroFrmwk["Pyro Framework"]
    
    LinkedInTREX["LinkedIn T-REX"] --> ScalableStats["Scalable Statistics"]
    LinkedInTREX --> FastComp["Fast Computation"]
    
    DoorDashDashAB["DoorDash Dash-AB"] --> StatsEngine["Statistics Engine"]
    DoorDashDashAB --> CUPAC["CUPAC Methodology"]
```

Sources: [README.md:510-560]()

### Key A/B Testing Implementation Patterns

| Organization | Platform | Key Features | Implementation Techniques |
|--------------|----------|-------------|---------------------------|
| Google | Overlapping Experiment | Multiple simultaneous experiments | Layer-based isolation, Domain-specific language |
| Netflix | A/Bout | Metric-focused experimentation | Statistical rigor, Automated analysis |
| Airbnb | Experiment Platform | Scaling experimentation | Guardrails, Standardized tradeoffs |
| LinkedIn | T-REX | High-performance experimentation | 20x speed improvement, Interference detection |
| Uber | Experimentation Platform | Advanced causal inference | Bayesian methods, Pyro integration |
| DoorDash | Dash-AB | Statistics engine | CUPAC, Parallelization |

Sources: [README.md:510-560]()

## Model Management Systems

Model management encompasses the tools and processes for tracking, deploying, and monitoring models throughout their lifecycle.

### Model Management Architecture

```mermaid
graph TD
    ModelRegistry["Model Registry"] --> VersionCtrl["Version Control"]
    ModelRegistry --> ModelLineage["Model Lineage"]
    ModelRegistry --> ModelMeta["Model Metadata"]
    
    AppleOverton["Apple Overton"] --> DeclarativeML["Declarative ML"]
    AppleOverton --> AutoUplift["Automatic Uplift"]
    AppleOverton --> ModelImprove["Model Improvement"]
    
    NetflixRunway["Netflix Runway"] --> LifecycleMgmt["Lifecycle Management"]
    NetflixRunway --> ModelHealth["Model Health"]
    NetflixRunway --> ModelGov["Governance"]
    
    NubankMLMon["Nubank ML Monitoring"] --> TrainServeSkew["Train-Serve Skew"]
    NubankMLMon --> DataDrift["Data Drift Detection"]
    NubankMLMon --> RealTimeAlerts["Real-Time Alerts"]
    
    NetflixFactStore["Netflix ML Fact Store"] --> FeatureGen["Feature Generation"]
    NetflixFactStore --> TimeTravelQueries["Time Travel Queries"]
    NetflixFactStore --> DistributedStorage["Distributed Storage"]
```

Sources: [README.md:562-568](), [README.md:97-120]()

## Efficiency and Optimization Techniques

Optimizing ML systems for performance and resource efficiency is critical for production deployments. The diagram illustrates key optimization approaches implemented by leading organizations.

### ML System Optimization Techniques

```mermaid
graph TD
    ModelOpt["Model Optimization"] --> FacebookGrokNet["Facebook GrokNet"]
    ModelOpt --> RobloxBERT["Roblox BERT on CPUs"]
    ModelOpt --> UberPQFT["Uber Permute Quantize Fine-tune"]
    ModelOpt --> PinterestGPU["Pinterest GPU-acceleration"]
    
    FacebookGrokNet --> UnifiedEmbed["Unified Embeddings"]
    FacebookGrokNet --> ComputerVision["Computer Vision for Commerce"]
    
    RobloxBERT --> CPUServing["1B+ Daily Requests on CPUs"]
    RobloxBERT --> ScaledInf["Scaled Inference"]
    
    UberPQFT --> ModelCompress["Model Compression"]
    UberPQFT --> MemFootprint["99.96% Memory Reduction"]
    
    PinterestGPU --> AccelInf["Accelerated Inference"]
    PinterestGPU --> ThroughputScale["Throughput Scaling"]
```

Sources: [README.md:570-574]()

### Infrastructure Optimization Approaches

```mermaid
graph TD
    InfraOpt["Infrastructure Optimization"] --> FacebookAI["Facebook AI Platforms"]
    InfraOpt --> UberXGBoost["Uber XGBoost on Ray"]
    InfraOpt --> MetaDeepRec["Meta Deep Recommendation"]
    
    FacebookAI --> Interop["Platform Interoperability"]
    FacebookAI --> UnifiedDL["Unified Deep Learning"]
    
    UberXGBoost --> ElasticTrain["Elastic Training"]
    UberXGBoost --> DistCompute["Distributed Computing"]
    
    MetaDeepRec --> DataStore["Data Storage"]
    MetaDeepRec --> DataIngest["Data Ingestion"]
    MetaDeepRec --> LargeScale["Large-Scale Training"]
```

Sources: [README.md:583-586]()

## MLOps Best Practices

Industry experiences have led to established best practices for implementing ML systems in production. The diagram illustrates key patterns and approaches from leading organizations.

### Industry MLOps Patterns

```mermaid
graph TD
    BestPractices["MLOps Best Practices"] --> GoogleRulesML["Google Rules of ML"]
    BestPractices --> GoogleTechDebt["Google ML Technical Debt"]
    BestPractices --> BookingLessons["Booking.com 150 Models Lessons"]
    BestPractices --> NubankPractices["Nubank ML Practices"]
    
    GoogleRulesML --> SimpleFirst["Simple & Reliable First"]
    GoogleRulesML --> MeasureAll["Measure Everything"]
    
    GoogleTechDebt --> TestDeploy["Testing & Deployment"]
    GoogleTechDebt --> MonitorMaintain["Monitoring & Maintenance"]
    
    BookingLessons --> RapidIter["Rapid Iteration"]
    BookingLessons --> OnlineEval["Online Evaluation"]
    
    NubankPractices --> RealTimeAlerts["Real-Time Alerting"]
    NubankPractices --> AutoRetrain["Automatic Retraining"]
```

Sources: [README.md:617-639]()

### Critical MLOps Implementation Patterns

| Practice | Description | Industry Examples |
|----------|-------------|-------------------|
| Infrastructure as Code | Managing ML infrastructure through code | Netflix Metaflow, Lyft Flyte |
| CI/CD for ML | Automated testing and deployment pipelines | Uber continuous integration |
| Monitoring and Alerting | Real-time performance tracking | Nubank monitoring practices |
| Feature Stores | Centralized feature management | Uber Michelangelo, LinkedIn Feathr |
| Experiment Tracking | Systematic recording of experiment results | Netflix experimentation platform |
| Model Registry | Central model repository | Netflix Runway, LinkedIn model management |
| Automated Retraining | Systematic model refresh | Nubank automatic retraining |
| Standardized Metrics | Consistent evaluation methodology | DoorDash Dash-AB |

Sources: [README.md:617-639]()

## Model Serving Architectures

The serving infrastructure determines how models are deployed and made available for predictions. The diagram shows key serving approaches implemented by various organizations.

### Production Serving Patterns

```mermaid
graph TD
    ServingArch["Model Serving Architectures"] --> OnlineServing["Online Serving"]
    ServingArch --> BatchPredict["Batch Prediction"]
    ServingArch --> HybridServing["Hybrid Approaches"]
    
    OnlineServing --> ZillowServing["Zillow Serving Framework"]
    OnlineServing --> RecommendAPI["Slack Recommend API"]
    OnlineServing --> RobloxInfra["Roblox 1B+ CPU Serving"]
    
    BatchPredict --> SparkBatch["Spark-based Processing"]
    BatchPredict --> ScheduledJobs["Scheduled Prediction Jobs"]
    
    HybridServing --> FeatureFetch["Real-time Feature Fetching"]
    HybridServing --> PrecomputedScores["Pre-computed Scores"]
    HybridServing --> CachedModels["Model Caching Strategies"]
```

Sources: [README.md:587-616](), [README.md:570-574]()

## Conclusion

Effective MLOps and infrastructure are essential components for successfully deploying and maintaining ML systems in production. By adopting the practices and leveraging the platforms described in this document, organizations can streamline their ML workflows, ensure model quality, and optimize resource usage.

For more information on specific MLOps components, see:
- [Validation & A/B Testing](#5.1)
- [Model Management](#5.2)
- [Efficiency & Optimization](#5.3)
- [MLOps Platforms](#5.4)

Sources: [README.md:510-616]()

---

