<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 1 MLOps Zoomcamp Overview · fetched 2026-11-19 -->

# MLOps Zoomcamp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/README.md](02-experiment-tracking/README.md)
- [03-orchestration/README.md](03-orchestration/README.md)
- [README.md](README.md)
- [asking-questions.md](asking-questions.md)
- [cohorts/2023/02-experiment-tracking/wandb.md](cohorts/2023/02-experiment-tracking/wandb.md)
- [images/mlops-world.png](images/mlops-world.png)
- [images/prefect.png](images/prefect.png)

</details>



## Purpose and Scope

The MLOps Zoomcamp is a comprehensive 9-week course focused on teaching data professionals how to productionize machine learning services. This course covers the complete MLOps lifecycle, from experiment tracking to model deployment and monitoring, using a consistent real-world example: NYC Taxi trip duration prediction.

For detailed course schedule and module information, see [Course Structure and Syllabus](#1.1).
For environment setup instructions, see [Environment Setup](#1.2).
For community resources and support channels, see [Community and Resources](#1.3).

Sources: [README.md:5-11](), [README.md:40-41]()

## MLOps Architecture Overview

The following diagram illustrates the core MLOps components covered in the course and their interactions:

```mermaid
flowchart TD
    A["Data Ingestion"] --> B["Feature Engineering"]
    B --> C["Model Training"]
    
    C --> D["Experiment Tracking (Module 2)"]
    D --> |"MLflow/W&B"| E["Model Registry"]
    
    E --> F["Orchestration (Module 3)"]
    F --> |"Prefect/Mage"| G["ML Pipelines"]
    
    G --> H["Deployment (Module 4)"]
    H --> |"Web Service"| I["Flask/Docker"]
    H --> |"Batch"| J["Scheduled Jobs"]
    H --> |"Streaming"| K["AWS Kinesis/Lambda"]
    
    I & J & K --> L["Monitoring (Module 5)"]
    L --> |"Metrics"| M["Evidently"]
    M --> N["PostgreSQL"]
    N --> O["Grafana Dashboards"]
    
    P["Best Practices (Module 6)"] --> Q["Testing"]
    P --> R["Infrastructure as Code (Terraform)"]
    P --> S["CI/CD (GitHub Actions)"]
```

Sources: [README.md:50-94]()

## Course Structure

The MLOps Zoomcamp comprises 7 modules, each focusing on a specific component of the MLOps lifecycle:

| Module | Topic | Key Technologies | Directory |
|--------|-------|-----------------|-----------|
| 1 | Introduction | MLOps maturity model, NYC Taxi dataset | `01-intro/` |
| 2 | Experiment Tracking | MLflow, Weights & Biases | `02-experiment-tracking/` |
| 3 | Orchestration | Prefect, Mage | `03-orchestration/` |
| 4 | Deployment | Flask, Docker, AWS Lambda/Kinesis | `04-deployment/` |
| 5 | Monitoring | Evidently, Grafana, PostgreSQL | `05-monitoring/` |
| 6 | Best Practices | Testing, Terraform, GitHub Actions | `06-best-practices/` |
| 7 | Project | End-to-end implementation | `07-project/` |

Prerequisites for the course include:
- Python programming experience
- Docker fundamentals
- Command line basics
- Machine learning knowledge
- 1+ year of programming experience

Sources: [README.md:42-48](), [README.md:52-94]()

## NYC Taxi Duration Prediction Implementation

Throughout the course, we use the NYC Taxi dataset to demonstrate MLOps concepts. This workflow represents the end-to-end process implemented across all modules:

```mermaid
graph LR
    A["NYC Taxi Data"] --> B["Data Preparation"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> |"Track"| E["MLflow/W&B"]
    E --> |"Register"| F["Model Registry"]
    F --> G["Deployment Options"]
    G --> H["Web Service"]
    G --> I["Batch Prediction"]
    G --> J["Streaming"]
    H & I & J --> K["Monitoring"]
    K --> |"Feedback Loop"| B
```

Sources: [README.md:54-55](), [cohorts/2023/02-experiment-tracking/wandb.md:33-35]()

## Module Implementation Details

Each module builds upon the previous ones to create a complete MLOps pipeline:

### 1. Introduction
- Introduction to MLOps concepts and the maturity model
- NYC Taxi dataset exploration and baseline model
- Environment setup for subsequent modules

### 2. Experiment Tracking
- Tracking experiments with MLflow and Weights & Biases
- Managing model parameters, metrics, and artifacts
- Creating and using a model registry for versioning

Sources: [02-experiment-tracking/README.md:1-7](), [02-experiment-tracking/README.md:15-26](), [02-experiment-tracking/README.md:36-52]()

### 3. Orchestration
- Building ML pipelines with Prefect or Mage
- Automating workflow execution
- Scheduling and monitoring workflows

Sources: [03-orchestration/README.md:1-14]()

### 4. Deployment
- Deploying models as web services (Flask/Docker)
- Implementing batch prediction systems
- Building streaming pipelines with AWS services

### 5. Monitoring
- Setting up monitoring with Evidently, PostgreSQL, and Grafana
- Detecting data drift and model performance issues
- Creating dashboards for visualization

### 6. Best Practices
- Implementing unit and integration testing
- Using Infrastructure as Code with Terraform
- Setting up CI/CD pipelines with GitHub Actions

### 7. Project
- End-to-end project integrating all previous modules
- Real-world implementation of MLOps principles

## Repository Structure and Navigation

The MLOps Zoomcamp repository is organized to support multiple cohorts while maintaining a consistent curriculum:

```mermaid
graph TD
    A["Repository Root"] --> B["Module Directories"]
    A --> C["Cohort-Specific Content"]
    A --> D["Common Resources"]
    
    B --> B1["01-intro/"]
    B --> B2["02-experiment-tracking/"]
    B --> B3["03-orchestration/"]
    B --> B4["04-deployment/"]
    B --> B5["05-monitoring/"]
    B --> B6["06-best-practices/"]
    B --> B7["07-project/"]
    
    C --> C1["cohorts/2022/"]
    C --> C2["cohorts/2023/"]
    C --> C3["cohorts/2024/"]
    
    D --> D1["README.md"]
    D --> D2["asking-questions.md"]
    D --> D3["images/"]
    
    B2 --> E1["MLflow Examples"]
    B2 --> E2["W&B Integration"]
    B3 --> E3["Workflow Definitions"]
    B4 --> E4["Deployment Strategies"]
    B5 --> E5["Monitoring Setup"]
    B6 --> E6["Infrastructure Code"]
```

Key repository components:
- Module directories contain course materials, code examples, and READMEs
- Cohort directories have year-specific content and homework solutions
- Common resources include the main README, images, and guidelines

Sources: [README.md:25-39](), [README.md:95-141]()

## Community and Support

MLOps Zoomcamp is part of the DataTalks.Club community, with several resources for participants:

- Slack channel for discussions and questions
- [Guidelines for asking questions](asking-questions.md)
- YouTube playlist with all course videos
- FAQ document for common questions

The course is led by instructors:
- Cristian Martinez
- Alexey Grigorev
- Emeli Dral

Sources: [README.md:96-105](), [README.md:106-111](), [asking-questions.md:1-17]()

---

