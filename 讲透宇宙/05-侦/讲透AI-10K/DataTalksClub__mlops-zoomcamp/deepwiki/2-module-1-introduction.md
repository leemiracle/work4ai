<!-- source: DeepWiki mcp.deepwiki.com · repo DataTalksClub/mlops-zoomcamp · page 2 Module 1: Introduction · fetched 2026-11-19 -->

# Module 1: Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-intro/README.md](01-intro/README.md)
- [01-intro/images/thumbnail-1-01.jpg](01-intro/images/thumbnail-1-01.jpg)
- [01-intro/images/thumbnail-1-02-1.jpeg](01-intro/images/thumbnail-1-02-1.jpeg)
- [01-intro/images/thumbnail-1-02.jpg](01-intro/images/thumbnail-1-02.jpg)
- [01-intro/images/thumbnail-1-03.jpg](01-intro/images/thumbnail-1-03.jpg)
- [01-intro/images/thumbnail-1-04.jpg](01-intro/images/thumbnail-1-04.jpg)
- [01-intro/images/thumbnail-1-05.jpg](01-intro/images/thumbnail-1-05.jpg)
- [01-intro/meta.json](01-intro/meta.json)
- [cohorts/2023/01-intro/homework.md](cohorts/2023/01-intro/homework.md)
- [generate/generate_pages.ipynb](generate/generate_pages.ipynb)
- [images/play.png](images/play.png)

</details>



This module serves as the entry point to the MLOps Zoomcamp course, introducing fundamental concepts of Machine Learning Operations (MLOps) and setting up the development environment. It lays the groundwork for understanding how ML systems are built, deployed, and maintained in production environments.

## Purpose and Scope

Module 1 covers:
- Introduction to MLOps concepts
- Setting up the development environment
- Overview of the NYC Taxi dataset (used throughout the course)
- Introduction to the MLOps maturity model
- Foundation for subsequent modules on experiment tracking, orchestration, deployment, and monitoring

