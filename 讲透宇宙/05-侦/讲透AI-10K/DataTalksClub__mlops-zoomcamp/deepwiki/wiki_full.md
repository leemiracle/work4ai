# Page: MLOps Zoomcamp Overview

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

# Page: Course Structure and Syllabus

# Course Structure and Syllabus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/README.md](02-experiment-tracking/README.md)
- [03-orchestration/README.md](03-orchestration/README.md)
- [README.md](README.md)
- [asking-questions.md](asking-questions.md)
- [cohorts/2023/02-experiment-tracking/wandb.md](cohorts/2023/02-experiment-tracking/wandb.md)
- [cohorts/2024/01-intro/homework.ipynb](cohorts/2024/01-intro/homework.ipynb)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [cohorts/2024/project.md](cohorts/2024/project.md)
- [images/mlops-world.png](images/mlops-world.png)
- [images/prefect.png](images/prefect.png)

</details>



This document provides a comprehensive overview of the MLOps Zoomcamp course structure, learning path, and module content. It outlines how the course is organized, what topics are covered in each module, and how you'll progress through the curriculum. For specific environment setup instructions, see [Environment Setup](#1.2), and for community resources, see [Community and Resources](#1.3).

## Course Overview

MLOps Zoomcamp is a free 9-week course designed to teach the fundamentals of MLOps (Machine Learning Operations). The course focuses on the practical aspects of deploying, versioning, monitoring, and maintaining machine learning models in production environments.

The curriculum follows a logical progression from basic concepts to advanced implementation, using a consistent case study (NYC Taxi trip duration prediction) throughout the modules to demonstrate how MLOps principles apply in a real-world scenario.

### Module Progression and Learning Path

```mermaid
flowchart TD
    subgraph "Course Structure"
        M1["Module 1: Introduction"]
        M2["Module 2: Experiment Tracking"]
        M3["Module 3: Orchestration"]
        M4["Module 4: Deployment"]
        M5["Module 5: Monitoring"]
        M6["Module 6: Best Practices"]
        M7["Module 7: Final Project"]
        
        M1 --> M2
        M2 --> M3
        M3 --> M4
        M4 --> M5
        M5 --> M6
        M6 --> M7
    end
    
    subgraph "Skill Development"
        S1["Understanding MLOps Fundamentals"]
        S2["Tracking Experiments & Model Management"]
        S3["Building ML Pipelines"]
        S4["Deploying Models to Production"]
        S5["Monitoring Model Performance"]
        S6["Implementing Engineering Best Practices"]
        S7["End-to-End Implementation"]
        
        S1 --- S2
        S2 --- S3
        S3 --- S4
        S4 --- S5
        S5 --- S6
        S6 --- S7
    end
    
    M1 -.- S1
    M2 -.- S2
    M3 -.- S3
    M4 -.- S4
    M5 -.- S5
    M6 -.- S6
    M7 -.- S7
```

Sources: [README.md:39-93]()

## Prerequisites

Before starting the course, you should have:

| Prerequisite | Details |
|--------------|---------|
| Python | Intermediate knowledge of Python programming |
| Docker | Basic understanding of containers |
| Command Line | Familiarity with command line operations |
| Machine Learning | Basic knowledge of ML concepts (e.g., from ML Zoomcamp) |
| Programming Experience | At least 1 year of programming experience |

Sources: [README.md:42-49]()

## Course Format

The MLOps Zoomcamp follows a structured format with:

- **Lecture Videos**: Theory and concept explanations
- **Code Walkthroughs**: Practical demonstrations
- **Hands-on Workshops**: Interactive coding sessions
- **Homework Assignments**: Weekly practical exercises
- **Final Project**: Capstone project implementing all concepts

The course can be taken:
1. As part of a cohort with weekly live sessions and deadlines
2. Self-paced by following the course materials independently

Sources: [README.md:26-37](), [cohorts/2024/README.md:1-41]()

## MLOps Components and Integration

The following diagram illustrates how the different MLOps components covered in the course integrate with each other:

```mermaid
flowchart TD
    subgraph "Data Engineering"
        DE1["Data Collection"]
        DE2["Data Processing"]
        DE3["Feature Engineering"]
    end
    
    subgraph "Experiment Tracking"
        ET1["MLflow"]
        ET2["Model Registry"]
        ET3["Experiment Comparison"]
    end
    
    subgraph "Orchestration"
        OR1["Prefect/Mage"]
        OR2["ML Pipelines"]
        OR3["Workflow Scheduling"]
    end
    
    subgraph "Deployment"
        DP1["Web Services - Flask"]
        DP2["Streaming - AWS Kinesis"]
        DP3["Batch Prediction"]
    end
    
    subgraph "Monitoring"
        MN1["Evidently"]
        MN2["PostgreSQL"]
        MN3["Grafana Dashboards"]
    end
    
    subgraph "Best Practices"
        BP1["Testing"]
        BP2["CI/CD"]
        BP3["Infrastructure as Code"]
    end
    
    DE3 --> ET1
    ET1 --> ET2
    ET2 --> OR1
    OR2 --> DP1
    OR2 --> DP2
    OR2 --> DP3
    DP1 --> MN1
    DP2 --> MN1
    DP3 --> MN1
    MN1 --> MN2
    MN2 --> MN3
    BP1 -.-> OR2
    BP2 -.-> DP1
    BP3 -.-> MN3
```

Sources: [README.md:60-92]()

## Detailed Module Content

### Module 1: Introduction

**Topics Covered:**
- What is MLOps?
- MLOps maturity model
- Running example: NYC Taxi dataset
- Why MLOps is essential
- Course structure & environment setup

**Activities:**
- Setting up development environment
- Introduction to NYC Taxi dataset
- First ML model training

Sources: [README.md:52-58]()

### Module 2: Experiment Tracking & Model Management

**Topics Covered:**
- Introduction to experiment tracking
- MLflow basics
- Model saving and loading
- Model registry
- Weights & Biases (alternative)

**Key Technologies:**
- MLflow Tracking
- MLflow Models
- MLflow Model Registry
- Weights & Biases (optional)

**Practical Components:**
- Tracking experiments with MLflow
- Managing model versions
- Comparing model performance
- Setting up model registry

Sources: [README.md:60-66](), [02-experiment-tracking/README.md:1-92](), [cohorts/2023/02-experiment-tracking/wandb.md:1-163]()

### Module 3: Orchestration & ML Pipelines

**Topics Covered:**
- Workflow orchestration concepts
- Building ML pipelines
- Automating model training
- Prefect/Mage implementations

**Key Technologies:**
- Prefect or Mage for orchestration
- Pipeline design patterns
- Scheduling and monitoring pipelines

**Practical Components:**
- Creating reproducible ML workflows
- Scheduling model retraining
- Building parameterized pipelines

Sources: [README.md:68-71](), [03-orchestration/README.md:1-15]()

### Module 4: Model Deployment

**Topics Covered:**
- Deployment strategies overview
- Online (real-time) deployment
- Batch deployment
- Streaming deployment

**Key Technologies:**
- Flask for web services
- AWS Kinesis & Lambda for streaming
- Batch scoring systems

**Practical Components:**
- Creating model web services
- Implementing streaming prediction systems
- Building batch prediction pipelines

Sources: [README.md:73-78]()

### Module 5: Model Monitoring

**Topics Covered:**
- Monitoring ML-based services
- Data drift detection
- Model performance monitoring
- Setting up monitoring dashboards

**Key Technologies:**
- Evidently for metrics calculation
- Prometheus/Grafana for visualization
- PostgreSQL for metrics storage

**Practical Components:**
- Setting up monitoring systems
- Detecting and handling data drift
- Creating performance dashboards

Sources: [README.md:80-84]()

### Module 6: Best Practices

**Topics Covered:**
- Testing ML systems
- CI/CD for ML
- Infrastructure as Code
- Code quality and linting

**Key Technologies:**
- GitHub Actions for CI/CD
- Terraform for infrastructure
- Testing frameworks

**Practical Components:**
- Writing tests for ML components
- Setting up CI/CD pipelines
- Managing infrastructure with Terraform

Sources: [README.md:86-91]()

### Module 7: Final Project

**Topics Covered:**
- End-to-end MLOps project
- Integration of all modules
- Implementation of a complete MLOps pipeline

**Project Requirements:**
- Data processing and feature engineering
- Experiment tracking and model selection
- Model deployment
- Monitoring setup
- Documentation and code quality

**Assessment:**
- Peer review process
- Technical implementation
- Documentation
- Code quality

Sources: [README.md:93-95](), [cohorts/2024/project.md:1-30]()

## NYC Taxi Duration Prediction: Reference Implementation

The course uses NYC taxi trip duration prediction as a running example throughout all modules. Here's how this example evolves across the modules:

```mermaid
graph TD
    subgraph "Data Preparation"
        D1["NYC Taxi Dataset"]
        D2["Data Cleaning"]
        D3["Feature Engineering"]
    end
    
    subgraph "Experiment Tracking"
        E1["Model Training"]
        E2["Hyperparameter Tuning"]
        E3["Model Registry"]
    end
    
    subgraph "Orchestration"
        O1["Data Pipeline"]
        O2["Training Pipeline"]
        O3["Evaluation Pipeline"]
    end
    
    subgraph "Deployment"
        P1["Web Service"]
        P2["Streaming Service"]
        P3["Batch Prediction"]
    end
    
    subgraph "Monitoring"
        M1["Data Drift Detection"]
        M2["Performance Monitoring"]
        M3["Alerting"]
    end
    
    D1 --> D2
    D2 --> D3
    D3 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> O1
    O1 --> O2
    O2 --> O3
    O3 --> P1
    O3 --> P2
    O3 --> P3
    P1 --> M1
    P2 --> M1
    P3 --> M1
    M1 --> M2
    M2 --> M3
```

Sources: [cohorts/2024/01-intro/homework.ipynb:1-585](), [README.md:52-58]()

## Course Schedule and Timeline

The course typically runs over 9 weeks with the following schedule:

| Week | Module | Content | Deliverable |
|------|--------|---------|-------------|
| 1 | Introduction | MLOps concepts, environment setup | Homework 1 |
| 2 | Experiment Tracking | MLflow, experiment management | Homework 2 |
| 3 | Orchestration | Prefect/Mage, ML pipelines | Homework 3 |
| 4 | Deployment | Web services, streaming, batch | Homework 4 |
| 5 | Monitoring | Evidently, Grafana, PostgreSQL | Homework 5 |
| 6 | Best Practices | Testing, CI/CD, Terraform | Homework 6 |
| 7-9 | Final Project | End-to-end implementation | Project & Peer Review |

Sources: [README.md:39-95](), [cohorts/2024/README.md:1-41]()

## Learning Outcomes

By the end of the course, you will be able to:

1. **Design and implement** end-to-end ML systems
2. **Track and manage** ML experiments systematically
3. **Orchestrate** ML workflows and pipelines
4. **Deploy** ML models using various strategies
5. **Monitor** model performance and detect issues
6. **Apply** software engineering best practices to ML
7. **Build** production-ready ML systems

Sources: [README.md:5-11]()

## Getting Help

For assistance during the course:
- Join the `#course-mlops-zoomcamp` channel on DataTalks.Club Slack
- Check the FAQ document
- Review guidelines for asking questions
- Participate in community discussions

For more details on community resources, see [Community and Resources](#1.3).

Sources: [README.md:96-105](), [asking-questions.md:1-19]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-intro/README.md](01-intro/README.md)
- [01-intro/images/thumbnail-1-02-1.jpeg](01-intro/images/thumbnail-1-02-1.jpeg)
- [01-intro/images/thumbnail-1-02.jpg](01-intro/images/thumbnail-1-02.jpg)
- [01-intro/meta.json](01-intro/meta.json)
- [cohorts/2023/01-intro/homework.md](cohorts/2023/01-intro/homework.md)
- [generate/generate_pages.ipynb](generate/generate_pages.ipynb)

</details>



This page provides instructions for setting up the development environment needed for the MLOps Zoomcamp course. We'll cover the two primary setup options: GitHub Codespaces for a pre-configured cloud environment, or manual setup on your own machine or virtual machine.

## Purpose and Scope

