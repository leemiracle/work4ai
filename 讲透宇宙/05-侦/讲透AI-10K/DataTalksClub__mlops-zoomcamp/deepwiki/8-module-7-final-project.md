<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 8 Module 7: Final Project · fetched 2026-11-19 -->

# Module 7: Final Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [07-project/README.md](07-project/README.md)
- [cohorts/2022/01-intro/homework.ipynb](cohorts/2022/01-intro/homework.ipynb)
- [cohorts/2022/01-intro/homework.md](cohorts/2022/01-intro/homework.md)
- [cohorts/2022/02-experiment-tracking/homework/hpo.py](cohorts/2022/02-experiment-tracking/homework/hpo.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the final project for the MLOps Zoomcamp course. The final project is designed to demonstrate mastery of the MLOps concepts, tools, and best practices covered throughout the course by building an end-to-end machine learning system. This represents the culmination of skills developed in previous modules, allowing students to apply what they've learned in a cohesive, real-world project.

Sources: [07-project/README.md:1-9]()

## Project Objective

The primary goal of the final project is to create a complete MLOps pipeline that demonstrates practical implementation of key machine learning operations concepts. This project will serve as a portfolio piece that showcases your ability to design, implement, and maintain production-ready ML systems.

### Problem Statement

For the project, you will:
1. Select a dataset of your choice
2. Train a model on that dataset while tracking your experiments
3. Create a model training pipeline
4. Deploy the model (batch, web service, or streaming)
5. Implement model performance monitoring
6. Follow MLOps best practices

Sources: [07-project/README.md:10-22]()

## Project Architecture

Below is a diagram illustrating the components required for the end-to-end MLOps project:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Dataset Selection"] --> B["Data Preprocessing"]
        B --> C["Feature Engineering"]
    end
    
    subgraph "Model Development"
        C --> D["Experiment Tracking"]
        D --> E["Model Training"]
        E --> F["Model Registry"]
    end
    
    subgraph "Orchestration"
        G["Workflow Pipeline"]
        C --> G
        G --> D
    end
    
    subgraph "Deployment"
        F --> H["Deployment Options"]
        H --> I["Web Service"]
        H --> J["Batch Processing"]
        H --> K["Streaming"]
    end
    
    subgraph "Monitoring"
        I & J & K --> L["Performance Monitoring"]
        L --> M["Metrics Collection"]
        M --> N["Alerting/Reporting"]
    end
    
    subgraph "Best Practices"
        O["CI/CD"]
        P["Testing"]
        Q["IaC"]
        R["Reproducibility"]
        S["Version Control"]
    end
    
    F --> O
    O --> I & J & K
```

This diagram illustrates the complete workflow your project should implement, from data selection to model monitoring. Each component represents a critical aspect of the MLOps lifecycle that should be addressed in your project.

Sources: [07-project/README.md:14-21]()

## Technology Stack Options

You have flexibility in choosing the technologies for implementing your MLOps pipeline. The diagram below shows possible technology options for each component:

```mermaid
graph TD
    subgraph "Experiment Tracking & Registry"
        A1["MLflow"]
        A2["Weights & Biases"]
    end
    
    subgraph "Workflow Orchestration"
        B1["Prefect"]
        B2["Airflow"]
        B3["Flyte"]
        B4["Kubeflow"]
        B5["Argo"]
    end
    
    subgraph "Cloud Platforms"
        C1["AWS"]
        C2["GCP"]
        C3["Azure"]
    end
    
    subgraph "Monitoring"
        D1["Evidently"]
        D2["WhyLabs/whylogs"]
    end
    
    subgraph "CI/CD"
        E1["GitHub Actions"]
        E2["GitLab CI/CD"]
    end
    
    subgraph "Infrastructure as Code"
        F1["Terraform"]
        F2["Pulumi"]
        F3["Cloud Formation"]
    end
    
    G["Your Project"] --- A1 & A2
    G --- B1 & B2 & B3 & B4 & B5
    G --- C1 & C2 & C3
    G --- D1 & D2
    G --- E1 & E2
    G --- F1 & F2 & F3
```

The technologies shown are suggestions, and you are welcome to use alternatives as long as you explain their purpose in your project.

Sources: [07-project/README.md:24-37]()

## Evaluation Criteria

Your project will be evaluated across multiple dimensions, with points awarded based on the completeness and sophistication of your implementation. The table below outlines the evaluation criteria:

| Category | Criteria | Points |
|----------|----------|--------|
| Problem Description | How well the problem is described | 0-2 points |
| Cloud | Usage of cloud resources or containerization | 0-4 points |
| Experiment Tracking & Model Registry | Implementation of tracking and registry | 0-4 points |
| Workflow Orchestration | Implementation of workflow orchestration | 0-4 points |
| Model Deployment | How the model is deployed | 0-4 points |
| Model Monitoring | Implementation of model monitoring | 0-4 points |
| Reproducibility | Clear instructions and dependency management | 0-4 points |
| Best Practices | Unit tests, integration tests, linting, Makefile, pre-commit hooks, CI/CD | 0-7 points |

### Detailed Scoring

**Problem Description:**
- 0 points: The problem is not described
- 1 point: The problem is described but shortly or not clearly
- 2 points: The problem is well described and it's clear what problem the project solves

**Cloud:**
- 0 points: Cloud is not used, things run only locally
- 2 points: The project is developed on the cloud OR uses localstack (or similar tool) OR the project is deployed to Kubernetes or similar container management platforms
- 4 points: The project is developed on the cloud and IaC tools are used for provisioning the infrastructure

**Experiment Tracking and Model Registry:**
- 0 points: No experiment tracking or model registry
- 2 points: Experiments are tracked OR models are registered in the registry
- 4 points: Both experiment tracking and model registry are used

**Workflow Orchestration:**
- 0 points: No workflow orchestration
- 2 points: Basic workflow orchestration
- 4 points: Fully deployed workflow

**Model Deployment:**
- 0 points: Model is not deployed
- 2 points: Model is deployed but only locally
- 4 points: The model deployment code is containerized and could be deployed to cloud or special tools for model deployment are used

**Model Monitoring:**
- 0 points: No model monitoring
- 2 points: Basic model monitoring that calculates and reports metrics
- 4 points: Comprehensive model monitoring that sends alerts or runs a conditional workflow if the defined metrics threshold is violated

**Reproducibility:**
- 0 points: No instructions on how to run the code at all, the data is missing
- 2 points: Some instructions are there, but they are not complete OR instructions are clear and complete, the code works, but the data is missing
- 4 points: Instructions are clear, it's easy to run the code, and it works. The versions for all the dependencies are specified.

**Best Practices:**
- Unit tests (1 point)
- Integration test (1 point)
- Linter and/or code formatter (1 point)
- Makefile (1 point)
- Pre-commit hooks (1 point)
- CI/CD pipeline (2 points)

Sources: [07-project/README.md:46-83]()

## Project Implementation Workflow

The diagram below illustrates a typical workflow for implementing your end-to-end MLOps project:

```mermaid
sequenceDiagram
    participant DS as "Data Scientist"
    participant ET as "Experiment Tracking"
    participant MR as "Model Registry"
    participant WO as "Workflow Orchestration"
    participant DP as "Deployment Platform"
    participant MM as "Monitoring Module"
    
    DS->>DS: Select dataset
    DS->>DS: Prepare and analyze data
    DS->>ET: Track experiments
    loop Iterative Development
        DS->>ET: Train models with different parameters
        ET->>DS: Provide experiment results
    end
    DS->>MR: Register best model
    DS->>WO: Create training pipeline
    WO->>ET: Execute automated training
    WO->>MR: Update model versions
    MR->>DP: Deploy model
    DP->>MM: Send predictions for monitoring
    MM->>DS: Report performance metrics
    DS->>WO: Trigger retraining (if needed)
```

This sequence diagram shows the interactions between the different components and the iterative nature of model development and deployment in an MLOps pipeline.

Sources: [07-project/README.md:10-22]()

## Peer Review Process

An important aspect of the final project is the peer review process:

- To receive points for your project, you need to evaluate 3 projects of your peers
- You receive 3 extra points for each evaluation you complete
- The peer reviews help ensure quality and provide learning opportunities for both the reviewer and the project author

The evaluation will be based on the criteria outlined in the Evaluation Criteria section.

Sources: [07-project/README.md:39-45]()

## Resources

### Datasets

You are free to choose any dataset that interests you. The course provides a list of suggested datasets in the [datasets repository](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/projects/datasets.md).

### Project Gallery

To gain inspiration and see examples of successful projects, you can explore the Projects Gallery, which contains projects completed by members of previous cohorts:

- [2023 Projects](../cohorts/2023/07-project)
- [2022 Projects](../cohorts/2022/07-project)

These examples can provide valuable insights into project structure, implementation approaches, and documentation standards.

Sources: [07-project/README.md:91-107]()

## Best Practices for Project Setup

It's highly recommended to:

1. Create a new repository for your project with a meaningful title
2. Include detailed information in the README file
3. Document all aspects of your project including:
   - Problem description
   - Dataset details
   - Model information
   - Pipeline architecture
   - Deployment details
   - Monitoring approach
   - Instructions for reproduction

Following these best practices will not only make your project easier to evaluate but also create a valuable portfolio piece for future opportunities.

Sources: [07-project/README.md:84-88]()

## Relationship to Previous Modules

This final project integrates concepts and tools from all previous modules in the course:

- Module 1: Introduction - Applying ML fundamentals and understanding the problem
- Module 2: Experiment Tracking - Using MLflow or similar tools for experiment tracking
- Module 3: Orchestration - Creating pipelines with Prefect, Airflow, or similar tools
- Module 4: Deployment - Implementing model deployment strategies
- Module 5: Monitoring - Setting up model monitoring systems
- Module 6: Best Practices - Applying testing, CI/CD, and other best practices

The final project serves as a practical synthesis of all these concepts, demonstrating your ability to build a complete MLOps system.

Sources: [07-project/README.md:5-9]()

---