For details about the entire course structure, see [MLOps Zoomcamp Overview](#1).

Sources: [01-intro/README.md:1-6](), [01-intro/README.md:109-113]()

## Module Structure

This module is structured into five key units, each with specific learning objectives:

| Unit | Topic | Description |
|------|-------|-------------|
| 1.1 | Introduction | Basic overview of MLOps and course objectives |
| 1.2 | Environment Preparation | Setting up GitHub Codespaces or AWS VM for development |
| 1.3 | Training a Ride Duration Prediction Model | Optional walkthrough of the reference ML problem |
| 1.4 | Course Overview | Complete structure and components of the course |
| 1.5 | MLOps Maturity Model | Understanding different levels of MLOps implementation |

Sources: [01-intro/meta.json:6-37](), [01-intro/README.md:5-125]()

## MLOps Zoomcamp Course Flow

This diagram illustrates how Module 1 fits into the overall progression of the MLOps Zoomcamp course:

```mermaid
graph TD
    subgraph "Course Modules"
        M1["Module 1: Introduction"]
        M2["Module 2: Experiment Tracking"]
        M3["Module 3: Orchestration"]
        M4["Module 4: Deployment"]
        M5["Module 5: Monitoring"]
        M6["Module 6: Best Practices"]
        M7["Module 7: Project"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> M6
    M6 --> M7
    
    subgraph "Module 1 Components"
        M1 --- E["Environment Setup"]
        M1 --- D["NYC Taxi Dataset"]
        M1 --- MM["MLOps Maturity Model"]
        M1 --- O["Course Overview"]
    end
    
    style M1 stroke-width:2px
```

Sources: [01-intro/README.md:5-125]()

## Environment Setup

Module 1 guides you through setting up your development environment in two alternative ways:

1. **GitHub Codespaces** - Cloud-based development environment
2. **AWS Virtual Machine** - Self-managed virtual machine in the cloud

### Required Tools and Software

The development environment requires the following key components:

```mermaid
graph TD
    subgraph "Development Environment"
        A["Anaconda Python Distribution"]
        D["Docker"]
        DC["Docker Compose"]
        G["Git"]
        P["Python Libraries"]
    end
    
    A --- P
    D --- DC
    
    subgraph "Python Environment"
        P --> PD["Pandas"]
        P --> NP["NumPy"]
        P --> SK["Scikit-learn"]
        P --> JP["Jupyter Notebooks"]
    end
```

### Step-by-Step Setup Instructions

#### For AWS VM Setup:
1. Download and install Anaconda
2. Update existing packages
3. Install Docker and Docker Compose
4. Run Docker hello-world to verify installation

The setup process includes installing the Anaconda distribution of Python and Docker:

```
# Download Anaconda
wget https://repo.anaconda.com/archive/Anaconda3-2022.05-Linux-x86_64.sh
bash Anaconda3-2022.05-Linux-x86_64.sh

# Update packages
sudo apt update

# Install Docker
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Run Docker without sudo
sudo groupadd docker
sudo usermod -aG docker $USER
```

Sources: [01-intro/README.md:13-93]()

## NYC Taxi Dataset

This module introduces the NYC Taxi dataset, which serves as the primary case study throughout the course. It's used to demonstrate MLOps concepts by building a model that predicts taxi ride durations.

### Dataset Overview

The NYC Taxi dataset contains trip records from the New York City Taxi and Limousine Commission. The dataset is now available in Parquet format (previously CSV) and includes important features such as:

- Pickup and dropoff locations
- Pickup and dropoff times
- Trip distance
- Fare amounts
- Passenger counts

### Data Workflow in the Course

```mermaid
graph LR
    subgraph "NYC Taxi Data Pipeline"
        NYC["NYC Taxi Data"] --> DP["Data Preparation"]
        DP --> FE["Feature Engineering"]
        FE --> TM["Training Model"]
        TM --> EP["Experiment Tracking"]
        EP --> REG["Model Registry"]
        REG --> DEP["Deployment"]
        DEP --> MON["Monitoring"]
    end
    
    subgraph "Module Coverage"
        NYC --- M1["Module 1: Introduction"]
        DP --- M1
        FE --- M1
        TM --- M1
        EP --- M2["Module 2: Experiment Tracking"]
        REG --- M2
        DEP --- M4["Module 4: Deployment"]
        MON --- M5["Module 5: Monitoring"]
    end
```

Sources: [01-intro/README.md:94-107](), [01-intro/duration-prediction.ipynb]() (referenced in the README)

## MLOps Maturity Model

The module introduces the MLOps Maturity Model, which provides a framework for understanding different levels of MLOps implementation in organizations.

### What is the MLOps Maturity Model?

The MLOps Maturity Model describes the progression of an organization's ML capabilities from basic manual processes to fully automated and optimized ML systems.

```mermaid
graph TD
    subgraph "MLOps Maturity Levels"
        L0["Level 0: Manual Process"]
        L1["Level 1: ML Pipeline Automation"]
        L2["Level 2: CI/CD Automation"]
        L3["Level 3: Full MLOps Automation"]
    end
    
    L0 --> L1
    L1 --> L2
    L2 --> L3
    
    subgraph "Level 0 Characteristics"
        L0 --- M0["Manual experimentation"]
        L0 --- D0["Disconnected processes"]
        L0 --- S0["Script-based workflows"]
    end
    
    subgraph "Level 1 Characteristics"
        L1 --- P1["Automated ML pipelines"]
        L1 --- V1["Versioning of data and models"]
        L1 --- R1["Reproducible workflows"]
    end
    
    subgraph "Level 2 Characteristics"
        L2 --- C2["CI/CD for ML"]
        L2 --- T2["Automated testing"]
        L2 --- D2["Deployment automation"]
    end
    
    subgraph "Level 3 Characteristics"
        L3 --- M3["Model monitoring"]
        L3 --- F3["Automated feedback loops"]
        L3 --- G3["Governance & compliance"]
    end
```

The MLOps Maturity Model is based on Microsoft's framework for assessing MLOps capabilities.

Sources: [01-intro/README.md:117-125]()

## Module Units

### 1.1 Introduction

The introductory unit provides a high-level overview of MLOps and its importance in the ML development lifecycle. It sets the context for the course and explains why MLOps practices are essential for successful ML projects.

### 1.2 Environment Preparation

This unit offers two approaches to setting up your development environment:

1. **GitHub Codespaces**: A cloud-based development environment that requires minimal setup
2. **AWS VM**: A more customizable approach using a virtual machine in AWS

The setup includes installing Anaconda Python distribution, Docker, and other necessary tools for ML development.

### 1.3 Training a Ride Duration Prediction Model (Optional)

This optional unit provides hands-on experience with the NYC Taxi dataset, demonstrating how to:
- Load and preprocess the data (now in Parquet format)
- Engineer features
- Train a model to predict ride durations
- Evaluate model performance

This serves as a practical introduction to the ML problem that will be used throughout the course.

### 1.4 Course Overview

This unit provides a comprehensive overview of the entire MLOps Zoomcamp course, explaining how the different modules fit together and build upon each other.

### 1.5 MLOps Maturity Model

The final unit introduces the MLOps Maturity Model, which provides a framework for understanding different levels of MLOps sophistication in organizations.

Sources: [01-intro/README.md:5-125](), [01-intro/meta.json:6-37]()

## NYC Taxi Case Study: ML Pipeline

This diagram illustrates the end-to-end ML pipeline for the NYC Taxi duration prediction problem that will be developed throughout the course, starting with concepts introduced in Module 1:

```mermaid
graph LR
    subgraph "Data Processing"
        NYCData["NYC Taxi Data"] --> DataPrep["Data Preparation"]
        DataPrep --> FeatureEng["Feature Engineering"]
    end
    
    subgraph "Model Development"
        FeatureEng --> ModelTrain["Model Training"]
        ModelTrain --> ModelEval["Model Evaluation"]
    end
    
    subgraph "MLOps Components"
        ModelEval --> ExpTrack["Experiment Tracking"]
        ExpTrack --> ModelReg["Model Registry"]
        ModelReg --> Deploy["Deployment"]
        Deploy --> Monitor["Monitoring"]
    end
    
    subgraph "Module Coverage"
        NYCData -.-> M1["Module 1"]
        DataPrep -.-> M1
        FeatureEng -.-> M1
        ModelTrain -.-> M1
        
        ExpTrack -.-> M2["Module 2"]
        ModelReg -.-> M2
        
        Deploy -.-> M4["Module 4"]
        Monitor -.-> M5["Module 5"]
    end
```

Sources: [01-intro/README.md:94-107]()

## Homework

Module 1 includes a homework assignment focused on:
- Downloading the NYC Yellow Taxi Trip Records data
- Computing trip durations and analyzing their distribution
- Handling outliers in the data
- Applying one-hot encoding to categorical features
- Training and evaluating a linear regression model

The homework provides practical experience with the dataset and ML concepts introduced in the module.

Sources: [01-intro/README.md:129-132](), [cohorts/2023/01-intro/homework.md:1-100]()

## Next Steps

After completing Module 1, you will have a solid foundation in MLOps concepts and a functioning development environment. You'll be ready to move on to [Module 2: Experiment Tracking](#3), where you'll learn about tracking ML experiments using tools like MLflow.

Sources: [01-intro/README.md:109-113]()

---

