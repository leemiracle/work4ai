<!-- source: DeepWiki mcp.deepwiki.com · repo Yorko/mlcourse.ai · page 3 Course Content · fetched 2026-11-19 -->

# Course Content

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

</details>



## Purpose and Scope

This document provides a comprehensive overview of the educational content structure and organization of the mlcourse.ai open Machine Learning course. It details the course's ten main topics, assignment structure, and learning approach. For information about the technical infrastructure that powers the course, see [Course Infrastructure](#2).

## Overview of Course Structure

The mlcourse.ai course is designed as a self-paced learning experience covering a complete machine learning curriculum. The course is structured around 10 main topics progressing from basic data analysis to advanced machine learning techniques, with each topic containing theory articles, video lectures, and practical assignments.

```mermaid
flowchart TD
    subgraph "mlcourse.ai Content Structure"
        A["Prerequisites"] --> B["10 Main Topics"]
        B --> C["Assignments & Evaluation"]
        
        A --> A1["Python"]
        A --> A2["Math"]
        A --> A3["Software & DevOps"]
        A --> A4["Docker"]
        
        B --> T1["Topic 1: Exploratory Data Analysis"]
        B --> T2["Topic 2: Data Visualization"]
        B --> T3["Topic 3: Decision Trees & kNN"]
        B --> T4["Topic 4: Linear Models"]
        B --> T5["Topic 5: Random Forest"]
        B --> T6["Topic 6: Feature Engineering"]
        B --> T7["Topic 7: Unsupervised Learning"]
        B --> T8["Topic 8: Vowpal Wabbit & SGD"]
        B --> T9["Topic 9: Time Series"]
        B --> T10["Topic 10: Gradient Boosting"]
        
        C --> C1["Demo Assignments"]
        C --> C2["Bonus Assignments"]
        C --> C3["Kaggle Competitions"]
    end
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml:1-173](), [README.md:14-66]()

## Topic Structure

Each topic in the course follows a consistent structure to facilitate learning. The topics progress logically from basic to advanced concepts, building upon previously learned material.

```mermaid
flowchart LR
    subgraph "topic_structure"
        I["topic_intro.md"] --> A["Main Content Articles"]
        A --> V["videolecture.md"]
        V --> D["assignment_demo.md"]
        D --> S["assignment_solution.md"]
        S --> B["bonus_assignment.md"]
    end
    
    subgraph "Example for Topic 1"
        T1["topic01_intro.md"] --> A1["topic01_pandas_data_analysis.md"]
        A1 --> V1["videolecture01.md"]
        V1 --> D1["assignment01_pandas_uci_adult.md"]
        D1 --> S1["assignment01_pandas_uci_adult_solution.md"]
        S1 --> B1["bonus_assignment01_pandas_olympics.md"]
    end
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml:14-57](), [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md:1-11]()

## Topics and Learning Progression

The course covers 10 main topics, each building upon the previous ones to provide a comprehensive understanding of machine learning.

| Topic | Title | Description |
|-------|-------|-------------|
| 1 | Exploratory Data Analysis with Pandas | Working with data, basic statistics, and data manipulation |
| 2 | Visual Data Analysis with Python | Data visualization techniques using Matplotlib, Seaborn, and Plotly |
| 3 | Classification, Decision Trees and k-NN | Introduction to classification algorithms |
| 4 | Linear Classification and Regression | Linear models, regularization, and validation techniques |
| 5 | Bagging and Random Forest | Ensemble methods and feature importance |
| 6 | Feature Engineering and Feature Selection | Techniques for creating and selecting optimal features |
| 7 | Unsupervised Learning | Principal Component Analysis and clustering algorithms |
| 8 | Vowpal Wabbit: Learning with Gigabytes of Data | Online learning and stochastic gradient descent |
| 9 | Time Series Analysis with Python | Time series forecasting, including Facebook Prophet |
| 10 | Gradient Boosting | Advanced ensemble techniques including XGBoost, LightGBM, and CatBoost |

Sources: [README.md:26-36](), [mlcourse_ai_jupyter_book/_toc.yml:14-163]()

## Articles and Video Lectures

Each topic includes theoretical material in the form of articles and accompanying video lectures. The articles are available in multiple languages (English, Russian, and sometimes Chinese) and can be accessed through Medium.com, Habr.com, or as Kaggle Notebooks.

