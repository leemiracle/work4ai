# Page: Machine Learning Zoomcamp Overview

# Machine Learning Zoomcamp Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



The Machine Learning Zoomcamp is a comprehensive, free 4-month course focused on practical machine learning engineering. It covers the complete ML lifecycle from fundamentals to advanced deployment techniques, providing hands-on experience with real-world projects. This page provides an overview of the course structure, learning approach, and key components.

Sources: [README.md:5-11]()

## Course Purpose and Goals

The Machine Learning Zoomcamp aims to bridge the gap between theoretical knowledge and practical implementation in machine learning. It is designed to equip participants with the skills needed to:

1. Understand fundamental ML concepts and algorithms
2. Build and evaluate ML models for regression and classification problems
3. Deploy ML models to production using various techniques
4. Apply advanced methods including ensemble learning and deep learning
5. Follow ML engineering best practices

The course is structured for both guided cohort-based learning and self-paced independent study.

Sources: [README.md:41-48](), [README.md:13-23]()

## Course Structure and Organization

The Machine Learning Zoomcamp follows a logical progression from foundational concepts to advanced techniques, with projects serving as integration points throughout the course.

```mermaid
flowchart TD
    A["Machine Learning Zoomcamp"] --> B["Foundational ML"]
    A --> C["Applied ML"]
    A --> D["Deployment Techniques"]
    A --> E["Projects"]
    
    B --> B1["Introduction to ML"]
    B --> B2["Regression"]
    B --> B3["Classification"]
    B --> B4["Evaluation Metrics"]
    
    C --> C1["Decision Trees & Ensemble Learning"]
    C --> C2["Deep Learning"]
    
    D --> D1["Flask Web Services"]
    D --> D2["Containerization with Docker"]
    D --> D3["Serverless Deployment"]
    D --> D4["Kubernetes & TensorFlow Serving"]
    
    E --> E1["Midterm Project"]
    E --> E2["Capstone Project"]
    
    classDef module fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B1,B2,B3,B4,C1,C2,D1,D2,D3,D4,E1,E2 module;
```

Sources: [README.md:49-113]()

### Module Progression

The course consists of interconnected modules that build upon each other, following a practical, project-oriented approach:

1. **Introduction to Machine Learning** - Covers ML fundamentals, the distinction between ML and rule-based systems, supervised learning concepts, and the CRISP-DM framework

2. **Regression** - Car price prediction project with data analysis, linear regression, and feature engineering

3. **Classification** - Churn prediction project, logistic regression, and model interpretation

4. **Evaluation Metrics** - Accuracy, precision, recall, ROC curves, AUC, and cross-validation techniques

5. **Deployment** - Saving and loading models, Flask API implementation, Docker containerization, and cloud deployment

6. **Decision Trees & Ensemble Learning** - Advanced models including random forests and gradient boosting

7. **Neural Networks & Deep Learning** - TensorFlow, Keras, CNNs, and transfer learning

8. **Serverless Deep Learning** - AWS Lambda, TensorFlow Lite, and API Gateway

9. **Kubernetes & TensorFlow Serving** - Scalable ML deployment using Kubernetes

10. **Projects** - Midterm and capstone projects integrating all learned concepts

Sources: [README.md:51-113]()

## Learning Methodology

The Machine Learning Zoomcamp employs a hands-on approach that emphasizes practical application and real-world problem solving.

```mermaid
graph LR
    A["Learn Concepts"] --> B["Practice with Code"]
    B --> C["Apply to Projects"]
    C --> D["Deploy Models"]
    D --> E["Evaluate & Iterate"]
    
    subgraph "Knowledge Flow"
        direction LR
        A --> F["Theory"]
        B --> G["Implementation"]
        C --> H["Integration"]
        D --> I["Production"]
    end
```

Sources: [README.md:33-40]()

### End-to-End Machine Learning Workflow

The course teaches a complete machine learning workflow from data acquisition to model monitoring:

```mermaid
graph LR
    A["Data Acquisition"] --> B["Exploratory Data Analysis"]
    B --> C["Data Preparation"]
    C --> D["Feature Engineering"]
    D --> E["Model Training"]
    E --> F["Model Evaluation"]
    F --> G["Model Deployment"]
    G --> H["Model Monitoring"]
    
    E --> E1["Regression Models"]
    E --> E2["Classification Models"]
    E --> E3["Ensemble Models"]
    E --> E4["Deep Learning Models"]
    
    G --> G1["Flask Web Services"]
    G --> G2["Docker Containers"]
    G --> G3["Serverless Functions"]
    G --> G4["Kubernetes Deployments"]
```

Sources: [README.md:59-84]()

## Deployment Focus

A significant portion of the Machine Learning Zoomcamp is dedicated to deployment methods, reflecting the course's emphasis on practical application and production-ready systems.

```mermaid
graph TD
    A["Deployment Approaches"] --> B["Flask Web Services"]
    A --> C["Docker Containerization"]
    A --> D["Serverless Deployment"]
    A --> E["Kubernetes Orchestration"]
    
    B --> B1["REST API Development"]
    B --> B2["Model Serialization"]
    B --> B3["Web Server Configuration"]
    
    C --> C1["Environment Isolation"]
    C --> C2["Reproducible Environments"]
    C --> C3["Container Orchestration"]
    
    D --> D1["AWS Lambda"]
    D --> D2["TensorFlow Lite"]
    D --> D3["API Gateway Integration"]
    
    E --> E1["Kubernetes Deployments"]
    E --> E2["TensorFlow Serving"]
    E --> E3["Scalable Model Serving"]
```

Sources: [README.md:79-110]()

## Community and Learning in Public

The Machine Learning Zoomcamp encourages a collaborative learning environment through community support and the concept of "Learning in Public."

### Slack Community

Participants can join the DataTalks.Club Slack community (`#course-ml-zoomcamp` channel) to:
- Ask questions and receive help
- Network with fellow learners
- Discuss course materials and projects
- Share resources and insights

Sources: [README.md:114-117](), [README.md:18]()

### Learning in Public Approach

Learning in Public is a core philosophy of the course, encouraging participants to document and share their learning journey on social media platforms.

Benefits of Learning in Public include:
- Expanding your professional network
- Creating a portfolio of work
- Receiving feedback from the community
- Increasing visibility for job opportunities
- Building credibility in the field

Participants can submit links to their public posts along with homework assignments and projects, creating a documented record of their progress.

Sources: [learning-in-public.md:1-34]()

## Participation Options

### Cohort-Based Learning

The ML Zoomcamp offers structured cohorts that follow a set schedule:
- Regular deadlines and milestones
- Peer interaction and feedback
- Organized communication channels
- Homework assignments and projects
- Community support and guidance

### Self-Paced Learning

For those who prefer to learn independently, all course materials are freely available:
1. Access to all videos and code
2. Self-guided progress through modules
3. Homework solutions for self-assessment
4. Project guidelines for independent work
5. Community support through Slack

Sources: [README.md:25-40]()

## Prerequisites

To get the most from the Machine Learning Zoomcamp, participants should have:
- Prior programming experience (at least 1+ year)
- Comfort with command line basics
- No prior ML knowledge is required

Sources: [README.md:44-48]()

## Course Implementation