This document covers the initial environment configuration required to run the exercises and projects throughout the MLOps Zoomcamp. It focuses on installing the necessary software components for ML development, including Anaconda Python, Docker, and their dependencies. For information about training ML models with the NYC Taxi dataset, see [NYC Taxi Duration Case Study](#9).

## MLOps Environment Components

The following diagram shows the key components that make up the development environment:

```mermaid
graph TD
    subgraph "MLOps Development Environment"
        A["Anaconda Python 2022.05"] --> B["Python Libraries"]
        B --> B1["scikit-learn (ML Models)"]
        B --> B2["pandas (Data Processing)"]
        B --> B3["MLflow (Experiment Tracking)"]
        B --> B4["prefect/mage (Orchestration)"]
        B --> B5["Flask (Deployment)"]
        B --> B6["evidently (Monitoring)"]
        
        C["Docker Engine"] --> D["Docker Compose Plugin"]
        E["Development Environment"] --> A
        E --> C
        
        F["Jupyter Notebooks"] --> G["duration-prediction.ipynb"]
        A --> F
        
        H["NYC Taxi Dataset"] --> G
        H --> H1["yellow_tripdata_2022-01.parquet"]
        H --> H2["yellow_tripdata_2022-02.parquet"]
    end
```

Sources:
- [01-intro/README.md:37-42]()
- [01-intro/meta.json:1-38]()

## Setup Options

You can set up your environment in two ways:

```mermaid
flowchart TD
    subgraph "Environment Setup Options"
        A["Option 1: GitHub Codespaces"] --> B["Pre-configured Cloud Environment"]
        
        C["Option 2: Manual Setup"] --> D["Installation Steps"]
        C1["AWS EC2 VM"] --> C
        C2["Local Machine"] --> C
        C3["Other Cloud VMs"] --> C
    end
    
    subgraph "Manual Setup Process"
        D --> D1["1. Install Anaconda Python"]
        D1 --> D2["2. Update System Packages"]
        D2 --> D3["3. Install Docker & Docker Compose"]
        D3 --> D4["4. Configure Docker Permissions"]
        D4 --> D5["5. Verify with Docker Hello World"]
    end
    
    B --> E["Ready-to-use Environment"]
    D5 --> E
```

Sources:
- [01-intro/README.md:12-33]()

## Option 1: GitHub Codespaces Setup

GitHub Codespaces provides a pre-configured cloud development environment with all necessary tools already installed.

### Steps:
1. Watch the GitHub Codespaces setup tutorial video referenced in [01-intro/README.md:16-17]()
2. Follow the instructions to create a Codespace for the repository
3. Access the environment directly from your browser

**Advantages:**
- No local installation required
- Pre-configured with all dependencies
- Consistent environment across all users
- Accessible from any device with a web browser

Sources:
- [01-intro/README.md:15-18]()
- [01-intro/images/thumbnail-1-02-1.jpeg]()

## Option 2: Manual Setup

You can set up the environment manually on an AWS EC2 instance, your local machine, or another cloud platform.

**Note:** While the instructions reference AWS, you can follow the same steps for setting up your local environment. Linux is the recommended development environment.

### Prerequisites:
- A machine with internet access
- Administrator/sudo privileges
- Basic command line knowledge

### Step 1: Install Anaconda Python

```bash
wget https://repo.anaconda.com/archive/Anaconda3-2022.05-Linux-x86_64.sh
bash Anaconda3-2022.05-Linux-x86_64.sh
```

Follow the installation prompts and accept the default options when asked.

### Step 2: Update System Packages

```bash
sudo apt update
```

### Step 3: Install Docker and Docker Compose

Follow the instructions for installing Docker using the repository:

```bash
# Add Docker's official GPG key
sudo apt-get update
sudo apt-get install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add the repository to Apt sources
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update

# Install Docker packages
sudo apt-get install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### Step 4: Configure Docker Permissions

To run Docker without needing `sudo`:

```bash
sudo groupadd docker
sudo usermod -aG docker $USER
```

You may need to log out and log back in for these changes to take effect.

### Step 5: Verify the Setup

Verify that Docker is correctly installed and configured:

```bash
docker run hello-world
```

If successful, you'll see a "Hello from Docker!" message.

Sources:
- [01-intro/README.md:23-86]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Docker permission denied error | Restart your machine or run `sudo dockerd` |
| Private key permission error | Run `chmod 400 name-of-your-private-key-file.pem` |
| Docker installation fails | Check the [official Docker documentation](https://docs.docker.com/engine/install/ubuntu/) |

Sources:
- [01-intro/README.md:85-92]()

## Alternative Environment Setups

The community has contributed guides for various platforms:

| Platform | Guide Reference |
|----------|----------------|
| macOS | [01-intro/README.md:138]() |
| GCP | [01-intro/README.md:142]() |
| Microsoft Azure | [01-intro/README.md:143]() |
| GCP with pyenv | [01-intro/README.md:144]() |
| Deploifai (AWS/Azure/GCP) | [01-intro/README.md:151]() |

Sources:
- [01-intro/README.md:136-151]()

## Next Steps

After setting up your environment, you can proceed to:

1. Note that the NYC taxi data is now in parquet format, not CSV. See the video referenced in [01-intro/README.md:96-98]() for information on reading parquet data.
2. Explore the training of a ride duration prediction model using the notebook referenced in [01-intro/README.md:106]()
3. Continue with the course modules

Sources:
- [01-intro/README.md:94-107]()
- [01-intro/meta.json:17-20]()

---

# Page: Community and Resources

# Community and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/README.md](02-experiment-tracking/README.md)
- [03-orchestration/README.md](03-orchestration/README.md)
- [README.md](README.md)
- [asking-questions.md](asking-questions.md)
- [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)
- [cohorts/2023/02-experiment-tracking/wandb.md](cohorts/2023/02-experiment-tracking/wandb.md)
- [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)
- [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [images/mlops-world.png](images/mlops-world.png)
- [images/prefect.png](images/prefect.png)

</details>



This document outlines the communication channels, support mechanisms, and learning resources available to MLOps Zoomcamp participants. It covers how to effectively engage with the community, how to seek technical assistance, and what supplementary materials are available. For information about the course structure and curriculum, refer to [Course Structure and Syllabus](#1.1).

Sources: [README.md:17-24](), [README.md:96-105]()

## Communication Ecosystem

The MLOps Zoomcamp leverages multiple platforms that form an integrated learning and support network:

### Communication Platforms Diagram

```mermaid
graph TD
    A["Participant"] --> B["#course-mlops-zoomcamp"]
    A --> C["DataTalksClub/mlops-zoomcamp"]
    A --> D["YouTube Course Playlist"]
    A --> E["Telegram @dtc_courses"]
    
    B --> F["Peer Support Threads"]
    B --> G["Instructor Guidance"]
    
    C --> H["Module Directories"]
    C --> I["Homework Templates"]
    C --> J["Reference Implementations"]
    
    D --> K["Video Lectures"]
    D --> L["Workshop Recordings"]
    
    E --> M["Course Announcements"]
    E --> N["Deadline Notifications"]
```

### Platform Links and Resources

| Platform | Identifier | Primary Function |
|----------|------------|------------------|
| Slack | `#course-mlops-zoomcamp` | Technical discussions and troubleshooting |
| GitHub | `DataTalksClub/mlops-zoomcamp` | Course materials and code repository |
| YouTube | Playlist `PL3MmuxUbc_hIUISrluw_A7wDSmfOhErJK` | Video lectures and demonstrations |
| Telegram | `@dtc_courses` | Course announcements and updates |
| Google Doc | FAQ document | Common issues and solutions |

Sources: [README.md:17-24](), [README.md:96-105](), [asking-questions.md:1-5]()

## Repository Structure and Resources

The GitHub repository contains all code and documentation needed for the course:

### Repository Components Diagram

```mermaid
graph TD
    A["DataTalksClub/mlops-zoomcamp"] --> B["Module Directories"]
    A --> C["cohorts/YYYY/"]
    
    B --> D["01-intro/"]
    B --> E["02-experiment-tracking/"]
    B --> F["03-orchestration/"]
    B --> G["04-deployment/"]
    B --> H["05-monitoring/"]
    B --> I["06-best-practices/"]
    B --> J["07-project/"]
    
    E --> K["mlflow Examples"]
    E --> L["wandb Workshop Materials"]
    
    F --> M["prefect_workflows/"]
    F --> N["mage_implementations/"]
    
    G --> O["web_service/"]
    G --> P["streaming/"]
    G --> Q["batch/"]
    
    H --> R["evidently_service/"]
    H --> S["grafana_dashboards/"]
    
    C --> T["Homework Templates"]
    C --> U["Solution Code"]
    C --> V["Project Requirements"]
```

Sources: [README.md:40-95](), [02-experiment-tracking/README.md:1-94](), [03-orchestration/README.md:1-14](), [cohorts/2023/README.md:1-42]()

## Technical Support Protocol

When encountering implementation issues or technical questions, follow this structured approach:

### Question Resolution Workflow

```mermaid
sequenceDiagram
    participant "Student" as S
    participant "FAQ" as F
    participant "SlackChannel" as SC
    participant "Community" as C
    
    S->>F: Check existing solutions
    alt Solution exists
        F->>S: Apply documented solution
    else New issue
        S->>SC: Post concise problem statement
        S->>SC: Add details in thread (error logs, code)
        SC->>C: Alert community members
        C->>S: Provide technical assistance
        S->>F: Contribute solution if applicable
    end
```

### Technical Question Guidelines

When posting questions in the Slack channel:

1. **Check the FAQ first** before posting a new question
2. **Use threads** for detailed error messages to keep discussions organized
3. **Format code** with triple backticks:
   ```python
   # Python code example
   ```
4. **Share terminal errors** as text rather than screenshots
5. **Include environment details** such as OS, Python version, and package versions
6. **Reference specific course sections** using module numbers

Sources: [asking-questions.md:1-18](), [README.md:96-105]()

## Learning Resources Map

The course provides a comprehensive set of technical resources across multiple systems:

### Technical Resources Diagram

```mermaid
graph TD
    A["MLOps Zoomcamp Resources"] --> B["NYC Taxi Reference Implementation"]
    A --> C["Tool Integration Documentation"]
    
    B --> D["Data Preprocessing (prepare.py)"]
    B --> E["Model Training (train.py)"]
    B --> F["Experiment Tracking (MLflow)"]
    B --> G["Workflow Orchestration (prefect_example.py)"]
    B --> H["Deployment Services (predict.py, serve.py)"]
    B --> I["Monitoring Setup (evidently_service)"]
    
    C --> J["MLflow Integration (02-experiment-tracking/)"]
    C --> K["Prefect/Mage Workflows (03-orchestration/)"]
    C --> L["Deployment Methods (04-deployment/)"]
    C --> M["Monitoring Configuration (05-monitoring/)"]
    C --> N["Infrastructure as Code (06-best-practices/)"]
```

### Key Resources

| Resource Type | Location | Technical Content |
|---------------|----------|-------------------|
| FAQ | Google Doc | Troubleshooting guides and solutions |
| Module READMEs | `XX-module-name/README.md` | Component-specific documentation |
| Participant Notes | Listed in module READMEs | Alternative implementations and tips |
| Reference Code | `cohorts/YYYY/module-number/` | Working implementations |
| Workshop Materials | `cohorts/YYYY/module-number/` | Special topic implementations |

Sources: [README.md:40-95](), [02-experiment-tracking/README.md:72-94](), [cohorts/2023/README.md:1-42]()

## Community Contributions

The MLOps Zoomcamp benefits from contributions by participants:

### Contribution Types

1. **Module Notes**: Implementation details and alternative approaches
2. **Extended Implementations**: Enhanced examples with additional features
3. **Troubleshooting Guides**: Solutions to common technical issues
4. **Integration Documentation**: Connecting different MLOps components

### Contribution Process

To share your technical contributions:

1. Format with clear code examples and documentation
2. Submit a pull request to add notes to the appropriate module's README
3. Include any supporting code in a personal GitHub repository
4. Reference your contribution in Slack for visibility

Sources: [02-experiment-tracking/README.md:72-94](), [cohorts/2022/05-monitoring/README.md:51-56]()

## Instructor Support

The course is led by technical specialists who maintain different aspects of the MLOps ecosystem:

| Instructor | Technical Domains | Communication Channels |
|------------|-------------------|------------------------|
| Alexey Grigorev | Overall architecture, integration | Slack, GitHub issues |
| Cristian Martinez | Experiment tracking, model management | Slack discussions |
| Emeli Dral | Model monitoring, data quality | Monitoring discussions |

Sources: [README.md:106-111]()

## Cohort-Specific Resources

Each course cohort has dedicated resources tailored to that run:

| Resource Type | Location | Purpose |
|---------------|----------|---------|
| Cohort Schedule | `cohorts/YYYY/README.md` | Module timeline and deadlines |
| Homework Solutions | `cohorts/YYYY/module-number/` | Reference implementations |
| Project Guidelines | `cohorts/YYYY/07-project/` | Final project specifications |
| Peer Review System | Google Spreadsheet (cohort-specific) | Project evaluation framework |

For your specific cohort materials, refer to [Cohort Information](#10).

Sources: [cohorts/2023/README.md:1-42](), [cohorts/2023/07-project/README.md:1-61](), [cohorts/2023/02-experiment-tracking/wandb.md:1-162](), [cohorts/2023/05-monitoring/homework.md:1-80]()

---

# Page: Module 1: Introduction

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

# Page: Module 2: Experiment Tracking

# Module 2: Experiment Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)

</details>



This module covers experiment tracking in machine learning workflows, focusing on MLflow as the primary tool. Experiment tracking is crucial for maintaining organized records of ML experiments, allowing for reproducibility, collaboration, and model management.

## What is Experiment Tracking?

Experiment tracking is the process of recording all relevant information from machine learning experiments, including:

- Parameters used for training
- Metrics measuring model performance
- Model artifacts (the trained models)
- Dataset versions
- Code versions or environment details

In ML development, we typically experiment with different features, algorithms, and hyperparameters. Without proper tracking, it becomes nearly impossible to reproduce results or compare experiments effectively.

```mermaid
flowchart TD
    A["ML Experiment"] --> B["Parameters"]
    A --> C["Metrics"]
    A --> D["Model Artifacts"]
    A --> E["Dataset Versions"]
    A --> F["Code/Environment"]
    
    B --> G["Experiment Tracking System"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["Reproducibility"]
    G --> I["Collaboration"]
    G --> J["Model Comparison"]
    G --> K["Model Management"]
```

Sources: [02-experiment-tracking/meta.json](), [02-experiment-tracking/duration-prediction.ipynb]()

## MLflow Overview

MLflow is an open-source platform for managing the machine learning lifecycle, including experimentation, reproducibility, deployment, and a central model registry. In this module, we focus primarily on MLflow's tracking and model registry components.

### Key Components of MLflow

MLflow consists of four primary components:

1. **MLflow Tracking**: Records and queries experiments (parameters, metrics, artifacts, etc.)
2. **MLflow Projects**: Packages ML code in a reproducible format
3. **MLflow Models**: Manages and deploys models from various ML libraries
4. **MLflow Model Registry**: Centralized model store, manages model lifecycle stages

```mermaid
flowchart LR
    A["ML Code"] --> B["MLflow Tracking"]
    B --> C["Backend Store\n(SQLite/PostgreSQL)"]
    B --> D["Artifact Store\n(Local/S3)"]
    B --> E["MLflow UI"]
    
    F["Model Development"] --> B
    B --> G["Model Registry"]
    G --> H["Model Staging"]
    G --> I["Model Production"]
    G --> J["Model Archive"]
    
    classDef focus stroke-width:3px
    class B,G focus
```

Sources: [02-experiment-tracking/duration-prediction.ipynb](), [02-experiment-tracking/model-registry.ipynb]()

## MLflow Implementation

To use MLflow for experiment tracking, you need to set up the tracking URI, create or set experiments, and use a context manager to log parameters, metrics, and artifacts.

### Basic Setup

```python
import mlflow

# Set the tracking URI (could be local file/database or remote server)
mlflow.set_tracking_uri("sqlite:///mlflow.db")

# Create or set an experiment
mlflow.set_experiment("nyc-taxi-experiment")

# Start a run and log information
with mlflow.start_run():
    # Log parameters
    mlflow.log_param("alpha", 0.1)
    
    # Train model
    model = Model(alpha=0.1)
    model.fit(X_train, y_train)
    
    # Log metrics
    mlflow.log_metric("rmse", calculate_rmse(model, X_val, y_val))
    
    # Log artifacts
    mlflow.log_artifact("models/model.bin", artifact_path="models_pickle")
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:84-259]()

### Tracking Components

MLflow's tracking functionality uses:

1. **Backend Store**: Database for storing parameters, metrics, tags, and artifacts metadata
2. **Artifact Store**: Storage location for artifacts (models, plots, etc.)
3. **Tracking Server**: Optional server for remote access to tracking data

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb]()

## NYC Taxi Duration Prediction Example

The main example in this module uses the NYC Green Taxi dataset to predict trip duration. The workflow demonstrates experiment tracking with MLflow.

```mermaid
flowchart TD
    A["Load NYC Taxi Data"] --> B["Preprocess Data\n(Handle dates, filter durations)"]
    B --> C["Feature Engineering\n(PU_DO categorical feature)"]
    C --> D["Train Models\n(Linear, Lasso, Ridge, XGBoost)"]
    D --> E["Hyperparameter Optimization\n(hyperopt)"]
    D & E --> F["Log with MLflow\n(parameters, metrics, models)"]
    F --> G["Compare Models"]
    G --> H["Register Best Model"]
    
    subgraph "MLflow Tracking"
    F
    G
    H
    end
```

The example implements these steps:

1. **Data Loading**: Load green taxi trip data (January for training, February for validation)
2. **Preprocessing**: Convert datetimes, calculate duration, filter trips between 1-60 minutes
3. **Feature Engineering**: Create categorical features from pickup/dropoff locations
4. **Model Training**: Train multiple models (Linear Regression, Lasso, Ridge, XGBoost)
5. **Experiment Tracking**: Log all experiments with MLflow
6. **Hyperparameter Optimization**: Use hyperopt to find optimal parameters for XGBoost
7. **Model Comparison**: Compare models based on RMSE

Sources: [02-experiment-tracking/duration-prediction.ipynb:99-324]()

## MLflow Deployment Scenarios

The module covers three different MLflow deployment scenarios, each suited for different team configurations.

### Scenario Comparison

| Scenario | Description | Tracking Server | Backend Store | Artifact Store | Use Case |
|----------|-------------|----------------|--------------|---------------|----------|
| 1 | Single Data Scientist | No | Local Filesystem | Local Filesystem | ML Competitions, Individual Projects |
| 2 | Cross-functional Team | Yes, Local | SQLite Database | Local Filesystem | Small Teams, Internal Projects |
| 3 | Multiple Data Scientists | Yes, Remote (EC2) | PostgreSQL | S3 Bucket | Larger Teams, Collaborative Projects |

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb]()

### Scenario 1: Single Data Scientist

In this simplest setup, a data scientist works locally without a tracking server:

- Tracking URI: Default local directory (`./mlruns`)
- Backend store: Local filesystem
- Artifact store: Local filesystem
- Access to experiments: Through local `mlflow ui` command

Key code example:
```python
# No explicit set_tracking_uri call needed
mlflow.set_experiment("my-experiment-1")

with mlflow.start_run():
    # Log parameters, metrics, and model
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:22-75]()

### Scenario 2: Cross-functional Team

In this setup, a team uses a local tracking server with a SQLite database:

- Tracking URI: Local server (`http://127.0.0.1:5000`)
- Backend store: SQLite database
- Artifact store: Local filesystem
- Access to experiments: Through local tracking server URL

Launch tracking server:
```bash
mlflow server --backend-store-uri sqlite:///backend.db
```

Client code:
```python
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("my-experiment-1")
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:30-77]()

### Scenario 3: Multiple Data Scientists

This setup uses remote infrastructure for team collaboration:

- Tracking URI: Remote server on EC2 (`http://<EC2_PUBLIC_DNS>:5000`)
- Backend store: PostgreSQL database
- Artifact store: S3 bucket
- Access to experiments: Through remote tracking server URL

Launch the remote tracking server:
```bash
mlflow server -h 0.0.0.0 -p 5000 --backend-store-uri postgresql://DB_USER:DB_PASSWORD@DB_ENDPOINT:5432/DB_NAME --default-artifact-root s3://S3_BUCKET_NAME
```

Client code:
```python
os.environ["AWS_PROFILE"] = "" # AWS profile
TRACKING_SERVER_HOST = "" # EC2 public DNS
mlflow.set_tracking_uri(f"http://{TRACKING_SERVER_HOST}:5000")
```

Sources: [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:24-31](), [02-experiment-tracking/mlflow_on_aws.md:72-76]()

## AWS Setup for MLflow

For the third scenario, MLflow can be set up on AWS with these components:

1. **EC2 Instance**: Hosts the MLflow tracking server
2. **S3 Bucket**: Stores the artifacts (models, plots)
3. **PostgreSQL Database**: Serves as the backend store for experiments

```mermaid
flowchart TD
    A["Client ML Code"] --> B["MLflow Tracking\nServer on EC2"]
    B --> C["PostgreSQL RDS\n(Backend Store)"]
    B --> D["S3 Bucket\n(Artifact Store)"]
    B --> E["MLflow UI\nAccessed via HTTP"]
    
    F["Setup Steps"] --> G["1. Create EC2 Instance"]
    F --> H["2. Create S3 Bucket"]
    F --> I["3. Create PostgreSQL DB"]
    F --> J["4. Configure Security"]
    F --> K["5. Launch Server"]
```

The setup process involves:

1. Creating an AWS account
2. Launching an EC2 instance (e.g., t2.micro with Amazon Linux)
3. Setting up security groups for SSH (port 22) and HTTP (port 5000)
4. Creating an S3 bucket for artifacts
5. Setting up a PostgreSQL database in RDS
6. Configuring the database security group to allow connections from EC2
7. Connecting to EC2 and installing dependencies
8. Launching the MLflow server

Sources: [02-experiment-tracking/mlflow_on_aws.md:1-83]()

## Model Registry

The MLflow Model Registry provides a centralized repository for managing the full lifecycle of MLflow models.

```mermaid
flowchart TD
    A["Experiment Tracking"] --> B["Model Registry"]
    
    B --> C["None Stage\n(Initial Registration)"]
    C --> D["Staging Stage\n(Testing/Validation)"]
    D --> E["Production Stage\n(Deployment Ready)"]
    D & E --> F["Archived Stage\n(No Longer Active)"]
    
    G["Model Workflows"] --> H["Register Model\n(from experiment run)"]
    G --> I["Transition Stages"]
    G --> J["Add Descriptions/Tags"]
    G --> K["Compare Versions"]
    G --> L["Load Model for Inference"]
```

### Working with the Model Registry

1. **Register a model** from an experiment run:
```python
run_id = "b8904012c84343b5bf8ee72aa8f0f402"
model_uri = f"runs:/{run_id}/model"
mlflow.register_model(model_uri=model_uri, name="nyc-taxi-regressor")
```

2. **Transition model stages**:
```python
client = MlflowClient(tracking_uri=MLFLOW_TRACKING_URI)
client.transition_model_version_stage(
    name="nyc-taxi-regressor",
    version=4,
    stage="Staging",
    archive_existing_versions=False
)
```

3. **Compare model versions** on test data:
```python
def test_model(name, stage, X_test, y_test):
    model = mlflow.pyfunc.load_model(f"models:/{name}/{stage}")
    y_pred = model.predict(X_test)
    return {"rmse": mean_squared_error(y_test, y_pred, squared=False)}

# Compare Staging vs Production
test_model(name=model_name, stage="Production", X_test=X_test, y_test=y_test)
test_model(name=model_name, stage="Staging", X_test=X_test, y_test=y_test)
```

Sources: [02-experiment-tracking/model-registry.ipynb:181-223](), [02-experiment-tracking/model-registry.ipynb:232-242](), [02-experiment-tracking/model-registry.ipynb:332-336]()

## Module Requirements

The Python packages required for this module include:

- mlflow
- jupyter
- scikit-learn
- pandas
- seaborn
- hyperopt
- xgboost
- fastparquet
- boto3 (for AWS integration)

Sources: [02-experiment-tracking/requirements.txt:1-9]()

## Summary

In this module, you learned how to:

1. Set up MLflow for experiment tracking in different scenarios
2. Log parameters, metrics, and artifacts with MLflow
3. Implement a complete workflow for the NYC taxi duration prediction problem
4. Use hyperparameter optimization with MLflow
5. Work with the MLflow Model Registry to manage model lifecycle
6. Configure MLflow on AWS for team collaboration

The next module ([Module 3: Orchestration](#4)) will build on these concepts by showing how to orchestrate ML workflows using tools like Prefect or Mage.

---

# Page: MLflow Implementation

# MLflow Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)
- [cohorts/2024/02-experiment-tracking/homework.md](cohorts/2024/02-experiment-tracking/homework.md)
- [cohorts/2024/02-experiment-tracking/homework/hpo.py](cohorts/2024/02-experiment-tracking/homework/hpo.py)
- [cohorts/2024/02-experiment-tracking/homework/preprocess_data.py](cohorts/2024/02-experiment-tracking/homework/preprocess_data.py)
- [cohorts/2024/02-experiment-tracking/homework/register_model.py](cohorts/2024/02-experiment-tracking/homework/register_model.py)
- [cohorts/2024/02-experiment-tracking/homework/train.py](cohorts/2024/02-experiment-tracking/homework/train.py)

</details>



This page documents the implementation and usage of MLflow for experiment tracking and model management within the MLOps Zoomcamp course. It covers how to configure MLflow for different scenarios, track experiments, log model artifacts, and use the model registry to manage model versions.

For information about orchestration tools that might use MLflow-tracked models, see [Orchestration](#4).

## Overview of MLflow in the MLOps Workflow

MLflow serves as the experiment tracking and model registry component in the MLOps workflow. It enables data scientists to track experiments, compare model versions, and manage the model lifecycle from development to deployment.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["NYC Taxi Data"] --> B["Feature Engineering"]
    end

    subgraph "MLflow Implementation"
        C["Experiment Tracking"] --> D["Parameter Logging"]
        C --> E["Metric Logging"]
        C --> F["Artifact Storage"]
        G["Model Registry"] --> H["Version Control"]
        G --> I["Stage Transitions"]
        G --> J["Model Retrieval"]
    end

    subgraph "Deployment"
        K["Model Serving"] --> L["Web Service"]
        K --> M["Batch Prediction"]
    end

    B --> C
    F --> G
    J --> K
```

Sources: 
- [02-experiment-tracking/duration-prediction.ipynb:84-90]()
- [02-experiment-tracking/model-registry.ipynb:15-33]()

## MLflow Components and Setup Options

The implementation supports three primary MLflow deployment scenarios, each with different configurations for the tracking server, backend store, and artifact store.

```mermaid
flowchart LR
    A["MLflow Implementation"] --> B["Tracking Server"]
    A --> C["Backend Store"]
    A --> D["Artifact Store"]

    B --> B1["None (Local)"]
    B --> B2["Local Server"]
    B --> B3["Remote Server (AWS)"]

    C --> C1["Local Filesystem"]
    C --> C2["SQLite Database"]
    C --> C3["PostgreSQL Database"]

    D --> D1["Local Filesystem"]
    D --> D2["S3 Bucket"]

    subgraph "Scenario 1: Single Data Scientist"
        B1 & C1 & D1
    end

    subgraph "Scenario 2: Cross-Functional Team"
        B2 & C2 & D1
    end

    subgraph "Scenario 3: Multiple Teams"
        B3 & C3 & D2
    end
```

Sources:
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:7-14]()
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:7-19]()
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:7-16]()

## Experiment Tracking Implementation

### Setting Up MLflow

The setup process varies depending on the deployment scenario:

#### Local Development Setup

For individual data science work, MLflow can be used without a tracking server, storing all information locally:

```python
import mlflow

# Default tracking URI uses local filesystem
print(f"tracking URI: '{mlflow.get_tracking_uri()}'")

# Create or set an experiment
mlflow.set_experiment("my-experiment-1")
```

Sources:
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:22-32]()

#### Team Setup with Local Server

For team development, a local MLflow server can be launched with a SQLite backend:

```python
import mlflow

# Connect to local tracking server
mlflow.set_tracking_uri("http://127.0.0.1:5000")
```

Server launch command:
```bash
mlflow server --backend-store-uri sqlite:///backend.db
```

Sources:
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:17-31]()
- [cohorts/2024/02-experiment-tracking/homework.md:76-92]()

#### Production Setup with Remote Server

For production environments, MLflow can be configured with a remote tracking server, PostgreSQL backend, and S3 artifact store:

```python
import mlflow
import os

# AWS configuration
os.environ["AWS_PROFILE"] = "your-aws-profile"

# Connect to remote tracking server
TRACKING_SERVER_HOST = "ec2-instance-public-dns"
mlflow.set_tracking_uri(f"http://{TRACKING_SERVER_HOST}:5000")
```

Server launch command:
```bash
mlflow server -h 0.0.0.0 -p 5000 --backend-store-uri postgresql://DB_USER:DB_PASSWORD@DB_ENDPOINT:5432/DB_NAME --default-artifact-root s3://S3_BUCKET_NAME
```

Sources:
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:24-31]()
- [02-experiment-tracking/mlflow_on_aws.md:73-76]()

### Tracking Experiments and Runs

#### Starting and Managing Runs

Experiments and runs are organized hierarchically in MLflow:

```mermaid
graph TD
    A["MLflow Tracking Server"] --> B["Experiment 1: NYC Taxi"]
    A --> C["Experiment 2: Hyperopt"]
    
    B --> D["Run 1: Linear Regression"]
    B --> E["Run 2: Lasso Regression"]
    B --> F["Run 3: XGBoost"]
    
    D --> G["Parameters: alpha=0.1"]
    D --> H["Metrics: RMSE=6.58"]
    D --> I["Artifacts: model.pkl"]
    
    subgraph "Model Registry"
        J["Model: nyc-taxi-regressor"]
        J --> K["Version 1: Staging"]
        J --> L["Version 2: Production"]
        J --> M["Version 3: None"]
    end
    
    I -.-> J
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:85-89]()
- [02-experiment-tracking/model-registry.ipynb:93-100]()

The primary mechanism for tracking experiments in MLflow is through the use of runs:

```python
# Set up experiment
mlflow.set_experiment("nyc-taxi-experiment")

# Start a new run
with mlflow.start_run():
    # Model training code here
    # ...
    
    # Logging happens within this context
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:84-89]()
- [02-experiment-tracking/duration-prediction.ipynb:243-259]()

#### Logging Parameters, Metrics, and Artifacts

MLflow provides functions to log different types of data:

1. **Parameters**: Configuration values for the model
   ```python
   # Log single parameter
   mlflow.log_param("alpha", 0.1)
   
   # Log multiple parameters
   params = {"C": 0.1, "random_state": 42}
   mlflow.log_params(params)
   ```

2. **Metrics**: Performance measurements
   ```python
   # Log a metric (e.g., RMSE)
   rmse = mean_squared_error(y_val, y_pred, squared=False)
   mlflow.log_metric("rmse", rmse)
   ```

3. **Artifacts**: Files associated with the run
   ```python
   # Log a model
   mlflow.sklearn.log_model(lr, artifact_path="models")
   
   # Log a local file
   mlflow.log_artifact(local_path="models/lin_reg.bin", artifact_path="models_pickle")
   ```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:245-259]()
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:67-75]()

### Auto-logging

MLflow provides auto-logging capabilities to automatically track parameters, metrics, and models:

```python
# Enable auto-logging for sklearn
mlflow.sklearn.autolog()

# For XGBoost
mlflow.xgboost.autolog()

# General autolog for multiple libraries
mlflow.autolog()
```

This is particularly useful in the homework assignments where students implement auto-logging for random forest models.

Sources:
- [cohorts/2024/02-experiment-tracking/homework.md:61-65]()
- [cohorts/2024/02-experiment-tracking/homework/register_model.py:17]()

## Model Registry Implementation

The model registry provides a centralized repository for managing the full lifecycle of MLflow models.

### Model Registration

Models can be registered from successful runs:

```python
# Get run ID of the best model
run_id = "b8904012c84343b5bf8ee72aa8f0f402"

# Register the model
model_uri = f"runs:/{run_id}/model"
mlflow.register_model(model_uri=model_uri, name="nyc-taxi-regressor")
```

Sources:
- [02-experiment-tracking/model-registry.ipynb:180-183]()
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:122-126]()

### Model Versioning and Stage Transitions

The model registry supports different stages for models (None, Staging, Production) to track their status in the deployment lifecycle:

```python
# Transition a model version to a new stage
client.transition_model_version_stage(
    name="nyc-taxi-regressor",
    version=4,
    stage="Staging",
    archive_existing_versions=False
)

# Add description to a model version
client.update_model_version(
    name="nyc-taxi-regressor",
    version=4,
    description="Model promoted to staging after validation"
)
```

Sources:
- [02-experiment-tracking/model-registry.ipynb:233-240]()
- [02-experiment-tracking/model-registry.ipynb:259-267]()

### Comparing Model Versions

The model registry facilitates comparison of different model versions to determine which should be promoted to production:

```python
# Load models from registry for testing
staging_model = mlflow.pyfunc.load_model(f"models:/nyc-taxi-regressor/Staging")
production_model = mlflow.pyfunc.load_model(f"models:/nyc-taxi-regressor/Production")

# Make predictions with each model
staging_pred = staging_model.predict(X_test)
production_pred = production_model.predict(X_test)

# Compare performance
staging_rmse = mean_squared_error(y_test, staging_pred, squared=False)
production_rmse = mean_squared_error(y_test, production_pred, squared=False)
```

Sources:
- [02-experiment-tracking/model-registry.ipynb:331-335]()
- [02-experiment-tracking/model-registry.ipynb:421-475]()

## Example Implementation: NYC Taxi Duration Prediction

The primary example in the codebase uses MLflow to track experiments for predicting NYC taxi trip durations.

```mermaid
graph TD
    A["Data Preparation"] --> B["Read NYC Taxi CSV Files"]
    B --> C["Feature Engineering"]
    C --> D["Train/Val Split"]
    
    D --> E["Model Training"]
    E --> F["LinearRegression"]
    E --> G["Lasso"]
    E --> H["XGBoost"]
    
    subgraph "MLflow Tracking"
        I["Track Experiments"]
        I --> J["Log Parameters"]
        I --> K["Log Metrics: RMSE"]
        I --> L["Log Models"]
    end
    
    F & G & H --> I
    
    L --> M["Model Registry"]
    M --> N["Compare Versions"]
    N --> O["Promote Best Model"]
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:97-114]()
- [02-experiment-tracking/duration-prediction.ipynb:243-259]()
- [02-experiment-tracking/model-registry.ipynb:179-184]()

### Feature Engineering and Preprocessing

```python
def read_dataframe(filename):
    df = pd.read_csv(filename)
    
    # Convert datetime columns
    df.lpep_dropoff_datetime = pd.to_datetime(df.lpep_dropoff_datetime)
    df.lpep_pickup_datetime = pd.to_datetime(df.lpep_pickup_datetime)
    
    # Calculate trip duration in minutes
    df['duration'] = df.lpep_dropoff_datetime - df.lpep_pickup_datetime
    df.duration = df.duration.apply(lambda td: td.total_seconds() / 60)
    
    # Filter outliers
    df = df[(df.duration >= 1) & (df.duration <= 60)]
    
    # Prepare categorical features
    categorical = ['PULocationID', 'DOLocationID']
    df[categorical] = df[categorical].astype(str)
    
    return df
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:99-114]()

### Model Training and Tracking

```python
with mlflow.start_run():
    # Set tags for organization
    mlflow.set_tag("developer", "cristian")
    
    # Log input data paths
    mlflow.log_param("train-data-path", "./data/green_tripdata_2021-01.csv")
    mlflow.log_param("valid-data-path", "./data/green_tripdata_2021-02.csv")
    
    # Log model hyperparameters
    alpha = 0.1
    mlflow.log_param("alpha", alpha)
    
    # Train the model
    lr = Lasso(alpha)
    lr.fit(X_train, y_train)
    
    # Evaluate and log metrics
    y_pred = lr.predict(X_val)
    rmse = mean_squared_error(y_val, y_pred, squared=False)
    mlflow.log_metric("rmse", rmse)
    
    # Log model artifact
    mlflow.log_artifact(local_path="models/lin_reg.bin", artifact_path="models_pickle")
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:243-259]()

## Homework Implementation

The course includes homework assignments that require students to:

1. Install and configure MLflow
2. Preprocess NYC taxi data
3. Train models with autologging
4. Launch tracking server locally
5. Tune hyperparameters and log results
6. Promote the best model to the model registry

```mermaid
graph TD
    A["Install MLflow"] --> B["Preprocess Data"]
    B --> C["Train with Autolog"]
    C --> D["Launch Tracking Server"]
    D --> E["Hyperparameter Tuning"]
    E --> F["Register Best Model"]
    
    subgraph "Preprocessed Files"
        G["dv.pkl"]
        H["train.pkl"]
        I["val.pkl"]
        J["test.pkl"]
    end
    
    B --> G & H & I & J
    
    subgraph "MLflow Artifacts"
        K["Models"]
        L["Metrics"]
        M["Parameters"]
    end
    
    C & E & F --> K & L & M
```

Sources:
- [cohorts/2024/02-experiment-tracking/homework.md:1-142]()
- [cohorts/2024/02-experiment-tracking/homework/preprocess_data.py:73-79]()

### Implementing Hyperparameter Optimization with MLflow

The homework includes implementing hyperparameter optimization using Hyperopt and tracking the results with MLflow:

```python
def objective(params):
    with mlflow.start_run():
        mlflow.set_tag("model", "xgboost")
        mlflow.log_params(params)
        
        # Train the model
        booster = xgb.train(
            params=params,
            dtrain=train,
            num_boost_round=1000,
            evals=[(valid, 'validation')],
            early_stopping_rounds=50
        )
        
        # Make predictions and calculate RMSE
        y_pred = booster.predict(valid)
        rmse = mean_squared_error(y_val, y_pred, squared=False)
        
        # Log the metric
        mlflow.log_metric("rmse", rmse)

    return {'loss': rmse, 'status': STATUS_OK}
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:309-324]()
- [cohorts/2024/02-experiment-tracking/homework/hpo.py:36-43]()

### Registering the Best Model

The final part of the homework involves registering the best model from hyperparameter optimization:

```python
# Select the model with the lowest test RMSE
experiment = client.get_experiment_by_name(EXPERIMENT_NAME)
best_run = client.search_runs(
    experiment_ids=experiment.experiment_id,
    run_view_type=ViewType.ACTIVE_ONLY,
    max_results=1,
    order_by=["metrics.test_rmse ASC"]
)[0]

# Register the best model
mlflow.register_model(
    model_uri=f"runs:/{best_run.info.run_id}/model",
    name="nyc-taxi-best-model"
)
```

Sources:
- [cohorts/2024/02-experiment-tracking/homework/register_model.py:73-77]()
- [cohorts/2024/02-experiment-tracking/homework.md:119-135]()

## Conclusion

The MLflow implementation in the MLOps Zoomcamp provides a comprehensive framework for experiment tracking and model management. It supports various deployment scenarios from local development to production-grade systems, enabling data scientists to track their experiments, compare models, and manage the model lifecycle.

The implementation showcases best practices for using MLflow in a real-world MLOps workflow, as demonstrated through the NYC taxi duration prediction example and structured homework assignments.

---

# Page: Experiment Tracking Homework

# Experiment Tracking Homework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2024/02-experiment-tracking/homework.md](cohorts/2024/02-experiment-tracking/homework.md)
- [cohorts/2024/02-experiment-tracking/homework/hpo.py](cohorts/2024/02-experiment-tracking/homework/hpo.py)
- [cohorts/2024/02-experiment-tracking/homework/preprocess_data.py](cohorts/2024/02-experiment-tracking/homework/preprocess_data.py)
- [cohorts/2024/02-experiment-tracking/homework/register_model.py](cohorts/2024/02-experiment-tracking/homework/register_model.py)
- [cohorts/2024/02-experiment-tracking/homework/train.py](cohorts/2024/02-experiment-tracking/homework/train.py)

</details>



## Purpose and Scope

This document provides detailed instructions for completing the experiment tracking homework assignment in Module 2 of the MLOps Zoomcamp. The homework focuses on implementing MLflow for experiment tracking and model management using the NYC Green Taxi Trip Records dataset. You will learn to set up MLflow, track experiments, optimize hyperparameters, and manage models through the MLflow registry.

For more detailed information about MLflow implementation concepts, see [MLflow Implementation](#3.1).

## Overview of the Homework Tasks

The experiment tracking homework consists of six sequential tasks that build upon each other to create a complete experiment tracking workflow:

```mermaid
flowchart TD
    A["Q1: Install MLflow"] --> B["Q2: Download & Preprocess NYC Taxi Data"]
    B --> C["Q3: Train Model with MLflow Autologging"]
    C --> D["Q4: Launch MLflow Tracking Server"]
    D --> E["Q5: Hyperparameter Optimization"]
    E --> F["Q6: Register Best Model to Registry"]
```

Sources: [cohorts/2024/02-experiment-tracking/homework.md:1-137]()

## Task 1: Installing MLflow

The first task requires setting up MLflow in a dedicated Python environment:

1. Create a separate Python environment (using conda or another tool)
2. Install the MLflow package using pip or conda
3. Verify the installation by running `mlflow --version`
4. Note the version number for answering Q1

```bash
conda create -n mlflow-env python=3.9
conda activate mlflow-env
pip install mlflow
mlflow --version
```

Sources: [cohorts/2024/02-experiment-tracking/homework.md:7-15]()

## Task 2: Data Preparation

This task involves downloading and preprocessing the NYC Green Taxi Trip Records dataset:

1. Download parquet files for January, February, and March 2023 from the NYC TLC website
2. Use the provided `preprocess_data.py` script to prepare the data
3. Identify how many files are created in the output folder for answering Q2

```mermaid
flowchart TD
    A["Download NYC Green Taxi Data (Jan-Mar 2023)"] --> B["preprocess_data.py"]
    B --> C["Data Processing Operations"]
    C --> D1["Create train.pkl (Jan data)"]
    C --> D2["Create val.pkl (Feb data)"]
    C --> D3["Create test.pkl (Mar data)"]
    C --> D4["Create dv.pkl (DictVectorizer)"]
```

The `preprocess_data.py` script performs the following operations:
- Loads the raw parquet files
- Calculates trip duration in minutes
- Filters trips between 1-60 minutes
- Creates feature combinations (PU_DO)
- Fits a DictVectorizer on the training data
- Saves the processed datasets and DictVectorizer to the output folder

Command to run:
```bash
python preprocess_data.py --raw_data_path <TAXI_DATA_FOLDER> --dest_path ./output
```

Sources: [cohorts/2024/02-experiment-tracking/homework.md:19-46](), [cohorts/2024/02-experiment-tracking/homework/preprocess_data.py:1-83]()

## Task 3: Training with MLflow Autologging

In this task, you need to modify the provided `train.py` script to enable MLflow autologging:

1. The script currently trains a RandomForestRegressor on the preprocessed taxi data
2. You need to add MLflow autologging functionality
3. Identify the value of the `min_samples_split` parameter for answering Q3

The key modifications needed in `train.py`:
- Import MLflow: `import mlflow`
- Enable autologging: `mlflow.sklearn.autolog()`
- Wrap the training code with `with mlflow.start_run():`

```mermaid
flowchart TD
    A["load_pickle() loads preprocessed data"] --> B["RandomForestRegressor training"]
    B --> C["Prediction on validation set"]
    C --> D["Calculate RMSE"]
    
    E["MLflow Autologging"] --> |"Automatically tracks"| B
    E --> |"Automatically tracks"| C
    E --> |"Automatically tracks"| D
    
    F["MLflow UI"] --> |"View"| G["Model parameters\nand metrics"]
```

Sources: [cohorts/2024/02-experiment-tracking/homework.md:49-72](), [cohorts/2024/02-experiment-tracking/homework/train.py:1-33]()

## Task 4: MLflow Tracking Server Setup

This task requires setting up a local MLflow tracking server with specific configurations:

1. Launch a tracking server on your local machine
2. Configure it to use SQLite for the backend store
3. Set up an `artifacts` folder for the artifacts store
4. Identify what parameter is needed in addition to `backend-store-uri` for Q4

The tracking server provides:
- A centralized location for experiment tracking
- Access to the model registry
- A web UI for exploring experiments and models

```mermaid
flowchart TD
    A["Python Scripts"] --> B["MLflow Client"]
    B --> C["MLflow Tracking Server\n(localhost:5000)"]
    C --> D["Backend Store\n(SQLite Database)"]
    C --> E["Artifact Store\n(artifacts folder)"]
    F["MLflow UI"] --> G["Experiments View"]
    F --> H["Runs View"]
    F --> I["Model Registry"]
    G & H & I --> C
```

Command to launch the server:
```bash
mlflow server --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./artifacts
```

Sources: [cohorts/2024/02-experiment-tracking/homework.md:75-91]()

## Task 5: Hyperparameter Optimization

In this task, you need to modify the `hpo.py` script to log metrics during hyperparameter optimization:

1. The script uses `hyperopt` to tune RandomForestRegressor hyperparameters
2. You need to add MLflow logging within the `objective` function
3. Identify the best validation RMSE achieved for Q5

The `hpo.py` script:
- Uses the Tree-structured Parzen Estimator (TPE) algorithm from hyperopt
- Searches through a space of hyperparameters for RandomForestRegressor
- Needs modifications to log parameters and validation RMSE to MLflow

```mermaid
flowchart TD
    A["hpo.py: run_optimization()"] --> B["Define search space:\n- max_depth: 1-20\n- n_estimators: 10-50\n- min_samples_split: 2-10\n- min_samples_leaf: 1-4"]
    B --> C["hyperopt fmin() with objective function"]
    C --> D["For each trial..."]
    D --> E["Train RandomForestRegressor with params"]
    E --> F["Calculate validation RMSE"]
    F --> G["Return RMSE as loss"]
    
    H["Your MLflow logging code"] --> |"Needs to be added here"| D
```

The key modifications needed in the `objective` function:
- Start an MLflow run
- Log the hyperparameters
- Log the validation RMSE
- End the MLflow run

Sources: [cohorts/2024/02-experiment-tracking/homework.md:94-115](), [cohorts/2024/02-experiment-tracking/homework/hpo.py:1-65]()

## Task 6: Model Registry

The final task involves updating the `register_model.py` script to register the best-performing model:

1. The script selects the top 5 models from hyperparameter optimization
2. It evaluates these models on the test set (March data)
3. You need to select the model with the lowest test RMSE and register it
4. Identify the test RMSE of the best model for Q6

```mermaid
flowchart TD
    A["register_model.py: run_register_model()"] --> B["MlflowClient retrieves top runs"]
    B --> C["Evaluate models on test data"]
    C --> D["Find model with lowest test RMSE"]
    D --> E["Register best model to MLflow registry"]
    E --> F["Model available in registry for deployment"]
```

The key modifications needed in the `register_model.py` script:
- Implement the commented code to search for the best run based on test RMSE
- Use `mlflow.register_model()` to register the best model with an appropriate name

Sources: [cohorts/2024/02-experiment-tracking/homework.md:118-136](), [cohorts/2024/02-experiment-tracking/homework/register_model.py:1-81]()

## Complete System Architecture

The following diagram illustrates the complete workflow of the experiment tracking homework:

```mermaid
flowchart TD
    A["NYC Green Taxi Data (2023)"] --> B["preprocess_data.py: Preprocess Data"]
    B --> C["Output Files:\ntrain.pkl, val.pkl, test.pkl, dv.pkl"]
    
    C --> D["train.py: Basic Model Training with Autologging"]
    D --> E["MLflow Tracking Server\n(SQLite backend + artifacts store)"]
    
    C --> F["hpo.py: Hyperparameter Optimization"]
    F --> E
    
    E --> G["register_model.py: Evaluate and Register Best Model"]
    G --> H["MLflow Model Registry"]
    
    I["MLflow UI (localhost:5000)"] --> E
    I --> H
```

This homework provides a comprehensive introduction to experiment tracking with MLflow, covering the entire workflow from data preparation to model registration. By completing these tasks, you'll gain practical experience with essential MLOps tools and practices for managing machine learning experiments.

Sources: [cohorts/2024/02-experiment-tracking/homework.md:1-137](), [cohorts/2024/02-experiment-tracking/homework/preprocess_data.py:1-83](), [cohorts/2024/02-experiment-tracking/homework/train.py:1-33](), [cohorts/2024/02-experiment-tracking/homework/hpo.py:1-65](), [cohorts/2024/02-experiment-tracking/homework/register_model.py:1-81]()

---

# Page: Module 3: Orchestration

# Module 3: Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [cohorts/2022/03-orchestration/README.md](cohorts/2022/03-orchestration/README.md)
- [cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg)
- [cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg)

</details>



This module covers workflow orchestration in MLOps using Prefect 2.0, teaching you how to build robust, reproducible ML pipelines. It builds on experiment tracking concepts from [Module 2: Experiment Tracking](#3) and prepares you for model deployment scenarios covered in [Module 4: Deployment](#5).

## Negative Engineering and Workflow Orchestration

Workflow orchestration addresses "negative engineering" - the code written to handle failures, retries, and edge cases rather than the core ML logic itself.

Diagram: Negative Engineering in ML Workflows

```mermaid
graph TD
    A["ML Pipeline"] --> B["Data Processing"]
    A --> C["Feature Engineering"] 
    A --> D["Model Training"]
    A --> E["Model Evaluation"]
    
    F["Error Handling"] -.-> A
    G["Dependency Management"] -.-> A
    H["Resource Allocation"] -.-> A
    I["Scheduling"] -.-> A
    J["Retries"] -.-> A
    K["Observability"] -.-> A
```

Sources: cohorts/2022/03-orchestration/README.md

Workflow orchestration tools like Prefect provide built-in solutions for these challenges, allowing data scientists to focus on ML logic instead of infrastructure and error handling.

## Prefect 2.0 Overview

Prefect 2.0 is an open-source workflow orchestration tool designed specifically for data and ML workflows.

Diagram: Prefect 2.0 Architecture

```mermaid
graph TD
    A["Prefect Client"] --> B["Prefect Orion API"]
    C["Prefect Agent"] --> B
    
    D["Flow Definition"] --> A
    
    B --> E["Flow Runs"]
    B --> F["Task Runs"]
    
    G["Deployment"] --> B
    H["Work Queue"] --> C
    
    I["Prefect UI"] --> B
    J["CLI"] --> B
    
    K["Storage"] --> C
    L["Infrastructure"] --> C
```

Sources: cohorts/2022/03-orchestration/README.md

Key components:
1. **Flow**: A container for the workflow definition
2. **Task**: A function representing a unit of work
3. **Orion**: The backend orchestration engine
4. **Agent**: A process that executes flows
5. **Work Queue**: A queue of flow runs waiting for execution
6. **Deployment**: A server-side flow configuration

## Building ML Pipelines with Prefect

### First Prefect Flow

A Prefect flow consists of tasks (units of work) and a flow (the workflow container). Here's a basic example using the NYC Taxi dataset:

```python
from prefect import flow, task
import pandas as pd

@task
def read_data(filename):
    df = pd.read_parquet(filename)
    return df

@task
def prepare_features(df, categorical, train=True):
    # Feature preparation logic
    return X, y

@task
def train_model(X, y):
    # Model training logic
    return model

@flow
def main_flow(train_path):
    # Read data
    df = read_data(train_path)
    
    # Prepare features
    X_train, y_train = prepare_features(df)
    
    # Train the model
    model = train_model(X_train, y_train)
    
    return model
```

Sources: cohorts/2022/03-orchestration/README.md

### Prefect Features for ML Workflows

Prefect provides several built-in features particularly useful for ML workflows:

1. **Task Retries**: Automatically retry failed tasks

```python
@task(retries=3, retry_delay_seconds=60)
def unreliable_data_source():
    # This task will be retried up to 3 times if it fails
    pass
```

2. **Caching**: Avoid redundant computation

```python
@task(cache_key_fn=lambda context, df: f"prepare-{df.shape}")
def prepare_features(df):
    # Results will be cached based on the dataframe shape
    pass
```

3. **Task Dependencies**: Define explicit dependencies between tasks

```python
@flow
def ml_pipeline():
    data = load_data()
    features = prepare_features(data, wait_for=[data])
    model = train_model(features, wait_for=[features])
    return model
```

Diagram: NYC Taxi ML Pipeline with Prefect

```mermaid
graph TD
    A["@flow: main_flow"] --> B["@task: read_data"]
    A --> C["@task: prepare_features"]
    A --> D["@task: train_model"]
    A --> E["@task: evaluate_model"]
    
    B --> C
    C --> D
    D --> E
    
    F["NYC Taxi Data"] --> B
    D --> G["Trained Model"]
    E --> H["Evaluation Metrics"]
    
    I["Retries"] -.-> B
    J["Caching"] -.-> C
    K["Parameter Validation"] -.-> D
```

Sources: cohorts/2022/03-orchestration/README.md

## Remote Prefect Orion Deployment

To deploy workflows to a remote Prefect Orion server:

1. Host a Prefect Orion instance
2. Configure the local environment to connect to it
3. Create a deployment
4. Start an agent to execute flows

```bash
# Start Orion server
prefect orion start

# In another terminal, create a work queue
prefect work-queue create "ml-taxi-queue"

# Start an agent
prefect agent start "ml-taxi-queue"
```

Sources: cohorts/2022/03-orchestration/README.md

## Creating a Deployment

Deployments allow you to register flows with the Orion API for scheduled or triggered execution:

```python
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import IntervalSchedule
from datetime import timedelta
from flows.ml_pipeline import main_flow

deployment = Deployment.build_from_flow(
    flow=main_flow,
    name="nyc-taxi-training",
    schedule=IntervalSchedule(interval=timedelta(hours=24)),
    work_queue_name="ml-taxi-queue"
)

deployment.apply()
```

**Note:** There are changes from Prefect 2.0b8 (used in some examples) to Prefect 2.3.1:
- `DeploymentSpec` in 2.0b8 is now just `Deployment`
- `work_queue_name` is used instead of `tags`
- Work queues are created automatically if they don't exist

Sources: cohorts/2022/03-orchestration/README.md

Diagram: Prefect Deployment Process for NYC Taxi Model

```mermaid
graph TD
    A["Flow Definition: main_flow"] --> B["Create Deployment: nyc-taxi-training"]
    B --> C["Apply to Orion API"]
    C --> D["Create Work Queue: ml-taxi-queue"]
    D --> E["Start Agent"]
    E --> F["Execute Flow Runs"]
    
    G["Daily Schedule"] --> C
    H["S3/Local Storage"] --> B
    I["Compute Resources"] --> E
    
    J["NYC Taxi Training Data"] --> F
    F --> K["Trained Model"]
```

## Work Queues and Agents

Work queues and agents handle the execution of flows:

- **Work Queue**: A named queue that holds flow runs waiting for execution
- **Agent**: A process that polls a work queue and executes flows

```bash
# View work queues
prefect work-queue ls

# Start an agent for a specific work queue
prefect agent start "ml-taxi-queue"
```

Sources: cohorts/2022/03-orchestration/README.md

## Integration with MLflow

Prefect can be integrated with MLflow (from [Module 2](#3)) to combine workflow orchestration with experiment tracking.

Diagram: Prefect and MLflow Integration for NYC Taxi

```mermaid
graph TD
    A["Prefect Flow: main_flow"] --> B["MLflow Tracking"]
    
    C["@task: read_data"] --> A
    D["@task: prepare_features"] --> A
    E["@task: train_model"] --> A
    F["@task: evaluate_model"] --> A
    
    E --> B
    F --> B
    
    B --> G["Experiment Tracking"]
    B --> H["Parameter Logging"]
    B --> I["Metric Logging: RMSE, R²"]
    B --> J["Artifact Storage: Model Files"]
    
    K["MLflow Registry"] --> L["NYC Taxi Model Versioning"]
    B --> K
```

Example integration of MLflow with a Prefect flow for the NYC Taxi dataset:

```python
import mlflow
from prefect import flow, task
import pandas as pd

@task
def read_data(filename):
    df = pd.read_parquet(filename)
    return df

@task
def prepare_features(df, categorical, train=True):
    # Feature preparation logic
    return X, y

@task
def train_model(X, y, params):
    with mlflow.start_run():
        mlflow.log_params(params)
        
        # Train the model
        model = train_your_model(X, y, params)
        
        # Log metrics
        mlflow.log_metrics({
            "rmse": rmse,
            "r2": r2,
            "mae": mae
        })
        
        # Log model
        mlflow.sklearn.log_model(model, "model")
        
    return model

@flow
def main_flow(train_path, params):
    # Read data
    df = read_data(train_path)
    
    # Prepare features
    X_train, y_train = prepare_features(df)
    
    # Train the model
    model = train_model(X_train, y_train, params)
    
    return model
```

Sources: cohorts/2022/03-orchestration/README.md, 02-experiment-tracking/meta.json

## Conclusion

Workflow orchestration with Prefect provides a robust solution for managing ML pipelines, allowing data scientists to focus on ML logic rather than infrastructure and error handling. Combined with MLflow for experiment tracking, you now have a solid foundation for building production-ready ML systems.

Next, in [Module 4: Deployment](#5), you'll learn how to deploy these models in different serving environments.

**Note:** The file `orchestration.py` in the repository contains the complete reference implementation of the concepts covered in this module.

Sources: cohorts/2022/03-orchestration/README.md

---

# Page: Prefect Workflows

# Prefect Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [cohorts/2022/03-orchestration/README.md](cohorts/2022/03-orchestration/README.md)
- [cohorts/2022/03-orchestration/code/model_training.py](cohorts/2022/03-orchestration/code/model_training.py)
- [cohorts/2022/03-orchestration/code/orchestration.py](cohorts/2022/03-orchestration/code/orchestration.py)
- [cohorts/2022/03-orchestration/code/prefect_deploy.py](cohorts/2022/03-orchestration/code/prefect_deploy.py)
- [cohorts/2022/03-orchestration/code/prefect_flow.py](cohorts/2022/03-orchestration/code/prefect_flow.py)
- [cohorts/2022/03-orchestration/code/work-queue.py](cohorts/2022/03-orchestration/code/work-queue.py)
- [cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-01.jpg)
- [cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg](cohorts/2022/03-orchestration/images/thumbnail-3-02.jpg)
- [cohorts/2023/03-orchestration/homework.md](cohorts/2023/03-orchestration/homework.md)

</details>



This document provides a detailed guide to creating and managing workflow orchestration with Prefect in the context of MLOps. Prefect is an open-source workflow management system that allows data scientists and engineers to build, schedule, and monitor data pipelines. In this section, we'll explore how to use Prefect to orchestrate ML pipelines, focusing on the NYC Taxi duration prediction use case from the MLOps Zoomcamp.

For information about experiment tracking with MLflow, see [MLflow Implementation](#3.1). For model deployment strategies, see [Module 4: Deployment](#5).

## 1. Introduction to Workflow Orchestration

Workflow orchestration tools address the challenges of "negative engineering" - the effort spent making code resilient to failures, retries, and monitoring rather than implementing core business logic. Prefect helps manage these concerns while providing a clean interface for defining and running workflows.

### Why Prefect for ML Workflows?

Prefect excels at orchestrating ML pipelines because it:

1. Handles dependencies between tasks
2. Provides built-in retry logic and error handling
3. Offers observability into workflow status
4. Enables scheduling and automation
5. Integrates well with data science tools like MLflow

Sources: [cohorts/2022/03-orchestration/README.md:3-7]()

## 2. Core Prefect Concepts

### Prefect Workflow Architecture

```mermaid
flowchart TD
    subgraph "Prefect Architecture"
        A["Task"] --> B["Flow"]
        C["Task"] --> B
        D["Task"] --> B
        B --> E["Deployment"]
        E --> F["Work Queue"]
        F --> G["Agent"]
        G --> H["Prefect API"]
        H --> I["Prefect UI"]
    end
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [cohorts/2022/03-orchestration/code/prefect_deploy.py:146-157](), [cohorts/2022/03-orchestration/code/work-queue.py:1-27]()

### Tasks and Flows

In Prefect, workflows are composed of:

- **Tasks**: Individual units of work decorated with `@task`
- **Flows**: Collections of tasks with defined dependencies decorated with `@flow`

Tasks can be configured with parameters such as:
- Retries and retry delays
- Name for better identification
- Dependencies on other tasks

```
@task(retries=3, retry_delay_seconds=2, name="Read taxi data")
def read_dataframe(filename):
    # Task implementation
```

Flows orchestrate tasks and define the workflow:

```
@flow
def main_flow(train_path: str = './data/green_tripdata_2021-01.parquet', 
              val_path: str = './data/green_tripdata_2021-02.parquet'):
    # Flow implementation
```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:17-149](), [cohorts/2023/03-orchestration/homework.md:11-20]()