```mermaid
graph TD
    subgraph "Educational Material Types"
        A["Articles"] --> A1["Medium (English)"]
        A --> A2["Habr (Russian)"]
        A --> A3["Kaggle Notebooks (English)"]
        A --> A4["Jupyter Notebooks (Chinese)"]
        
        V["Video Lectures"] --> V1["YouTube Playlist"]
        
        C["Code Examples"] --> C1["Jupyter Notebooks"]
    end
```

The video lectures are uploaded to YouTube and provide visual explanations of the concepts covered in the articles. The full list of lectures is available in the course repository.

Sources: [README.md:37-51](), [mlcourse_ai_jupyter_book/book/index.md:10-17]()

## Assignment Structure

The course includes both demonstration assignments and bonus assignments. The demo assignments are freely available, while bonus assignments are available through paid subscriptions on Patreon or Boosty.

### Demo Assignments

Each topic includes a demonstration assignment that allows students to apply the concepts learned in a practical context. These assignments are available in the course repository and on Kaggle.

| Topic | Demo Assignment Focus |
|-------|------------------------|
| 1 | Exploratory data analysis with Pandas (UCI Adult dataset) |
| 2 | Analyzing cardiovascular disease data |
| 3 | Decision trees with a toy task and the UCI Adult dataset |
| 4 | Sarcasm detection with logistic regression |
| 5 | Logistic Regression and Random Forest in credit scoring |
| 6 | Exploring OLS, Lasso and Random Forest in a regression task |
| 7 | Unsupervised learning techniques |
| 8 | Implementing online regressor |
| 9 | Time series analysis |
| 10 | Beating baseline in a competition (flight delays) |

Sources: [README.md:53-66](), [mlcourse_ai_jupyter_book/_toc.yml:14-163]()

### Bonus Assignments

The bonus assignments provide more challenging problems and in-depth explorations of the topics. They include tasks such as:

- Beating baselines in Kaggle competitions under guidance ("Alice" and "Medium")
- Implementing algorithms from scratch (efficient SGD classifier and gradient boosting)
- Extensive exploratory data analysis (EDA) of larger datasets
- Advanced visualization techniques

These assignments are available for a contribution on Patreon or Boosty.

Sources: [README.md:68-99](), [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md:1-44]()

## Kaggle Competitions

The course includes three Kaggle Inclass competitions that allow students to apply their skills in competitive environments:

1. Catch Me If You Can: Intruder Detection through Webpage Session Tracking
2. Predicting popularity of a Medium article
3. DotA 2 winner prediction

These competitions provide real-world application of the concepts learned throughout the course.

Sources: [README.md:101-105]()

## Course Delivery Model

The course follows a self-paced learning model that allows students to progress through the materials at their own pace. The content delivery follows a hybrid free/premium approach.

```mermaid
flowchart TD
    subgraph "mlcourse.ai Delivery Model"
        A["Self-paced Learning"] --> F["Free Core Content"]
        A --> P["Premium Content"]
        
        F --> F1["Articles"]
        F --> F2["Video Lectures"]
        F --> F3["Demo Assignments"]
        
        P --> P1["Bonus Assignments"]
        P --> P2["Assignment Solutions"]
        
        S["Support Methods"] --> S1["Patreon Subscription"]
        S --> S2["Boosty Subscription"]
        
        P -.->|"available through"| S
    end
```

Sources: [mlcourse_ai_jupyter_book/book/index.md:19-56](), [README.md:16-17]()

## Navigation and Learning Path

The course materials are organized as a Jupyter Book, making it easy to navigate through the content. Students can download pages as Markdown or PDF, and code-containing pages can be downloaded as Jupyter Notebooks.

### Recommended Learning Path

1. Start with the Prerequisites section to ensure you have the necessary background knowledge
2. Progress through the 10 topics in order, as each builds upon the previous
3. For each topic:
   - Read the introductory article
   - Watch the video lecture
   - Complete the demo assignment
   - If desired, purchase and complete the bonus assignment
4. Participate in the Kaggle competitions to apply your skills

Sources: [mlcourse_ai_jupyter_book/book/index.md:19-23](), [README.md:21-22]()

## Additional Resources

Beyond the core course materials, mlcourse.ai offers several additional resources:

- Tutorials: Student-written tutorials on various ML/DS-related topics
- Rating system: Leaderboard of top 100 participants from past course sessions
- Resources page: Links to YouTube playlists, Medium/Habr.com articles, and other materials
- Contributors page: List of authors and contributors to the course

These resources provide additional learning opportunities and ways to engage with the course community.

Sources: [mlcourse_ai_jupyter_book/book/index.md:72-79]()

---

