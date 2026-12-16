<!-- source: DeepWiki mcp.deepwiki.com · repo Yorko/mlcourse.ai · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yaspellerrc.json](.yaspellerrc.json)
- [README.md](README.md)
- [jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb)
- [mlcourse_ai_jupyter_book/CNAME](mlcourse_ai_jupyter_book/CNAME)
- [mlcourse_ai_jupyter_book/_config.yml](mlcourse_ai_jupyter_book/_config.yml)
- [mlcourse_ai_jupyter_book/_toc.yml](mlcourse_ai_jupyter_book/_toc.yml)
- [mlcourse_ai_jupyter_book/book/index.md](mlcourse_ai_jupyter_book/book/index.md)
- [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md](mlcourse_ai_jupyter_book/book/topic01/videolecture01.md)
- [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md](mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md)
- [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](mlcourse_ai_jupyter_book/book/topic02/videolecture02.md)
- [mlcourse_ai_jupyter_book/prerequisites.html](mlcourse_ai_jupyter_book/prerequisites.html)
- [mlcourse_ai_jupyter_book/rating.html](mlcourse_ai_jupyter_book/rating.html)
- [mlcourse_ai_jupyter_book/roadmap.html](mlcourse_ai_jupyter_book/roadmap.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



mlcourse.ai is an open Machine Learning course created by OpenDataScience (ods.ai), led by Yury Kashnitsky. This repository contains the course materials including Jupyter notebooks, articles, assignments, and configuration for the Jupyter Book that delivers the course content. The course covers a comprehensive range of machine learning topics through a structured curriculum designed to balance theory and practice.

## Purpose and Scope

This document provides a high-level overview of the mlcourse.ai repository structure, components, and how they work together to deliver the course. It describes the technical infrastructure, course content organization, and engagement model for students taking the course.

For detailed information about setting up the course environment, see [Dependencies and Environment](#2.1). For information about the course content structure, see [Topics and Modules](#3.1).

## System Architecture Overview

The mlcourse.ai system consists of four main components: the infrastructure that powers the course, the educational content, the data analysis techniques that are taught, and the community engagement system.

```mermaid
graph TD
    subgraph Infrastructure ["Project Infrastructure"]
        A1["Python Dependencies"] --> A2["Package Management"]
        A1 --> A3["Environment Setup"]
        A4["Jupyter Book Config"] --> A5["Course Structure"]
        A4 --> A6["Build Settings"]
        A7["Docker"] --> A3
    end

    subgraph Content ["Course Content"]
        B1["Jupyter Book"] --> B2["Topics/Chapters"]
        B2 --> B3["Assignments"]
        B2 --> B4["Lectures"]
        B5["Prerequisites"] --> B6["Math/Python/DevOps"]
    end
    
    subgraph Analysis ["Data Analysis Techniques"]
        C1["Exploratory Data Analysis"] --> C2["Data Visualization"]
        C1 --> C3["Statistical Analysis"]
        C4["Machine Learning Methods"] --> C5["Feature Engineering"]
        C4 --> C6["Model Evaluation"]
    end
    
    subgraph Community ["Community System"]
        D1["Contributors"] --> D2["OpenDataScience"]
        D3["Rating System"] --> D4["Leaderboards"]
        D5["Communication"] --> D6["Slack/Matrix"]
    end
    
    Infrastructure -.-> Content
    Content -.-> Analysis
    Content -.-> Community
```

Sources: [README.md:14-67](), [pyproject.toml:1-48](), [mlcourse_ai_jupyter_book/_config.yml:1-47]()

## Repository Structure

The repository is organized around multiple directories serving different purposes:

| Directory | Purpose |
|-----------|---------|
| `mlcourse_ai_jupyter_book/` | Contains the Jupyter Book configuration and content |
| `jupyter_english/` | English course materials and assignments |
| `jupyter_russian/` | Russian course materials |
| `jupyter_chinese/` | Chinese course materials |
| `data/` | Datasets used in the course assignments |
| `img/` | Images used in course materials |

The main course delivery is built using Jupyter Book, which is configured in the `mlcourse_ai_jupyter_book` directory. This directory contains:

- `_config.yml`: Configuration file for Jupyter Book settings
- `_toc.yml`: Table of contents defining the course structure
- `book/`: Directory containing all the course content in Markdown and Jupyter Notebook formats

Sources: [mlcourse_ai_jupyter_book/_config.yml:1-47](), [mlcourse_ai_jupyter_book/_toc.yml:1-174]()

## Educational Content Organization

The course is structured around 10 main topics, with prerequisites and additional resources. Each topic follows a consistent format with introduction, main content, video lectures, and assignments.

```mermaid
flowchart TD
    subgraph ContentStructure ["Course Content Structure"]
        A["Index/Home"] --> B["Prerequisites"]
        A --> C["10 Main Topics"]
        A --> D["Bonus Content"]
        A --> E["Extra Resources"]
        
        C --> T1["Topic 1: Pandas EDA"]
        C --> T2["Topic 2: Visualization"]
        C --> T3["Topic 3: Decision Trees & kNN"]
        C --> T4["Topic 4: Linear Models"]
        C --> T5["Topic 5: Random Forest"]
        C --> T6["Topic 6: Feature Engineering"]
        C --> T7["Topic 7: Unsupervised Learning"]
        C --> T8["Topic 8: Vowpal Wabbit & SGD"]
        C --> T9["Topic 9: Time Series"]
        C --> T10["Topic 10: Gradient Boosting"]
        
        B --> P1["Python"]
        B --> P2["Math"]
        B --> P3["Software & DevOps"]
        B --> P4["Docker"]
        
        E --> E1["Rating"]
        E --> E2["Contributors"]
        E --> E3["Resources"]
        E --> E4["Tutorials"]
    end
    
    subgraph TopicStructure ["Topic Structure"]
        TS1["Topic Introduction"]
        TS2["Main Content"]
        TS3["Video Lecture"]
        TS4["Demo Assignment"]
        TS5["Demo Solution"]
        TS6["Bonus Assignment"]
    end
    
    T8 --> TopicStructure
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml:1-174](), [mlcourse_ai_jupyter_book/book/index.md:1-80](), [README.md:25-36]()

### Course Topics

1. **Exploratory Data Analysis with Pandas**: Introduction to data manipulation and analysis with the Pandas library
2. **Visual Data Analysis with Python**: Data visualization techniques using Matplotlib, Seaborn, and Plotly
3. **Classification, Decision Trees and k Nearest Neighbors**: Fundamentals of machine learning classification
4. **Linear Classification and Regression**: Linear models for machine learning
5. **Bagging and Random Forest**: Ensemble methods and tree-based algorithms
6. **Feature Engineering and Feature Selection**: Techniques for creating and selecting effective features
7. **Unsupervised Learning**: Principal Component Analysis and clustering techniques
8. **Vowpal Wabbit and SGD**: Online learning with large datasets
9. **Time Series Analysis**: Techniques for analyzing time-dependent data
10. **Gradient Boosting**: Advanced ensemble learning methods

Sources: [README.md:25-36](), [mlcourse_ai_jupyter_book/_toc.yml:14-163]()

### Assignments and Materials

The course provides both demo assignments (freely available) and bonus assignments (available through Patreon/Boosty subscription). Each assignment is designed to reinforce the concepts taught in the corresponding topic.

| Material Type | Accessibility | Purpose |
|---------------|--------------|---------|
| Articles | Free | Core instructional content |
| Video Lectures | Free | Visual explanations of concepts |
| Demo Assignments | Free | Basic practice exercises |
| Demo Solutions | Free | Solutions to demo assignments |
| Bonus Assignments | Paid (Patreon/Boosty) | Advanced exercises and projects |

Sources: [README.md:53-70](), [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md:1-44]()

## Technical Infrastructure

The technical infrastructure of mlcourse.ai includes Python dependencies, Jupyter Book configuration, and deployment options.

```mermaid
graph TD
    subgraph Dependencies ["Python Dependencies"]
        D1["Core Libraries"] --> D2["numpy/pandas/scipy"]
        D1 --> D3["scikit-learn"]
        D1 --> D4["matplotlib/seaborn/plotly"]
        D5["ML Libraries"] --> D6["xgboost"]
        D5 --> D7["vowpal_wabbit"]
        D5 --> D8["prophet"]
        D9["Development Tools"] --> D10["black/pylint"]
        D9 --> D11["jupyter-book"]
        D9 --> D12["pre-commit"]
    end
    
    subgraph Configuration ["Jupyter Book Configuration"]
        C1["_config.yml"] --> C2["Book Metadata"]
        C1 --> C3["Build Settings"]
        C1 --> C4["HTML Output Config"]
        C5["_toc.yml"] --> C6["Table of Contents"]
        C5 --> C7["Navigation Structure"]
    end
    
    subgraph Deployment ["Deployment Environment"]
        E1["Local Development"] --> E2["Poetry Installation"]
        E1 --> E3["Conda Environment"]
        E4["Containerized"] --> E5["Docker Setup"]
        E6["Cloud Platforms"] --> E7["Kaggle Notebooks"]
    end
    
    Dependencies -.-> Configuration
    Configuration -.-> Deployment
```

Sources: [pyproject.toml:8-48](), [mlcourse_ai_jupyter_book/_config.yml:1-47]()

### Python Dependencies

The course relies on various Python libraries for machine learning, data analysis, and visualization:

- **Data Processing**: pandas, numpy
- **Visualization**: matplotlib, seaborn, plotly
- **Machine Learning**: scikit-learn, xgboost, prophet
- **Documentation**: jupyter, jupyter-book

The package dependencies are managed using Poetry as defined in the `pyproject.toml` file.

Sources: [pyproject.toml:8-45]()

### Jupyter Book Configuration

The course content is delivered through Jupyter Book, a tool for creating publication-quality books with Jupyter notebooks. The configuration is defined in:

- `_config.yml`: Sets global book parameters, Google Analytics, and other settings
- `_toc.yml`: Defines the table of contents and navigation structure

Sources: [mlcourse_ai_jupyter_book/_config.yml:1-47](), [mlcourse_ai_jupyter_book/_toc.yml:1-174]()

## Course Delivery and Engagement Model

The course follows a self-paced model where learners can progress through the materials at their own speed. While the core content is free, premium content is available through a subscription model.

### Self-Paced Learning

The course is designed to guide learners through 10 weeks of materials, from basic data analysis to advanced machine learning techniques. For each topic, learners are provided with:

1. Articles to read (available on Medium and Habr)
2. Video lectures to watch (available on YouTube)
3. Assignments to complete (both demo and bonus versions)

Sources: [README.md:21-37](), [mlcourse_ai_jupyter_book/book/index.md:19-25]()

### Community Engagement

The course includes several community engagement mechanisms:

- **Slack/Matrix Community**: For discussions and support
- **Kaggle Competitions**: Practical experience through real competitions
- **Rating System**: Tracking learner progress and achievements
- **Contributors**: A network of volunteers who help improve the course

Sources: [README.md:123-125](), [mlcourse_ai_jupyter_book/_toc.yml:164-173]()

### Monetization Model

While the core content of mlcourse.ai is free, there is a premium tier available:

- **Free Content**: Articles, video lectures, demo assignments
- **Premium Content (Patreon/Boosty)**: Bonus assignments with more advanced tasks and solutions

Sources: [README.md:16-17](), [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md:9-36]()

## Conclusion

mlcourse.ai provides a comprehensive, open machine learning course that balances theory and practice. Through a well-structured curriculum delivered via Jupyter Book, learners can progress from basic data analysis to advanced machine learning techniques at their own pace. The repository contains all the necessary materials in multiple languages, making the course accessible to a global audience.

---