## 3. Building ML Workflows with Prefect

### NYC Taxi ML Pipeline with Prefect

The NYC Taxi Duration prediction workflow showcases how to build ML pipelines with Prefect:

```mermaid
flowchart TD
    A["@flow: main_flow"] --> B["@task: read_dataframe"]
    A --> C["@task: read_dataframe"]
    B --> D["@task: add_features"]
    C --> D
    D --> E["@task: train_model_search"]
    E --> F["@task: train_best_model"]
    F --> G["MLflow Tracking"]

    subgraph "Workflow Steps"
        B
        C
        D
        E
        F
    end

    subgraph "Integration"
        G
    end

    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:17-149](), [cohorts/2022/03-orchestration/code/prefect_flow.py:1-145]()

### Key Components of the ML Workflow

The ML workflow consists of several key tasks:

1. **read_dataframe**: Loads and preprocesses the NYC taxi data
   ```python
   @task
   def read_dataframe(filename):
       df = pd.read_parquet(filename)
       # Data preprocessing
       return df
   ```

2. **add_features**: Engineering features for the model
   ```python
   @task
   def add_features(df_train, df_val):
       # Feature engineering
       return X_train, X_val, y_train, y_val, dv
   ```

3. **train_model_search**: Hyperparameter tuning with hyperopt
   ```python
   @task
   def train_model_search(train, valid, y_val):
       # Hyperparameter search
       return best_result
   ```

4. **train_best_model**: Training the final model with best parameters
   ```python
   @task
   def train_best_model(X_train, X_val, y_train, y_val, dv):
       # Train model with best parameters
       # Log to MLflow
   ```

5. **main_flow**: Orchestrates all tasks
   ```python
   @flow
   def main_flow(train_path: str = './data/green_tripdata_2021-01.parquet', 
                 val_path: str = './data/green_tripdata_2021-02.parquet'):
       # Orchestrate tasks
   ```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:17-149](), [cohorts/2022/03-orchestration/code/prefect_flow.py:1-145]()

### Integration with MLflow

Prefect workflows integrate with MLflow for experiment tracking:

```python
@flow
def main_flow():
    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("nyc-taxi-experiment")
    # Workflow tasks
```

Within tasks, MLflow is used to log parameters, metrics, and artifacts:

```python
@task
def train_best_model():
    with mlflow.start_run():
        mlflow.log_params(best_params)
        # Train model
        mlflow.log_metric("rmse", rmse)
        mlflow.log_artifact("models/preprocessor.b", artifact_path="preprocessor")
        mlflow.xgboost.log_model(booster, artifact_path="models_mlflow")
```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:135-148](), [cohorts/2022/03-orchestration/code/prefect_flow.py:96-131]()

## 4. Deploying Prefect Workflows

### Creating Deployments

Deployments allow workflows to be registered, scheduled, and executed remotely:

```python
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import IntervalSchedule
from datetime import timedelta

deployment = Deployment.build_from_flow(
    flow=main_flow,
    name="model_training",
    schedule=IntervalSchedule(interval=timedelta(minutes=5)),
    work_queue_name="ml"
)

deployment.apply()
```

Sources: [cohorts/2022/03-orchestration/code/prefect_deploy.py:146-157](), [cohorts/2022/03-orchestration/code/orchestration.py:152-161]()

### Scheduling Options

Prefect supports multiple scheduling options:

1. **Interval Schedule**: Running a flow at regular intervals
   ```python
   schedule=IntervalSchedule(interval=timedelta(minutes=5))
   ```

2. **Cron Schedule**: Using cron expressions for complex scheduling
   ```python
   # Schedule to run on the third day of every month at 9am UTC
   # "0 9 3 * *"
   ```

Sources: [cohorts/2023/03-orchestration/homework.md:23-34]()

### Work Queues and Agents

Work queues and agents manage where and how flows are executed:

```mermaid
flowchart TD
    A["Deployment"] --> B["Work Queue"]
    C["Agent"] --> B
    B --> D["Flow Run"]
    
    subgraph "Work Queue System"
        B
        C
        D
    end
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

Example of creating work queues:

```python
deployment_dev = Deployment.build_from_flow(
    flow=myflow,
    name="model_training-dev",
    schedule=IntervalSchedule(interval=timedelta(minutes=5)),
    work_queue_name="dev"
)

deployment_prod = Deployment.build_from_flow(
    flow=myflow,
    name="model_training-prod",
    schedule=IntervalSchedule(interval=timedelta(minutes=5)),
    work_queue_name="prod"
)
```

Sources: [cohorts/2022/03-orchestration/code/work-queue.py:1-27](), [cohorts/2022/03-orchestration/README.md:70-76]()

## 5. Advanced Prefect Features

### Artifacts and Notifications

Prefect supports creating artifacts during workflow execution:

```python
# Create a Prefect Markdown artifact that displays the RMSE for the validation data
```

Email notifications can be configured using the prefect-email integration:

```bash
pip install prefect-email
prefect block register -m prefect_email
```

The notification system uses the `send_email_message` function to send notifications about workflow status.

Sources: [cohorts/2023/03-orchestration/homework.md:59-113]()

### Prefect Cloud

Prefect Cloud offers a hosted version of Prefect with additional features:

1. Automation for notifications
2. Team collaboration
3. Enhanced monitoring
4. Simplified deployment

Setting up automations in Prefect Cloud follows a process:
1. Trigger: Define when the automation should run
2. Action: Specify what the automation should do

Sources: [cohorts/2023/03-orchestration/homework.md:118-138]()

## 6. Workflow Development Patterns

### Data Workflow Pattern

A common pattern for ML workflows includes:

```mermaid
flowchart TD
    A["Data Loading"] --> B["Data Preprocessing"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> E["Model Evaluation"]
    E --> F["Model Registration"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

### Dependency Management

Tasks can have dependencies managed in several ways:

1. **Implicit dependencies**: When one task uses another task's output
2. **Explicit dependencies**: Using the `wait_for` parameter
3. **Task results**: Using `.result()` to access a task's output

Example of explicit dependency:

```python
train_best_model(X_train, X_val, y_train, y_val, dv, wait_for=best)
```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:148]()

## Summary

Prefect provides a powerful framework for orchestrating ML workflows, from data preparation to model deployment. Its task and flow system allows for clean separation of concerns while managing dependencies and error handling.

The integration with MLflow enables comprehensive experiment tracking, and the deployment features facilitate automation and scheduling of workflows. Advanced features like artifacts, notifications, and Prefect Cloud enhance the capabilities for production ML pipelines.

When building ML workflows with Prefect, focus on:
- Breaking down the workflow into modular tasks
- Managing dependencies clearly
- Configuring appropriate retry logic
- Setting up monitoring and notifications
- Using deployments for automation

By following these practices, you can create robust, maintainable ML pipelines that handle errors gracefully and provide visibility into the workflow execution.

---

# Page: Orchestration Homework

# Orchestration Homework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2022/03-orchestration/code/model_training.py](cohorts/2022/03-orchestration/code/model_training.py)
- [cohorts/2022/03-orchestration/code/orchestration.py](cohorts/2022/03-orchestration/code/orchestration.py)
- [cohorts/2022/03-orchestration/code/prefect_deploy.py](cohorts/2022/03-orchestration/code/prefect_deploy.py)
- [cohorts/2022/03-orchestration/code/prefect_flow.py](cohorts/2022/03-orchestration/code/prefect_flow.py)
- [cohorts/2022/03-orchestration/code/work-queue.py](cohorts/2022/03-orchestration/code/work-queue.py)
- [cohorts/2023/03-orchestration/homework.md](cohorts/2023/03-orchestration/homework.md)

</details>



## Purpose and Scope

This document provides detailed information about the Orchestration homework in the MLOps Zoomcamp course. The homework is designed to help users gain practical experience with workflow orchestration using Prefect, one of the key tools for managing ML workflows. The focus is on implementing, scheduling, and monitoring machine learning pipelines for the NYC taxi trip duration prediction task.

For more general information about workflow orchestration concepts, see [Module 3: Orchestration](#4).

Sources: [cohorts/2023/03-orchestration/homework.md:1-6]()

## Prerequisites

Before beginning this homework, you should:

1. Understand basic ML pipeline concepts
2. Have Prefect installed and be familiar with its basic features
3. Be familiar with the NYC taxi dataset (used throughout the course)
4. Have completed the previous modules on experiment tracking

Sources: [cohorts/2023/03-orchestration/homework.md:3-6]()

## Starting Point

The homework is based on the `orchestrate.py` file from the course repository. This file contains a Prefect workflow that handles the NYC taxi trip duration prediction model training process.

Sources: [cohorts/2023/03-orchestration/homework.md:5-6]()

## Homework Structure

The homework consists of six questions covering different aspects of Prefect:

```mermaid
graph TD
    A["Orchestration Homework"] --> B["Q1: Task Naming"]
    A --> C["Q2: Deployment Scheduling"]
    A --> D["Q3: Model Training & Evaluation"]
    A --> E["Q4: Creating Artifacts"]
    A --> F["Q5: Email Notifications"]
    A --> G["Q6: Prefect Cloud Automations"]
    
    B --> B1["Task Decorator Configuration"]
    
    C --> C1["Cron Scheduling"]
    C --> C2["Deployment Creation"]
    
    D --> D1["Data Preparation"]
    D --> D2["Custom Flow Run"]
    D --> D3["RMSE Calculation"]
    
    E --> E1["Markdown Artifact Creation"]
    E --> E2["Artifact Visualization"]
    
    F --> F1["Email Integration Setup"]
    F --> F2["Notification Configuration"]
    
    G --> G1["Prefect Cloud Account"]
    G --> G2["Automation Creation"]
    G --> G3["Email Triggers"]