The Machine Learning Zoomcamp is designed with flexibility in mind, allowing participants to engage with the material in a way that fits their learning style and schedule. For more detailed information about following the course independently, see [Course Implementation](#5).

Sources: [README.md:33-40]()

---

# Page: Course Structure and Syllabus

# Course Structure and Syllabus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [README.md](README.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/01-intro/homework_1.ipynb](cohorts/2024/01-intro/homework_1.ipynb)
- [cohorts/2024/03-classification/homework_3.ipynb](cohorts/2024/03-classification/homework_3.ipynb)
- [cohorts/2024/08-deep-learning/homework_8.ipynb](cohorts/2024/08-deep-learning/homework_8.ipynb)
- [cohorts/2024/10-kubernetes/homework/components.yaml](cohorts/2024/10-kubernetes/homework/components.yaml)
- [cohorts/2024/10-kubernetes/homework/deployment.yaml](cohorts/2024/10-kubernetes/homework/deployment.yaml)
- [cohorts/2024/10-kubernetes/homework/hpa.yaml](cohorts/2024/10-kubernetes/homework/hpa.yaml)
- [cohorts/2024/10-kubernetes/homework/service.yaml](cohorts/2024/10-kubernetes/homework/service.yaml)
- [cohorts/2024/10-kubernetes/homework/test.py](cohorts/2024/10-kubernetes/homework/test.py)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



This page outlines the comprehensive structure, module organization, and learning progression of the Machine Learning Zoomcamp - a free 4-month course on Machine Learning Engineering. It provides an overview of the course content, prerequisites, and the various projects that form a central part of the learning experience.

## Course Overview

The Machine Learning Zoomcamp is designed as an end-to-end program covering the full machine learning lifecycle - from data exploration and model development to deployment and monitoring.

```mermaid
flowchart TD
    A["Machine Learning Zoomcamp"]
    A --> B["10 Core Modules"]
    A --> C["3 Projects"]
    A --> D["Optional Activities"]
    
    B --> B1["Fundamentals & Basics"]
    B --> B2["Modeling Techniques"]
    B --> B3["Evaluation Methods"]
    B --> B4["Deployment Options"]
    
    C --> C1["Midterm Project"]
    C --> C2["Capstone Project 1"]
    C --> C3["Capstone Project 2"]
    
    D --> D1["Optional Article"]
    D --> D2["Competition"]
    
    B1 --> M1["1. Intro to ML"]
    B2 --> M2["2. Regression"]
    B2 --> M3["3. Classification"]
    B3 --> M4["4. Evaluation Metrics"]
    B4 --> M5["5. ML Deployment"]
    B2 --> M6["6. Trees & Ensemble"]
    B3 --> M8["8. Deep Learning"]
    B4 --> M9["9. Serverless"]
    B4 --> M10["10. Kubernetes"]
    B4 --> M11["11. KServe (Optional)"]
    
    classDef moduleClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class M1,M2,M3,M4,M5,M6,M8,M9,M10,M11 moduleClass;
```

Sources: [README.md:41-113](). [cohorts/2023/README.md:13-118](). [cohorts/2024/README.md:11-96]().

## Prerequisites

Before starting the course, participants should have:

- Prior programming experience (at least 1+ years)
- Comfort with command line basics
- No prior ML knowledge required

Sources: [README.md:44-47]().

## Course Timeline and Structure

The Machine Learning Zoomcamp follows a structured progression through fundamental ML concepts and increasingly advanced deployment techniques.

```mermaid
gantt
    title ML Zoomcamp 4-Month Timeline
    dateFormat  YYYY-MM-DD
    axisFormat %m/%d
    
    section Fundamentals
    Module 1: Introduction to ML        :a1, 2023-09-01, 7d
    Module 2: Regression                :a2, after a1, 7d
    Module 3: Classification            :a3, after a2, 7d
    Module 4: Evaluation                :a4, after a3, 7d
    
    section Deployment
    Module 5: ML Deployment             :a5, after a4, 7d
    
    section Advanced ML
    Module 6: Trees & Ensemble          :a6, after a5, 7d
    
    section Projects
    Midterm Project                     :a7, after a6, 14d
    
    section Deep Learning
    Module 8: Deep Learning             :a8, after a7, 7d
    
    section Advanced Deployment
    Module 9: Serverless                :a9, after a8, 7d
    Module 10: Kubernetes               :a10, after a9, 7d
    Module 11: KServe (Optional)        :a11, after a10, 7d
    
    section Final Projects
    Capstone Project 1                  :a12, after a11, 14d
    Capstone Project 2                  :a13, after a12, 14d
```

Sources: [README.md:41-113](). [cohorts/2023/README.md:11-117](). [cohorts/2024/README.md:11-95]().

## Detailed Module Content

### Module 1: Introduction to Machine Learning
- ML vs. Rule-Based Systems
- Supervised Learning Fundamentals
- CRISP-DM Framework
- Model Selection Process
- Environment Setup
- Python for Data Science basics

### Module 2: Machine Learning for Regression
- Car Price Prediction Project
- Exploratory Data Analysis
- Linear Regression Fundamentals
- Feature Engineering techniques
- Regularization (Ridge/Lasso)

### Module 3: Machine Learning for Classification
- Churn Prediction Project
- Feature Selection and Encoding
- Logistic Regression
- Model Interpretation

### Module 4: Evaluation Metrics for Classification
- Accuracy, Precision, Recall
- ROC Curves & AUC
- Cross-Validation
- Performance tuning

### Module 5: Deploying Machine Learning Models
- Saving & Loading Models
- Flask API Development
- Docker & Virtual Environments
- Cloud Deployment (AWS)

### Module 6: Decision Trees & Ensemble Learning
- Decision Trees
- Random Forest
- Gradient Boosting
- Model Selection & Hyperparameter Tuning

### Module 7: Midterm Project
- End-to-end ML application
- Public dataset exploration
- Model building and deployment
- Peer review process

### Module 8: Neural Networks & Deep Learning
- TensorFlow & Keras fundamentals
- Convolutional Neural Networks
- Transfer Learning
- Model Optimization & Regularization

### Module 9: Serverless Deep Learning
- Serverless concepts
- AWS Lambda & TensorFlow Lite
- API Gateway
- Serverless deployment pipelines

### Module 10: Kubernetes & TensorFlow Serving
- TensorFlow Model Serving
- Kubernetes basics
- Deploying ML models to Kubernetes clusters
- Scaling ML applications

### Module 11: KServe (Optional)
- Advanced model serving
- KServe fundamentals
- Model deployments with KServe

Sources: [README.md:51-110](). [cohorts/2023/README.md:15-94](). [cohorts/2024/README.md:13-88]().

## Learning Path and Modeling Techniques

The course follows a progressive learning path, building skills incrementally from basic concepts to advanced deployment techniques.

```mermaid
graph TB
    subgraph "Data Understanding & Preparation"
        A["Exploratory Data Analysis"] --> B["Feature Engineering"]
        B --> C["Data Preprocessing"]
    end
    
    subgraph "Model Development"
        D["Linear Models"]
        E["Tree-Based Models"]
        F["Neural Networks"]
        
        C --> D 
        D --> E
        E --> F
    end
    
    subgraph "Model Evaluation"
        G["Accuracy Metrics"]
        H["Precision & Recall"]
        I["ROC & AUC"]
        J["Cross-Validation"]
        
        D -.-> G
        E -.-> H
        E -.-> I
        F -.-> J
    end
    
    subgraph "Model Deployment"
        K["Flask Web Services"]
        L["Docker Containers"]
        M["Serverless Functions"]
        N["Kubernetes Clusters"]
        
        G --> K
        H --> L
        I --> M
        J --> N
    end
```

Sources: [README.md:59-109](). [cohorts/2023/README.md:15-94](). [cohorts/2024/README.md:13-88]().

## Project Components

Projects form a central part of the Machine Learning Zoomcamp, allowing participants to apply what they've learned to real-world problems.

| Project Type | Timeline | Description |
|--------------|----------|-------------|
| **Midterm Project** | After Module 6 | End-to-end ML project with free choice of dataset covering all concepts learned up to Module 6. Includes data preparation, EDA, feature engineering, modeling, and evaluation. |
| **Capstone Project 1** | After Module 11 | Comprehensive project incorporating deep learning and advanced deployment methods. Focuses on real-world problem solving with advanced ML techniques. |
| **Capstone Project 2** | Final project | Optional second capstone for further skill demonstration. Opportunity to explore alternative deployment methods or tackle more complex ML problems. |
| **Optional Article** | Any time | Technical article demonstrating understanding of ML concepts. Opportunity to build portfolio and establish online presence. |
| **Competition** | Course conclusion | Competitive ML challenge to test skills against fellow participants. Practical application of optimization techniques. |

Sources: [README.md:111-113](). [cohorts/2023/README.md:62-117](). [cohorts/2024/README.md:47-95](). [cohorts/2023/projects.md:1-40]().

## Project Evaluation Process

```mermaid
sequenceDiagram
    participant Student as "Student"
    participant Form as "Submission Form"
    participant Peers as "Peer Reviewers"
    participant Feedback as "Feedback System"
    
    Student->>Form: Submit project
    Form->>Peers: Assign peer reviewers
    Peers->>Peers: Review using evaluation criteria
    Peers->>Feedback: Submit evaluation
    Feedback->>Student: Provide consolidated feedback
    
    Note over Student,Feedback: Evaluation criteria include<br>problem description, EDA,<br>modeling, deployment, code quality
```

Sources: [cohorts/2023/projects.md:5-8](). [cohorts/2023/projects.md:11-36]().

## Course Delivery Methods

The Machine Learning Zoomcamp can be followed in two ways:

### Cohort-Based Learning

- Structured timeline with defined start/end dates
- Weekly deadlines for homework assignments
- Access to live Q&A sessions
- Peer reviews and community interaction
- Leaderboard participation
- Official course completion recognition

### Self-Paced Learning

- Free access to all course materials
- Flexible timeline for completion
- Independent study approach
- Community support via Slack
- All homework solutions provided
- Project guidelines available for practice

Sources: [README.md:25-39](). [cohorts/2023/README.md:1-12](). [cohorts/2024/README.md:1-9]().

## Community and Support

The course offers extensive community support through:

- Dedicated Slack channel (#course-ml-zoomcamp)
- Q&A sessions with instructors
- Peer learning and networking
- Learning in Public initiative
- Course GitHub repository

```mermaid
graph LR
    A["Community Support System"]
    
    A --> B["Slack Channel<br>#course-ml-zoomcamp"]
    A --> C["GitHub Repository<br>DataTalksClub/ml-zoomcamp"]
    A --> D["Q&A Sessions"]
    A --> E["Peer Learning Groups"]
    
    B --> F["Technical Questions"]
    B --> G["Project Discussions"]
    B --> H["Resource Sharing"]
    
    C --> I["Code Examples"]
    C --> J["Assignment Solutions"]
    C --> K["Project Templates"]
    
    D --> L["Live Instructor Support"]
    E --> M["Cross-Project Feedback"]
    
    classDef nodeClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K,L,M nodeClass;
```

Sources: [README.md:16-23](). [README.md:114-160](). [learning-in-public.md:1-34]().

## Homework and Assignments

Each module includes homework assignments that reinforce the concepts covered:

1. Weekly homework exercises delivered via GitHub
2. Practical application of module concepts
3. Real-world datasets and problems
4. Automated submission forms for tracking
5. Reference solutions provided after deadlines
6. Scores contributing to overall leaderboard

The homework process follows a consistent pattern:

```mermaid
flowchart LR
    A["Module Content"] --> B["Homework Assignment"]
    B --> C["Local Development"]
    C --> D["Solution Testing"]
    D --> E["Submission Form"]
    E --> F["Automated Feedback"]
    F --> G["Leaderboard Update"]
    
    H["Reference Solution"] -.-> I["Compare & Learn"]
    G --> I
    
    classDef nodeClass fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I nodeClass;
```

Sources: [cohorts/2024/README.md:11-96](). [cohorts/2023/README.md:11-118](). [cohorts/2023/leaderboard.md:1-579]().

## Technology Stack

The course covers a comprehensive technology stack for machine learning development and deployment:

| Component | Technologies |
|-----------|-------------|
| **Programming Language** | Python |
| **Core ML Libraries** | NumPy, Pandas, Scikit-Learn |
| **Visualization** | Matplotlib, Seaborn |
| **Deep Learning** | TensorFlow, Keras |
| **Deployment (API)** | Flask, FastAPI |
| **Containerization** | Docker |
| **Cloud Deployment** | AWS Lambda, API Gateway |
| **Orchestration** | Kubernetes |
| **Model Serving** | TensorFlow Serving, KServe |

Sources: [README.md:51-110](). [cohorts/2023/README.md:15-94](). [cohorts/2024/README.md:13-88]().

## Key Differences Between Cohorts

The Machine Learning Zoomcamp evolves with each cohort, incorporating improvements and updates:

| Feature | 2021 Cohort | 2022 Cohort | 2023 Cohort | 2024 Cohort |
|---------|-------------|-------------|-------------|-------------|
| **Deep Learning Platform** | Local | Local | Saturn Cloud | Saturn Cloud |
| **Course Platform** | GitHub only | GitHub + Forms | GitHub + Forms | Dedicated Course Platform |
| **Homework Tracking** | Manual | Automated | Automated + Leaderboard | Integrated Platform |
| **Competition** | None | Optional | Required | Required |
| **KServe Module** | Not included | Not included | Optional | Optional |

Sources: [cohorts/2023/README.md:1-118](). [cohorts/2024/README.md:1-96]().

## Summary

The Machine Learning Zoomcamp provides a comprehensive, hands-on learning experience covering the full ML engineering lifecycle. Through a carefully structured curriculum, participants progress from ML fundamentals to advanced deployment techniques, developing practical skills through projects and homework assignments.

The course emphasizes both technical knowledge and practical application, preparing participants to build and deploy real-world machine learning solutions. Community support and peer learning enhance the experience, whether following along with a cohort or learning at your own pace.

---

# Page: Learning Path and Resources

# Learning Path and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [README.md](README.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



This page outlines the recommended learning journey through the Machine Learning Zoomcamp and provides a comprehensive guide to all resources available for students. For information about the course structure and syllabus, see [Course Structure and Syllabus](#1.1). For details on community participation, see [Community and Learning in Public](#1.3).

## Learning Journey Overview

The Machine Learning Zoomcamp follows a carefully designed progression that builds your skills from foundational concepts to advanced machine learning engineering. Whether you're following the cohort-based schedule or learning at your own pace, this structured path ensures you develop a comprehensive understanding of the ML lifecycle.

```mermaid
flowchart LR
    A["Start Your ML Journey"] --> B["ML Fundamentals"]
    B --> C["Regression"]
    C --> D["Classification"]
    D --> E["Evaluation Metrics"]
    E --> F["Model Deployment"]
    F --> G["Trees & Ensemble Learning"]
    G --> H["Midterm Project"]
    H --> I["Deep Learning"]
    I --> J["Serverless Deployment"]
    J --> K["Kubernetes Deployment"]
    K --> L["Capstone Project"]
    
    classDef milestone stroke-width:2px;
    class H,L milestone;
```

Sources: [README.md:41-114](), [cohorts/2023/README.md:13-107]()

## Prerequisites and Preparation

Before beginning the course, ensure you have:

- Programming experience (at least 1+ year)
- Comfort with command line basics
- Python installed (version 3.9+ recommended)
- Development environment set up (instructions provided in Module 1)

No prior machine learning knowledge is required.

Sources: [README.md:44-47]()

## Learning Pathways

The Machine Learning Zoomcamp offers two primary learning pathways:

### Cohort-Based Learning

The cohort-based pathway follows a structured schedule with:
- Fixed start and end dates
- Weekly deadlines for homework submissions
- Peer review for projects
- Instructor support during the cohort period
- Community engagement through Slack

To participate in a cohort:
1. Register for the upcoming cohort through the provided form
2. Subscribe to the Google Calendar for important dates
3. Join the dedicated Slack channel

```mermaid
gantt
    title "Typical Cohort Timeline"
    dateFormat  YYYY-MM-DD
    axisFormat %b
    
    section Modules
    ML Introduction       :a1, 2023-09-01, 1w
    Regression            :a2, after a1, 1w
    Classification        :a3, after a2, 1w
    Evaluation            :a4, after a3, 1w
    Deployment            :a5, after a4, 1w
    Trees & Ensemble      :a6, after a5, 1w
    
    section Projects
    Midterm Project       :p1, after a6, 2w
    Deep Learning         :a7, after p1, 1w
    Serverless            :a8, after a7, 1w
    Kubernetes            :a9, after a8, 1w
    Capstone Project      :p2, after a9, 3w
```

Sources: [README.md:25-32](), [cohorts/2023/README.md:1-12](), [cohorts/2023/projects.md:1-37]()

### Self-Paced Learning

The self-paced pathway allows you to progress through the material according to your own schedule:

1. Follow the course modules in sequence
2. Complete homework assignments (solutions are provided)
3. Join the Slack community for questions and discussion
4. Work on the projects to consolidate your learning

Sources: [README.md:33-39]()

## Module Progression

The course follows a logical progression through the machine learning lifecycle:

| Module | Topics | Key Skills |
|--------|--------|------------|
| 1. Introduction to ML | ML vs Rule-Based Systems, Supervised Learning, CRISP-DM Framework | Environment Setup, Data Exploration |
| 2. ML for Regression | Car Price Prediction, Linear Regression, Feature Engineering | Data Preprocessing, Model Training |
| 3. ML for Classification | Churn Prediction, Logistic Regression, Feature Selection | Classification Techniques, Model Interpretation |
| 4. Evaluation Metrics | Accuracy, Precision, Recall, ROC Curves, Cross-Validation | Model Evaluation, Performance Assessment |
| 5. Deploying ML Models | Saving & Loading Models, Flask APIs, Docker | Web Service Deployment, Containerization |
| 6. Trees & Ensemble Learning | Decision Trees, Random Forest, Gradient Boosting | Model Selection, Hyperparameter Tuning |
| 7. Neural Networks & Deep Learning | TensorFlow, Keras, CNNs, Transfer Learning | Model Optimization, Image Processing |
| 8. Serverless Deep Learning | AWS Lambda, TensorFlow Lite, API Gateway | Cloud Deployment, Serverless Architecture |
| 9. Kubernetes & TF Serving | TensorFlow Serving, Kubernetes Basics | Scalable ML Systems, Orchestration |

Sources: [README.md:51-109](), [cohorts/2023/README.md:15-93]()

## Project-Based Learning

The ML Zoomcamp incorporates two major projects that consolidate your learning:

### Midterm Project

The midterm project occurs halfway through the course after completing the core ML modules:
- Develop a complete ML solution for a problem of your choice
- Apply regression or classification techniques
- Implement model deployment
- Create documentation and presentation

Deadlines and submission details are provided in the cohort-specific materials.

### Capstone Project

The capstone project comes at the end of the course and integrates all concepts:
- Tackle a more complex ML problem
- Implement advanced deployment strategies
- Apply deep learning techniques (optional)
- Create comprehensive documentation

```mermaid
flowchart TD
    A["Choose Project Topic"] --> B["Explore Dataset"]
    B --> C["Perform Exploratory Analysis"]
    C --> D["Develop ML Model"]
    D --> E["Evaluate Model Performance"]
    E --> F["Implement Deployment"]
    F --> G["Document & Present"]
    
    G --> H["Submit for Peer Review"]
    H --> I["Receive Feedback"]
    I --> J["Refine Implementation"]
    
    subgraph "ML Development Process"
        A
        B
        C
        D
        E
        F
        G
    end
    
    subgraph "Peer Learning"
        H
        I
        J
    end
```

Sources: [cohorts/2023/projects.md:1-37](), [README.md:111-113]()

## Available Resources

### Learning Materials

1. **Course Videos**
   - Comprehensive video lectures for each module
   - Walkthrough tutorials for hands-on exercises
   - Available on the official YouTube playlist

2. **GitHub Repository**
   - Complete codebase with examples and templates
   - Notebooks for each module with detailed explanations
   - Homework assignments and solutions

3. **Written Materials**
   - Module notes and summaries
   - Reference documentation
   - Supplementary reading recommendations

Sources: [README.md:19-22](), [cohorts/2023/README.md:8-9]()

### Support Resources

1. **Community Support**
   - Slack channel (`#course-ml-zoomcamp`) for discussions and questions
   - Telegram announcements channel for updates
   - Peer learning through project reviews

2. **Course Administration**
   - Google Calendar with important dates
   - Deadline calendar for assignments and projects
   - FAQ document for common questions

3. **Additional Resources**
   - Saturn Cloud environment for deep learning (free compute hours)
   - Optional article assignment for deeper exploration
   - Kaggle competition participation

```mermaid
graph TD
    A["ML Zoomcamp Resources"] --> B["Learning Materials"]
    A --> C["Support Resources"]
    A --> D["Development Tools"]
    
    B --> B1["Course Videos"]
    B --> B2["GitHub Code"]
    B --> B3["Notebooks"]
    B --> B4["Homework Assignments"]
    
    C --> C1["Slack Community"]
    C --> C2["Course Calendar"]
    C --> C3["FAQ Document"]
    C --> C4["Telegram Announcements"]
    
    D --> D1["Python Environment"]
    D --> D2["Docker"]
    D --> D3["Cloud Services"]
    D --> D4["Saturn Cloud"]
    
    C1 --> C1.1["#course-ml-zoomcamp Channel"]
    C1 --> C1.2["Learning in Public"]
    
    D3 --> D3.1["AWS Lambda"]
    D3 --> D3.2["Kubernetes"]
```

Sources: [README.md:17-22](), [cohorts/2023/README.md:5-9](), [learning-in-public.md:1-33]()

## Learning Process and Workflow

### Weekly Learning Cycle

For cohort-based learning, each module typically follows this cycle:

1. **Watch lecture videos** - Understand theoretical concepts
2. **Review code examples** - Study the implementation in notebooks
3. **Complete homework** - Apply what you've learned to solve problems
4. **Submit your solution** - Through the provided submission form
5. **Engage with the community** - Discuss challenges and insights on Slack

### Homework Submission Process

```mermaid
flowchart LR
    A["Watch Module Videos"] --> B["Study Notebook Examples"]
    B --> C["Complete Homework Assignment"]
    C --> D["Submit via Google Form"]
    D --> E["Compare with Solutions"]
    E --> F["Discuss on Slack"]
    
    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```

Most modules include homework assignments to reinforce learning:

1. Homework specifications are provided in the cohort's GitHub folder
2. Submissions are made through Google Forms by the specified deadline
3. Solutions are published after the deadline
4. Points are awarded for correct submissions
5. A leaderboard tracks performance across assignments

Sources: [cohorts/2023/README.md:10-11](), [cohorts/2023/06-trees/homework.md:1-180](), [cohorts/2023/04-evaluation/homework.md:1-170]()

### Project Workflow

```mermaid
flowchart TD
    A["Project Announcement"] --> B["Topic Selection"]
    B --> C["Development Phase"]
    C --> D["Project Submission"]
    D --> E["Peer Review Assignment"]
    E --> F["Conduct Reviews"]
    F --> G["Receive Feedback"]
    
    style A stroke-width:1px
    style D stroke-width:1px
    style G stroke-width:1px
```

Projects follow a structured workflow:

1. **Project specifications** are announced with clear requirements
2. **Development phase** typically spans 2-3 weeks
3. **Submission** includes code, documentation, and sometimes a presentation
4. **Peer review** is assigned - each participant reviews others' projects
5. **Feedback** is provided based on established evaluation criteria

Sources: [cohorts/2023/projects.md:1-37](), [cohorts/2023/leaderboard.md:1-600]()

## Learning in Public

The Machine Learning Zoomcamp encourages "Learning in Public" - sharing your progress, insights, and challenges on social media and other platforms:

- **Document your journey** through blog posts, GitHub repositories, or social media
- **Share your projects** to get feedback from the wider community
- **Ask questions publicly** to help others with similar challenges
- **Submit your public learning links** when completing homework or projects

Benefits include:
- Expanding your professional network
- Creating a portfolio of work
- Deepening your understanding through explanation
- Increasing your visibility in the ML community

Sources: [learning-in-public.md:1-33](), [cohorts/2023/leaderboard.md:1-600]()

## Tips for Success

1. **Follow the sequence** - Modules build upon each other
2. **Practice consistently** - ML skills develop through repeated application
3. **Engage with the community** - Ask questions and help others
4. **Work on real problems** - Apply concepts to your own datasets
5. **Review and revise** - Return to earlier modules when needed
6. **Set realistic goals** - Allocate sufficient time for each module and project

Sources: [README.md:33-39](), [cohorts/2023/README.md:119]()

## Supplementary Tools and Technologies

Throughout the course, you'll work with various tools and technologies that support the ML development process:

| Tool/Technology | Purpose | Modules |
|-----------------|---------|---------|
| NumPy, Pandas | Data manipulation and analysis | 1-6 |
| Scikit-learn | ML algorithms and evaluation | 2-6 |
| Flask | Web service development | 5 |
| Docker | Containerization | 5, 9 |
| TensorFlow/Keras | Deep learning | 7 |
| AWS Lambda | Serverless deployment | 8 |
| Kubernetes | Container orchestration | 9 |
| TensorFlow Serving | Model serving | 9 |

Sources: [README.md:51-109]()

By following this learning path and leveraging the provided resources, you'll develop a comprehensive set of skills in machine learning engineering, from foundational concepts to advanced deployment strategies.

---

# Page: Community and Learning in Public

# Community and Learning in Public

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



## Purpose and Scope

This document explains how the community aspect of the Machine Learning Zoomcamp works and the benefits of participating in "learning in public." It covers the community structure, communication channels, how to engage with fellow learners, and how documenting your learning journey publicly can enhance your experience and career prospects.

## Community Structure

The ML Zoomcamp is designed as a community-driven learning experience, where participants learn not just from the course materials but also from each other through active engagement and knowledge sharing.

```mermaid
flowchart TD
    A["ML Zoomcamp Community Structure"] --> B["Primary Communication Channels"]
    A --> C["Community Resources"]
    A --> D["Participant Engagement"]

    B --> B1["Slack #course-ml-zoomcamp Channel"]
    B --> B2["GitHub Discussions"]
    B --> B3["Telegram Announcements"]

    C --> C1["Course FAQ"]
    C --> C2["GitHub Repository"]
    C --> C3["Community Guidelines"]

    D --> D1["Asking Questions"]
    D --> D2["Sharing Solutions"]
    D --> D3["Learning in Public Posts"]
    D --> D4["Project Peer Reviews"]

    D1 --> E1["Guidelines for Effective Questions"]
    D3 --> E2["Submission Process"]
    D4 --> E3["Feedback Process"]
```

### Communication Channels

The community operates through several key channels:

1. **Slack Channel**: The [`#course-ml-zoomcamp`](https://app.slack.com/client/T01ATQK62F8/C0288NJ5XSA) channel on DataTalks.Club Slack is the primary hub for discussions, troubleshooting, and networking.

2. **GitHub Repository**: The [machine-learning-zoomcamp](https://github.com/DataTalksClub/machine-learning-zoomcamp) repository hosts all course materials and serves as a collaboration platform.

3. **Telegram Announcements**: For important course updates and announcements.

When participating in the Slack channel, it's recommended to follow the guidelines for asking questions effectively, which helps in maintaining an organized and helpful discussion environment.

Sources: [README.md:116-123]()

## What is Learning in Public?

"Learning in public" refers to the practice of documenting your learning progress and sharing it openly on public platforms rather than keeping it private.

```mermaid
flowchart LR
    A["Learning Approaches"] --> B["Private Learning"]
    A --> C["Learning in Public"]
    
    B --> B1["Consuming Content Privately"]
    B --> B2["Limited Feedback Loop"]
    B --> B3["Isolated Problem Solving"]
    
    C --> C1["Documenting Progress"]
    C --> C2["Sharing Publicly"]
    C --> C3["Engaging with Community"]
    
    C1 --> D1["Blog Posts"]
    C1 --> D2["Social Media Updates"]
    C1 --> D3["GitHub Projects"]
    C1 --> D4["Video Content"]
    
    C2 --> E1["LinkedIn"]
    C2 --> E2["Twitter"]
    C2 --> E3["Medium/Dev.to"]
    C2 --> E4["Personal Website"]
    
    C3 --> F1["Receiving Feedback"]
    C3 --> F2["Answering Questions"]
    C3 --> F3["Collaborative Learning"]
    
    style A stroke-width:2px
    style C stroke-width:2px
```

While most people consume educational content privately without sharing their journey, ML Zoomcamp encourages participants to document and share their progress publicly. This approach involves:

1. **Documenting your work**: Writing about your learning experiences, challenges, and solutions
2. **Publishing publicly**: Sharing your documentation on platforms like social media, blogs, or GitHub
3. **Engaging with feedback**: Using public sharing to generate discussion and receive feedback

Sources: [learning-in-public.md:1-16]()

## How to Implement Learning in Public in ML Zoomcamp

The ML Zoomcamp provides specific opportunities to practice learning in public as part of the course structure.

```mermaid
sequenceDiagram
    participant Student
    participant Assignment as "Assignment Submission Form"
    participant Community as "Community Platforms"
    participant Peers
    
    Student->>Student: Complete homework/project
    Student->>Student: Document process & learnings
    Student->>Community: Create public post (blog/social)
    Student->>Assignment: Submit assignment with public post link
    Community->>Peers: Post reaches wider audience
    Peers->>Student: Feedback & engagement
    Student->>Student: Refine understanding
```

When submitting homework or projects, participants have the opportunity to include links to their learning in public posts. These can be:

1. **Blog posts** describing your approach to solving the assignment
2. **Social media threads** sharing insights gained
3. **GitHub repositories** with well-documented code and explanations
4. **Video walkthroughs** of your solution process

The course provides a dedicated field in submission forms to include links to these public learning artifacts.

Sources: [learning-in-public.md:19-30]()

## Benefits of Learning in Public

Learning in public provides numerous benefits that extend beyond just completing the course:

| Benefit | Description |
|---------|-------------|
| Network Expansion | Connect with peers, instructors, and professionals in the field |
| Visibility | Build recognition in the data science community |
| Professional Opportunities | Increased chances of job offers, speaking invitations, and collaborations |
| Knowledge Reinforcement | Teaching others solidifies your own understanding |
| Portfolio Building | Create a body of work that demonstrates your skills to potential employers |
| Continuous Feedback | Receive insights and suggestions from the community |
| Accountability | Public commitment helps maintain consistency and motivation |

By documenting your learning journey publicly, you create opportunities for:

1. **Expanding your network**: Meeting new people and making professional connections
2. **Professional exposure**: Being invited to meetups, conferences, and podcasts
3. **Career advancement**: Landing job opportunities or client projects
4. **Knowledge deepening**: Solidifying your understanding by explaining concepts to others

Sources: [learning-in-public.md:9-14](), [README.md:123]()

## Community Guidelines for Effective Participation

To maintain a productive and supportive community environment, participants are encouraged to follow certain guidelines:

```mermaid
graph TD
    A["Community Participation Guidelines"] --> B["Question Guidelines"]
    A --> C["Response Etiquette"]
    A --> D["Sharing Work"]
    A --> E["Learning in Public"]
    
    B --> B1["Be specific about problems"]
    B --> B2["Share relevant code"]
    B --> B3["Explain what you've tried"]
    
    C --> C1["Be supportive and constructive"]
    C --> C2["Avoid dismissive language"]
    C --> C3["Provide context with answers"]
    
    D --> D1["Credit sources appropriately"]
    D --> D2["Document your process"]
    D --> D3["Highlight challenges and solutions"]
    
    E --> E1["Link to public posts in submissions"]
    E --> E2["Engage with others' work"]
    E --> E3["Be consistent in documentation"]
```

When participating in the community:

1. **For asking questions**:
   - Be specific about the problem you're facing
   - Share relevant code snippets or screenshots
   - Explain what you've already tried

2. **For sharing work**:
   - Document your process, including challenges faced
   - Highlight key insights and learning moments
   - Provide enough context for others to understand your work

3. **For learning in public**:
   - Be consistent in documenting your progress
   - Engage with others' public learning materials
   - Use the submission forms to link to your public posts

Sources: [README.md:117-123](), [learning-in-public.md:19-30]()

## Practical Implementation

The implementation of learning in public in the ML Zoomcamp follows a structured approach that integrates with the course's assignment submission process.

```mermaid
graph TD
    A["Learning in Public Implementation"] --> B["Assignment Completion"]
    A --> C["Documentation Creation"]
    A --> D["Public Sharing"]
    A --> E["Submission Process"]
    
    B --> B1["Complete homework assignment"]
    B --> B2["Work on midterm/capstone project"]
    
    C --> C1["Document approach"]
    C --> C2["Record challenges faced"]
    C --> C3["Explain solutions found"]
    C --> C4["Highlight key learnings"]
    
    D --> D1["Create blog post"]
    D --> D2["Share on social media"]
    D --> D3["Upload to GitHub"]
    D --> D4["Create video content"]
    
    E --> E1["Submit assignment"]
    E --> E2["Include learning in public links"]
    E --> E3["Engage with feedback"]
```

When submitting homework or projects, the course provides a specific section in the submission form to include links to your learning in public posts. This makes your public documentation officially part of your course participation.

The course officially recognizes and encourages this practice, providing specific examples and guidance on how to create effective learning in public content.

Sources: [learning-in-public.md:19-30]()

## Community Impact and Success Stories

The ML Zoomcamp community has demonstrated the positive impact of learning in public through numerous success stories:

1. **Portfolio Development**: Participants have built impressive portfolios by consistently documenting their learning journey
2. **Career Transitions**: Many have leveraged their public learning materials to transition into data science roles
3. **Community Recognition**: Active participants often become recognized contributors within the broader data science community
4. **Extended Learning**: The public nature of shared work allows participants to learn from each other's approaches and solutions

By actively participating in the community and embracing the learning in public approach, participants maximize both their learning outcomes and professional opportunities.

Sources: [README.md:114-123](), [learning-in-public.md:9-16]()

## Getting Started with Learning in Public

To start implementing learning in public in your ML Zoomcamp journey:

1. **Choose your platform**: Decide where you'll document your learning (blog, GitHub, social media)
2. **Create a consistent format**: Develop a template for your documentation
3. **Set a schedule**: Commit to regular documentation of your progress
4. **Connect with the community**: Share your learning in public links in the Slack channel
5. **Submit with assignments**: Include your learning in public links when submitting homework and projects

Remember that the quality of documentation matters more than the platform you choose. Focus on clearly explaining your process, challenges, and insights.

Sources: [learning-in-public.md:1-16](), [learning-in-public.md:19-30]()

---

# Page: Core ML Concepts

# Core ML Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-regression/README.md](02-regression/README.md)
- [03-classification/README.md](03-classification/README.md)
- [README.md](README.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



This document provides an overview of the fundamental machine learning concepts covered in the Machine Learning Zoomcamp. It focuses on the technical aspects of supervised learning algorithms, evaluation metrics, and model development methodologies used throughout the course. For information about the course structure and learning path, see [Machine Learning Zoomcamp Overview](#1).

## Supervised Learning Framework

The Machine Learning Zoomcamp focuses primarily on supervised learning - a paradigm where models learn from labeled data to make predictions. The course covers two main types of supervised learning problems:

1. **Regression**: Predicting continuous numerical values (e.g., car prices)
2. **Classification**: Predicting discrete categories (e.g., customer churn)

### ML Project Workflow

All machine learning projects in the course follow a consistent workflow:

```mermaid
flowchart TD
    A["Data Collection"] --> B["Data Preparation"]
    B --> C["Exploratory Data Analysis (EDA)"]
    C --> D["Feature Engineering"]
    D --> E["Model Development"]
    E --> F["Model Evaluation"]
    F --> G["Model Deployment"]
    
    E --> E1["Regression Models"]
    E --> E2["Classification Models"]
    E --> E3["Tree-based Models"]
    E --> E4["Deep Learning Models"]
    
    F --> F1["Regression Metrics (RMSE)"]
    F --> F2["Classification Metrics (Accuracy, Precision, Recall, AUC)"]
    
    G --> G1["Flask Web Services"]
    G --> G2["Docker Containers"]
    G --> G3["Cloud Deployment"]
```

Sources: [README.md:42-110]()

## Regression

Regression is taught through a car price prediction project, focusing on predicting continuous values based on vehicle attributes.

### Linear Regression Fundamentals

Linear regression establishes a linear relationship between input features and the target variable. The mathematical foundation is:

```
y = w₀ + w₁x₁ + w₂x₂ + ... + wₙxₙ
```

Where:
- `y` is the target variable (car price)
- `x₁, x₂, ..., xₙ` are features (car attributes)
- `w₀, w₁, w₂, ..., wₙ` are weights learned during training

```mermaid
graph LR
    A["Car Features Dataset"] --> B["Data Preparation"]
    B --> C["Feature Engineering"]
    C --> D["Linear Regression Model"]
    D --> E["Car Price Prediction"]
    
    C --> C1["Numerical Features"]
    C --> C2["Categorical Features (OHE)"]
    
    D --> D1["Normal Equation Training"]
    D --> D2["Regularization"]
    
    E --> E1["RMSE Evaluation"]
```

### Car Price Prediction Process

The regression module covers:

1. **Data Preparation**: Cleaning and structuring vehicle dataset
2. **Exploratory Data Analysis**: Understanding feature distributions and relationships
3. **Feature Engineering**: Transforming categorical variables and creating new features
4. **Model Training**: Using normal equation and regularization techniques
5. **Evaluation**: Measuring prediction accuracy with RMSE
6. **Validation Framework**: Ensuring model performs well on unseen data

Table: Regression Topics and Techniques

| Topic | Techniques | Application |
|-------|------------|-------------|
| Data Preparation | Handling Missing Values, Normalization | Preparing car features dataset |
| Linear Regression | Vector Form, Normal Equation | Predicting car prices |
| Feature Engineering | Creating new features, One-hot encoding | Transforming categorical variables (Make, Model) |
| Regularization | Ridge (L2), Lasso (L1) | Preventing overfitting |
| Model Evaluation | RMSE | Measuring prediction accuracy |

Sources: [02-regression/README.md:1-20]()

## Classification

Classification is introduced through a customer churn prediction project, focusing on binary classification to predict whether customers will leave a service.

### Logistic Regression Fundamentals

Logistic regression predicts probabilities using the sigmoid function applied to a linear combination of features:

```
P(y=1) = 1/(1+e^(-(w₀ + w₁x₁ + w₂x₂ + ... + wₙxₙ)))
```

Where probability > 0.5 typically indicates the positive class (e.g., customer will churn).

```mermaid
graph TD
    A["Churn Dataset"] --> B["Data Preparation"]
    B --> C["Feature Selection"]
    C --> D["Feature Importance Analysis"]
    D --> E["Logistic Regression Model"]
    E --> F["Churn Prediction"]
    
    D --> D1["Churn Rate Analysis"]
    D --> D2["Mutual Information"]
    D --> D3["Correlation Analysis"]
    
    C --> C1["One-Hot Encoding"]
    
    E --> E1["Model Interpretation"]
    E --> E2["Decision Threshold Tuning"]
    
    F --> F1["Model Performance Metrics"]
```

### Feature Importance Methods

The classification module covers several methods to determine which features best predict customer churn:

1. **Churn Rate Analysis**: Examining how churn varies across feature values
2. **Risk Ratio**: Comparing churn probability for different feature values
3. **Mutual Information**: Measuring dependency between features and target
4. **Correlation**: Analyzing linear relationships between features and churn

Table: Classification Topics and Techniques

| Topic | Techniques | Application |
|-------|------------|-------------|
| Data Preparation | Cleaning, Encoding | Preparing customer data |
| Feature Selection | Mutual Information, Risk Ratio | Identifying predictive features |
| One-Hot Encoding | Binary Feature Transformation | Converting categorical variables |
| Logistic Regression | Scikit-Learn Implementation | Predicting customer churn |
| Model Interpretation | Coefficient Analysis | Understanding feature impact |

Sources: [03-classification/README.md:1-17]()

## Evaluation Metrics

Proper evaluation metrics are essential for assessing model performance and making informed model selections.

### Regression Metrics

For car price prediction and other regression problems, the primary metric used is:

- **Root Mean Squared Error (RMSE)**: 
  ```
  RMSE = √(Σ(actual_price - predicted_price)²/n)
  ```
  
  Measures the square root of the average squared difference between predicted and actual car prices.

### Classification Metrics

For churn prediction and other classification problems, several metrics are used:

- **Accuracy**: Proportion of correctly classified customers
  ```
  Accuracy = (TP + TN) / (TP + TN + FP + FN)
  ```

- **Precision**: Proportion of predicted churners who actually churned
  ```
  Precision = TP / (TP + FP)
  ```

- **Recall**: Proportion of actual churners who were correctly identified
  ```
  Recall = TP / (TP + FN)
  ```

- **ROC Curve**: Plot of True Positive Rate vs. False Positive Rate at different thresholds
- **AUC**: Area Under the ROC Curve - aggregate performance measure

```mermaid
graph LR
    A["Model Predictions"] --> B["Confusion Matrix"]
    B --> C["Performance Metrics"]
    
    B --> B1["True Positives (TP)"]
    B --> B2["False Positives (FP)"]
    B --> B3["True Negatives (TN)"]
    B --> B4["False Negatives (FN)"]
    
    C --> C1["Accuracy"]
    C --> C2["Precision"]
    C --> C3["Recall"]
    C --> C4["ROC & AUC"]
    
    C1 --> D["Model Comparison"]
    C2 --> D
    C3 --> D
    C4 --> D
```

Sources: [README.md:74-77]()

## Decision Trees and Ensemble Learning

Decision trees and ensemble methods provide powerful alternatives to linear models, often capturing complex non-linear relationships in data.

### Decision Tree Structure

Decision trees recursively split data based on feature values to create homogeneous subsets.

```mermaid
graph TD
    A["Root Node: MSRP > $30,000?"] --> |Yes| B["Engine Size > 3.0L?"]
    A --> |No| C["Mileage < 50K?"]
    
    B --> |Yes| D["Predict: $35,000"]
    B --> |No| E["Predict: $28,000"]
    
    C --> |Yes| F["Predict: $22,000"]
    C --> |No| G["Predict: $15,000"]
```

### Ensemble Methods

Two primary ensemble approaches are covered:

1. **Random Forest**:
   - Creates multiple decision trees using random subsets of data and features
   - Each tree makes predictions independently
   - Final prediction is the majority vote (classification) or average (regression)

2. **Gradient Boosting**:
   - Builds trees sequentially
   - Each new tree focuses on correcting errors made by previous trees
   - Implementations include XGBoost and LightGBM

Table: Tree-Based Model Characteristics

| Model | Strengths | Weaknesses | Hyperparameters |
|-------|-----------|------------|----------------|
| Decision Tree | Interpretable, Handles non-linear patterns | Prone to overfitting | max_depth, min_samples_split |
| Random Forest | Robust, Reduces overfitting | Less interpretable | n_estimators, max_features |
| Gradient Boosting | High performance, Feature importance | Sensitive to noisy data | learning_rate, n_estimators |

Sources: [README.md:86-90]()

## Neural Networks and Deep Learning

Neural networks provide state-of-the-art performance for many complex ML tasks, especially involving unstructured data like images.

### Basic Neural Network Architecture

```mermaid
graph LR
    I1["Input Feature 1"] --> H11["Hidden Node 1,1"]
    I2["Input Feature 2"] --> H11
    I3["Input Feature 3"] --> H11
    
    I1 --> H12["Hidden Node 1,2"]
    I2 --> H12
    I3 --> H12
    
    H11 --> H21["Hidden Node 2,1"]
    H12 --> H21
    
    H11 --> H22["Hidden Node 2,2"]
    H12 --> H22
    
    H21 --> O1["Output"]
    H22 --> O1
```

### Deep Learning Concepts

The deep learning module covers:

1. **TensorFlow and Keras**: Industry-standard libraries for building neural networks
2. **Model Types**:
   - Feed-forward networks for tabular data
   - Convolutional networks for image data
3. **Transfer Learning**: Leveraging pre-trained models for new tasks
4. **Model Optimization**: Techniques to improve neural network performance

Table: Deep Learning Implementation

| Component | Description | Application |
|-----------|-------------|-------------|
| TensorFlow/Keras | Deep learning framework | Building and training neural networks |
| Convolutional Neural Networks | Architecture for image processing | Image classification tasks |
| Transfer Learning | Using pre-trained models | Leveraging existing models (VGG, ResNet) |
| Model Optimization | Regularization, Dropout | Preventing overfitting |

Sources: [README.md:92-97]()

## ML Integration Pipeline

The Machine Learning Zoomcamp teaches how to integrate these core ML concepts into complete data science pipelines:

```mermaid
flowchart LR
    A["Raw Data"] --> B["Data Preparation"]
    B --> C["Feature Engineering"]
    C --> D["Model Selection"]
    D --> E["Hyperparameter Tuning"]
    E --> F["Model Evaluation"]
    F --> G["Model Deployment"]
    
    D --> D1["Linear Models"]
    D --> D2["Tree-based Models"]
    D --> D3["Neural Networks"]
    
    G --> G1["Model Serving API"]
    G --> G2["Containerization"]
    G --> G3["Cloud Deployment"]
    
    subgraph "Core ML Concepts"
        D1
        D2
        D3
        F
    end
    
    subgraph "Deployment Concepts"
        G1
        G2
        G3
    end
```

Sources: [README.md:42-110]()

## Learning Approach

The Machine Learning Zoomcamp emphasizes:

1. **Hands-on Projects**: Learning by building real-world applications
2. **Practical Implementation**: Focusing on code over theory
3. **End-to-End Understanding**: From data preparation to deployment
4. **Learning in Public**: Sharing progress and building in public (see [Learning in Public](learning-in-public.md))

For detailed information about specific techniques and projects, see:
- [Regression and Classification](#2.1) for details on fundamental supervised learning techniques
- [Evaluation Metrics](#2.2) for methods to assess model performance
- [Decision Trees and Ensemble Learning](#2.3) for advanced modeling techniques
- [Deep Learning](#2.4) for neural network concepts and applications

Sources: [README.md:114-124](), [learning-in-public.md:1-34]()

---

# Page: Regression and Classification

# Regression and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02-regression/README.md](02-regression/README.md)
- [03-classification/README.md](03-classification/README.md)
- [cohorts/2023/02-regression/homework.md](cohorts/2023/02-regression/homework.md)
- [cohorts/2024/02-regression/homework.ipynb](cohorts/2024/02-regression/homework.ipynb)
- [cohorts/2024/02-regression/homework.md](cohorts/2024/02-regression/homework.md)

</details>



This page explains the regression and classification projects that form the foundation of the Machine Learning Zoomcamp course. These two types of supervised learning problems represent the fundamental building blocks for machine learning applications and are covered in detail in Chapters 2 and 3 of the course.

## Introduction to Supervised Learning

Supervised learning algorithms build mathematical models based on labeled training data to make predictions or decisions. The two main categories of supervised learning covered in this course are:

1. **Regression**: Predicting continuous numerical values
2. **Classification**: Predicting discrete categories or classes

```mermaid
flowchart TD
    A["Supervised Learning"] --> B["Regression"]
    A --> C["Classification"]
    
    B --> B1["Predicts continuous values"]
    B --> B2["Example: Car price prediction"]
    B --> B3["Metrics: RMSE, MAE, R²"]
    
    C --> C1["Predicts discrete categories"]
    C --> C2["Example: Customer churn prediction"]
    C --> C3["Metrics: Accuracy, Precision, Recall, F1"]
```

Sources: [02-regression/README.md](), [03-classification/README.md]()

## Regression Project: Car Price Prediction

The course introduces regression through a car price prediction project. Students learn how to build a model that predicts the price of a car based on its characteristics.

### Project Workflow

The car price prediction project follows a structured machine learning workflow:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Exploratory Data Analysis"]
    B --> C["Validation Framework"]
    C --> D["Linear Regression Model"]
    D --> E["Model Evaluation (RMSE)"]
    E --> F["Feature Engineering"]
    F --> G["Categorical Variables"]
    G --> H["Regularization"]
    H --> I["Model Tuning"]
    I --> J["Model Deployment"]
```

Sources: [02-regression/README.md]()

### Key Regression Concepts

The car price prediction project introduces several fundamental regression concepts:

1. **Data Preparation**: Cleaning and preparing the dataset for analysis
2. **Exploratory Data Analysis (EDA)**: Understanding the data through visualization and statistics
3. **Validation Framework**: Setting up train/validation/test splits
4. **Linear Regression**: 
   - Simple linear regression
   - Vector form representation
   - Normal equation for training
5. **Model Evaluation**: Root Mean Squared Error (RMSE)
6. **Feature Engineering**: Creating new features to improve model performance
7. **Categorical Variables**: Handling non-numeric data
8. **Regularization**: Preventing overfitting
9. **Model Tuning**: Optimizing model parameters

Sources: [02-regression/README.md:4-17]()

## Classification Project: Churn Prediction

After regression, the course introduces classification through a customer churn prediction project. Students learn how to build a model that predicts whether a customer will leave (churn) or stay with a service.

### Project Workflow

The churn prediction project follows a similar workflow to the regression project, but with classification-specific techniques:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Validation Framework"]
    B --> C["Exploratory Data Analysis"]
    C --> D["Feature Importance Analysis"]
    D --> E["One-hot Encoding"]
    E --> F["Logistic Regression Model"]
    F --> G["Model Interpretation"]
    G --> H["Model Deployment"]
    
    D --> D1["Churn Rate Analysis"]
    D --> D2["Risk Ratio"]
    D --> D3["Mutual Information"]
    D --> D4["Correlation Analysis"]
```

Sources: [03-classification/README.md:3-16]()

### Key Classification Concepts

The churn prediction project introduces several fundamental classification concepts:

1. **Data Preparation**: Cleaning and preparing the dataset for analysis
2. **Validation Framework**: Setting up train/validation/test splits
3. **Exploratory Data Analysis (EDA)**: Understanding the data through visualization and statistics
4. **Feature Importance Analysis**:
   - Churn rate and risk ratio
   - Mutual information
   - Correlation analysis
5. **One-hot Encoding**: Converting categorical variables into binary features
6. **Logistic Regression**: A classification algorithm based on the logistic function
7. **Model Interpretation**: Understanding what influences the model's predictions
8. **Model Deployment**: Using the model to make predictions on new data

Sources: [03-classification/README.md:3-16]()

## Relationship Between Regression and Classification

While regression and classification address different types of problems, they share many common elements and techniques:

```mermaid
flowchart TB
    subgraph "Common Elements"
        A1["Data Preparation"]
        A2["Exploratory Data Analysis"]
        A3["Validation Framework"]
        A4["Feature Engineering"]
        A5["Model Evaluation"]
        A6["Model Deployment"]
    end
    
    subgraph "Regression-Specific"
        B1["Linear Regression"]
        B2["RMSE Metric"]
        B3["Continuous Target Variable"]
    end
    
    subgraph "Classification-Specific"
        C1["Logistic Regression"]
        C2["Accuracy, Precision, Recall Metrics"]
        C3["Categorical Target Variable"]
        C4["Feature Importance Analysis"]
    end
    
    Common --> Regression-Specific
    Common --> Classification-Specific
```

### Key Differences

| Aspect | Regression | Classification |
|--------|------------|----------------|
| **Target Variable** | Continuous numerical values | Discrete categories or classes |
| **Example Project** | Car price prediction | Customer churn prediction |
| **Primary Algorithm** | Linear regression | Logistic regression |
| **Evaluation Metrics** | RMSE, MAE, R² | Accuracy, Precision, Recall, F1-score |
| **Output Interpretation** | Predicted value (e.g., $10,000) | Probability of class membership (e.g., 75% chance of churning) |

Sources: [02-regression/README.md](), [03-classification/README.md]()

## Course Implementation

Both the regression and classification projects are implemented through a series of structured steps:

1. **Project Introduction**: Overview of the problem and dataset
2. **Data Preparation**: Loading and cleaning the data
3. **Model Development**: Building and improving the model
4. **Model Evaluation**: Assessing model performance
5. **Model Deployment**: Using the model for predictions

The homework assignments reinforce these concepts by applying similar techniques to different datasets, such as laptop price prediction and housing price prediction.

```mermaid
graph TD
    A["ML Zoomcamp Course"] --> B["Core ML Skills"]
    B --> C["Regression (Chapter 2)"]
    B --> D["Classification (Chapter 3)"]
    B --> E["Evaluation (Chapter 4)"]
    
    C --> C1["Car Price Prediction Project"]
    C --> C2["Linear Regression Techniques"]
    C --> C3["Feature Engineering"]
    
    D --> D1["Churn Prediction Project"]
    D --> D2["Logistic Regression"]
    D --> D3["Feature Importance Analysis"]
    
    C1 --> F["Homework Applications"]
    D1 --> F
    
    F --> F1["Laptop Price Prediction"]
    F --> F2["Housing Price Prediction"]
    F --> F3["Credit Card Default Prediction"]
```

Sources: [cohorts/2024/02-regression/homework.md](), [cohorts/2023/02-regression/homework.md](), [03-classification/README.md]()

## Learning Path

Regression and classification form the foundation for more advanced machine learning concepts covered later in the course:

1. **Before**: Introduction to Machine Learning (Chapter 1)
2. **Current**: 
   - Regression (Chapter 2)
   - Classification (Chapter 3)
3. **After**:
   - Model Evaluation (Chapter 4)
   - Model Deployment (Chapter 5)
   - Decision Trees & Ensemble Learning (Chapter 6)
   - Deep Learning (Chapter 8)

Understanding regression and classification is essential before moving on to more complex topics and deployment strategies.

Sources: [02-regression/README.md](), [03-classification/README.md]()

## Practical Applications

The regression and classification projects in the course are designed to mirror real-world machine learning applications:

1. **Regression Applications**:
   - Price prediction (cars, houses, laptops)
   - Sales forecasting
   - Demand estimation
   - Resource utilization prediction

2. **Classification Applications**:
   - Customer churn prediction
   - Spam detection
   - Fraud detection
   - Medical diagnosis
   - Credit risk assessment

The skills learned through these projects can be directly applied to solving business problems across various domains.

Sources: [02-regression/README.md](), [03-classification/README.md](), [cohorts/2024/02-regression/homework.md]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/03-confusion-table.md](04-evaluation/03-confusion-table.md)
- [04-evaluation/04-precision-recall.md](04-evaluation/04-precision-recall.md)
- [04-evaluation/05-roc.md](04-evaluation/05-roc.md)
- [04-evaluation/images/TPR_FPR.png](04-evaluation/images/TPR_FPR.png)
- [04-evaluation/images/classification_metrics.png](04-evaluation/images/classification_metrics.png)
- [04-evaluation/images/confusion_matrix.png](04-evaluation/images/confusion_matrix.png)
- [05-deployment/README.md](05-deployment/README.md)
- [08-deep-learning/README.md](08-deep-learning/README.md)
- [08-deep-learning/homework.md](08-deep-learning/homework.md)
- [08-deep-learning/install.md](08-deep-learning/install.md)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/04-evaluation/homework.ipynb](cohorts/2024/04-evaluation/homework.ipynb)
- [cohorts/2024/04-evaluation/homework.md](cohorts/2024/04-evaluation/homework.md)
- [cohorts/2024/06-trees/homework.ipynb](cohorts/2024/06-trees/homework.ipynb)
- [cohorts/2024/06-trees/homework.md](cohorts/2024/06-trees/homework.md)
- [cohorts/2024/08-deep-learning/homework.md](cohorts/2024/08-deep-learning/homework.md)

</details>



## Purpose and Scope

This page covers essential evaluation metrics used to assess the performance of machine learning models, particularly for binary classification problems. We'll explore metrics like confusion matrices, precision, recall, F1 score, and ROC AUC, along with cross-validation techniques. For regression metrics, please refer to the regression-specific sections of the course.

## Binary Classification Metrics

When working with binary classification problems (such as predicting customer churn), we need ways to evaluate how well our models are performing. Below are the key metrics used in the ML Zoomcamp course.

### Confusion Matrix

A confusion matrix summarizes a classification model's performance by categorizing predictions into four groups:

```mermaid
flowchart TD
    subgraph "Confusion Matrix Structure"
        CM["Confusion Table"] --> A["Actually Negative"]
        CM --> B["Actually Positive"]
        A --> C["Predicted Negative: True Negative (TN)"]
        A --> D["Predicted Positive: False Positive (FP)"]
        B --> E["Predicted Negative: False Negative (FN)"]
        B --> F["Predicted Positive: True Positive (TP)"]
    end
```

In the context of churn prediction (which we do in the course):
- **True Positive (TP)**: Customer was correctly predicted to churn
- **False Positive (FP)**: Customer was predicted to churn but didn't
- **True Negative (TN)**: Customer was correctly predicted not to churn
- **False Negative (FN)**: Customer was predicted not to churn but did

These components form the basis for calculating most other classification metrics.

Sources: [04-evaluation/03-confusion-table.md:9-21]()

### Accuracy

Accuracy measures the proportion of correct predictions out of all predictions:

```
Accuracy = (TP + TN) / (TP + TN + FP + FN)
```

While straightforward, accuracy can be misleading with imbalanced datasets. For example, if only 5% of customers churn, a model that always predicts "no churn" would achieve 95% accuracy without providing any real value.

Sources: [04-evaluation/03-confusion-table.md:49-50]()

### Precision and Recall

Precision and recall provide more nuanced evaluation, especially for imbalanced datasets:

**Precision**: The proportion of positive predictions that are actually correct.
```
Precision = TP / (TP + FP)
```

**Recall**: The proportion of actual positives that were correctly identified.
```
Recall = TP / (TP + FN)
```

```mermaid
flowchart TD
    subgraph "Precision and Recall Calculation"
        A["sklearn.metrics.precision_score()"] --> P["Precision = TP / (TP + FP)"]
        B["sklearn.metrics.recall_score()"] --> R["Recall = TP / (TP + FN)"]
        P --> C["From all predicted positives, how many were correct?"]
        R --> D["From all actual positives, how many did we find?"]
    end
```

In churn prediction:
- Precision answers: "Of all customers we predicted would churn, what percentage actually churned?"
- Recall answers: "Of all customers who actually churned, what percentage did we correctly identify?"

Sources: [04-evaluation/04-precision-recall.md:10-22]()

### Precision-Recall Trade-off

There's typically a trade-off between precision and recall based on the threshold used to convert probability scores to binary predictions:

- Lower threshold: Higher recall, lower precision
- Higher threshold: Higher precision, lower recall

The threshold can be optimized based on business requirements by evaluating precision and recall at different threshold values.

Sources: [cohorts/2024/04-evaluation/homework.md:88-100]()

### F1 Score

The F1 score is the harmonic mean of precision and recall:

```
F1 = 2 * (Precision * Recall) / (Precision + Recall)
```

F1 score provides a balance between precision and recall when you need a single metric to evaluate performance.

Sources: [cohorts/2024/04-evaluation/homework.md:103-113]()

### ROC Curves and AUC

ROC (Receiver Operating Characteristic) curves plot the True Positive Rate (TPR, same as Recall) against the False Positive Rate (FPR) across different thresholds:

```
TPR = TP / (TP + FN)
FPR = FP / (TN + FP)
```

```mermaid
flowchart TD
    subgraph "ROC Curve Analysis Workflow"
        A["sklearn.metrics.roc_curve()"] --> B["Generate TPR and FPR values at different thresholds"]
        B --> C["Plot TPR vs FPR"]
        C --> D["Calculate Area Under Curve (AUC)"]
        D --> E["sklearn.metrics.roc_auc_score()"]
        E --> F["AUC Value: 0.5 (Random) to 1.0 (Perfect)"]
    end
```

The Area Under the ROC Curve (AUC):
- Ranges from 0.5 (random guessing) to 1.0 (perfect classification)
- Is threshold-independent
- Measures the model's ability to rank positive examples higher than negative ones

ROC AUC is particularly useful for:
1. Comparing different models
2. Evaluating models regardless of threshold
3. Measuring feature importance

Sources: [04-evaluation/05-roc.md:14-32]()

## Cross-Validation

Cross-validation helps assess how models will generalize to independent data by partitioning the available data into training and validation sets multiple times.

### K-Fold Cross-Validation

In K-Fold Cross-Validation, the data is divided into k equal parts (folds). The model is trained and evaluated k times, each time using a different fold as the validation set.

```mermaid
flowchart TD
    subgraph "KFold Cross-Validation Implementation"
        A["sklearn.model_selection.KFold()"] --> B["KFold(n_splits=5, shuffle=True, random_state=1)"]
        B --> C["Split data into 5 folds"]
        C --> D["For each fold: Train and Evaluate"]
        D --> E["Calculate mean and std of metrics"]
        E --> F["Select model with best performance"]
    end
```

Cross-validation provides:
1. More reliable performance estimates
2. Insight into model stability via standard deviation of metrics
3. Better hyperparameter tuning

Sources: [cohorts/2024/04-evaluation/homework.md:124-143]()

## Implementation in Python

### Confusion Matrix

```python
from sklearn.metrics import confusion_matrix

y_true = [0, 1, 0, 1]  # Actual values (0 = negative, 1 = positive)
y_pred = [0, 0, 1, 1]  # Predicted values

# Calculate confusion matrix
conf_matrix = confusion_matrix(y_true, y_pred)
tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()

print(f"Confusion Matrix:\n{conf_matrix}")
print(f"True Negatives (TN): {tn}")
print(f"False Positives (FP): {fp}")
print(f"False Negatives (FN): {fn}")
print(f"True Positives (TP): {tp}")
```

### Precision, Recall, and F1 Score

```python
from sklearn.metrics import precision_score, recall_score, f1_score

# Calculate metrics
precision = precision_score(y_true, y_pred)
recall = recall_score(y_true, y_pred)
f1 = f1_score(y_true, y_pred)

print(f"Precision: {precision:.3f}")
print(f"Recall: {recall:.3f}")
print(f"F1 Score: {f1:.3f}")
```

### ROC Curve and AUC

```python
from sklearn.metrics import roc_curve, roc_auc_score
import numpy as np

# Probability predictions for positive class
y_scores = np.array([0.1, 0.7, 0.3, 0.9])

# Calculate ROC curve components
fpr, tpr, thresholds = roc_curve(y_true, y_scores)

# Calculate AUC
auc = roc_auc_score(y_true, y_scores)
print(f"AUC: {auc:.3f}")
```

Sources: [04-evaluation/05-roc.md:36-37]()

### K-Fold Cross-Validation

```python
from sklearn.model_selection import KFold
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import numpy as np

# Setup 5-fold cross-validation
kf = KFold(n_splits=5, shuffle=True, random_state=1)

# Prepare data
X = np.array([[1, 2], [3, 4], [5, 6], [7, 8]])
y = np.array([0, 0, 1, 1])

# Initialize model
model = LogisticRegression(solver='liblinear', C=1.0, max_iter=1000)

# Perform cross-validation
fold_scores = []
for train_idx, val_idx in kf.split(X):
    X_train, X_val = X[train_idx], X[val_idx]
    y_train, y_val = y[train_idx], y[val_idx]
    
    model.fit(X_train, y_train)
    y_val_pred = model.predict_proba(X_val)[:, 1]
    
    # Calculate and store score if possible
    if len(np.unique(y_val)) > 1:
        score = roc_auc_score(y_val, y_val_pred)
        fold_scores.append(score)

# Calculate statistics
mean_score = np.mean(fold_scores)
std_score = np.std(fold_scores)

print(f"Scores across folds: {fold_scores}")
print(f"Mean score: {mean_score:.3f}")
print(f"Standard deviation: {std_score:.3f}")
```

Sources: [cohorts/2024/04-evaluation/homework.md:128-136]()

## Practical Applications in ML Zoomcamp

### Feature Importance Using ROC AUC

We can assess feature importance by calculating the ROC AUC for individual numerical features:

```python
from sklearn.metrics import roc_auc_score

# For each numerical feature
for feature in numerical_features:
    auc = roc_auc_score(y_train, df_train[feature])
    
    # If AUC < 0.5, feature is negatively correlated, so invert it
    if auc < 0.5:
        auc = roc_auc_score(y_train, -df_train[feature])
        
    print(f"Feature: {feature}, AUC: {auc:.3f}")
```

Sources: [cohorts/2024/04-evaluation/homework.md:48-69]()

### Finding Optimal Threshold

To find the optimal threshold where precision and recall intersect:

```python
import numpy as np
from sklearn.metrics import precision_score, recall_score

thresholds = np.arange(0.0, 1.01, 0.01)
precision_scores = []
recall_scores = []

for threshold in thresholds:
    y_pred_binary = (y_pred_prob >= threshold).astype(int)
    precision_scores.append(precision_score(y_true, y_pred_binary))
    recall_scores.append(recall_score(y_true, y_pred_binary))

# Find where precision and recall are closest
closest_idx = np.argmin(np.abs(np.array(precision_scores) - np.array(recall_scores)))
optimal_threshold = thresholds[closest_idx]
print(f"Optimal threshold: {optimal_threshold:.3f}")
```

Sources: [cohorts/2024/04-evaluation/homework.md:95-100]()

### Hyperparameter Tuning with Cross-Validation

For hyperparameter tuning, we can use cross-validation to find optimal parameter values:

```python
from sklearn.model_selection import KFold
import numpy as np

# Parameters to test
c_values = [0.000001, 0.001, 1]
kf = KFold(n_splits=5, shuffle=True, random_state=1)

best_mean_score = -1
best_c = None
best_std = float('inf')

for c in c_values:
    fold_scores = []
    for train_idx, val_idx in kf.split(X):
        # Train and evaluate model with parameter C
        # ... (code for model training and evaluation)
        fold_scores.append(score)
    
    mean_score = np.mean(fold_scores)
    std_score = np.std(fold_scores)
    
    # Select best parameter (highest mean score with lowest std as tiebreaker)
    if mean_score > best_mean_score or (mean_score == best_mean_score and std_score < best_std):
        best_mean_score = mean_score
        best_std = std_score
        best_c = c

print(f"Best parameter C: {best_c}")
print(f"Mean score: {best_mean_score:.3f}, Std: {best_std:.3f}")
```

Sources: [cohorts/2024/04-evaluation/homework.md:145-160]()

## Summary

Evaluation metrics are essential tools for assessing model performance and guiding model selection. Key metrics for binary classification include:

| Metric | Formula | Use Case |
|--------|---------|----------|
| Accuracy | (TP + TN) / (TP + TN + FP + FN) | General performance, balanced datasets |
| Precision | TP / (TP + FP) | When false positives are costly |
| Recall | TP / (TP + FN) | When false negatives are costly |
| F1 Score | 2 * (P * R) / (P + R) | Balance between precision and recall |
| ROC AUC | Area under ROC curve | Threshold-independent evaluation |

Cross-validation helps ensure model robustness and provides more reliable performance estimates, especially when data is limited or when tuning hyperparameters.

By understanding and appropriately applying these metrics, we can develop more effective machine learning models and make better-informed decisions about model selection and deployment.

Sources: [04-evaluation/03-confusion-table.md](), [04-evaluation/04-precision-recall.md](), [04-evaluation/05-roc.md](), [cohorts/2024/04-evaluation/homework.md]()

---

# Page: Decision Trees and Ensemble Learning

# Decision Trees and Ensemble Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [08-deep-learning/homework.md](08-deep-learning/homework.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/04-evaluation/homework.ipynb](cohorts/2024/04-evaluation/homework.ipynb)
- [cohorts/2024/04-evaluation/homework.md](cohorts/2024/04-evaluation/homework.md)
- [cohorts/2024/06-trees/homework.ipynb](cohorts/2024/06-trees/homework.ipynb)
- [cohorts/2024/06-trees/homework.md](cohorts/2024/06-trees/homework.md)
- [cohorts/2024/08-deep-learning/homework.md](cohorts/2024/08-deep-learning/homework.md)

</details>



This page covers the core concepts, implementation, and practical applications of decision trees and ensemble learning methods as taught in the Machine Learning Zoomcamp. Decision trees are versatile machine learning models that can be used for both classification and regression tasks, while ensemble methods like Random Forests and Gradient Boosting combine multiple trees to improve performance and reduce overfitting.

For evaluation metrics used to assess these models, see [Evaluation Metrics](#2.2).
For deep learning approaches, see [Deep Learning](#2.4).

## Overview of Tree-Based Methods

Tree-based methods are among the most widely used machine learning algorithms due to their interpretability, flexibility, and effectiveness across a wide range of problems. This section introduces the foundational concepts before diving into specific implementations.

```mermaid
flowchart TB
    A["Tree-Based Methods"] --> B["Decision Trees"]
    A --> C["Ensemble Methods"]
    
    B --> B1["Classification Trees"]
    B --> B2["Regression Trees"]
    
    C --> C1["Bagging (Random Forests)"]
    C --> C2["Boosting (XGBoost, etc.)"]
    
    B1 --> D1["Gini Impurity"]
    B1 --> D2["Entropy"]
    
    B2 --> E1["Mean Squared Error"]
    B2 --> E2["Mean Absolute Error"]
    
    C1 --> F1["Bootstrap Aggregating"]
    C1 --> F2["Feature Randomization"]
    
    C2 --> G1["Sequential Learning"]
    C2 --> G2["Loss Optimization"]
```

Sources: [cohorts/2023/06-trees/homework.md](), [cohorts/2024/06-trees/homework.md]()

## Decision Trees

Decision trees are hierarchical structures that make predictions by following a series of decisions based on feature values. They split the data recursively based on the feature that provides the best separation according to some criterion (like Gini impurity or entropy for classification, or mean squared error for regression).

### How Decision Trees Work

```mermaid
flowchart TD
    A["Root Node"] --> |"feature_1 <= threshold_1"| B["Internal Node"]
    A --> |"feature_1 > threshold_1"| C["Leaf Node: Prediction 1"]
    
    B --> |"feature_2 <= threshold_2"| D["Leaf Node: Prediction 2"]
    B --> |"feature_2 > threshold_2"| E["Leaf Node: Prediction 3"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [cohorts/2024/06-trees/homework.ipynb:721-726]()

### Implementation with Scikit-Learn

Decision trees are implemented in scikit-learn through the `DecisionTreeRegressor` and `DecisionTreeClassifier` classes. The key parameter is `max_depth`, which controls the maximum depth of the tree.

```mermaid
sequenceDiagram
    participant User
    participant DT as "DecisionTreeRegressor"
    participant Data
    
    User->>Data: Prepare features and target
    User->>DT: Create model with max_depth=N
    User->>DT: fit(X_train, y_train)
    DT->>Data: Find optimal splits
    DT-->>User: Trained model
    User->>DT: predict(X_test)
    DT-->>User: Predictions
```

Example implementation from homework:

```python
from sklearn.tree import DecisionTreeRegressor
dt = DecisionTreeRegressor(max_depth=1)
dt.fit(X_train, y_train)
```

Sources: [cohorts/2024/06-trees/homework.ipynb:287-296](), [cohorts/2024/06-trees/homework.ipynb:723-724]()

### Feature Importance

Decision trees calculate feature importance based on how much each feature contributes to reducing impurity across all splits in the tree. This information is stored in the `feature_importances_` attribute.

```mermaid
flowchart LR
    A["DecisionTree.feature_importances_"] --> B["Array of importance values"]
    B --> C1["feature_1: 0.XX"]
    B --> C2["feature_2: 0.YY"]
    B --> C3["feature_3: 0.ZZ"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
```

Sources: [cohorts/2023/06-trees/homework.md:110-136](), [cohorts/2024/06-trees/homework.md:108-136]()

## Random Forests

Random Forests are an ensemble learning method that builds multiple decision trees and combines their outputs to improve prediction accuracy and reduce overfitting.

### Key Concepts of Random Forests

1. **Bootstrap Aggregating (Bagging)**: Each tree is trained on a random subset of the data
2. **Feature Randomization**: Each tree considers only a subset of features at each split
3. **Majority Voting/Averaging**: Combines predictions from all trees

```mermaid
flowchart TB
    A["Random Forest"] --> B1["Decision Tree 1"]
    A --> B2["Decision Tree 2"]
    A --> B3["..."]
    A --> B4["Decision Tree n"]
    
    B1 --> C["Final Prediction"]
    B2 --> C
    B3 --> C
    B4 --> C
    
    subgraph "Each tree sees different data and features"
        B1
        B2
        B3
        B4
    end
    
    style A fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style B4 fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [cohorts/2023/06-trees/homework.md:55-68](), [cohorts/2024/06-trees/homework.md:55-68]()

### Implementation with Scikit-Learn

Random Forests are implemented using `RandomForestRegressor` and `RandomForestClassifier` classes in scikit-learn. Key parameters include:

- `n_estimators`: Number of trees in the forest
- `max_depth`: Maximum depth of the trees
- `random_state`: Controls randomness for reproducibility
- `n_jobs`: Number of parallel jobs for training

Example implementation from homework:

```python
from sklearn.ensemble import RandomForestRegressor
rf = RandomForestRegressor(n_estimators=10, random_state=1, n_jobs=-1)
rf.fit(X_train, y_train)
```

Sources: [cohorts/2024/06-trees/homework.ipynb:799-814]()

### Parameter Tuning in Random Forests

The course explores parameter tuning for Random Forests, with particular focus on:

1. Finding the optimal number of trees (`n_estimators`)
2. Determining the best maximum depth (`max_depth`)

| Parameter | Range to Explore | Effect |
|-----------|-----------------|--------|
| `n_estimators` | 10 to 200 | More trees generally improve performance until a plateau |
| `max_depth` | 10, 15, 20, 25 | Controls complexity; deeper trees can overfit |

Sources: [cohorts/2023/06-trees/homework.md:72-106](), [cohorts/2024/06-trees/homework.md:72-106]()

## Gradient Boosting with XGBoost

Gradient Boosting builds trees sequentially, with each new tree correcting errors made by the previous ones. XGBoost (eXtreme Gradient Boosting) is a popular and efficient implementation of gradient boosting.

### How Gradient Boosting Works

```mermaid
flowchart LR
    A["Initial Prediction"] --> B["Tree 1"]
    B --> |"Residuals 1"| C["Tree 2"]
    C --> |"Residuals 2"| D["Tree 3"]
    D --> |"..."| E["Tree n"]
    
    A --> F["Final Prediction"]
    B --> F
    C --> F
    D --> F
    E --> F
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

Sources: [cohorts/2023/06-trees/homework.md:138-167](), [cohorts/2024/06-trees/homework.md:138-167]()

### Implementation with XGBoost

XGBoost is implemented as a separate library that needs to be installed. Key components of the XGBoost workflow include:

1. Creating DMatrix objects for training and validation data
2. Setting up parameters
3. Training the model for a specified number of rounds
4. Using a watchlist to monitor training progress

```python
import xgboost as xgb

# Create DMatrix
dtrain = xgb.DMatrix(X_train, label=y_train)
dval = xgb.DMatrix(X_val, label=y_val)

# Set parameters
xgb_params = {
    'eta': 0.3, 
    'max_depth': 6,
    'min_child_weight': 1,
    'objective': 'reg:squarederror',
    'nthread': 8,
    'seed': 1,
    'verbosity': 1,
}

# Create watchlist
watchlist = [(dtrain, 'train'), (dval, 'val')]

# Train model
model = xgb.train(xgb_params, dtrain, num_boost_round=100, evals=watchlist)
```

Sources: [cohorts/2023/06-trees/homework.md:138-167](), [cohorts/2024/06-trees/homework.md:138-167]()

### Key XGBoost Parameters

XGBoost has many parameters for tuning. The course focuses on:

| Parameter | Description |
|-----------|-------------|
| `eta` (learning rate) | Controls the contribution of each tree to the final outcome |
| `max_depth` | Maximum depth of the trees |
| `min_child_weight` | Minimum sum of instance weight needed in a child |
| `objective` | The loss function to be minimized |
| `nthread` | Number of threads for parallel processing |
| `seed` | Random seed for reproducibility |

Sources: [cohorts/2023/06-trees/homework.md:147-159](), [cohorts/2024/06-trees/homework.md:147-159]()

## Practical Applications

The course provides hands-on experience with tree-based methods through homework assignments that involve:

1. Building decision tree regressors to predict numerical values (like house prices or exam scores)
2. Extracting and interpreting feature importance from decision trees and random forests
3. Tuning Random Forest models to find optimal parameters
4. Implementing XGBoost and experimenting with different learning rates

### Model Evaluation

The main evaluation metric used for regression models is Root Mean Squared Error (RMSE):

```mermaid
graph TD
    A["Predictions"] --> C
    B["Actual Values"] --> C
    C["Calculate Differences"] --> D["Square Differences"]
    D --> E["Calculate Mean"]
    E --> F["Take Square Root"]
    F --> G["RMSE"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Code example from homework:

```python
from sklearn.metrics import root_mean_squared_error
rmse = root_mean_squared_error(y_val, y_pred)
```

Sources: [cohorts/2024/06-trees/homework.ipynb:803-805](), [cohorts/2023/06-trees/homework.md:63-68]()

### Feature Importance Analysis

The course emphasizes understanding which features most influence model predictions using:

1. Default feature importance from tree-based models
2. Analysis of how feature importance varies between different models
3. Using feature importance to gain insights about the data

```mermaid
flowchart TD
    A["Train Tree-Based Model"] --> B["Access feature_importances_"]
    B --> C["Sort Features by Importance"]
    C --> D["Visualize Top Features"]
    D --> E["Make Data-Driven Decisions"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [cohorts/2023/06-trees/homework.md:110-136](), [cohorts/2024/06-trees/homework.md:108-136]()

## Comparison of Tree-Based Methods

| Method | Strengths | Limitations | Best Use Cases |
|--------|-----------|------------|----------------|
| Decision Trees | Interpretable, handles non-linear relationships, no scaling needed | Prone to overfitting, high variance | When interpretability is key |
| Random Forests | Reduced overfitting, good performance, handles many features | Less interpretable than a single tree, computationally intensive | General-purpose ML, when stability is important |
| XGBoost | Often best performance, handles imbalanced data well | Many parameters to tune, can overfit, black-box | Competitions, when performance is critical |

Sources: [cohorts/2023/06-trees/homework.md](), [cohorts/2024/06-trees/homework.md]()

## Integration with ML Workflow

Tree-based models fit into the broader machine learning workflow covered in the course:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Feature Engineering"]
    B --> C["Model Selection"]
    C --> D["Parameter Tuning"]
    D --> E["Model Evaluation"]
    E --> F["Deployment"]
    
    C --> C1["Linear Models"]
    C --> C2["Tree-Based Models"]
    C --> C3["Deep Learning"]
    
    C2 --> C2A["Decision Trees"]
    C2 --> C2B["Random Forests"]
    C2 --> C2C["XGBoost"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
    style C2A fill:white,stroke:black
    style C2B fill:white,stroke:black
    style C2C fill:white,stroke:black
```

Sources: [cohorts/2023/README.md:53-59]()

## Homework Applications

The course reinforces theoretical knowledge with practical homework assignments that typically include:

1. Building decision trees with controlled depth to understand feature importance
2. Implementing random forests with various parameters
3. Finding the optimal number of trees and maximum depth
4. Training XGBoost models with different learning rates
5. Comparing model performance across different approaches

Sources: [cohorts/2023/06-trees/homework.md](), [cohorts/2024/06-trees/homework.md]()

## Conclusion

Decision trees and ensemble methods form a critical part of the machine learning toolbox. While individual decision trees provide interpretability, ensemble methods like Random Forests and XGBoost often deliver superior performance by combining multiple trees. The Machine Learning Zoomcamp provides both theoretical understanding and practical implementation skills for these important algorithms.

For further exploration in machine learning, proceed to [Deep Learning](#2.4) which covers neural networks and more advanced modeling techniques.

---

# Page: Deep Learning

# Deep Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/03-confusion-table.md](04-evaluation/03-confusion-table.md)
- [04-evaluation/04-precision-recall.md](04-evaluation/04-precision-recall.md)
- [04-evaluation/05-roc.md](04-evaluation/05-roc.md)
- [04-evaluation/images/TPR_FPR.png](04-evaluation/images/TPR_FPR.png)
- [04-evaluation/images/classification_metrics.png](04-evaluation/images/classification_metrics.png)
- [04-evaluation/images/confusion_matrix.png](04-evaluation/images/confusion_matrix.png)
- [05-deployment/README.md](05-deployment/README.md)
- [08-deep-learning/README.md](08-deep-learning/README.md)
- [08-deep-learning/homework.md](08-deep-learning/homework.md)
- [08-deep-learning/install.md](08-deep-learning/install.md)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/04-evaluation/homework.ipynb](cohorts/2024/04-evaluation/homework.ipynb)
- [cohorts/2024/04-evaluation/homework.md](cohorts/2024/04-evaluation/homework.md)
- [cohorts/2024/06-trees/homework.ipynb](cohorts/2024/06-trees/homework.ipynb)
- [cohorts/2024/06-trees/homework.md](cohorts/2024/06-trees/homework.md)
- [cohorts/2024/08-deep-learning/homework.md](cohorts/2024/08-deep-learning/homework.md)

</details>



This page provides an overview of the Deep Learning module in the Machine Learning Zoomcamp course. Deep Learning is a subset of machine learning that uses neural networks with multiple layers (deep neural networks) to model complex patterns in data. In this module, we focus on image classification tasks using Convolutional Neural Networks (CNNs) and TensorFlow/Keras as the primary implementation framework.

For details about deployment of deep learning models, see [Model Deployment](#3). For the full Deep Learning module contents including all code examples and assignments, refer to the [Deep Learning module course materials](../08-deep-learning/).

## Neural Network Fundamentals

Deep learning models are built upon artificial neural networks, which are computing systems inspired by the biological neural networks in animal brains. The basic unit of a neural network is the neuron, which receives inputs, applies weights and biases, and then passes the result through an activation function.

```mermaid
graph LR
    subgraph "Neural Network Architecture"
        I["Input Layer"] --> H1["Hidden Layer 1"]
        H1 --> H2["Hidden Layer 2"]
        H2 --> O["Output Layer"]
    end

    subgraph "Neuron Structure"
        X1["Input X1"] --> N["Neuron"]
        X2["Input X2"] --> N
        X3["Input X3"] --> N
        N --> A["Activation Function"]
        A --> O1["Output"]
    end
```

Sources: [08-deep-learning/README.md:1-15](), [cohorts/2024/08-deep-learning/homework.md:1-68]()

## Deep Learning Workflow

The deep learning workflow in this course follows a structured approach, progressing from simple to more complex models:

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Simple CNN Model"]
    B --> C["Model Evaluation"]
    C --> D["Model Improvement"]
    D --> E["Hyperparameter Tuning"]
    E --> F["Regularization"]
    F --> G["Data Augmentation"]
    G --> H["Transfer Learning"]
    H --> I["Model Deployment"]
    
    subgraph "Data Preparation"
        A1["Data Loading"] --> A2["Data Preprocessing"]
        A2 --> A3["Train/Test Split"]
        A3 --> A4["Data Generators"]
    end
    
    subgraph "Model Improvement Techniques"
        D1["Adding Layers"] --> D2["Adjusting Learning Rate"]
        D2 --> D3["Checkpointing"]
    end
```

Sources: [08-deep-learning/README.md:1-16](), [cohorts/2024/08-deep-learning/homework.md:27-151]()

## TensorFlow and Keras

The course utilizes TensorFlow and its high-level API Keras for implementing deep learning models. TensorFlow is an open-source platform for machine learning, while Keras provides a more user-friendly interface for building and training neural networks.

### Core Components

| Component | Description | Example in Code |
|-----------|-------------|----------------|
| Model | Defines the architecture of the neural network | `Sequential()` or functional API |
| Layers | Building blocks of neural networks | `Conv2D`, `Dense`, `MaxPooling2D`, `Flatten` |
| Optimizers | Algorithms for updating model weights | `SGD`, `Adam` |
| Loss Functions | Measure model performance | `binary_crossentropy`, `categorical_crossentropy` |
| Callbacks | Functions called during training | `ModelCheckpoint`, `EarlyStopping` |

### TensorFlow/Keras Code Structure

```mermaid
graph TD
    A["import tensorflow as tf"] --> B["from tensorflow import keras"]
    B --> C["from keras.models import Sequential"]
    B --> D["from keras.layers import Dense, Conv2D, MaxPooling2D, Flatten"]
    
    E["model = Sequential()"] --> F["model.add(Conv2D(...))"]
    F --> G["model.add(MaxPooling2D(...))"]
    G --> H["model.add(Flatten())"]
    H --> I["model.add(Dense(...))"]
    
    I --> J["model.compile(optimizer=..., loss=..., metrics=...)"]
    J --> K["model.fit(training_data, epochs=..., validation_data=...)"]
    K --> L["model.evaluate(test_data)"]
    L --> M["model.predict(new_data)"]
```

Sources: [08-deep-learning/README.md:3-4](), [cohorts/2024/08-deep-learning/homework.md:51-69]()

## Convolutional Neural Networks (CNNs)

Convolutional Neural Networks are specialized neural networks designed for processing structured grid data such as images. They use convolutional layers to automatically learn spatial hierarchies of features.

### CNN Architecture

```mermaid
graph LR
    subgraph "CNN Architecture for Image Classification"
        I["Input Image"] --> C1["Conv2D Layer"]
        C1 --> M1["MaxPooling2D"]
        M1 --> C2["Conv2D Layer"]
        C2 --> M2["MaxPooling2D"]
        M2 --> F["Flatten Layer"]
        F --> D1["Dense Layer"]
        D1 --> O["Output Layer"]
    end
```

### Key CNN Components

| Component | Purpose | Parameters |
|-----------|---------|------------|
| Conv2D | Extract features using filters | filters, kernel_size, activation |
| MaxPooling2D | Downsample feature maps | pool_size |
| Flatten | Convert 2D feature maps to 1D vector | - |
| Dense | Fully connected layer for classification | units, activation |

### Example CNN Architecture

Based on the homework assignment, here's an example CNN architecture used in the course:

```
Input Shape: (200, 200, 3)
Conv2D: 32 filters, (3, 3) kernel, ReLU activation
MaxPooling2D: (2, 2) pool size
Flatten
Dense: 64 neurons, ReLU activation
Dense: 1 neuron, sigmoid activation (for binary classification)
```

Sources: [08-deep-learning/README.md:4-11](), [cohorts/2024/08-deep-learning/homework.md:51-69]()

## Transfer Learning

Transfer learning is a technique where a pre-trained model developed for one task is reused as the starting point for a model on a different task. This approach can significantly reduce training time and improve performance, especially when working with limited data.

### Transfer Learning Workflow

```mermaid
flowchart TD
    A["Load Pre-trained Model"] --> B["Freeze Base Model Layers"]
    B --> C["Add New Classification Layers"]
    C --> D["Train Only New Layers"]
    D --> E["Fine-tune Some Base Layers"]
    
    subgraph "Pre-trained Models"
        PM1["VGG16"]
        PM2["ResNet50"]
        PM3["Xception"]
        PM4["MobileNet"]
    end
```

Sources: [08-deep-learning/README.md:5-8](), [08-deep-learning/README.md:12-13]()

## Model Improvement Techniques

### Learning Rate Adjustment

The learning rate is a crucial hyperparameter that controls how much to adjust the model weights in response to the estimated error. A proper learning rate can significantly impact model performance.

```mermaid
graph TD
    A["Too High Learning Rate"] --> B["Divergence"]
    C["Too Low Learning Rate"] --> D["Slow Convergence"]
    E["Optimal Learning Rate"] --> F["Fast Convergence"]
    
    G["Learning Rate Strategies"] --> H["Fixed Learning Rate"]
    G --> I["Learning Rate Schedules"]
    G --> J["Adaptive Learning Rates"]
```

### Regularization and Dropout

Regularization techniques help prevent overfitting by adding constraints to the model.

| Technique | Description | Implementation |
|-----------|-------------|----------------|
| Dropout | Randomly deactivates neurons during training | `Dropout(rate=0.5)` |
| L1/L2 Regularization | Adds a penalty to the loss function | `kernel_regularizer=l2(0.01)` |
| Early Stopping | Stops training when validation metrics stop improving | `EarlyStopping(patience=10)` |

### Data Augmentation

Data augmentation artificially expands the training dataset by creating modified versions of existing data, which helps improve model generalization.

```mermaid
graph TD
    A["Original Image"] --> B["Rotation"]
    A --> C["Width/Height Shift"]
    A --> D["Horizontal Flip"]
    A --> E["Zoom"]
    A --> F["Brightness Adjustment"]
    
    G["ImageDataGenerator"] --> H["rotation_range=50"]
    G --> I["width_shift_range=0.1"]
    G --> J["height_shift_range=0.1"]
    G --> K["zoom_range=0.1"]
    G --> L["horizontal_flip=True"]
```

Sources: [08-deep-learning/README.md:6-10](), [cohorts/2024/08-deep-learning/homework.md:139-151]()

## Checkpointing

Checkpointing is the process of saving model parameters during training, allowing you to restore the model to a specific state. This is particularly useful for long training sessions and implementing early stopping.

```mermaid
graph TD
    A["Training Start"] --> B["Epoch 1"]
    B --> C["Epoch 2"]
    C --> D["..."]
    D --> E["Epoch n"]
    
    B --> F["Save Checkpoint"]
    C --> G["Save Checkpoint"]
    E --> H["Save Checkpoint"]
    
    F --> I["Best Model Checkpoint"]
    G --> I
    H --> I
```

Sources: [08-deep-learning/README.md:7]()

## Model Evaluation

Models are evaluated using various metrics depending on the task:

| Task Type | Common Metrics | Implementation |
|-----------|----------------|----------------|
| Binary Classification | Accuracy, Precision, Recall, F1, AUC | `metrics=['accuracy']` |
| Multi-class Classification | Categorical Accuracy, Confusion Matrix | `metrics=['categorical_accuracy']` |
| Regression | MSE, RMSE, MAE | `metrics=['mse']` |

### Training History Monitoring

Monitoring training and validation metrics is essential for understanding model performance:

```mermaid
graph TD
    A["model.fit()"] --> B["History Object"]
    B --> C["Training Accuracy"]
    B --> D["Validation Accuracy"]
    B --> E["Training Loss"]
    B --> F["Validation Loss"]
    
    G["history.history['accuracy']"] --> H["Plot Training Metrics"]
    G --> I["Identify Overfitting"]
    G --> J["Determine Early Stopping"]
```

Sources: [cohorts/2024/04-evaluation/homework.md:1-144](), [cohorts/2024/08-deep-learning/homework.md:120-174]()

## Model Deployment

After training a deep learning model, it can be deployed in various ways:

1. Save and load the entire model with `model.save()` and `load_model()`
2. Save and load only the weights with `model.save_weights()` and `model.load_weights()`
3. Convert to TensorFlow Lite for mobile deployment
4. Export as a TensorFlow SavedModel for TensorFlow Serving

For detailed information on deployment options, see [Model Deployment](#3).

Sources: [08-deep-learning/README.md:12](), [05-deployment/README.md:1-16]()

## Environment Setup

### GPU Requirements

Deep learning models, especially when training on large datasets, benefit significantly from GPU acceleration. The course recommends:

1. Using [Saturn Cloud](https://bit.ly/saturn-mlzoomcamp) for cloud-based GPU access
2. Setting up a local environment with CUDA and cuDNN for GPU support if available

### TensorFlow Installation

For reproducibility, the course recommends:
- Installing TensorFlow version 2.17.1
- Setting random seeds for reproducible results:

```python
import numpy as np
import tensorflow as tf

SEED = 42
np.random.seed(SEED)
tf.random.set_seed(SEED)
```

Sources: [08-deep-learning/README.md:1-40](), [08-deep-learning/install.md:1-20](), [cohorts/2024/08-deep-learning/homework.md:26-48]()

## Module Structure

The Deep Learning module is structured as follows:

```mermaid
graph TD
    A["8. Neural Networks and Deep Learning"] --> B["8.1 Fashion Classification"]
    A --> C["8.2 TensorFlow and Keras"]
    A --> D["8.3 Pre-trained CNNs"]
    A --> E["8.4 Convolutional Neural Networks"]
    A --> F["8.5 Transfer Learning"]
    A --> G["8.6 Learning Rate Adjustment"]
    A --> H["8.7 Checkpointing"]
    A --> I["8.8 Adding More Layers"]
    A --> J["8.9 Regularization and Dropout"]
    A --> K["8.10 Data Augmentation"]
    A --> L["8.11 Training Larger Models"]
    A --> M["8.12 Using the Model"]
    A --> N["8.13 Summary"]
    A --> O["8.14 Explore More"]
    A --> P["8.15 Homework"]
```

Sources: [08-deep-learning/README.md:1-17]()

The Deep Learning module builds upon the core machine learning concepts covered earlier in the course and prepares students for more advanced topics like model deployment in the subsequent modules.

---

# Page: Model Deployment

# Model Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cohorts/2024/05-deployment/homework.md](cohorts/2024/05-deployment/homework.md)
- [cohorts/2024/05-deployment/homework/dv.bin](cohorts/2024/05-deployment/homework/dv.bin)
- [cohorts/2024/05-deployment/homework/model1.bin](cohorts/2024/05-deployment/homework/model1.bin)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



Model deployment is the critical phase in the machine learning lifecycle where trained models are made available for use in production environments. This document covers the various deployment methods taught in the Machine Learning Zoomcamp, including web services, containerization, and cloud deployments. We'll explore the technical aspects of each approach, focusing on practical implementation details.

For deep learning deployment techniques, see [Neural Networks & Deep Learning](#7).

## Overview of Model Deployment Methods

Model deployment involves taking a trained machine learning model and integrating it into a production system where it can receive inputs and return predictions. The Machine Learning Zoomcamp covers several deployment approaches, each with different trade-offs.

```mermaid
flowchart TD
    A["Model Deployment"] --> B["Flask Web Services"]
    A --> C["Docker Containers"]
    A --> D["Cloud Deployment"]
    A --> E["Serverless Functions"]
    A --> F["Kubernetes"]
    
    B --> B1["predict_flask.py"]
    B --> B2["gunicorn/waitress"]
    
    C --> C1["Dockerfile"]
    C --> C2["Docker image"]
    C --> C3["Container runtime"]
    
    D --> D1["AWS Elastic Beanstalk"]
    
    E --> E1["AWS Lambda"]
    E --> E2["Lambda handler"]
    E --> E3["API Gateway"]
    
    F --> F1["K8s deployment.yaml"]
    F --> F2["K8s service.yaml"]
    F --> F3["TensorFlow Serving"]
```

Sources: [README.md:80-84](), [cohorts/2024/05-deployment/homework.md:86-110]()

## Model Serialization

Before deploying a model, you need to save (serialize) it so it can be loaded in the production environment. The Zoomcamp primarily uses Python's pickle module for this purpose.

### Pickle for Model Persistence

Pickle provides a simple way to serialize and deserialize Python objects, including machine learning models:

```mermaid
sequenceDiagram
    participant T as "Training Script"
    participant M as "ML Model"
    participant S as "Storage (model.bin)"
    participant P as "Production App"
    
    T->>M: "Train model"
    M->>T: "Trained model object"
    T->>S: "pickle.dump(model, file)"
    P->>S: "pickle.load(file)"
    S->>P: "Loaded model object"
    P->>P: "model.predict()"
```

Sources: [cohorts/2024/05-deployment/homework.md:28-40]()

## Flask Web Services

Flask is a lightweight web framework that allows you to create REST APIs for serving your machine learning models.

### Basic Flask Application Structure

A typical Flask application for model deployment includes:

1. Loading the serialized model and vectorizer
2. Creating endpoints that receive input data
3. Preprocessing the input data
4. Making predictions
5. Returning the results as JSON

```mermaid
classDiagram
    class FlaskApp {
        +load_model()
        +load_vectorizer()
        +predict_endpoint()
    }
    
    class SerializedModel {
        +model.bin
        +predict_proba()
    }
    
    class DictVectorizer {
        +dv.bin
        +transform()
    }
    
    class Client {
        +send_request()
        +receive_response()
    }
    
    FlaskApp --> SerializedModel : loads
    FlaskApp --> DictVectorizer : loads
    Client --> FlaskApp : sends JSON
    FlaskApp --> Client : returns prediction
```

Sources: [cohorts/2024/05-deployment/homework.md:84-96]()

### Production Deployment with WSGI Servers

Flask's built-in server isn't suitable for production. Instead, you should use WSGI servers:

- **Gunicorn** for Linux/macOS: `gunicorn --bind=0.0.0.0:9696 predict:app`
- **Waitress** for Windows: `waitress-serve --listen=0.0.0.0:9696 predict:app`

Sources: [cohorts/2024/05-deployment/homework.md:88-89]()

## Environment Management with Pipenv

Pipenv helps manage dependencies and virtual environments, ensuring consistent environments across development and production.

```mermaid
flowchart TD
    A["Project Setup"] --> B["Initialize Pipenv"]
    B --> C["Install Dependencies"]
    C --> D["Generate Pipfile.lock"]
    D --> E["Install in Production"]
    
    B --> B1["pipenv --python 3.11"]
    C --> C1["pipenv install scikit-learn flask"]
    C --> C2["pipenv install gunicorn/waitress"]
    D --> D1["Hash-verified dependencies"]
    E --> E1["pipenv install --deploy"]
```

Sources: [cohorts/2024/05-deployment/homework.md:11-22]()

## Containerization with Docker

Docker provides a way to package applications with their dependencies, ensuring consistency across different environments.

### Basic Dockerfile Structure

```mermaid
flowchart TD
    A["Dockerfile"] --> B["Base Image"]
    A --> C["Working Directory"]
    A --> D["Copy Requirements"]
    A --> E["Install Dependencies"]
    A --> F["Copy Application Files"]
    A --> G["Expose Port"]
    A --> H["Run Command"]
    
    B --> B1["FROM python:3.11-slim"]
    C --> C1["WORKDIR /app"]
    D --> D1["COPY requirements.txt ./"]
    E --> E1["RUN pip install -r requirements.txt"]
    F --> F1["COPY model.bin dv.bin predict.py ./"]
    G --> G1["EXPOSE 9696"]
    H --> H1["CMD ['gunicorn', '--bind=0.0.0.0:9696', 'predict:app']"]
```

### Docker Build and Run Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker CLI"
    participant Image as "Docker Image"
    participant Container as "Running Container"
    participant Client as "API Client"
    
    Dev->>Docker: "docker build -t ml-model:v1 ."
    Docker->>Image: "Creates image"
    Dev->>Docker: "docker run -p 9696:9696 ml-model:v1"
    Docker->>Container: "Starts container"
    Client->>Container: "HTTP request to :9696/predict"
    Container->>Client: "JSON response with prediction"
```

Sources: [cohorts/2024/05-deployment/homework.md:107-118](), [cohorts/2024/05-deployment/homework.md:144-153]()

## Using Pre-built Images

For convenience and standardization, you can use pre-built images as a base for your deployment:

```mermaid
flowchart TD
    A["Base Image"] --> B["Custom Image"]
    B --> C["Running Container"]
    
    A --> A1["svizor/zoomcamp-model:3.11.5-slim"]
    B --> B1["Your Dockerfile"]
    B1 --> B2["FROM svizor/zoomcamp-model:3.11.5-slim"]
    B1 --> B3["ADD your custom code"]
    C --> C1["Model serving API"]
```

Sources: [cohorts/2024/05-deployment/homework.md:112-127]()

## Cloud Deployment

When deploying to cloud platforms, you have several options depending on your requirements for scalability, cost, and management overhead.

### AWS Elastic Beanstalk

Elastic Beanstalk provides a managed environment for web applications, handling infrastructure provisioning, scaling, and monitoring:

```mermaid
flowchart TD
    A["Local Development"] --> B["Package Application"]
    B --> C["Upload to Elastic Beanstalk"]
    C --> D["EB Creates Environment"]
    D --> E["Application Running"]
    
    B --> B1["ZIP file with code, requirements.txt"]
    C --> C1["AWS EB Console or CLI"]
    D --> D1["EC2 instances, load balancer"]
    E --> E1["Public endpoint for model API"]
```

## Serverless Deployment

Serverless deployment eliminates the need to manage servers, with code running in response to events.

### AWS Lambda for ML Models

```mermaid
flowchart TD
    A["Lambda Function"] --> B["Function Handler"]
    A --> C["Dependencies"]
    A --> D["Model Loading"]
    B --> E["API Gateway"]
    E --> F["Client Requests"]
    
    B --> B1["lambda_handler(event, context)"]
    C --> C1["Lambda Layers with scikit-learn"]
    D --> D1["Load from S3 or package with function"]
    E --> E1["REST API endpoints"]
    F --> F1["Prediction requests/responses"]
```

## Kubernetes and TensorFlow Serving

For large-scale deployments, Kubernetes provides container orchestration, while TensorFlow Serving is specialized for serving TensorFlow models.

```mermaid
flowchart TD
    A["Kubernetes Cluster"] --> B["Deployment"]
    A --> C["Service"]
    A --> D["Ingress"]
    B --> E["Pods"]
    E --> F["TensorFlow Serving Containers"]
    
    B --> B1["deployment.yaml"]
    C --> C1["service.yaml"]
    D --> D1["ingress.yaml"]
    E --> E1["Replica Set"]
    F --> F1["Model Server API"]
```

## Deployment Workflow Example

This diagram illustrates a complete workflow from model training to deployment:

```mermaid
flowchart LR
    A["Training Script"] --> B["Trained Model"]
    B --> C["Serialized Model (model.bin)"]
    C --> D["Flask Application"]
    D --> E["Docker Container"]
    E --> F["Deployment Target"]
    
    A --> A1["train.py"]
    B --> B1["model object"]
    C --> C1["pickle.dump()"]
    D --> D1["predict.py with Flask app"]
    E --> E1["Docker image"]
    F --> F2["Cloud VM"]
    F --> F3["Kubernetes"]
    F --> F4["Serverless"]
```

## Comparing Deployment Options

Each deployment method has its own advantages and trade-offs:

| Method | Complexity | Scalability | Management Overhead | Cost Efficiency | Use Case |
|--------|------------|-------------|---------------------|----------------|----------|
| Flask Web Service | Low | Low | High | Medium | Development, Small applications |
| Docker Container | Medium | Medium | Medium | Medium | Testing, Consistent environments |
| Elastic Beanstalk | Medium | Medium | Low | Low | Web applications with moderate traffic |
| AWS Lambda | Low | High | Very Low | High | Infrequent predictions, Stateless applications |
| Kubernetes | High | Very High | High | Medium | Large-scale deployments, Complex systems |

## Best Practices

When deploying machine learning models:

1. **Version your models** - Use clear versioning for both the model files and APIs
2. **Monitor performance** - Track prediction accuracy and system metrics
3. **Implement logging** - Log predictions and inputs for debugging and auditing
4. **Set up CI/CD pipelines** - Automate testing and deployment
5. **Consider A/B testing** - Compare model versions in production
6. **Plan for updates** - Design your system to allow for easy model updates

In the next sections, we'll explore each deployment method in greater detail. For Flask-specific deployment information, see [Flask Web Services](#3.1).

Sources: [README.md:80-84](), [cohorts/2024/05-deployment/homework.md:184-187]()

---

# Page: Flask Web Services

# Flask Web Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-kubernetes/homework.md](10-kubernetes/homework.md)
- [cohorts/2022/article.md](cohorts/2022/article.md)
- [cohorts/2023/article.md](cohorts/2023/article.md)
- [cohorts/2024/05-deployment/homework.md](cohorts/2024/05-deployment/homework.md)
- [cohorts/2024/05-deployment/homework/Dockerfile](cohorts/2024/05-deployment/homework/Dockerfile)
- [cohorts/2024/05-deployment/homework/Pipfile](cohorts/2024/05-deployment/homework/Pipfile)
- [cohorts/2024/05-deployment/homework/Pipfile.lock](cohorts/2024/05-deployment/homework/Pipfile.lock)
- [cohorts/2024/05-deployment/homework/dv.bin](cohorts/2024/05-deployment/homework/dv.bin)
- [cohorts/2024/05-deployment/homework/model1.bin](cohorts/2024/05-deployment/homework/model1.bin)
- [cohorts/2024/05-deployment/homework/q3_test.py](cohorts/2024/05-deployment/homework/q3_test.py)
- [cohorts/2024/05-deployment/homework/q4_predict.py](cohorts/2024/05-deployment/homework/q4_predict.py)
- [cohorts/2024/05-deployment/homework/q4_test.py](cohorts/2024/05-deployment/homework/q4_test.py)
- [cohorts/2024/05-deployment/homework/q6_predict.py](cohorts/2024/05-deployment/homework/q6_predict.py)
- [cohorts/2024/05-deployment/homework/q6_test.py](cohorts/2024/05-deployment/homework/q6_test.py)
- [cohorts/2024/10-kubernetes/homework.md](cohorts/2024/10-kubernetes/homework.md)

</details>



This document covers the implementation and deployment of machine learning models as web services using Flask within the Machine Learning Zoomcamp course. Flask web services represent the first step in the model deployment process, providing a foundation for more advanced deployment approaches. For subsequent deployment methods, see [Containerization with Docker](#3.2), [Serverless Deployment](#3.3), and [Kubernetes](#3.4).

## Architecture Overview

Flask web services allow machine learning models to be exposed as HTTP endpoints, enabling client applications to request predictions via API calls.

### Flask ML Service Architecture

```mermaid
graph LR
    Client["Client Application"] -->|"HTTP POST Request"| FlaskApp["Flask Web Service"]
    FlaskApp -->|"get_json()"| Request["Request Data"]
    Request -->|"transform()"| DV["DictVectorizer"]
    DV -->|"Feature Vector"| Model["ML Model"]
    Model -->|"predict_proba()"| Prediction["Prediction Result"]
    Prediction -->|"jsonify()"| Response["JSON Response"]
    Response -->|"HTTP Response"| Client
```

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py](), [cohorts/2024/05-deployment/homework/q6_predict.py]()

## Implementation Components

### Model Loading

The first step in creating a Flask-based prediction service is loading the pre-trained model and vectorizer using pickle:

```mermaid
graph TD
    LoadFunction["load() Function"] -->|"open file"| Pickle["pickle.load()"]
    Pickle -->|"returns"| Objects["Python Objects"]
    
    LoadModel["Application Code"] -->|"load('dv.bin')"| DictVect["DictVectorizer"]
    LoadModel -->|"load('model.bin')"| MLModel["ML Model"]
```

A typical implementation uses a helper function:

```python
def load(filename: str):
    with open(filename, 'rb') as f_in:
        return pickle.load(f_in)
```

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py:1-14](), [cohorts/2024/05-deployment/homework/q6_predict.py:1-14]()

### Flask Application Setup

The Flask application is initialized with a name that identifies the service:

```mermaid
graph TD
    AppCreate["Flask('has-subscribed')"] -->|"creates"| App["Flask Application"]
    App -->|"@app.route('/predict', methods=['POST'])"| Route["Prediction Endpoint"]
    Route -->|"defines"| Handler["predict() Function"]
```

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py:16-19](), [cohorts/2024/05-deployment/homework/q6_predict.py:16-19]()

### Prediction Endpoint

The prediction endpoint processes client requests through a series of steps:

```mermaid
graph TD
    Handler["predict() Function"] -->|"request.get_json()"| ClientData["Client Data"]
    ClientData -->|"dv.transform([client])"| Features["Feature Vector X"]
    Features -->|"model.predict_proba(X)[0, 1]"| Probability["Prediction Probability"]
    Probability -->|"y_pred >= 0.5"| Binary["Binary Decision"]
    Binary -->|"construct response"| Result["Result Dictionary"]
    Result -->|"jsonify(result)"| Response["JSON Response"]
```

The endpoint function handles the complete prediction workflow:

1. Extract client data from the JSON request
2. Transform the data using the DictVectorizer
3. Generate a prediction using the ML model
4. Format the result as a JSON response

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py:19-32](), [cohorts/2024/05-deployment/homework/q6_predict.py:19-32]()

## Running the Service

### Development Mode

For development and testing, the Flask application can be run directly:

```python
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=9696)
```

This starts a development server accessible on port 9696 from any network interface.

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py:35-36](), [cohorts/2024/05-deployment/homework/q6_predict.py:35-36]()

### Production Deployment

For production environments, Flask's built-in server is not suitable. Instead, a WSGI server is used:

```mermaid
graph TD
    Flask["Flask Application"] --> Development["Development Server"]
    Flask --> Production["Production Server"]
    Production --> Gunicorn["Gunicorn (Linux/Mac)"]
    Production --> Waitress["Waitress (Windows)"]
```

The Dockerfile in the repository shows how to configure Waitress for production:

```
ENTRYPOINT ["waitress-serve", "--listen=0.0.0.0:9696", "q6_predict:app"]
```

Sources: [cohorts/2024/05-deployment/homework/Dockerfile:9]()

## Testing the Service

Clients can test the Flask web service by sending HTTP POST requests with JSON data:

```mermaid
graph LR
    TestClient["Test Client"] -->|"Define URL"| Endpoint["http://localhost:9696/predict"]
    TestClient -->|"Define Data"| ClientData["Client JSON Object"]
    Endpoint --> Request["requests.post()"]
    ClientData --> Request
    Request -->|"JSON Response"| Result["Prediction Result"]
```

Example of a test client script:

```python
import requests

url = "http://localhost:9696/predict"
client = {"job": "management", "duration": 400, "poutcome": "success"}
response = requests.post(url, json=client).json()

print(response)
```

The response format is a JSON object containing the prediction probability and a binary decision:

```json
{
  "has_subscribed_probability": 0.757,
  "has_subscribed": true
}
```

Sources: [cohorts/2024/05-deployment/homework/q6_test.py](), [cohorts/2024/05-deployment/homework/q4_test.py]()

## Dependencies Management

The Flask web service requires several key dependencies:

| Dependency    | Purpose                      |
|---------------|------------------------------|
| Flask         | Web framework                |
| scikit-learn  | Machine learning library     |
| Waitress      | WSGI server (Windows)        |
| Gunicorn      | WSGI server (Linux/Mac)      |

These dependencies are managed using Pipenv:

```
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
scikit-learn = "==1.5.2"
flask = "*"
waitress = "*"

[requires]
python_version = "3.11"
```

Sources: [cohorts/2024/05-deployment/homework/Pipfile]()

## Integration with Deployment Pipeline

Flask web services form the foundation for the ML deployment pipeline in the course:

```mermaid
graph LR
    Flask["Flask Web Service"] -->|"containerize"| Docker["Docker Container"]
    Docker -->|"orchestrate"| Kubernetes["Kubernetes Deployment"]
    Flask -->|"serverless"| Lambda["AWS Lambda"]
```

Understanding Flask web services is essential before progressing to more advanced deployment methods covered in later sections of the course.

Sources: [cohorts/2024/05-deployment/homework.md](), [cohorts/2024/10-kubernetes/homework.md]()

## Production Architecture

When deployed in production, the Flask web service is typically run behind a WSGI server inside a Docker container:

```mermaid
graph TD
    Client["Client Application"] -->|"HTTP Request"| Container["Docker Container"]
    Container -->|"forwards to"| WSGI["WSGI Server (Waitress/Gunicorn)"]
    WSGI -->|"processes request"| Flask["Flask Application"]
    Flask -->|"makes prediction"| Model["ML Model"]
    Model -->|"returns prediction"| Flask
    Flask -->|"formats response"| WSGI
    WSGI -->|"sends response"| Container
    Container -->|"HTTP Response"| Client
```

Sources: [cohorts/2024/05-deployment/homework/Dockerfile]()

## Summary

Flask web services provide a straightforward approach to deploying machine learning models as HTTP endpoints. The implementation pattern demonstrated in the course includes:

1. Loading pre-trained models and vectorizers from pickle files
2. Creating a Flask application with a prediction endpoint
3. Processing client data and generating predictions
4. Returning results in a structured JSON format

This approach serves as the foundation for more advanced deployment methods covered in later sections of the course.

Sources: [cohorts/2024/05-deployment/homework/q4_predict.py](), [cohorts/2024/05-deployment/homework/q6_predict.py]()

---

# Page: Containerization with Docker

# Containerization with Docker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-kubernetes/homework.md](10-kubernetes/homework.md)
- [cohorts/2022/article.md](cohorts/2022/article.md)
- [cohorts/2023/article.md](cohorts/2023/article.md)
- [cohorts/2024/05-deployment/homework.md](cohorts/2024/05-deployment/homework.md)
- [cohorts/2024/05-deployment/homework/Dockerfile](cohorts/2024/05-deployment/homework/Dockerfile)
- [cohorts/2024/05-deployment/homework/Pipfile](cohorts/2024/05-deployment/homework/Pipfile)
- [cohorts/2024/05-deployment/homework/Pipfile.lock](cohorts/2024/05-deployment/homework/Pipfile.lock)
- [cohorts/2024/05-deployment/homework/dv.bin](cohorts/2024/05-deployment/homework/dv.bin)
- [cohorts/2024/05-deployment/homework/model1.bin](cohorts/2024/05-deployment/homework/model1.bin)
- [cohorts/2024/05-deployment/homework/q3_test.py](cohorts/2024/05-deployment/homework/q3_test.py)
- [cohorts/2024/05-deployment/homework/q4_predict.py](cohorts/2024/05-deployment/homework/q4_predict.py)
- [cohorts/2024/05-deployment/homework/q4_test.py](cohorts/2024/05-deployment/homework/q4_test.py)
- [cohorts/2024/05-deployment/homework/q6_predict.py](cohorts/2024/05-deployment/homework/q6_predict.py)
- [cohorts/2024/05-deployment/homework/q6_test.py](cohorts/2024/05-deployment/homework/q6_test.py)
- [cohorts/2024/10-kubernetes/homework.md](cohorts/2024/10-kubernetes/homework.md)

</details>



This page covers how to containerize machine learning models using Docker. Containerization is a critical step in the machine learning deployment workflow, enabling consistent and reproducible deployments across different environments. For information about deploying models as web services, see [Flask Web Services](#3.1), and for scaling containerized deployments with Kubernetes, see [Kubernetes and TensorFlow Serving](#3.4).

## Introduction to Docker for ML Deployment

Docker provides a way to package ML models with all their dependencies into standardized units called containers. This approach solves common deployment challenges in machine learning:

1. **Environment consistency**: Ensures the same environment for development and production
2. **Dependency isolation**: Prevents conflicts between different projects or system libraries
3. **Portability**: Enables running the same model across different platforms
4. **Reproducibility**: Makes deployment processes reproducible and version-controlled
5. **Scalability**: Simplifies horizontal scaling of ML services

### Docker vs. Traditional ML Deployment 

The following diagram illustrates the contrast between traditional deployment and containerized deployment:

```mermaid
flowchart LR
    subgraph "Traditional Deployment"
        A1["Model Training"] --> B1["Save Model (.bin)"]
        B1 --> C1["Install Dependencies on Server"]
        C1 --> D1["Configure Server Environment"]
        D1 --> E1["Run Service"]
    end
    
    subgraph "Docker Deployment"
        A2["Model Training"] --> B2["Save Model (.bin)"]
        B2 --> C2["Create Dockerfile"]
        C2 --> D2["Build Docker Image"]
        D2 --> E2["Run Container Anywhere"]
    end
```

Sources: [cohorts/2024/05-deployment/homework.md:106-125]()

## Docker Fundamentals for ML Projects

### Key Docker Components

Docker provides several key components that are important for ML deployment:

```mermaid
flowchart TD
    A["Dockerfile"] -->|Build| B["Docker Image"]
    B -->|Run| C["Docker Container"]
    
    subgraph "Components"
        A["Dockerfile"] --- A1["Text file with instructions"]
        A1 --- A2["Defines environment"]
        A1 --- A3["Specifies dependencies"]
        A1 --- A4["Copies model artifacts"]
        A1 --- A5["Sets entry commands"]
        
        B["Docker Image"] --- B1["Read-only template"]
        B1 --- B2["Layers of file system"]
        B1 --- B3["Tagged with version"]
        
        C["Docker Container"] --- C1["Running instance of image"]
        C1 --- C2["Has network port mappings"]
        C1 --- C3["Isolated environment"]
    end
```

Sources: [cohorts/2024/05-deployment/homework.md:117-124](), [cohorts/2024/05-deployment/homework/Dockerfile:1-9]()

### Basic Docker Commands for ML Deployment

Here are the essential Docker commands used in ML model deployment workflows:

| Command | Description | Example Usage in ML |
|---------|-------------|---------------------|
| `docker build` | Create an image from a Dockerfile | Building model serving image |
| `docker run` | Create and start a container | Running prediction service |
| `docker pull` | Download an image from registry | Getting base image with ML libraries |
| `docker push` | Upload image to registry | Sharing model image with team |
| `docker ps` | List running containers | Checking running ML services |
| `docker logs` | View container logs | Debugging prediction issues |
| `docker stop` | Stop a running container | Stopping ML service |
| `docker exec` | Run command in container | Testing model inside container |

Sources: [cohorts/2024/05-deployment/homework.md:131-132](), [cohorts/2024/10-kubernetes/homework.md:20-22]()

## Creating Docker Images for ML Models

### Anatomy of a Dockerfile for ML Projects

A typical Dockerfile for an ML project follows this structure:

```mermaid
graph TD
    A["FROM base_image"] --> B["Install Dependencies"]
    B --> C["Copy Model Files"]
    C --> D["Expose Ports"]
    D --> E["Specify Entry Command"]
    
    subgraph "Layers"
        A
        B
        C
        D
        E
    end
```

Let's examine the key components using the example Dockerfile from the course:

1. **Base Image**: Starts with a pre-built image that includes Python and sometimes ML libraries
2. **Dependencies**: Install required packages like Flask, scikit-learn, etc.
3. **Model Files**: Copy trained models and vectorizers into the container
4. **Ports**: Expose the ports that will serve the model API
5. **Entry Command**: Define the command to start the model serving process

Sources: [cohorts/2024/05-deployment/homework/Dockerfile:1-9](), [cohorts/2024/05-deployment/homework.md:117-124]()

### Example Dockerfile Structure

This is the structure of the Dockerfile used in the ML Zoomcamp homework:

```mermaid
graph TD
    A["FROM svizor/zoomcamp-model:3.11.5-slim"] --> B["RUN pip install pipenv"]
    B --> C["COPY Pipfile and Pipfile.lock"]
    C --> D["RUN pipenv install --system --deploy"]
    D --> E["COPY predict.py script"]
    E --> F["EXPOSE 9696"]
    F --> G["Setup ENTRYPOINT for waitress-serve"]
    
    style A fill:#f9f,stroke:#333,stroke-width:1px
    style B fill:#bbf,stroke:#333,stroke-width:1px
    style C fill:#bbf,stroke:#333,stroke-width:1px
    style D fill:#bbf,stroke:#333,stroke-width:1px
    style E fill:#bbf,stroke:#333,stroke-width:1px
    style F fill:#bbf,stroke:#333,stroke-width:1px
    style G fill:#bbf,stroke:#333,stroke-width:1px
```

Sources: [cohorts/2024/05-deployment/homework/Dockerfile:1-9]()

## Containerizing a Machine Learning Model

### Workflow for Model Containerization

The following diagram illustrates the end-to-end workflow for containerizing a machine learning model for deployment:

```mermaid
flowchart LR
    A["Train Model"] --> B["Export Model"]
    B --> C["Create Flask Service"]
    C --> D["Define Dependencies"]
    D --> E["Create Dockerfile"]
    E --> F["Build Docker Image"]
    F --> G["Run Container"]
    G --> H["Test Predictions"]
    
    subgraph "Model Artifacts"
        B
        B1["model.bin"]
        B2["dv.bin"]
        B ---> B1
        B ---> B2
    end
    
    subgraph "API Service"
        C
        C1["predict() function"]
        C2["Flask routes"]
        C ---> C1
        C ---> C2
    end
    
    subgraph "Containerization"
        E
        F
        G
    end
```

Sources: [cohorts/2024/05-deployment/homework.md:145-163](), [cohorts/2024/05-deployment/homework/q6_predict.py:1-37]()

### ML Model Service Architecture in Docker

This diagram shows the internal architecture of a containerized ML model service:

```mermaid
flowchart TB
    subgraph "Docker Container"
        direction TB
        
        WS["Waitress/Gunicorn Server"] --> FL["Flask App"]
        FL --> P["predict() endpoint"]
        
        subgraph "Model Components"
            direction LR
            DV["DictVectorizer"] --> M["LogisticRegression Model"]
        end
        
        P --> DV
        
        subgraph "Files"
            direction LR
            PY["predict.py"] -.-> FL
            M1["model.bin"] -.-> M
            DV1["dv.bin"] -.-> DV
        end
    end
    
    C["Client"] -- "HTTP POST Request" --> WS
    WS -- "JSON Response" --> C
```

Sources: [cohorts/2024/05-deployment/homework/q6_predict.py:1-37](), [cohorts/2024/05-deployment/homework/Dockerfile:1-9]()

## Implementation Example

### Model and Vectorizer Setup

The ML model service containerized with Docker relies on two key components:

1. **Dictionary Vectorizer (`dv.bin`)**: Transforms input features into the format expected by the model
2. **Machine Learning Model (`model.bin`)**: The trained model that makes predictions

These components are loaded in the prediction service code:

```python
# Loading model components
def load(filename: str):
    with open(filename, 'rb') as f_in:
        return pickle.load(f_in)

dv = load('dv.bin')
model = load('model.bin')
```

Sources: [cohorts/2024/05-deployment/homework/q6_predict.py:1-14]()

### Flask Web Service

The containerized service uses Flask to create a REST API that accepts prediction requests:

```python
@app.route('/predict', methods=['POST'])
def predict():
    client = request.get_json()

    X = dv.transform([client])
    y_pred = model.predict_proba(X)[0, 1]
    has_subscribed = y_pred >= 0.5

    result = {
        'has_subscribed_probability': float(y_pred),
        'has_subscribed': bool(has_subscribed)
    }

    return jsonify(result)
```

Sources: [cohorts/2024/05-deployment/homework/q6_predict.py:18-32]()

### Building and Running Docker Containers

To build the Docker image for an ML model:

```bash
docker build -t <image_name>:<tag> .
```

To run the containerized model service:

```bash
docker run -it --rm -p 9696:9696 <image_name>:<tag>
```

The `-p 9696:9696` flag maps the container port to the host, making the prediction service accessible.

Sources: [cohorts/2024/10-kubernetes/homework.md:20-22](), [cohorts/2024/10-kubernetes/homework.md:33-35]()

### Testing the Containerized Service

To verify the containerized service is working correctly, you can send a test request:

```python
import requests

url = "http://localhost:9696/predict"
client = {"job": "management", "duration": 400, "poutcome": "success"}
response = requests.post(url, json=client).json()

print(response)
```

This should return a prediction in the form of a JSON response.

Sources: [cohorts/2024/05-deployment/homework/q6_test.py:1-9]()

## Docker in the ML Deployment Ecosystem

Docker is part of a broader ML deployment ecosystem and serves as a foundation for more advanced deployment methods:

```mermaid
flowchart TD
    A["ML Model"] --> B["Flask Web Service"]
    B --> C["Docker Container"]
    
    C --> D["Local Deployment"]
    C --> E["Cloud Deployment"]
    C --> F["Orchestration"]
    
    E --> E1["AWS Elastic Beanstalk"]
    E --> E2["Google Cloud Run"]
    E --> E3["Azure Container Instances"]
    
    F --> F1["Kubernetes Deployment"]
    F --> F2["Docker Swarm"]
    
    subgraph "Model Serving Technologies"
        F1 --> G1["TensorFlow Serving"]
        F1 --> G2["KServe"]
    end
```

Sources: [cohorts/2024/10-kubernetes/homework.md:8-22]()

## Best Practices for Containerizing ML Models

### Efficiency and Security

- **Use lightweight base images**: Start with Python slim or Alpine images to reduce size
- **Multi-stage builds**: Use one stage to build dependencies and another for the runtime
- **Version pinning**: Specify exact versions of dependencies for reproducibility
- **Don't run as root**: Use non-root users inside containers for security
- **Remove unnecessary tools**: Don't include development tools in production images

### Model Serving Considerations

- **Health checks**: Include API endpoints to check model service health
- **Logging**: Configure appropriate logging for debugging
- **Environment variables**: Use environment variables for configuration
- **Model versioning**: Include model version information in the API response
- **Resource limits**: Set memory and CPU limits appropriate for your model

Sources: [cohorts/2024/05-deployment/homework.md:145-163](), [cohorts/2024/05-deployment/homework/Dockerfile:1-9]()

## Integration with Kubernetes

For larger-scale deployments, Docker containers can be orchestrated with Kubernetes:

```mermaid
flowchart LR
    A["Docker Image"] --> B["Kubernetes Pod"]
    B --> C["Kubernetes Deployment"]
    C --> D["Kubernetes Service"]
    D --> E["Load Balancer"]
    
    subgraph "Kubernetes Cluster"
        B
        C
        D
    end
```

For more details on Kubernetes deployment of ML models, see [Kubernetes and TensorFlow Serving](#3.4).

Sources: [cohorts/2024/10-kubernetes/homework.md:126-156]()

## Additional Resources

- Docker's official documentation: https://docs.docker.com/
- Docker Compose for multi-container applications
- Container registries like Docker Hub or AWS ECR for storing images
- CI/CD pipelines for automated builds and deployments of Docker images

---

# Page: Serverless Deployment

# Serverless Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [09-serverless/01-intro.md](09-serverless/01-intro.md)
- [09-serverless/03-tensorflow-lite.md](09-serverless/03-tensorflow-lite.md)
- [09-serverless/05-docker-image.md](09-serverless/05-docker-image.md)
- [09-serverless/updates.md](09-serverless/updates.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/09-serverless/homework.md](cohorts/2024/09-serverless/homework.md)

</details>



This document provides an in-depth explanation of serverless deployment for machine learning models. It focuses specifically on deploying deep learning models using AWS Lambda and TensorFlow Lite. This approach allows for cost-effective, scalable deployment of machine learning models without managing the underlying infrastructure.

For information about Flask web services, see [Flask Web Services](#3.1). For containerization with Docker, see [Containerization with Docker](#3.2). For Kubernetes deployment, see [Kubernetes and TensorFlow Serving](#3.4).

## Table of Contents

## Introduction to Serverless Computing

Serverless computing is a cloud computing execution model where the cloud provider dynamically manages the allocation and provisioning of servers. In serverless deployments for machine learning, we deploy our models to services like AWS Lambda, which handle scaling, availability, and infrastructure management automatically. You only pay for the actual compute time used by your model during inference.

In the context of machine learning zoomcamp, serverless deployment is particularly useful for deploying deep learning models that were built in session 8, allowing them to be accessible via API endpoints without maintaining a constantly running server.

Sources: [cohorts/2023/README.md:79-84](), [09-serverless/01-intro.md:1-7]()

## Serverless Deployment Architecture

```mermaid
flowchart TB
    subgraph "Client Application"
        U["User/Application"]
    end

    subgraph "AWS Cloud"
        API["API Gateway"]
        L["AWS Lambda Function"]
        
        subgraph "Lambda Container"
            C["Lambda Handler"]
            M["TensorFlow Lite Model"]
            P["Preprocessing Logic"]
        end
    end

    U -->|"HTTP Request\nwith Image"| API
    API -->|"Trigger"| L
    L --> C
    C -->|"Process Request"| P
    P -->|"Prepared Data"| M
    M -->|"Prediction"| C
    C -->|"Response"| API
    API -->|"HTTP Response\nwith Prediction"| U
```

The diagram above illustrates the flow of a serverless deep learning model deployment. The user sends an image to the API Gateway, which triggers the Lambda function. The function preprocesses the image, runs inference with the TensorFlow Lite model, and returns a prediction.

Sources: [09-serverless/01-intro.md:1-7]()

## Why TensorFlow Lite?

TensorFlow is a powerful but large framework (~1.7GB unpacked). This presents challenges for serverless deployments:

1. **Size constraints**: Historically, AWS Lambda had a 50MB package size limit (now increased with Docker support)
2. **Performance issues**: Larger packages lead to slower initialization times, higher storage costs, and increased RAM usage

TensorFlow Lite addresses these issues by providing a lightweight alternative specifically designed for inference tasks, excluding training functionality.

### Comparison: TensorFlow vs TensorFlow Lite

| Feature | TensorFlow | TensorFlow Lite |
|---------|------------|-----------------|
| Size | ~1.7GB | Significantly smaller |
| Functionality | Training & Inference | Inference only |
| Startup Time | Slower | Faster |
| Memory Usage | Higher | Lower |
| Cloud Deployment | Challenging | Optimized |

Sources: [09-serverless/03-tensorflow-lite.md:1-13]()

## Model Conversion Process

The conversion process from a Keras model to TensorFlow Lite involves these steps:

```mermaid
flowchart LR
    A["Keras Model (.h5)"] -->|"TFLite Converter"| B["TFLite Model (.tflite)"]
    B --> C["Size Reduction"]
    B --> D["Optimization"]
    B --> E["Deployment-Ready Format"]
```

The TensorFlow Lite conversion process optimizes the model for inference while significantly reducing its size, making it suitable for serverless deployment.

Sources: [09-serverless/03-tensorflow-lite.md:14-28]()

## Preparing Code for AWS Lambda

When preparing your TensorFlow Lite model for AWS Lambda, you need to structure your code to handle:

1. Loading the TensorFlow Lite model
2. Preprocessing input images
3. Running inference
4. Returning predictions

The Lambda handler function typically follows this pattern:

```python
def lambda_handler(event, context):
    # 1. Parse the input (usually base64 encoded image from API Gateway)
    # 2. Preprocess the image
    # 3. Load the TFLite model
    # 4. Run inference
    # 5. Return prediction
```

Sources: [cohorts/2024/09-serverless/homework.md:101-107]()

## Building a Docker Container for Lambda

AWS Lambda now supports deploying functions as Docker containers, which is particularly useful for ML models. The following diagram shows the components of a Lambda Docker container:

```mermaid
flowchart TB
    subgraph "Lambda Docker Container"
        B["Base Image (AWS Lambda Python)"]
        T["TFLite Runtime"]
        D["Dependencies (NumPy, Pillow, etc.)"]
        M["TFLite Model"]
        C["Lambda Handler Code"]
    end
    
    B --> T
    B --> D
    T --> M
    D --> C
    M --> C
```

### Docker Image Considerations

When building Docker images for Lambda:

1. Use the appropriate AWS Lambda base image (e.g., `public.ecr.aws/lambda/python:3.10`)
2. Include the TFLite runtime compatible with your Python version
3. Be mindful of Python version and dependency compatibility (e.g., TFLite 2.17 doesn't support Python 3.12)
4. Use the `CMD` directive to specify the Lambda handler, not `ENTRYPOINT` (the Lambda base image already has an entrypoint)

**Special Compatibility Note:** For 2024, you may need to use Python 3.10 with TFLite 2.14 to serve models created with TensorFlow 2.17, as newer TF Lite versions don't yet support Python 3.12.

Sources: [09-serverless/05-docker-image.md:1-39](), [09-serverless/updates.md:1-38]()

## Docker Image Preparation Workflow

```mermaid
flowchart TD
    A["Create Dockerfile"] --> B["Specify Base Image (Lambda Python)"]
    B --> C["Install Dependencies\n(NumPy, etc.)"]
    C --> D["Add TFLite Runtime"]
    D --> E["Copy TFLite Model"]
    E --> F["Copy Lambda Handler Code"]
    F --> G["Build Docker Image"]
    G --> H["Test Locally"]
    H --> I["Push to ECR/Docker Hub"]
```

The diagram above outlines the workflow for preparing a Docker image for Lambda deployment.

Sources: [09-serverless/05-docker-image.md:1-39](), [cohorts/2024/09-serverless/homework.md:110-186]()

## Deploying to AWS Lambda

Once your Docker image is ready, deploying to AWS Lambda involves:

1. Pushing your image to Amazon ECR (Elastic Container Registry)
2. Creating a Lambda function using the ECR image
3. Configuring memory and timeout settings (ML models often need more of both)
4. Testing the function
5. Creating an API Gateway trigger to expose the function via REST API

### Lambda Configuration Best Practices

| Setting | Recommendation | Reason |
|---------|---------------|--------|
| Memory | 1024MB-2048MB | ML models require more memory for loading and inference |
| Timeout | 30-60 seconds | Image processing and inference can take time |
| Concurrency | Based on expected traffic | Controls how many instances can run simultaneously |

Sources: [cohorts/2024/09-serverless/homework.md:177-186]()

## Code Example - Image Processing for TFLite

Here's a sample of how image processing is typically done for TFLite models:

```python
def download_image(url):
    with request.urlopen(url) as resp:
        buffer = resp.read()
    stream = BytesIO(buffer)
    img = Image.open(stream)
    return img

def prepare_image(img, target_size):
    if img.mode != 'RGB':
        img = img.convert('RGB')
    img = img.resize(target_size, Image.NEAREST)
    return img
```

Sources: [cohorts/2024/09-serverless/homework.md:38-61]()

## Practical Workflow Example

The complete workflow from model training to serverless deployment:

```mermaid
flowchart TB
    subgraph "Development Environment"
        A["Train Keras Model"]
        B["Convert to TFLite"]
        C["Create Lambda Handler Code"]
        D["Build Docker Image"]
        E["Test Locally"]
    end
    
    subgraph "AWS Cloud"
        F["Push Image to ECR"]
        G["Create Lambda Function"]
        H["Configure Memory & Timeout"]
        I["Setup API Gateway"]
        J["Deploy & Test"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [cohorts/2024/09-serverless/homework.md:177-198]()

## Best Practices and Considerations

### Performance Optimization

- Use the smallest possible model that meets your accuracy requirements
- Convert to TFLite with quantization to further reduce size
- Optimize preprocessing steps to minimize execution time
- Configure appropriate memory for your Lambda function

### Cold Starts

Cold starts occur when your Lambda function hasn't been invoked recently and needs to initialize. To mitigate:

- Keep your Docker image as small as possible
- Consider using provisioned concurrency for critical applications
- Optimize your code to load models efficiently

### Versioning and Updates

- Use ECR image tags or Lambda versions for proper versioning
- Implement a CI/CD pipeline for automated testing and deployment
- Consider A/B testing for model updates

Sources: [09-serverless/updates.md:1-38]()

## Conclusion

Serverless deployment offers a scalable, cost-effective approach to deploying machine learning models. By using TensorFlow Lite and AWS Lambda, you can deploy deep learning models without managing infrastructure, paying only for the compute time you use.

This approach is particularly suited for models that don't require constant usage but need to be available on demand. The combination of Docker, TensorFlow Lite, and AWS Lambda creates a powerful system for deploying machine learning models in production.

---

# Page: Kubernetes and TensorFlow Serving

# Kubernetes and TensorFlow Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-kubernetes/homework.md](10-kubernetes/homework.md)
- [cohorts/2022/article.md](cohorts/2022/article.md)
- [cohorts/2023/article.md](cohorts/2023/article.md)
- [cohorts/2024/01-intro/homework_1.ipynb](cohorts/2024/01-intro/homework_1.ipynb)
- [cohorts/2024/03-classification/homework_3.ipynb](cohorts/2024/03-classification/homework_3.ipynb)
- [cohorts/2024/05-deployment/homework/Dockerfile](cohorts/2024/05-deployment/homework/Dockerfile)
- [cohorts/2024/05-deployment/homework/Pipfile](cohorts/2024/05-deployment/homework/Pipfile)
- [cohorts/2024/05-deployment/homework/Pipfile.lock](cohorts/2024/05-deployment/homework/Pipfile.lock)
- [cohorts/2024/05-deployment/homework/q3_test.py](cohorts/2024/05-deployment/homework/q3_test.py)
- [cohorts/2024/05-deployment/homework/q4_predict.py](cohorts/2024/05-deployment/homework/q4_predict.py)
- [cohorts/2024/05-deployment/homework/q4_test.py](cohorts/2024/05-deployment/homework/q4_test.py)
- [cohorts/2024/05-deployment/homework/q6_predict.py](cohorts/2024/05-deployment/homework/q6_predict.py)
- [cohorts/2024/05-deployment/homework/q6_test.py](cohorts/2024/05-deployment/homework/q6_test.py)
- [cohorts/2024/08-deep-learning/homework_8.ipynb](cohorts/2024/08-deep-learning/homework_8.ipynb)
- [cohorts/2024/10-kubernetes/homework.md](cohorts/2024/10-kubernetes/homework.md)
- [cohorts/2024/10-kubernetes/homework/components.yaml](cohorts/2024/10-kubernetes/homework/components.yaml)
- [cohorts/2024/10-kubernetes/homework/deployment.yaml](cohorts/2024/10-kubernetes/homework/deployment.yaml)
- [cohorts/2024/10-kubernetes/homework/hpa.yaml](cohorts/2024/10-kubernetes/homework/hpa.yaml)
- [cohorts/2024/10-kubernetes/homework/service.yaml](cohorts/2024/10-kubernetes/homework/service.yaml)
- [cohorts/2024/10-kubernetes/homework/test.py](cohorts/2024/10-kubernetes/homework/test.py)
- [cohorts/2024/README.md](cohorts/2024/README.md)

</details>



This page covers the deployment of machine learning models using Kubernetes and TensorFlow Serving. It explains how to create scalable, resilient ML model deployments using container orchestration and specialized model serving technologies. For serverless deployment approaches, see [Serverless Deployment](#3.3).

## Overview

Kubernetes and TensorFlow Serving provide a production-grade solution for deploying machine learning models at scale. This approach offers several advantages over simpler deployment methods:

- **Scalability**: Automatically scale up or down based on traffic
- **High Availability**: Multiple replicas ensure continuous service
- **Resource Optimization**: Efficient allocation of computing resources
- **Isolation**: Container-based isolation for improved security
- **Orchestration**: Automated deployment, updates, and rollbacks

```mermaid
graph TD
    A["Client Application"] --> B["Kubernetes Service"]
    B --> C["Kubernetes Deployment"]
    C --> D1["Pod 1 (TensorFlow Serving)"]
    C --> D2["Pod 2 (TensorFlow Serving)"]
    C --> D3["Pod N (TensorFlow Serving)"]
    D1 --> E["Saved Model"]
    D2 --> E
    D3 --> E
    F["HorizontalPodAutoscaler"] -- "Scales" --> C
```

Sources: cohorts/2024/10-kubernetes/homework.md, cohorts/2024/10-kubernetes/homework/deployment.yaml, cohorts/2024/10-kubernetes/homework/service.yaml

## Kubernetes Core Concepts

Before diving into TensorFlow Serving, it's essential to understand the basic building blocks of Kubernetes that make ML model deployment possible.

### Key Components

| Component | Description | Role in ML Deployment |
|-----------|-------------|------------------------|
| Pod | Smallest deployable unit in Kubernetes | Contains the model serving container |
| Deployment | Manages a set of identical pods | Ensures the desired number of model servers are running |
| Service | Network abstraction for pods | Provides a stable endpoint to access the model |
| ConfigMap | Configuration data | Stores model server configurations |
| HorizontalPodAutoscaler | Automatic scaling | Adjusts number of pods based on demand |

### Deployment Configuration

A Kubernetes Deployment defines how a model should be deployed. Below is an example deployment configuration for a machine learning model:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: subscription
spec:
  selector:
    matchLabels:
      app: subscription
  replicas: 1
  template:
    metadata:
      labels:
        app: subscription
    spec:
      containers:
      - name: subscription
        image: zoomcamp-model:3.11.5-hw10
        resources:
          requests:
            memory: "64Mi"
            cpu: "100m"            
          limits:
            memory: "128Mi"
            cpu: "200m"
        ports:
        - containerPort: 9696
```

This deployment creates a single replica of a container running the `zoomcamp-model:3.11.5-hw10` image, with defined resource limits and exposing port 9696.

Sources: cohorts/2024/10-kubernetes/homework/deployment.yaml

### Service Configuration

A Kubernetes Service provides a stable endpoint to access the model:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: subscription
spec:
  type: LoadBalancer
  selector:
    app: subscription
  ports:
  - port: 80
    targetPort: 9696
```

This service exposes port 80 externally and routes traffic to port 9696 on the pods matching the `app: subscription` label.

Sources: cohorts/2024/10-kubernetes/homework/service.yaml

## TensorFlow Serving

TensorFlow Serving is a flexible, high-performance serving system for machine learning models, designed for production environments. It integrates well with Kubernetes to provide a robust deployment solution.

### Architecture

```mermaid
graph LR
    A["Client"] -- "REST/gRPC Request" --> B["TensorFlow Serving"]
    B -- "Load Model" --> C["SavedModel"]
    C -- "Return Model" --> B
    B -- "Make Prediction" --> D["Model Inference"]
    D -- "Return Prediction" --> B
    B -- "Response" --> A
```

TensorFlow Serving provides:

1. **Model Server**: A server that loads TensorFlow models and serves prediction requests
2. **Model Versioning**: Support for multiple model versions
3. **REST and gRPC APIs**: Interfaces for sending prediction requests
4. **Batching**: Efficient batch processing of requests
5. **Model Warmup**: Preloading models to reduce initial latency

### Model Serving vs Flask API

While Flask (covered in [Flask Web Services](#3.1)) can serve ML models, TensorFlow Serving offers significant advantages for production:

| Feature | Flask | TensorFlow Serving |
|---------|-------|-------------------|
| Performance | Moderate | High (optimized for inference) |
| Scaling | Manual | Automatic with Kubernetes |
| Model Versioning | Custom implementation required | Built-in |
| API Protocols | HTTP | REST and gRPC |
| Resource Utilization | Less efficient | Optimized |
| Batching | Manual | Automatic |

Sources: cohorts/2024/10-kubernetes/homework.md

## Deploying ML Models with Kubernetes

### Workflow Overview

```mermaid
flowchart TD
    A["1. Prepare ML Model"]
    B["2. Package in Docker Container"]
    C["3. Create Kubernetes Deployment"]
    D["4. Create Kubernetes Service"]
    E["5. Configure Autoscaling"]
    F["6. Monitor & Update"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

### 1. Building a Docker Image

The first step is to containerize your model. For the example in the homework, this is done with a Dockerfile that:

1. Uses a base image with model dependencies
2. Installs additional requirements
3. Copies the model and prediction service
4. Exposes the correct port
5. Sets the entrypoint to start the service

```
docker build -t zoomcamp-model:3.11.5-hw10 .
```

To verify the container works locally:

```
docker run -it --rm -p 9696:9696 zoomcamp-model:3.11.5-hw10
```

Sources: cohorts/2024/05-deployment/homework/Dockerfile, cohorts/2024/10-kubernetes/homework.md

### 2. Creating a Kubernetes Cluster

For local development, `kind` (Kubernetes in Docker) can be used to create a cluster:

```
kind create cluster
```

After creating a cluster, you can verify it's working with:

```
kubectl cluster-info
```

Sources: cohorts/2024/10-kubernetes/homework.md

### 3. Loading the Docker Image into Kubernetes

To make the Docker image available to Kubernetes:

```
kind load docker-image zoomcamp-model:3.11.5-hw10
```

Sources: cohorts/2024/10-kubernetes/homework.md

### 4. Creating the Deployment

Using the deployment YAML file:

```
kubectl apply -f deployment.yaml
```

Verify pods are running:

```
kubectl get pods
```

Sources: cohorts/2024/10-kubernetes/homework/deployment.yaml, cohorts/2024/10-kubernetes/homework.md

### 5. Creating the Service

Using the service YAML file:

```
kubectl apply -f service.yaml
```

Verify the service is running:

```
kubectl get services
```

Sources: cohorts/2024/10-kubernetes/homework/service.yaml, cohorts/2024/10-kubernetes/homework.md

### 6. Testing the Deployment

For local testing, port forwarding can be used to access the service:

```
kubectl port-forward service/subscription 9696:80
```

Then you can send requests to the model:

```python
import requests

url = "http://localhost:9696/predict"
client = {"job": "management", "duration": 400, "poutcome": "success"}
response = requests.post(url, json=client).json()

print(response)
```

The model should return a prediction in the format:

```
{'has_subscribed': True, 'has_subscribed_probability': 0.757}
```

Sources: cohorts/2024/10-kubernetes/homework/q6_test.py, cohorts/2024/10-kubernetes/homework.md

## Autoscaling with Horizontal Pod Autoscaler

Horizontal Pod Autoscaler (HPA) automatically adjusts the number of pod replicas based on observed metrics like CPU utilization. This ensures your model serving infrastructure can handle varying loads efficiently.

```mermaid
graph TB
    A["Horizontal Pod Autoscaler"] -- "Monitors" --> B["CPU/Memory Usage"]
    A -- "Scales" --> C["Deployment"]
    C -- "Controls" --> D1["Pod 1"]
    C -- "Controls" --> D2["Pod 2"]
    C -- "May Create" --> D3["Pod 3"]
    D1 -- "Reports Metrics" --> B
    D2 -- "Reports Metrics" --> B
    D3 -- "Reports Metrics" --> B
```

### Creating an Autoscaler

To create a Horizontal Pod Autoscaler:

```
kubectl autoscale deployment subscription --name subscription-hpa --cpu-percent=20 --min=1 --max=3
```

This creates an HPA that:
- Targets the `subscription` deployment
- Scales when CPU usage exceeds 20%
- Maintains between 1 and 3 pods

Alternatively, you can define an HPA using YAML:

```yaml
apiVersion: autoscaling/v1
kind: HorizontalPodAutoscaler
metadata:
  name: subscription-v1
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: subscription
  minReplicas: 1
  maxReplicas: 3
  targetCPUUtilizationPercentage: 20
```

Sources: cohorts/2024/10-kubernetes/homework/hpa.yaml, cohorts/2024/10-kubernetes/homework.md

### Monitoring the Autoscaler

You can monitor the HPA status with:

```
kubectl get hpa
```

This will show the current number of replicas and the target metrics:

```
NAME               REFERENCE                 TARGETS   MINPODS   MAXPODS   REPLICAS   AGE
subscription-hpa   Deployment/subscription   1%/20%    1         3         1          27s
```

Sources: cohorts/2024/10-kubernetes/homework.md

### Testing Autoscaling

To test autoscaling, you can generate load on the service:

```python
import requests
from time import sleep

url = "http://localhost:9696/predict"
client = {"job": "management", "duration": 400, "poutcome": "success"}

while True:
    sleep(0.1)
    response = requests.post(url, json=client).json()
    print(response)
```

This script continuously sends requests to the service, increasing CPU load. You can then observe the HPA scaling up the number of pods:

```
kubectl get hpa subscription-hpa --watch
```

Sources: cohorts/2024/10-kubernetes/homework/test.py, cohorts/2024/10-kubernetes/homework.md

## Metrics Server

The Metrics Server is a scalable, efficient source of container resource metrics that's required for Horizontal Pod Autoscaling to function. It collects metrics from kubelets and exposes them through the Kubernetes API.

If the HPA isn't functioning properly, you may need to install the Metrics Server:

```
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

This installs the necessary components for metric collection, including:
- ServiceAccount for metrics-server
- ClusterRole for permissions
- Deployment for the metrics-server itself
- Service for accessing the metrics-server

Sources: cohorts/2024/10-kubernetes/homework/components.yaml, cohorts/2024/10-kubernetes/homework.md

## Best Practices

When deploying ML models with Kubernetes and TensorFlow Serving, consider these best practices:

1. **Resource Requests and Limits**: Always specify resource requests and limits for pods
2. **Health Checks**: Implement readiness and liveness probes for your model server
3. **Model Versioning**: Use TensorFlow Serving's versioning capabilities for smooth upgrades
4. **Monitoring**: Set up monitoring for both Kubernetes infrastructure and model performance
5. **Security**: Secure your model endpoints with authentication and network policies
6. **Batch Processing**: Configure TensorFlow Serving for optimal batch processing
7. **Testing**: Test deployments thoroughly before promoting to production
8. **Logging**: Implement comprehensive logging for debugging

## Conclusion

Kubernetes and TensorFlow Serving provide a robust platform for deploying machine learning models at scale. This approach offers significant advantages in terms of scalability, reliability, and resource utilization compared to simpler deployment methods.

The combination allows for:
- Automated scaling based on demand
- High availability through multiple replicas
- Efficient resource utilization
- Streamlined model updates and rollbacks
- Comprehensive monitoring and management

By following the steps and best practices outlined in this document, you can create production-ready ML model deployments that can handle varying loads and provide consistent performance.

---

# Page: Cohort Structure

# Cohort Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/01-intro/homework_1.ipynb](cohorts/2024/01-intro/homework_1.ipynb)
- [cohorts/2024/03-classification/homework_3.ipynb](cohorts/2024/03-classification/homework_3.ipynb)
- [cohorts/2024/08-deep-learning/homework_8.ipynb](cohorts/2024/08-deep-learning/homework_8.ipynb)
- [cohorts/2024/10-kubernetes/homework/components.yaml](cohorts/2024/10-kubernetes/homework/components.yaml)
- [cohorts/2024/10-kubernetes/homework/deployment.yaml](cohorts/2024/10-kubernetes/homework/deployment.yaml)
- [cohorts/2024/10-kubernetes/homework/hpa.yaml](cohorts/2024/10-kubernetes/homework/hpa.yaml)
- [cohorts/2024/10-kubernetes/homework/service.yaml](cohorts/2024/10-kubernetes/homework/service.yaml)
- [cohorts/2024/10-kubernetes/homework/test.py](cohorts/2024/10-kubernetes/homework/test.py)
- [cohorts/2024/README.md](cohorts/2024/README.md)

</details>



This page explains the organization, management, and operational flow of cohorts in the Machine Learning Zoomcamp. Cohorts represent the annual instances of the course, with participants progressing through the curriculum together according to a shared timeline. This document details how cohorts are structured, what resources are available to participants, and how the learning activities are organized.

For information about the actual course content and syllabus, see [Course Structure and Syllabus](#1.1).

## Cohort Overview

Machine Learning Zoomcamp uses a cohort-based learning model, where participants join a specific year's cohort and progress through the course material together. Each cohort follows a set schedule with defined deadlines, creating a structured learning environment and building community among participants.

```mermaid
graph TD
    subgraph "Cohort Components"
        A["Yearly Cohort"]
        B["Course Calendar"]
        C["Deadline Schedule"]
        D["Management Platform"]
        E["Support Resources"]
        F["Leaderboard System"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    subgraph "Learning Activities"
        G["Weekly Homework"]
        H["Midterm Project"]
        I["Capstone Projects"]
        J["Optional Article"]
        K["Competition"]
    end
    
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
```

Sources: 
- [cohorts/2024/README.md:1-10]()
- [cohorts/2023/README.md:1-11]()

## Cohort Resources

Each cohort is equipped with a comprehensive set of resources to support participants throughout the course.

### Calendar and Deadlines

- **Course Calendar**: Synchronized Google Calendar with all live sessions, deadlines, and important dates
- **Deadline Calendar**: Spreadsheet tracking all assignment due dates

### Management and Community Resources

- **Course Management Platform**: Central hub for course materials, submissions, and tracking
- **FAQ Document**: Common questions and answers specific to the current cohort
- **Course Playlist**: YouTube collection of live sessions, recorded lessons, and solution walkthroughs
- **Leaderboard**: Recognition system for participants showing exceptional performance

```mermaid
flowchart TD
    subgraph "Cohort Infrastructure"
        A["Course Management Platform"]
        B["Google Calendar<br>for Sessions"]
        C["Deadline Spreadsheet"]
        D["FAQ Document"]
        E["YouTube Playlist"]
        F["Leaderboard System"]
    end

    subgraph "Participant Journey"
        P["Participant"]
        M1["Access<br>Materials"]
        M2["Attend<br>Sessions"]
        M3["Complete<br>Assignments"]
        M4["Submit<br>Work"]
        M5["Receive<br>Feedback"]
    end

    P --> M1
    P --> M2
    P --> M3
    P --> M4
    M4 --> M5
    
    A --> |"Hosts"| M1
    A --> |"Manages"| M4
    A --> |"Provides"| M5
    B --> |"Schedules"| M2
    C --> |"Informs"| M3
    E --> |"Supports"| M1
    D --> |"Assists"| P
    F --> |"Motivates"| P
```

Sources:
- [cohorts/2024/README.md:3-9]()
- [cohorts/2023/README.md:3-11]()

## Learning Activities and Submissions

Each cohort follows a structured progression of learning activities, with defined submission and evaluation processes.

### Weekly Homework

Homework assignments are provided for each module of the course, with specific requirements and evaluation criteria.

- **Distribution**: Published in the cohort's GitHub repository
- **Submission**: Via Google Forms
- **Evaluation**: Automatic scoring based on submitted answers
- **Solutions**: Published after the deadline

### Projects

Projects form a critical component of the cohort experience, with two main project milestones.

#### Midterm Project

- **Timing**: After Module 6 (Decision Trees and Ensemble Learning)
- **Requirements**: Apply learned concepts to a complete machine learning solution
- **Submission**: Via dedicated Google Form including GitHub repository link
- **Evaluation**: Peer-reviewed by other cohort participants

#### Capstone Projects

- **Capstone 1**: After Module 10 (Kubernetes and TensorFlow Serving)
- **Capstone 2**: At the end of the course
- **Evaluation**: Using published criteria and peer review

### Optional Article

Participants can write and publish an article about a course-related topic, which is evaluated and may be featured.

### Competition

A Kaggle competition is organized for each cohort, allowing participants to apply their skills in a competitive environment.

```mermaid
sequenceDiagram
    participant P as "Participant"
    participant G as "GitHub Repository"
    participant F as "Submission Form"
    participant E as "Evaluation System"
    participant PR as "Peer Reviewers"
    participant L as "Leaderboard"
    
    Note over P,L: Weekly Homework Flow
    P ->> G: Access homework assignment
    P ->> P: Complete homework
    P ->> F: Submit answers via form
    F ->> E: Automated evaluation
    E ->> P: Feedback/score
    E ->> L: Update leaderboard
    
    Note over P,L: Project Flow
    P ->> G: Access project requirements
    P ->> P: Develop project
    P ->> F: Submit project (GitHub link)
    F ->> PR: Assign for peer review
    PR ->> E: Submit evaluations
    E ->> P: Consolidated feedback
    E ->> L: Update leaderboard
```

Sources:
- [cohorts/2023/projects.md:11-36]()
- [cohorts/2024/README.md:11-95]()
- [cohorts/2023/README.md:13-117]()

## Evaluation and Peer Review System

The cohort model incorporates a robust evaluation system, particularly for projects which undergo peer review.

### Homework Evaluation

- **Format**: Multiple-choice or short-answer questions
- **Scoring**: Automated based on correct responses
- **Feedback**: Solution notebooks or explanations

### Project Peer Review

- **Assignment**: Each project is reviewed by multiple peers
- **Criteria**: Published evaluation rubric
- **Submission**: Via dedicated evaluation form
- **Feedback**: Consolidated and shared with the participant

### Leaderboard

The leaderboard system recognizes participant achievement across various aspects of the course:

- **Homework completion** and scores
- **Project quality** and implementation
- **Participation** in optional activities
- **"Learning in Public"** contributions

```mermaid
graph TD
    subgraph "Evaluation Systems"
        A["Homework<br>Evaluation"] --> |"Automatic<br>Scoring"| D["Individual<br>Score"]
        B["Project<br>Peer Review"] --> |"Manual<br>Review"| E["Review<br>Assignment"]
        E --> F["Review<br>Form"]
        F --> G["Aggregated<br>Feedback"]
        C["Competition<br>Scoring"] --> |"Kaggle<br>Metrics"| H["Competition<br>Ranking"]
    end
    
    subgraph "Recognition"
        I["Participant<br>Progress"]
        J["Leaderboard<br>System"]
        K["Public<br>Recognition"]
    end
    
    D --> I
    G --> I
    H --> I
    I --> J
    J --> K
```

Sources:
- [cohorts/2023/projects.md:5-8]()
- [cohorts/2023/leaderboard.md:1-4]()

## Cohort Timeline and Flow

The cohort follows a specific timeline, with modules, assignments, and projects scheduled throughout the course duration.

```mermaid
gantt
    title "Typical Cohort Timeline"
    dateFormat  YYYY-MM-DD
    section Modules
    Module 1 (Introduction)            :a1, 2023-09-01, 7d
    Module 2 (Regression)              :a2, after a1, 7d
    Module 3 (Classification)          :a3, after a2, 7d
    Module 4 (Evaluation)              :a4, after a3, 7d
    Module 5 (Deployment)              :a5, after a4, 7d
    Module 6 (Trees & Ensemble)        :a6, after a5, 7d
    Midterm Project                    :a7, after a6, 14d
    Module 8 (Deep Learning)           :a8, after a7, 7d
    Module 9 (Serverless)              :a9, after a8, 7d
    Module 10 (Kubernetes)             :a10, after a9, 7d
    Module 11 (KServe - Optional)      :a11, after a10, 7d
    Capstone Project 1                 :a12, after a11, 14d
    Capstone Project 2                 :a13, after a12, 14d
    
    section Homework & Evaluation
    Homework 1                         :h1, 2023-09-05, 5d
    Homework 2                         :h2, 2023-09-12, 5d
    Homework 3                         :h3, 2023-09-19, 5d
    Homework 4                         :h4, 2023-09-26, 5d
    Homework 5                         :h5, 2023-10-03, 5d
    Homework 6                         :h6, 2023-10-10, 5d
    Midterm Evaluation                 :h7, 2023-10-26, 7d
    Homework 8                         :h8, 2023-11-07, 5d
    Homework 9                         :h9, 2023-11-14, 5d
    Homework 10                        :h10, 2023-11-21, 5d
    Capstone 1 Evaluation              :h11, 2023-12-19, 7d
    Capstone 2 Evaluation              :h12, 2024-01-23, 7d
```

Sources:
- [cohorts/2023/projects.md:11-36]()
- [cohorts/2024/README.md:11-95]()

## Submission Process

The cohort structure includes a standardized submission process for all assignments and projects.

### Homework Submission

1. Complete the homework assignment following instructions
2. Submit answers through the designated Google Form
3. Compare with published solutions after the deadline

### Project Submission

1. Develop project according to requirements
2. Push code to a GitHub repository
3. Submit the project link and details via the designated form
4. Review projects assigned for peer evaluation
5. Submit evaluations for peer projects
6. Receive consolidated feedback

```mermaid
flowchart TD
    subgraph "Homework Process"
        H1["Access<br>Assignment"]
        H2["Complete<br>Homework"]
        H3["Submit via<br>Google Form"]
        H4["Automatic<br>Evaluation"]
        H5["Review<br>Solution"]
    end
    
    H1 --> H2 --> H3 --> H4 --> H5
    
    subgraph "Project Process"
        P1["Access<br>Requirements"]
        P2["Develop<br>Project"]
        P3["GitHub<br>Repository"]
        P4["Submit<br>Project Form"]
        P5["Receive Peer<br>Projects to Review"]
        P6["Submit<br>Evaluations"]
        P7["Receive<br>Feedback"]
    end
    
    P1 --> P2 --> P3 --> P4 --> P5 --> P6
    P4 --> P7
```

Sources:
- [cohorts/2023/projects.md:11-16]()
- [cohorts/2023/projects.md:20-26]()
- [cohorts/2023/projects.md:30-36]()

## Leaderboard and Recognition

The cohort model includes a leaderboard system to recognize participants' achievements and foster healthy competition.

### Leaderboard Components

- **Private Leaderboard**: Comprehensive tracking of all participants
- **Public Leaderboard**: Showcases top performers
- **Categories**: Homework scores, project quality, participation, etc.

### Learning in Public

Participants are encouraged to document their learning journey publicly, which is recognized on the leaderboard:

- **GitHub repositories** with notes and code
- **Blog posts** about course topics
- **Social media** sharing of progress and insights

```mermaid
graph TD
    subgraph "Leaderboard Structure"
        A["Full<br>Leaderboard"] --> B["Private<br>Tracking"]
        A --> C["Public<br>Top-100"]
    end
    
    subgraph "Recognition Categories"
        D["Homework<br>Completion"]
        E["Project<br>Implementation"]
        F["Peer Review<br>Quality"]
        G["Learning in<br>Public"]
        H["Competition<br>Performance"]
    end
    
    D --> A
    E --> A
    F --> A
    G --> A
    H --> A
    
    C --> I["Social<br>Recognition"]
    C --> J["Portfolio<br>Enhancement"]
```

Sources:
- [cohorts/2023/leaderboard.md:1-618]()
- [cohorts/2023/README.md:9-11]()

## Cohort Administrative Structure

Each cohort is managed through a systematic administrative structure to ensure smooth operation.

### Key Administrative Components

- **Course Calendar**: Central scheduling tool
- **Deadline Tracking**: Ensures timely progression
- **Submission Forms**: Standardized data collection
- **Evaluation Assignments**: Systematic peer review process
- **Feedback Distribution**: Structured communication of results

```mermaid
graph TB
    subgraph "Cohort Administration"
        A["Course<br>Organizers"]
        B["Course<br>Materials"]
        C["Submission<br>System"]
        D["Evaluation<br>Framework"]
        E["Feedback<br>Mechanism"]
    end
    
    A --> |"Create"| B
    A --> |"Manage"| C
    A --> |"Define"| D
    A --> |"Facilitate"| E
    
    subgraph "Participant Experience"
        F["Access<br>Resources"]
        G["Submit<br>Work"]
        H["Evaluate<br>Peers"]
        I["Receive<br>Feedback"]
        J["Track<br>Progress"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
    C --> J
    D --> J
    E --> J
```

Sources:
- [cohorts/2024/README.md:5-7]()
- [cohorts/2023/README.md:5-7]()
- [cohorts/2023/projects.md:5-8]()

## Cohort-to-Cohort Evolution

The Machine Learning Zoomcamp evolves from one cohort to the next, with improvements based on feedback and technological changes.

### Cohort Progression

- **Content Updates**: Reflecting evolving ML landscape
- **Process Improvements**: Streamlined based on previous experience
- **Resource Enhancements**: Additional materials and tools
- **Community Growth**: Expanding network of alumni and mentors

```mermaid
graph LR
    subgraph "Cohort Evolution"
        A["2021<br>Cohort"] --> |"Feedback<br>& Iteration"| B["2022<br>Cohort"]
        B --> |"Feedback<br>& Iteration"| C["2023<br>Cohort"]
        C --> |"Feedback<br>& Iteration"| D["2024<br>Cohort"]
    end
    
    subgraph "Continuous Improvement Areas"
        E["Course<br>Content"]
        F["Learning<br>Resources"]
        G["Submission<br>Process"]
        H["Evaluation<br>Methods"]
        I["Community<br>Engagement"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
```

Sources:
- [cohorts/2024/README.md:1-10]()
- [cohorts/2023/README.md:1-11]()

## Summary

The cohort structure of Machine Learning Zoomcamp provides a comprehensive framework for organized learning. Through a combination of structured learning activities, peer interaction, and systematic evaluation, participants gain both technical skills and practical experience in applying machine learning concepts. The cohort model fosters community, accountability, and collaboration, enhancing the overall learning experience.

---

# Page: Homework Assignments

# Homework Assignments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [08-deep-learning/homework.md](08-deep-learning/homework.md)
- [cohorts/2023/02-regression/homework.md](cohorts/2023/02-regression/homework.md)
- [cohorts/2024/01-intro/homework.md](cohorts/2024/01-intro/homework.md)
- [cohorts/2024/02-regression/homework.ipynb](cohorts/2024/02-regression/homework.ipynb)
- [cohorts/2024/02-regression/homework.md](cohorts/2024/02-regression/homework.md)
- [cohorts/2024/04-evaluation/homework.ipynb](cohorts/2024/04-evaluation/homework.ipynb)
- [cohorts/2024/04-evaluation/homework.md](cohorts/2024/04-evaluation/homework.md)
- [cohorts/2024/06-trees/homework.ipynb](cohorts/2024/06-trees/homework.ipynb)
- [cohorts/2024/06-trees/homework.md](cohorts/2024/06-trees/homework.md)
- [cohorts/2024/08-deep-learning/homework.md](cohorts/2024/08-deep-learning/homework.md)

</details>



This page documents the structure, requirements, and process for completing homework assignments in the Machine Learning Zoomcamp. Homework assignments are a crucial component of the learning process, designed to reinforce concepts covered in each module and provide hands-on practice with machine learning techniques.

## Purpose and Structure

Homework assignments in the ML Zoomcamp serve as practical assessments that follow each course module. They are designed to test your understanding of the material and provide hands-on experience with implementing machine learning algorithms, evaluating models, and solving real-world problems using data science techniques.

Each cohort has its own set of homework assignments, though the structure and format remain consistent across cohorts. For information about projects and peer reviews, see [Projects and Peer Review](#4.2).

### Homework Assignment Flow

```mermaid
flowchart TD
    A["Course Module Completion"] --> B["Homework Assignment Released"]
    B --> C["Student Downloads Dataset"]
    C --> D["Student Implements Solution"]
    D --> E["Student Tests Solution"]
    E --> F["Student Selects Answers"]
    F --> G["Student Submits via Form"]
    G --> H["Student Compares with Solution"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [cohorts/2024/04-evaluation/homework.md:161-166]()

## Homework Format

Homework assignments follow a consistent format across different modules. Each assignment typically includes:

1. **Dataset Instructions** - Details on how to obtain and prepare the dataset
2. **Questions/Tasks** - Multiple questions that require implementation and analysis
3. **Multiple-choice Options** - Predefined answer options for each question
4. **Submission Instructions** - Link to the submission form and guidelines

### Components of a Typical Homework Assignment

```mermaid
graph TD
    A["Homework Assignment"] --> B["Dataset Acquisition<br/>and Preparation"]
    A --> C["Implementation Tasks"]
    A --> D["Analysis Questions"]
    A --> E["Submission Instructions"]
    
    B --> B1["Dataset Download Link"]
    B --> B2["Data Preprocessing Steps"]
    
    C --> C1["Code Implementation"]
    C --> C2["Model Training"]
    C --> C3["Evaluation Steps"]
    
    D --> D1["Multiple-choice Questions"]
    D --> D2["Numerical Calculation Tasks"]
    
    E --> E1["Submission Form Link"]
    E --> E2["Deadline Information"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [cohorts/2024/04-evaluation/homework.md:1-167](), [cohorts/2024/06-trees/homework.md:1-173](), [cohorts/2024/02-regression/homework.md:1-149]()

## Dataset Acquisition

Most homework assignments require working with specific datasets. The dataset is typically provided through:

1. A direct download link (usually via `wget` command)
2. A reference to a public dataset repository (like Kaggle)

Example of dataset acquisition instructions:

```
wget https://archive.ics.uci.edu/static/public/222/bank+marketing.zip
unzip bank+marketing.zip 
unzip bank.zip
```

The dataset serves as the foundation for implementing machine learning models and answering the homework questions.

Sources: [cohorts/2024/04-evaluation/homework.md:9-21](), [cohorts/2024/02-regression/homework.md:13-17]()

## Question Types

Homework assignments include different types of questions that assess various aspects of understanding machine learning concepts and implementation skills:

| Question Type | Description | Example |
|--------------|-------------|---------|
| Implementation | Requires writing code to implement a specific ML technique | "Train a decision tree regressor with `max_depth=1`" |
| Analysis | Requires analyzing model outputs and selecting the correct interpretation | "Which feature is used for splitting the data?" |
| Parameter Tuning | Requires experimenting with different hyperparameters | "Try different values of `max_depth`" |
| Evaluation | Requires calculating and comparing evaluation metrics | "What's the RMSE of this model on the validation data?" |
| Feature Engineering | Requires manipulating and selecting features | "We need to deal with missing values for the column from Q1" |

Sources: [cohorts/2024/04-evaluation/homework.md:48-142](), [cohorts/2024/06-trees/homework.md:41-166]()

## Answer Submission

After completing the homework assignment, students submit their answers through a dedicated submission form. A few key points about submission:

1. Answers are typically multiple-choice
2. If your calculated answer doesn't exactly match one of the options, you should select the closest option
3. Each cohort has its own submission form

Example submission instruction:

```
Submit your results here: https://courses.datatalks.club/ml-zoomcamp-2024/homework/hw04
```

Sources: [cohorts/2024/04-evaluation/homework.md:161-166](), [cohorts/2024/06-trees/homework.md:170-173](), [cohorts/2024/02-regression/homework.md:146-149]()

## Technical Requirements

### Software and Libraries

Most homework assignments require the following technical setup:

```mermaid
graph TD
    A["Technical Requirements"] --> B["Python Environment"]
    A --> C["Data Science Libraries"]
    A --> D["Development Tools"]
    
    B --> B1["Python 3.x"]
    
    C --> C1["NumPy"]
    C --> C2["Pandas"]
    C --> C3["Scikit-learn"]
    C --> C4["Matplotlib"]
    C --> C5["Specific Libraries<br/>per Module"]
    
    D --> D1["Jupyter Notebook"]
    D --> D2["Command Line<br/>Tools"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [cohorts/2024/01-intro/homework.md:3-7](), [cohorts/2024/08-deep-learning/homework.md:36-48]()

### Special Requirements

Some modules have specialized requirements:

1. **Deep Learning Module**: Requires environment with GPU (Saturn Cloud recommended)
2. **Deployment Modules**: May require Docker, AWS, or other cloud services

Sources: [cohorts/2024/08-deep-learning/homework.md:24-26]()

## Examples of Homework Tasks

### Regression Module

The regression homework typically involves:
- Loading and exploring a dataset
- Handling missing values
- Splitting data into train/validation/test sets
- Training and evaluating regression models
- Tuning hyperparameters and selecting the best model

Sources: [cohorts/2024/02-regression/homework.md:18-144]()

### Classification and Evaluation Module

The evaluation homework typically involves:
- Calculating and interpreting evaluation metrics (AUC, precision, recall)
- Finding optimal thresholds
- Implementing cross-validation
- Tuning hyperparameters using validation metrics

Sources: [cohorts/2024/04-evaluation/homework.md:48-142]()

### Decision Trees and Ensemble Methods

The trees homework typically involves:
- Training decision trees and examining split features
- Implementing random forests and other ensemble methods
- Feature importance analysis
- XGBoost implementation and parameter tuning

Sources: [cohorts/2024/06-trees/homework.md:41-166]()

### Deep Learning

The deep learning homework typically involves:
- Setting up a GPU environment
- Working with image data
- Implementing convolutional neural networks
- Training neural networks with different parameters
- Evaluating and improving model performance

Sources: [cohorts/2024/08-deep-learning/homework.md:32-174]()

## Homework Solutions

After the submission deadline, solution notebooks are often provided. These allow students to:

1. Compare their solutions with the official one
2. Learn alternative approaches to solving the problems
3. Understand optimal implementations

Solution files are typically indicated in the homework assignment:

```
Solution: [homework.ipynb](homework.ipynb)
```

Sources: [cohorts/2024/04-evaluation/homework.md:7](), [cohorts/2024/06-trees/homework.md:7](), [cohorts/2024/02-regression/homework.md:7]()

## Homework in the Learning Process

```mermaid
flowchart LR
    A["Course Module<br/>Video Lectures"] --> B["Hands-on Coding<br/>Following Lectures"]
    B --> C["Homework<br/>Assignment"]
    C --> D["Solution<br/>Submission"]
    D --> E["Solution Review<br/>and Feedback"]
    E --> F["Next Module<br/>Preparation"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [cohorts/2024/04-evaluation/homework.md:1-167](), [cohorts/2024/06-trees/homework.md:1-173](), [cohorts/2024/02-regression/homework.md:1-149]()

## Tips for Success

1. **Start Early**: Some homework assignments require significant experimentation time
2. **Follow Instructions Carefully**: Pay attention to dataset preparation and question requirements
3. **Use the Suggested Tools**: Implement solutions using the specified libraries and parameters
4. **Verify Results**: Double-check your calculations before submitting
5. **Compare with Provided Solutions**: After submission, learn from the official solutions

## Conclusion

Homework assignments are a crucial part of the Machine Learning Zoomcamp learning experience. They provide hands-on practice with real-world datasets and techniques, helping reinforce the concepts covered in the lectures. Successfully completing homework assignments builds the skills necessary for the midterm and capstone projects, where you'll apply your knowledge to more complex problems.

---

# Page: Projects and Peer Review

# Projects and Peer Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [README.md](README.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



This document outlines the structure and process for the midterm and capstone projects in the Machine Learning Zoomcamp, as well as the peer review evaluation system. Projects serve as a practical application of the skills learned throughout the course, while peer review fosters community learning and feedback exchange. For information about homework assignments, see [Homework Assignments](#4.1).

## Project Types and Timeline

The ML Zoomcamp includes three major project milestones:

1. **Midterm Project** - Completed after Module 6 (Decision Trees and Ensemble Learning)
2. **Capstone Project 1** - Focuses on deep learning concepts from Module 8
3. **Capstone Project 2** - Final project integrating deployment techniques (Modules 9-10)

### Project Timeline Example (2023 Cohort)

| Project | Due Date | Evaluation Deadline |
|---------|----------|---------------------|
| Midterm | November 8, 2023 | November 15, 2023 |
| Capstone 1 | December 18, 2023 | January 8, 2024 |
| Capstone 2 | January 22, 2024 | February 1, 2024 |

Sources: [cohorts/2023/projects.md:11-36]()

## Project Flow and Requirements

The project workflow follows a standard machine learning development cycle, with specific requirements for each project type.

### Project Development Workflow

```mermaid
flowchart TD
    Start["Course Start"] --> Core["Core ML Modules 1-6"]
    Core --> Midterm["Midterm Project"]
    Midterm --> Advanced["Advanced ML Modules 7-11"]
    Advanced --> Capstone1["Capstone Project 1"]
    Capstone1 --> Capstone2["Capstone Project 2"]
    
    subgraph ProjectCycle["Project Cycle"]
        P1["Select Problem & Dataset"] --> P2["Exploratory Data Analysis"]
        P2 --> P3["Feature Engineering"]
        P3 --> P4["Model Training & Selection"]
        P4 --> P5["Model Deployment"]
        P5 --> P6["Documentation"]
        P6 --> P7["Submission"]
    end
```

Sources: [cohorts/2023/README.md:62-107](), [README.md:111-113]()

### Project Requirements by Type

```mermaid
flowchart TD
    MidtermProj["Midterm Project"] --> CoreML["Core ML Concepts"]
    MidtermProj --> BasicDeploy["Basic Deployment"]
    MidtermProj --> WebService["Flask Web Service"]
    
    Capstone1Proj["Capstone 1"] --> DeepLearning["Deep Learning"]
    Capstone1Proj --> AdvModels["Neural Networks"]
    Capstone1Proj --> ModelEval["Advanced Evaluation"]
    
    Capstone2Proj["Capstone 2"] --> FullPipeline["Full ML Pipeline"]
    Capstone2Proj --> CloudDeploy["Kubernetes/Serverless"]
    Capstone2Proj --> Production["Production-Ready Code"]
```

Sources: [cohorts/2023/README.md:62-107](), [README.md:111-113]()

## Project Submission Process

The submission process involves:

1. Creating a GitHub repository with your project code
2. Including thorough documentation via README.md
3. Submitting the project through a Google Form
4. Waiting for peer review assignments

Each project requires submission of:
- Repository link
- Brief description
- Technologies used
- Instructions for running the code

Here are examples of the submission forms from the 2023 cohort:
- Midterm Project: https://forms.gle/1BUbuRkGGmLeqrxF8
- Capstone 1: https://forms.gle/CJA2TgfGkYc7Qm6A7
- Capstone 2: https://forms.gle/MMj6W3JB4sobUajN9

Sources: [cohorts/2023/projects.md:14-36]()

## Peer Review Process

The peer review process is a core component of the Machine Learning Zoomcamp's learning philosophy, allowing participants to learn from each other's approaches and implementations.

### Peer Review Workflow

```mermaid
sequenceDiagram
    participant Student as "Student"
    participant CourseAdmin as "Course Admin"
    participant Reviewer as "Peer Reviewer"
    
    Student->>CourseAdmin: Submit Project (Google Form)
    Note over CourseAdmin: Process Submissions
    CourseAdmin->>Reviewer: Assign Projects to Review
    Note over CourseAdmin,Reviewer: Assignments published in spreadsheet
    Reviewer->>Student: Review Project
    Reviewer->>CourseAdmin: Submit Evaluation (Google Form)
    CourseAdmin->>Student: Compile & Share Feedback
```

Sources: [cohorts/2023/projects.md:5-9](), [cohorts/2023/projects.md:16-36]()

### Evaluation Criteria

Projects are evaluated according to a standardized rubric published in a spreadsheet:
[Evaluation criteria](https://docs.google.com/spreadsheets/d/e/2PACX-1vQCwqAtkjl07MTW-SxWUK9GUvMQ3Pv_fF8UadcuIYLgHa0PlNu9BRWtfLgivI8xSCncQs82HDwGXSm3/pubhtml)

There is also an instructional video explaining the evaluation process:
[Video with instructions](https://www.youtube.com/watch?v=jQ4KVYmatBU)

The evaluation criteria typically include:
- Problem formulation and approach
- Data preprocessing techniques
- Feature engineering methodology
- Model selection and optimization
- Code quality and documentation
- Deployment implementation (if applicable)

Sources: [cohorts/2023/projects.md:5-9]()

### Evaluation Submission

After reviewing assigned projects, reviewers submit their evaluations through dedicated Google Forms:
- Midterm Project: https://forms.gle/A5DqzSwPKgLru43AA
- Capstone 1: https://forms.gle/hsKW4fWWKjhBNXtWA
- Capstone 2: https://forms.gle/v7pDqCAaWCWDQjA47

The course administration team then compiles feedback and makes it available to participants.

Sources: [cohorts/2023/projects.md:16-36]()

## Project Evaluation Flow

```mermaid
flowchart LR
    Submit["Project Submission"] --> Form["Google Form"]
    Form --> Assign["Evaluation Assignment"]
    Assign --> Review["Peer Review"]
    Review --> Criteria["Evaluation Against Criteria"]
    Review --> Feedback["Feedback Compilation"]
    Feedback --> Leaderboard["Course Leaderboard"]
```

Sources: [cohorts/2023/projects.md:5-9](), [cohorts/2023/leaderboard.md:1-5]()

## Learning in Public

Participants are encouraged to share their project progress and learnings publicly as part of the "Learning in Public" initiative. This includes:
- Posting on social media about project progress
- Writing blog articles about approaches taken
- Creating tutorial videos explaining implementations
- Contributing to open-source projects

Sharing project progress publicly helps build a portfolio and connect with the wider data science community.

Sources: [learning-in-public.md:1-34]()

## Leaderboard

The course maintains a leaderboard showcasing the top participants based on their project submissions and course participation. The leaderboard includes:
- Participant names
- Project links
- Social media profiles
- Additional project information

The public top-100 leaderboard is available at [leaderboard.md](https://github.com/DataTalksClub/machine-learning-zoomcamp/blob/master/cohorts/2023/leaderboard.md).

Sources: [cohorts/2023/README.md:9-11](), [cohorts/2023/leaderboard.md:1-608]()

## Best Practices for Project Success

- **Start early**: Allow sufficient time for all project phases
- **Choose interesting datasets**: Select problems you're genuinely curious about
- **Document thoroughly**: Include clear explanations of your approach and decisions
- **Test deployments**: Ensure your deployment works correctly before submission
- **Provide clear instructions**: Make it easy for reviewers to run and evaluate your code
- **Be constructive in reviews**: Provide helpful, specific feedback when reviewing others' projects

Sources: [README.md:111-113](), [cohorts/2023/projects.md:5-9]()

---

# Page: Optional Article Assignment

# Optional Article Assignment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10-kubernetes/homework.md](10-kubernetes/homework.md)
- [cohorts/2022/article.md](cohorts/2022/article.md)
- [cohorts/2023/article.md](cohorts/2023/article.md)
- [cohorts/2024/05-deployment/homework/Dockerfile](cohorts/2024/05-deployment/homework/Dockerfile)
- [cohorts/2024/05-deployment/homework/Pipfile](cohorts/2024/05-deployment/homework/Pipfile)
- [cohorts/2024/05-deployment/homework/Pipfile.lock](cohorts/2024/05-deployment/homework/Pipfile.lock)
- [cohorts/2024/05-deployment/homework/q3_test.py](cohorts/2024/05-deployment/homework/q3_test.py)
- [cohorts/2024/05-deployment/homework/q4_predict.py](cohorts/2024/05-deployment/homework/q4_predict.py)
- [cohorts/2024/05-deployment/homework/q4_test.py](cohorts/2024/05-deployment/homework/q4_test.py)
- [cohorts/2024/05-deployment/homework/q6_predict.py](cohorts/2024/05-deployment/homework/q6_predict.py)
- [cohorts/2024/05-deployment/homework/q6_test.py](cohorts/2024/05-deployment/homework/q6_test.py)
- [cohorts/2024/10-kubernetes/homework.md](cohorts/2024/10-kubernetes/homework.md)

</details>



## Purpose and Scope

The Optional Article Assignment provides an opportunity for Machine Learning Zoomcamp participants to explore topics not covered in the core curriculum. Students select a topic of interest, conduct independent research, and write an article to share their knowledge with the community. This assignment encourages deeper learning through teaching and contributes valuable content to the broader ML community.

For information about project assignments, see [Projects and Peer Review](#4.2).

Sources: [cohorts/2023/article.md:1-12](), [cohorts/2022/article.md:1-10]()

## Assignment Structure and Repository Organization

The Optional Article Assignment is defined within each cohort's directory in the repository. Each yearly cohort has its own implementation with specific deadlines and submission links.

```mermaid
flowchart TD
    MLZoomcamp["Machine Learning Zoomcamp"] --> Cohorts["cohorts/ Directory"]
    Cohorts --> YearDirs["Year-specific Directories (2022, 2023, etc.)"]
    YearDirs --> ArticleMD["article.md"]
    
    ArticleMD --> Assignment["Assignment Description"]
    ArticleMD --> Instructions["Submission Instructions"]
    ArticleMD --> Evaluation["Evaluation Process"]
    ArticleMD --> Deadline["Deadline Information"]
    ArticleMD --> Examples["Example Articles List"]
```

Sources: [cohorts/2023/article.md](), [cohorts/2022/article.md]()

## Assignment Workflow

The article assignment follows a defined workflow from topic selection through to evaluation:

```mermaid
flowchart LR
    TopicSelection["Topic Selection"] --> Research["Independent Research"]
    Research --> Writing["Article Writing"]
    Writing --> Submission["Submission Process"]
    
    subgraph "SubmissionFlow"
        SlackChannel["Slack: #course-ml-zoomcamp-articles"]
        FormSubmission["Google Form Submission"]
    end
    
    Submission --> SlackChannel
    Submission --> FormSubmission
    
    SlackChannel --> Reviews["Community Reviews"]
    Reviews --> Voting["Upvoting (👍 Reactions)"]
    Voting --> PointAward["Point Award (20pts for top articles)"]
```

Sources: [cohorts/2023/article.md:15-25](), [cohorts/2022/article.md:12-22]()

## Submission Process

The submission process involves two steps to ensure proper tracking and evaluation:

1. Write your article using any platform (Medium, personal blog, GitHub, etc.)
2. Share the link to your article in the `#course-ml-zoomcamp-articles` Slack channel
3. Submit the same link through the provided Google Form for tracking
4. Review other participants' articles and upvote those you find valuable with 👍 reactions

| Step | Platform | Purpose |
|------|----------|---------|
| 1 | Slack Channel | Share with community for visibility and voting |
| 2 | Google Form | Enable tracking and assignment of points |

Sources: [cohorts/2023/article.md:15-18](), [cohorts/2022/article.md:12-15]()

## Evaluation Process

The evaluation of articles uses a community-based approach:

1. All course participants can review articles posted in the Slack channel
2. Readers add a 👍 reaction to articles they found valuable
3. Articles are ranked based on the number of upvotes received
4. The top-voted articles receive 20 points toward the course total

This peer evaluation system ensures that articles with the greatest perceived value to the community receive recognition.

Sources: [cohorts/2023/article.md:20-25](), [cohorts/2022/article.md:17-22]()

## Deadlines

The deadline for article submission is typically at the end of January:

| Cohort | Deadline |
|--------|----------|
| 2023   | January 31, 23:00 CET |
| 2022   | January 30, 22:00 CET |

Sources: [cohorts/2023/article.md:28-30](), [cohorts/2022/article.md:25-27]()

## Integration with Course Structure

The Optional Article Assignment fits into the broader course structure as one of several evaluation components:

```mermaid
flowchart TD
    MLZoomcamp["ML Zoomcamp Course"] --> CoreLearning["Core Learning Path"]
    MLZoomcamp --> Projects["Projects"]
    MLZoomcamp --> OptionalComponents["Optional Components"]
    
    CoreLearning --> MLFundamentals["Modules 01-04: ML Fundamentals"]
    CoreLearning --> Deployment["Modules 05-10: Deployment"]
    
    Projects --> MidtermProject["Midterm Project"]
    Projects --> CapstoneProject["Capstone Project"]
    
    OptionalComponents --> ArticleAssignment["Optional Article Assignment"]
    OptionalComponents --> OtherActivities["Other Optional Activities"]
    
    subgraph "EvaluationComponents"
      WeeklyHomework["Weekly Homework"]
      ProjectEvals["Projects"]
      OptionalArticle["Optional Article"]
      OtherOptionalTasks["Other Optional Tasks"]
    end
    
    MLFundamentals --> WeeklyHomework
    Deployment --> WeeklyHomework
    MidtermProject --> ProjectEvals
    CapstoneProject --> ProjectEvals
    ArticleAssignment --> OptionalArticle
    OtherActivities --> OtherOptionalTasks
```

Sources: Repository structure overview

## Example Topics and Articles

Previous cohorts have explored diverse topics that extend beyond the core curriculum:

### Examples from 2023

- A Learning Based Approach For Predicting Heart Disease by Oscar Garcia
- Understanding Convolutional Layers in a Convolutional Neural Network by Marcos Benício
- From Pixels to Predictions: A Journey into Image Segmentation by Peter Ernicke

### Examples from 2022

- Track Your Machine Learning Experiments with W&B
- ONNX Machine Learning
- Scaling Methods
- Math Optimization Methods for Machine Learning
- Deploying ML Model via Telegram Bot

These articles demonstrate the breadth of topics that can be explored, from specialized ML techniques to deployment methods and tools for model development.

Sources: [cohorts/2023/article.md:33-38](), [cohorts/2022/article.md:30-38]()

## Benefits of Participation

Participating in the Optional Article Assignment offers several benefits:

1. **Deeper Understanding**: Teaching a topic is one of the most effective ways to master it
2. **Exploration**: Opportunity to investigate topics beyond the standard curriculum
3. **Community Contribution**: Sharing knowledge with peers and the broader ML community
4. **Technical Writing Practice**: Developing skills in explaining complex concepts clearly
5. **Recognition**: Potential for peer acknowledgment through the voting system
6. **Course Points**: Opportunity to earn additional points (20 points for top articles)

The assignment reinforces the "Learning in Public" philosophy that is central to the ML Zoomcamp approach.

Sources: [cohorts/2023/article.md:3-9](), [cohorts/2022/article.md:3-9]()

## Topic Selection Guidelines

When selecting a topic for your article, consider:

1. **Novelty**: Choose a topic not covered in the main course materials
2. **Relevance**: The topic should be related to machine learning or data science
3. **Depth vs. Breadth**: Decide whether to cover a topic broadly or focus deeply on a specific aspect
4. **Your Interest**: Select something you're genuinely curious about or would like to explore
5. **Practical Application**: Topics that include implementation examples are often well-received

Sources: [cohorts/2023/article.md:5-9](), [cohorts/2022/article.md:5-9]()

## Article Submission History

Each cohort's articles are preserved in the repository, creating a valuable knowledge base that grows year by year. New participants can review articles from previous years for inspiration or to learn about topics of interest.

```mermaid
graph TD
    ArticleCollection["ML Zoomcamp Article Collection"] --> Cohort2021["2021 Cohort Articles"]
    ArticleCollection --> Cohort2022["2022 Cohort Articles"]
    ArticleCollection --> Cohort2023["2023 Cohort Articles"]
    ArticleCollection --> FutureCohorts["Future Cohorts"]
    
    Cohort2021 --> Topics2021["Various ML Topics"]
    Cohort2022 --> Topics2022["Various ML Topics"]
    Cohort2023 --> Topics2023["Various ML Topics"]
```

Sources: [cohorts/2023/article.md:40-43](), [cohorts/2022/article.md:42-44]()

The Optional Article Assignment represents an important component of the ML Zoomcamp learning experience, encouraging exploration beyond the curriculum while building valuable skills in research, technical writing, and knowledge sharing.

---

# Page: Course Implementation

# Course Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [04-evaluation/homework.md](04-evaluation/homework.md)
- [06-trees/homework.md](06-trees/homework.md)
- [README.md](README.md)
- [cohorts/2023/04-evaluation/homework.md](cohorts/2023/04-evaluation/homework.md)
- [cohorts/2023/06-trees/homework.md](cohorts/2023/06-trees/homework.md)
- [cohorts/2023/08-deep-learning/homework.ipynb](cohorts/2023/08-deep-learning/homework.ipynb)
- [cohorts/2023/README.md](cohorts/2023/README.md)
- [cohorts/2023/leaderboard.md](cohorts/2023/leaderboard.md)
- [cohorts/2023/projects.md](cohorts/2023/projects.md)
- [cohorts/2024/01-intro/homework_1.ipynb](cohorts/2024/01-intro/homework_1.ipynb)
- [cohorts/2024/03-classification/homework_3.ipynb](cohorts/2024/03-classification/homework_3.ipynb)
- [cohorts/2024/08-deep-learning/homework_8.ipynb](cohorts/2024/08-deep-learning/homework_8.ipynb)
- [cohorts/2024/10-kubernetes/homework/components.yaml](cohorts/2024/10-kubernetes/homework/components.yaml)
- [cohorts/2024/10-kubernetes/homework/deployment.yaml](cohorts/2024/10-kubernetes/homework/deployment.yaml)
- [cohorts/2024/10-kubernetes/homework/hpa.yaml](cohorts/2024/10-kubernetes/homework/hpa.yaml)
- [cohorts/2024/10-kubernetes/homework/service.yaml](cohorts/2024/10-kubernetes/homework/service.yaml)
- [cohorts/2024/10-kubernetes/homework/test.py](cohorts/2024/10-kubernetes/homework/test.py)
- [cohorts/2024/README.md](cohorts/2024/README.md)
- [images/zoomcamp.jpg](images/zoomcamp.jpg)
- [learning-in-public.md](learning-in-public.md)

</details>



This document provides technical guidance for implementing and following the Machine Learning Zoomcamp course. Whether you're participating in an active cohort or studying independently, these instructions will help you set up your environment, follow the course structure, and effectively complete the assignments and projects.

## Implementation Approaches

The Machine Learning Zoomcamp course can be implemented through two primary approaches:

```mermaid
flowchart LR
    A["Course Implementation"] --> B["Self-Paced Learning"]
    A --> C["Cohort-Based Learning"]
    
    B --> B1["Independent Schedule"]
    B --> B2["Self-directed Work"]
    B --> B3["Reference Solutions"]
    
    C --> C1["Fixed Timeline"]
    C --> C2["Assignment Submissions"]
    C --> C3["Peer Reviews"]
    C --> C4["Leaderboard"]
```

Sources: [README.md:33-40]()

## Technical Setup

### Environment Configuration

Follow these steps to set up your development environment:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/DataTalksClub/machine-learning-zoomcamp.git
   cd machine-learning-zoomcamp
   ```

2. **Python Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Core Libraries**:
   ```bash
   pip install numpy pandas scikit-learn matplotlib seaborn tensorflow jupyter
   ```

4. **Additional Deployment Tools**:
   ```bash
   pip install flask gunicorn requests docker
   ```

### Repository Structure

The course materials are organized in a specific directory structure:

```mermaid
graph TD
    A["machine-learning-zoomcamp/"] --> B["Module Directories"]
    A --> C["Cohort Directories"]
    A --> D["Projects Directory"]
    
    B --> M1["01-intro/"]
    B --> M2["02-regression/"]
    B --> M3["03-classification/"]
    B --> M4["04-evaluation/"]
    B --> M5["05-deployment/"]
    B --> M6["06-trees/"]
    B --> M8["08-deep-learning/"]
    B --> M9["09-serverless/"]
    B --> M10["10-kubernetes/"]
    
    M1 --> M1a["*.ipynb notebooks"]
    M1 --> M1b["homework.md"]
    
    C --> C1["cohorts/"]
    C1 --> C2["2023/"]
    C1 --> C3["2024/"]
    
    C3 --> S1["Module folders"]
    S1 --> S2["homework.md"]
    S1 --> S3["homework_solution.ipynb"]
```

Sources: [README.md:51-110](), [cohorts/2024/README.md:13-95]()

## Module Implementation Workflow

Each module should be implemented following this workflow:

```mermaid
sequenceDiagram
    participant "Student" as S
    participant "Module Directory" as M
    participant "Jupyter Notebooks" as N
    participant "homework.md" as H
    participant "Solution Files" as SF
    
    S->>M: Navigate to module directory
    S->>N: Execute module notebooks
    Note over S,N: Experiment with code examples
    S->>H: Implement homework tasks
    S->>SF: Reference solutions (optional)
    Note over S,SF: Compare implementations
```

Sources: [cohorts/2023/06-trees/homework.md:10-159](), [cohorts/2023/04-evaluation/homework.md:11-170]()

## Assignment Implementation Pattern

The course assignments follow a consistent implementation pattern across modules:

```python
# Standard pattern for assignments
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction import DictVectorizer
from sklearn.metrics import accuracy_score

# Data loading
df = pd.read_csv('<dataset_url>')

# Data preparation
X = df.drop('target_column', axis=1)
y = df['target_column']

# Train/validation/test split
X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=1)

# Feature processing
dv = DictVectorizer(sparse=True)
X_train_dict = X_train.to_dict(orient='records')
X_val_dict = X_val.to_dict(orient='records')
X_train_processed = dv.fit_transform(X_train_dict)
X_val_processed = dv.transform(X_val_dict)

# Model training and evaluation
model = LogisticRegression()
model.fit(X_train_processed, y_train)
y_pred = model.predict(X_val_processed)
```

Sources: [cohorts/2024/01-intro/homework_1.ipynb:35-56](), [cohorts/2024/03-classification/homework_3.ipynb:36-45]()

## Project Implementation Process

The course includes two major project implementation components:

### Midterm Project Implementation

The midterm project follows this implementation structure:

```mermaid
graph TD
    A["Midterm Project Implementation"] --> B["Problem Selection"]
    B --> C["Dataset Acquisition"]
    C --> D["Exploratory Data Analysis"]
    D --> E["Feature Engineering"]
    E --> F["Model Selection & Training"]
    F --> G["Model Evaluation"]
    G --> H["Basic Deployment"]
    H --> I["Documentation"]
    
    F --> F1["Linear Models"]
    F --> F2["Decision Trees"]
    F --> F3["Ensemble Methods"]
    
    H --> H1["Flask API"]
    H --> H2["Docker Container"]
```

### Capstone Project Implementation

The capstone project extends the midterm implementation with:

1. **End-to-End ML Pipeline**: From data processing to prediction service
2. **Advanced Deployment**: Implement serverless or Kubernetes deployment
3. **Production Considerations**: Address scalability and monitoring

Sources: [cohorts/2023/projects.md:11-36]()

## Deployment Implementation

The course covers multiple deployment methods that you will implement:

### Flask Web Service Implementation

```python
# Flask deployment implementation (app.py)
from flask import Flask, request, jsonify
import pickle

app = Flask('ml-model')

# Load model
with open('model.bin', 'rb') as f_in:
    model = pickle.load(f_in)

@app.route('/predict', methods=['POST'])
def predict():
    # Get data from request
    client = request.get_json()
    
    # Make prediction
    prediction = model.predict_proba([client])[0, 1]
    
    # Return prediction
    result = {
        'prediction': float(prediction)
    }
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=9696)
```

### Docker Container Implementation

```dockerfile
# Dockerfile implementation
FROM python:3.9-slim

WORKDIR /app

COPY ["model.bin", "requirements.txt", "app.py", "./"]

RUN pip install -r requirements.txt

EXPOSE 9696

ENTRYPOINT ["gunicorn", "--bind=0.0.0.0:9696", "app:app"]
```

### Kubernetes Deployment Implementation

The Kubernetes deployment is implemented using YAML manifest files:

1. **Deployment Manifest**: Defines the containerized application
   ```yaml
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: subscription
   spec:
     replicas: 1
     selector:
       matchLabels:
         app: subscription
     template:
       metadata:
         labels:
           app: subscription
       spec:
         containers:
         - name: subscription
           image: svizor/zoomcamp-model:3.11.5-hw10
           ports:
           - containerPort: 9696
   ```

2. **Service Manifest**: Exposes the deployment
   ```yaml
   apiVersion: v1
   kind: Service
   metadata:
     name: subscription
   spec:
     type: LoadBalancer
     selector:
       app: subscription
     ports:
     - port: 80
       targetPort: 9696
   ```

3. **Autoscaling Manifest**: Configures horizontal pod autoscaling
   ```yaml
   apiVersion: autoscaling/v1
   kind: HorizontalPodAutoscaler
   metadata:
     name: subscription-v1
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: subscription
     minReplicas: 1
     maxReplicas: 3
     targetCPUUtilizationPercentage: 20
   ```

Sources: [cohorts/2024/10-kubernetes/homework/deployment.yaml:1-26](), [cohorts/2024/10-kubernetes/homework/service.yaml:1-11](), [cohorts/2024/10-kubernetes/homework/hpa.yaml:1-12]()

## Self-Paced Implementation Guide

If you're following the course independently (self-paced), follow these steps:

1. **Module Progression**: Work through modules sequentially, from Module 1 to Module 10
2. **Notebooks**: Execute and modify the Jupyter notebooks in each module directory
3. **Assignments**: Complete the homework assignments in each module's `homework.md`
4. **Self-Evaluation**: Compare your solutions with the reference solutions in the cohort directories
5. **Projects**: Implement the midterm and capstone projects following the project guidelines

This table can help you track your progress:

| Module | Content Completed | Homework Completed | Key Learning Points Mastered |
|--------|-------------------|-------------------|----------------------------|
| 01-intro | □ | □ | □ |
| 02-regression | □ | □ | □ |
| 03-classification | □ | □ | □ |
| 04-evaluation | □ | □ | □ |
| 05-deployment | □ | □ | □ |
| 06-trees | □ | □ | □ |
| Midterm Project | □ | □ | □ |
| 08-deep-learning | □ | □ | □ |
| 09-serverless | □ | □ | □ |
| 10-kubernetes | □ | □ | □ |
| Capstone Project | □ | □ | □ |

## Cohort-Based Implementation

If you're participating in an active cohort, follow these additional steps:

1. **Register**: Sign up for the current cohort through the registration form
2. **Calendar**: Add the course calendar to track deadlines and events
3. **Submissions**: Submit homework assignments through the designated forms
4. **Peer Review**: Participate in the peer review process for projects
5. **Leaderboard**: Track your progress on the cohort leaderboard

```mermaid
graph TD
    A["Cohort-Based Implementation"] --> B["Registration"]
    B --> C["Calendar Integration"]
    C --> D["Weekly Module Completion"]
    D --> E["Assignment Submission"]
    E --> F["Project Implementation"]
    F --> G["Peer Review Process"]
    G --> H["Feedback Integration"]
    
    D --> J["Community Engagement"]
    J --> K["Slack Discussions"]
    J --> L["Learning in Public"]
```

Sources: [cohorts/2024/README.md:3-7](), [cohorts/2023/projects.md:5-18](), [learning-in-public.md:19-30]()

## Community Resources and Support

Enhance your learning by leveraging these community resources:

1. **Slack Channel**: Join the `#course-ml-zoomcamp` channel on [DataTalks.Club Slack](https://datatalks.club/slack.html)
2. **Learning in Public**: Share your progress on social media with the hashtag #MLZoomcamp
3. **GitHub Discussions**: Use the repository issues and discussions for technical questions
4. **FAQ Document**: Reference the comprehensive FAQ for common implementation issues

Sources: [README.md:114-144](), [learning-in-public.md:3-33]()

## Implementation Timeline

A suggested timeline for self-paced implementation:

- **Weeks 1-2**: Modules 1-2 (Introduction, Regression)
- **Weeks 3-4**: Modules 3-4 (Classification, Evaluation)
- **Weeks 5-6**: Modules 5-6 (Deployment, Trees)
- **Weeks 7-8**: Midterm Project
- **Weeks 9-10**: Modules 8-9 (Deep Learning, Serverless)
- **Week 11**: Module 10 (Kubernetes)
- **Weeks 12-16**: Capstone Project

This timeline mirrors the cohort structure but allows for flexibility in your personal schedule.

## Technical Requirements Map

```mermaid
graph TD
    A["Technical Requirements"] --> B["Python Environment"]
    A --> C["Libraries & Frameworks"]
    A --> D["Deployment Tools"]
    A --> E["Computing Resources"]
    
    B --> B1["Python 3.9+"]
    B --> B2["Virtual Environment"]
    
    C --> C1["NumPy & Pandas"]
    C --> C2["Scikit-learn"]
    C --> C3["TensorFlow & Keras"]
    C --> C4["Flask"]
    
    D --> D1["Docker"]
    D --> D2["AWS Lambda"]
    D --> D3["Kubernetes"]
    
    E --> E1["Local Machine"]
    E --> E2["Cloud Options"]
    E2 --> E3["Saturn Cloud"]
```

Sources: [README.md:43-50](), [cohorts/2024/README.md:57-59]()

## Conclusion

This implementation guide provides the technical structure and workflow for completing the Machine Learning Zoomcamp course. By following the outlined processes and utilizing the provided resources, you can effectively develop practical machine learning skills across the entire ML lifecycle, from model development to production deployment.

Whether you choose the self-paced or cohort-based approach, the core implementation process remains consistent, allowing you to build a solid foundation in machine learning engineering.