```

Sources: [cohorts/2023/03-orchestration/homework.md:9-139]()

## Detailed Task Breakdown

### Task 1: Human-Readable Task Naming

This task focuses on providing a nicely formatted name for the `read_data` task using Prefect's decorator API. Proper task naming improves workflow readability and monitoring.

Sources: [cohorts/2023/03-orchestration/homework.md:9-20]()

### Task 2: Cron Scheduling

This task requires creating a deployment with a specific cron schedule that runs on the third day of every month at 9am UTC. Understanding cron syntax is essential for scheduling recurring workflows.

```mermaid
graph LR
    A["Prefect Flow"] --> B["Deployment"]
    B --> C["Cron Schedule"]
    C --> D["Schedule: 3rd day of month at 9am UTC"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [cohorts/2023/03-orchestration/homework.md:23-34](), [cohorts/2022/03-orchestration/code/prefect_deploy.py:146-157]()

### Task 3: Model Training and RMSE Evaluation

This task involves:
1. Downloading specific taxi data files (January and February 2023)
2. Using them for training and validation
3. Running a custom deployment from the Prefect UI
4. Determining the final RMSE value

This tests your ability to handle data preparation, execute workflows, and interpret results.

```mermaid
flowchart TD
    A["Data Preparation"] --> B["January 2023 Green Taxi Data"]
    A --> C["February 2023 Green Taxi Data"]
    
    B --> D["Training Data"]
    C --> E["Validation Data"]
    
    D --> F["ML Model Training"]
    E --> F
    
    F --> G["RMSE Calculation"]
    
    G --> H["Results in UI"]
```

Sources: [cohorts/2023/03-orchestration/homework.md:37-56](), [cohorts/2022/03-orchestration/code/orchestration.py:132-149]()

### Task 4: Creating Markdown Artifacts

This task requires:
1. Using different taxi data files (February and March 2023)
2. Creating a Prefect Markdown artifact to display the RMSE
3. Running a deployment and examining the artifact

Artifacts in Prefect provide a way to store and visualize workflow outputs.

Sources: [cohorts/2023/03-orchestration/homework.md:59-72]()

### Task 5: Email Notifications

This task focuses on setting up notifications for workflow failures:
1. Installing the prefect-email integration
2. Registering the email notification block
3. Configuring email credentials
4. Testing the notification functionality

```mermaid
graph TD
    A["Email Notification Setup"] --> B["Install prefect-email"]
    A --> C["Register Email Block"]
    A --> D["Configure Credentials"]
    A --> E["Test Notification"]
    
    B --> F["pip install prefect-email"]
    
    C --> G["prefect block register -m prefect_email"]
    
    D --> H["EmailServerCredentials Block"]
    
    E --> I["Run Deployment"]
    I --> J["Verify Email Received"]
```

Sources: [cohorts/2023/03-orchestration/homework.md:75-113]()

### Task 6: Prefect Cloud Integration

The final task involves setting up Prefect Cloud automations:
1. Creating a Prefect Cloud account
2. Connecting your workspace
3. Setting up an automation to send email notifications on flow run completion
4. Testing the automation

This task introduces cloud-based workflow management and monitoring.

Sources: [cohorts/2023/03-orchestration/homework.md:117-138]()

## ML Pipeline Architecture

The homework is based on a machine learning pipeline for NYC taxi trip duration prediction. The following diagram illustrates the key components of this pipeline as implemented with Prefect:

```mermaid
graph TD
    subgraph "Prefect Workflow"
        A["main_flow"] --> B["read_dataframe"]
        A --> C["add_features"]
        A --> D["train_model_search"]
        A --> E["train_best_model"]
        
        B --> B1["Load Data"]
        B --> B2["Process Datetimes"]
        B --> B3["Calculate Duration"]
        B --> B4["Filter Data"]
        
        C --> C1["Create Combined Features"]
        C --> C2["Vectorize Features"]
        C --> C3["Prepare Target Variable"]
        
        D --> D1["Hyperparameter Search"]
        D --> D2["Train with Hyperparams"]
        D --> D3["Log to MLflow"]
        
        E --> E1["Train Best Model"]
        E --> E2["Calculate RMSE"]
        E --> E3["Log Model & Artifacts"]
    end
    
    subgraph "Deployment & Scheduling"
        F["Deployment Definition"]
        G["Cron Schedule"]
        H["Work Queue"]
        
        F --> G
        F --> H
    end
    
    A --> F
```

Sources: [cohorts/2022/03-orchestration/code/orchestration.py:17-149](), [cohorts/2022/03-orchestration/code/prefect_deploy.py:14-144]()

## Prefect Concepts Used in Homework

The homework introduces several key Prefect concepts:

| Concept | Description | Example in Homework |
|---------|-------------|-------------------|
| Tasks | Individual units of work decorated with `@task` | `read_data`, `add_features`, etc. |
| Flows | Container for orchestrating tasks | Main flow that coordinates all tasks |
| Deployments | Packaged flows ready for scheduling | Creating deployments with cron schedules |
| Schedules | Time-based triggers for flows | Cron schedule for the 3rd day of month |
| Artifacts | Stored workflow outputs | Markdown artifact with RMSE results |
| Notifications | Alerts about workflow status | Email notifications for flow status |
| Automations | Event-triggered actions | Prefect Cloud automations |

Sources: [cohorts/2023/03-orchestration/homework.md:9-138](), [cohorts/2022/03-orchestration/code/orchestration.py:15-161]()

## Integration with MLOps Workflow

This homework fits into the broader MLOps workflow as follows:

```mermaid
flowchart LR
    subgraph "Data Engineering"
        A["Data Collection"] --> B["Data Preprocessing"]
    end
    
    subgraph "ML Experimentation"
        C["Experiment Tracking<br>(MLflow)"]
    end
    
    subgraph "ML Orchestration"
        D["Workflow Definition"] --> E["Task Dependencies"]
        E --> F["Scheduling"]
        F --> G["Monitoring"]
        G --> H["Notifications"]
    end
    
    subgraph "Deployment"
        I["Model Serving"]
    end
    
    B --> C
    C --> D
    H --> I
```

The orchestration homework focuses specifically on the "ML Orchestration" part of this workflow, teaching how to manage ML workflows efficiently using Prefect.

Sources: [cohorts/2023/03-orchestration/homework.md:3-6](), [cohorts/2022/03-orchestration/code/orchestration.py:132-161]()

## Homework Submission

After completing all six questions, students submit their answers through a form. Multiple submissions are allowed, with only the last submission being counted.

Sources: [cohorts/2023/03-orchestration/homework.md:141-152]()

---

# Page: Module 4: Deployment

# Module 4: Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-deployment/README.md](04-deployment/README.md)
- [04-deployment/batch/score_deploy.py](04-deployment/batch/score_deploy.py)
- [04-deployment/images/thumbnail-4-06.jpg](04-deployment/images/thumbnail-4-06.jpg)
- [04-deployment/load_model.ipynb](04-deployment/load_model.ipynb)
- [04-deployment/meta.json](04-deployment/meta.json)

</details>



This module covers the implementation of machine learning model deployment - the process of making trained models available for use in production environments. We explore three distinct deployment patterns: web services, streaming, and batch prediction. This module builds on the experiment tracking concepts from [Module 2: Experiment Tracking](#3) and workflow orchestration from [Module 3: Orchestration](#4).

Sources: [04-deployment/README.md:1-6]()

## Overview of Deployment Approaches

In MLOps, model deployment refers to the process of integrating a trained machine learning model into a production environment where it can generate predictions on new data. The choice of deployment approach depends on the specific requirements of your application, including latency requirements, throughput needs, and system architecture.

### Three Deployment Patterns

```mermaid
flowchart LR
    subgraph "Model Deployment Patterns"
        direction TB
        A["Trained Model"] --> B["Web Service"]
        A --> C["Streaming"]
        A --> D["Batch"]
        
        B --> B1["REST API (Flask)"]
        B --> B2["Container (Docker)"]
        B --> B3["Model Registry (MLflow)"]
        
        C --> C1["Event Stream (Kinesis)"]
        C --> C2["Serverless (Lambda)"]
        
        D --> D1["Scheduled Jobs"]
        D --> D2["Scoring Script"]
        D --> D3["Orchestration (Mage)"]
    end
```

1. **Web Service**: Real-time, on-demand predictions via API endpoints
2. **Streaming**: Continuous processing of data streams and generating predictions
3. **Batch**: Scheduled, bulk processing of data for predictions

Sources: [04-deployment/README.md:3-7]()

## Web Service Deployment

Web service deployment involves exposing your model through an API endpoint, allowing clients to request predictions in real-time. This approach is suitable for applications requiring immediate responses, such as user-facing applications or interactive dashboards.

### Flask and Docker Implementation

```mermaid
flowchart TD
    A["Client"] -->|"HTTP Request"| B["Flask Web Service"]
    B -->|"Prediction Request"| C["ML Model"]
    C -->|"Prediction"| B
    B -->|"HTTP Response"| A
    
    subgraph "Docker Container"
        B
        C
        D["Preprocessing Logic"]
        E["Model Loading"]
    end
    
    D <--> B
    E --> C
```

The web service implementation uses:

1. **Flask**: A lightweight web framework for Python that handles HTTP requests
2. **Docker**: Containerization to package the model and dependencies for consistent deployment

The Flask application provides endpoints for receiving prediction requests, preprocessing the input data, passing it to the model, and returning the predictions.

Sources: [04-deployment/README.md:11-18]()

### Integration with Model Registry (MLflow)

```mermaid
flowchart LR
    A["MLflow Model Registry"] -->|"load_model()"| B["Web Service"]
    B -->|"API Request"| C["Client Application"]
    C -->|"Response"| B
    
    subgraph "Model Loading Process"
        D["Set Tracking URI"] -->|"mlflow.set_tracking_uri()"| E["Get Run ID"]
        E -->|"runs:/run_id/model"| F["Load Model"]
        F -->|"mlflow.pyfunc.load_model()"| G["Loaded Model"]
    end
    
    A --- D
    G --- B
```

The web service can retrieve models directly from the MLflow model registry:

1. Set the MLflow tracking URI
2. Specify the run ID for the desired model version
3. Load the model using `mlflow.pyfunc.load_model()`
4. Use the loaded model for predictions

Key code patterns for loading models from MLflow:

```python
# Set tracking URI and load model from MLflow
import mlflow

# Connect to MLflow server
TRACKING_URL = "http://127.0.0.1:5000"
mlflow.set_tracking_uri(TRACKING_URL)

# Load model by run ID
run_id = 'some_run_id'
logged_model = f'runs:/{run_id}/model'
loaded_model = mlflow.pyfunc.load_model(logged_model)

# Alternative: load from S3
loaded_model = mlflow.pyfunc.load_model('s3://mlflow-models-alexey/1/run_id/artifacts/model/')
```

Sources: [04-deployment/README.md:21-28](), [04-deployment/load_model.ipynb:9-26](), [04-deployment/load_model.ipynb:45-46]()

## Streaming Deployment

Streaming deployment is used when you need to process and generate predictions on continuous data streams. This approach is suitable for applications requiring near real-time processing of high-volume data, such as IoT sensor data or clickstream analysis.

### AWS Kinesis and Lambda Implementation

```mermaid
flowchart LR
    A["Data Source"] -->|"Events"| B["AWS Kinesis"]
    B -->|"Triggers"| C["AWS Lambda"]
    C -->|"Processed Events"| D["Prediction Storage"]
    
    subgraph "Lambda Function"
        E["Model Loading"] --> F["Preprocessing"]
        F --> G["Prediction"]
    end
    
    B -.-> E
    G -.-> D
```

The streaming deployment implementation uses:

1. **AWS Kinesis**: A platform for streaming data processing
2. **AWS Lambda**: Serverless compute service for event-driven processing

This approach allows for real-time processing of data streams without managing server infrastructure. The Lambda function loads the model, preprocesses the incoming data, makes predictions, and stores the results.

Sources: [04-deployment/README.md:31-39]()

## Batch Deployment

Batch deployment involves processing large volumes of data at scheduled intervals rather than in real-time. This approach is suitable for applications where predictions do not need to be generated immediately, such as daily reports or weekly analytics.

### Scoring Script Implementation

```mermaid
flowchart TD
    A["Input Data"] --> B["Scoring Script"]
    B --> C["Processed Data"]
    C --> D["Model"]
    D --> E["Predictions"]
    E --> F["Output Storage"]
    
    subgraph "Orchestration"
        G["Prefect/Mage Workflow"] -->|"Schedules"| H["ride_duration_prediction Flow"]
        H -->|"Executes"| B
    end
```

The batch deployment implementation involves:

1. Creating a scoring script that loads data, preprocesses it, and generates predictions
2. Scheduling the script to run at specified intervals using orchestration tools like Prefect or Mage

Key components of a batch scoring deployment:

```python
# Prefect deployment configuration example
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import CronSchedule
from score import ride_duration_prediction

deployment = Deployment.build_from_flow(
    flow=ride_duration_prediction,
    name="ride_duration_prediction",
    parameters={
        "taxi_type": "green",
        "run_id": "e1efc53e9bd149078b0c12aeaa6365df",
    },
    schedule=CronSchedule(cron="0 3 2 * *"),  # Runs at 3:00 AM on the 2nd day of each month
    work_queue_name="ml",
)

deployment.apply()
```

For batch scoring with Mage, the process involves:
1. Connecting to MLflow
2. Creating a transformation block
3. Getting the model from the registry and applying it to the data

Sources: [04-deployment/README.md:42-59](), [04-deployment/batch/score_deploy.py:1-16]()

## End-to-End Deployment Workflow

The following diagram illustrates the complete model deployment workflow, showing how the different deployment approaches fit into the overall MLOps lifecycle:

```mermaid
flowchart TD
    A["ML Experiment"] -->|"Register"| B["Model Registry"]
    B -->|"Load Model"| C["Deployment"]
    
    subgraph "Deployment Options"
        C --> D["Web Service"]
        C --> E["Streaming"]
        C --> F["Batch"]
    end
    
    D -->|"Flask + Docker"| G["Real-time API"]
    E -->|"Kinesis + Lambda"| H["Event Processing"]
    F -->|"Scoring Script + Scheduler"| I["Scheduled Jobs"]
    
    G --> J["Monitoring"]
    H --> J
    I --> J
    
    J -->|"Feedback"| A
```

This workflow demonstrates:

1. Models are trained and tracked in experiments
2. Successful models are registered in the model registry
3. Models are deployed using one of the three deployment patterns
4. All deployed models are monitored for performance
5. Monitoring feedback is used to improve future models

Sources: [04-deployment/README.md:1-59]()

## Model Prediction Flow

The following diagram illustrates the flow of data from input to prediction across all deployment patterns:

```mermaid
sequenceDiagram
    participant Client
    participant Preprocessing
    participant ModelLoader
    participant Model
    participant Response
    
    Client->>Preprocessing: Input Data (e.g., taxi ride features)
    Note over Preprocessing: Transform raw data to features
    Preprocessing->>ModelLoader: Prepared Features
    Note over ModelLoader: Load model from MLflow
    ModelLoader->>Model: Features (e.g., PU_DO, trip_distance)
    Model->>Response: Prediction (e.g., trip duration)
    Response->>Client: Formatted Response
```

Across all deployment patterns, the prediction process follows a similar flow:

1. **Input Data**: Raw data is received (e.g., taxi ride details)
2. **Preprocessing**: Data is transformed into features expected by the model
3. **Model Loading**: The appropriate model is loaded from the registry
4. **Prediction**: The model generates a prediction based on the input features
5. **Response**: The prediction is formatted and returned to the client

Example of processing a prediction request:

```python
# Process input data
request = {
    'lpep_pickup_datetime': '2021-01-01 00:15:56',
    'PULocationID': 43,
    'DOLocationID': 151,
    'passenger_count': 1.0,
    'trip_distance': 1.01
}

# Extract features
features = {}
features['PU_DO'] = '%s_%s' % (request['PULocationID'], request['DOLocationID'])
features['trip_distance'] = request['trip_distance']

# Make prediction
prediction = loaded_model.predict(features)  # Result: array([14.8285286])
```

Sources: [04-deployment/load_model.ipynb:64-104]()

## Summary

This module covers three key approaches to model deployment:

| Deployment Pattern | Use Case | Technologies | Advantages | Considerations |
|-------------------|----------|--------------|------------|----------------|
| Web Service | Real-time, on-demand predictions | Flask, Docker, MLflow | Low latency, simple integration with applications | Requires infrastructure for scaling and availability |
| Streaming | Continuous processing of data streams | AWS Kinesis, Lambda | Near real-time processing of high-volume data | More complex setup, AWS costs |
| Batch | Scheduled, bulk processing | Python scripts, Prefect/Mage | Efficient processing of large datasets | Not suitable for real-time requirements |

Each deployment pattern has its own strengths and is suitable for different use cases. The choice of deployment approach should be guided by your specific requirements, including latency needs, data volume, and available infrastructure.

Sources: [04-deployment/README.md:1-59]()

---

# Page: Web Service Deployment

# Web Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-deployment/README.md](04-deployment/README.md)
- [04-deployment/batch/score_deploy.py](04-deployment/batch/score_deploy.py)
- [04-deployment/images/thumbnail-4-06.jpg](04-deployment/images/thumbnail-4-06.jpg)
- [04-deployment/load_model.ipynb](04-deployment/load_model.ipynb)
- [04-deployment/meta.json](04-deployment/meta.json)

</details>



This document provides a comprehensive guide on deploying machine learning models as web services using Flask and Docker. Web service deployment is one of three common deployment strategies covered in this module, alongside streaming deployment ([Streaming Deployment](#5.2)) and batch deployment ([Batch Deployment](#5.3)).

## Introduction to Model Deployment as Web Services

Model deployment as a web service involves making a machine learning model available via HTTP endpoints, allowing client applications to send requests and receive predictions in real-time. This approach is ideal for use cases requiring immediate predictions with low latency requirements.

```mermaid
flowchart LR
    A["Client Application"] -->|"HTTP Request"| B["Web Service"]
    B -->|"HTTP Response"| A
    B -->|"Load Model"| C["Model Storage"]
    B -->|"Preprocessing"| D["Feature Engineering"]
    D --> B
    
    subgraph "Web Service Deployment"
        B
        D
    end
```

Sources: [04-deployment/README.md:11-18]()

## Deployment Approaches

There are two main approaches covered for web service deployment in this module:

1. **Basic Flask + Docker deployment**: Direct deployment of a model using Flask and containerization with Docker
2. **MLflow integration**: Retrieving models from the MLflow model registry and serving through Flask

```mermaid
flowchart TD
    subgraph "Web Service Deployment Approaches"
        A["Basic Flask + Docker"]
        B["MLflow Integration"]
    end
    
    A -->|"Uses"| C["Local Model Files"]
    B -->|"Retrieves From"| D["MLflow Model Registry"]
    
    A & B -->|"Serves via"| E["Flask Web Service"]
    E -->|"Containerized with"| F["Docker"]
    
    G["Client"] -->|"Sends Requests"| E
    E -->|"Returns Predictions"| G
```

Sources: [04-deployment/README.md:11-18](), [04-deployment/README.md:21-28]()

## Basic Web Service with Flask

Flask is a lightweight Python web framework ideal for creating RESTful APIs. In our implementation, we use Flask to create a web service that loads a pre-trained machine learning model and exposes endpoints for prediction.

### Architecture

The basic web service architecture consists of:

1. **Flask Application**: Handles HTTP requests/responses
2. **Model Loader**: Loads the serialized ML model
3. **Prediction Logic**: Processes inputs and generates predictions
4. **JSON Schema Validation**: Validates request payloads

```mermaid
flowchart TD
    A["Flask Application"] -->|"Contains"| B["Route Definitions"]
    A -->|"Contains"| C["Model Loading Logic"]
    A -->|"Contains"| D["Prediction Logic"]
    A -->|"Contains"| E["Input Validation"]
    
    F["Client"] -->|"POST /predict"| B
    B -->|"Validates"| E
    B -->|"Uses"| C
    C -->|"Loads"| G["Serialized Model"]
    B -->|"Calls"| D
    D -->|"Uses"| G
    D -->|"Returns Prediction"| F
```

Sources: [04-deployment/README.md:11-18]()

### Request Flow

When a client makes a prediction request to the web service, the following sequence of events occurs:

```mermaid
sequenceDiagram
    participant Client
    participant Flask as "Flask Web Service"
    participant Validator as "Input Validator"
    participant Model as "ML Model"
    
    Client->>Flask: POST /predict with JSON payload
    Flask->>Validator: Validate input JSON
    alt Invalid input
        Validator-->>Flask: Validation Error
        Flask-->>Client: 400 Bad Request
    else Valid input
        Validator-->>Flask: Valid input data
        Flask->>Flask: Preprocess input
        Flask->>Model: Make prediction
        Model-->>Flask: Prediction result
        Flask->>Flask: Format response
        Flask-->>Client: 200 OK with prediction
    end
```

Sources: [04-deployment/README.md:11-18]()

## Docker Containerization

Containerizing the Flask web service with Docker provides portability, isolation, and consistent environments across development and production.

### Dockerfile Components

A typical Dockerfile for the web service includes:

1. Base Python image
2. Required dependencies
3. Application code
4. Model files
5. Command to run the Flask application

```mermaid
flowchart TD
    A["Dockerfile"] -->|"Specifies"| B["Base Image"]
    A -->|"Installs"| C["Dependencies"]
    A -->|"Copies"| D["Application Code"]
    A -->|"Copies"| E["Model Files"]
    A -->|"Defines"| F["Startup Command"]
    
    G["Docker Build"] -->|"Uses"| A
    G -->|"Creates"| H["Container Image"]
    
    H -->|"Can be run as"| I["Container"]
    I -->|"Exposes"| J["Web Service on Port"]
```

Sources: [04-deployment/README.md:11-18]()

## MLflow Integration

MLflow provides a model registry that can be integrated with the web service to retrieve trained models directly from the MLflow tracking server.

### Model Loading from MLflow

```mermaid
flowchart LR
    A["Flask Application"] -->|"Connects to"| B["MLflow Tracking Server"]
    B -->|"Stores"| C["Model Versions"]
    A -->|"Retrieves Model by"| D["Run ID or Model Name"]
    A -->|"Loads Model using"| E["mlflow.pyfunc.load_model()"]
    
    subgraph "Model Registry"
        B
        C
    end
    
    subgraph "Web Service"
        A
        E
    end
```

Sources: [04-deployment/README.md:21-28](), [04-deployment/load_model.ipynb:9-26]()

### Loading Models from MLflow

The web service can load models from MLflow using either:

1. **Run ID**: Direct reference to a specific model version
2. **Model Name and Stage**: Reference to a model by name and its stage (Production, Staging, etc.)

Example from the code:

```python
# Loading model by run ID
run_id = '6dd459b11b4e48dc862f4e1019d166f6'
logged_model = f'runs:/{run_id}/model'
loaded_model = mlflow.pyfunc.load_model(logged_model)

# Loading model from S3 storage
loaded_model = mlflow.pyfunc.load_model('s3://mlflow-models-alexey/1/6dd459b11b4e48dc862f4e1019d166f6/artifacts/model/')
```

Sources: [04-deployment/load_model.ipynb:18-46]()

## Request Processing

The web service processes requests by:
1. Receiving JSON data from the client
2. Transforming it into the format expected by the model
3. Making predictions using the loaded model
4. Returning the results to the client

```mermaid
flowchart TD
    A["Client Request"] -->|"JSON Payload"| B["Flask Endpoint"]
    B -->|"Extract Features"| C["Feature Processing"]
    C -->|"format_features()"| D["Formatted Features"]
    D -->|"model.predict()"| E["ML Model"]
    E -->|"Prediction"| F["Format Response"]
    F -->|"JSON Response"| G["Client"]
```

Example from the code:

```python
# Example request format
request = {
    'lpep_pickup_datetime': '2021-01-01 00:15:56',
    'PULocationID': 43,
    'DOLocationID': 151,
    'passenger_count': 1.0,
    'trip_distance': 1.01
}

# Feature transformation
features = {}
features['PU_DO'] = '%s_%s' % (request['PULocationID'], request['DOLocationID'])
features['trip_distance'] = request['trip_distance']

# Model prediction
prediction = loaded_model.predict(features)
```

Sources: [04-deployment/load_model.ipynb:63-103]()

## Integration with MLOps Workflow

Web service deployment fits into the broader MLOps workflow, connecting experiment tracking and model development with production serving.

```mermaid
flowchart LR
    A["Data Scientists"] -->|"Experiment & Train"| B["MLflow Tracking"]
    B -->|"Register Models"| C["Model Registry"]
    D["DevOps/MLOps"] -->|"Build & Deploy"| E["Web Service Container"]
    E -->|"Load Model from"| C
    F["End Users/Applications"] -->|"Make Requests"| E
    
    subgraph "Experiment Tracking"
        A
        B
    end
    
    subgraph "Deployment"
        D
        E
    end
    
    subgraph "Serving"
        F
    end
```

Sources: [04-deployment/README.md:11-28]()

## Deployment Workflow

The end-to-end workflow for deploying a model as a web service involves:

1. Training a model and logging it in MLflow
2. Creating a Flask application to serve the model
3. Containerizing the application with Docker
4. Deploying the container to a hosting environment

```mermaid
flowchart TD
    A["Train Model"] -->|"Log to"| B["MLflow"]
    B -->|"Register in"| C["Model Registry"]
    D["Create Flask App"] -->|"Load from"| C
    D -->|"Implement"| E["Prediction Endpoint"]
    F["Create Dockerfile"] -->|"Include"| D
    F -->|"Build"| G["Docker Image"]
    G -->|"Push to"| H["Container Registry"]
    H -->|"Deploy to"| I["Hosting Environment"]
    I -->|"Expose"| J["Web Service"]
```

Sources: [04-deployment/README.md:11-28]()

## Practical Considerations

When deploying models as web services, consider the following:

| Consideration | Description |
|---------------|-------------|
| **Scalability** | Ensure the service can handle the expected load. Consider using Gunicorn or uWSGI in production instead of Flask's development server. |
| **Authentication** | Add authentication mechanisms to secure your API endpoints. |
| **Monitoring** | Implement logging and monitoring to track prediction accuracy, latency, and service health. |
| **Version Control** | Track both code and model versions to ensure reproducibility. |
| **Environment Variables** | Use environment variables for configuration settings to avoid hardcoding sensitive information. |
| **Error Handling** | Implement robust error handling and appropriate response codes. |
| **Testing** | Develop unit and integration tests for the service. |

Sources: [04-deployment/README.md:11-28]()

## Conclusion

Web service deployment provides a flexible way to serve machine learning models in real-time. The combination of Flask and Docker offers a powerful, scalable approach to deploying models, while MLflow integration simplifies model management and versioning.

This deployment method is appropriate for applications requiring:
- Real-time predictions
- Synchronous request/response patterns
- RESTful API interactions

For other deployment strategies, see [Streaming Deployment](#5.2) and [Batch Deployment](#5.3).

---

# Page: Streaming Deployment

# Streaming Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-deployment/streaming/Dockerfile](04-deployment/streaming/Dockerfile)
- [04-deployment/streaming/Pipfile](04-deployment/streaming/Pipfile)
- [04-deployment/streaming/Pipfile.lock](04-deployment/streaming/Pipfile.lock)
- [04-deployment/streaming/README.md](04-deployment/streaming/README.md)
- [04-deployment/streaming/lambda_function.py](04-deployment/streaming/lambda_function.py)
- [04-deployment/streaming/test.py](04-deployment/streaming/test.py)
- [04-deployment/streaming/test_docker.py](04-deployment/streaming/test_docker.py)

</details>



This page provides a technical overview of the streaming deployment component of the MLOps Zoomcamp course. Streaming deployment enables real-time prediction serving for machine learning models using data streaming services. Unlike web service deployments that respond to individual HTTP requests (covered in [Web Service Deployment](#5.1)) or batch deployments that process data in large chunks periodically (covered in [Batch Deployment](#5.3)), streaming deployments process data continuously as it arrives in a data stream.

## Overview of Streaming Deployment Architecture

Streaming deployment in this course uses AWS Kinesis for streaming data and AWS Lambda for serverless processing of incoming records. The system consists of two main streams: an input stream that receives ride events and an output stream that publishes prediction results.

```mermaid
flowchart LR
    subgraph "Input Flow"
        A["Client Application"] -->|"JSON Ride Data"| B["Kinesis Input Stream\n(ride_events)"]
    end
    
    subgraph "Processing"
        B --> C["Lambda Function\n(lambda_function.lambda_handler)"]
        D["MLflow Model\n(loaded from S3)"] -->|"Provides prediction"| C
    end
    
    subgraph "Output Flow"
        C -->|"Prediction Results"| E["Kinesis Output Stream\n(ride_predictions)"]
        E --> F["Downstream Applications\n(Monitoring, Dashboard, etc.)"]
    end

    classDef aws fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,D,E aws;
```

Sources: [04-deployment/streaming/README.md:1-12](), [04-deployment/streaming/lambda_function.py:1-18]()

## Key Components

### 1. AWS Lambda Function

The Lambda function serves as the core processing unit that:
- Consumes records from the input Kinesis stream
- Decodes and parses ride event data
- Prepares features for prediction
- Loads the ML model from MLflow
- Generates predictions
- Publishes prediction results to the output stream

### 2. Input and Output Streams

- **Input Stream (`ride_events`)**: Receives ride data in JSON format containing trip details like pickup/dropoff locations and distances
- **Output Stream (`ride_predictions`)**: Receives prediction results containing the ride duration prediction and metadata

### 3. Model Serving

The system loads a pre-trained machine learning model from MLflow stored in S3. The model is loaded once when the Lambda function initializes and then used for all subsequent predictions.

Sources: [04-deployment/streaming/lambda_function.py:1-73]()

## Implementation Details

### Lambda Function Structure

The lambda function implements the handler which processes incoming Kinesis stream events:

```mermaid
classDiagram
    class lambda_function {
        +PREDICTIONS_STREAM_NAME: str
        +RUN_ID: str
        +logged_model: str
        +model: MLflowModel
        +TEST_RUN: bool
        +prepare_features(ride): dict
        +predict(features): float
        +lambda_handler(event, context): dict
    }
    
    class KinesisEvent {
        +Records: list
    }
    
    class Record {
        +kinesis: dict
        +eventSource: str
        +eventName: str
    }
    
    class KinesisData {
        +data: base64 encoded str
        +partitionKey: str
        +sequenceNumber: str
    }
    
    KinesisEvent --* Record : contains
    Record --* KinesisData : contains
    lambda_function ..> KinesisEvent : processes
```

Sources: [04-deployment/streaming/lambda_function.py:1-73]()

### Processing Flow

1. The Lambda function is triggered when new records arrive in the input Kinesis stream
2. For each record in the batch:
   - The base64-encoded data is decoded and parsed as JSON
   - Features are extracted and prepared for the model
   - A prediction is made using the loaded model
   - The prediction result is formatted as a JSON object
   - The result is written to the output Kinesis stream (unless in test mode)
3. A summary of all predictions is returned by the function

Sources: [04-deployment/streaming/lambda_function.py:34-72]()

### Input and Output Data Format

**Input ride event format:**
```json
{
    "ride": {
        "PULocationID": 130,
        "DOLocationID": 205,
        "trip_distance": 3.66
    }, 
    "ride_id": 123
}
```

**Output prediction format:**
```json
{
    "model": "ride_duration_prediction_model",
    "version": "123",
    "prediction": {
        "ride_duration": 21.3,
        "ride_id": 123
    }
}
```

Sources: [04-deployment/streaming/README.md:33-44](), [04-deployment/streaming/lambda_function.py:51-58]()

## Setup and Deployment

### 1. AWS Setup

The deployment requires the following AWS resources:
- IAM role with permissions for Lambda and Kinesis
- Two Kinesis streams: one for input events and one for output predictions
- Lambda function configured to process events from the input stream

### 2. Containerization

The Lambda function is containerized using Docker to ensure consistent dependencies and runtime environment:

```mermaid
flowchart TD
    A["Dockerfile"] -->|"Defines container"| B["Python 3.9 Lambda Base Image"]
    B --> C["Install Dependencies\n(MLflow, scikit-learn, boto3)"]
    C --> D["Copy Lambda Function Code"]
    D --> E["Set Command for Lambda Runtime"]
    E --> F["Container Image\n(stream-model-duration:v1)"]
    F --> G["ECR Repository\n(duration-model)"]
    G --> H["AWS Lambda Service"]
```

Sources: [04-deployment/streaming/Dockerfile:1-13](), [04-deployment/streaming/README.md:118-190]()

The Dockerfile uses a base image from AWS Lambda's Python 3.9 runtime and installs the necessary dependencies using Pipenv. The required dependencies include:
- MLflow for loading the trained model
- scikit-learn for model predictions
- boto3 for AWS service interaction

Sources: [04-deployment/streaming/Pipfile:1-15]()

### 3. Environment Variables

The Lambda function requires several environment variables:
- `PREDICTIONS_STREAM_NAME`: Name of the output Kinesis stream
- `RUN_ID`: MLflow run ID of the model to load
- `TEST_RUN`: Flag to enable/disable test mode (prevents writing to output stream)
- AWS credentials (when running locally)

Sources: [04-deployment/streaming/README.md:110-164]()

## Testing

### Local Testing

The system can be tested locally using the provided test scripts. The `test.py` script simulates a Kinesis event and invokes the Lambda handler directly:

```mermaid
flowchart LR
    A["test.py"] -->|"Import"| B["lambda_function.py"]
    A -->|"Create test event"| C["Sample Kinesis Event JSON"]
    A -->|"Invoke"| D["lambda_handler()"]
    D -->|"Return"| E["Prediction Results"]
```

Sources: [04-deployment/streaming/test.py:1-27]()

### Docker Testing

For testing with the Docker container, the `test_docker.py` script sends HTTP requests to the containerized Lambda function:

```mermaid
flowchart LR
    A["test_docker.py"] -->|"HTTP POST"| B["Docker Container\nport 8080"]
    B -->|"Return"| C["Prediction Results"]
```

The Docker container exposes an HTTP endpoint that simulates the AWS Lambda runtime, allowing local testing before deployment.

Sources: [04-deployment/streaming/test_docker.py:1-27](), [04-deployment/streaming/README.md:123-135]()

## Working with Kinesis Streams

### Sending Data to Input Stream

Data can be sent to the input Kinesis stream using the AWS CLI:

```bash
KINESIS_STREAM_INPUT=ride_events
aws kinesis put-record \
    --stream-name ${KINESIS_STREAM_INPUT} \
    --partition-key 1 \
    --data '{
        "ride": {
            "PULocationID": 130,
            "DOLocationID": 205,
            "trip_distance": 3.66
        }, 
        "ride_id": 156
    }'
```

### Reading Data from Output Stream

Results can be read from the output stream using the AWS CLI to get the shard iterator and then retrieve records:

```bash
KINESIS_STREAM_OUTPUT='ride_predictions'
SHARD='shardId-000000000000'

SHARD_ITERATOR=$(aws kinesis \
    get-shard-iterator \
        --shard-id ${SHARD} \
        --shard-iterator-type TRIM_HORIZON \
        --stream-name ${KINESIS_STREAM_OUTPUT} \
        --query 'ShardIterator' \
)

RESULT=$(aws kinesis get-records --shard-iterator $SHARD_ITERATOR)

echo ${RESULT} | jq -r '.Records[0].Data' | base64 --decode
```

Sources: [04-deployment/streaming/README.md:19-105]()

## Deployment to AWS

### Building and Publishing the Docker Image

To deploy the Lambda function to AWS:

1. Create an ECR repository:
   ```bash
   aws ecr create-repository --repository-name duration-model
   ```

2. Authenticate Docker with ECR:
   ```bash
   $(aws ecr get-login --no-include-email)
   ```

3. Tag and push the Docker image:
   ```bash
   REMOTE_URI="<account-id>.dkr.ecr.<region>.amazonaws.com/duration-model"
   REMOTE_TAG="v1"
   REMOTE_IMAGE=${REMOTE_URI}:${REMOTE_TAG}
   
   LOCAL_IMAGE="stream-model-duration:v1"
   docker tag ${LOCAL_IMAGE} ${REMOTE_IMAGE}
   docker push ${REMOTE_IMAGE}
   ```

4. Create a Lambda function using the ECR image and configure it to trigger on events from the input Kinesis stream.

Sources: [04-deployment/streaming/README.md:166-190]()

## Integration with MLOps Workflow

The streaming deployment component fits into the broader MLOps workflow by:

1. Using models trained and registered via MLflow (from Module 2)
2. Serving predictions for the NYC Taxi duration prediction use case
3. Enabling real-time prediction serving as an alternative to web service or batch deployments
4. Providing groundwork for implementing monitoring (Module 5)

```mermaid
flowchart TD
    A["Data Scientists"] --> B["Experiment Tracking\n(MLflow)"]
    B --> C["Model Registry"]
    C --> D["Deployment Options"]
    
    D --> E["Web Service\n(Flask API)"]
    D --> F["Streaming\n(Kinesis + Lambda)"]
    D --> G["Batch\n(Scheduled Jobs)"]
    
    F --> H["Model Monitoring\n(Evidently)"]
    F --> I["Data Drift Detection"]
    
    subgraph "Module 2: Experiment Tracking"
        B
        C
    end
    
    subgraph "Module 4: Deployment"
        D
        E
        F
        G
    end
    
    subgraph "Module 5: Monitoring"
        H
        I
    end
```

Sources: [04-deployment/streaming/lambda_function.py:6-17]()

## Summary

Streaming deployment provides a scalable, event-driven approach to machine learning model serving. By leveraging AWS Kinesis and Lambda, the system can process incoming data in real-time, generate predictions, and forward them to downstream applications. This approach is particularly useful for applications requiring low-latency predictions on continuously arriving data.

The implementation demonstrates:
- Loading ML models from MLflow
- Processing streaming data with Lambda functions
- Containerizing ML applications for deployment
- Working with AWS data streaming services
- Testing event-driven ML applications both locally and in the cloud

---

# Page: Batch Deployment

# Batch Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-deployment/README.md](04-deployment/README.md)
- [04-deployment/batch/score_deploy.py](04-deployment/batch/score_deploy.py)
- [04-deployment/images/thumbnail-4-06.jpg](04-deployment/images/thumbnail-4-06.jpg)
- [04-deployment/load_model.ipynb](04-deployment/load_model.ipynb)
- [04-deployment/meta.json](04-deployment/meta.json)
- [cohorts/2024/04-deployment/homework.md](cohorts/2024/04-deployment/homework.md)
- [cohorts/2024/04-deployment/homework/model.bin](cohorts/2024/04-deployment/homework/model.bin)
- [cohorts/2024/04-deployment/homework/starter.ipynb](cohorts/2024/04-deployment/homework/starter.ipynb)
- [cohorts/2024/04-deployment/homework_solution/Dockerfile](cohorts/2024/04-deployment/homework_solution/Dockerfile)
- [cohorts/2024/04-deployment/homework_solution/Pipfile](cohorts/2024/04-deployment/homework_solution/Pipfile)
- [cohorts/2024/04-deployment/homework_solution/Pipfile.lock](cohorts/2024/04-deployment/homework_solution/Pipfile.lock)
- [cohorts/2024/04-deployment/homework_solution/batch.py](cohorts/2024/04-deployment/homework_solution/batch.py)
- [cohorts/2024/04-deployment/homework_solution/homework.dockerfile](cohorts/2024/04-deployment/homework_solution/homework.dockerfile)
- [cohorts/2024/04-deployment/homework_solution/model.bin](cohorts/2024/04-deployment/homework_solution/model.bin)
- [cohorts/2024/04-deployment/homework_solution/model2.bin](cohorts/2024/04-deployment/homework_solution/model2.bin)

</details>



This page documents the implementation of batch deployment systems for machine learning models in the MLOps Zoomcamp project. Unlike real-time serving methods covered in [Web Service Deployment](#5.1) and [Streaming Deployment](#5.2), batch deployment processes data in bulk at scheduled intervals rather than on-demand.

## Introduction to Batch Deployment

Batch deployment is ideal for scenarios where:
- Real-time predictions aren't required
- Large volumes of data need to be processed efficiently 
- Predictions can be pre-computed and stored for later use
- Resource optimization is important

In our NYC Taxi duration prediction example, batch deployment allows us to process taxi trip data on a monthly basis to predict trip durations in bulk.

Sources: [04-deployment/README.md:42-49]()

## Batch Deployment Architecture

```mermaid
flowchart TB
    A["Input Data Source\n(NYC Taxi Parquet Files)"] --> B["Batch Scoring Script"]
    M["ML Model\n(model.bin)"] --> B
    B --> C["Data Preprocessing"]
    C --> D["Feature Engineering"]
    D --> E["Batch Predictions"]
    E --> F["Results Storage\n(Parquet Files)"]
    S["Orchestration Tool\n(Prefect/Mage)"] -.-> |"Schedules"| B
    I["Docker Container"] ---> |"Encapsulates"| B
```

This diagram illustrates the core components of batch deployment in the MLOps Zoomcamp framework:
1. Input data is sourced from a predefined location
2. A batch scoring script processes the data
3. The ML model is loaded from storage
4. Data is preprocessed and features engineered
5. The model makes predictions in batch
6. Results are saved for future use
7. An orchestration tool schedules the process
8. Docker containerizes the entire workflow

Sources: [04-deployment/batch/score_deploy.py:1-16](), [cohorts/2024/04-deployment/homework_solution/batch.py:1-62]()

## Batch Scoring Script Implementation

A batch scoring script consists of several key components:

### 1. Model Loading

```python
# Load the model from a local file
MODEL_FILE = os.getenv('MODEL_FILE', 'model.bin')

with open(MODEL_FILE, 'rb') as f_in:
    dv, lr = pickle.load(f_in)
```

This loads both the DictVectorizer (`dv`) for feature transformation and the LinearRegression model (`lr`) for making predictions.

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:17-20]()

### 2. Data Loading and Preprocessing

```python
def read_data(filename):
    df = pd.read_parquet(filename)
    
    # Calculate trip duration in minutes
    df['duration'] = df.tpep_dropoff_datetime - df.tpep_pickup_datetime
    df['duration'] = df.duration.dt.total_seconds() / 60

    # Filter for reasonable durations
    df = df[(df.duration >= 1) & (df.duration <= 60)].copy()

    # Process categorical features
    df[categorical] = df[categorical].fillna(-1).astype('int').astype('str')
    
    return df
```

This function handles:
- Reading the parquet file with taxi trip data
- Calculating trip duration in minutes
- Filtering for trips with reasonable durations (1-60 minutes)
- Converting categorical features to the expected format

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:25-35]()

### 3. Feature Engineering and Prediction

```python
categorical = ['PULocationID', 'DOLocationID']

# Create unique identifiers for rides
df['ride_id'] = f'{year:04d}/{month:02d}_' + df.index.astype('str')

# Prepare feature dictionaries
dicts = df[categorical].to_dict(orient='records')

# Transform features using DictVectorizer
X_val = dv.transform(dicts)

# Make predictions
y_pred = lr.predict(X_val)
```

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:23-44]()

### 4. Results Processing and Storage

```python
# Create results dataframe
df_result = pd.DataFrame()
df_result['ride_id'] = df['ride_id']
df_result['predicted_duration'] = y_pred

# Ensure output directory exists
os.makedirs('output', exist_ok=True)

# Save predictions to parquet file
df_result.to_parquet(
    output_file,
    engine='pyarrow',
    compression=None,
    index=False
)
```

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:50-62]()

## Parametrizing the Script

To make the batch script flexible, we can parameterize it to accept command-line arguments:

```python
import sys

# Get year and month from command-line arguments
year = int(sys.argv[1])
month = int(sys.argv[2])

# Construct input and output paths
input_file = f'https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{year:04d}-{month:02d}.parquet'
output_file = f'output/yellow_tripdata_{year:04d}-{month:02d}.parquet'
```

This allows us to run the script for different time periods:
```bash
python batch.py 2023 3  # Process March 2023 data
python batch.py 2023 4  # Process April 2023 data
```

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:10-14]()

## Docker Containerization

Containerizing the batch job ensures consistent execution environments across different systems:

```mermaid
flowchart LR
    A["Base Image\nagrigorev/zoomcamp-model"] --> B["Install Dependencies\npipenv"]
    B --> C["Copy Application Files\nbatch.py"]
    C --> D["Set Entrypoint\npython batch.py"]
    D --> E["Executable Container"]
```

The Dockerfile implementation:

```dockerfile
FROM agrigorev/zoomcamp-model:mlops-2024-3.10.13-slim

RUN pip install -U pip & pip install pipenv

COPY [ "Pipfile", "Pipfile.lock", "./" ]

RUN pipenv install --system --deploy

COPY [ "batch.py", "batch.py" ]

ENTRYPOINT [ "python", "batch.py" ]
```

This Dockerfile:
1. Uses a base image that already contains the ML model
2. Updates pip and installs pipenv
3. Copies dependency files and installs dependencies
4. Copies the batch scoring script
5. Sets the script as the entrypoint

Running the container:
```bash
docker build -t taxi-batch -f homework.dockerfile .
docker run -v $(pwd)/output:/app/output taxi-batch 2023 5
```

Sources: [cohorts/2024/04-deployment/homework_solution/homework.dockerfile:1-11](), [cohorts/2024/04-deployment/homework.md:99-111]()

## Scheduling with Prefect

Prefect provides robust scheduling and monitoring for batch jobs:

```mermaid
flowchart TB
    A["Prefect Deployment"] --> B["Ride Duration\nPrediction Flow"]
    B --> C["Parameters\n- taxi_type\n- run_id"]
    B --> D["Schedule\nCronSchedule"]
    D --> E["Run at 3:00 AM\non 2nd day of month"]
    B --> F["Work Queue\nml"]
```

Implementation:

```python
from prefect.deployments import Deployment
from prefect.orion.schemas.schedules import CronSchedule
from score import ride_duration_prediction

deployment = Deployment.build_from_flow(
    flow=ride_duration_prediction,
    name="ride_duration_prediction",
    parameters={
        "taxi_type": "green",
        "run_id": "e1efc53e9bd149078b0c12aeaa6365df",
    },
    schedule=CronSchedule(cron="0 3 2 * *"),  # Run at 3:00 AM on the 2nd day of each month
    work_queue_name="ml",
)

deployment.apply()
```

Sources: [04-deployment/batch/score_deploy.py:1-16]()

## Batch Scoring with Mage

Mage offers a visual interface for building batch processing pipelines:

```mermaid
flowchart LR
    A["Data Loader Block\n(Load Taxi Data)"] --> B["Transformer Block\n(Preprocess Data)"]
    C["MLflow Connection"] --> D["Model Block\n(Load from Registry)"]
    B --> E["Prediction Block"]
    D --> E
    E --> F["Data Exporter Block\n(Save Predictions)"]
```

With Mage, the batch workflow can be constructed by:
1. Connecting to MLflow
2. Creating a transformation block for data preprocessing
3. Getting the model from the registry
4. Applying the model to generate predictions

Sources: [04-deployment/README.md:52-59]()

## End-to-End Batch Processing Flow

```mermaid
flowchart TD
    subgraph "Data Processing"
        A["Input Data\n(NYC Taxi Parquet)"] --> B["read_data() Function"]
        B --> C["Duration Calculation & Filtering"]
        C --> D["Feature Processing"]
    end
    
    subgraph "Model Application"
        E["model.bin\n(DictVectorizer & LinearRegression)"] --> F["Load Model\npickle.load()"]
        D --> G["Feature Dictionary Creation\nto_dict(orient='records')"]
        G --> H["Feature Transformation\ndv.transform()"]
        F --> H
        H --> I["Prediction\nlr.predict()"]
    end
    
    subgraph "Result Handling"
        I --> J["Create Result DataFrame"]
        J --> K["Add ride_id"]
        K --> L["Save as Parquet\nto_parquet()"]
    end
    
    subgraph "Orchestration"
        M["Prefect/Mage"] -.-> |"Schedule"| A
    end
    
    subgraph "Containerization"
        N["Docker Container"] ---> |"Environment"| A
    end
```

This diagram shows the complete flow of a batch prediction system, connecting code components to their roles in the processing pipeline.

Sources: [cohorts/2024/04-deployment/homework_solution/batch.py:1-62](), [04-deployment/batch/score_deploy.py:1-16]()

## Best Practices

| Practice | Description |
|----------|-------------|
| **Data Validation** | Implement checks for input data quality before processing |
| **Error Handling** | Add robust exception handling for failures during processing |
| **Monitoring** | Track job performance, duration, and success rates |
| **Logging** | Implement detailed logging for troubleshooting |
| **Idempotency** | Ensure jobs can be safely re-run without creating duplicate data |
| **Resource Management** | Optimize resource usage for large batches |
| **Version Control** | Track model and script versions used for each batch run |

## Integration with Model Registry

For more advanced implementations, models can be loaded directly from a model registry like MLflow:

```python
import mlflow

# Set tracking URI if using a remote server
mlflow.set_tracking_uri("http://localhost:5000")

# Load model from registry
run_id = "e1efc53e9bd149078b0c12aeaa6365df"
model_uri = f"runs:/{run_id}/model"
model = mlflow.pyfunc.load_model(model_uri)
```

This ensures that batch jobs always use the most appropriate model version from the registry.

Sources: [04-deployment/load_model.ipynb:1-5](), [04-deployment/README.md:52-59]()

## Bonus: Cloud Storage Integration

For production environments, you can extend the batch script to upload results to cloud storage:

```python
# Example integration with cloud storage (not included in base implementation)
def upload_to_cloud(local_path, cloud_path):
    # Implementation depends on cloud provider (AWS S3, GCP GCS, etc.)
    # Example with AWS S3:
    # import boto3
    # s3 = boto3.client('s3')
    # s3.upload_file(local_path, 'your-bucket', cloud_path)
    pass

# After saving locally, upload to cloud
upload_to_cloud(output_file, f"predictions/yellow_taxi/{year}/{month}/predictions.parquet")
```

Sources: [cohorts/2024/04-deployment/homework.md:139-146]()

---

# Page: Module 5: Monitoring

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

# Page: Evidently and Grafana Setup

# Evidently and Grafana Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05-monitoring/README.md](05-monitoring/README.md)
- [05-monitoring/baseline_model_nyc_taxi_data.ipynb](05-monitoring/baseline_model_nyc_taxi_data.ipynb)
- [05-monitoring/config/grafana_dashboards.yaml](05-monitoring/config/grafana_dashboards.yaml)
- [05-monitoring/config/grafana_datasources.yaml](05-monitoring/config/grafana_datasources.yaml)
- [05-monitoring/dashboards/data_drift.json](05-monitoring/dashboards/data_drift.json)
- [05-monitoring/data/.gitignore](05-monitoring/data/.gitignore)
- [05-monitoring/debugging_nyc_taxi_data.ipynb](05-monitoring/debugging_nyc_taxi_data.ipynb)
- [05-monitoring/dummy_metrics_calculation.py](05-monitoring/dummy_metrics_calculation.py)
- [05-monitoring/evidently_metrics_calculation.py](05-monitoring/evidently_metrics_calculation.py)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/03-orchestration/homework.md](cohorts/2024/03-orchestration/homework.md)
- [cohorts/2024/05-monitoring/homework.md](cohorts/2024/05-monitoring/homework.md)

</details>



This document provides a technical guide on setting up a model monitoring infrastructure using Evidently, PostgreSQL, and Grafana. The monitoring system allows for tracking model drift and data quality metrics over time, providing visibility into model performance in production.

For information about debugging with test suites and reports, see [Debugging with test suites and reports](#5.9).

## Overview

The monitoring setup described in this document enables batch monitoring of ML models by:
1. Calculating data and prediction drift metrics using Evidently
2. Storing these metrics in a PostgreSQL database
3. Visualizing the metrics through Grafana dashboards

The system is containerized using Docker Compose, making it portable and easy to deploy.

Sources: [05-monitoring/README.md:90-151]()

## System Architecture

### Monitoring System Components

The monitoring infrastructure consists of three primary components:

```mermaid
flowchart TD
    subgraph "Metrics Calculation"
        A["Evidently"] --> |"Calculate metrics"| B["Reference data"]
        C["Current data"] --> A
        D["ML Model"] --> |"Generate predictions"| C
        A --> |"Store metrics"| E["PostgreSQL DB"]
    end
    
    subgraph "Storage"
        E --> |"Store drift metrics"| F["dummy_metrics table"]
    end
    
    subgraph "Visualization"
        E --> G["Grafana"]
        G --> |"Display"| H["Drift Dashboard"]
    end
```

Sources: [05-monitoring/README.md:112-121](), [05-monitoring/evidently_metrics_calculation.py:23-31]()

### Monitoring Workflow

The batch monitoring workflow follows these steps:

```mermaid
sequenceDiagram
    participant R as "Reference Data"
    participant C as "Current Data Batch"
    participant E as "Evidently"
    participant P as "PostgreSQL"
    participant G as "Grafana"
    
    Note over R,C: Prepared in baseline_model_nyc_taxi_data.ipynb
    C->>E: Load current data batch
    R->>E: Compare with reference data
    E->>E: Calculate metrics (prediction_drift, num_drifted_columns, share_missing_values)
    E->>P: Store metrics with timestamp
    P->>G: Query metrics
    G->>G: Visualize metrics in dashboards
```

Sources: [05-monitoring/evidently_metrics_calculation.py:64-84](), [05-monitoring/README.md:123-138]()

## Environment Setup

### Prerequisites

To set up the monitoring environment, you need:
- Docker
- Docker Compose (included in Docker Desktop for Mac and Windows)

Sources: [05-monitoring/README.md:95-98]()

### Docker Compose Configuration

The monitoring infrastructure is defined in a docker-compose.yaml file, which sets up the following services:

| Service | Purpose | Port |
|---------|---------|------|
| db (PostgreSQL) | Stores monitoring metrics | Internal |
| adminer | Database management tool | Internal |
| grafana | Visualization dashboards | 3000 |

The Grafana service is configured with data sources and dashboards using volume mounts.

Sources: [05-monitoring/README.md:112-121](), [05-monitoring/README.md:133-135]()

### Starting the Services

To start all services, execute:

```bash
docker-compose up
```

This command launches PostgreSQL, Adminer, and Grafana containers, creating a network between them.

Sources: [05-monitoring/README.md:112-115]()

## Evidently Metrics Calculation

### Metrics Overview

Evidently is used to calculate the following metrics:

1. **Prediction Drift**: Measures how much the distribution of predictions has changed
2. **Dataset Drift**: Counts the number of drifted columns in the dataset
3. **Missing Values**: Tracks the percentage of missing values in the dataset

Sources: [05-monitoring/evidently_metrics_calculation.py:49-53]()

### Database Schema

The metrics are stored in a PostgreSQL table with the following schema:

```
CREATE TABLE dummy_metrics(
    timestamp TIMESTAMP,
    prediction_drift FLOAT,
    num_drifted_columns INTEGER,
    share_missing_values FLOAT
)
```

Sources: [05-monitoring/evidently_metrics_calculation.py:23-31]()

### Calculating and Storing Metrics

The `evidently_metrics_calculation.py` script performs the following operations:

1. Loads reference data and the trained model
2. For each day in the monitoring period:
   - Filters the current day's data
   - Generates predictions using the model
   - Runs Evidently metrics calculation
   - Stores the metrics in PostgreSQL
   - Waits before processing the next day's data

```mermaid
flowchart TD
    A["Load reference data & model"] --> B["Select data for current day"]
    B --> C["Generate predictions"]
    C --> D["Calculate Evidently metrics"]
    D --> E["Store metrics in PostgreSQL"]
    E --> F["Wait for next interval"]
    F --> |"Next day"| B
```

Sources: [05-monitoring/evidently_metrics_calculation.py:35-101]()

### Running the Metrics Calculation

To calculate Evidently metrics and send them to the database, execute:

```bash
python evidently_metrics_calculation.py
```

This script simulates batch monitoring by processing data day by day with a 10-second interval between batches.

Sources: [05-monitoring/README.md:123-129]()

## Grafana Dashboard Configuration

### Data Source Configuration

Grafana is configured to use PostgreSQL as a data source through the `grafana_datasources.yaml` file:

```yaml
datasources:
  - name: PostgreSQL
    type: postgres
    access: proxy
    url: db:5432
    database: test
    user: postgres
    secureJsonData:
      password: 'example'
    jsonData:
      sslmode: 'disable'
```

Sources: [05-monitoring/config/grafana_datasources.yaml:1-18]()

### Dashboard Setup

The Grafana dashboard is configured to display the Evidently metrics as time series:

1. **Prediction Drift** panel: Shows how prediction distributions change over time
2. **Share of Missing Values** panel: Displays the percentage of missing values
3. **Number of Drifted Columns** panel: Shows how many features are experiencing drift

The dashboard is defined in the `data_drift.json` file and loaded automatically by Grafana.

Sources: [05-monitoring/dashboards/data_drift.json:30-392](), [05-monitoring/config/grafana_dashboards.yaml:1-23]()

### Accessing the Dashboard

To access the Grafana dashboard:

1. Open a browser and navigate to `localhost:3000`
2. Log in with username and password `admin`
3. Navigate to `General/Home` menu and click on `Home`
4. Select the `New Dashboard` in the `General` folder

Sources: [05-monitoring/README.md:132-139]()

## Running the Complete Monitoring Example

### Preparation Steps

Before running the monitoring:

1. Create a virtual environment and install requirements:
   ```bash
   python -m venv venv && source ./venv/bin/activate
   pip install -r requirements.txt
   ```

2. Run `baseline_model_nyc_taxi_data.ipynb` to:
   - Download datasets
   - Train the model
   - Create reference dataset

Sources: [05-monitoring/README.md:100-106]()

### End-to-End Workflow

The complete monitoring workflow involves:

1. Start the monitoring infrastructure with `docker-compose up`
2. Run the metrics calculation script with `python evidently_metrics_calculation.py`
3. View the metrics on the Grafana dashboard at `localhost:3000`
4. When finished, stop the services with `docker-compose down`

```mermaid
flowchart LR
    A["Run baseline_model_nyc_taxi_data.ipynb"] --> B["Start docker-compose services"]
    B --> C["Run evidently_metrics_calculation.py"]
    C --> D["View metrics in Grafana dashboard"]
    D --> E["Stop services with docker-compose down"]
```

Sources: [05-monitoring/README.md:90-151]()

## Ad-hoc Debugging

For ad-hoc debugging and deeper analysis, you can use Evidently's TestSuites and Reports by running the `debugging_nyc_taxi_data.ipynb` notebook. This provides more detailed insights into model and data issues.

Sources: [05-monitoring/README.md:142-143]()

---

# Page: Data Drift Detection

# Data Drift Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [05-monitoring/README.md](05-monitoring/README.md)
- [05-monitoring/baseline_model_nyc_taxi_data.ipynb](05-monitoring/baseline_model_nyc_taxi_data.ipynb)
- [05-monitoring/config/grafana_dashboards.yaml](05-monitoring/config/grafana_dashboards.yaml)
- [05-monitoring/config/grafana_datasources.yaml](05-monitoring/config/grafana_datasources.yaml)
- [05-monitoring/dashboards/data_drift.json](05-monitoring/dashboards/data_drift.json)
- [05-monitoring/data/.gitignore](05-monitoring/data/.gitignore)
- [05-monitoring/debugging_nyc_taxi_data.ipynb](05-monitoring/debugging_nyc_taxi_data.ipynb)
- [05-monitoring/dummy_metrics_calculation.py](05-monitoring/dummy_metrics_calculation.py)
- [05-monitoring/evidently_metrics_calculation.py](05-monitoring/evidently_metrics_calculation.py)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/03-orchestration/homework.md](cohorts/2024/03-orchestration/homework.md)
- [cohorts/2024/05-monitoring/homework.md](cohorts/2024/05-monitoring/homework.md)

</details>



This page explains how to implement data drift detection for ML models within the MLOps Zoomcamp framework. Data drift detection is a critical component of model monitoring that helps identify when the statistical properties of your input data change over time, potentially degrading model performance.

For information about setting up the overall monitoring infrastructure with Evidently, PostgreSQL, and Grafana, see [Evidently and Grafana Setup](#6.1). For debugging with test suites and reports, see [Debugging with test suites and reports](#5.9).

## What is Data Drift?

Data drift occurs when the statistical properties of the model inputs change over time, causing potential degradation in model performance. There are several types of drift:

1. **Feature drift** - Changes in the distribution of input features
2. **Prediction drift** - Changes in the distribution of model predictions
3. **Concept drift** - Changes in the relationship between inputs and the target

Monitoring for data drift is essential because it helps identify when models need to be retrained or updated.

Sources: [05-monitoring/README.md:1-89]()

## System Architecture

The data drift detection system consists of three main components:

1. **Evidently** - Python library for calculating drift metrics
2. **PostgreSQL** - Database for storing metrics
3. **Grafana** - Dashboard for visualizing metrics over time

```mermaid
flowchart TD
    subgraph "Data Sources"
        A["Reference Data\n(January 2022)"]
        B["Current Data\n(February 2022)"]
    end

    subgraph "Metrics Calculation"
        C["Evidently Metrics\n - ColumnDriftMetric\n - DatasetDriftMetric\n - DatasetMissingValuesMetric"]
    end

    subgraph "Storage"
        D["PostgreSQL\n(dummy_metrics table)"]
    end

    subgraph "Visualization"
        E["Grafana Dashboard"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
```

The system operates in batch mode, calculating drift metrics on a daily basis by comparing new data against a reference dataset.

Sources: [05-monitoring/evidently_metrics_calculation.py:1-104](), [05-monitoring/README.md:90-150]()

## Setting Up Drift Detection

### Prerequisites

Before implementing data drift detection, ensure you have:

1. Docker and Docker Compose installed
2. Reference data prepared
3. A trained model

```mermaid
flowchart LR
    A["Environment Setup"] --> B["Prepare Reference Data"]
    B --> C["Train Baseline Model"]
    C --> D["Configure Metrics"]
    D --> E["Setup Infrastructure\n(Postgres/Grafana)"]
    E --> F["Implement Metrics Calculation"]
```

Sources: [05-monitoring/README.md:90-106]()

### Preparing Reference Data

The first step is to prepare a reference dataset that represents the expected distribution of your data. In this implementation, we use January 2022 NYC Green Taxi data as our reference.

```python
# Load and prepare reference data
reference_data = pd.read_parquet('data/reference.parquet')
```

The reference data is created from the training dataset and saved for future comparisons.

Sources: [05-monitoring/baseline_model_nyc_taxi_data.ipynb:2-81]()

### Configuring the Database

The metrics are stored in a PostgreSQL database with the following schema:

```sql
create table dummy_metrics(
    timestamp timestamp,
    prediction_drift float,
    num_drifted_columns integer,
    share_missing_values float
)
```

The system uses Docker Compose to set up PostgreSQL and other required services.

Sources: [05-monitoring/evidently_metrics_calculation.py:23-31](), [05-monitoring/README.md:107-121]()

## Implementing Drift Detection with Evidently

### Configuring Metrics

Evidently provides several metrics for detecting drift. In this implementation, we use:

1. `ColumnDriftMetric` - Detects drift in specific columns (features or predictions)
2. `DatasetDriftMetric` - Detects overall drift in the dataset
3. `DatasetMissingValuesMetric` - Monitors the proportion of missing values

```python
# Configure column mapping for Evidently
column_mapping = ColumnMapping(
    prediction='prediction',
    numerical_features=num_features,
    categorical_features=cat_features,
    target=None
)

# Create report with metrics
report = Report(metrics=[
    ColumnDriftMetric(column_name='prediction'),
    DatasetDriftMetric(),
    DatasetMissingValuesMetric()
])
```

Sources: [05-monitoring/evidently_metrics_calculation.py:40-53]()

### Calculating Metrics

The drift metrics are calculated by comparing the current batch of data against the reference data:

```mermaid
flowchart TD
    A["Load Daily Batch Data"] --> B["Apply Model to Get Predictions"]
    B --> C["Run Evidently Report"]
    C --> D["Extract Metrics"]
    D --> E["Store in PostgreSQL"]

    subgraph "Metrics Calculated"
        F["prediction_drift"]
        G["num_drifted_columns"]
        H["share_missing_values"]
    end

    C --> F
    C --> G
    C --> H
    F --> D
    G --> D
    H --> D
```

The system processes each day's data, applies the model to get predictions, calculates metrics, and stores them in PostgreSQL.

Sources: [05-monitoring/evidently_metrics_calculation.py:64-84]()

### Batch Monitoring Implementation

The implementation uses a batch monitoring approach, where metrics are calculated for each day's data:

```python
# For each day in February 2022
for i in range(0, 27):
    # Get data for day i
    current_data = raw_data[(raw_data.lpep_pickup_datetime >= (begin + datetime.timedelta(i))) &
        (raw_data.lpep_pickup_datetime < (begin + datetime.timedelta(i + 1)))]
    
    # Make predictions
    current_data['prediction'] = model.predict(current_data[num_features + cat_features].fillna(0))
    
    # Calculate metrics
    report.run(reference_data=reference_data, current_data=current_data,
        column_mapping=column_mapping)
    
    # Extract and store metrics
    result = report.as_dict()
```

The system calculates metrics with a 10-second delay between batches to simulate continuous monitoring.

Sources: [05-monitoring/evidently_metrics_calculation.py:86-101]()

## Visualizing Drift with Grafana

### Dashboard Configuration

Grafana is used to visualize the metrics stored in PostgreSQL. The dashboard is configured to display:

1. Prediction Drift - Changes in the distribution of model predictions
2. Number of Drifted Columns - How many features have drifted
3. Share of Missing Values - Proportion of missing values in the data

```mermaid
flowchart TD
    A["PostgreSQL\nMetrics Database"] --> B["Grafana\nData Source"]
    B --> C["Data Drift Dashboard"]
    
    subgraph "Dashboard Panels"
        D["Prediction Drift\nTime Series"]
        E["Number of Drifted Columns\nTime Series"]
        F["Share of Missing Values\nTime Series"]
    end
    
    C --> D
    C --> E
    C --> F
```

Sources: [05-monitoring/dashboards/data_drift.json:1-410](), [05-monitoring/README.md:122-139]()

### Accessing the Dashboard

After setting up the system, you can access the Grafana dashboard:

1. In your browser, go to `localhost:3000`
2. Login with username and password (default is `admin`)
3. Navigate to `General/Home` menu and click on `Home`
4. In the folder `General` you will see `New Dashboard`

Sources: [05-monitoring/README.md:132-139]()

## Data Sources and Features Used

The data drift detection system works with the NYC Green Taxi dataset and focuses on the following features:

| Feature Type | Features |
|--------------|----------|
| Numerical | passenger_count, trip_distance, fare_amount, total_amount |
| Categorical | PULocationID, DOLocationID |
| Target | duration_min |
| Prediction | prediction (model output) |

Sources: [05-monitoring/evidently_metrics_calculation.py:40-47](), [05-monitoring/baseline_model_nyc_taxi_data.ipynb:386-393]()

## Drift Detection Workflow

```mermaid
sequenceDiagram
    participant RD as "Reference Data"
    participant CD as "Current Data"
    participant EM as "Evidently Metrics"
    participant DB as "PostgreSQL DB"
    participant GD as "Grafana Dashboard"
    
    Note over RD, CD: Data Preparation Phase
    
    RD->>EM: Load reference data
    CD->>EM: Load current data batch
    
    Note over EM: Metrics Calculation Phase
    
    EM->>EM: Calculate prediction_drift
    EM->>EM: Calculate num_drifted_columns
    EM->>EM: Calculate share_missing_values
    
    EM->>DB: Store metrics with timestamp
    
    Note over DB, GD: Visualization Phase
    
    DB->>GD: Query metrics by time
    GD->>GD: Render time series panels
```

The workflow operates in batch mode, with each batch representing a day's worth of data. For each day, the system:

1. Loads the current batch of data
2. Makes predictions using the model
3. Calculates drift metrics by comparing with reference data
4. Stores the metrics in PostgreSQL
5. Visualizes the metrics in Grafana

Sources: [05-monitoring/evidently_metrics_calculation.py:64-101]()

## Best Practices

When implementing data drift detection, consider the following best practices:

1. **Choose Representative Reference Data**: Your reference dataset should represent the expected distribution of your data.

2. **Monitor Multiple Drift Types**: Track feature drift, prediction drift, and concept drift where possible.

3. **Set Appropriate Thresholds**: Define thresholds for alerts based on your domain knowledge and acceptable performance degradation.

4. **Regular Retraining**: Use drift detection as a signal for when to retrain your model.

5. **Combine with Performance Monitoring**: Data drift often leads to performance degradation, so monitor both together.

Sources: [05-monitoring/README.md:90-150]()

## Debugging Drift Issues

When you detect drift, use Evidently's debug capabilities:

1. **Test Suites**: Create test suites to verify specific data quality aspects
2. **Reports**: Generate detailed reports to understand which features are drifting and how

For detailed information on debugging with test suites and reports, see the [Debugging with test suites and reports](#5.9) page.

Sources: [05-monitoring/README.md:68-71]()

---

# Page: Module 6: Best Practices

# Module 6: Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-best-practices/README.md](06-best-practices/README.md)
- [06-best-practices/code/README.md](06-best-practices/code/README.md)
- [06-best-practices/code/infrastructure/main.tf](06-best-practices/code/infrastructure/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/main.tf](06-best-practices/code/infrastructure/modules/ecr/main.tf)
- [06-best-practices/code/infrastructure/modules/lambda/iam.tf](06-best-practices/code/infrastructure/modules/lambda/iam.tf)
- [06-best-practices/code/infrastructure/modules/s3/main.tf](06-best-practices/code/infrastructure/modules/s3/main.tf)
- [06-best-practices/code/infrastructure/vars/stg.tfvars](06-best-practices/code/infrastructure/vars/stg.tfvars)
- [06-best-practices/code/scripts/deploy_manual.sh](06-best-practices/code/scripts/deploy_manual.sh)
- [06-best-practices/code/scripts/test_cloud_e2e.sh](06-best-practices/code/scripts/test_cloud_e2e.sh)

</details>



This module covers essential best practices for MLOps systems, focusing on code quality, testing strategies, infrastructure management, and continuous integration/deployment. These practices help ensure that ML systems are reliable, reproducible, and maintainable in production environments.

For information about specific tools like Evidently and Grafana used in monitoring ML systems, see [Module 5: Monitoring](#6).

## Overview

Module 6 is divided into two main parts:

1. **Part A: Testing and Code Quality**
   - Testing Python code with pytest
   - Integration tests with docker-compose
   - Testing cloud services with LocalStack
   - Code quality: linting and formatting
   - Git pre-commit hooks
   - Makefiles for workflow automation

2. **Part B: Infrastructure and Automation**
   - Infrastructure-as-Code with Terraform
   - CI/CD with GitHub Actions

## Part A: Testing and Code Quality

### Testing Strategies for ML Systems

#### ML Testing Pyramid

```mermaid
graph TD
    UnitTests["Unit Tests"] -->|"Most Numerous"| IntegrationTests["Integration Tests"]
    IntegrationTests -->|"Fewer"| E2ETests["End-to-End Tests"]
    
    TestComponents["Test Individual Components\npytest"] --> UnitTests
    FastExecution["Fast Execution"] --> UnitTests
    
    TestInteractions["Test Component Interactions\ndocker-compose"] --> IntegrationTests
    TestDependencies["Test with Dependencies\nLocalStack"] --> IntegrationTests
    
    TestWorkflows["Test Complete Workflows\nE2E Scripts"] --> E2ETests
    ProdLikeEnv["Production-like Environment"] --> E2ETests
```

Sources: [06-best-practices/README.md:7-26]()

### Testing Python Code with pytest

The course uses pytest for writing and running tests for Python code in ML systems. This includes:

- Unit tests for individual functions and classes
- Parameterized tests for checking multiple input scenarios
- Fixtures for setting up test environments
- Mocking for isolating components during testing

Testing ML systems requires special considerations:
- Testing data preprocessing pipelines
- Validating model input/output formats
- Ensuring model performance consistency
- Testing prediction endpoints

Sources: [06-best-practices/README.md:7-11]()

### Integration Tests with docker-compose

Integration tests verify that different components of the ML system work correctly together. Docker Compose is used to:

- Create isolated testing environments
- Start multiple interconnected services
- Test data flows between components
- Validate end-to-end functionality

Sources: [06-best-practices/README.md:14-18]()

### Testing Cloud Services with LocalStack

Cloud services like AWS are essential in many ML systems. LocalStack provides a local emulation of AWS services for testing without cloud costs:

- Test S3 bucket operations for model storage
- Validate Kinesis stream processing
- Test Lambda function execution locally
- Ensure correct IAM permissions and roles

This approach allows for faster feedback cycles during development and testing.

Sources: [06-best-practices/README.md:21-25]()

### Code Quality: Linting and Formatting

Maintaining consistent code quality is crucial for ML projects, especially for long-term maintainability. The tools used include:

| Tool   | Purpose                                 | Command Example    |
|--------|----------------------------------------|-------------------|
| isort  | Sort Python imports                     | `isort .`         |
| black  | Format Python code consistently         | `black .`         |
| pylint | Check code against style conventions    | `pylint --recursive=y .` |

These tools can be run manually or automated as part of the development workflow.

Sources: [06-best-practices/README.md:28-32](), [06-best-practices/code/README.md:70-75]()

### Git Pre-commit Hooks

Pre-commit hooks automate code quality checks before each commit, ensuring that code standards are maintained:

- Run automatically before code is committed
- Prevent committing code that doesn't meet quality standards
- Apply consistent formatting
- Check for common issues

Sources: [06-best-practices/README.md:35-39]()

### Makefiles and Make

Makefiles simplify and standardize common development tasks:

```
# Example Makefile commands
make setup         # Set up the development environment
make quality_checks # Run isort, black, and pylint
make test          # Run pytest
```

Using make provides consistent commands across team members and CI/CD systems. The Makefile encapsulates the exact commands needed, making it easier to maintain standardized workflows.

Sources: [06-best-practices/README.md:42-46](), [06-best-practices/code/README.md:67-81](), [06-best-practices/code/README.md:86-90]()

## Part B: Infrastructure and Automation

### Infrastructure as Code with Terraform

#### AWS Stream Pipeline Architecture

```mermaid
graph LR
    InputStream["stg_ride_events\nKinesis Stream"] --> LambdaFunction["stg_prediction_lambda\nLambda Function"]
    LambdaFunction --> OutputStream["stg_ride_predictions\nKinesis Stream"]
    ModelBucket["stg-mlflow-models-code-owners\nS3 Bucket"] --> LambdaFunction
    ECRRepo["stg_stream_model_duration\nECR Repository"] --> LambdaFunction
```

Sources: [06-best-practices/README.md:69](), [06-best-practices/code/infrastructure/main.tf:23-64]()

#### Terraform Configuration Structure

Terraform is used to define and provision the AWS infrastructure required for the ML streaming pipeline. The configuration is organized into modules:

```mermaid
graph TD
    MainTF["main.tf\nRoot Configuration"] --> KinesisModule["modules/kinesis\nStream Configuration"]
    MainTF --> LambdaModule["modules/lambda\nLambda Configuration"]
    MainTF --> S3Module["modules/s3\nModel Storage"]
    MainTF --> ECRModule["modules/ecr\nDocker Image Repository"]
    
    LambdaModule --> IAMFile["modules/lambda/iam.tf\nIAM Permissions"]
    
    VarsFile["vars/stg.tfvars\nEnvironment Variables"] --> MainTF
```

The infrastructure includes:

1. **Kinesis Streams**: Two streams are created - one for incoming ride events (`stg_ride_events`) and one for prediction results (`stg_ride_predictions`).

2. **Lambda Function**: Executes the prediction model on incoming events. The Lambda function is containerized using Docker and stored in ECR.

3. **S3 Bucket**: Stores the ML model artifacts from MLflow.

4. **ECR Repository**: Hosts the Docker image used by the Lambda function.

#### Terraform State Management

Terraform state is stored in an S3 bucket for team collaboration:

```
terraform {
  backend "s3" {
    bucket  = "tf-state-mlops-zoomcamp"
    key     = "mlops-zoomcamp-stg.tfstate"
    region  = "eu-west-1"
    encrypt = true
  }
}
```

This approach allows multiple team members to safely work with the same infrastructure.

#### Deployment Process

The manual deployment process involves:

1. Initializing Terraform: `terraform init`
2. Planning changes: `terraform plan -var-file=vars/stg.tfvars`
3. Applying changes: `terraform apply -var-file=vars/stg.tfvars`
4. Configuring the Lambda environment: `./scripts/deploy_manual.sh`
5. Testing the pipeline: `./scripts/test_cloud_e2e.sh`

Sources: [06-best-practices/README.md:66-106](), [06-best-practices/code/infrastructure/main.tf:1-81](), [06-best-practices/code/infrastructure/vars/stg.tfvars:1-8](), [06-best-practices/code/README.md:127-158]()

### CI/CD with GitHub Actions

#### CI/CD Pipeline Architecture

```mermaid
graph TD
    CodeChanges["Code Changes"] --> PullRequest["Pull Request to develop"]
    PullRequest --> CIWorkflow["ci-tests.yml\nWorkflow"]
    CIWorkflow --> UnitTests["Unit Tests\npytest tests/"]
    CIWorkflow --> IntegrationTests["Integration Tests\ndocker-compose"]
    CIWorkflow --> TerraformPlan["Terraform Plan\nterraform plan"]
    
    MergeToDevelop["Merge to develop"] --> CDWorkflow["cd-deploy.yml\nWorkflow"]
    CDWorkflow --> TerraformApply["Terraform Apply\nterraform apply"]
    CDWorkflow --> BuildPushImage["Build & Push Docker Image\ndocker build & push"]
    CDWorkflow --> UpdateLambda["Update Lambda Config\naws lambda update-function-configuration"]
    
    E2ETest["test_cloud_e2e.sh\nEnd-to-End Test"] --> VerifyPredictions["Verify Kinesis Output"]
```

Sources: [06-best-practices/README.md:112-115](), [06-best-practices/code/README.md:162-168]()

#### Continuous Integration

The CI workflow is triggered on pull requests to the `develop` branch and performs the following steps:

1. Set up the environment
2. Run unit tests with pytest
3. Run integration tests with docker-compose
4. Execute Terraform plan to validate infrastructure changes

This ensures that code changes are properly tested before being merged.

Sources: [06-best-practices/README.md:126-141](), [06-best-practices/code/README.md:164-165]()

#### Continuous Delivery

The CD workflow is triggered when code is merged to the `develop` branch:

1. Execute Terraform plan and apply to update infrastructure
2. Build the Docker image for the Lambda function
3. Push the Docker image to ECR
4. Update the Lambda function configuration with the new image and environment variables

The Lambda environment variables are updated using the AWS CLI:

```bash
variables="{PREDICTIONS_STREAM_NAME=${PREDICTIONS_STREAM_NAME}, MODEL_BUCKET=${MODEL_BUCKET_PROD}, RUN_ID=${RUN_ID}}"
aws lambda update-function-configuration --function-name ${LAMBDA_FUNCTION} --environment "Variables=${variables}"
```

Sources: [06-best-practices/README.md:142-150](), [06-best-practices/code/README.md:166-167](), [06-best-practices/code/scripts/deploy_manual.sh:22-25]()

#### End-to-End Testing

After deployment, the pipeline is tested end-to-end by:

1. Sending test events to the input Kinesis stream
2. Verifying that predictions appear in the output stream

The test script (`test_cloud_e2e.sh`) uses the AWS CLI to send a sample ride event to the input stream:

```bash
aws kinesis put-record \
  --stream-name ${KINESIS_STREAM_INPUT} \
  --partition-key 1 \
  --data '{"ride": {"PULocationID": 130, "DOLocationID": 205, "trip_distance": 3.66}, "ride_id": 156}'
```

Sources: [06-best-practices/code/scripts/test_cloud_e2e.sh:4-14](), [06-best-practices/code/README.md:147-150]()

## Summary

Module 6 provides comprehensive coverage of MLOps best practices focused on:

1. **Quality Assurance**:
   - Testing strategies for ML systems
   - Code quality tools and automation
   - Standardized development workflows

2. **Infrastructure Management**:
   - Infrastructure-as-Code with Terraform
   - AWS resource provisioning and configuration
   - Cloud resource management

3. **Automation**:
   - CI/CD workflows with GitHub Actions
   - Automated testing, building, and deployment
   - End-to-end testing of ML pipelines

These practices collectively ensure that ML systems are reliable, reproducible, and maintainable in production environments.

Sources: [06-best-practices/README.md:1-165]()

---

# Page: Testing ML Systems

# Testing ML Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-best-practices/README.md](06-best-practices/README.md)
- [06-best-practices/code/Makefile](06-best-practices/code/Makefile)
- [06-best-practices/code/README.md](06-best-practices/code/README.md)
- [06-best-practices/code/infrastructure/main.tf](06-best-practices/code/infrastructure/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/main.tf](06-best-practices/code/infrastructure/modules/ecr/main.tf)
- [06-best-practices/code/infrastructure/modules/lambda/iam.tf](06-best-practices/code/infrastructure/modules/lambda/iam.tf)
- [06-best-practices/code/infrastructure/modules/s3/main.tf](06-best-practices/code/infrastructure/modules/s3/main.tf)
- [06-best-practices/code/infrastructure/vars/stg.tfvars](06-best-practices/code/infrastructure/vars/stg.tfvars)
- [06-best-practices/code/integraton-test/run.sh](06-best-practices/code/integraton-test/run.sh)
- [06-best-practices/code/integraton-test/test_docker.py](06-best-practices/code/integraton-test/test_docker.py)
- [06-best-practices/code/integraton-test/test_kinesis.py](06-best-practices/code/integraton-test/test_kinesis.py)
- [06-best-practices/code/lambda_function.py](06-best-practices/code/lambda_function.py)
- [06-best-practices/code/model.py](06-best-practices/code/model.py)
- [06-best-practices/code/plan.md](06-best-practices/code/plan.md)
- [06-best-practices/code/scripts/deploy_manual.sh](06-best-practices/code/scripts/deploy_manual.sh)
- [06-best-practices/code/scripts/publish.sh](06-best-practices/code/scripts/publish.sh)
- [06-best-practices/code/scripts/test_cloud_e2e.sh](06-best-practices/code/scripts/test_cloud_e2e.sh)
- [06-best-practices/code/tests/model_test.py](06-best-practices/code/tests/model_test.py)

</details>



This document provides a comprehensive guide on implementing testing strategies for Machine Learning (ML) systems in the MLOps Zoomcamp project. Proper testing is essential for building reliable, maintainable ML applications that can be deployed with confidence in production environments. This page focuses specifically on testing methodologies for ML components; for infrastructure-as-code testing, see [Infrastructure as Code with Terraform](#7.2), and for CI/CD implementation, see [CI/CD for ML Systems](#7.3).

## Why Testing ML Systems is Important

Testing ML systems presents unique challenges compared to traditional software testing due to:

1. Non-deterministic behavior of ML algorithms
2. Dependency on data quality and distribution
3. Complex integration with data pipelines and serving infrastructure
4. Potential for concept drift and model degradation over time

```mermaid
flowchart TD
    A["ML System Testing Challenges"] --> B["Non-deterministic behavior"]
    A --> C["Data dependencies"]
    A --> D["Infrastructure complexity"]
    A --> E["Model drift over time"]
```

Sources: [06-best-practices/README.md:7-11]()

## Testing Hierarchy for ML Systems

The MLOps Zoomcamp project implements a comprehensive testing strategy with multiple layers:

```mermaid
flowchart TD
    A["ML Testing Hierarchy"] --> B["Unit Tests"]
    A --> C["Integration Tests"]
    A --> D["Cloud Service Tests"]
    A --> E["End-to-End Tests"]
    
    B --> B1["Individual functions"]
    B --> B2["Feature engineering"]
    B --> B3["Prediction logic"]
    
    C --> C1["Container interactions"]
    C --> C2["Service communication"]
    
    D --> D1["LocalStack for AWS"]
    D --> D2["Mock cloud services"]
    
    E --> E1["Complete data flow"]
    E --> E2["Production-like environment"]
```

Sources: [06-best-practices/README.md:7-25](), [06-best-practices/code/plan.md:3-8]()

## Unit Testing with pytest

Unit tests verify the functionality of individual components in isolation. In our ML system, we use pytest to test:

1. Data processing functions
2. Feature engineering logic 
3. Model prediction functions
4. Lambda handler processing

### Example: Unit Testing Model Components

The project includes comprehensive unit tests for the model service functionality:

```mermaid
flowchart TD
    A["model_test.py"] --> B["test_base64_decode()"]
    A --> C["test_prepare_features()"]
    A --> D["test_predict()"]
    A --> E["test_lambda_handler()"]
    
    B --> B1["Verifies correct decoding of base64 data"]
    C --> C1["Validates feature preparation logic"]
    D --> D1["Tests prediction using ModelMock"]
    E --> E1["Verifies event processing in Lambda handler"]
    
    F["ModelMock class"] -.-> D["test_predict()"]
```

Note the use of `ModelMock` class for testing the prediction functionality without requiring a real ML model, which significantly speeds up testing and reduces dependencies.

Sources: [06-best-practices/code/tests/model_test.py:1-103]()

### Key Unit Testing Patterns

1. **Isolated function testing**: Testing individual functions like `base64_decode` in isolation.
2. **Mock models**: Using `ModelMock` to simulate model predictions without loading real models.
3. **Input-output validation**: Verifying that functions produce expected outputs for specific inputs.
4. **Component-level testing**: Testing the `ModelService` class methods independently.

## Integration Testing with Docker Compose

Integration tests verify how different components work together in a controlled environment. The project uses Docker Compose to:

1. Set up isolated testing environments
2. Test container interactions
3. Verify service communication patterns

### Docker Compose Integration Test Flow

```mermaid
flowchart TD
    A["run.sh"] --> B["Build model Docker image"]
    B --> C["Start services with docker-compose"]
    C --> D["Create Kinesis stream"]
    D --> E["Execute test_docker.py"]
    E --> F["Execute test_kinesis.py"]
    F --> G["Cleanup resources"]
    
    H["Local Docker Environment"] -.-> C
    I["LocalStack for AWS"] -.-> D
    J["Model Prediction API"] -.-> E
    K["Kinesis Stream"] -.-> F
```

Sources: [06-best-practices/code/integraton-test/run.sh:1-49](), [06-best-practices/code/integraton-test/test_docker.py:1-37](), [06-best-practices/code/integraton-test/test_kinesis.py:1-59]()

### Key Integration Test Components

1. **Environment setup**: The integration test script builds a Docker image if needed and starts all required services.
2. **API testing**: `test_docker.py` verifies that the model serving API correctly processes input events and returns predictions.
3. **Stream verification**: `test_kinesis.py` confirms that predictions are properly sent to the output Kinesis stream.
4. **Response validation**: Both tests use `DeepDiff` to compare actual responses with expected outputs.

## Testing Cloud Services with LocalStack

Testing cloud-dependent ML systems locally can be challenging. The project uses LocalStack to simulate AWS services:

```mermaid
flowchart LR
    A["ML Application"] --> B["AWS SDK Calls"]
    B --> C["LocalStack"]
    C --> D["Mock Kinesis"]
    C --> E["Mock S3"]
    C --> F["Mock Lambda"]
    
    G["Integration Tests"] -.-> A
    H["Environment Variables"] -.-> B
    I["KINESIS_ENDPOINT_URL=http://localhost:4566"] -.-> H
```

Using LocalStack allows developers to:
1. Test cloud service interactions without AWS credentials
2. Verify AWS SDK functionality without incurring cloud costs 
3. Speed up testing by eliminating network latency
4. Run tests in CI/CD pipelines without cloud dependencies

Sources: [06-best-practices/README.md:21-25](), [06-best-practices/code/README.md:39-54]()

## Test Automation with Make

The project uses Make to standardize and automate testing processes:

| Make Command | Description |
|--------------|-------------|
| `make test` | Run unit tests with pytest |
| `make quality_checks` | Run isort, black, and pylint |
| `make build` | Run quality checks and tests, then build Docker image |
| `make integration_test` | Run integration tests with docker-compose |
| `make publish` | Run all tests and publish the model |

This automation ensures consistent testing practices and simplifies the testing workflow.

Sources: [06-best-practices/code/Makefile:1-23](), [06-best-practices/code/README.md:67-81]()

## End-to-End Testing

End-to-end tests verify the complete ML system workflow, from data ingestion to prediction output. The project includes scripts for end-to-end testing in both local and cloud environments:

### Local End-to-End Testing

The local end-to-end test uses Docker and LocalStack to simulate the entire prediction workflow:

1. Send test data to input Kinesis stream
2. Process data through Lambda function
3. Verify output in prediction Kinesis stream

### Cloud End-to-End Testing

For testing with actual AWS resources:

```mermaid
flowchart LR
    A["test_cloud_e2e.sh"] --> B["Configure AWS region and resources"]
    B --> C["Put test record to input stream"]
    C --> D["Lambda processes record (async)"]
    D --> E["Prediction written to output stream"]
```

Sources: [06-best-practices/code/scripts/test_cloud_e2e.sh:1-19]()

## Best Practices for ML Testing

1. **Use mock models for unit tests**: Create simplified model mocks like `ModelMock` to speed up testing.
2. **Parameterize tests with different inputs**: Test model behavior with various input patterns.
3. **Test feature engineering separately**: Verify that feature transformation works correctly.
4. **Validate prediction outputs**: Check both structure and reasonable value ranges.
5. **Test model loading**: Ensure models can be loaded correctly from storage.
6. **Test with production-like data**: Use realistic data samples that represent production scenarios.
7. **Automate all tests**: Incorporate tests into CI/CD workflows for continuous verification.

## Testing in CI/CD Pipeline

Testing is integrated into the CI/CD pipeline to ensure code quality and functionality:

```mermaid
flowchart TD
    A["GitHub Actions CI/CD"] --> B["Pull Request"]
    A --> C["Merge to develop"]
    
    B --> D["Environment setup"]
    D --> E["Quality checks"]
    E --> F["Unit tests"]
    F --> G["Integration tests"]
    G --> H["Terraform plan"]
    
    C --> I["Terraform plan"]
    I --> J["Terraform apply"]
    J --> K["Build & push Docker image"]
    K --> L["Update Lambda configuration"]
```

Sources: [06-best-practices/code/README.md:162-168](), [06-best-practices/README.md:133-141]()

## Conclusion

Testing ML systems requires a comprehensive approach that covers both the ML-specific components and the infrastructure that supports them. The MLOps Zoomcamp project demonstrates best practices for testing at multiple levels, from unit tests of individual functions to integration tests of containerized services and end-to-end tests of the complete workflow.

By following these testing practices, ML engineers can build more reliable, maintainable ML systems that perform consistently in production environments.

---

# Page: Infrastructure as Code with Terraform

# Infrastructure as Code with Terraform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [06-best-practices/AWS-stream-pipeline.png](06-best-practices/AWS-stream-pipeline.png)
- [06-best-practices/README.md](06-best-practices/README.md)
- [06-best-practices/code/README.md](06-best-practices/code/README.md)
- [06-best-practices/code/infrastructure/main.tf](06-best-practices/code/infrastructure/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/main.tf](06-best-practices/code/infrastructure/modules/ecr/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/variables.tf](06-best-practices/code/infrastructure/modules/ecr/variables.tf)
- [06-best-practices/code/infrastructure/modules/kinesis/main.tf](06-best-practices/code/infrastructure/modules/kinesis/main.tf)
- [06-best-practices/code/infrastructure/modules/kinesis/variables.tf](06-best-practices/code/infrastructure/modules/kinesis/variables.tf)
- [06-best-practices/code/infrastructure/modules/lambda/iam.tf](06-best-practices/code/infrastructure/modules/lambda/iam.tf)
- [06-best-practices/code/infrastructure/modules/lambda/main.tf](06-best-practices/code/infrastructure/modules/lambda/main.tf)
- [06-best-practices/code/infrastructure/modules/s3/main.tf](06-best-practices/code/infrastructure/modules/s3/main.tf)
- [06-best-practices/code/infrastructure/vars/stg.tfvars](06-best-practices/code/infrastructure/vars/stg.tfvars)
- [06-best-practices/code/scripts/deploy_manual.sh](06-best-practices/code/scripts/deploy_manual.sh)
- [06-best-practices/code/scripts/test_cloud_e2e.sh](06-best-practices/code/scripts/test_cloud_e2e.sh)

</details>



This document provides a comprehensive guide to implementing MLOps infrastructure using Terraform. It focuses on setting up a stream-based pipeline infrastructure in AWS that enables machine learning model deployment and prediction serving. For information about CI/CD implementation, see [CI/CD with GitHub Actions](#7.3).

## 1. Introduction to Infrastructure as Code

Infrastructure as Code (IaC) is an approach that allows you to define and provision infrastructure resources using configuration files rather than manual processes. Terraform is an open-source IaC tool that enables you to define both cloud and on-premises resources in human-readable configuration files and manage the infrastructure's lifecycle.

In the context of MLOps, IaC provides several benefits:

- **Reproducibility**: Infrastructure can be reliably recreated across environments
- **Version control**: Infrastructure changes can be tracked alongside code changes
- **Automation**: Reduces manual errors and enables CI/CD integration
- **Documentation**: The configuration itself serves as documentation

Sources: [06-best-practices/README.md:66-77]()

## 2. Stream-based Pipeline Architecture

The infrastructure we'll be implementing forms a streaming architecture for ML model serving. This architecture enables real-time prediction capabilities with proper monitoring.

```mermaid
flowchart LR
    subgraph "AWS Infrastructure"
        A["Kinesis Stream\n(ride_events)"] --> B["Lambda Function\n(prediction_lambda)"]
        B --> C["Kinesis Stream\n(ride_predictions)"]
        B -.- D["S3 Bucket\n(model artifacts)"]
        E["ECR\n(Docker Image)"] -.- B
    end
    
    Client --> A
    C --> Monitoring
```

The architecture consists of:

1. **Input Kinesis Stream**: Receives ride events data
2. **Prediction Lambda**: Loads the ML model and generates predictions
3. **Output Kinesis Stream**: Stores prediction results
4. **S3 Bucket**: Stores ML model artifacts
5. **ECR Repository**: Stores Docker images for Lambda functions

Sources: [06-best-practices/AWS-stream-pipeline.png](), [06-best-practices/README.md:68-74]()

## 3. Terraform Project Structure

The Terraform code in this project is structured into modules to improve maintainability and reusability.

```mermaid
flowchart TD
    A["main.tf"] --> B["Module: kinesis"]
    A --> C["Module: lambda"]
    A --> D["Module: s3"]
    A --> E["Module: ecr"]
    
    B --> B1["aws_kinesis_stream"]
    C --> C1["aws_lambda_function"]
    C --> C2["IAM Resources"]
    D --> D1["aws_s3_bucket"]
    E --> E1["aws_ecr_repository"]
```

The main components include:

- **Root Module**: Defines the overall infrastructure setup
- **Kinesis Module**: Creates and configures Kinesis data streams
- **Lambda Module**: Sets up Lambda functions with necessary permissions
- **S3 Module**: Creates S3 buckets for model storage
- **ECR Module**: Creates and configures ECR repositories for container images

Sources: [06-best-practices/code/infrastructure/main.tf](), [06-best-practices/code/infrastructure/modules/]()

## 4. Terraform Resources

### 4.1. Kinesis Streams

The project uses two Kinesis streams:
1. **Source stream** (`ride_events`): Receives incoming ride data
2. **Output stream** (`ride_predictions`): Stores prediction results

```mermaid
flowchart LR
    subgraph "Kinesis Module"
        A["aws_kinesis_stream Resource"] -->|"Creates"| B["Stream with Specified Shards"]
        B -->|"Produces"| C["Stream ARN for Lambda"]
    end
```

The Kinesis module defines:
- Stream name with appropriate prefixes
- Shard count for throughput control
- Retention period for data persistence
- Shard-level metrics for monitoring

Sources: [06-best-practices/code/infrastructure/modules/kinesis/main.tf](), [06-best-practices/code/infrastructure/modules/kinesis/variables.tf]()

### 4.2. Lambda Function

The Lambda function is the core processing component that:
1. Receives events from the source Kinesis stream
2. Loads the ML model from S3
3. Makes predictions
4. Sends results to the output Kinesis stream

```mermaid
flowchart TB
    subgraph "Lambda Module"
        A["aws_lambda_function"] --> B["aws_iam_role"]
        A --> C["Event Source Mapping"]
        B --> D["IAM Policies"]
        
        subgraph "IAM Policies"
            D1["Kinesis Access"]
            D2["Logging"]
            D3["S3 Access"]
        end
        
        D --> D1
        D --> D2
        D --> D3
    end
```

The Lambda function uses:
- Container images from ECR for execution environment
- IAM roles and policies for secure access to other AWS services
- Environment variables for configuration
- Event source mapping to connect to Kinesis

Sources: [06-best-practices/code/infrastructure/modules/lambda/main.tf](), [06-best-practices/code/infrastructure/modules/lambda/iam.tf]()

### 4.3. S3 Bucket

The S3 bucket stores ML model artifacts that are loaded by the Lambda function.

```mermaid
flowchart TB
    subgraph "S3 Module"
        A["aws_s3_bucket Resource"] -->|"Creates"| B["Bucket with Private ACL"]
        B -->|"Provides"| C["Bucket Name for Lambda"]
    end
```

The S3 module is simple but critical since it must be:
- Properly secured with access controls
- Accessible to the Lambda function via IAM policies
- Configured for efficient storage and retrieval of model artifacts

Sources: [06-best-practices/code/infrastructure/modules/s3/main.tf]()

### 4.4. ECR Repository

The ECR repository stores Docker images used by the Lambda function.

```mermaid
flowchart TB
    subgraph "ECR Module"
        A["aws_ecr_repository Resource"] -->|"Creates"| B["Repository for Images"]
        C["null_resource"] -->|"Builds & Pushes"| D["Docker Image"]
        D -->|"Stored in"| B
        B -->|"Provides"| E["Image URI for Lambda"]
    end
```

The ECR module:
- Creates a repository with appropriate naming
- Handles image building and pushing
- Manages image tags for version control
- Provides image URIs for Lambda functions

Sources: [06-best-practices/code/infrastructure/modules/ecr/main.tf](), [06-best-practices/code/infrastructure/modules/ecr/variables.tf]()

## 5. Setup and Execution

Setting up and running the infrastructure involves several steps:

### 5.1. Prerequisites

Before you begin, you need to install and configure:
- AWS CLI
- Terraform client
- Docker (for image building)

You'll also need:
- AWS credentials configured locally
- Proper AWS permissions to create the resources

Sources: [06-best-practices/code/README.md:97-104]()

### 5.2. AWS Configuration

```mermaid
flowchart TD
    A["Configure AWS CLI"] -->|"aws configure"| B["Set Credentials"]
    B --> C["Verify Configuration"]
    C -->|"aws sts get-caller-identity"| D["Confirmed Access"]
```

Configure AWS credentials:
1. Run `aws configure` 
2. Enter your AWS Access Key ID and Secret Access Key
3. Specify the region (e.g., eu-west-1)
4. Verify access with `aws sts get-caller-identity`

Sources: [06-best-practices/code/README.md:106-121]()

### 5.3. Terraform Execution

The process for executing Terraform involves:

```mermaid
flowchart TB
    A["Initialize Terraform"] -->|"terraform init"| B["State Initialized"]
    B --> C["Plan Infrastructure"]
    C -->|"terraform plan -var-file=vars/stg.tfvars"| D["Plan Created"]
    D --> E["Apply Infrastructure"]
    E -->|"terraform apply -var-file=vars/stg.tfvars"| F["Infrastructure Deployed"]
    F --> G["Deploy Model Artifacts"]
    G -->|"deploy_manual.sh"| H["Configuration Updated"]
    H --> I["Test Pipeline"]
    I -->|"test_cloud_e2e.sh"| J["Verification Complete"]
    
    K["Cleanup"] -->|"terraform destroy"| L["Resources Removed"]
```

Key steps in the execution flow:
1. **Initialize**: Set up Terraform state (run once)
2. **Plan**: Preview the changes to be made
3. **Apply**: Create or update the infrastructure
4. **Configure**: Set up the Lambda environment variables and model artifacts
5. **Test**: Verify the pipeline end-to-end
6. **Destroy**: Clean up resources when finished

Sources: [06-best-practices/code/README.md:127-158]()

## 6. Configuration Files

### 6.1. Variable Definitions

The infrastructure is configured through variable files:

```
source_stream_name = "stg_ride_events"
output_stream_name = "stg_ride_predictions"
model_bucket = "stg-mlflow-models-code-owners"
lambda_function_local_path = "../lambda_function.py"
docker_image_local_path = "../Dockerfile"
ecr_repo_name = "stg_stream_model_duration"
lambda_function_name = "stg_prediction_lambda"
```

These variables define the names and paths used throughout the infrastructure.

Sources: [06-best-practices/code/infrastructure/vars/stg.tfvars]()

### 6.2. Main Terraform Configuration

The main Terraform configuration ties everything together:

```mermaid
flowchart TB
    A["main.tf"] -->|"Creates"| B["AWS Resources"]
    
    subgraph "Resources"
        B1["Source Kinesis Stream"]
        B2["Output Kinesis Stream"]
        B3["S3 Bucket"]
        B4["ECR Repository"]
        B5["Lambda Function"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    C["Outputs"] --> D["Resource IDs for Scripts"]
```

The main configuration:
- Uses a remote backend for state management
- Defines provider configuration
- Creates modules with appropriate variables
- Sets up resource dependencies
- Provides outputs for CI/CD and scripts

Sources: [06-best-practices/code/infrastructure/main.tf]()

## 7. Post-Deployment Configuration

After deploying the infrastructure, you need to:

1. **Copy model artifacts**: Transfer ML model files to the S3 bucket
2. **Update Lambda configuration**: Set environment variables for model reference
3. **Verify deployment**: Test the pipeline end-to-end

```mermaid
flowchart LR
    A["Deploy Script"] -->|"Sync Model Files"| B["S3 Bucket"]
    A -->|"Update Environment Variables"| C["Lambda Function"]
    D["Test Script"] -->|"Send Test Event"| E["Input Kinesis Stream"]
    E --> C
    C --> F["Output Kinesis Stream"]
```

The deploy script handles:
- Retrieving the latest model run ID
- Synchronizing model files to S3
- Updating Lambda environment variables with the correct model bucket and run ID

Sources: [06-best-practices/code/scripts/deploy_manual.sh](), [06-best-practices/code/scripts/test_cloud_e2e.sh]()

## 8. End-to-End Testing

Testing the pipeline involves:

1. Sending a test event to the input Kinesis stream
2. Lambda processing the event
3. Verifying the output in the output Kinesis stream

The test script creates a sample ride event JSON with:
- PULocationID
- DOLocationID
- trip_distance
- ride_id

This test verifies that the entire infrastructure is working correctly.

Sources: [06-best-practices/code/scripts/test_cloud_e2e.sh]()

## 9. Best Practices and Considerations

When implementing Infrastructure as Code with Terraform, consider these best practices:

1. **State Management**: Use remote state storage (like S3) for team collaboration
2. **Variable Isolation**: Separate environment-specific variables into different files
3. **Module Structure**: Design reusable modules for common infrastructure patterns
4. **Security**: Implement proper IAM policies with least privilege principles
5. **CI/CD Integration**: Automate infrastructure deployments through CI/CD pipelines
6. **Documentation**: Document module inputs, outputs, and dependencies
7. **Testing**: Implement infrastructure testing where possible
8. **Cost Management**: Be aware of resource costs and implement proper tagging

Following these practices will lead to more maintainable and robust infrastructure deployments.

Sources: [06-best-practices/README.md:76-77](), [06-best-practices/code/README.md:127-158]()

## 10. Conclusion

Infrastructure as Code with Terraform provides a powerful approach for managing MLOps infrastructure. By defining your AWS resources in Terraform configuration files, you can ensure consistent, repeatable deployments across environments and integrate infrastructure changes into your development workflow.

The stream-based ML serving pipeline implemented in this example provides a foundation that can be extended for more complex MLOps scenarios.

---

# Page: CI/CD for ML Systems

# CI/CD for ML Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-best-practices/README.md](06-best-practices/README.md)
- [06-best-practices/code/Makefile](06-best-practices/code/Makefile)
- [06-best-practices/code/README.md](06-best-practices/code/README.md)
- [06-best-practices/code/infrastructure/main.tf](06-best-practices/code/infrastructure/main.tf)
- [06-best-practices/code/infrastructure/modules/ecr/main.tf](06-best-practices/code/infrastructure/modules/ecr/main.tf)
- [06-best-practices/code/infrastructure/modules/lambda/iam.tf](06-best-practices/code/infrastructure/modules/lambda/iam.tf)
- [06-best-practices/code/infrastructure/modules/s3/main.tf](06-best-practices/code/infrastructure/modules/s3/main.tf)
- [06-best-practices/code/infrastructure/vars/stg.tfvars](06-best-practices/code/infrastructure/vars/stg.tfvars)
- [06-best-practices/code/integraton-test/run.sh](06-best-practices/code/integraton-test/run.sh)
- [06-best-practices/code/plan.md](06-best-practices/code/plan.md)
- [06-best-practices/code/scripts/deploy_manual.sh](06-best-practices/code/scripts/deploy_manual.sh)
- [06-best-practices/code/scripts/publish.sh](06-best-practices/code/scripts/publish.sh)
- [06-best-practices/code/scripts/test_cloud_e2e.sh](06-best-practices/code/scripts/test_cloud_e2e.sh)

</details>



## Purpose

This document describes the implementation of Continuous Integration and Continuous Delivery (CI/CD) for Machine Learning systems in the MLOps Zoomcamp project. It covers setting up automated pipelines using GitHub Actions to build, test, and deploy ML systems to AWS. For information about Infrastructure as Code implementation, see [Infrastructure as Code with Terraform](#7.2).

Sources: [06-best-practices/README.md:111-122]()

## CI/CD Pipeline Overview

The CI/CD pipeline automates the process of testing and deploying machine learning models as part of a streaming prediction service. It is designed to handle the unique aspects of ML systems, including model artifacts, container images, and infrastructure provisioning.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "GitHub Repository"
        code["ML Code"] --> pr["Pull Request"]
        pr --> ci["CI Workflow"]
        ci --> merge["Merge to develop"]
        merge --> cd["CD Workflow"]
    end
    
    subgraph "AWS Infrastructure"
        ecr["ECR Repository"]
        lambda["Lambda Function"]
        s3["S3 Bucket (Model Artifacts)"]
        input["Input Kinesis Stream"]
        output["Output Kinesis Stream"]
    end
    
    cd --> ecr
    ecr --> lambda
    s3 --> lambda
    input --> lambda
    lambda --> output
```

The pipeline involves:

1. Code changes are submitted via pull requests
2. CI workflow runs tests automatically on pull requests
3. After approval and merge, CD workflow deploys to AWS
4. The deployed system processes data through Kinesis streams using Lambda

Sources: [06-best-practices/README.md:114-121](), [06-best-practices/code/README.md:162-168]()

## Workflow Components

The CI/CD implementation consists of two main GitHub Action workflows:

| Workflow | Trigger | Purpose | File |
|----------|---------|---------|------|
| CI (Continuous Integration) | Pull request to `develop` branch | Run tests and validate code quality | `.github/workflows/ci-tests.yml` |
| CD (Continuous Delivery) | Push to `develop` branch | Deploy to AWS | `.github/workflows/cd-deploy.yml` |

Sources: [06-best-practices/README.md:133-149](), [06-best-practices/code/README.md:164-167]()

## Continuous Integration

The CI workflow automates testing to ensure code quality and functionality before merging changes.

```mermaid
graph TD
    A["Pull Request to develop"] --> B["GitHub Actions CI Workflow"]
    B --> C["Environment Setup"]
    C --> D["Quality Checks"]
    D --> E["Unit Tests"]
    E --> F["Integration Tests"]
    F --> G["Terraform Plan"]
    
    subgraph "Quality Checks"
        D1["isort"] --> D2["black"]
        D2 --> D3["pylint"]
    end
    
    subgraph "Integration Tests"
        F1["Setup LocalStack"] --> F2["Docker Tests"]
        F2 --> F3["Kinesis Tests"]
    end
```

### CI Steps:

1. **Environment Setup**: Configure Python, AWS credentials, and dependencies
2. **Quality Checks**: Run code formatting and linting tools via `make quality_checks`
3. **Unit Tests**: Execute tests with pytest 
4. **Integration Tests**: Test service with LocalStack (AWS emulation)
5. **Terraform Plan**: Validate infrastructure changes without applying them

Sources: [06-best-practices/README.md:133-141](), [06-best-practices/code/Makefile:7-10](), [06-best-practices/code/integraton-test/run.sh:1-50]()

## Continuous Delivery

The CD workflow automates deployment to AWS after code has been merged to the develop branch.

```mermaid
graph TD
    A["Push to develop"] --> B["GitHub Actions CD Workflow"]
    B --> C["Terraform Plan"]
    C --> D["Terraform Apply"]
    D --> E["Build Docker Image"]
    E --> F["Push to ECR"]
    F --> G["Update Lambda Configuration"]
    
    subgraph "Lambda Configuration Update"
        G1["Set RUN_ID"] --> G2["Set Environment Variables"]
        G2 --> G3["Update Lambda Function"]
    end
```

### CD Steps:

1. **Terraform Plan & Apply**: Create/update AWS infrastructure 
2. **Docker Build & Push**: Build ML model container and push to ECR
3. **Lambda Configuration Update**: Update Lambda function with new image and environment variables

Sources: [06-best-practices/README.md:142-149](), [06-best-practices/code/scripts/deploy_manual.sh:21-25]()

## Infrastructure Components

The CI/CD pipeline manages several AWS components through Terraform:

```mermaid
graph TB
    subgraph "Terraform Modules"
        main["main.tf"] --> kinesis["kinesis module"]
        main --> s3["s3 module"]
        main --> ecr["ecr module"]
        main --> lambda["lambda module"]
    end
    
    subgraph "AWS Resources"
        in_stream["source_kinesis_stream (ride_events)"]
        out_stream["output_kinesis_stream (ride_predictions)"]
        bucket["s3_bucket (model artifacts)"]
        repo["ecr_image (Docker repository)"]
        function["lambda_function (prediction service)"]
    end
    
    kinesis --> in_stream
    kinesis --> out_stream
    s3 --> bucket
    ecr --> repo
    lambda --> function
    in_stream --> function
    function --> out_stream
    bucket --> function
    repo --> function
```

The infrastructure includes:

1. **Kinesis Streams**: For streaming data input and predictions output
2. **S3 Bucket**: Stores ML model artifacts with versioning
3. **ECR Repository**: Hosts Docker images for Lambda
4. **Lambda Function**: Runs the ML prediction service using the Docker image

Sources: [06-best-practices/code/infrastructure/main.tf:22-64](), [06-best-practices/code/infrastructure/vars/stg.tfvars:1-7]()

## Implementation Details

### Lambda Function Configuration

After deployment, the Lambda function configuration is updated to use the new Docker image and set required environment variables:

```bash
# Set environment variables for the Lambda function
variables="{PREDICTIONS_STREAM_NAME=${PREDICTIONS_STREAM_NAME}, MODEL_BUCKET=${MODEL_BUCKET_PROD}, RUN_ID=${RUN_ID}}"

# Update Lambda configuration
aws lambda update-function-configuration --function-name ${LAMBDA_FUNCTION} --environment "Variables=${variables}"
```

These environment variables are crucial for the Lambda function's operation:
- `MODEL_BUCKET`: S3 bucket containing model artifacts
- `RUN_ID`: Specific model version identifier
- `PREDICTIONS_STREAM_NAME`: Output Kinesis stream name

Sources: [06-best-practices/code/scripts/deploy_manual.sh:22-25](), [06-best-practices/code/README.md:170-172]()

### IAM Permissions

The Lambda function requires specific permissions to access other AWS services:

1. **Kinesis Access**: Read from input stream and write to output stream
2. **S3 Access**: Read model artifacts from the S3 bucket
3. **CloudWatch**: Write logs for monitoring

These permissions are defined in Terraform using IAM roles and policies:

```mermaid
graph TD
    A["aws_iam_role.iam_lambda"] --> B["Assume Role Policy"]
    A --> C["IAM Policies"]
    
    C --> D["allow_kinesis_processing"]
    C --> E["allow_logging"]
    C --> F["lambda_s3_role_policy"]
    
    D --> G["Kinesis Stream Access"]
    E --> H["CloudWatch Logs Access"]
    F --> I["S3 Bucket Access"]
```

Sources: [06-best-practices/code/infrastructure/modules/lambda/iam.tf:1-165]()

### Integration Testing with LocalStack

Integration tests use LocalStack to simulate AWS services locally:

```bash
# Start LocalStack and other services
docker-compose up -d

# Create Kinesis stream in LocalStack
aws --endpoint-url=http://localhost:4566 \
    kinesis create-stream \
    --stream-name ${PREDICTIONS_STREAM_NAME} \
    --shard-count 1

# Run integration tests
pipenv run python test_docker.py
pipenv run python test_kinesis.py
```

This allows testing of AWS interactions without incurring costs or affecting production resources.

Sources: [06-best-practices/code/integraton-test/run.sh:18-46]()

## End-to-End Workflow

The complete CI/CD process for the ML system:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GitHub as GitHub Repository
    participant CI as CI Workflow
    participant CD as CD Workflow
    participant TF as Terraform
    participant AWS as AWS Services
    
    Dev->>GitHub: Create PR to develop
    GitHub->>CI: Trigger CI Workflow
    CI->>CI: Setup Environment
    CI->>CI: Quality Checks
    CI->>CI: Run Unit Tests
    CI->>CI: Run Integration Tests
    CI->>TF: Terraform Plan
    CI->>GitHub: Update PR Status
    
    Dev->>GitHub: Merge PR to develop
    GitHub->>CD: Trigger CD Workflow
    CD->>TF: Terraform Plan
    CD->>TF: Terraform Apply
    TF->>AWS: Create/Update Infrastructure
    CD->>AWS: Build & Push Docker Image
    CD->>AWS: Update Lambda Configuration
    
    Note over AWS: Deployed ML Service
    AWS->>AWS: Process Events from Kinesis
    AWS->>AWS: Generate Predictions
    AWS->>AWS: Output to Kinesis
```

## Testing the Deployment

After deployment, you can test the ML pipeline end-to-end using a script that sends sample data to the input Kinesis stream:

```bash
aws kinesis put-record \
    --stream-name ${KINESIS_STREAM_INPUT} \
    --partition-key 1 \
    --data '{
        "ride": {
            "PULocationID": 130,
            "DOLocationID": 205,
            "trip_distance": 3.66
        },
        "ride_id": 156
    }'
```

You can then check CloudWatch logs or the output Kinesis stream for results.

Sources: [06-best-practices/code/scripts/test_cloud_e2e.sh:1-19]()

## Best Practices

1. **Make-based Automation**: Use Makefiles to standardize commands for quality checks, testing, and building
2. **Environment Variables**: Keep configuration separate from code
3. **Infrastructure as Code**: Manage all infrastructure with Terraform
4. **Automated Testing**: Include unit tests, integration tests, and end-to-end tests
5. **Version Control**: Version all components (code, infrastructure, models)
6. **Pre-commit Hooks**: Use Git pre-commit hooks to ensure code quality
7. **Continuous Monitoring**: Monitor the deployed ML system

Sources: [06-best-practices/code/Makefile:1-23](), [06-best-practices/code/plan.md:1-12]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-best-practices/code/.vscode/settings.json](06-best-practices/code/.vscode/settings.json)
- [06-best-practices/code/Pipfile](06-best-practices/code/Pipfile)
- [06-best-practices/code/Pipfile.lock](06-best-practices/code/Pipfile.lock)
- [06-best-practices/code/integraton-test/event.json](06-best-practices/code/integraton-test/event.json)
- [06-best-practices/code/pyproject.toml](06-best-practices/code/pyproject.toml)
- [06-best-practices/code/tests/data.b64](06-best-practices/code/tests/data.b64)

</details>



This document outlines the dependency management approaches and best practices used in the MLOps Zoomcamp project. It covers the tools, configuration files, and workflows used to ensure reproducible ML environments, consistent development practices, and reliable deployment. For information about continuous integration and deployment pipelines, see [CI/CD for ML Systems](#7.3).

## Why Dependency Management Matters in ML Projects

Machine learning projects face unique dependency management challenges:

- Model reproducibility requires exact package versions
- Complex dependency trees between data, ML, and cloud libraries
- Differences between development and production environments
- Need for consistent environments across team members

## Dependency Management Tools Used

The MLOps Zoomcamp project uses a comprehensive approach to dependency management through multiple complementary tools:

```mermaid
flowchart TD
    A["Dependency Management Tools"] --> B["Pipenv"]
    A --> C["pyproject.toml"]
    A --> D["VSCode Configuration"]

    B --> B1["Runtime Dependencies"]
    B --> B2["Development Dependencies"]
    B --> B3["Version Locking"]

    C --> C1["Black Configuration"]
    C --> C2["isort Configuration"]
    C --> C3["Pylint Configuration"]

    D --> D1["Testing Settings"]
    D --> D2["Linting Settings"]
```

Sources: [06-best-practices/code/Pipfile:1-20](), [06-best-practices/code/pyproject.toml:1-19](), [06-best-practices/code/.vscode/settings.json:1-9]()

## Primary Dependency Management with Pipenv

Pipenv is the primary tool used for managing Python dependencies in the project. It combines virtual environment management with package management.

### Pipfile Structure

The `Pipfile` defines both runtime and development dependencies with version constraints:

```mermaid
flowchart TD
    A["Pipfile"] --> B["[source]"]
    A --> C["[packages]"]
    A --> D["[dev-packages]"]
    A --> E["[requires]"]

    C --> P1["boto3 = *"]
    C --> P2["mlflow = *"]
    C --> P3["scikit-learn = ==1.0.2"]

    D --> D1["pytest = *"]
    D --> D2["deepdiff = *"]
    D --> D3["pylint = ==2.14.4"]
    D --> D4["black = *"]
    D --> D5["isort = *"]
    D --> D6["pre-commit = *"]

    E --> E1["python_version = 3.9"]
```

Sources: [06-best-practices/code/Pipfile:1-20]()

### Runtime Dependencies

The project relies on three main packages:

| Package | Version | Purpose |
|---------|---------|---------|
| scikit-learn | 1.0.2 (pinned) | ML model development |
| mlflow | * (latest) | Experiment tracking and model management |
| boto3 | * (latest) | AWS integration for cloud deployments |

Sources: [06-best-practices/code/Pipfile:6-9]()

### Development Dependencies

The development dependencies focus on code quality and testing:

| Package | Purpose |
|---------|---------|
| pytest | Unit and integration testing |
| deepdiff | Comparing complex nested structures in tests |
| pylint | Code linting with specific version (2.14.4) |
| black | Code formatting |
| isort | Import sorting |
| pre-commit | Git hooks for quality checks |

Sources: [06-best-practices/code/Pipfile:11-16]()

### Dependency Locking with Pipfile.lock

The `Pipfile.lock` file ensures deterministic builds by pinning all dependencies (including transitive ones) to specific versions. This extensive file guarantees that the exact same environment can be reproduced across different systems.

Sources: [06-best-practices/code/Pipfile.lock:1-625]()

## Code Quality Tool Configuration

### Linting Configuration

Pylint is configured in `pyproject.toml` with specific rules disabled:

```toml
[tool.pylint.messages_control]

disable = [
    "missing-function-docstring",
    "missing-final-newline",
    "missing-class-docstring",
    "missing-module-docstring",
    "invalid-name",
    "too-few-public-methods"
]
```

Sources: [06-best-practices/code/pyproject.toml:1-10]()

### Formatting Configuration

Black and isort are configured to ensure consistent code formatting:

```toml
[tool.black]
line-length = 88
target-version = ['py39']
skip-string-normalization = true

[tool.isort]
multi_line_output = 3
length_sort = true
```

Sources: [06-best-practices/code/pyproject.toml:12-19]()

## IDE Integration

VSCode is configured to work with the project's dependency management and code quality tools:

```json
{
    "python.testing.pytestArgs": [
        "tests"
    ],
    "python.testing.unittestEnabled": false,
    "python.testing.pytestEnabled": true,
    "python.linting.pylintEnabled": true,
    "python.linting.enabled": true
}
```

Sources: [06-best-practices/code/.vscode/settings.json:1-9]()

## Dependency Management Workflow

The MLOps Zoomcamp project follows a specific workflow for dependency management:

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant P as "Pipenv"
    participant V as "Version Control"
    participant C as "CI/CD Pipeline"

    D->>P: "pipenv install package"
    P->>P: "Update Pipfile and Pipfile.lock"
    D->>V: "Commit dependency changes"
    V->>C: "Trigger CI pipeline"
    C->>P: "pipenv install"
    C->>C: "Run tests"
    C->>C: "Run linting & formatting checks"
```

Sources: [06-best-practices/code/Pipfile:1-20](), [06-best-practices/code/.vscode/settings.json:1-9]()

## Dependency Management for ML Model Testing

The project includes test data for ensuring model reproducibility with the specified dependencies:

```mermaid
flowchart LR
    A["Test Data"] --> B["Integration Tests"]
    B --> C["Model Validation"]
    B --> D["Prediction Consistency"]
```

Sources: [06-best-practices/code/tests/data.b64:1-2](), [06-best-practices/code/integraton-test/event.json:1-21]()

## Best Practices Implemented in the Project

1. **Exact version pinning for critical ML libraries**
   - scikit-learn is pinned to exact version 1.0.2
   - This ensures model reproducibility across environments

2. **Separation of runtime and development dependencies**
   - Clear distinction between what's needed for production vs. development
   - Prevents unnecessary packages in production environments

3. **Comprehensive dependency locking**
   - All dependencies and sub-dependencies are locked in Pipfile.lock
   - Prevents "works on my machine" problems

4. **Consistent code style enforcement**
   - Automated tools (black, isort) ensure consistent formatting
   - Configuration in version control ensures team consistency

5. **Testing with locked dependencies**
   - Tests verify that models perform correctly with specific dependencies
   - Integration tests validate end-to-end functionality

Sources: [06-best-practices/code/Pipfile:1-20](), [06-best-practices/code/pyproject.toml:1-19](), [06-best-practices/code/Pipfile.lock:1-625]()

## Conclusion

Effective dependency management is a critical best practice in MLOps. The MLOps Zoomcamp project demonstrates a comprehensive approach using Pipenv for dependency management and version locking, complemented by code quality tools configured in pyproject.toml. This approach ensures reproducible ML environments, consistent code quality, and reliable deployment pipelines.

---

# Page: Module 7: Final Project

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

# Page: Project Requirements and Guidelines

# Project Requirements and Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [07-project/README.md](07-project/README.md)
- [cohorts/2022/01-intro/homework.ipynb](cohorts/2022/01-intro/homework.ipynb)
- [cohorts/2022/01-intro/homework.md](cohorts/2022/01-intro/homework.md)
- [cohorts/2022/02-experiment-tracking/homework/hpo.py](cohorts/2022/02-experiment-tracking/homework/hpo.py)

</details>



This document details the requirements, deliverables, and evaluation criteria for the capstone project of the MLOps Zoomcamp course. It provides comprehensive information about what is expected for your final project submission and how it will be evaluated. For information about the peer review process specifically, see [Peer Review Process](#8.2).

## Purpose and Scope

The purpose of the MLOps Zoomcamp capstone project is to apply all the knowledge and skills acquired throughout the course to build a complete, end-to-end machine learning system. This project serves as a demonstration of your ability to implement MLOps best practices in a real-world scenario.

Sources: [07-project/README.md:5-8]()

## Project Objective

The goal of this project is to build an end-to-end machine learning project that incorporates the following components:

- Dataset selection and problem definition
- Model training with experiment tracking
- Pipeline creation for model training
- Model deployment (batch, web service, or streaming)
- Performance monitoring
- MLOps best practices implementation

### End-to-End MLOps Project Components

```mermaid
graph TD
    A["Dataset Selection"] --> B["Problem Definition"]
    B --> C["Data Preparation"]
    C --> D["Model Training"]
    D --> E["Model Deployment"]
    
    D <--> F["Experiment Tracking"]
    
    C --> G["Workflow Orchestration"]
    G --> D
    G --> E
    
    E --> H["Model Monitoring"]
    H --> I["Performance Metrics"]
    I --> J["Alerting/Retraining"]
    J --> D
    
    K["Infrastructure as Code"] --> L["Cloud Resources"]
    L --> C
    L --> D
    L --> E
    L --> H
    
    M["CI/CD Pipeline"] --> N["Testing"]
    N --> O["Deployment Automation"]
    O --> E
```

Sources: [07-project/README.md:10-21]()

## Technology Options

You are not limited to the technologies covered in the course. You can use alternatives as long as they fulfill the required functionality:

| Component | Options |
|-----------|---------|
| Cloud | AWS, GCP, Azure, etc. |
| Experiment tracking | MLFlow, Weights & Biases, etc. |
| Workflow orchestration | Prefect, Airflow, Flyte, Kubeflow, Argo, etc. |
| Monitoring | Evidently, WhyLabs/whylogs, etc. |
| CI/CD | Github actions, Gitlab CI/CD, etc. |
| Infrastructure as code | Terraform, Pulumi, Cloud Formation, etc. |

If you use tools not covered in the course, be sure to explain their purpose and functionality in your documentation.

Sources: [07-project/README.md:24-37]()

## Project Repository Structure

To ensure your project is well-organized and follows best practices, we recommend structuring your repository as follows:

```mermaid
graph TD
    A["Project Repository"] --> B["README.md"]
    A --> C["data/"]
    A --> D["notebooks/"]
    A --> E["src/"]
    A --> F["tests/"]
    A --> G["deployment/"]
    A --> H["monitoring/"]
    A --> I["infrastructure/"]
    A --> J["Makefile"]
    A --> K["requirements.txt"]
    A --> L[".github/workflows/"]
    
    C --> C1["raw/"]
    C --> C2["processed/"]
    
    D --> D1["exploratory.ipynb"]
    D --> D2["modeling.ipynb"]
    
    E --> E1["data_preparation.py"]
    E --> E2["feature_engineering.py"]
    E --> E3["train.py"]
    E --> E4["predict.py"]
    E --> E5["pipeline.py"]
    
    F --> F1["test_data.py"]
    F --> F2["test_model.py"]
    F --> F3["test_api.py"]
    
    G --> G1["Dockerfile"]
    G --> G2["app.py"]
    G --> G3["docker-compose.yml"]
    
    H --> H1["monitor.py"]
    H --> H2["dashboard.py"]
    
    I --> I1["main.tf"]
    I --> I2["variables.tf"]
    
    L --> L1["ci.yml"]
    L --> L2["cd.yml"]
```

Sources: [07-project/README.md:84-86]()

## MLOps Components Integration

The following diagram illustrates how the various MLOps components should interact in your project:

```mermaid
graph TD
    A["Dataset Selection"] --> B["Data Preparation"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    
    D --> E["MLflow/W&B"]
    E --> F["Experiment Tracking"]
    F --> G["Model Registry"]
    
    D --> H["Prefect/Airflow/Mage"]
    H --> I["Workflow Orchestration"]
    
    G --> J["Model Deployment"]
    J --> K["Web Service"]
    J --> L["Batch Prediction"]
    J --> M["Streaming"]
    
    K & L & M --> N["Model Monitoring"]
    N --> O["Evidently/WhyLabs"]
    O --> P["Performance Metrics"]
    P --> Q["Alerts/Dashboards"]
    
    R["Infrastructure as Code"] --> S["Terraform/Pulumi"]
    S --> T["Cloud Resources"]
    
    U["CI/CD"] --> V["GitHub Actions/GitLab CI"]
    V --> W["Testing/Deployment"]
    
    X["Best Practices"] --> Y["Testing"]
    X --> Z["Code Quality"]
```

Sources: [07-project/README.md:15-21](), [07-project/README.md:24-35]()

## Evaluation Criteria

Your project will be evaluated based on the following criteria:

### 1. Problem Description

| Points | Criteria |
|--------|----------|
| 0 | The problem is not described |
| 1 | The problem is described but shortly or not clearly |
| 2 | The problem is well described and it's clear what problem the project solves |

### 2. Cloud Usage

| Points | Criteria |
|--------|----------|
| 0 | Cloud is not used, things run only locally |
| 2 | The project is developed on the cloud OR uses localstack (or similar tool) OR the project is deployed to Kubernetes or similar container management platforms |
| 4 | The project is developed on the cloud and IaC tools are used for provisioning the infrastructure |

### 3. Experiment Tracking and Model Registry

| Points | Criteria |
|--------|----------|
| 0 | No experiment tracking or model registry |
| 2 | Experiments are tracked OR models are registered in the registry |
| 4 | Both experiment tracking and model registry are used |

### 4. Workflow Orchestration

| Points | Criteria |
|--------|----------|
| 0 | No workflow orchestration |
| 2 | Basic workflow orchestration |
| 4 | Fully deployed workflow |

### 5. Model Deployment

| Points | Criteria |
|--------|----------|
| 0 | Model is not deployed |
| 2 | Model is deployed but only locally |
| 4 | The model deployment code is containerized and could be deployed to cloud or special tools for model deployment are used |

### 6. Model Monitoring

| Points | Criteria |
|--------|----------|
| 0 | No model monitoring |
| 2 | Basic model monitoring that calculates and reports metrics |
| 4 | Comprehensive model monitoring that sends alerts or runs a conditional workflow (e.g. retraining, generating debugging dashboard, switching to a different model) if the defined metrics threshold is violated |

### 7. Reproducibility

| Points | Criteria |
|--------|----------|
| 0 | No instructions on how to run the code at all, the data is missing |
| 2 | Some instructions are there, but they are not complete OR instructions are clear and complete, the code works, but the data is missing |
| 4 | Instructions are clear, it's easy to run the code, and it works. The versions for all the dependencies are specified. |

### 8. Best Practices (Up to 7 points)

- Unit tests (1 point)
- Integration test (1 point)
- Linter and/or code formatter (1 point)
- Makefile (1 point)
- Pre-commit hooks (1 point)
- CI/CD pipeline (2 points)

This diagram visualizes the evaluation criteria:

```mermaid
graph TD
    A["Project Evaluation"] --> B["Problem Description"]
    A --> C["Cloud Usage"]
    A --> D["Experiment Tracking & Model Registry"]
    A --> E["Workflow Orchestration"]
    A --> F["Model Deployment"]
    A --> G["Model Monitoring"]
    A --> H["Reproducibility"]
    A --> I["Best Practices"]
    
    B --> B1["0 points: Not described"]
    B --> B2["1 point: Shortly described"]
    B --> B3["2 points: Well described"]
    
    C --> C1["0 points: Local only"]
    C --> C2["2 points: Cloud or containerized"]
    C --> C3["4 points: Cloud with IaC"]
    
    D --> D1["0 points: None"]
    D --> D2["2 points: Tracking or registry"]
    D --> D3["4 points: Both used"]
    
    E --> E1["0 points: None"]
    E --> E2["2 points: Basic orchestration"]
    E --> E3["4 points: Fully deployed workflow"]
    
    F --> F1["0 points: Not deployed"]
    F --> F2["2 points: Local deployment"]
    F --> F3["4 points: Containerized/Cloud deployment"]
    
    G --> G1["0 points: None"]
    G --> G2["2 points: Basic metrics"]
    G --> G3["4 points: Comprehensive with alerts"]
    
    H --> H1["0 points: No instructions"]
    H --> H2["2 points: Partial instructions"]
    H --> H3["4 points: Complete reproducibility"]
    
    I --> I1["Unit tests"]
    I --> I2["Integration test"]
    I --> I3["Linter/formatter"]
    I --> I4["Makefile"]
    I --> I5["Pre-commit hooks"]
    I --> I6["CI/CD pipeline"]
```

Sources: [07-project/README.md:46-82]()

## Dataset Resources

You can select a dataset that interests you. The [datasets resource](https://github.com/DataTalksClub/data-engineering-zoomcamp/blob/main/projects/datasets.md) provides a list of possible datasets you can use for your project.

Sources: [07-project/README.md:16](), [07-project/README.md:91-93]()

## Project Submission and Review Process

The project submission involves creating a GitHub repository and following these recommended practices:

1. Create a new repository with a meaningful title (e.g., "Car Price Prediction")
2. Include detailed information in the README file
3. Ensure your code follows best practices and is well-documented
4. Make sure your project meets the evaluation criteria

After submission, your project will be peer-reviewed:

```mermaid
graph TD
    A["Project Development"] --> B["GitHub Repository Setup"]
    B --> C["README Documentation"]
    C --> D["Project Submission"]
    D --> E["Peer Review Assignment"]
    E --> F["Review 3 Other Projects"]
    F --> G["Receive Feedback"]
    G --> H["Final Evaluation"]
    
    I["Evaluation Criteria"] --> H
    J["Peer Review Feedback"] --> H
```

**Important Note**: To earn points for your project, you must evaluate 3 projects from your peers. You also receive 3 extra points for each evaluation you complete.

Sources: [07-project/README.md:39-44](), [07-project/README.md:84-86]()

## Example Projects

To get inspiration and see successful implementations, you can explore:

- [2023 Projects](../cohorts/2023/07-project)
- [2022 Projects](../cohorts/2022/07-project)
- [Projects Gallery App](https://datatalksclub.streamlit.app/)

These resources showcase a variety of approaches and implementations from previous cohorts.

Sources: [07-project/README.md:95-107]()

## Conclusion

Your final project is a crucial component of the MLOps Zoomcamp course, allowing you to demonstrate your understanding and application of MLOps principles. By following these guidelines and meeting the evaluation criteria, you'll create a comprehensive MLOps project that showcases your skills and can be added to your portfolio.

Sources: [07-project/README.md:5-8](), [07-project/README.md:10-21]()

---

# Page: NYC Taxi Duration Case Study

# NYC Taxi Duration Case Study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-intro/README.md](01-intro/README.md)
- [01-intro/images/thumbnail-1-02-1.jpeg](01-intro/images/thumbnail-1-02-1.jpeg)
- [01-intro/images/thumbnail-1-02.jpg](01-intro/images/thumbnail-1-02.jpg)
- [01-intro/meta.json](01-intro/meta.json)
- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)
- [cohorts/2023/01-intro/homework.md](cohorts/2023/01-intro/homework.md)
- [generate/generate_pages.ipynb](generate/generate_pages.ipynb)

</details>



This document provides a comprehensive overview of the NYC Taxi Duration prediction case study, which serves as the primary reference implementation throughout the MLOps Zoomcamp course. The case study demonstrates the complete machine learning lifecycle from data preparation to model monitoring, using a real-world dataset to predict taxi trip durations in New York City.

## Purpose and Scope

The NYC Taxi Duration case study illustrates how to apply MLOps principles and tools to a regression problem where we predict the duration of taxi trips in minutes. This example is used consistently across all modules of the course to demonstrate various MLOps concepts including:

- Data preparation and feature engineering
- Experiment tracking
- Model training and evaluation
- Model registration and versioning
- Model deployment (batch, online, streaming)
- Model monitoring and maintenance

For information about specific MLOps components like experiment tracking or model deployment, see the respective module documentation ([Module 2: Experiment Tracking](#3), [Module 4: Deployment](#5)).

## Dataset Overview

The case study uses the NYC Green Taxi Trip Records dataset, which is publicly available from the NYC Taxi & Limousine Commission (TLC). Each record represents a taxi trip and contains information such as:

- Pickup and dropoff timestamps
- Pickup and dropoff locations (as location IDs)
- Trip distance
- Fare information
- Passenger count
- Payment type

The data is typically downloaded and processed by month (e.g., January 2021 for training, February 2021 for validation).

Sources:
- [01-intro/README.md:94-98]()
- [01-intro/duration-prediction.ipynb:99-114]()

## Problem Formulation

The problem is formulated as a supervised regression task:

- **Target variable**: Trip duration in minutes
- **Features**: Primarily pickup location, dropoff location, and trip distance
- **Evaluation metric**: Root Mean Squared Error (RMSE)

```mermaid
graph LR
    A["NYC Taxi Dataset"] --> B["Feature Engineering"]
    B --> C["Model Training"]
    C --> D["Evaluation (RMSE)"]
    D --> E["Model Registration"]
    E --> F["Deployment"]
    
    subgraph "Data Processing"
        A
        B
    end
    
    subgraph "ML Development"
        C
        D
    end
    
    subgraph "MLOps"
        E
        F
    end
```

Sources:
- [01-intro/duration-prediction.ipynb:99-114]()
- [02-experiment-tracking/duration-prediction.ipynb:11-24]()

## Data Preparation and Feature Engineering Workflow

The data preparation process for the NYC Taxi dataset involves several steps:

1. **Loading the data**: Reading the CSV files for training and validation months
2. **Timestamp conversion**: Converting string timestamps to datetime objects
3. **Duration calculation**: Computing trip duration as the difference between dropoff and pickup times
4. **Filtering outliers**: Keeping only trips between 1 and 60 minutes
5. **Feature engineering**: Creating a combined feature from pickup and dropoff location IDs
6. **Feature transformation**: Using DictVectorizer to transform categorical features

```mermaid
flowchart TD
    A["Load Raw Taxi Data (.csv)"] --> B["Convert Timestamps"]
    B --> C["Calculate Duration<br>dropoff_time - pickup_time"]
    C --> D["Filter Outliers<br>1 ≤ duration ≤ 60 min"]
    D --> E["Create Combined Features<br>PU_DO = PULocationID + '_' + DOLocationID"]
    E --> F["Transform Features<br>Using DictVectorizer"]
    F --> G["Prepared Feature Matrix<br>X_train/X_val"]
    
    H["Define Target<br>y_train/y_val = duration"] --> I["Ready for Model Training"]
    G --> I
```

### Key Code Components for Data Preparation

The data preparation process is implemented primarily through a `read_dataframe` function:

```python
def read_dataframe(filename):
    df = pd.read_csv(filename)
    
    df.lpep_dropoff_datetime = pd.to_datetime(df.lpep_dropoff_datetime)
    df.lpep_pickup_datetime = pd.to_datetime(df.lpep_pickup_datetime)
    
    df['duration'] = df.lpep_dropoff_datetime - df.lpep_pickup_datetime
    df.duration = df.duration.apply(lambda td: td.total_seconds() / 60)
    
    df = df[(df.duration >= 1) & (df.duration <= 60)]
    
    categorical = ['PULocationID', 'DOLocationID']
    df[categorical] = df[categorical].astype(str)
    
    return df
```

Feature engineering is then applied to the loaded data:

```python
df_train['PU_DO'] = df_train['PULocationID'] + '_' + df_train['DOLocationID']
df_val['PU_DO'] = df_val['PULocationID'] + '_' + df_val['DOLocationID']

categorical = ['PU_DO']
numerical = ['trip_distance']

dv = DictVectorizer()

train_dicts = df_train[categorical + numerical].to_dict(orient='records')
X_train = dv.fit_transform(train_dicts)

val_dicts = df_val[categorical + numerical].to_dict(orient='records')
X_val = dv.transform(val_dicts)
```

Sources:
- [01-intro/duration-prediction.ipynb:99-114]()
- [01-intro/duration-prediction.ipynb:164-185]()
- [02-experiment-tracking/duration-prediction.ipynb:99-114]()

## Model Development and Training

Multiple regression models are explored in the case study:

1. **Linear Regression**: A simple baseline model
2. **Regularized linear models**: Lasso and Ridge regression for improved generalization
3. **XGBoost**: A gradient boosting model for higher predictive performance

Hyperparameter optimization is performed using Hyperopt, particularly for the XGBoost model.

### Model Training Process

```mermaid
graph TD
    A["Prepared Data<br>(X_train, y_train, X_val, y_val)"] --> B["Train Linear Regression Model"]
    A --> C["Train Lasso/Ridge Models<br>with alpha parameter"]
    A --> D["Train XGBoost Model"]
    
    C --> E["Log Model and Metrics to MLflow"]
    B --> E
    
    D --> F["Hyperparameter Tuning<br>with Hyperopt"]
    F --> G["Find Best Parameters"]
    G --> H["Train Final XGBoost Model"]
    H --> E
    
    E --> I["Select Best Model<br>Based on RMSE"]
    I --> J["Register Model in MLflow Registry"]
```

### XGBoost Hyperparameter Optimization

The case study demonstrates hyperparameter tuning using Hyperopt with an objective function integrated with MLflow tracking:

```python
def objective(params):
    with mlflow.start_run():
        mlflow.set_tag("model", "xgboost")
        mlflow.log_params(params)
        booster = xgb.train(
            params=params,
            dtrain=train,
            num_boost_round=1000,
            evals=[(valid, 'validation')],
            early_stopping_rounds=50
        )
        y_pred = booster.predict(valid)
        rmse = mean_squared_error(y_val, y_pred, squared=False)
        mlflow.log_metric("rmse", rmse)

    return {'loss': rmse, 'status': STATUS_OK}
```

The search space for the hyperparameters includes:

```python
search_space = {
    'max_depth': scope.int(hp.quniform('max_depth', 4, 100, 1)),
    'learning_rate': hp.loguniform('learning_rate', -3, 0),
    'reg_alpha': hp.loguniform('reg_alpha', -5, -1),
    'reg_lambda': hp.loguniform('reg_lambda', -6, -1),
    'min_child_weight': hp.loguniform('min_child_weight', -1, 3),
    'objective': 'reg:linear',
    'seed': 42
}
```

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:217-224]()
- [02-experiment-tracking/duration-prediction.ipynb:309-324]()

## Experiment Tracking with MLflow

The case study extensively uses MLflow for experiment tracking. This helps in organizing, comparing, and reproducing experiments.

### MLflow Integration

```mermaid
flowchart LR
    A["Model Training Code"] --> B["MLflow Client<br>set_tracking_uri()"]
    
    B --> C["MLflow Backend Store<br>sqlite:///mlflow.db"]
    B --> D["MLflow Artifact Store<br>./mlruns/"]
    
    E["Training Run<br>with mlflow.start_run()"] --> F["Log Parameters<br>mlflow.log_params()"]
    E --> G["Log Metrics<br>mlflow.log_metric()"]
    E --> H["Log Models<br>mlflow.sklearn.log_model()"]
    E --> I["Log Artifacts<br>mlflow.log_artifact()"]
    
    J["MLflow UI<br>mlflow ui"] --> C
    J --> D
    
    K["Model Registry<br>client.register_model()"] --> C
```

### MLflow Tracking Scenarios

The case study demonstrates three MLflow tracking scenarios:

1. **Local tracking**: Simple local development with file system storage
2. **Local server**: Team-based development with a local tracking server
3. **Remote server**: Production-grade setup with a remote tracking server, database backend, and cloud storage for artifacts

These scenarios are illustrated in the MLOps Zoomcamp course materials through implementations with different configurations.

Sources:
- [02-experiment-tracking/duration-prediction.ipynb:85-89]()
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb:16-76]()
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb:28-76]()
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb:25-76]()

## Model Registry and Versioning

The model registry component of MLflow is used to manage the lifecycle of models from development to production.

### Model Registry Workflow

```mermaid
flowchart TD
    A["Train Model"] --> B["Log Model to MLflow"]
    B --> C["Register Model<br>mlflow.register_model()"]
    
    C --> D["Model in Registry<br>Stage: None"]
    D --> E["Transition to Staging<br>client.transition_model_version_stage()"]
    E --> F["Test Performance<br>on Test Dataset"]
    
    F --> G{"Performance Better<br>than Production?"}
    G -- Yes --> H["Transition to Production<br>archive_existing_versions=True"]
    G -- No --> I["Keep in Staging<br>for Further Improvements"]
    
    H --> J["Production Model Version<br>Available for Deployment"]
```

### Model Registry Code

The case study shows how to:

1. Register a model in the registry:
```python
run_id = "b8904012c84343b5bf8ee72aa8f0f402"
model_uri = f"runs:/{run_id}/model"
mlflow.register_model(model_uri=model_uri, name="nyc-taxi-regressor")
```

2. Transition model versions between stages:
```python
client.transition_model_version_stage(
    name=model_name,
    version=model_version,
    stage="Staging",
    archive_existing_versions=False
)
```

3. Use registered models for prediction:
```python
def test_model(name, stage, X_test, y_test):
    model = mlflow.pyfunc.load_model(f"models:/{name}/{stage}")
    y_pred = model.predict(X_test)
    return {"rmse": mean_squared_error(y_test, y_pred, squared=False)}
```

Sources:
- [02-experiment-tracking/model-registry.ipynb:180-184]()
- [02-experiment-tracking/model-registry.ipynb:233-240]()
- [02-experiment-tracking/model-registry.ipynb:332-336]()

## End-to-End MLOps Pipeline

The complete MLOps pipeline for the NYC Taxi Duration Case Study integrates all the components discussed above.

```mermaid
flowchart TB
    A["NYC Taxi Data"] --> B["Data Preparation<br>read_dataframe()"]
    B --> C["Feature Engineering<br>DictVectorizer"]
    C --> D["Split Data<br>Train/Validation/Test"]
    
    D --> E["Model Training<br>LinearRegression, Lasso, XGBoost"]
    E --> F["Hyperparameter Tuning<br>Hyperopt"]
    F --> G["Experiment Tracking<br>MLflow"]
    
    G --> H["Model Registry<br>Versioning and Staging"]
    H --> I["Model Selection<br>Based on Performance"]
    
    I --> J["Deployment Options"]
    J --> K["Web Service<br>Flask API"]
    J --> L["Batch Prediction<br>Scheduled Jobs"]
    J --> M["Streaming<br>Real-time Inference"]
    
    K --> N["Model Monitoring"]
    L --> N
    M --> N
    
    N --> O["Data Drift Detection<br>with Evidently"]
    N --> P["Model Performance<br>Metrics Calculation"]
    O --> Q["Monitoring Dashboard<br>Grafana"]
    P --> Q
    
    Q --> R["Continuous Improvement<br>Retrain Models"]
    R --> A
    
    subgraph "Data Processing"
        A
        B
        C
        D
    end
    
    subgraph "Model Development"
        E
        F
        G
    end
    
    subgraph "Model Operations"
        H
        I
        J
        K
        L
        M
    end
    
    subgraph "Monitoring & Maintenance"
        N
        O
        P
        Q
        R
    end
```

This diagram illustrates the complete lifecycle of the NYC Taxi Duration prediction model from data preparation to monitoring and continuous improvement.

Sources:
- [01-intro/duration-prediction.ipynb]()
- [02-experiment-tracking/duration-prediction.ipynb]()
- [02-experiment-tracking/model-registry.ipynb]()

## Conclusion

The NYC Taxi Duration Case Study serves as a comprehensive example of applying MLOps practices to a real-world machine learning problem. By following this case study, you'll learn how to:

1. Prepare and engineer features from raw taxi trip data
2. Train and evaluate regression models
3. Track experiments and compare model performance
4. Register and version models through their lifecycle
5. Deploy models in various production settings
6. Monitor model performance and data drift
7. Create an end-to-end MLOps pipeline for continuous model improvement

This reference implementation is used consistently throughout the MLOps Zoomcamp course to demonstrate the practical application of MLOps tools and practices.

Sources:
- [01-intro/README.md:94-106]()
- [01-intro/duration-prediction.ipynb]()
- [02-experiment-tracking/duration-prediction.ipynb]()
- [02-experiment-tracking/model-registry.ipynb]()

---

# Page: Data Preparation and Feature Engineering

# Data Preparation and Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-intro/README.md](01-intro/README.md)
- [01-intro/images/thumbnail-1-02-1.jpeg](01-intro/images/thumbnail-1-02-1.jpeg)
- [01-intro/images/thumbnail-1-02.jpg](01-intro/images/thumbnail-1-02.jpg)
- [01-intro/meta.json](01-intro/meta.json)
- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)
- [cohorts/2023/01-intro/homework.md](cohorts/2023/01-intro/homework.md)
- [generate/generate_pages.ipynb](generate/generate_pages.ipynb)

</details>



This page documents the data preparation and feature engineering processes used for the NYC taxi duration prediction case study. It covers techniques for loading the NYC taxi dataset, cleaning the data, computing the target variable, and engineering features for model training.

For details on building the complete ML pipeline using these features, see [End-to-End ML Pipeline](#9.2).

## NYC Taxi Dataset Structure

The course uses the NYC Taxi Trip Records dataset, specifically focusing on Green Taxi data. The data is now provided in parquet format rather than CSV, offering better compression and faster reading times.

Key fields in the dataset include:

| Field | Description | Data Type |
|-------|-------------|-----------|
| lpep_pickup_datetime | Pickup date and time | datetime |
| lpep_dropoff_datetime | Dropoff date and time | datetime |
| PULocationID | Pickup location ID | integer |
| DOLocationID | Dropoff location ID | integer |
| trip_distance | Trip distance in miles | float |
| passenger_count | Number of passengers | integer |
| fare_amount | Base fare amount | float |

Sources: [01-intro/README.md:96-102]()

## Data Preparation Workflow

The diagram below shows the complete workflow from raw data to prepared features:

```mermaid
flowchart TD
    A["Raw NYC Taxi Data (.csv/.parquet)"] --> B["read_dataframe()"]
    B --> C["Datetime Conversion"]
    C --> D["Compute trip duration"]
    D --> E["Filter Duration Outliers (1-60 min)"]
    E --> F["Convert Location IDs to String"]
    F --> G["Create PU_DO Combined Feature"]
    G --> H["Convert to Dictionary Records"]
    H --> I["DictVectorizer Transform"]
    I --> J["Feature Matrix X"]
    E --> K["Extract duration Target"]
    K --> L["Target Vector y"]
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:99-113](), [02-experiment-tracking/duration-prediction.ipynb:164-166]()

## Data Loading and Initial Processing

The primary function for data loading and initial processing is `read_dataframe`:

```python
def read_dataframe(filename):
    df = pd.read_csv(filename)

    df.lpep_dropoff_datetime = pd.to_datetime(df.lpep_dropoff_datetime)
    df.lpep_pickup_datetime = pd.to_datetime(df.lpep_pickup_datetime)

    df['duration'] = df.lpep_dropoff_datetime - df.lpep_pickup_datetime
    df.duration = df.duration.apply(lambda td: td.total_seconds() / 60)

    df = df[(df.duration >= 1) & (df.duration <= 60)]

    categorical = ['PULocationID', 'DOLocationID']
    df[categorical] = df[categorical].astype(str)
    
    return df
```

This function performs several critical operations:
1. Loads the data from CSV (or parquet)
2. Converts string timestamps to datetime objects
3. Computes trip duration in minutes
4. Filters out trips with durations less than 1 minute or greater than 60 minutes
5. Converts location IDs to strings to ensure they're treated as categorical

Sources: [02-experiment-tracking/duration-prediction.ipynb:99-113]()

## Feature Engineering Implementation

After loading the data, we engineer features by:

1. Creating a combined pickup-dropoff location feature:
```python
df_train['PU_DO'] = df_train['PULocationID'] + '_' + df_train['DOLocationID']
df_val['PU_DO'] = df_val['PULocationID'] + '_' + df_val['DOLocationID']
```

2. Defining categorical and numerical features:
```python
categorical = ['PU_DO']  # Combined categorical feature
numerical = ['trip_distance']  # Numerical feature
```

3. Using DictVectorizer for feature transformation:
```python
dv = DictVectorizer()
train_dicts = df_train[categorical + numerical].to_dict(orient='records')
X_train = dv.fit_transform(train_dicts)
val_dicts = df_val[categorical + numerical].to_dict(orient='records')
X_val = dv.transform(val_dicts)
```

4. Extracting the target variable:
```python
target = 'duration'
y_train = df_train[target].values
y_val = df_val[target].values
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:164-196]()

## Key Feature Transformation Components

```mermaid
graph TD
    A["DataFrame"] --> B["to_dict(orient='records')"]
    B --> C["List of Dictionaries"]
    C --> D["DictVectorizer.fit_transform()"]
    D --> E["Sparse Matrix X"]
    
    subgraph "DictVectorizer Internals"
        F["Categorical Features"] --> G["One-Hot Encoding"]
        H["Numerical Features"] --> I["Preserved As-Is"]
        G --> J["Combined Feature Matrix"]
        I --> J
    end
```

The `DictVectorizer` class is a key component that:
1. Takes input data in dictionary format
2. Performs one-hot encoding on categorical features
3. Preserves numerical features as they are
4. Outputs a sparse matrix suitable for ML algorithms

Sources: [02-experiment-tracking/duration-prediction.ipynb:177-184]()

## Feature Matrix Structure

The feature matrix generated by `DictVectorizer` has the following structure:

1. One-hot encoded columns for each unique value of 'PU_DO'
2. A column for the numerical feature 'trip_distance'

For example, if there are 100 unique pickup-dropoff location pairs, the feature matrix will have 101 columns (100 for location pairs plus 1 for trip distance).

## Saving and Loading Preprocessors

To ensure consistent data transformation in production, the `DictVectorizer` is saved:

```python
import pickle

# Save the preprocessor
with open('models/lin_reg.bin', 'wb') as f_out:
    pickle.dump((dv, lr), f_out)
```

This allows the same transformation to be applied to new data at inference time. The preprocessor is also logged as an MLflow artifact:

```python
mlflow.log_artifact(local_path="models/lin_reg.bin", artifact_path="models_pickle")
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:231-233](), [02-experiment-tracking/duration-prediction.ipynb:259]()

## Integration with MLflow

The feature engineering process is tracked in MLflow to ensure reproducibility:

```python
with mlflow.start_run():
    mlflow.log_param("train-data-path", "./data/green_tripdata_2021-01.csv")
    mlflow.log_param("valid-data-path", "./data/green_tripdata_2021-02.csv")
    
    # Model training code...
    
    mlflow.log_metric("rmse", rmse)
    mlflow.log_artifact(local_path="models/lin_reg.bin", artifact_path="models_pickle")
```

This ensures that the exact dataset paths, preprocessing steps, and resulting models are recorded together.

Sources: [02-experiment-tracking/duration-prediction.ipynb:243-259]()

## Model Training with Prepared Features

The prepared features are used to train various ML models:

1. Linear Regression:
```python
lr = LinearRegression()
lr.fit(X_train, y_train)
y_pred = lr.predict(X_val)
rmse = mean_squared_error(y_val, y_pred, squared=False)
```

2. Lasso Regression:
```python
alpha = 0.1
lr = Lasso(alpha)
lr.fit(X_train, y_train)
```

3. XGBoost:
```python
train = xgb.DMatrix(X_train, label=y_train)
valid = xgb.DMatrix(X_val, label=y_val)
booster = xgb.train(
    params=params,
    dtrain=train,
    num_boost_round=1000,
    evals=[(valid, 'validation')],
    early_stopping_rounds=50
)
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:216-223](), [02-experiment-tracking/duration-prediction.ipynb:250-257](), [02-experiment-tracking/duration-prediction.ipynb:298-320]()

## Complete Data Engineering and Model Training Pipeline

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["NYC Taxi Dataset"] --> B["read_dataframe()"]
        B --> C["Compute duration"]
        C --> D["Filter Outliers"]
    end
    
    subgraph "Feature Engineering"
        D --> E["Create PU_DO Feature"]
        E --> F["DictVectorizer"]
        F --> G["Feature Matrix X"]
        D --> H["Extract Target y"]
    end
    
    subgraph "Model Training"
        G --> I["LinearRegression/Lasso/XGBoost"]
        H --> I
        I --> J["Model Evaluation (RMSE)"]
    end
    
    subgraph "MLflow Tracking"
        K["mlflow.start_run()"] --> L["log_params()"]
        J --> M["log_metrics()"]
        F --> N["Save DictVectorizer"]
        N --> O["log_artifact()"]
    end
```

This diagram shows the complete flow from data preparation through feature engineering to model training, with MLflow tracking the entire process.

Sources: [02-experiment-tracking/duration-prediction.ipynb:243-259](), [02-experiment-tracking/duration-prediction.ipynb:309-324]()

## Position in the MLOps Lifecycle

```mermaid
flowchart LR
    subgraph "MLOps Lifecycle"
        A["Data Preparation & Feature Engineering"] --> B["Experiment Tracking"]
        B --> C["Model Registry"]
        C --> D["Deployment"]
        D --> E["Monitoring"]
        E -.-> A
    end
    
    subgraph "Implementation Technologies"
        F["read_dataframe() & DictVectorizer"] --- A
        G["MLflow"] --- B
        H["MLflow Registry"] --- C
        I["Web Services/Batch/Streaming"] --- D
        J["Evidently/Grafana"] --- E
    end
```

This diagram places data preparation and feature engineering in the context of the complete MLOps lifecycle covered in the course.

Sources: [02-experiment-tracking/duration-prediction.ipynb](), [02-experiment-tracking/model-registry.ipynb](), [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb]()

## Common Issues and Best Practices

### Data Leakage Prevention

When using DictVectorizer, it's important to prevent data leakage by only fitting on the training data:

```python
# Correct approach
X_train = dv.fit_transform(train_dicts)  # Fit and transform training data
X_val = dv.transform(val_dicts)  # Only transform validation data

# Incorrect approach (data leakage)
# X_val = dv.fit_transform(val_dicts)  # Don't do this!
```

This ensures that information from the validation set doesn't leak into the training process.

### Consistent Feature Transformation

For production use, ensure the same DictVectorizer is used for transforming new data:

```python
# In training
with open('preprocessor.b', 'wb') as f_out:
    pickle.dump(dv, f_out)

# In production
with open('preprocessor.b', 'rb') as f_in:
    dv = pickle.load(f_in)
    
# Transform new data consistently
X_new = dv.transform(new_data_dicts)
```

This maintains consistency between training and inference.

Sources: [02-experiment-tracking/model-registry.ipynb:307-341]()

## Summary

The data preparation and feature engineering process for the NYC taxi duration prediction case study involves:

1. Loading and parsing the data
2. Computing and filtering the duration target variable
3. Creating a combined pickup-dropoff location feature
4. Using DictVectorizer for feature transformation
5. Saving the preprocessor for consistent production use
6. Tracking the entire process with MLflow

This process creates a solid foundation for model training and deployment in the MLOps pipeline.

---

# Page: End-to-End ML Pipeline

# End-to-End ML Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-experiment-tracking/duration-prediction.ipynb](02-experiment-tracking/duration-prediction.ipynb)
- [02-experiment-tracking/images/thumbnail-2-06.jpg](02-experiment-tracking/images/thumbnail-2-06.jpg)
- [02-experiment-tracking/images/thumbnail-2-07.jpg](02-experiment-tracking/images/thumbnail-2-07.jpg)
- [02-experiment-tracking/meta.json](02-experiment-tracking/meta.json)
- [02-experiment-tracking/mlflow_on_aws.md](02-experiment-tracking/mlflow_on_aws.md)
- [02-experiment-tracking/model-registry.ipynb](02-experiment-tracking/model-registry.ipynb)
- [02-experiment-tracking/requirements.txt](02-experiment-tracking/requirements.txt)
- [02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-1.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-2.ipynb)
- [02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb](02-experiment-tracking/running-mlflow-examples/scenario-3.ipynb)
- [04-deployment/README.md](04-deployment/README.md)
- [04-deployment/batch/score_deploy.py](04-deployment/batch/score_deploy.py)
- [04-deployment/images/thumbnail-4-06.jpg](04-deployment/images/thumbnail-4-06.jpg)
- [04-deployment/load_model.ipynb](04-deployment/load_model.ipynb)
- [04-deployment/meta.json](04-deployment/meta.json)
- [05-monitoring/README.md](05-monitoring/README.md)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/03-orchestration/homework.md](cohorts/2024/03-orchestration/homework.md)
- [cohorts/2024/05-monitoring/homework.md](cohorts/2024/05-monitoring/homework.md)

</details>



This document explains how to build a complete machine learning pipeline for the NYC taxi duration prediction use case. It covers all stages from data preparation through deployment and monitoring. For information about data preparation and feature engineering specifically, see [Data Preparation and Feature Engineering](#9.1).

## Pipeline Overview

An end-to-end ML pipeline encompasses several stages that transform raw data into a deployed and monitored model. This pipeline demonstrates MLOps best practices using the NYC Taxi dataset.

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A["Raw NYC Taxi Data"] --> B["Preprocessed Data"]
        B --> C["Feature Engineering"]
    end
    
    subgraph "Experiment Tracking"
        C --> D["Model Training"]
        D --> E["MLflow Tracking"]
        E --> F["Model Registry"]
    end
    
    subgraph "Deployment"
        F --> G["Deployment Options"]
        G --> H["Web Service"]
        G --> I["Batch Prediction"]
        G --> J["Streaming Pipeline"]
    end
    
    subgraph "Monitoring"
        H & I & J --> K["Evidently Monitoring"]
        K --> L["Postgresql DB"]
        L --> M["Grafana Dashboard"]
    end
```

Sources: [04-deployment/README.md](), [05-monitoring/README.md](), [02-experiment-tracking/duration-prediction.ipynb]()

## Data Preparation and Feature Engineering

The pipeline starts with the NYC Taxi dataset, which contains trip records with various features like pickup and dropoff locations, timestamps, and passenger counts.

### Data Loading and Preprocessing

The data processing function loads the CSV files, converts timestamps, calculates trip durations, filters out outliers, and prepares categorical features:

```mermaid
flowchart TD
    A["Load CSV File"] --> B["Convert Timestamps"]
    B --> C["Calculate Duration"]
    C --> D["Filter Trips (1-60 min)"]
    D --> E["Convert Location IDs to String"]
    E --> F["Preprocessed DataFrame"]
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:99-113]()

Key preprocessing steps include:
- Converting pickup and dropoff timestamps to datetime
- Calculating trip duration in minutes
- Filtering trips between 1 and 60 minutes
- Converting location IDs to string format for categorical encoding

## Experiment Tracking with MLflow

MLflow is used to track experiments, record parameters, metrics, and artifacts, and manage model versions.

### Tracking Configuration

```mermaid
flowchart LR
    A["Experiment Setup"] --> B["MLflow Client"]
    B --> C["Model Training"]
    C --> D["Log Parameters"]
    D --> E["Log Metrics"]
    E --> F["Log Model"]
    F --> G["Model Registry"]
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:84-89](), [02-experiment-tracking/model-registry.ipynb]()

The MLflow tracking server can be configured in different ways:
1. Local tracking with SQLite backend
2. Remote tracking server with PostgreSQL backend
3. Cloud-based tracking with S3 for artifact storage

## Feature Engineering and Model Training

### Feature Creation and Vectorization

The pipeline creates features from the preprocessed data:

1. Combined pickup and dropoff location feature (`PU_DO`)
2. Numerical features like `trip_distance`
3. Feature transformation using `DictVectorizer`

```mermaid
flowchart TD
    A["Preprocessed Data"] --> B["Create PU_DO Feature"]
    B --> C["Prepare Numerical Features"]
    C --> D["Convert to Dictionary Records"]
    D --> E["Apply DictVectorizer"]
    E --> F["Feature Matrix"]
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:174-184]()

### Model Training

The pipeline supports training multiple model types:
- Linear Regression
- Lasso and Ridge Regression
- XGBoost

```mermaid
flowchart TD
    A["Feature Matrix"] --> B["Train Various Models"]
    B --> C["Linear Regression"]
    B --> D["Lasso/Ridge"]
    B --> E["XGBoost"]
    C & D & E --> F["Evaluate Models"]
    F --> G["Select Best Model"]
    G --> H["Log Model to MLflow"]
```

Sources: [02-experiment-tracking/duration-prediction.ipynb:217-257](), [02-experiment-tracking/duration-prediction.ipynb:277-324]()

## Model Registry and Selection

After training multiple models, the best one is selected based on metrics (RMSE) and registered in the MLflow registry.

### Model Selection Process

```mermaid
flowchart LR
    A["Trained Models"] --> B["Evaluate on Validation Set"]
    B --> C["Compare RMSE"]
    C --> D["Select Best Model"]
    D --> E["MLflow Model Registry"]
    E --> F["Stage: Staging"]
    F -- "After Validation" --> G["Stage: Production"]
```

Sources: [02-experiment-tracking/model-registry.ipynb:132-142](), [02-experiment-tracking/model-registry.ipynb:232-241]()

The model selection workflow includes:
1. Training several models with different hyperparameters
2. Evaluating models on validation data
3. Comparing metrics (primarily RMSE)
4. Registering the best model in MLflow
5. Moving the model through staging to production

## Deployment Options

The pipeline supports three deployment patterns: web service, batch prediction, and streaming.

### Web Service Deployment

```mermaid
flowchart TD
    A["MLflow Model Registry"] --> B["Load Model from Registry"]
    B --> C["Flask API Service"]
    C --> D["Docker Containerization"]
    D --> E["Production Deployment"]
```

Sources: [04-deployment/README.md:11-18](), [04-deployment/README.md:21-28](), [04-deployment/load_model.ipynb]()

### Batch Prediction

```mermaid
flowchart TD
    A["Scheduled Trigger"] --> B["Load New Data"]
    B --> C["Load Model from Registry"]
    C --> D["Batch Scoring"]
    D --> E["Save Predictions"]
```

Sources: [04-deployment/README.md:42-49](), [04-deployment/batch/score_deploy.py]()

### Streaming Deployment

```mermaid
flowchart TD
    A["Stream of Events"] --> B["AWS Kinesis"]
    B --> C["Lambda Function"]
    C --> D["Load Model"]
    D --> E["Real-time Prediction"]
    E --> F["Store/Return Results"]
```

Sources: [04-deployment/README.md:31-39]()

## Monitoring Setup

Model monitoring is a critical component of the ML pipeline to detect data drift and model performance degradation.

### Monitoring Infrastructure

```mermaid
flowchart TD
    A["Production Model"] --> B["Prediction Data"]
    C["Reference Data"] --> D["Evidently Metrics"]
    B --> D
    D --> E["PostgreSQL Database"]
    E --> F["Grafana Dashboard"]
```

Sources: [05-monitoring/README.md:92-140]()

### Monitoring Components Setup

The monitoring setup uses Docker Compose to run:
1. PostgreSQL database for metrics storage
2. Adminer for database management
3. Grafana for dashboards and visualizations

```mermaid
flowchart LR
    A["Evidently Metrics Calculation"] --> B["PostgreSQL"]
    B --> C["Grafana"]
    D["Docker Compose"] --> A & B & C
```

Sources: [05-monitoring/README.md:111-119](), [05-monitoring/README.md:123-139]()

### Drift Detection

The monitoring system calculates various metrics to detect data and concept drift:
- Data quality metrics
- Feature drift metrics
- Target drift metrics
- Model performance metrics

## End-to-End Orchestration

The entire pipeline can be orchestrated using workflow tools like Prefect or Mage.

```mermaid
flowchart TD
    A["Data Ingestion"] --> B["Data Preprocessing"]
    B --> C["Feature Engineering"]
    C --> D["Model Training"]
    D --> E["Model Evaluation"]
    E --> F["Model Registration"]
    F --> G["Deployment"]
    G --> H["Monitoring"]
    I["Prefect/Mage"] -.-> A & B & C & D & E & F & G & H
```

Sources: [cohorts/2024/03-orchestration/homework.md:79-98]()

### Orchestrated Pipeline Flow

1. **Data Ingestion**: Load NYC taxi data
2. **Preprocessing**: Clean data and create features
3. **Model Training**: Train and evaluate models
4. **Model Registration**: Register best model with MLflow
5. **Deployment**: Deploy model using appropriate pattern
6. **Monitoring**: Set up monitoring for drift detection

## Integration Example

Here's a concrete example of how all components integrate in a production environment:

```mermaid
flowchart TD
    subgraph "Data & Training"
        A["NYC Taxi Data"] --> B["Preprocessing"]
        B --> C["DictVectorizer"]
        B --> D["Train/Test Split"]
        C & D --> E["Model Training"]
        E --> F["Hyperparameter Tuning"]
        F --> G["Best Model"]
    end
    
    subgraph "MLflow"
        G --> H["Log Model"]
        H --> I["Model Registry"]
    end
    
    subgraph "Deployment"
        I --> J["Load Model"]
        J --> K["Web Service (Prediction API)"]
        J --> L["Batch Prediction"]
    end
    
    subgraph "Monitoring"
        M["Reference Data"] --> N["Evidently"]
        K & L --> O["Prediction Data"]
        O --> N
        N --> P["PostgreSQL DB"]
        P --> Q["Grafana Dashboard"]
    end
    
    subgraph "Orchestration"
        R["Prefect/Mage Workflow"] -.-> A & B & E & F & G & H & I & J & K & L & N
    end
```

Sources: [02-experiment-tracking/duration-prediction.ipynb](), [04-deployment/README.md](), [05-monitoring/README.md]()

## Conclusion

This end-to-end ML pipeline demonstrates MLOps best practices by:
- Tracking experiments and models with MLflow
- Creating reproducible training workflows
- Supporting multiple deployment patterns
- Implementing comprehensive monitoring
- Orchestrating the entire pipeline with workflow tools

When implementing this pipeline for your own use case, you can substitute the NYC taxi dataset with your own data and adjust the feature engineering steps accordingly, while keeping the overall architecture intact.

---

# Page: Cohort Information

# Cohort Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)
- [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)
- [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2024/01-intro/homework.ipynb](cohorts/2024/01-intro/homework.ipynb)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [cohorts/2024/project.md](cohorts/2024/project.md)

</details>



This page provides detailed information about the MLOps Zoomcamp cohorts, their structure, and associated resources. It explains how course cohorts are organized, what resources are available for each cohort, and how to navigate cohort-specific materials. For more specific information about the course syllabus and modules, see [Course Structure and Syllabus](#1.1).

## What is a Cohort?

In the MLOps Zoomcamp, a cohort represents a specific run of the course during a particular time period (typically a year). Each cohort follows the same curriculum but has its own schedule, deadlines, and community of participants. The repository maintains separate resources for each cohort while sharing the core educational content.

```mermaid
flowchart TD
    subgraph "MLOps Zoomcamp Repository"
        A["Core Course Content"] --> B["Module Materials"]
        A --> C["Code Examples"]
        A --> D["Reference Implementations"]
        
        E["Cohort Resources"] --> F["2022 Cohort"]
        E --> G["2023 Cohort"]
        E --> H["2024 Cohort"]
        
        F & G & H --> I["Homework Deadlines"]
        F & G & H --> J["Project Submissions"]
        F & G & H --> K["Peer Reviews"]
        F & G & H --> L["Cohort-specific FAQs"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md)

## Cohort Structure and Organization

Each cohort follows a consistent organizational pattern while maintaining its specific timeline and resources. The cohort-specific directories contain README files, homework assignments, solutions, and project information.

### Common Cohort Elements

All cohorts typically include:

1. A main README file with links to all module materials
2. Pre-course Q&A sessions and introduction videos
3. Technical FAQ documentation
4. Module-specific homework assignments
5. Final project requirements and submission processes
6. Peer review systems

```mermaid
graph TD
    subgraph "Typical Cohort Structure"
        A["Cohort README.md"] --> B["Pre-Course Materials"]
        A --> C["Module Links"]
        A --> D["Technical Resources"]
        
        C --> E["Module 1: Introduction"]
        C --> F["Module 2: Experiment Tracking"]
        C --> G["Module 3: Orchestration"]
        C --> H["Module 4: Deployment"]
        C --> I["Module 5: Monitoring"]
        C --> J["Module 6: Best Practices"]
        C --> K["Final Project"]
        
        E & F & G & H & I & J --> L["Homework Assignment"]
        E & F & G & H & I & J --> M["Solution Files"]
        
        K --> N["Project Requirements"]
        K --> O["Submission Process"]
        K --> P["Peer Review System"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md)

## Current Cohorts

### 2023 Cohort

The 2023 cohort includes:

- Pre-Course Live Q&A
- Technical FAQ documentation
- Course playlist with 2023 live videos and homeworks
- Leaderboard for tracking participant progress
- Deadline calendar
- Module-specific homework and solutions
- Project submissions with two cohorts (different deadlines)

Key links for 2023 cohort:
- Technical FAQ: https://docs.google.com/document/d/12TlBfhIiKtyBv8RnsoJR6F72bkPDGEvPOItJIxaEzE0/edit
- Course Playlist: https://www.youtube.com/playlist?list=PL3MmuxUbc_hKqamJqQ7Ew8HxptJYnXqQM
- Leaderboard: https://docs.google.com/spreadsheets/d/e/2PACX-1vTHTc2eDorvcprX3SRd_ZejSnOjd7SUBlmr7ttYs9NsbS3G9szB9wMlMfCOLVL5XWCB0p8oaDOfffaZ/pubhtml
- Deadline calendar: https://docs.google.com/spreadsheets/d/e/2PACX-1vRNTwA0Of1lyprYpn2YxU-l0gvNeq-up7g7ITB42nPf2gT9Qd3PTzqTmkjAZjk1s__r7D99CsJfcZEO/pubhtml?gid=0&single=true

The 2023 project had two cohorts with separate deadlines:
- Project Cohort #1: July 31, 2023
- Project Cohort #2: August 21, 2023

Table: 2023 Cohort Project Timeline

| Project Cohort | Submission Deadline | Peer Review Deadline |
|----------------|---------------------|----------------------|
| Cohort #1      | July 31, 2023       | August 10, 2023      |
| Cohort #2      | August 21, 2023     | August 29, 2023      |

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)

### 2024 Cohort

The 2024 cohort includes:

- Pre-Course Live Q&A
- Course Launch video and slides
- Technical FAQ documentation
- Course management platform
- Module-specific homework and solutions
- Project submissions with two attempts

Key links for 2024 cohort:
- Pre-Course Live Q&A: https://www.youtube.com/watch?v=YmllO3ld5LE
- Course Launch video: https://www.youtube.com/watch?v=2jM7t-NTZxs
- Technical FAQ: https://docs.google.com/document/d/12TlBfhIiKtyBv8RnsoJR6F72bkPDGEvPOItJIxaEzE0/edit
- Course management platform: https://courses.datatalks.club/mlops-zoomcamp-2024/

The 2024 project has two submission attempts, managed through the course platform.

Sources: [cohorts/2024/README.md](cohorts/2024/README.md), [cohorts/2024/project.md](cohorts/2024/project.md)

## Project Submission and Review Process

The final project is a key component of each cohort, allowing participants to apply all the knowledge gained throughout the course to build an end-to-end ML system.

```mermaid
sequenceDiagram
    participant Student
    participant Platform as "Course Platform"
    participant Peers as "Peer Reviewers"
    participant Organizers as "Course Organizers"
    
    Student->>Platform: Submit project with hash ID
    Note over Student,Platform: Hash ID is generated from student email
    Platform->>Organizers: Project submissions collected
    Organizers->>Peers: Assign projects for peer review
    Peers->>Platform: Submit reviews using evaluation form
    Platform->>Student: Provide feedback
    Organizers->>Student: Issue certificate upon completion
```

### Project Requirements

The project requires participants to:
1. Apply concepts learned in the course to build an end-to-end ML project
2. Evaluate 3 peers' projects (required to complete the course)
3. Use a hash ID generated from their email for project identification

### Submission Process

The submission process typically includes:
1. Submitting the project via a specified form or platform
2. Receiving peer review assignments
3. Conducting peer reviews by the specified deadline
4. Receiving feedback on their own project

Sources: [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md), [cohorts/2024/project.md](cohorts/2024/project.md)

## Module Implementation Across Cohorts

While the core curriculum remains consistent across cohorts, there may be variations in implementation details or tooling between different years. The diagram below shows how module implementations map to specific files and directories in the repository.

```mermaid
graph LR
    subgraph "Cohort Implementation"
        CM["Module Structure"] --> M1["01-intro"]
        CM --> M2["02-experiment-tracking"]
        CM --> M3["03-orchestration"]
        CM --> M4["04-deployment"]
        CM --> M5["05-monitoring"]
        CM --> M6["06-best-practices"]
        CM --> MP["07-project"]
        
        M1 --> HW1["homework.md"]
        M1 --> SOL1["homework.ipynb"]
        
        M2 --> HW2["homework.md"]
        M2 --> SOL2["solution/"]
        
        M5 --> HW5["homework.md"]
        M5 --> M5C["evidently_metrics_calculation.py"]
        M5 --> M5P["prefect_example.py"]
        
        MP --> PD["README.md/project.md"]
        MP --> PR["Peer Review Process"]
    end
```

Sources: [cohorts/2023/README.md](cohorts/2023/README.md), [cohorts/2024/README.md](cohorts/2024/README.md), [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)

## Cohort Resources and Support

Each cohort has access to various support resources:

1. **Technical FAQ**: A shared document addressing common technical issues and questions
2. **Community Support**: Typically through Slack channels or forums (specific details provided to participants)
3. **Course Videos**: Recorded sessions for each module
4. **Homework Solutions**: Reference implementations for homework assignments
5. **Deadline Calendars**: Detailed timelines for homework submissions and project deadlines

### Sample Homework Structure

The homework assignments follow a consistent pattern across cohorts, as shown in this example from the monitoring module:

Table: Monitoring Module Homework Structure

| Section | Description |
|---------|-------------|
| Prepare the dataset | Download and process required data |
| Metric | Add quality metrics for monitoring |
| Prefect flow | Update prefect tasks with proper configuration |
| Monitoring | Run monitoring for a new batch of data |
| Dashboard | Add panels with new metrics |

Sources: [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md), [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)

## Certificate Process

Upon successful completion of the course requirements (including homework assignments, the final project, and peer reviews), participants receive a certificate. The process typically involves:

1. Completing required homework assignments
2. Submitting a final project that meets the evaluation criteria
3. Performing peer reviews of other participants' projects
4. Ensuring the certificate name is properly recorded in the course platform

Sources: [cohorts/2024/project.md:23-24](cohorts/2024/project.md)

---

# Page: 2023 Cohort

# 2023 Cohort

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2022/05-monitoring/README.md](cohorts/2022/05-monitoring/README.md)
- [cohorts/2023/05-monitoring/homework.md](cohorts/2023/05-monitoring/homework.md)
- [cohorts/2023/07-project/README.md](cohorts/2023/07-project/README.md)
- [cohorts/2023/README.md](cohorts/2023/README.md)

</details>



## Purpose and Scope

This document provides detailed information about the 2023 Cohort of MLOps Zoomcamp, including its structure, schedule, modules, homework assignments, and project requirements. This page serves as a central reference for participants of the 2023 cohort specifically. For general course content information, see [MLOps Zoomcamp Overview](#1) and for other cohorts, refer to the corresponding pages under [Cohort Information](#10).

Sources: [cohorts/2023/README.md:1-7]()

## Course Structure

The 2023 Cohort of MLOps Zoomcamp consists of six instructional modules followed by a final project. Each module focuses on a specific aspect of MLOps and includes video lectures, hands-on exercises, and homework assignments. The course follows a structured progression, building skills incrementally from basic concepts to advanced implementations.

```mermaid
graph TD
    A["MLOps Zoomcamp 2023 Cohort"] --> B["Module 1: Introduction"]
    A --> C["Module 2: Experiment Tracking"]
    A --> D["Module 3: Orchestration and ML Pipelines"]
    A --> E["Module 4: Model Deployment"]
    A --> F["Module 5: Model Monitoring"]
    A --> G["Module 6: Best Practices"]
    A --> H["Final Project"]
    
    B --> B1["Environment Setup"]
    B --> B2["NYC Taxi Dataset"]
    
    C --> C1["MLflow Implementation"]
    C --> C2["Weights & Biases Workshop"]
    
    D --> D1["Prefect Workflows"]
    
    E --> E1["Web Services"]
    E --> E2["Streaming Deployment"]
    E --> E3["Batch Deployment"]
    
    F --> F1["Metrics Calculation"]
    F --> F2["PostgreSQL Storage"]
    F --> F3["Grafana Visualization"]
    
    G --> G1["Testing"]
    G --> G2["Infrastructure as Code"]
    G --> G3["CI/CD"]
    
    H --> H1["Project Cohort #1"]
    H --> H2["Project Cohort #2"]
```

Sources: [cohorts/2023/README.md:10-42]()

## Modules and Materials

The 2023 cohort covers six core modules, each with specific learning materials and homework assignments. Below is a detailed breakdown of each module:

### Module 1: Introduction

This introductory module establishes the foundation of MLOps concepts and introduces the NYC Taxi dataset used throughout the course.

- Homework assignment covering basic principles and dataset exploration
- Solution provided in notebook format

Sources: [cohorts/2023/README.md:10-13]()

### Module 2: Experiment Tracking

This module focuses on tracking ML experiments, model versioning, and registry using industry-standard tools.

- Core concepts implemented using MLflow
- Additional workshop on Weights & Biases as an alternative tracking tool
- Comprehensive homework with solutions provided

Sources: [cohorts/2023/README.md:15-20]()

### Module 3: Orchestration and ML Pipelines

This module covers workflow orchestration and ML pipeline creation, focusing on automation and reproducibility.

- Implementation using Prefect for workflow management
- Homework focusing on practical implementation of orchestrated workflows

Sources: [cohorts/2023/README.md:21-23]()

### Module 4: Model Deployment

This module teaches different model deployment strategies for real-world applications.

- Web service deployment using Flask and Docker
- Streaming and batch deployment methods
- Homework with provided solution

Sources: [cohorts/2023/README.md:25-28]()

### Module 5: Model Monitoring

This module covers techniques for monitoring ML models in production environments.

- Implementation using Evidently for metrics calculation
- Integration with PostgreSQL for storage and Grafana for visualization
- Detailed homework focusing on both batch and real-time monitoring

Sources: [cohorts/2023/README.md:30-32](), [cohorts/2023/05-monitoring/homework.md:1-4]()

### Module 6: Best Practices

This module covers industry best practices for MLOps, including testing, infrastructure management, and continuous integration.

- Testing methodologies for ML systems
- Infrastructure as Code implementation
- CI/CD pipelines for ML projects
- Homework with provided solution

Sources: [cohorts/2023/README.md:34-37]()

## Homework Assignments

Each module includes a homework assignment that reinforces the concepts covered. Homework assignments follow a consistent structure:

```mermaid
flowchart TD
    A["Homework Assignment"] --> B["Problem Statement"]
    B --> C["Implementation Tasks"]
    C --> D["Multiple Choice Questions"]
    D --> E["Submission via Form"]
    E --> F["Deadline"]
    
    G["Module Content"] --> A
    H["Technical FAQ"] --> A
    
    subgraph "Homework Components"
        B
        C
        D
    end
    
    subgraph "Submission Process"
        E
        F
    end
```

### Example: Module 5 Monitoring Homework

The monitoring module homework provides a good example of the typical structure:

1. **Objective**: Familiarize with monitoring for ML batch services using PostgreSQL and Grafana
2. **Tasks**:
   - Data preparation using NYC Taxi data
   - Implementing data quality metrics
   - Configuring Prefect flow for monitoring
   - Creating and customizing a monitoring dashboard
3. **Submission**: Via Google Form with a strict deadline

Sources: [cohorts/2023/05-monitoring/homework.md:1-80]()

## Final Project

The final project is a culminating activity that requires students to apply all concepts learned throughout the course to build an end-to-end ML system.

### Project Structure

The 2023 cohort offered two project submission windows (Project Cohort #1 and Project Cohort #2), each with distinct deadlines.

### Project Cohort #1

- **Submission Deadline**: July 31, 2023, 23:00 CEST
- **Peer Review Deadline**: August 10, 2023, 23:00 CEST

### Project Cohort #2

- **Submission Deadline**: August 21, 2023, 23:00 CEST
- **Peer Review Deadline**: August 29, 2023, 23:00 CEST

### Peer Review Process

```mermaid
sequenceDiagram
    participant Student as "Student"
    participant System as "Submission System"
    participant Peers as "Peer Reviewers"
    participant Feedback as "Feedback Dashboard"
    
    Student->>System: Submit project via Form
    System->>Peers: Assign projects to reviewers
    Note over System,Peers: 3 peers assigned per project
    Peers->>System: Complete review via Form
    System->>Feedback: Compile review results
    Feedback->>Student: Provide consolidated feedback
    
    Note over Student,Feedback: Project considered complete only after evaluating 3 peers
```

Peer review is a critical component of the project evaluation process. Each student is required to:

1. Submit their own project
2. Evaluate 3 peers' projects based on provided criteria
3. Complete the evaluation by the peer review deadline

Failure to complete peer reviews results in the project being considered incomplete.

Sources: [cohorts/2023/07-project/README.md:1-62]()

## Resources and Support

The 2023 cohort provides several resources to support students throughout the course:

1. **Pre-Course Q&A**: Recorded session answering common questions before course start
2. **Technical FAQ**: Comprehensive document addressing technical issues
3. **Course Playlist**: YouTube playlist containing all 2023 cohort videos
4. **Leaderboard**: Tracking student progress throughout the course
5. **Deadline Calendar**: Central reference for all important dates and deadlines

Sources: [cohorts/2023/README.md:3-7]()

## Evaluation System

The course uses a comprehensive evaluation system that includes:

1. **Homework Submissions**: Evaluated via Google Forms
2. **Project Submission**: Final project submission and peer review
3. **Feedback Dashboard**: Providing consolidated feedback from peers

### Project Evaluation Criteria

The project evaluation follows specific criteria outlined in the main course repository. Students are evaluated based on:

1. Problem description and dataset selection
2. Exploratory data analysis and feature engineering
3. Model training and experiment tracking
4. Model deployment
5. Best practices implementation
6. Documentation and reproducibility

The project submission requires students to generate a unique hash for their project using their email:

```python
from hashlib import sha1

def compute_hash(email):
    return sha1(email.lower().encode('utf-8')).hexdigest()
```

This hash is used to track submissions and assign peer reviewers.

Sources: [cohorts/2023/07-project/README.md:45-61]()

## Key Dates and Deadlines

The 2023 cohort follows a structured schedule with specific deadlines for each module and project submission. All deadlines are specified in Central European Summer Time (CEST).

### Module Deadlines

Using Module 5 (Monitoring) as an example:
- **Homework Submission Deadline**: July 7, 2023 (Friday), 23:00 CEST

### Project Deadlines

- **Project Cohort #1**:
  - Submission: July 31, 2023, 23:00 CEST
  - Peer Review: August 10, 2023, 23:00 CEST

- **Project Cohort #2**:
  - Submission: August 21, 2023, 23:00 CEST
  - Peer Review: August 29, 2023, 23:00 CEST

Sources: [cohorts/2023/05-monitoring/homework.md:76-80](), [cohorts/2023/07-project/README.md:11-41]()

## Technical Implementation Details

The monitoring module provides a good example of the technical implementation details covered in the course:

```mermaid
flowchart TB
    subgraph "Monitoring Infrastructure"
        A["Prefect Orchestration"] -->|"Schedules"| B["Metrics Calculation"]
        B -->|"Stores"| C["PostgreSQL Database"]
        C -->|"Visualizes"| D["Grafana Dashboard"]
        
        E["evidently_metrics_calculation.py"] -->|"Implements"| B
        F["Dashboard Config"] -->|"Configures"| D
    end
    
    subgraph "Data Flow"
        G["NYC Taxi Data (March 2023)"] -->|"Input"| H["Prediction Service"]
        H -->|"Generates"| I["Predictions"]
        I -->|"Monitored by"| B
    end
```

The monitoring system implemented in Module 5 uses several key components:

1. **Prefect**: For orchestrating the monitoring workflow with retries and error handling
2. **Evidently**: For calculating data quality and model performance metrics
3. **PostgreSQL**: For storing the calculated metrics
4. **Grafana**: For visualizing metrics through customizable dashboards

This implementation demonstrates the practical application of MLOps principles in a production-like environment.

Sources: [cohorts/2023/05-monitoring/homework.md:19-66](), [cohorts/2022/05-monitoring/README.md:59-117]()

---

# Page: 2024 Cohort

# 2024 Cohort

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cohorts/2024/01-intro/homework.ipynb](cohorts/2024/01-intro/homework.ipynb)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [cohorts/2024/project.md](cohorts/2024/project.md)

</details>



This document provides comprehensive information about the 2024 cohort of the MLOps Zoomcamp course, including its structure, schedule, available resources, and project requirements. For information about previous cohorts, see [2023 Cohort](#10.1).

## Course Overview

The 2024 MLOps Zoomcamp cohort offers a structured learning path for participants to master MLOps concepts and best practices through hands-on experience. The course uses the NYC Yellow Taxi dataset as a reference implementation throughout the modules.

### 2024 Cohort Structure

```mermaid
flowchart TD
    subgraph "2024 Cohort Learning Path"
        Start["Course Launch"] --> M1["Module 1: Introduction"]
        M1 --> M2["Module 2: Experiment Tracking"]
        M2 --> M3["Module 3: Orchestration"]
        M3 --> M4["Module 4: Deployment"]
        M4 --> M5["Module 5: Monitoring"]
        M5 --> M6["Module 6: Best Practices"]
        M6 --> P["Final Project"]
    end
    
    subgraph "Module Components"
        M1 --- C1["Environment Setup\nNYC Taxi Dataset"]
        M2 --- C2["MLflow\nExperiment Tracking"]
        M3 --- C3["Prefect/Mage\nML Pipelines"]
        M4 --- C4["Web Services\nBatch & Streaming"]
        M5 --- C5["Evidently\nGrafana & PostgreSQL"]
        M6 --- C6["Testing\nIaC & CI/CD"]
        P --- C7["End-to-End ML Project"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [cohorts/2024/README.md:1-41]()

## Learning Resources

The 2024 cohort provides various resources to support your learning journey:

| Resource | Description |
|----------|-------------|
| Pre-Course Q&A | Initial session to answer questions about the course |
| Course Launch Video | Introduction to the course content and structure |
| Technical FAQ | Document addressing common technical questions |
| Course Platform | Central hub for assignments, deadlines, and course progression |

### Module Content and Homework

Each module includes:
- Video lectures and demonstrations
- Hands-on exercises
- Homework assignments with clear instructions
- Solution references

Sources: [cohorts/2024/README.md:3-4]()

## Module Structure

The course is divided into six modules plus a final project:

### Module 1: Introduction
- Environment setup
- Introduction to MLOps concepts
- NYC Taxi dataset exploration
- Homework focusing on data preprocessing and simple model training

### Module 2: Experiment Tracking
- MLflow implementation
- Model registry
- Experiment tracking practices
- Homework on tracking experiments with MLflow

### Module 3: Orchestration and ML Pipelines
- Workflow orchestration with Prefect/Mage
- Building ML pipelines
- Homework on creating orchestrated workflows

### Module 4: Model Deployment
- Web service deployment
- Batch prediction systems
- Streaming deployment
- Homework on deploying ML models

### Module 5: Model Monitoring
- Monitoring with Evidently
- Grafana dashboards
- PostgreSQL for metrics storage
- Homework on implementing monitoring solutions

### Module 6: Best Practices
- Testing ML systems
- Infrastructure as Code with Terraform
- CI/CD for ML systems
- Homework on implementing best practices

Sources: [cohorts/2024/README.md:11-37]()

## NYC Taxi Dataset Implementation

The course uses the NYC Yellow Taxi dataset as a consistent example throughout all modules. Below is a visualization of the typical workflow used in the course exercises:

```mermaid
flowchart LR
    subgraph "NYC Taxi Duration Prediction Pipeline"
        Data["NYC Taxi Data"] --> Preprocess["Data Preprocessing"]
        Preprocess --> Features["Feature Engineering"]
        Features --> Training["Model Training"]
        Training --> Tracking["Experiment Tracking\n(MLflow)"]
        Tracking --> Registry["Model Registry"]
        Registry --> Deploy["Deployment"]
        Deploy --> Monitor["Monitoring"]
    end
    
    subgraph "Deployment Options"
        Deploy --- WebService["Web Service API"]
        Deploy --- Batch["Batch Prediction"]
        Deploy --- Stream["Streaming Pipeline"]
    end
    
    subgraph "Monitoring Components"
        Monitor --- Metrics["Performance Metrics"]
        Monitor --- Drift["Data Drift Detection"]
        Monitor --- Dashboard["Grafana Dashboard"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The [homework example for Module 1](cohorts/2024/01-intro/homework.ipynb) demonstrates this workflow's beginning stages, including:
- Data loading and exploration
- Feature preparation
- One-hot encoding
- Model training and evaluation

Sources: [cohorts/2024/01-intro/homework.ipynb:1-726]()

## Final Project

The capstone project is a crucial component of the 2024 cohort, allowing participants to apply all concepts learned throughout the course.

### Project Requirements

The final project requires participants to:
1. Build an end-to-end machine learning project
2. Implement experiment tracking
3. Create ML pipelines
4. Deploy the model
5. Set up monitoring
6. Follow best practices for code organization and documentation

### Submission Process

The 2024 cohort offers two project submission attempts:
- Project Attempt #1: First opportunity to submit and receive feedback
- Project Attempt #2: Second opportunity if needed

### Peer Review

An essential component of the project is the peer review process:
- Each participant must evaluate 3 peers' projects
- Failure to complete peer reviews will result in an incomplete course status

### Evaluation Criteria

Projects are evaluated based on criteria detailed in the [project evaluation documentation](../../../07-project/README.md).

Sources: [cohorts/2024/project.md:1-29]()

## Technical Infrastructure

The 2024 cohort utilizes a consistent set of technologies across all modules:

```mermaid
flowchart TB
    subgraph "MLOps Technical Stack"
        subgraph "Development Environment"
            Local["Local Development"] --- Docker["Docker Containers"]
            Docker --- GitHubCode["GitHub Codespaces"]
        end
        
        subgraph "MLOps Components"
            ExpTrack["Experiment Tracking\n(MLflow)"] --- ModelReg["Model Registry"]
            Orch["Orchestration\n(Prefect/Mage)"] --- Pipeline["ML Pipelines"]
            Deploy["Deployment\n(Web/Batch/Stream)"] --- Serve["Model Serving"]
            Monitor["Monitoring\n(Evidently)"] --- Metrics["Metrics Collection"]
            Metrics --- Storage["PostgreSQL Storage"]
            Storage --- Dashboard["Grafana Dashboard"]
            BestPrac["Best Practices"] --- Testing["Testing"]
            Testing --- IaC["Terraform IaC"]
            IaC --- CICD["CI/CD"]
        end
        
        subgraph "Cloud Infrastructure"
            AWS["AWS Services"] --- GCP["Google Cloud"]
            AWS --- S3["S3 Storage"]
            AWS --- Lambda["Lambda Functions"]
            AWS --- EC2["EC2 Instances"]
        end
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [cohorts/2024/README.md:11-37]()

## Community and Support

Participants in the 2024 cohort can access support through:
- DataTalks.Club Slack workspace
- Course-specific channels for each module
- Technical FAQ document
- Pre-recorded videos and live sessions

## Certificate of Completion

To receive a certificate for the 2024 cohort, participants must:
1. Complete all module homework assignments
2. Submit a final project that meets requirements
3. Perform peer reviews of three other projects

Note: Update your "Certificate name" in the course platform to ensure it appears correctly on your certificate.

Sources: [cohorts/2024/project.md:22-24]()