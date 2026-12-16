# Page: Overview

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

# Page: Course Infrastructure

# Course Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb)
- [mlcourse_ai_jupyter_book/CNAME](mlcourse_ai_jupyter_book/CNAME)
- [mlcourse_ai_jupyter_book/_config.yml](mlcourse_ai_jupyter_book/_config.yml)
- [mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png](mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png)
- [mlcourse_ai_jupyter_book/_toc.yml](mlcourse_ai_jupyter_book/_toc.yml)
- [mlcourse_ai_jupyter_book/book/extra/tutorials.md](mlcourse_ai_jupyter_book/book/extra/tutorials.md)
- [mlcourse_ai_jupyter_book/book/prereqs/docker.md](mlcourse_ai_jupyter_book/book/prereqs/docker.md)
- [mlcourse_ai_jupyter_book/prerequisites.html](mlcourse_ai_jupyter_book/prerequisites.html)
- [mlcourse_ai_jupyter_book/rating.html](mlcourse_ai_jupyter_book/rating.html)
- [mlcourse_ai_jupyter_book/roadmap.html](mlcourse_ai_jupyter_book/roadmap.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the technical infrastructure that powers the mlcourse.ai course. It covers the environment setup, dependency management, content organization, and deployment options that together form the foundation of the course delivery system.

For information about the actual course content, see [Course Content](#3).

## Python Dependencies and Environment

mlcourse.ai relies on a carefully curated set of Python libraries to deliver its educational content. The project uses Poetry for dependency management, with all requirements specified in the `pyproject.toml` file.

```mermaid
flowchart TD
    subgraph "DependencyManagement"
        poetry["Poetry Package Manager"] --> pyproject["pyproject.toml"]
        poetry --> poetrylock["poetry.lock"]
        
        pyproject --> corelib["Core Libraries"]
        pyproject --> mllibs["ML Libraries"]
        pyproject --> vizlibs["Visualization"]
        pyproject --> docs["Documentation"]
        pyproject --> dev["Development Tools"]
        
        corelib --> numpy["numpy 2.2.1"]
        corelib --> pandas["pandas 2.2.3"]
        corelib --> scipy["scipy 1.15.0"]
        
        mllibs --> sklearn["scikit-learn 1.5.2"]
        mllibs --> xgb["xgboost 2.1.0"]
        mllibs --> prophet["prophet 1.1.5"]
        mllibs --> vw["vowpal_wabbit"]
        
        vizlibs --> mpl["matplotlib 3.10.0"]
        vizlibs --> sns["seaborn 0.13.2"]
        vizlibs --> plotly["plotly 5.22.0"]
        
        docs --> jupyter["jupyter 1.0.0"] 
        docs --> jupyterbook["jupyter-book 0.15.1"]
        
        dev --> black["black 21.12b0"]
        dev --> pylint["pylint 2.15.8"]
        dev --> precommit["pre-commit 2.20.0"]
    end
```

**Main Dependency Categories:**

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| Core | numpy, pandas, scipy | Data manipulation and numerical computing |
| Machine Learning | scikit-learn, xgboost, vowpal_wabbit | Implementation of ML algorithms |
| Visualization | matplotlib, seaborn, plotly | Data visualization and plotting |
| Documentation | jupyter, jupyter-book | Interactive computing and website generation |
| Development | black, pylint, pre-commit | Code formatting and quality control |

Sources: [pyproject.toml:1-49](), [poetry.lock:1-1000]()

### Environment Setup

To set up the mlcourse.ai environment locally:

1. Install Poetry (dependency management tool)
2. Clone the repository
3. Run `poetry install` to install all dependencies
4. Use `poetry shell` to activate the virtual environment

For detailed version information and dependency constraints, refer to the Poetry configuration files in the repository.

## Jupyter Book Configuration

The course content is built using Jupyter Book, which compiles Jupyter notebooks and Markdown files into a cohesive documentation website.

```mermaid
flowchart TD
    subgraph "JupyterBookConfig"
        config["_config.yml"] --> metadata["Book Metadata"]
        config --> buildConfig["Build Configuration"]
        config --> htmlOutput["HTML Output Settings"]
        config --> sphinxConfig["Sphinx Configuration"]
        
        toc["_toc.yml"] --> structure["Content Structure"]
        toc --> navigation["Navigation"]
        
        metadata --> title["title: mlcourse.ai"]
        metadata --> author["author: Yury Kashnitsky"]
        metadata --> logo["logo: mlcourse_ai_logo.jpg"]
        
        buildConfig --> execution["execute_notebooks: cache"]
        buildConfig --> timeout["timeout: -1"]
        
        htmlOutput --> favicon["favicon: favicon.ico"]
        htmlOutput --> buttons["repository/edit/issues buttons"]
        htmlOutput --> analytics["Google Analytics: G-CN7ZN59CQB"]
        
        structure --> prereqs["Prerequisites Section"]
        structure --> topics["10 Topic Sections"]
        structure --> extras["Additional Resources"]
    end
```

The Jupyter Book configuration is defined in two main files:

1. **`_config.yml`** - Contains book metadata, build settings, and HTML output configuration
2. **`_toc.yml`** - Defines the table of contents and navigation structure

Key configuration settings include:

- Book title and author information
- Repository URL and branch
- Notebook execution settings (cached execution with no timeout)
- HTML features like navigation, edit buttons, and repository links
- Google Analytics tracking

Sources: [mlcourse_ai_jupyter_book/_config.yml:1-47](), [mlcourse_ai_jupyter_book/_toc.yml:1-174]()

## Docker Environment

For consistent, cross-platform environment setup, mlcourse.ai provides a Docker container configuration.

```mermaid
flowchart TD
    subgraph "DockerSetup"
        dockerfile["docker_files/Dockerfile"] --> image["festline/mlcourse_ai"]
        
        scripts --> linux["run_docker_jupyter.sh"]
        scripts --> windows["run_docker_jupyter_windows.cmd"]
        
        image --> jupyterServer["Jupyter Server (Port 4545)"]
        linux --> jupyterServer
        windows --> jupyterServer
        
        jupyterServer --> notebooks["Course Notebooks"]
        jupyterServer --> data["Data Files"]
        
        usage["User Workflow"] --> clone["git clone mlcourse.ai"]
        clone --> runScript["Run Docker Script"]
        runScript --> browser["Access localhost:4545"]
        browser --> checkDocker["Execute check_docker.ipynb"]
    end
```

The Docker setup provides several advantages:

- All dependencies pre-installed and configured
- Consistent environment across different operating systems
- No need to manually install Python packages
- Isolation from your system's Python environment

Docker usage varies slightly between platforms:

**Linux/macOS:**
```bash
# Add user to docker group
sudo usermod -aG docker your_user_name
# Clone repository
git clone https://github.com/Yorko/mlcourse.ai
cd mlcourse.ai
# Run container
bash run_docker_jupyter.sh
```

**Windows:**
```bash
# Clone repository
git clone https://github.com/Yorko/mlcourse.ai
cd mlcourse.ai
# Run container
run_docker_jupyter_windows.cmd
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:10-50]()

## Content Organization Structure

The course content follows a structured organization defined in `_toc.yml`, which determines how materials are presented in the Jupyter Book.

```mermaid
flowchart TD
    subgraph "ContentStructure"
        root["book/index"] --> prereqs["Prerequisites"]
        root --> mainTopics["10 Main Topics"]
        root --> extra["About the Course"]
        
        prereqs --> python["Python"]
        prereqs --> math["Math"]
        prereqs --> software["Software & DevOps"]
        prereqs --> docker["Docker"]
        
        mainTopics --> topic1["Topic 1: Pandas EDA"]
        mainTopics --> topic2["Topic 2: Visualization"]
        mainTopics --> topic3["Topic 3: Decision Trees"]
        mainTopics --> topic4["Topic 4: Linear Models"]
        mainTopics --> topic10["Topic 10: Gradient Boosting"]
        
        topic1 --> intro1["topic01_intro.md"]
        topic1 --> content1["topic01_pandas_data_analysis.md"]
        topic1 --> video1["videolecture01.md"]
        topic1 --> assignment1["assignment01_pandas_uci_adult.md"]
        topic1 --> solution1["assignment01_pandas_uci_adult_solution.md"]
        topic1 --> bonus1["bonus_assignment01_pandas_olympics.md"]
        
        extra --> tutorials["tutorials.md"]
        extra --> rating["rating.md"]
        extra --> resources["resources.md"]
        extra --> contributors["contributors.md"]
    end
```

### Standardized Topic Structure

Each course topic follows a consistent structure:

1. **Introduction** - Brief overview of the topic
2. **Main Content** - Detailed educational material
3. **Video Lecture** - Recorded presentation of the topic
4. **Demo Assignment** - Practical task with instructions
5. **Demo Solution** - Detailed solution to the assignment
6. **Bonus Assignment** - Additional, more challenging task

This consistent structure helps learners navigate the course materials and understand the learning path.

Sources: [mlcourse_ai_jupyter_book/_toc.yml:1-174]()

## Build and Deployment Process

The course website is built using Jupyter Book and deployed to GitHub Pages with a custom domain.

```mermaid
flowchart LR
    subgraph "BuildAndDeployment"
        content["Source Files"] --> build["Jupyter Book Build"]
        build --> output["HTML Output"]
        output --> deploy["Deployment"]
        
        content --> notebooks[".ipynb Notebooks"]
        content --> markdown[".md Files"]
        content --> assets["Static Assets"]
        
        build --> command["jupyter-book build mlcourse_ai_jupyter_book"]
        build --> config["_config.yml Settings"]
        
        output --> html["HTML Files"]
        output --> css["CSS Styles"]
        output --> js["JavaScript"]
        
        deploy --> ghPages["GitHub Pages"]
        deploy --> cname["CNAME: mlcourse.ai"]
        
        ghPages --> website["https://mlcourse.ai"]
    end
```

The build and deployment process includes:

1. **Content Creation** - Writing notebooks and markdown files
2. **Building** - Compiling content with Jupyter Book
3. **Deployment** - Publishing to GitHub Pages
4. **Domain Configuration** - Setting up the custom domain via CNAME

The custom domain is configured in the `CNAME` file, which contains just the domain name `mlcourse.ai`.

Sources: [mlcourse_ai_jupyter_book/CNAME:1-2](), [mlcourse_ai_jupyter_book/_config.yml:10-14]()

## Redirect System

To maintain compatibility with older links, the repository includes HTML redirect files that point to the new Jupyter Book structure.

| Source File | Target Page |
|-------------|-------------|
| rating.html | book/extra/rating.html |
| prerequisites.html | book/prereqs/python.html |
| roadmap.html | book/index.html |

These redirect files use a simple meta refresh tag to automatically send visitors to the appropriate page in the new structure.

Sources: [mlcourse_ai_jupyter_book/rating.html:1-2](), [mlcourse_ai_jupyter_book/prerequisites.html:1-2](), [mlcourse_ai_jupyter_book/roadmap.html:1-2]()

## Additional Resources

The infrastructure described above supports a wide range of educational materials, including:

- Course lectures and notes
- Interactive coding assignments
- Data visualization tutorials
- Machine learning examples and case studies
- Community-contributed tutorials

For information about the community aspects of mlcourse.ai, see [Community and Engagement](#5).

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker_files/run_docker_jupyter.sh](docker_files/run_docker_jupyter.sh)
- [docker_files/run_docker_jupyter_windows.cmd](docker_files/run_docker_jupyter_windows.cmd)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page details the Python dependencies and environment setup required for the mlcourse.ai course. It explains the packages needed to run the course, different ways to set up your development environment, and how to manage dependencies effectively. For information about Docker-specific setup, see [Docker Setup](#2.3).

## Environment Setup Options

There are several ways to set up your environment for working with mlcourse.ai course materials, each with different trade-offs in terms of simplicity, flexibility, and resource requirements.

```mermaid
flowchart TD
    subgraph "Environment Setup Options"
        A["Cloud-Based Environments"] --> A1["Kaggle Notebooks"]
        A --> A2["Azure ML"]
        
        B["Local Environments"] --> B1["Poetry"]
        B --> B2["Anaconda"]
        B --> B3["Docker"]
        
        A1 -->|"No installation<br>browser-based"] C1["Pros: No setup<br>Cons: Limited dataset upload"]
        A2 -->|"Cloud resources"] C2["Pros: Scalable<br>Cons: Potential costs"]
        
        B1 -->|"Modern dependency<br>management"] C3["Pros: Precise versioning<br>Cons: Learning curve"]
        B2 -->|"All-in-one<br>data science"] C4["Pros: Pre-installed packages<br>Cons: Large installation"]
        B3 -->|"Containerized<br>environment"] C5["Pros: Isolation & reproducibility<br>Cons: Docker knowledge required"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:24-65](). [pyproject.toml:1-49](). [docker_files/run_docker_jupyter.sh:1-33](). [docker_files/run_docker_jupyter_windows.cmd:1-24]().

### Cloud-Based Options

#### Kaggle Notebooks or Azure ML

The easiest way to get started with the course materials is to use cloud-based solutions that require no local software installation:

- **Kaggle Notebooks**: Fork notebooks from the [mlcourse.ai Kaggle Dataset](https://www.kaggle.com/kashnitsky/mlcourse). This provides immediate access to Jupyter notebooks with Anaconda and most required datasets.
  - **Pros**: No setup required, runs in browser
  - **Cons**: Uploading additional datasets can be cumbersome

- **Azure ML**: Similar to Kaggle but with potentially more computing resources.
  - **Pros**: Scalable resources
  - **Cons**: May incur costs

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:32-35]().

### Local Environment Options

#### Poetry Setup

Poetry is a modern dependency management tool for Python that helps manage project dependencies with precise versioning.

To set up the environment using Poetry:

1. Install Poetry:
```bash
curl -sSL https://raw.githubusercontent.com/python-poetry/poetry/master/get-poetry.py | python -
```

2. Clone the mlcourse.ai repository and navigate to its directory

3. Install dependencies from the pyproject.toml file:
```bash
poetry install
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:46-62](). [pyproject.toml:1-49]().

#### Anaconda Setup

Anaconda is a popular distribution for data science that comes with many pre-installed packages:

1. Download and install [Anaconda 3](https://www.anaconda.com/download/)
2. Most core dependencies are included, but you'll need to install additional packages:
   - XGBoost
   - LightGBM (optional)
   - CatBoost (optional)
   - Vowpal Wabbit
   - Graphviz

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:42-45]().

#### Docker Setup

Docker provides a containerized environment with all dependencies pre-installed. This option is discussed in more detail on the [Docker Setup](#2.3) page.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:64-69](). [docker_files/run_docker_jupyter.sh:1-33](). [docker_files/run_docker_jupyter_windows.cmd:1-24]().

## Core Dependencies

The course requires numerous Python packages for machine learning, data analysis, visualization, and educational content delivery. These are defined in the project's pyproject.toml file.

```mermaid
flowchart TD
    subgraph "Core Dependency Categories"
        A["Data Processing and Analysis"] --> A1["numpy v2.2.1"]
        A --> A2["pandas v2.2.3"]
        A --> A3["scipy v1.15.0"]
        
        B["Machine Learning"] --> B1["scikit-learn v1.5.2"]
        B --> B2["xgboost v2.1.0"]
        B --> B3["eli5 v0.11.0"]
        B --> B4["prophet v1.1.5"]
        
        C["Visualization"] --> C1["matplotlib v3.10.0"]
        C --> C2["seaborn v0.13.2"]
        C --> C3["plotly v5.22.0"]
        C --> C4["wordcloud v1.9.1"]
        
        D["Interactive Computing"] --> D1["jupyter v1.0.0"]
        D --> D2["ipywidgets v8.1.3"]
        D --> D3["jupyter-book v0.15.1"]
        
        E["Domain-Specific"] --> E1["holidays v0.25"]
        E --> E2["pytesseract v0.3.10"]
        E --> E3["reverse-geocoder v1.5.1"]
        E --> E4["statsmodels v0.14.4"]
    end
```

Sources: [pyproject.toml:8-32]().

### Data Processing and Analysis

These packages form the foundation of data manipulation and scientific computing in Python:

- **numpy**: Fundamental package for numerical computation
- **pandas**: Data manipulation and analysis library
- **scipy**: Scientific computing utilities

### Machine Learning Libraries

Core machine learning packages used throughout the course:

- **scikit-learn**: Comprehensive machine learning library
- **xgboost**: Gradient boosting implementation
- **eli5**: Library for debugging/visualizing machine learning models
- **prophet**: Time series forecasting library

### Visualization

Packages for creating visualizations and plots:

- **matplotlib**: Basic plotting library
- **seaborn**: Statistical data visualization
- **plotly**: Interactive visualization library
- **wordcloud**: Word cloud generator for text data

### Interactive Computing

Tools for interactive teaching and learning:

- **jupyter**: Interactive computing environment
- **ipywidgets**: Interactive widgets for Jupyter
- **jupyter-book**: Tool for creating publication-quality books with Jupyter notebooks

### Domain-Specific Libraries

Specialized libraries for specific tasks:

- **holidays**: Dataset of holidays used in time series analysis
- **pytesseract**: Optical character recognition
- **reverse-geocoder**: Geographic coordinate processing
- **statsmodels**: Statistical models and tests

## Development Dependencies

In addition to the core dependencies, several packages are used for development purposes:

| Package | Version | Purpose |
|---------|---------|---------|
| black | ^21.12b0 | Code formatting |
| pre-commit | ^2.20.0 | Git hooks management |
| pylint | ^2.15.0 | Linting and code quality |
| gdown | ^4.7.1 | Google Drive file downloading |
| ghp-import | ^2.1.0 | GitHub Pages integration |
| sphinx-jupyterbook-latex | ^0.5.2 | LaTeX support for Jupyter Book |
| pyzmq | ^26.0.3 | ZeroMQ Python bindings |

Sources: [pyproject.toml:34-44]().

## Python Version Requirements

The course requires Python 3.10 or newer, but less than 3.14:

```
python = ">=3.10,<3.14"
```

This ensures compatibility with all required packages while leveraging modern Python features.

Sources: [pyproject.toml:9]().

## Dependency Management Workflow

```mermaid
sequenceDiagram
    participant User
    participant Poetry
    participant PyPI
    participant Environment
    
    User->>Poetry: Run "poetry install"
    Poetry->>pyproject.toml: Read dependency definitions
    Poetry->>PyPI: Request packages
    PyPI-->>Poetry: Download packages
    Poetry->>Environment: Install packages
    Poetry->>poetry.lock: Update lock file
    Environment-->>User: Ready to use environment
    
    Note over User,Environment: For updates/adding packages
    User->>Poetry: Run "poetry add package_name"
    Poetry->>PyPI: Request new package
    PyPI-->>Poetry: Download package
    Poetry->>Environment: Install new package
    Poetry->>pyproject.toml: Update dependency list
    Poetry->>poetry.lock: Update lock file
```

Sources: [pyproject.toml:1-49](). [poetry.lock:1-376]().

## Running Jupyter Notebooks

After setting up your environment, you can work with course materials using Jupyter notebooks:

1. Install Jupyter (already included if you used Poetry, Anaconda, or Docker)
2. Clone the [mlcourse.ai repository](https://github.com/Yorko/mlcourse.ai)
3. Run `jupyter-notebook` from the downloaded directory
4. This opens http://localhost:8888/tree in your browser
5. Navigate to the `jupyter_english` folder to access course materials

Alternatively, you can build and browse the entire course as a Jupyter Book:

```bash
jupyter-book build mlcourse_ai_jupyter_book
```

Then open the HTML file at `mlcourse_ai_jupyter_book/_build/html/index.html`

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:72-101]().

## Advanced: Vowpal Wabbit

For advanced topics in the course (particularly Topic 8), you'll need Vowpal Wabbit, an efficient machine learning library optimized for online learning with large datasets.

This library is used for:
- Online learning via stochastic gradient descent
- Feature hashing for high-dimensional sparse data
- Large-scale text classification

Installation varies by platform but is typically done via package managers or building from source.

Sources: [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb:542-597]().

## Additional Resources

For more information about the course and its community:

- The OpenDataScience (ods.ai) community: https://ods.ai/ (discussions in the #mlcourse_ai_eng channel)
- Course YouTube playlist: https://www.youtube.com/watch?v=QKTuw4PNOsU&list=PLVlY_7IJCMJeRfZ68eVfEcu-UcN9BbwiX
- GitHub repository: https://github.com/Yorko/mlcourse.ai

Sources: [mlcourse_ai_jupyter_book/book/extra/resources.md:1-18](). [mlcourse_ai_jupyter_book/book/extra/contributors.md:1-20]().

---

# Page: Jupyter Book Configuration

# Jupyter Book Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlcourse_ai_jupyter_book/CNAME](mlcourse_ai_jupyter_book/CNAME)
- [mlcourse_ai_jupyter_book/_config.yml](mlcourse_ai_jupyter_book/_config.yml)
- [mlcourse_ai_jupyter_book/_toc.yml](mlcourse_ai_jupyter_book/_toc.yml)
- [mlcourse_ai_jupyter_book/prerequisites.html](mlcourse_ai_jupyter_book/prerequisites.html)
- [mlcourse_ai_jupyter_book/rating.html](mlcourse_ai_jupyter_book/rating.html)
- [mlcourse_ai_jupyter_book/roadmap.html](mlcourse_ai_jupyter_book/roadmap.html)

</details>



## Purpose and Scope

This document details how Jupyter Book is configured to structure, build, and present the mlcourse.ai educational content. It covers the configuration files, content organization, and build settings that power the course website. For information about the Python dependencies required to run the course, see [Dependencies and Environment](#2.1), and for Docker containerization, see [Docker Setup](#2.3).

## Overview of Jupyter Book in mlcourse.ai

Jupyter Book is an open-source tool for building publication-quality books and documents from computational material. In mlcourse.ai, it serves as the primary framework for organizing course materials into a coherent, navigable structure.

```mermaid
graph TD
    subgraph "Jupyter Book Configuration"
        A["_config.yml"] --> B["Book Metadata"]
        A --> C["Build Settings"]
        A --> D["HTML/LaTeX Configuration"]
        
        E["_toc.yml"] --> F["Content Structure"]
        E --> G["Navigation Hierarchy"]
        
        H["CNAME"] --> I["Custom Domain"]
        
        J["Redirect Files"] --> K["URL Handling"]
    end
    
    subgraph "Build Process"
        L["Source Files"] --> M["Jupyter Book Builder"]
        A --> M
        E --> M
        M --> N["HTML Output"]
        M --> O["PDF Output (LaTeX)"]
    end
    
    L --> |"Jupyter Notebooks<br>& Markdown Files"| M
```

Sources: [mlcourse_ai_jupyter_book/_config.yml](), [mlcourse_ai_jupyter_book/_toc.yml](), [mlcourse_ai_jupyter_book/CNAME]()

## Core Configuration Files

### _config.yml

The `_config.yml` file is the primary configuration file for Jupyter Book. It contains settings that control the book's appearance, behavior, and build process.

#### Key Configuration Elements

| Section | Purpose | Notable Settings |
|---------|---------|-----------------|
| Metadata | Basic book information | Title, author, copyright, logo |
| Repository | Source code location | URL, branch, path to book |
| Execution | Notebook execution settings | Cache mode, timeout |
| HTML | Web presentation | Favicon, navigation options, analytics |
| LaTeX | PDF generation settings | Engine, target document |
| Sphinx | Additional build configuration | JavaScript files, HTML extras |

Key settings in `_config.yml` include:

- **Title and branding**: Set to "mlcourse.ai" with custom logo [mlcourse_ai_jupyter_book/_config.yml:1-4]()
- **Repository information**: Linking to GitHub repository [mlcourse_ai_jupyter_book/_config.yml:10-13]()
- **Notebook execution**: Configured to cache execution results [mlcourse_ai_jupyter_book/_config.yml:15-17]()
- **HTML options**: Navigation buttons and Google Analytics tracking [mlcourse_ai_jupyter_book/_config.yml:23-29]()
- **External JavaScript**: Includes Patreon button integration [mlcourse_ai_jupyter_book/_config.yml:44-46]()

Sources: [mlcourse_ai_jupyter_book/_config.yml]()

### _toc.yml

The `_toc.yml` file defines the structure and organization of the book's content, establishing the navigation hierarchy and chapter organization.

```mermaid
flowchart TD
    A["Root: book/index"] --> B["Prerequisites Section"]
    A --> C["10 Topic Sections"]
    A --> D["About the Course Section"]
    
    B --> B1["Python"]
    B --> B2["Math"]
    B --> B3["Software & DevOps"]
    B --> B4["Docker"]
    
    C --> T1["Topic 1: Pandas"]
    C --> T2["Topic 2: Visualization"]
    C --> T3["Topic 3: Decision Trees & kNN"]
    C --> T10["Topic 10: Gradient Boosting"]
    
    subgraph "Typical Topic Structure"
        TS1["Introduction"] --> TS2["Main Content"]
        TS2 --> TS3["Video Lecture"]
        TS3 --> TS4["Demo Assignment"]
        TS4 --> TS5["Demo Solution"]
        TS5 --> TS6["Bonus Assignment"]
    end
    
    T1 -.-> TS1
    
    D --> D1["Tutorials"]
    D --> D2["Rating"]
    D --> D3["Resources"]
    D --> D4["Contributors"]
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml]()

#### TOC Structure Elements

- **Format**: Uses the `jb-book` format [mlcourse_ai_jupyter_book/_toc.yml:1]()
- **Root**: Points to the main index file [mlcourse_ai_jupyter_book/_toc.yml:2]()
- **Parts**: Organized into major sections (Prerequisites, Topics 1-10, About) [mlcourse_ai_jupyter_book/_toc.yml:3-174]()
- **Chapters**: Each part contains multiple chapters with file paths and titles
- **Consistent Pattern**: Each topic follows a similar structure with introduction, content, video lecture, assignments and solutions

The `_toc.yml` file creates a hierarchical navigation structure with:
- 1 root document
- 12 major sections (parts)
- ~74 chapters across all sections

Sources: [mlcourse_ai_jupyter_book/_toc.yml]()

## URL Configuration

### Custom Domain

The `CNAME` file contains a single line with "mlcourse.ai" to configure the custom domain for GitHub Pages deployment.

Sources: [mlcourse_ai_jupyter_book/CNAME]()

### URL Redirects

Several HTML redirect files ensure proper URL handling and backward compatibility:

- `rating.html`: Redirects to `book/extra/rating.html` [mlcourse_ai_jupyter_book/rating.html]()
- `prerequisites.html`: Redirects to `book/prereqs/python.html` [mlcourse_ai_jupyter_book/prerequisites.html]()
- `roadmap.html`: Redirects to `book/index.html` [mlcourse_ai_jupyter_book/roadmap.html]()

These redirects help maintain links from external sources and ensure users find the correct content when using older URLs.

Sources: [mlcourse_ai_jupyter_book/rating.html](), [mlcourse_ai_jupyter_book/prerequisites.html](), [mlcourse_ai_jupyter_book/roadmap.html]()

## Build Process

```mermaid
flowchart LR
    subgraph "Source Files"
        A1["Markdown (.md)"]
        A2["Jupyter Notebooks (.ipynb)"]
        A3["Static Assets"]
    end
    
    subgraph "Configuration"
        B1["_config.yml"]
        B2["_toc.yml"]
    end
    
    subgraph "Jupyter Book Build Process"
        C1["Parse Configuration"]
        C2["Process Content"]
        C3["Execute Notebooks"]
        C4["Generate Output"]
    end
    
    subgraph "Output Formats"
        D1["HTML Website"]
        D2["PDF Document"]
    end
    
    A1 --> C2
    A2 --> C3
    A3 --> C4
    B1 --> C1
    B2 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> D1
    C4 --> D2
```

The build process uses the settings in `_config.yml` to control:

1. **Notebook execution**: Configured to cache execution results to improve build time
   ```
   execute:
     execute_notebooks: cache
     timeout: -1
   ```

2. **Output formats**:
   - HTML (primary format) with customized navigation and interactive elements
   - PDF via LaTeX (using xelatex engine)

3. **Interactive elements**:
   - GitHub repository buttons
   - Edit page buttons
   - Issues reporting
   - Analytics tracking

Sources: [mlcourse_ai_jupyter_book/_config.yml:15-17](), [mlcourse_ai_jupyter_book/_config.yml:23-29](), [mlcourse_ai_jupyter_book/_config.yml:35-38]()

## Special Configuration Features

### Notebook Execution Control

The `execute_notebooks: cache` setting with `timeout: -1` configures Jupyter Book to:
1. Execute notebooks during the build process
2. Cache results to avoid re-execution if the notebook hasn't changed
3. Remove the timeout limit for long-running notebooks

This is particularly important for machine learning notebooks that may contain computationally intensive operations.

Sources: [mlcourse_ai_jupyter_book/_config.yml:15-17]()

### External JavaScript Integration

The configuration includes external JavaScript resources:
- RequireJS for modular JavaScript loading
- Patreon button integration for supporting the course

```yaml
sphinx:
  config:
    html_js_files:
      - https://cdnjs.cloudflare.com/ajax/libs/require.js/2.3.4/require.min.js
      - https://c6.patreon.com/becomePatronButton.bundle.js
```

Sources: [mlcourse_ai_jupyter_book/_config.yml:40-46]()

## Summary

The Jupyter Book configuration in mlcourse.ai creates a comprehensive, interactive learning environment by:

1. Organizing content into a logical, hierarchical structure
2. Enabling both web-based (HTML) and offline (PDF) consumption
3. Integrating with external services (GitHub, Google Analytics, Patreon)
4. Providing navigation tools and content discovery features
5. Ensuring backward compatibility through URL redirects

This configuration plays a critical role in delivering the educational content in a structured, accessible format while maintaining the computational aspects of the machine learning course.

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker_files/run_docker_jupyter.sh](docker_files/run_docker_jupyter.sh)
- [docker_files/run_docker_jupyter_windows.cmd](docker_files/run_docker_jupyter_windows.cmd)
- [jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb)
- [mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png](mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png)
- [mlcourse_ai_jupyter_book/book/extra/tutorials.md](mlcourse_ai_jupyter_book/book/extra/tutorials.md)
- [mlcourse_ai_jupyter_book/book/prereqs/docker.md](mlcourse_ai_jupyter_book/book/prereqs/docker.md)

</details>



This document provides detailed instructions for setting up and running the mlcourse.ai course using Docker containers. Docker provides a consistent environment for running the course materials, ensuring all dependencies and libraries are properly installed regardless of your operating system.

## Purpose and Scope

The Docker setup allows you to:
- Run all course notebooks without manually installing dependencies
- Create an isolated environment that won't conflict with your existing Python installations
- Ensure compatibility across different operating systems
- Access a pre-configured Jupyter environment with all required libraries

For information about other installation methods like Poetry or Conda environments, see [Dependencies and Environment](#2.1).

## Docker Overview

```mermaid
flowchart TD
    subgraph "Docker Setup Process"
        A["Install Docker"]
        B["Clone mlcourse.ai Repository"]
        C["Run Docker Script"]
        D["Access Jupyter at localhost:4545"]
        E["Execute Notebooks"]
        
        A --> B --> C --> D --> E
    end
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:9-42]()

## Docker Installation

### Linux and macOS
1. Install [Docker](https://docs.docker.com/engine/installation/)
2. Add your user to the docker group: `sudo usermod -aG docker your_user_name`
3. Install git using your OS package manager

### Windows
**Requirements for Docker for Windows:**
- Windows 10 64bit: Pro, Enterprise, or Education (1607 Anniversary Update, Build 14393 or later)
- Virtualization enabled in BIOS
- At least 4GB of RAM

If your system doesn't meet these requirements, you can use Docker Toolbox as an alternative.

**Docker Toolbox notes:**
- You may need to delete your existing VirtualBox installation
- The repository must be in your home directory (`C:\Users\%username%\mlcourse.ai`)

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:14-42]()

## Container Architecture

```mermaid
flowchart TD
    subgraph "Host System"
        A["Local mlcourse.ai Repository"]
        B["Browser (localhost:4545)"]
    end
    
    subgraph "Docker Container"
        C["Jupyter Notebook Server"]
        D["Pre-installed ML Libraries"]
        E["User Home Directory"]
        
        C --> D
        C --> E
    end
    
    A <-->|"Volume Mapping"| C
    B <-->|"Port Mapping (4545:8888)"| C
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [docker_files/run_docker_jupyter.sh:1-27](), [docker_files/run_docker_jupyter_windows.cmd:1-24]()

## Setting Up and Running

### Step 1: Clone the Repository
```
git clone https://github.com/Yorko/mlcourse.ai
cd mlcourse.ai
```

### Step 2: Run the Docker Container

**Linux/macOS:**
```
bash run_docker_jupyter.sh
```

**Windows:**
```
run_docker_jupyter_windows.cmd
```

These scripts:
1. Pull the latest `festline/mlcourse_ai` Docker image
2. Mount the local repository to `/notebooks` in the container
3. Start Jupyter Notebook on port 4545
4. Configure necessary environment variables

### Step 3: Verify Setup
1. Access Jupyter Notebook at `localhost:4545` (Docker for Windows/Linux/macOS) or at the Docker Machine IP (Docker Toolbox)
2. Navigate to `docker_files` directory
3. Open `check_docker.ipynb`
4. Execute all cells to verify that libraries are installed correctly

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:17-42](), [docker_files/run_docker_jupyter.sh:11-26](), [docker_files/run_docker_jupyter_windows.cmd:7-23]()

## Docker Script Details

### Linux/macOS Script (`run_docker_jupyter.sh`)

This script:
- Accepts an optional parameter to specify a custom Docker image
- Sets custom port (4545)
- Pulls the latest image if no custom image is specified
- Runs container with proper user permissions
- Maps the repository volume and sets up environment variables

Key components:
- Container is removed upon exit (`--rm` flag)
- User's home directory is preserved in `mlcourse.ai/home` folder
- Jupyter is configured with no password or token for easy access

### Windows Script (`run_docker_jupyter_windows.cmd`)

This script:
- Has special handling for Docker Toolbox vs Docker for Windows
- Gets Docker Machine IP for Docker Toolbox users
- Opens the browser automatically in Docker Toolbox setup
- Maps volumes differently based on Docker version

Sources: [docker_files/run_docker_jupyter.sh:1-27](), [docker_files/run_docker_jupyter_windows.cmd:1-24]()

## Repository Structure in Docker

| Host Path | Container Path | Purpose |
|-----------|---------------|---------|
| `./` (repository root) | `/notebooks` | Main course materials |
| `./home` | `/notebooks/home` | Persistent user files and pip packages |

## Docker Tips and Useful Commands

- Docker containers need significant disk space (~6GB for mlcourse.ai image)
- Use `git pull` to update your local repository
- When working with notebooks, duplicate them first to avoid conflicts

### Useful Docker Commands:
- `docker ps` – List all running containers
- `docker stop $(docker ps -a -q)` – Stop all containers
- `docker rm $(docker ps -a -q)` – Remove all containers
- `docker images` - List all Docker images
- `docker rmi <image_id>` – Remove a Docker image

### Customization:
- Install additional packages with `pip install --user your_new_package` in notebook
- Packages will persist in the `home` folder
- You can modify `docker_files/Dockerfile` and build a custom image

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:43-57]()

## Troubleshooting

### Windows Toolbox Users
- Repository must be in `C:\Users\%username%\mlcourse.ai`
- Use Ctrl-C to shut down properly (closing window may leave container running)
- Browser may not launch automatically in IE/Edge - use Chrome or Firefox instead

### Permission Issues
- Linux/macOS: The script runs Docker with your user ID to avoid permission problems
- If you still encounter permission issues, check the owner of files created by Docker

Sources: [docker_files/run_docker_jupyter_windows.cmd:2-5](), [mlcourse_ai_jupyter_book/book/prereqs/docker.md:34-41]()

---

# Page: Course Content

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

# Page: Topics and Modules

# Topics and Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yaspellerrc.json](.yaspellerrc.json)
- [README.md](README.md)
- [jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb)
- [mlcourse_ai_jupyter_book/CNAME](mlcourse_ai_jupyter_book/CNAME)
- [mlcourse_ai_jupyter_book/_config.yml](mlcourse_ai_jupyter_book/_config.yml)
- [mlcourse_ai_jupyter_book/_static/img/topic01/df_and_series.png](mlcourse_ai_jupyter_book/_static/img/topic01/df_and_series.png)
- [mlcourse_ai_jupyter_book/_static/img/topic01/no_ml_meme.jpg](mlcourse_ai_jupyter_book/_static/img/topic01/no_ml_meme.jpg)
- [mlcourse_ai_jupyter_book/_static/img/topic01/pandas.jpg](mlcourse_ai_jupyter_book/_static/img/topic01/pandas.jpg)
- [mlcourse_ai_jupyter_book/_toc.yml](mlcourse_ai_jupyter_book/_toc.yml)
- [mlcourse_ai_jupyter_book/book/index.md](mlcourse_ai_jupyter_book/book/index.md)
- [mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md](mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md)
- [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md](mlcourse_ai_jupyter_book/book/topic01/videolecture01.md)
- [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md](mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md)
- [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](mlcourse_ai_jupyter_book/book/topic02/videolecture02.md)
- [mlcourse_ai_jupyter_book/prerequisites.html](mlcourse_ai_jupyter_book/prerequisites.html)
- [mlcourse_ai_jupyter_book/rating.html](mlcourse_ai_jupyter_book/rating.html)
- [mlcourse_ai_jupyter_book/roadmap.html](mlcourse_ai_jupyter_book/roadmap.html)

</details>



This document outlines the 10 main topics covered in the mlcourse.ai open machine learning course and their organization into learning modules. For information about prerequisites required before starting these topics, see [Prerequisites](#3.3).

## Course Content Structure

The mlcourse.ai course is structured into 10 main topics that follow a logical progression from basic data analysis to advanced machine learning techniques. Each topic builds on concepts introduced in previous sections.

```mermaid
flowchart TD
    subgraph "Data Analysis Fundamentals"
        T1["Topic 1: Pandas EDA"]
        T2["Topic 2: Visualization"]
    end
    
    subgraph "Basic Machine Learning"
        T3["Topic 3: Decision Trees & kNN"]
        T4["Topic 4: Linear Models"]
    end
    
    subgraph "Advanced Techniques"
        T5["Topic 5: Random Forest"]
        T6["Topic 6: Feature Engineering"]
        T7["Topic 7: Unsupervised Learning"]
    end
    
    subgraph "Specialized Topics"
        T8["Topic 8: Vowpal Wabbit & SGD"]
        T9["Topic 9: Time Series"]
        T10["Topic 10: Gradient Boosting"]
    end
    
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T7
    T7 --> T8
    T8 --> T9
    T9 --> T10
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

## Topic Module Organization

Each topic in the course follows a consistent organizational structure, making the learning experience uniform throughout the course. This modular organization helps learners understand theory before applying it in practical assignments.

```mermaid
flowchart LR
    subgraph "Topic Structure"
        M1["Introduction<br>(topic0X_intro.md)"]
        M2["Main Content<br>(topic0X_content.md)"]
        M3["Videolecture<br>(videolecture0X.md)"]
        M4["Assignments"]
    end
    
    M4 --> A1["Demo Assignment<br>(assignment0X_task.md)"]
    M4 --> A2["Demo Solution<br>(assignment0X_solution.md)"]
    M4 --> A3["Bonus Assignment<br>(bonus_assignment0X.md)"]
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md]()

## Main Topics Overview

### Topic 1: Exploratory Data Analysis with Pandas

This initial topic introduces essential Pandas methods for preliminary data analysis, forming the foundation for all subsequent topics. Students learn how to manipulate, clean, and explore datasets using Pandas.

**Content Structure:**
- Introduction: Overview of EDA with Pandas
- Main Content: Exploratory data analysis techniques with the Pandas library
- Videolecture: "Pandas & Data Analysis"
- Assignments: 
  - Demo: Analysis of the UCI "Adult" dataset
  - Bonus: Olympic Games history data analysis

**Key Files:**
- `book/topic01/topic01_intro.md`
- `book/topic01/topic01_pandas_data_analysis.md`
- `book/topic01/videolecture01.md`
- `book/topic01/assignment01_pandas_uci_adult.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md](), [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md]()

### Topic 2: Visual Data Analysis with Python

This topic focuses on data visualization techniques using various Python libraries. Students learn to create informative visualizations to better understand patterns in data.

**Content Structure:**
- Introduction: Overview of visual data analysis
- Main Content: Visual analysis techniques with Matplotlib, Seaborn, and Plotly
- Videolecture: "Visualization"
- Assignments:
  - Demo: Analyzing cardiovascular disease data
  - Bonus: Visual analysis of flight delays

**Key Files:**
- `book/topic02/topic02_intro.md`
- `book/topic02/topic02_visual_data_analysis.md`
- `book/topic02/topic02_additional_seaborn_matplotlib_plotly.md`
- `book/topic02/videolecture02.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](), [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md]()

### Topic 3: Classification, Decision Trees and k-Nearest Neighbors

This topic introduces fundamental classification algorithms, focusing on Decision Trees and k-Nearest Neighbors (kNN). It covers both theoretical foundations and practical implementations.

**Content Structure:**
- Introduction: Overview of classification algorithms
- Main Content: Decision trees and kNN theory and implementation
- Videolecture: Theory and practice of decision trees
- Assignments:
  - Demo: Implementing decision trees on toy and real datasets
  - Bonus: Advanced decision tree applications

**Key Files:**
- `book/topic03/topic03_intro.md`
- `book/topic03/topic03_decision_trees_kNN.md`
- `book/topic03/videolecture03.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 4: Linear Classification and Regression

This topic covers linear models for both classification and regression tasks, including ordinary least squares, logistic regression, and regularization techniques.

**Content Structure:**
- Introduction: Overview of linear models
- Main Content:
  - Ordinary Least Squares
  - Linear classification
  - Regularization
  - Logistic regression applications and limitations
  - Validation and learning curves
- Videolecture: Theoretical foundations and practical applications
- Assignments:
  - Demo: Regression analysis of wine data
  - Bonus: "Alice" competition with logistic regression

**Key Files:**
- `book/topic04/topic04_intro.md`
- `book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md`
- `book/topic04/topic4_linear_models_part2_logit_likelihood_learning.md`
- `book/topic04/topic4_linear_models_part3_regul_example.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 5: Bagging and Random Forest

This topic explores ensemble learning methods, particularly bagging and Random Forests. It demonstrates how combining multiple models improves predictive performance.

**Content Structure:**
- Introduction: Overview of ensemble methods
- Main Content:
  - Bagging principles
  - Random Forest algorithm
  - Feature importance evaluation
- Videolecture: Ensemble methods and evaluation metrics
- Assignments:
  - Demo: Credit scoring with logistic regression and Random Forest
  - Bonus: Advanced ensemble techniques

**Key Files:**
- `book/topic05/topic05_intro.md`
- `book/topic05/topic5_part1_bagging.md`
- `book/topic05/topic5_part2_random_forest.md`
- `book/topic05/topic5_part3_feature_importance.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 6: Feature Engineering and Feature Selection

This critical topic covers techniques for creating, transforming, and selecting features to improve model performance. It demonstrates how proper feature engineering can often be more important than algorithm selection.

**Content Structure:**
- Introduction: Overview of feature engineering
- Main Content: Feature creation, transformation, and selection methods
- Assignments:
  - Demo: Feature engineering techniques
  - Bonus: "Medium" competition with feature engineering focus

**Key Files:**
- `book/topic06/topic06_intro.md`
- `book/topic06/topic6_feature_engineering_feature_selection.md`
- `book/topic06/demo_assignment06.md`
- `book/topic06/bonus_assignment06.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 7: Unsupervised Learning: PCA and Clustering

This topic covers unsupervised learning techniques, focusing on dimensionality reduction with Principal Component Analysis (PCA) and cluster analysis with various algorithms.

**Content Structure:**
- Introduction: Overview of unsupervised learning
- Main Content: PCA and clustering algorithms
- Videolecture: PCA and clustering methods
- Assignments:
  - Demo: Implementing unsupervised learning techniques
  - Bonus: Advanced unsupervised learning applications

**Key Files:**
- `book/topic07/topic07_intro.md`
- `book/topic07/topic7_pca_clustering.md`
- `book/topic07/videolecture07.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 8: Vowpal Wabbit: Learning with Gigabytes of Data

This specialized topic covers Vowpal Wabbit, an efficient learning algorithm for large datasets. It explores online learning, hashing tricks, and stochastic gradient descent for big data applications.

**Content Structure:**
- Introduction: Overview of large-scale learning challenges
- Main Content: Vowpal Wabbit, SGD, and hashing techniques
- Videolecture: Stochastic Gradient Descent implementation
- Assignments:
  - Demo: Implementing an SGD regressor
  - Bonus: Advanced online learning techniques

**Key Files:**
- `book/topic08/topic08_intro.md`
- `book/topic08/topic08_sgd_hashing_vowpal_wabbit.md`
- `book/topic08/videolecture08.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 9: Time Series Analysis with Python

This topic covers time series analysis techniques, from classical approaches to modern forecasting tools like Facebook Prophet.

**Content Structure:**
- Introduction: Overview of time series challenges
- Main Content:
  - Time series analysis in Python
  - Forecasting with Facebook Prophet
- Videolecture: Time series analysis techniques
- Assignments:
  - Demo: Time series analysis practice
  - Bonus: Advanced time series forecasting

**Key Files:**
- `book/topic09/topic09_intro.md`
- `book/topic09/topic9_part1_time_series_python.md`
- `book/topic09/topic9_part2_facebook_prophet.md`
- `book/topic09/videolecture09.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

### Topic 10: Gradient Boosting

The final topic covers gradient boosting, one of the most powerful machine learning techniques currently in use. It explores how boosting algorithms combine weak learners to create highly accurate models.

**Content Structure:**
- Introduction: Overview of gradient boosting
- Main Content: Gradient boosting theory and implementation
- Videolecture: Basic and advanced gradient boosting concepts
- Assignments:
  - Demo: Flight delays prediction with gradient boosting
  - Bonus: Implementation of gradient boosting from scratch

**Key Files:**
- `book/topic10/topic10_intro.md`
- `book/topic10/topic10_gradient_boosting.md`
- `book/topic10/videolecture10.md`
- `book/topic10/assignment10_flight_delays_kaggle.md`

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [README.md]()

## Content File Organization

The course content is organized in a structured directory hierarchy within the repository. Understanding this organization helps navigate the materials efficiently.

```mermaid
flowchart TD
    subgraph "Repository Structure"
        root["mlcourse.ai"]
        jupyter_book["mlcourse_ai_jupyter_book"]
        book["book/"]
        config["_config.yml<br>_toc.yml"]
        
        root --> jupyter_book
        jupyter_book --> book
        jupyter_book --> config
        
        book --> prereqs["prereqs/"]
        book --> topic01["topic01/"]
        book --> topic02["topic02/"]
        book --> dots["..."]
        book --> topic10["topic10/"]
        book --> extra["extra/"]
        
        topic01 --> intro01["topic01_intro.md"]
        topic01 --> content01["topic01_pandas_data_analysis.md"]
        topic01 --> video01["videolecture01.md"]
        topic01 --> assign01["assignment01_pandas_uci_adult.md"]
        topic01 --> sol01["assignment01_pandas_uci_adult_solution.md"]
        topic01 --> bonus01["bonus_assignment01_pandas_olympics.md"]
    end
```

Sources: [mlcourse_ai_jupyter_book/_toc.yml](), [mlcourse_ai_jupyter_book/book/index.md]()

## Learning Experience and Progression

The topics in mlcourse.ai are designed to be taken sequentially, with each building upon knowledge gained in previous topics. Each topic follows a similar learning path:

1. **Introduction**: Read the topic introduction to understand scope and objectives
2. **Main Content**: Study the core material, often split into multiple articles
3. **Videolecture**: Watch the accompanying lecture for visual explanation
4. **Assignments**: Apply knowledge through guided practice
   - Demo assignments provide structured practice with solutions
   - Bonus assignments offer more challenging problems (available with premium access)

```mermaid
flowchart LR
    subgraph "Topic Learning Path"
        direction LR
        S1["Read Introduction"] --> S2["Study Main Content"]
        S2 --> S3["Watch Videolecture"]
        S3 --> S4["Complete Demo Assignment"]
        S4 --> S5["Check Solution"]
        S5 --> S6["Tackle Bonus Assignment"]
    end
```

Sources: [README.md](), [mlcourse_ai_jupyter_book/book/index.md]()

## Content Delivery Formats

The course materials are available in multiple formats to accommodate different learning preferences:

| Format | Description | Access |
|--------|-------------|--------|
| Jupyter Book | Interactive web-based version | Main site at mlcourse.ai |
| Jupyter Notebooks | Downloadable notebooks | From each page or GitHub repository |
| Articles | Text versions of content | Medium.com (English), Habr.com (Russian) |
| Video Lectures | Recorded presentations | YouTube playlist |
| Markdown | Raw content files | GitHub repository |

Each topic's content is consistently structured across these formats, allowing learners to choose their preferred medium while maintaining a coherent learning experience.

Sources: [README.md](), [mlcourse_ai_jupyter_book/book/index.md]()

---

# Page: Assignments and Evaluation

# Assignments and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_english/assignments_demo/assignment01_pandas_uci_adult_solution.ipynb](jupyter_english/assignments_demo/assignment01_pandas_uci_adult_solution.ipynb)
- [jupyter_english/topic09_time_series/topic9_part1_time_series_python.ipynb](jupyter_english/topic09_time_series/topic9_part1_time_series_python.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md](mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md)
- [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult_solution.md](mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult_solution.md)
- [mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data.md](mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data.md)
- [mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data_solution.md](mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data_solution.md)
- [mlcourse_ai_jupyter_book/book/topic04/bonus_assignment04_alice_baselines.md](mlcourse_ai_jupyter_book/book/topic04/bonus_assignment04_alice_baselines.md)
- [mlcourse_ai_jupyter_book/book/topic06/bonus_assignment06.md](mlcourse_ai_jupyter_book/book/topic06/bonus_assignment06.md)
- [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning.md](mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning.md)
- [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning_solution.md](mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning_solution.md)
- [mlcourse_ai_jupyter_book/book/topic08/bonus_assignment08.md](mlcourse_ai_jupyter_book/book/topic08/bonus_assignment08.md)
- [mlcourse_ai_jupyter_book/book/topic08/videolecture08.md](mlcourse_ai_jupyter_book/book/topic08/videolecture08.md)
- [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md](mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md)
- [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md](mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md)

</details>



This page provides a comprehensive overview of the assignment system, submission process, and evaluation criteria used in the mlcourse.ai course. Understanding how assignments are structured and evaluated is crucial for participants to track their progress and succeed in the course.

For information about course prerequisites, please see [Prerequisites](3.3). For details on setting up your environment, refer to [Software Requirements](2.1).

## Types of Assignments

The course features three main types of assignments that serve different learning purposes:

```mermaid
graph TD
    A["Assignments in mlcourse.ai"] --> B["Regular Assignments"]
    A --> C["Demo Assignments"]
    A --> D["Bonus Assignments"]
    
    B --> B1["Topic-specific exercises"]
    B --> B2["Accessible to all participants"]
    
    C --> C1["Same as regular assignments<br>but with solutions"]
    C --> C2["For practice and self-assessment"]
    
    D --> D1["Advanced challenges"]
    D --> D2["Requires Patreon/Boosty contribution"]
```

### Regular Assignments

These assignments cover core topics and allow students to practice methods and models learned in lectures. Each topic typically has an associated assignment with practical tasks. Examples include:

- Assignment #1: Exploratory data analysis with Pandas
- Assignment #2: Analyzing cardiovascular disease data
- Assignment #7: Unsupervised learning
- Assignment #9: Time series analysis

Sources: [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md](), [mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data.md](), [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning.md](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md]()

### Demo Assignments

Demo assignments are essentially the same as regular assignments but include complete solutions. They serve as examples of what to expect in regular assignments and allow for self-assessment. Examples include:

- Assignment #1 (demo): Exploratory data analysis with Pandas
- Assignment #7 (demo): Unsupervised learning
- Assignment #9 (demo): Time series analysis

Sources: [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult_solution.md](), [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning_solution.md](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md]()

### Bonus Assignments

Bonus assignments offer more advanced challenges and provide an opportunity to delve deeper into specific topics. They're available to participants who make a contribution via Patreon or Boosty. Examples include:

- Bonus Assignment #4: Beating baselines in the "Alice" Kaggle competition
- Bonus Assignment #6: Beating baselines in "How good is your Medium article?" competition
- Bonus Assignment #8: Stochastic gradient descent for classification and regression

Sources: [mlcourse_ai_jupyter_book/book/topic04/bonus_assignment04_alice_baselines.md](), [mlcourse_ai_jupyter_book/book/topic06/bonus_assignment06.md](), [mlcourse_ai_jupyter_book/book/topic08/bonus_assignment08.md]()

## Assignment Structure

All assignments in mlcourse.ai follow a consistent structure designed to guide the learning process:

```mermaid
graph TD
    subgraph "Assignment Structure"
        A["Assignment Notebook"] --> B["Title and Header"]
        A --> C["Problem Statement"]
        A --> D["Data Description"]
        A --> E["Tasks with Code Blocks"]
        A --> F["Questions"]
        A --> G["Submission Instructions"]
    end
    
    subgraph "Implementation Details"
        E --> H["Code cells with<br>'# Your code here'"]
        F --> I["Multiple-choice questions<br>with answer options"]
        G --> J["Link to submission form"]
    end
    
    subgraph "Jupyter Notebook Components"
        A --> K["Markdown cells for instructions"]
        A --> L["Code cells for implementation"]
        L --> M["import pandas as pd"]
        L --> N["import numpy as np"]
        L --> O["import matplotlib.pyplot as plt"]
    end
```

### Title and Header

Each assignment begins with a title indicating the assignment number, type, and topic. For example:
```
# Assignment #1 (demo). Exploratory data analysis with Pandas
```

### Problem Statement

The problem statement contextualizes the assignment, describing the dataset and goals. For example, from Assignment #1:
```
In this task, you should use Pandas to answer a few questions about the Adult dataset.
```

### Data Description

Assignments provide detailed information about the dataset, including features and their descriptions. For example, from Assignment #2 (Cardiovascular Disease Data):

```
| Feature | Variable Type | Variable      | Value Type |
|---------|--------------|---------------|------------|
| Age | Objective Feature | age | int (days) |
| Height | Objective Feature | height | int (cm) |
| Weight | Objective Feature | weight | float (kg) |
```

### Tasks with Code Blocks

Assignments include code blocks where participants need to write solutions. These typically have placeholders like:

```python
# Your code here
```

In the assignment notebooks, these are typically set up with all necessary imports and data loading already provided, followed by task-specific code cells that need to be completed.

### Questions

Each assignment includes multiple-choice questions based on the completed tasks. For example, from Assignment #2:

```
**Question 1.1. (1 point). How many men and women are present in this dataset?**

1. 45530 women and 24470 men
2. 45530 men and 24470 women
3. 45470 women and 24530 men
4. 45470 men and 24530 women
```

### Submission Instructions

Instructions for submitting answers are provided, typically through a web form:
```
Choose the answers in the web form: https://docs.google.com/forms/d/...
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md](), [mlcourse_ai_jupyter_book/book/topic02/assignment02_analyzing_cardiovascular_desease_data.md](), [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning.md](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md]()

## Submission Process

The submission workflow follows these steps:

```mermaid
sequenceDiagram
    participant Student
    participant Assignment as Assignment Notebook
    participant WebForm as Google Form
    participant Evaluation as Evaluation System
    participant Leaderboard

    Student->>Assignment: 1. Reads instructions
    Student->>Assignment: 2. Writes code solutions
    Student->>Assignment: 3. Runs analysis
    Student->>Assignment: 4. Determines answers
    Student->>WebForm: 5. Submits answers
    WebForm->>Evaluation: 6. Processes submission
    Evaluation->>Student: 7. Provides score/feedback
    Evaluation->>Leaderboard: 8. Updates rating
    Leaderboard->>Student: 9. Shows current standing
```

1. **Code Implementation**: Participants write code in the provided Jupyter notebook to solve the tasks.
2. **Analysis**: Running the code and analyzing results to determine the correct answers.
3. **Answer Selection**: Identifying the correct multiple-choice answers based on code output.
4. **Submission**: Submitting answers through the provided Google Form link.
5. **Verification**: The system checks the submitted answers against the correct solutions.
6. **Feedback**: Participants receive a score based on their answers, which contributes to their overall rating.

Sources: [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md:27-28](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md:27-28](), [mlcourse_ai_jupyter_book/book/topic07/assignment07_unsupervised_learning.md:31-32]()

## Evaluation System

The evaluation system in mlcourse.ai is based on a comprehensive rating calculated from various course activities:

```mermaid
graph TD
    subgraph "Rating Components"
        A["Course Rating"] -->|Based on| B["Assignment Performance"]
        A -->|Based on| C["Competition Results"]
        A -->|Based on| D["Community Contributions"]
        A -->|Based on| E["Individual Projects"]
    end
    
    subgraph "Rating Impact"
        A -->|Determines| F["Leaderboard Position"]
        F -->|Recognizes| G["Top Performers"]
        G -->|Listed on| H["Rating Page"]
    end
    
    subgraph "Assignment Assessment"
        B -->|Evaluated through| I["Multiple-Choice Questions"]
        I -->|Using| J["Google Forms"]
        J -->|Produces| K["Assignment Score"]
        K -->|Contributes to| A
    end
```

### Rating Calculation

The rating is calculated based on:
1. **Assignment Performance**: Correctness of answers in regular assignments.
2. **Bonus Assignments**: Completion and performance in bonus assignments.
3. **Competitions**: Participation and rankings in associated competitions.
4. **Contributions**: Writing tutorials or completing individual projects.

### Leaderboard and Recognition

The course maintains a leaderboard that ranks participants based on their overall rating. Top performers from each course session are recognized on the [Rating](5.2) page, which lists:

- Top-100 performers of the 6th session (Fall 2019)
- Top-100 performers of the 5th session (Spring 2019)
- Top-100 performers of the 4th session (Fall 2018)
- Top-10 performers of the 3rd session in English (Spring 2018)
- Top-100 performers of the 3rd session in Russian (Spring 2018)

This recognition system motivates participants and creates a competitive learning environment.

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md]()

## Resources for Assignments

To successfully complete assignments, participants need the following resources:

```mermaid
graph TD
    subgraph "Technical Stack"
        A["Assignment Environment"] -->|Requires| B["Python Setup"]
        A -->|Requires| C["Jupyter Notebook"]
        A -->|Requires| D["Required Libraries"]
        
        B -->|Options| E["Anaconda"]
        B -->|Options| F["Poetry"]
        B -->|Options| G["Docker"]
        B -->|Options| H["Cloud Platforms"]
        
        D -->|Core| I["pandas"]
        D -->|Core| J["numpy"]
        D -->|Core| K["matplotlib/seaborn"]
        D -->|Core| L["scikit-learn"]
        D -->|Specialized| M["Prophet"]
        D -->|Specialized| N["Vowpal Wabbit"]
        
        H -->|Includes| O["Kaggle Notebooks"]
        H -->|Includes| P["Azure ML"]
    end
```

### Python Environment

Participants can set up their environment using:
- **Anaconda**: A popular distribution with most required packages pre-installed
- **Poetry**: Package management using the provided `pyproject.toml` file
- **Docker**: Containerized environment using provided Docker configuration
- **Cloud Platforms**: Kaggle Notebooks or Azure ML to avoid local setup

### Required Libraries

The specific libraries required depend on the assignment topic:
- **Data Analysis**: `pandas`, `numpy`
- **Visualization**: `matplotlib`, `seaborn`
- **Machine Learning**: `scikit-learn`, `xgboost`
- **Time Series**: `statsmodels`, `prophet`
- **Large-Scale Learning**: `vowpal_wabbit`

### Jupyter Notebook

Most assignments are designed to be completed in Jupyter notebooks, which allow for a combination of code, visualizations, and explanatory text.

For detailed environment setup instructions, refer to [Software Requirements](2.1) and [Docker Setup](2.3).

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md]()

## Course Session Structure

The course is organized into sessions, each with its own set of assignments, deadlines, and leaderboard:

| Session | Duration | Assignments | Platform |
|---------|----------|-------------|----------|
| 6th session | Sept 2 - Nov 23, 2019 | Regular + Bonus | mlcourse.ai |
| 5th session | Feb 6 - Apr 26, 2019 | Regular + Bonus | mlcourse.ai |
| 4th session | Oct 14 - Dec 21, 2018 | Regular + Bonus | mlcourse.ai |
| 3rd session (EN) | Feb 6 - Apr 27, 2018 | Regular + Kaggle | mlcourse.ai |
| 3rd session (RU) | Feb-Apr 2018 | Regular + Kaggle | mlcourse.ai |

At the end of each session, top performers are recognized on the [Rating](5.2) page, with approximately 100 participants featured for each session.

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:11-342]()

## Community Aspect

The assignment and evaluation system is integrated with the OpenDataScience (ODS) community:

1. **Discussion Channels**: Participants can discuss assignments in the `#mlcourse_ai_eng` channel on ODS.ai or in Matrix.
2. **Peer Learning**: The leaderboard and rating system promote healthy competition and peer learning.
3. **Contributions**: Participants can contribute to the course by writing tutorials or suggesting improvements.

Sources: [mlcourse_ai_jupyter_book/book/extra/resources.md:11-12](), [mlcourse_ai_jupyter_book/book/extra/contributors.md]()

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png](mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png)
- [mlcourse_ai_jupyter_book/_static/img/intro_running_jupyter.png](mlcourse_ai_jupyter_book/_static/img/intro_running_jupyter.png)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/extra/tutorials.md](mlcourse_ai_jupyter_book/book/extra/tutorials.md)
- [mlcourse_ai_jupyter_book/book/ignore/assignment04_sarcasm_detection_with_logit.md](mlcourse_ai_jupyter_book/book/ignore/assignment04_sarcasm_detection_with_logit.md)
- [mlcourse_ai_jupyter_book/book/ignore/assignment04_sarcasm_detection_with_logit_solution.md](mlcourse_ai_jupyter_book/book/ignore/assignment04_sarcasm_detection_with_logit_solution.md)
- [mlcourse_ai_jupyter_book/book/prereqs/docker.md](mlcourse_ai_jupyter_book/book/prereqs/docker.md)
- [mlcourse_ai_jupyter_book/book/prereqs/math.md](mlcourse_ai_jupyter_book/book/prereqs/math.md)
- [mlcourse_ai_jupyter_book/book/prereqs/python.md](mlcourse_ai_jupyter_book/book/prereqs/python.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)

</details>



This page outlines the knowledge and technical setup required for participants of the mlcourse.ai course. Before diving into machine learning concepts and practical assignments, it's important to ensure you have the necessary foundational skills and tools properly installed.

## Overview of Prerequisites

The prerequisites for mlcourse.ai can be divided into two main categories: knowledge prerequisites (what you should know) and technical prerequisites (what tools you need). These prerequisites ensure you can focus on learning machine learning concepts rather than struggling with basic programming or environment issues.

```mermaid
flowchart TD
    subgraph "Knowledge Prerequisites"
        A["Python Programming"]
        B["Mathematics"]
        B1["Calculus"]
        B2["Linear Algebra"]
        B3["Probability & Statistics"]
        B --> B1
        B --> B2
        B --> B3
    end
    
    subgraph "Technical Prerequisites"
        C["Environment Setup"]
        D["Version Control (Git)"]
        E["Command Line (Bash)"]
        F["Jupyter"]
        
        C1["Cloud Options"]
        C2["Local Setup"]
        C3["Docker"]
        
        C --> C1
        C --> C2
        C --> C3
        
        F1["Jupyter Notebooks"]
        F2["Jupyter Book"]
        F --> F1
        F --> F2
    end
    
    ML["Machine Learning Course"] --> "Knowledge Prerequisites"
    ML --> "Technical Prerequisites"
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/python.md], [mlcourse_ai_jupyter_book/book/prereqs/math.md], [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md], [mlcourse_ai_jupyter_book/book/prereqs/docker.md]

## Knowledge Prerequisites

### Python Programming

Basic fluency in Python programming is essential for this course. You should be comfortable with:

- Writing functions, loops, and conditional statements
- Working with Python data structures (lists, dictionaries, sets)
- Creating and using classes (object-oriented programming)
- Understanding of Python libraries commonly used in data science (NumPy, Pandas)

Completing basic Python tutorials on platforms like DataQuest, DataCamp, or CodeAcademy should provide sufficient background, but more comprehensive knowledge is encouraged as you'll need to implement machine learning algorithms from scratch in some assignments.

Below is an example of the level of Python code you should be comfortable reading and writing:

```python
class SGDClassifier:
    def __init__(self, loss='log', penalty='l2', alpha=0.0001, 
                 max_iter=1000, tol=1e-3, random_state=0):
        self.loss = loss
        self.penalty = penalty
        self.alpha = alpha
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
    
    def fit(self, X, y):
        # Implementation of stochastic gradient descent
        pass
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/python.md]

### Mathematics

Knowledge of fundamental mathematical concepts is crucial for understanding machine learning algorithms. The course assumes familiarity with:

- **Calculus**: Derivatives, gradients, partial derivatives, chain rule
- **Linear Algebra**: Vectors, matrices, operations, eigenvalues/vectors
- **Probability Theory**: Random variables, probability distributions, expectation
- **Statistics**: Statistical measures, hypothesis testing, confidence intervals

You should be comfortable with mathematical expressions like the following:

$$w^{(t+1)} = w^{(t)} - \eta \nabla_w L(w)$$

Where mathematical notation uses concepts like gradients, vectors, and iterative optimization.

Recommended resources for brushing up on these topics include Part I of the ["Deep Learning" book](http://www.deeplearningbook.org/) or ["Mathematics for Machine Learning"](https://mml-book.github.io/).

Sources: [mlcourse_ai_jupyter_book/book/prereqs/math.md]

## Technical Prerequisites

```mermaid
flowchart TD
    subgraph "Environment Setup Options"
        Cloud["Cloud Environment"]
        Local["Local Environment"]
        Docker["Docker Container"]
        
        Cloud --> Kaggle["Kaggle Notebooks"]
        Cloud --> Azure["Azure ML"]
        
        Local --> Poetry["Poetry Package Manager"]
        Local --> Anaconda["Anaconda Distribution"]
        
        Docker --> DockerImage["Docker Image: festline/mlcourse_ai"]
    end
    
    subgraph "Essential Tools"
        Git["Git & GitHub"]
        Bash["Bash/Command Line"]
        Jupyter["Jupyter Tools"]
        
        Jupyter --> JupyterNB["Jupyter Notebooks"]
        Jupyter --> JupyterBook["Jupyter Book"]
    end
    
    subgraph "Required Packages"
        Core["Core Libraries"]
        ML["ML Libraries"]
        Extra["Additional Tools"]
        
        Core --> NumPy["NumPy"]
        Core --> Pandas["Pandas"]
        Core --> Matplotlib["Matplotlib/Seaborn"]
        
        ML --> ScikitLearn["Scikit-learn"]
        ML --> XGBoost["XGBoost"]
        ML --> VWab["Vowpal Wabbit"]
        
        Extra --> Git_tools["Git tools"]
        Extra --> JupyterTools["Jupyter tools"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md], [mlcourse_ai_jupyter_book/book/prereqs/docker.md]

### Git, Bash, and Command Line

Familiarity with version control and command line utilities is highly recommended:

- **Git**: Understanding basic Git operations (clone, pull, commit, push) and GitHub workflow
- **Bash/Command Line**: Comfort with basic UNIX commands (`cd`, `ls`, `grep`, `cat`, etc.)

Resources for learning Git include [Learn git branching](https://learngitbranching.js.org/) and [GitHowTo](https://githowto.com/).

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:19-22]

### Environment Setup Options

You have several options for setting up your learning environment:

| Setup Option | Pros | Cons | Recommended For |
|--------------|------|------|-----------------|
| **Kaggle/Azure ML** | No local setup needed, browser-based | Limited dataset uploads, internet required | Beginners, quick start |
| **Anaconda/Poetry** | Full control over local environment | More setup time required, potential compatibility issues | Intermediate users |
| **Docker** | Identical environment to course instructors | Requires Docker knowledge, higher system requirements | Advanced users, ensuring reproducibility |

#### Cloud-Based: Kaggle Notebooks or Azure ML

The easiest way to start working with course materials is to use cloud-based environments like Kaggle:

1. Visit the Kaggle Dataset [mlcourse.ai](https://www.kaggle.com/kashnitsky/mlcourse)
2. Fork notebooks (preferably keeping them private)
3. Run the notebooks directly in your browser with all needed packages pre-installed

This option requires no local installations, but uploading additional datasets may be inconvenient.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:32-35]

#### Local Setup: Anaconda or Poetry

For a local environment, you can use either Anaconda or Poetry:

**Anaconda Option:**
1. Install [Anaconda 3](https://www.anaconda.com/download/)
2. Additional packages like XGBoost, Vowpal Wabbit, and Graphviz need to be installed separately

**Poetry Option:**
1. Install Poetry:
   ```
   curl -sSL https://raw.githubusercontent.com/python-poetry/poetry/master/get-poetry.py | python -
   ```
2. Install dependencies from the pyproject.toml file:
   ```
   poetry install
   ```

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:36-62]

#### Docker Option

For those comfortable with Docker, a pre-configured environment is available:

1. Install [Docker](https://docs.docker.com/engine/installation/)
2. Clone the [mlcourse.ai repository](https://github.com/Yorko/mlcourse.ai)
3. Run the Docker container using the provided scripts:
   - Linux/macOS: `bash run_docker_jupyter.sh`
   - Windows: `run_docker_jupyter_windows.cmd`
4. Access Jupyter at `localhost:4545` (or the specified address for Docker Toolbox)

The Docker container includes all required libraries and dependencies pre-installed.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:12-41]

### Jupyter Environments

#### Jupyter Notebooks

Jupyter Notebooks are the primary way of working with course materials, allowing you to mix code, text, and visualizations in one document:

1. Install Jupyter (included with Anaconda or through Poetry)
2. Clone the course repository
3. Run `jupyter-notebook` from the downloaded directory
4. Navigate to the relevant notebook files

To test your setup, run sample notebooks to ensure all libraries are properly installed.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:70-86]

#### Jupyter Book

The mlcourse.ai website is built as a Jupyter Book, containing executable content that you can download and run locally:

1. To build the entire book locally:
   ```
   jupyter-book build mlcourse_ai_jupyter_book
   ```
2. Access the content at `mlcourse_ai_jupyter_book/_build/html/index.html`

You can also download any page from the mlcourse.ai website as a Jupyter Notebook by clicking the download button at the top of each page.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:86-105]

## Required Libraries and Packages

The course uses several Python libraries that should be installed in your environment:

| Category | Packages | Usage |
|----------|----------|-------|
| **Core Data Science** | NumPy, Pandas, Matplotlib, Seaborn | Data manipulation and visualization |
| **Machine Learning** | scikit-learn, XGBoost, LightGBM (optional), CatBoost (optional) | Building and evaluating models |
| **Special Topics** | Vowpal Wabbit | Online learning and large datasets |
| **Visualization** | Graphviz | Visualizing decision trees and other models |

These libraries will be installed automatically if you use the recommended setup options.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:37-45]

## Community and Resources

While not prerequisites, the following resources are valuable for course participants:

- **Discussion Forums**: Join the #mlcourse_ai_eng channel on [OpenDataScience (ODS)](https://ods.ai/) for discussions
- **Course Repository**: [GitHub repo](https://github.com/Yorko/mlcourse.ai) with all materials
- **Video Lectures**: [YouTube playlist](https://www.youtube.com/watch?v=QKTuw4PNOsU&list=PLVlY_7IJCMJeRfZ68eVfEcu-UcN9BbwiX) of lectures in English

For more comprehensive information about available resources, see the [Resources page](#5.3).

Sources: [mlcourse_ai_jupyter_book/book/extra/resources.md]

## Testing Your Setup

To ensure your environment is properly configured, you should test it by:

1. Running a simple Jupyter notebook
2. Importing key libraries (NumPy, Pandas, scikit-learn)
3. Loading sample datasets
4. If using Docker, running the `check_docker.ipynb` notebook in the `docker_files` directory

If you encounter issues with your setup, consult the community forums or refer to the specific documentation for your chosen environment.

Sources: [mlcourse_ai_jupyter_book/book/prereqs/docker.md:22-23]

By fulfilling these prerequisites, you'll be well-prepared to engage with the mlcourse.ai content and focus on learning machine learning concepts rather than troubleshooting technical issues.

---

# Page: Data Analysis Techniques

# Data Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md](mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md)
- [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md](mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md)
- [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md](mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md)
- [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md](mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md)
- [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md](mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md)
- [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md](mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md)
- [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md](mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md)
- [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md](mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md)

</details>



This page provides an overview of the data analysis and machine learning methods taught in the mlcourse.ai course. It covers the key techniques for exploring, visualizing, and transforming data to extract meaningful insights and prepare it for machine learning algorithms. For specific implementation details on machine learning algorithms, see [Machine Learning Algorithms](#4.2). For in-depth coverage of feature engineering, see [Feature Engineering](#4.3).

## 1. Data Analysis Pipeline

The data analysis process in machine learning follows a well-defined pipeline that starts with raw data and ends with insights or predictions. Understanding this pipeline is crucial for effective data analysis.

```mermaid
flowchart LR
    A["Raw Data"] --> B["Data Cleaning"]
    B --> C["Exploratory Analysis"]
    C --> D["Feature Engineering"]
    D --> E["Modeling"]
    E --> F["Evaluation"]
    
    subgraph Preprocessing
        B
        C
    end
    
    subgraph Analysis
        D
        E
        F
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md](), [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md]()

## 2. Exploratory Data Analysis

Exploratory Data Analysis (EDA) is the first step in understanding your dataset, identifying patterns, and formulating hypotheses. The course emphasizes Pandas as the primary tool for EDA.

### 2.1 Basic Pandas Operations

Pandas provides a rich set of methods for data manipulation and analysis:

| Operation | Method | Purpose |
|-----------|--------|---------|
| Reading data | `pd.read_csv()`, `pd.read_json()` | Load data from various file formats |
| Basic inspection | `df.head()`, `df.info()`, `df.describe()` | Inspect data structure and statistics |
| Filtering | `df[df['column'] > value]` | Extract subsets of data |
| Grouping | `df.groupby()` | Aggregate data by categories |
| Sorting | `df.sort_values()` | Order data by columns |
| Handling missing values | `df.dropna()`, `df.fillna()` | Clean data |

Example from the course:
```python
# Load data and inspect first few rows
df = pd.read_csv(DATA_URL + "telecom_churn.csv")
df.head()
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:65-71]()

### 2.2 Statistical Analysis

Basic statistical methods help understand data distributions and relationships:

```mermaid
flowchart TD
    A["Statistical Analysis"] --> B["Univariate Analysis"]
    A --> C["Bivariate Analysis"]
    A --> D["Multivariate Analysis"]
    
    B --> B1["mean, median, mode"]
    B --> B2["variance, standard deviation"]
    B --> B3["percentiles, quartiles"]
    
    C --> C1["correlation"]
    C --> C2["cross-tabulation"]
    
    D --> D1["correlation matrices"]
    D --> D2["factor analysis"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:123-135](), [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:240-253]()

## 3. Data Visualization Techniques

Visualization is essential for understanding data structure, detecting patterns, and communicating findings. The course covers several visualization libraries.

### 3.1 Visualization Libraries

The course teaches three main visualization libraries, each with its strengths:

| Library | Strengths | Typical Use Cases |
|---------|-----------|------------------|
| Matplotlib | Foundation for other libraries, high customization | Basic plots, publication-quality figures |
| Seaborn | Statistical visualizations, attractive defaults | Distributions, categorical plots, regression plots |
| Plotly | Interactive visualizations | Dashboards, web applications, complex explorations |

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md:32-56](), [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md:133-153](), [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md:213-228]()

### 3.2 Types of Visualizations

```mermaid
flowchart TD
    A["Data Visualization"] --> B["Univariate Visualizations"]
    A --> C["Bivariate Visualizations"]
    A --> D["Multivariate Visualizations"]
    A --> E["Dimensionality Reduction"]
    
    B --> B1["Histograms"]
    B --> B2["Density Plots"]
    B --> B3["Box Plots"]
    B --> B4["Violin Plots"]
    
    C --> C1["Scatter Plots"]
    C --> C2["Line Plots"]
    C --> C3["Bar Charts"]
    
    D --> D1["Heatmaps"]
    D --> D2["Pair Plots"]
    D --> D3["3D Plots"]
    
    E --> E1["PCA"]
    E --> E2["t-SNE"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:107-146](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:151-186](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:235-283](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:447-472]()

### 3.3 Key Visualization Examples

Here are some common visualization techniques taught in the course:

1. **Distribution Analysis**:
   - Histograms and density plots for numeric features
   - Bar plots for categorical features

2. **Relationship Analysis**:
   - Scatter plots for two numeric variables
   - Box plots for relationship between numeric and categorical variables
   - Heatmaps for correlation matrices

3. **Dimensionality Reduction Visualization**:
   - t-SNE for visualizing high-dimensional data on a 2D plane
   - Principal Component Analysis (PCA) projections

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:284-315](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:447-548]()

## 4. Unsupervised Learning for Data Analysis

Unsupervised learning techniques are valuable for discovering hidden patterns and structure in data without labeled outcomes.

### 4.1 Principal Component Analysis (PCA)

PCA is a dimensionality reduction technique that projects data onto its orthogonal feature subspace:

```mermaid
flowchart LR
    A["High-dimensional Data"] --> B["Compute Covariance Matrix"]
    B --> C["Find Eigenvectors & Eigenvalues"]
    C --> D["Sort Eigenvectors by Eigenvalues"]
    D --> E["Select Top-k Eigenvectors"]
    E --> F["Project Data to New Space"]
    F --> G["Low-dimensional Data"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:42-77]()

### 4.2 Clustering Algorithms

The course covers several clustering algorithms:

1. **K-means Clustering**:
   - Partitions data into k clusters
   - Each observation belongs to the cluster with the nearest mean

2. **Affinity Propagation**:
   - Doesn't require specifying number of clusters
   - Based on similarity between observations

3. **Spectral Clustering**:
   - Uses eigenvalues of similarity matrix
   - Effective for non-convex clusters

4. **Agglomerative Clustering**:
   - Hierarchical approach
   - Starts with each observation as its own cluster

```mermaid
flowchart TD
    A["Clustering Algorithms"] --> B["K-means"]
    A --> C["Affinity Propagation"]
    A --> D["Spectral Clustering"]
    A --> E["Agglomerative Clustering"]
    
    B --> B1["Initialize k centroids"]
    B --> B2["Assign points to nearest centroid"]
    B --> B3["Update centroids"]
    B --> B4["Repeat until convergence"]
    
    E --> E1["Start with singleton clusters"]
    E --> E2["Merge nearest clusters"]
    E --> E3["Update distances"]
    E --> E4["Repeat until one cluster"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:281-352](), [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:403-447]()

### 4.3 Evaluation Metrics for Clustering

The course teaches several metrics to evaluate clustering quality:

| Metric | Description | Range |
|--------|-------------|-------|
| Adjusted Rand Index (ARI) | Measures similarity between two data clusterings | [-1, 1] |
| Adjusted Mutual Information (AMI) | Based on mutual information, adjusted for chance | [0, 1] |
| Homogeneity | Each cluster contains only members of a single class | [0, 1] |
| Completeness | All members of a given class are in the same cluster | [0, 1] |
| V-measure | Harmonic mean of homogeneity and completeness | [0, 1] |

Sources: [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:480-512]()

## 5. Feature Engineering and Selection

Feature engineering transforms raw data into features suitable for modeling, while feature selection removes unnecessary features to improve model performance.

### 5.1 Feature Extraction Techniques

```mermaid
flowchart TD
    A["Feature Extraction"] --> B["Text Data"]
    A --> C["Image Data"]
    A --> D["Geospatial Data"]
    A --> E["Time Data"]
    
    B --> B1["Bag of Words"]
    B --> B2["TF-IDF"]
    B --> B3["Word Embeddings (Word2Vec)"]
    
    C --> C1["CNN Features"]
    C --> C2["EXIF Metadata"]
    C --> C3["Color Histograms"]
    
    D --> D1["Geocoding"]
    D --> D2["Distance Features"]
    D --> D3["POI Features"]
    
    E --> E1["Time Components (hour, day, month)"]
    E --> E2["Cyclical Encoding"]
    E --> E3["Lag Features"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:93-360]()

#### 5.1.1 Text Data

The course teaches several methods for text feature extraction:

1. **Tokenization and Normalization**:
   - Splitting text into tokens (words, n-grams)
   - Stemming and lemmatization to normalize word forms

2. **Vectorization Techniques**:
   - Bag of Words: Counts of word occurrences
   - TF-IDF: Term frequency-inverse document frequency
   - Word embeddings (Word2Vec, GloVe)

3. **The Hashing Trick**:
   - Feature hashing for large vocabulary sizes
   - Used in Vowpal Wabbit for large-scale learning

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:101-184](), [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:281-336](), [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:97-203]()

#### 5.1.2 Image, Geospatial, and Time Data

The course covers feature extraction from various data types:

1. **Image Data**:
   - Pretrained CNN features
   - Color histograms and statistical features
   - Metadata extraction (EXIF)

2. **Geospatial Data**:
   - Geocoding and reverse geocoding
   - Distance calculations
   - Points of interest (POI) features

3. **Date and Time Data**:
   - Extraction of time components (hour, day, month)
   - Cyclical encoding of periodic features
   - Handling timezone information

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:204-282](), [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:283-309](), [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:310-357]()

### 5.2 Feature Transformation

Feature transformation alters features to improve model performance:

1. **Scaling and Normalization**:
   - StandardScaler: Zero mean, unit variance
   - MinMaxScaler: Range scaling to [0, 1]
   - RobustScaler: Scale using percentiles

2. **Non-linear Transformations**:
   - Log transformation
   - Box-Cox transformation
   - Yeo-Johnson transformation

3. **Encoding Categorical Variables**:
   - One-hot encoding
   - Label encoding
   - Target encoding

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:493-514](), [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md:567-623]()

### 5.3 Feature Selection Methods

The course teaches several approaches to feature selection:

```mermaid
flowchart TD
    A["Feature Selection"] --> B["Filter Methods"]
    A --> C["Wrapper Methods"]
    A --> D["Embedded Methods"]
    
    B --> B1["Variance Threshold"]
    B --> B2["Correlation Analysis"]
    B --> B3["Statistical Tests"]
    
    C --> C1["Recursive Feature Elimination"]
    C --> C2["Forward/Backward Selection"]
    C --> C3["Genetic Algorithms"]
    
    D --> D1["LASSO Regularization"]
    D --> D2["Tree-based Importance"]
    D --> D3["Gradient Boosting Importance"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:515-548]()

## 6. Advanced Data Analysis Techniques

The course covers several advanced techniques for data analysis.

### 6.1 Time Series Analysis

Time series analysis involves analyzing data points collected over time to extract meaningful patterns:

```mermaid
flowchart LR
    A["Time Series Data"] --> B["Decomposition"]
    B --> C["Trend"]
    B --> D["Seasonality"]
    B --> E["Residuals"]
    
    A --> F["Forecasting Methods"]
    F --> G["Statistical Models (ARIMA)"]
    F --> H["Facebook Prophet"]
    F --> I["Machine Learning Approaches"]
    
    A --> J["Feature Engineering"]
    J --> K["Lag Features"]
    J --> L["Rolling Statistics"]
    J --> M["Seasonal Features"]
```

The course specifically covers Facebook Prophet for time series forecasting:

1. **Prophet Model Components**:
   - Trend component (linear or logistic growth)
   - Seasonality component (yearly, weekly, daily)
   - Holiday component
   - Error term

2. **Model Fitting and Prediction**:
   - Fit the model to historical data
   - Make future predictions with uncertainty intervals

3. **Model Evaluation**:
   - Cross-validation for time series
   - Error metrics (MAPE, MAE)

Sources: [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md:38-77](), [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md:383-431]()

### 6.2 Online Learning and Large-Scale Methods

For large datasets, the course teaches online learning methods:

1. **Stochastic Gradient Descent (SGD)**:
   - Updates model parameters using one training example at a time
   - Enables training on datasets that don't fit in memory

2. **The Hashing Trick**:
   - Feature hashing for high-dimensional sparse data
   - Reduces memory requirements for text processing

3. **Vowpal Wabbit**:
   - Fast learning on large datasets
   - Online learning capabilities
   - Supports various loss functions and features

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:51-153](), [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:281-336](), [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:336-460]()

### 6.3 Gradient Boosting

Gradient Boosting is a powerful ensemble technique extensively covered in the course:

```mermaid
flowchart TD
    A["Gradient Boosting"] --> B["Algorithm Components"]
    B --> B1["Base Learners (Decision Trees)"]
    B --> B2["Loss Function"]
    B --> B3["Optimization Method"]
    
    A --> C["Loss Functions"]
    C --> C1["Regression Loss Functions"]
    C --> C2["Classification Loss Functions"]
    
    A --> D["Implementations"]
    D --> D1["XGBoost"]
    D --> D2["LightGBM"]
    D --> D3["CatBoost"]
    
    A --> E["Model Tuning"]
    E --> E1["Learning Rate"]
    E --> E2["Tree Depth"]
    E --> E3["Regularization"]
```

The GBM algorithm can be summarized as:

1. **Initialize** with a constant prediction
2. For iterations t = 1 to M:
   - Calculate pseudo-residuals (negative gradient of the loss function)
   - Fit a base learner (e.g., decision tree) to the pseudo-residuals
   - Find optimal weight for the base learner
   - Update the model by adding the weighted base learner
3. Return the final model (sum of all weighted base learners)

Sources: [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md:95-182](), [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md:209-266]()

## 7. Conclusion

The mlcourse.ai repository provides comprehensive coverage of data analysis techniques essential for machine learning. From basic exploratory data analysis with Pandas to advanced methods like gradient boosting and time series analysis, the course equips learners with practical tools for real-world data science tasks.

For implementation details of specific techniques, refer to the following wiki pages:
- [Exploratory Data Analysis](#4.1) - Detailed coverage of EDA techniques
- [Machine Learning Algorithms](#4.2) - Implementation of various ML algorithms
- [Feature Engineering](#4.3) - In-depth discussion of feature engineering methods
- [Advanced Techniques](#4.4) - Specialized techniques for complex data analysis

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md](), [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md](), [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md](), [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md](), [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md](), [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md]()

---

# Page: Exploratory Data Analysis

# Exploratory Data Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_english/assignments_demo/assignment01_pandas_uci_adult_solution.ipynb](jupyter_english/assignments_demo/assignment01_pandas_uci_adult_solution.ipynb)
- [mlcourse_ai_jupyter_book/_static/img/topic01/df_and_series.png](mlcourse_ai_jupyter_book/_static/img/topic01/df_and_series.png)
- [mlcourse_ai_jupyter_book/_static/img/topic01/no_ml_meme.jpg](mlcourse_ai_jupyter_book/_static/img/topic01/no_ml_meme.jpg)
- [mlcourse_ai_jupyter_book/_static/img/topic01/pandas.jpg](mlcourse_ai_jupyter_book/_static/img/topic01/pandas.jpg)
- [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md](mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult.md)
- [mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult_solution.md](mlcourse_ai_jupyter_book/book/topic01/assignment01_pandas_uci_adult_solution.md)
- [mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md](mlcourse_ai_jupyter_book/book/topic01/topic01_intro.md)
- [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md](mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md)
- [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md](mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md)
- [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md](mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md)

</details>



Exploratory Data Analysis (EDA) is a critical first step in the data science workflow, providing the foundation for understanding datasets before applying machine learning algorithms. This page details the techniques, tools, and workflows for effective EDA within the mlcourse.ai course. For advanced visualization techniques, see [Visual Data Analysis in Python](#4.2).

## 1. What is Exploratory Data Analysis?

Exploratory Data Analysis is an approach to analyzing datasets to summarize their main characteristics, often using visual methods. EDA is used to understand data patterns, spot anomalies, test hypotheses, and check assumptions through summary statistics and graphical representations.

```mermaid
flowchart TD
    subgraph "Data Analysis Workflow"
        A["Raw Data"] --> B["Data Cleaning"]
        B --> C["Exploratory Data Analysis"]
        C --> D["Feature Engineering"]
        D --> E["Modeling"]
        E --> F["Evaluation"]
        
        C --> C1["Data Summarization"]
        C --> C2["Univariate Analysis"]
        C --> C3["Multivariate Analysis"]
        C --> C4["Dimensionality Reduction"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:22-27](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:22-29]()

## 2. Data Summarization Techniques

The first step in EDA is to get a general understanding of the dataset structure and content.

### 2.1 Data Overview

When beginning analysis of a new dataset, start by examining its basic characteristics:

- **Shape and structure**: Number of rows and columns
- **Feature types**: Numerical, categorical, datetime, etc.
- **Missing values**: Amount and distribution
- **Basic statistics**: Mean, median, min, max, etc.

The primary tools for this initial exploration in Pandas include:

```
df.shape          # Dimensions of the dataset
df.info()         # Data types and non-null values
df.head()         # First few rows
df.describe()     # Statistical summary of numerical features
df.describe(include=['object', 'bool'])  # Summary for categorical features
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:87-111](), [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:122-134]()

## 3. Univariate Analysis

Univariate analysis examines each variable in the dataset independently, focusing on the distribution of values without considering relationships between variables.

```mermaid
flowchart LR
    subgraph "Univariate Analysis Techniques"
        A["Feature Type"] --> B["Numerical"]
        A --> C["Categorical"]
        
        B --> D["Histograms"]
        B --> E["Density Plots"]
        B --> F["Box Plots"]
        B --> G["Violin Plots"]
        
        C --> H["Bar Plots"]
        C --> I["Count Plots"]
        C --> J["Frequency Tables"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:107-182]()

### 3.1 Numerical Features

For numerical features, we analyze the distribution of values using visualizations and summary statistics:

- **Histograms and density plots**: Show the distribution shape
- **Box plots**: Display the median, quartiles, and potential outliers
- **Violin plots**: Combine box plot with kernel density estimation

Key methods and functions:
```
# Pandas
df[features].hist(figsize=(10, 4))
df[features].plot(kind="density")

# Seaborn
sns.histplot(df["feature_name"], kde=True)
sns.boxplot(x="feature_name", data=df)
sns.violinplot(data=df["feature_name"])
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:117-179]()

### 3.2 Categorical Features

For categorical variables, we analyze the frequency of each category:

- **Bar plots**: Visualize the count of each category
- **Frequency tables**: Show counts and proportions

Key methods:
```
# Frequency table
df["categorical_feature"].value_counts()
df["categorical_feature"].value_counts(normalize=True)  # For proportions

# Visualization
sns.countplot(x="categorical_feature", data=df)
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:196-230](), [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:136-147]()

## 4. Multivariate Analysis

Multivariate analysis examines relationships between two or more variables simultaneously.

```mermaid
flowchart TD
    subgraph "Multivariate Analysis Techniques"
        A["Variable Types"] --> B["Numerical vs Numerical"]
        A --> C["Categorical vs Numerical"]
        A --> D["Categorical vs Categorical"]
        
        B --> E["Scatter Plots"]
        B --> F["Correlation Matrix"]
        B --> G["Pair Plots"]
        
        C --> H["Box Plots by Category"]
        C --> I["Violin Plots by Category"]
        
        D --> J["Contingency Tables"]
        D --> K["Stacked Bar Charts"]
        D --> L["Grouped Bar Charts"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:234-240]()

### 4.1 Numerical vs. Numerical

To analyze relationships between numerical variables:

- **Correlation matrix**: Shows the strength of relationships between all numerical variables
- **Scatter plots**: Visualize the relationship between two variables
- **Pair plots**: Create a matrix of scatter plots for multiple variables

Key methods:
```
# Correlation matrix
corr_matrix = df[numerical_columns].corr()
sns.heatmap(corr_matrix)

# Scatter plots
plt.scatter(df["feature1"], df["feature2"])
sns.jointplot(x="feature1", y="feature2", data=df)

# Pair plots
sns.pairplot(df[numerical_columns])
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:241-330]()

### 4.2 Numerical vs. Categorical

To understand how numerical features differ across categories:

- **Box plots by category**: Compare distributions across groups
- **Violin plots by category**: Similar to box plots but with density estimation

Key methods:
```
sns.boxplot(x="categorical_feature", y="numerical_feature", data=df)
sns.violinplot(x="categorical_feature", y="numerical_feature", data=df)
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:334-397]()

### 4.3 Categorical vs. Categorical

To analyze relationships between categorical variables:

- **Contingency tables (crosstabs)**: Show frequency distributions of variables in a matrix format
- **Stacked or grouped bar charts**: Visualize the relationship

Key methods:
```
# Contingency table
pd.crosstab(df["categorical1"], df["categorical2"])

# With normalization (proportions)
pd.crosstab(df["categorical1"], df["categorical2"], normalize=True)

# Visualization
sns.countplot(x="categorical1", hue="categorical2", data=df)
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:402-444](), [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:322-344]()

## 5. Advanced Visualization with Dimensionality Reduction

For high-dimensional datasets, dimensionality reduction techniques can help visualize complex relationships that would otherwise be difficult to see.

### 5.1 t-SNE Visualization

t-SNE (t-Distributed Stochastic Neighbor Embedding) is a technique for reducing high-dimensional data to 2D or 3D for visualization while preserving local relationships between points.

```mermaid
flowchart LR
    subgraph "t-SNE Workflow"
        A["High-dimensional Data"] --> B["Standardize Features"]
        B --> C["Apply t-SNE"]
        C --> D["2D Visualization"]
        D --> E["Color by Target/Features"]
    end
```

Implementation steps:
```
# Standardize the data
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Apply t-SNE
tsne = TSNE(random_state=17)
tsne_repr = tsne.fit_transform(X_scaled)

# Visualize
plt.scatter(tsne_repr[:, 0], tsne_repr[:, 1], c=df["target_feature"])
```

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:446-542]()

## 6. Common EDA Workflow

A typical EDA workflow combines these techniques in a systematic approach:

```mermaid
flowchart TD
    A["1. Load and Inspect Data"] --> B["2. Clean Data (Handle Missing Values, Outliers)"]
    B --> C["3. Summarize Features (Statistics, Data Types)"]
    C --> D["4. Univariate Analysis (Distributions)"]
    D --> E["5. Bivariate/Multivariate Analysis (Relationships)"]
    E --> F["6. Feature Engineering Insights"]
    F --> G["7. Hypothesis Generation for Modeling"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:470-476](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:22-31]()

## 7. Main Libraries for EDA

The mlcourse.ai curriculum uses several Python libraries for EDA:

```mermaid
flowchart LR
    subgraph "EDA Libraries"
        A["Data Manipulation"] --> A1["pandas"]
        
        B["Visualization"] --> B1["matplotlib"]
        B --> B2["seaborn"]
        B --> B3["plotly"]
        
        C["Dimensionality Reduction"] --> C1["scikit-learn"]
    end
```

Each library serves specific purposes:

- **Pandas**: Data loading, cleaning, manipulation, and basic analysis
- **Matplotlib**: Foundation for visualization in Python
- **Seaborn**: Statistical data visualization based on matplotlib
- **Plotly**: Interactive visualizations
- **Scikit-learn**: Machine learning algorithms, including dimensionality reduction techniques

Sources: [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:44-51](), [mlcourse_ai_jupyter_book/book/topic02/topic02_additional_seaborn_matplotlib_plotly.md:38-54]()

## 8. Conclusion

Exploratory Data Analysis is a fundamental skill in data science that helps understand dataset characteristics before applying more complex machine learning algorithms. Through a combination of data summarization, visualization, and relationship analysis, EDA provides insights that guide feature engineering and model selection decisions. The techniques covered in this page form the foundation for the data analysis approach used throughout the mlcourse.ai curriculum.

Sources: [mlcourse_ai_jupyter_book/book/topic01/topic01_pandas_data_analysis.md:470-476](), [mlcourse_ai_jupyter_book/book/topic02/topic02_visual_data_analysis.md:555-569]()

---

# Page: Machine Learning Algorithms

# Machine Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md](mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md)
- [mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree1.png](mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree1.png)
- [mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree2.png](mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree2.png)
- [mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree3.png](mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree3.png)
- [mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree4.png](mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree4.png)
- [mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree5.png](mlcourse_ai_jupyter_book/book/topic03/topic3_decision_tree5.png)
- [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md](mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md)
- [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part2_logit_likelihood_learning.md](mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part2_logit_likelihood_learning.md)
- [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part3_regul_example.md](mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part3_regul_example.md)
- [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part4_good_bad_logit_movie_reviews_XOR.md](mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part4_good_bad_logit_movie_reviews_XOR.md)
- [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part5_valid_learning_curves.md](mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part5_valid_learning_curves.md)
- [mlcourse_ai_jupyter_book/book/topic05/topic5_part1_bagging.md](mlcourse_ai_jupyter_book/book/topic05/topic5_part1_bagging.md)
- [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md](mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md)
- [mlcourse_ai_jupyter_book/book/topic05/topic5_part3_feature_importance.md](mlcourse_ai_jupyter_book/book/topic05/topic5_part3_feature_importance.md)

</details>



This page provides an overview of the core machine learning algorithms covered in the mlcourse.ai course. We focus on explaining the fundamental principles, implementation details, and practical applications of various supervised learning algorithms, including decision trees, random forests, k-nearest neighbors, and linear models. For information about feature engineering techniques, see [Feature Engineering](#4.3), and for more advanced algorithms like gradient boosting or neural networks, see [Advanced Techniques](#4.4).

## 1. Overview of ML Algorithms

Machine learning algorithms in mlcourse.ai are organized around supervised and unsupervised learning approaches, with a primary focus on supervised learning techniques. The course covers algorithms for both classification and regression tasks, along with ensemble methods that combine multiple models.

```mermaid
graph TD
    A["ML Algorithms"] --> B["Supervised Learning"]
    A --> C["Unsupervised Learning"]
    B --> D["Classification"]
    B --> E["Regression"]
    D --> F["Decision Trees"]
    D --> G["k-NN"]
    D --> H["Random Forest"]
    D --> I["Logistic Regression"]
    E --> J["Linear Regression"]
    E --> K["Decision Tree Regression"]
    E --> L["Random Forest Regression"]
    C --> M["Clustering"]
    C --> N["Dimensionality Reduction"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:1-45](), [mlcourse_ai_jupyter_book/book/topic05/topic5_part1_bagging.md:1-42]()

## 2. Decision Trees

Decision trees are intuitive, interpretable models that split data based on feature values to make predictions. They're used for both classification and regression tasks and form the foundation for more complex ensemble methods.

### 2.1 Decision Tree Structure

A decision tree consists of:
- **Root node**: The initial split point using the most informative feature
- **Internal nodes**: Additional split points as you traverse down the tree
- **Leaf nodes**: Terminal nodes that provide the prediction

```mermaid
flowchart TD
    A["Root Node (Feature Split)"] --> B["Internal Node (Feature Split)"]
    A --> C["Internal Node (Feature Split)"]
    B --> D["Leaf Node (Prediction)"]
    B --> E["Leaf Node (Prediction)"]
    C --> F["Internal Node (Feature Split)"]
    C --> G["Leaf Node (Prediction)"]
    F --> H["Leaf Node (Prediction)"]
    F --> I["Leaf Node (Prediction)"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:50-95]()

### 2.2 Split Selection Criteria

Decision trees rely on metrics to determine the optimal feature and threshold for splitting data:

| Criterion | Formula | Use Case |
|-----------|---------|----------|
| Entropy | $S = -\sum_{i=1}^{N}p_i \log_2{p_i}$ | Classification (measures disorder) |
| Gini Impurity | $G = 1 - \sum_k (p_k)^2$ | Classification (measures misclassification probability) |
| Mean Squared Error | MSE = $\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2$ | Regression |

The algorithm selects the feature and threshold that maximize **information gain** - the reduction in entropy or Gini impurity after the split.

```mermaid
flowchart TD
    A["Calculate entropy/Gini for parent node"] --> B["For each feature"]
    B --> C["For each possible split value"]
    C --> D["Calculate weighted entropy/Gini after split"]
    D --> E["Calculate information gain"]
    E --> F["Select feature & threshold with max information gain"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:96-158]()

### 2.3 Implementation in Scikit-learn

The primary class in scikit-learn is `DecisionTreeClassifier` for classification and `DecisionTreeRegressor` for regression. Key parameters include:

- `max_depth`: Maximum depth of the tree
- `min_samples_leaf`: Minimum samples required in a leaf node
- `criterion`: The function to measure split quality (gini, entropy, mse)
- `max_features`: The number of features to consider for the best split

Example usage with parameter tuning is demonstrated in multiple notebooks in the course.

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:403-425]()

## 3. k-Nearest Neighbors (k-NN)

k-NN is a simple, non-parametric algorithm that classifies instances based on the majority class (for classification) or average value (for regression) of its k nearest neighbors.

### 3.1 How k-NN Works

```mermaid
flowchart LR
    A["New Data Point"] --> B["Find k Nearest Neighbors"]
    B --> C["Classification: Vote" ]
    B --> D["Regression: Average"]
    C --> E["Predict Class"]
    D --> F["Predict Value"]
```

The algorithm works as follows:
1. Calculate the distance between the new instance and all training instances
2. Select the k training instances with the smallest distances
3. For classification: assign the most common class among these k instances
4. For regression: assign the average value of these k instances

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:540-580]()

### 3.2 Distance Metrics

k-NN relies on distance calculations, with several common metrics:

| Metric | Formula | Notes |
|--------|---------|-------|
| Euclidean | $\sqrt{\sum_{i=1}^{n}(x_i - y_i)^2}$ | Default, sensitive to scale |
| Manhattan | $\sum_{i=1}^{n}|x_i - y_i|$ | Less sensitive to outliers |
| Minkowski | $(\sum_{i=1}^{n}|x_i - y_i|^p)^{1/p}$ | Generalization (p=1: Manhattan, p=2: Euclidean) |

Feature scaling is crucial for k-NN to prevent features with larger scales from dominating the distance calculation.

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:580-620]()

## 4. Random Forest

Random Forest is an ensemble method that builds multiple decision trees and combines their predictions to improve accuracy and reduce overfitting.

### 4.1 Random Forest Architecture

```mermaid
flowchart TD
    A["Training Data"] --> B["Bootstrap Sample 1"]
    A --> C["Bootstrap Sample 2"]
    A --> D["Bootstrap Sample N"]
    B --> E["Decision Tree 1"]
    C --> F["Decision Tree 2"]
    D --> G["Decision Tree N"]
    E --> H["Voting/Averaging"]
    F --> H
    G --> H
    H --> I["Final Prediction"]
```

The key components of Random Forest include:
1. **Bootstrap sampling**: Creating random subsets of the training data with replacement
2. **Feature randomization**: Each tree considers only a random subset of features at each split
3. **Ensemble aggregation**: Combining predictions through voting (classification) or averaging (regression)

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md:50-66]()

### 4.2 Algorithm Details

The Random Forest algorithm follows these steps:

1. For each of N trees:
   - Generate a bootstrap sample from the original dataset
   - Build a decision tree on this sample:
     - At each node, randomly select m features from the total d features
     - Find the best split using only these m features
     - Continue splitting until stopping criteria are met (min samples in leaf, max depth)
2. For prediction:
   - Classification: Use majority voting from all trees
   - Regression: Average the predictions from all trees

For classification tasks, typically m = √d features are used. For regression, m = d/3 is common.

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md:67-72]()

### 4.3 Feature Importance

Random Forests provide a built-in method for calculating feature importance, which helps identify which features contribute most to predictions.

There are two main methods:
1. **Mean Decrease in Impurity (MDI)**: Based on the total reduction in node impurity from splitting on a feature, averaged over all trees
2. **Permutation Importance**: Measures the decrease in model accuracy when a feature's values are randomly shuffled

```mermaid
flowchart LR
    A["Random Forest Model"] --> B["For each feature"]
    B --> C["MDI: Sum impurity decrease across all trees"]
    B --> D["Permutation: Shuffle feature values and measure performance drop"]
    C --> E["Normalize importance scores"]
    D --> E
    E --> F["Rank features by importance"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part3_feature_importance.md:28-65](), [mlcourse_ai_jupyter_book/book/topic05/topic5_part3_feature_importance.md:177-201]()

### 4.4 Practical Implementation

In scikit-learn, Random Forest is implemented through:
- `RandomForestClassifier` for classification
- `RandomForestRegressor` for regression

Key parameters include:
- `n_estimators`: Number of trees in the forest
- `max_features`: Maximum number of features considered for splitting
- `max_depth`: Maximum depth of the trees
- `min_samples_leaf`: Minimum samples required in a leaf node
- `bootstrap`: Whether to use bootstrap samples

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md:208-241]()

## 5. Linear Models

Linear models establish relationships between features and target variables through linear combinations of input features.

### 5.1 Linear Regression

Linear regression models the relationship between features and a continuous target variable:

$$y = w_0 + \sum_{i=1}^m w_i x_i + \epsilon$$

Where:
- $w_0$ is the intercept
- $w_i$ are the feature weights
- $x_i$ are the feature values
- $\epsilon$ is the error term

The Ordinary Least Squares (OLS) method finds the weights that minimize the Mean Squared Error:

$$\mathcal{L} = \frac{1}{2n} \sum_{i=1}^n (y_i - \hat{y}_i)^2$$

Sources: [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md:32-73]()

### 5.2 Logistic Regression

Logistic regression extends linear models to classification tasks by applying the logistic function to the linear combination of features:

$$P(y=1|x) = \frac{1}{1 + e^{-w^T x}}$$

The model is trained by minimizing the log loss (cross-entropy):

$$\mathcal{L} = -\frac{1}{n} \sum_{i=1}^n [y_i \log(p_i) + (1-y_i) \log(1-p_i)]$$

Logistic regression is particularly effective for linearly separable classification problems and provides probability estimates for predictions.

Sources: [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part4_good_bad_logit_movie_reviews_XOR.md:1-35]()

### 5.3 Regularization

To prevent overfitting in linear models, regularization techniques add penalty terms to the cost function:

| Regularization | Formula | Effect |
|----------------|---------|--------|
| L1 (Lasso) | $\lambda \sum_{i=1}^m |w_i|$ | Feature selection (can zero out coefficients) |
| L2 (Ridge) | $\lambda \sum_{i=1}^m w_i^2$ | Coefficient shrinking (smaller magnitudes) |
| Elastic Net | Combination of L1 and L2 | Mix of both effects |

The regularization parameter λ controls the strength of the penalty.

Sources: [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md:240-260]()

## 6. Model Evaluation and Selection

### 6.1 Bias-Variance Tradeoff

The error of a model can be decomposed into three components:

$$\text{Error} = \text{Bias}^2 + \text{Variance} + \text{Irreducible Error}$$

Where:
- **Bias**: Error from oversimplified assumptions in the model
- **Variance**: Error from sensitivity to small fluctuations in the training set
- **Irreducible Error**: Noise in the data that cannot be reduced by any model

```mermaid
flowchart LR
    A["Model Complexity"] --> B["Low Complexity"]
    A --> C["High Complexity"]
    B --> D["High Bias, Low Variance"]
    C --> E["Low Bias, High Variance"]
    D --> F["Underfitting"]
    E --> G["Overfitting"]
    F --> H["Poor Performance"]
    G --> H
```

Sources: [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part1_mse_likelihood_bias_variance.md:167-236]()

### 6.2 Learning Curves

Learning curves show model performance as a function of training set size, helping diagnose:
- **Underfitting**: Both training and validation errors are high and converge
- **Overfitting**: Training error is low but validation error is high
- **Good fit**: Both errors are low and converge

```mermaid
flowchart TD
    A["Generate Learning Curve"] --> B["Plot train & validation errors vs. training set size"]
    B --> C["Analyze curve patterns"]
    C --> D["Converging High Errors: Underfitting"]
    C --> E["Diverging Errors: Overfitting"]
    C --> F["Converging Low Errors: Good Fit"]
    D --> G["Increase model complexity"]
    E --> H["Reduce model complexity or add regularization"]
    F --> I["Model is appropriate"]
```

Sources: [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part5_valid_learning_curves.md:132-185]()

### 6.3 Algorithm Selection Guidelines

Model selection depends on various factors:

| Algorithm | Strengths | Weaknesses | Best Use Cases |
|-----------|-----------|------------|---------------|
| Decision Trees | Interpretable, handles mixed data types | Prone to overfitting, unstable | Exploratory analysis, rule extraction |
| k-NN | Simple, non-parametric, works with any distance | Slow for large datasets, requires feature scaling | Small datasets, complex decision boundaries |
| Random Forest | Robust to overfitting, handles high-dimensional data | Less interpretable, computationally intensive | General-purpose classifier/regressor |
| Linear Models | Fast, stable, provides feature importance | Limited to linear relationships | Linearly separable problems, large datasets |

Sources: [mlcourse_ai_jupyter_book/book/topic03/topic03_decision_trees_kNN.md:393-410](), [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md:574-598]()

## 7. Relationship Between Algorithms

Different algorithms relate to each other through their approaches and methodologies. Understanding these relationships helps in algorithm selection and ensemble design.

```mermaid
flowchart TD
    A["Single Model Approach"] --> B["Decision Trees"]
    A --> C["Linear Models"]
    A --> D["k-NN"]
    
    E["Ensemble Methods"] --> F["Bootstrap Aggregating (Bagging)"]
    F --> G["Random Forest"]
    
    B --> G
    
    H["Similarity-Based"] --> D
    H --> I["Random Forest (Proximity)"]
    
    J["Regularization Methods"] --> K["Feature Selection"]
    J --> L["Parameter Shrinkage"]
    
    K --> M["Random Forest Feature Importance"]
    L --> N["L1/L2 Regularization"]
```

Random Forest has connections to both Decision Trees (as its base learners) and k-NN (through its implicit similarity measure). Linear models with appropriate feature transformations can approximate non-linear relationships handled by tree-based methods.

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part2_random_forest.md:540-563]()

## 8. Conclusion

The machine learning algorithms covered in mlcourse.ai provide a comprehensive toolkit for tackling both classification and regression problems. The course emphasizes understanding the fundamentals, implementation details, and practical applications of these algorithms. For more specific applications and advanced topics, refer to other sections of the course materials.

Sources: [mlcourse_ai_jupyter_book/book/topic05/topic5_part3_feature_importance.md:375-385](), [mlcourse_ai_jupyter_book/book/topic04/topic4_linear_models_part5_valid_learning_curves.md:210-222]()

---

# Page: Feature Engineering

# Feature Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [img/natural_selection.jpg](img/natural_selection.jpg)
- [jupyter_english/assignments_demo/assignment09_time_series_solution.ipynb](jupyter_english/assignments_demo/assignment09_time_series_solution.ipynb)
- [jupyter_russian/topic06_features/topic6_feature_engineering_feature_selection_russian.ipynb](jupyter_russian/topic06_features/topic6_feature_engineering_feature_selection_russian.ipynb)
- [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md](mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md)
- [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md](mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md)
- [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md](mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md)

</details>



Feature engineering is the process of transforming raw data into features that better represent the underlying problem for predictive models, resulting in improved model accuracy. This document covers the techniques and approaches for feature engineering in the mlcourse.ai repository, focusing on extraction, transformation, and selection of features.

For machine learning algorithms that benefit from these features, see [Machine Learning Algorithms](#4.2). For time series specific feature engineering, refer to [Advanced Techniques](#4.4).

## Overview of Feature Engineering Process

Feature engineering consists of three main stages: extraction, transformation, and selection. These stages form a pipeline that converts raw data into optimized features for machine learning models.

```mermaid
flowchart LR
    A["Raw Data"] --> B["Feature Extraction"]
    B --> C["Feature Transformation"]
    C --> D["Feature Selection"]
    D --> E["Machine Learning Model"]
    
    subgraph "Feature Engineering Process"
        B
        C
        D
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:28-37]

## Feature Extraction

Feature extraction involves deriving new features from raw data. Different data types require specific extraction techniques.

### Text Features

Text data requires specialized processing to convert unstructured text into numerical features suitable for machine learning algorithms.

```mermaid
flowchart TD
    A["Text Data"] --> B["Tokenization"]
    B --> C["Feature Representation"]
    C --> D["Bag of Words"]
    C --> E["TF-IDF"]
    C --> F["Word Embeddings"]
    D --> G["CountVectorizer"]
    E --> H["TfidfVectorizer"]
    F --> I["Word2Vec/GloVe/FastText"]
```

Text feature extraction involves:

1. **Tokenization**: Breaking text into words, phrases, or n-grams
2. **Bag of Words**: Converting documents to vectors based on word frequencies
3. **TF-IDF**: Weighting terms by their importance across documents
4. **Word Embeddings**: Representing words as dense vectors with semantic meaning

The code below demonstrates basic text vectorization:

```python
from sklearn.feature_extraction.text import CountVectorizer

vect = CountVectorizer(ngram_range=(1, 1))
bow_matrix = vect.fit_transform(["no i have cows", "i have no cows"]).toarray()
```

Character n-grams can be useful for capturing word similarities and handling typos:

```python
vect = CountVectorizer(ngram_range=(3, 3), analyzer="char_wb")
char_ngrams = vect.fit_transform(["andersen", "petersen", "petrov", "smith"])
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:98-186]

### Image Features

For image data, features can be extracted using:

1. **Neural Networks**: Pre-trained models like ResNet with the final classification layers removed
2. **Traditional CV Features**: Corners, edges, color distributions
3. **Meta-information**: EXIF data such as camera type, location, resolution

Example using a pre-trained neural network:

```python
# Using ResNet for feature extraction
from keras.applications.resnet50 import ResNet50, preprocess_input
resnet = ResNet50(include_top=False, weights='imagenet')
features = resnet.predict(preprocess_input(image_data))
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:206-248]

### Geospatial Features

Geographical data can yield valuable features through:

1. **Geocoding/Reverse Geocoding**: Converting between addresses and coordinates
2. **Infrastructure Proximity**: Distance to nearest subway, ATM, etc.
3. **Route Characteristics**: Distance ratios, number of turns, traffic signals

```python
import reverse_geocoder as revgc
results = revgc.search(list(zip(df.latitude, df.longitude)))
```

Table of useful geospatial features:

| Feature Type | Description | Example |
|--------------|-------------|---------|
| Distance-based | Distance to key locations | Distance to nearest subway |
| Density-based | Concentration of points of interest | Number of restaurants within 1km |
| Route-based | Characteristics of routes | Road complexity (route distance/direct distance) |
| Topographical | Physical characteristics | Elevation, terrain type |

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:283-307]

### Date and Time Features

Temporal data can be processed into:

1. **Categorical Features**: Day of week, month, holidays
2. **Binary Flags**: Is weekend, is holiday
3. **Cyclic Features**: Converting hour to sine/cosine components

```python
# Create weekend flag
df['is_weekend'] = df['created'].apply(lambda x: 1 if x.date().weekday() in (5, 6) else 0)

# Create cyclic time features
def make_harmonic_features(value, period=24):
    value *= 2 * np.pi / period
    return np.cos(value), np.sin(value)
```

This approach preserves the cyclic nature of time features and maintains appropriate distance between values (e.g., 23:00 is close to 00:00).

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:309-357]

### Web and Other Data Sources

For web data, features can be extracted from:

1. **User-Agent**: Device type, browser, operating system
2. **IP Address**: Geographical location, provider
3. **Referrer, Languages**: User preferences and origins

```python
import user_agents
ua = user_agents.parse(user_agent_string)
device_features = {
    "is_mobile": ua.is_mobile,
    "is_pc": ua.is_pc,
    "os_family": ua.os.family,
    "browser_family": ua.browser.family
}
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:358-386]

## Feature Transformation

Feature transformation modifies existing features to improve their usefulness for machine learning algorithms.

```mermaid
flowchart LR
    A["Raw Features"] --> B["Transformation Methods"]
    B --> C["Normalization"]
    B --> D["Distribution Changes"]
    B --> E["Feature Interactions"]
    B --> F["Missing Value Handling"]
    
    C --> C1["StandardScaler"]
    C --> C2["MinMaxScaler"]
    
    D --> D1["Log Transform"]
    D --> D2["Box-Cox Transform"]
    
    E --> E1["Mathematical Operations"]
    E --> E2["Polynomial Features"]
    
    F --> F1["Mean/Median Imputation"]
    F --> F2["Constant Value Imputation"]
```

### Normalization and Scaling

Feature scaling ensures that all features contribute equally to model training:

1. **Standard Scaling (Z-score)**: Transforming to zero mean and unit variance
   ```python
   from sklearn.preprocessing import StandardScaler
   scaled_data = StandardScaler().fit_transform(data)
   ```

2. **MinMax Scaling**: Scaling features to a specific range (typically [0,1])
   ```python
   from sklearn.preprocessing import MinMaxScaler
   minmax_data = MinMaxScaler().fit_transform(data)
   ```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:391-454]

### Distribution Transformation

Changing feature distributions can improve model performance:

1. **Logarithmic Transformation**: Helpful for right-skewed data
   ```python
   import numpy as np
   log_data = np.log(data + 1)  # Adding 1 to handle zeros
   ```

2. **Box-Cox Transformation**: Power transformation for normalizing data
   ```python
   from scipy.stats import boxcox
   boxcox_data, lambda_value = boxcox(data)
   ```

The Q-Q plot is a useful tool for visually checking if a transformation improves normality:

```python
import statsmodels.api as sm
sm.qqplot(data, loc=data.mean(), scale=data.std())
```

Table of common transformations:

| Transformation | Formula | Use Case |
|----------------|---------|----------|
| Logarithmic | log(x) | Right-skewed data, multiplicative effects |
| Square Root | √x | Moderate right skew, count data |
| Box-Cox | (x^λ-1)/λ | Flexible normalization |
| Yeo-Johnson | Similar to Box-Cox | Works with negative values |

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:455-535]

### Feature Interactions

Creating new features by combining existing ones can reveal important patterns:

1. **Ratio Features**: Creating ratios like price per room
   ```python
   df["price_per_bedroom"] = df["price"] / rooms
   ```

2. **Polynomial Features**: Generating polynomial combinations
   ```python
   from sklearn.preprocessing import PolynomialFeatures
   poly_features = PolynomialFeatures(degree=2).fit_transform(X)
   ```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:539-553]

### Handling Missing Values

Strategies for dealing with missing data:

1. **Imputation**: Filling with statistics (mean, median, mode)
   ```python
   from sklearn.impute import SimpleImputer
   imputed_data = SimpleImputer(strategy='mean').fit_transform(data)
   ```

2. **Categorical Encoding**: Using a special category like "n/a"
3. **Extreme Values**: Using values outside the normal range
4. **Adjacent Values**: For time series, using next/previous values

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:554-567]

## Feature Selection

Feature selection reduces dimensionality by choosing the most relevant features, improving model performance and interpretability.

```mermaid
flowchart TD
    A["Feature Selection Methods"] --> B["Statistical Approaches"]
    A --> C["Model-Based Selection"]
    A --> D["Search-Based Methods"]
    
    B --> B1["Variance Threshold"]
    B --> B2["Statistical Tests"]
    B --> B3["Correlation Analysis"]
    
    C --> C1["Tree-Based Importance"]
    C --> C2["Regularization Methods"]
    C --> C3["Permutation Importance"]
    
    D --> D1["Exhaustive Search"]
    D --> D2["Forward Selection"]
    D --> D3["Backward Elimination"]
```

### Statistical Approaches

Using statistical methods to evaluate feature importance:

1. **Variance Threshold**: Removing features with low variance
   ```python
   from sklearn.feature_selection import VarianceThreshold
   selected_features = VarianceThreshold(threshold=0.8).fit_transform(X)
   ```

2. **Univariate Selection**: Using statistical tests (F-test, chi-squared)
   ```python
   from sklearn.feature_selection import SelectKBest, f_classif
   selected_features = SelectKBest(f_classif, k=5).fit_transform(X, y)
   ```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:573-640]

### Selection by Modeling

Using machine learning models to evaluate feature importance:

1. **Tree-Based Selection**: Using feature importance from tree ensembles
   ```python
   from sklearn.ensemble import RandomForestClassifier
   from sklearn.feature_selection import SelectFromModel
   model = RandomForestClassifier()
   selected_features = SelectFromModel(estimator=model).fit_transform(X, y)
   ```

2. **L1 Regularization**: Using Lasso for feature elimination
   ```python
   from sklearn.linear_model import Lasso
   lasso = Lasso(alpha=0.1)
   lasso.fit(X, y)
   # Non-zero coefficients indicate selected features
   ```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:643-699]

### Grid Search for Feature Selection

Systematically searching for optimal feature subsets:

1. **Exhaustive Feature Selection**: Testing all combinations
2. **Forward/Backward Selection**: Iteratively adding/removing features
3. **Recursive Feature Elimination**: Recursively removing weakest features

```python
from sklearn.feature_selection import RFE
from sklearn.linear_model import LogisticRegression
selector = RFE(LogisticRegression(), n_features_to_select=10)
selected_features = selector.fit_transform(X, y)
```

Sources: [mlcourse_ai_jupyter_book/book/topic06/topic6_feature_engineering_feature_selection.md:702-703]

## Feature Engineering in Practice

The actual implementation of feature engineering is highly dependent on the specific dataset and problem. The following diagram illustrates a typical feature engineering workflow in the context of a machine learning project:

```mermaid
flowchart TD
    A["Data Understanding"] --> B["Feature Engineering Strategy"]
    B --> C["Feature Extraction"]
    C --> D["Feature Transformation"]
    D --> E["Feature Selection"]
    E --> F["Model Training"]
    F --> G["Model Evaluation"]
    G -->|"Insufficient Performance"| B
    G -->|"Acceptable Performance"| H["Deploy Model"]
    
    subgraph "Iterative Process"
        B
        C
        D
        E
        F
        G
    end
```

### Time Series Feature Engineering

For time series data, specific techniques can be applied:

1. **Lag Features**: Including previous values as features
2. **Rolling Statistics**: Moving averages, standard deviations
3. **Fourier Features**: Extracting frequency components
4. **Automated Feature Extraction**: Using libraries like `tsfresh`

The Facebook Prophet library provides a good example of decomposing time series into trend, seasonality, and holiday components:

```python
from prophet import Prophet
model = Prophet()
model.fit(df)
forecast = model.predict(future_df)
# Forecast contains trend, seasonality components
```

Sources: [mlcourse_ai_jupyter_book/book/topic09/topic9_part2_facebook_prophet.md:61-154]

## Integration with ML Models

Different machine learning algorithms benefit from different types of feature engineering:

| Algorithm Type | Feature Engineering Focus |
|----------------|---------------------------|
| Tree-based (Random Forest, Gradient Boosting) | Feature selection, interaction features |
| Linear Models | Normalization, distribution transformation |
| Neural Networks | Normalization, domain-specific features |
| Distance-based (kNN, SVM) | Normalization, dimensionality reduction |

Tree-based models like gradient boosting are relatively robust to feature scale but benefit significantly from well-engineered features:

```python
from sklearn.ensemble import GradientBoostingClassifier
model = GradientBoostingClassifier()
model.fit(engineered_features, y)
```

Sources: [mlcourse_ai_jupyter_book/book/topic10/topic10_gradient_boosting.md:132-154]

## Conclusion

Effective feature engineering is both an art and a science, requiring domain knowledge, statistical understanding, and experimentation. The techniques covered in this document provide a foundation for tackling feature engineering tasks across various domains, but should be adapted to the specific requirements of each problem and dataset.

---

# Page: Advanced Techniques

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_english/topic09_time_series/topic9_part1_time_series_python.ipynb](jupyter_english/topic09_time_series/topic9_part1_time_series_python.ipynb)
- [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md](mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md)
- [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md](mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md)
- [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md](mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md)
- [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md](mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md)
- [mlcourse_ai_jupyter_book/book/topic09/topic9_part1_time_series_python.md](mlcourse_ai_jupyter_book/book/topic09/topic9_part1_time_series_python.md)

</details>



This page covers specialized machine learning techniques in the mlcourse.ai repository, focusing on online learning with Vowpal Wabbit, time series analysis, and unsupervised learning methods like clustering. These techniques are particularly useful for handling large-scale datasets, temporal data, and unlabeled data. For basic machine learning algorithms, see [Machine Learning Algorithms](#4.2), and for feature engineering, see [Feature Engineering](#4.3).

## Online Learning and Stochastic Gradient Descent

Online learning refers to training models incrementally as data arrives, making it suitable for handling large datasets that don't fit in memory or for scenarios where data comes in streams. Stochastic Gradient Descent (SGD) is the primary optimization technique enabling online learning.

### SGD vs. Batch Gradient Descent

Unlike traditional batch gradient descent which computes gradients over the entire dataset, SGD updates model weights using individual training examples:

```mermaid
flowchart LR
    subgraph "Batch Gradient Descent"
        A1["Compute Gradient\nOver Full Dataset"] --> B1["Update\nWeights"] --> C1["Repeat"]
    end
    
    subgraph "Stochastic Gradient Descent"
        A2["Compute Gradient\nFor Single Sample"] --> B2["Update\nWeights"] --> C2["Next\nSample"] --> A2
    end
```

For regression tasks, SGD updates weights with:

$$
\begin{array}{rcl} w_0^{(t+1)} = w_0^{(t)} + \eta (y_i - w_0^{(t)} - w_1^{(t)}x_i) \\  w_1^{(t+1)} = w_1^{(t)} + \eta (y_i - w_0^{(t)} - w_1^{(t)}x_i)x_i \end{array}
$$

This approach allows for:
- Processing gigabytes of data without loading everything into memory
- Fast weight updates, although more iterations may be needed
- Continuous model updating as new data arrives

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:51-130]()

### Categorical Feature Processing

When working with categorical features in online learning, special techniques are required:

1. **Label Encoding**: Maps categorical values to numbers
   - Simple but introduces arbitrary ordering

2. **One-Hot Encoding**: Creates binary features for each category value
   - Effective but increases dimensionality

3. **Hashing Trick**: Uses hash functions to map feature-value pairs to indices
   - Enables fixed-size feature vectors regardless of vocabulary size
   - Handles previously unseen values
   - Rare collisions act as regularization

```mermaid
flowchart TD
    subgraph "Categorical Feature Processing"
        A["Categorical\nFeature"] --> B["Label Encoding"]
        A --> C["One-Hot Encoding"]
        A --> D["Hashing Trick"]
        
        B --> B1["Simple\nImplementation"]
        B --> B2["Introduces\nOrdering"]
        
        C --> C1["No Ordering\nBias"]
        C --> C2["Dimensionality\nExplosion"]
        
        D --> D1["Fixed\nDimensionality"]
        D --> D2["Handles New\nValues"]
        D --> D3["Collision\nTolerant"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:157-335]()

## Vowpal Wabbit

Vowpal Wabbit (VW) is an industrial-strength machine learning library designed for speed and scalability, particularly for online learning with large and high-dimensional datasets.

### Key Features of VW

- Fast training speed with online learning
- Built-in implementation of the hashing trick
- Optimized for high-dimensional sparse data
- Command-line interface for ease of use
- Multiple loss functions supported

### VW Data Format

VW has a specific input format:

```
[Label] [Importance] [Tag]|Namespace Features |Namespace Features ... |Namespace Features
```

Where:
- **Label**: The target value (1/-1 for classification, real values for regression)
- **Importance**: Sample weight
- **Tag**: Sample identifier
- **Namespace**: Feature space identifier
- **Features**: Features with optional weights (feature:weight)

Example:
```
1 1.0 |Subject WHAT car is this |Organization University of Maryland:0.5 College Park
```

### VW Workflow

```mermaid
flowchart LR
    A["Raw Data"] --> B["Convert to VW Format"]
    B --> C["Train VW Model"]
    C --> D["Save Model"]
    D --> E["Make Predictions"]
    E --> F["Evaluate Results"]
    
    subgraph "Command-line Interface"
        C1["vw -d data.vw --loss_function hinge -f model.vw"]
        D1["Model File (model.vw)"]
        E1["vw -i model.vw -t -d test.vw -p predictions.txt"]
    end
    
    C --> C1
    C1 --> D1
    D1 --> E1
    E1 --> F
```

### Usage Examples

VW is particularly effective for:

1. Text classification (news, reviews)
2. Large-scale binary and multiclass classification
3. Online learning scenarios where data comes in streams

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:336-837]()

## Time Series Analysis

Time series analysis involves working with data points organized by time, where temporal relationships between observations contain valuable information.

### Key Components of Time Series

```mermaid
flowchart TD
    A["Time Series\nComponents"] --> B["Trend"]
    A --> C["Seasonality"]
    A --> D["Residual/Noise"]
    
    B --> B1["Long-term\nDirection"]
    C --> C1["Regular\nPatterns"]
    C --> C2["Day/Week/Month/\nYear Cycles"]
    D --> D1["Random\nVariation"]
```

### Forecasting Methods

The repository implements several forecasting techniques:

1. **Moving Average**: Uses the average of previous values to predict future values
   ```
   ŷt = (1/k) Σ(n=1 to k) y(t-n)
   ```

2. **Exponential Smoothing**:
   - **Simple**: Weighted average with exponentially decreasing weights
     ```
     ŷt = α·yt + (1-α)·ŷ(t-1)
     ```
   - **Double**: Adds trend component
   - **Triple (Holt-Winters)**: Adds seasonal component

3. **ARIMA Models**: Combines autoregressive (AR), integration (I), and moving average (MA) components
   - SARIMA: Adds seasonal components

4. **Facebook Prophet**: Decomposable time series model with trend, seasonality, and holiday effects

### Forecast Evaluation Metrics

| Metric | Formula | Pros | Cons |
|--------|---------|------|------|
| MAE | (1/n)Σ\|yi-ŷi\| | Same unit as data, interpretable | Doesn't penalize large errors |
| RMSE | √((1/n)Σ(yi-ŷi)²) | Penalizes large errors | Different unit (squared) |
| MAPE | (100/n)Σ\|yi-ŷi\|/yi | Percentage, comparable across series | Undefined/problematic near zero |
| R² | 1 - SSres/SStot | Scale-free, comparable | Not always intuitive for time series |

Sources: [mlcourse_ai_jupyter_book/book/topic09/topic9_part1_time_series_python.md:34-175](), [mlcourse_ai_jupyter_book/book/topic09/topic9_part1_time_series_python.md:325-600]()

### Time Series Cross-Validation

Unlike standard cross-validation, time series CV preserves temporal structure:

```mermaid
flowchart LR
    subgraph "Rolling Window Validation"
        A["Train on t₁ to tₙ"] --> B["Predict tₙ₊₁ to tₙ₊ₖ"]
        B --> C["Expand Training\nWindow to tₙ₊ₖ"]
        C --> D["Predict tₙ₊ₖ₊₁ to tₙ₊₂ₖ"]
        D --> E["Continue\nuntil End"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/topic09/topic9_part1_time_series_python.md:603-660](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series.md:115-185]()

## Unsupervised Learning Techniques

Unsupervised learning techniques are used when data lacks labels, focusing on finding patterns and structure within the data.

### Principal Component Analysis (PCA)

PCA reduces dimensionality by projecting data onto orthogonal components that capture maximum variance:

```mermaid
flowchart TD
    A["Original Data\n(High Dimension)"] --> B["Compute\nCovariance Matrix"]
    B --> C["Find Eigenvectors\nand Eigenvalues"]
    C --> D["Select Top-k\nComponents"]
    D --> E["Project Data onto\nNew Space"]
    E --> F["Reduced Data\n(Lower Dimension)"]
```

Benefits of PCA:
- Reduces dimensionality while preserving information
- Eliminates multicollinearity
- Improves performance of algorithms sensitive to correlated features
- Enables visualization of high-dimensional data

Sources: [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:35-169](), [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:185-266]()

### Clustering Algorithms

The repository implements several clustering algorithms:

```mermaid
flowchart TD
    A["Clustering\nAlgorithms"] --> B["K-means"]
    A --> C["Affinity\nPropagation"]
    A --> D["Spectral\nClustering"]
    A --> E["Agglomerative\nClustering"]
    
    B --> B1["Fast, Simple"]
    B --> B2["Requires k"]
    
    C --> C1["Automatic k"]
    C --> C2["Slower"]
    
    D --> D1["Complex Clusters"]
    D --> D2["Graph-based"]
    
    E --> E1["Hierarchical"]
    E --> E2["Dendrogram\nVisualization"]
```

#### K-means Algorithm:
1. Select number of clusters k
2. Initialize k centroids randomly
3. Assign each point to closest centroid
4. Update centroids to cluster means
5. Repeat until convergence

#### Evaluation Metrics for Clustering:
- **External metrics** (require true labels):
  - Adjusted Rand Index (ARI)
  - Adjusted Mutual Information (AMI)
  - Homogeneity, completeness, V-measure
- **Internal metrics** (no true labels needed):
  - Silhouette coefficient

Sources: [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:271-482](), [mlcourse_ai_jupyter_book/book/topic07/topic7_pca_clustering.md:483-572]()

## Integration in Machine Learning Pipelines

These advanced techniques can be integrated into machine learning pipelines in different ways:

```mermaid
flowchart TD
    A["Data Sources"] --> B["Data Preprocessing"]
    B --> C["Feature Engineering"]
    
    C --> D1["Supervised Learning"]
    C --> D2["Unsupervised Learning"]
    C --> D3["Online Learning"]
    C --> D4["Time Series Analysis"]
    
    D1 --> E["Model Evaluation"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Deployment"]
    
    subgraph "Advanced Techniques"
        D2
        D3
        D4
    end
```

Key integration points:
- Use PCA before supervised learning to reduce dimensions
- Apply clustering for feature generation
- Choose online learning for large-scale problems
- Select appropriate time series methods for temporal data

Sources: [mlcourse_ai_jupyter_book/book/topic08/topic08_sgd_hashing_vowpal_wabbit.md:825-836](), [mlcourse_ai_jupyter_book/book/topic09/assignment09_time_series_solution.md:185-190]()

---

# Page: Community and Engagement

# Community and Engagement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yaspellerrc.json](.yaspellerrc.json)
- [README.md](README.md)
- [jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md](mlcourse_ai_jupyter_book/book/topic01/videolecture01.md)
- [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](mlcourse_ai_jupyter_book/book/topic02/videolecture02.md)

</details>



This page describes the community infrastructure and engagement mechanisms behind the mlcourse.ai project. It covers how the course community is structured, communication channels, the engagement model, rating system, contributors, and available resources. For information about course content organization, see [Course Content](#3), and for technical infrastructure details, see [Course Infrastructure](#2).

## Community Structure

The mlcourse.ai course is developed within the [OpenDataScience (ods.ai)](https://ods.ai) community, led by Yury Kashnitsky. The community structure enables collaboration, knowledge sharing, and support among participants.

### Community Organization Diagram

```mermaid
graph TD
    "ODS"["OpenDataScience (ods.ai)"] --> "mlcourseAI"["mlcourse.ai Community"]
    "mlcourseAI" --> "CommChannels"["Communication Channels"]
    "mlcourseAI" --> "CommunityRoles"["Community Roles"]
    "mlcourseAI" --> "SocialMedia"["Social Media Presence"]
    
    "CommChannels" --> "SlackChannel"["Slack (#mlcourse_ai_eng)"]
    "CommChannels" --> "MatrixPlatform"["Matrix (chat.ods.ai)"]
    "CommChannels" --> "GitHubDiscussions"["GitHub Issues/Discussions"]
    
    "CommunityRoles" --> "CourseLeader"["Course Leader"]
    "CommunityRoles" --> "Contributors"["Content Contributors"]
    "CommunityRoles" --> "Participants"["Course Participants"]
    
    "SocialMedia" --> "VKGroup"["VK Group"]
    "SocialMedia" --> "YouTubeChannel"["YouTube Channel"]
```

Sources: [README.md:122-124](), [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19](), [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17]()

### Communication Channels

The primary communication channels for the mlcourse.ai community are:

1. **Slack**: The `#mlcourse_ai_eng` channel (English) and `#edu_open_mlcourse` channel (Russian) on the OpenDataScience Slack workspace.
2. **Matrix**: As of September 2022, transition to Matrix (chat.ods.ai) is in progress as Slack has limited history retention (90 days).
3. **GitHub**: Issues and discussions on the project repository.
4. **VK Group**: For Russian-speaking audience.

## Course Engagement Model

The mlcourse.ai course employs a hybrid engagement model with both free and premium content components, designed to maintain quality while keeping the core materials accessible to all.

### Engagement System File Structure

```mermaid
graph TD
    "engagementSystem"["Engagement System Files"] --> "mainREADME"["README.md"]
    "mainREADME" --> "articlesSection"["Articles (lines 24-36)"]
    "mainREADME" --> "lecturesSection"["Lectures (lines 38-51)"]
    "mainREADME" --> "assignmentsSection"["Assignments (lines 53-66)"]
    "mainREADME" --> "bonusSection"["Bonus Assignments (lines 68-100)"]
    "mainREADME" --> "competitionsSection"["Competitions (lines 101-105)"]
    
    "engagementSystem" --> "resourcesFile"["resources.md"]
    "resourcesFile" --> "platformLinks"["Platform Links"]
    
    "engagementSystem" --> "ratingMD"["rating.md"]
    "ratingMD" --> "leaderboards"["Leaderboards"]
```

Sources: [README.md:16-99](), [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17]()

### Content Access Model

```mermaid
flowchart TD
    "CourseContent"["Course Content"] --> "FreeContent"["Free Core Content"]
    "CourseContent" --> "PremiumContent"["Premium Content"]
    
    "FreeContent" --> "Articles"["Articles (Medium/Habr)"]
    "FreeContent" --> "VideoLectures"["Video Lectures (YouTube)"]
    "FreeContent" --> "DemoAssignments"["Demo Assignments"]
    "FreeContent" --> "GitHubRepo"["GitHub Repository"]
    
    "PremiumContent" --> "BonusAssignments"["Bonus Assignments"]
    "PremiumContent" --> "Solutions"["Assignment Solutions"]
    
    "PremiumContent" --> "MonetizationModel"["Monetization"]
    "MonetizationModel" --> "Patreon"["Patreon ($17/month)"]
    "MonetizationModel" --> "Boosty"["Boosty (Russian platform)"]
```

Sources: [README.md:16-20](), [README.md:68-100]()

The engagement model includes:

- **Free Core Content**: Articles, video lectures, demo assignments, and repository access
- **Premium Content**: Non-demo assignments with solutions (available through Patreon or Boosty)
- **Self-paced Learning**: The course is currently in self-paced mode
- **Kaggle Competitions**: "Catch Me If You Can", "Medium article popularity prediction", and "DotA 2 winner prediction"

## Rating System

The mlcourse.ai rating system tracks participant progress and ranks performance across course activities, providing motivation and recognition for excellence.

### Rating System Structure

```mermaid
graph TD
    "RatingSystem"["Rating System"] --> "Activities"["Course Activities"]
    "Activities" --> "AssignmentPoints"["Assignment Completion"]
    "Activities" --> "CompetitionPoints"["Competition Performance"]
    "Activities" --> "ContributionPoints"["Course Contributions"]
    
    "RatingSystem" --> "Implementation"["Implementation"]
    "Implementation" --> "sessionRating"["Session Ratings"]
    "Implementation" --> "leaderboards"["Published Leaderboards"]
    
    "sessionRating" --> "topPerformers"["Top Performers Lists"]
    "leaderboards" --> "ratingMD"["rating.md"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:9-341]()

The rating system includes:

- **Session-based tracking**: Each course session maintains its own leaderboard
- **Comprehensive evaluation**: Points for assignments, competitions, and contributions
- **Recognition**: Top performers are listed in the rating.md file and on the website
- **Historical records**: Past session top performers are preserved

The top performers lists show the excellence achieved throughout various mlcourse.ai sessions, with detailed leaderboards dating back to 2018.

## Contributors

The mlcourse.ai course is developed through collaborative efforts within the OpenDataScience community, with over 100 contributors helping in various capacities.

### Contributor Structure and Recognition

```mermaid
graph TD
    "Contributors"["Contributors System"] --> "ContributorRoles"["Contributor Roles"]
    "ContributorRoles" --> "CourseLeader"["Course Leader (Yury Kashnitsky)"]
    "ContributorRoles" --> "CoreDevs"["Core Developers"]
    "ContributorRoles" --> "ContentAuthors"["Content Authors"]
    "ContributorRoles" --> "Translators"["Translators & Editors"]
    "ContributorRoles" --> "TechSupport"["Technical Support"]
    
    "Contributors" --> "Recognition"["Recognition"]
    "Recognition" --> "contributorsMD"["contributors.md File"]
    "Recognition" --> "READMECredits"["README.md Credits"]
    "Recognition" --> "GitHubContributors"["GitHub Contributors"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19](), [README.md:119-120]()

Key contributors include:

| Contributor | Role/Contribution |
|-------------|-------------------|
| Yury Kashnitsky | Course Leader, Author |
| Alexey Natekin | ODS Community Development |
| Egor Polusmak | Translation, Proof-reading |
| Ekaterina Demidova et al. | Article authoring/co-authoring |
| Vladimir Iglovikov | Course promotion |
| Aleksandr Lozhechnik | Website support |
| Kirill Vlasov | Organizational support |
| Tatiana Arkhipova | ODS.ai hosting support |

The contributors' page acknowledges those who have made significant contributions to the project, highlighting the collaborative nature of the course development.

## Resources and Platforms

The mlcourse.ai content is distributed across multiple platforms, making it accessible to diverse audiences.

### Resource Distribution

```mermaid
graph TD
    "mlcourseAI"["mlcourse.ai Resources"] --> "Primary"["Primary Resources"]
    "mlcourseAI" --> "Secondary"["Secondary Resources"]
    "mlcourseAI" --> "CommunityChannels"["Community Channels"]
    
    "Primary" --> "MainWebsite"["Main Website (mlcourse.ai)"]
    "Primary" --> "GitHubRepo"["GitHub Repository"]
    "Primary" --> "JupyterBook"["Jupyter Book Content"]
    
    "Secondary" --> "KaggleDataset"["Kaggle Dataset"]
    "Secondary" --> "MediumArticles"["Medium Articles"]
    "Secondary" --> "YouTubeLectures"["YouTube Lectures"]
    "Secondary" --> "HabrArticles"["Habr Articles (Russian)"]
    
    "CommunityChannels" --> "SlackChannels"["Slack Channels"]
    "CommunityChannels" --> "MatrixChannels"["Matrix (chat.ods.ai)"]
    "CommunityChannels" --> "VKGroup"["VK Group"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17](), [README.md:19-37]()

Available resources include:

1. **Primary Resources**:
   - [mlcourse.ai](https://mlcourse.ai) - Main website with Jupyter Book
   - GitHub repository - All course materials and code
   - Self-paced course guides

2. **Content Platforms**:
   - YouTube - Video lectures in English and Russian
   - Medium - English articles
   - Habr - Russian articles
   - Kaggle - Notebooks and datasets

3. **Communication Channels**:
   - Slack/Matrix - Community discussions
   - VK group - Russian-speaking audience updates

## Citation and Academic Recognition

The mlcourse.ai course has established a formal citation format for academic and professional reference, highlighting its recognition as a valuable educational resource.

```
@misc{mlcourse_ai,
    author = {Kashnitsky, Yury},
    title = {mlcourse.ai – Open Machine Learning Course},
    year = {2020},
    publisher = {GitHub},
    journal = {GitHub repository},
    howpublished = {\url{https://github.com/Yorko/mlcourse.ai}},
}
```

Source: [README.md:107-120]()

## Course Participation Process

The typical participant journey through mlcourse.ai follows a structured path while allowing for flexibility in participation level.

```mermaid
flowchart LR
    "Start"["New Participant"] --> "CoreContentStudy"["Study Core Content"]
    "CoreContentStudy" --> "DemoAssignments"["Complete Demo Assignments"]
    
    "DemoAssignments" --> "CasualTrack"["Casual Track: Continue Self-Study"]
    "DemoAssignments" --> "CommittedTrack"["Committed Track: Join Premium"]
    
    "CommittedTrack" --> "BonusAssignments"["Complete Bonus Assignments"]
    "CommittedTrack" --> "Competitions"["Participate in Competitions"]
    "CommittedTrack" --> "Rating"["Receive Course Rating"]
    
    "CommunityEngagement"["Community Engagement"] --- "Start"
    "CommunityEngagement" --- "CoreContentStudy"
    "CommunityEngagement" --- "CommittedTrack"
```

Sources: [README.md:21-66](), [README.md:101-105]()

Participants can choose their level of engagement, from casual self-study using the free materials to deeper involvement through premium content, competitions, and community participation.

---

# Page: Contributors and Community

# Contributors and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yaspellerrc.json](.yaspellerrc.json)
- [README.md](README.md)
- [jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part3_feature_importance.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [mlcourse_ai_jupyter_book/book/topic01/videolecture01.md](mlcourse_ai_jupyter_book/book/topic01/videolecture01.md)
- [mlcourse_ai_jupyter_book/book/topic02/videolecture02.md](mlcourse_ai_jupyter_book/book/topic02/videolecture02.md)

</details>



This page documents the people behind mlcourse.ai and the community structure that supports it. It covers the core contributors, community engagement channels, and participation models. For information about the rating system used to track student progress, see [Rating System](#5.2).

## Core Leadership and Development Team

The mlcourse.ai project is led by [Yury Kashnitsky (yorko)](https://yorko.github.io/), who has both a Ph.D. in applied math and is a Kaggle Competitions Master. The course was designed to achieve a balance between theoretical foundations and practical applications.

While Yury leads the project, mlcourse.ai is developed by the broader [OpenDataScience (ods.ai)](https://ods.ai) community, with more than 100 members contributing to its development.

```mermaid
graph TD
    subgraph "Core Team Structure"
        Yorko["Yury Kashnitsky\nLead Developer"] --> CoreContrib["Core Contributors"]
        Yorko --> ODS["OpenDataScience\nods.ai Community"]
        ODS --> Community["Community Contributors"]
        CoreContrib --- CourseContent["Course Content\nDevelopment"]
        Community --- CourseContent
        Community --- CourseSupport["Course Support\n& Maintenance"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/extra/contributors.md:1-19](), [README.md:14-19]()

## Key Contributors

The project has benefited from numerous significant contributors who have helped in various capacities:

| Contributor | Contribution Areas |
|-------------|-------------------|
| Alexey Natekin | OpenDataScience community development |
| Egor Polusmak | Translation and proofreading |
| Ekaterina Demidova | Content authoring |
| Mariya Mansurova | Content authoring |
| Pavel Nesterov | Content authoring |
| Vitaliy Radchenko | Content authoring |
| Arseny Kravchenko | Content authoring |
| Sergey Korolev | Content authoring |
| Dmitry Sergeev | Content authoring |
| Vladimir Iglovikov | Course promotion |
| Aleksandr Lozhechnik | Website maintenance |
| Kirill Vlasov | Organizational support |
| Tatiana Arkhipova | Organizational support for ods.ai hosting |

```mermaid
flowchart TD
    subgraph "Contributor Roles"
        Contributors["Contributors"] --- AuthoringTeam["Authoring Team"]
        Contributors --- TechnicalTeam["Technical Support"]
        Contributors --- OrgTeam["Organizational Support"]
        Contributors --- TranslationTeam["Translation Team"]
        
        AuthoringTeam --> Articles["Articles & Course Materials"]
        TechnicalTeam --> Website["Website & Infrastructure"]
        OrgTeam --> Events["Events & Community Management"]
        TranslationTeam --> Localization["Multi-language Support\n(English, Russian, Chinese)"]
    end
```

Sources: [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19]()

## Community Structure and Engagement

The mlcourse.ai community operates within the broader OpenDataScience (ods.ai) ecosystem, with specific channels dedicated to course discussions and support.

### Communication Channels

```mermaid
flowchart LR
    subgraph "Communication Flow"
        User["Course User/Participant"] --> CommunicationChannels["Communication Channels"]
        
        CommunicationChannels --> SlackChannel["Slack\n#mlcourse_ai_eng channel"]
        CommunicationChannels --> MatrixChannel["Matrix\nchat.ods.ai"]
        CommunicationChannels --> VKGroup["VK Group\nRussian audience"]
        CommunicationChannels --> YouTubeChannel["YouTube\nLectures & Interviews"]
        
        SlackChannel --> CourseDiscussions["Course Discussions"]
        MatrixChannel --> CourseDiscussions
        CourseDiscussions --> QuestionsAnswers["Q&A\nProblem Solving"]
    end
```

Primary communication channels include:

- **Slack**: The `#mlcourse_ai_eng` channel for English discussions and `#edu_open_mlcourse` for Russian discussions
- **Matrix**: A transition to [chat.ods.ai](https://chat.ods.ai/) is in progress
- **YouTube**: [Playlist](https://www.youtube.com/watch?v=QKTuw4PNOsU&list=PLVlY_7IJCMJeRfZ68eVfEcu-UcN9BbwiX) with lectures in English
- **VK**: [Group](https://vk.com/mlcourse) for Russian-speaking audience

Note: As of September 2022, ODS Slack can't invite new users, and only 90-day history is retained, which is why there's a transition to Matrix.

Sources: [README.md:120-125](), [mlcourse_ai_jupyter_book/book/extra/resources.md:9-18]()

## Contribution and Support Model

The course operates on a hybrid model combining open-source contribution with optional paid support.

```mermaid
flowchart TD
    subgraph "Contribution & Support Model"
        Involvement["Community Involvement"] --> OpenSource["Open Source Contributions"]
        Involvement --> FinancialSupport["Financial Support Options"]
        
        OpenSource --> GitHub["GitHub\nPull Requests"]
        OpenSource --> ContentEditing["Content Editing\n& Proofreading"]
        OpenSource --> Translation["Translation"]
        
        FinancialSupport --> Patreon["Patreon"]
        FinancialSupport --> Boosty["Boosty (Russian)"]
        FinancialSupport --> KoFi["Ko-Fi"]
        
        Patreon --> BonusContent["Bonus Assignments\n& Premium Content"]
    end
```

### Open Source Contributions

The course materials are hosted on [GitHub](https://github.com/Yorko/mlcourse.ai) under a Creative Commons license (CC BY-NC-SA 4.0), allowing modifications and redistribution for non-commercial purposes with attribution.

Contributors can help with:
- Creating or improving content
- Translating materials
- Fixing errors
- Improving technical infrastructure

### Financial Support and Premium Content

While the core course is free, there are options for financial support through:

- [Patreon](https://www.patreon.com/ods_mlcourse)
- [Ko-Fi](https://ko-fi.com/mlcourse_ai)
- [Boosty](https://boosty.to/ods_mlcourse) (for Russian speakers)

Supporters at the "Bonus Assignments" tier gain access to premium content, including non-demo versions of assignments and detailed solutions. This optional paid content helps cover operational costs while maintaining the open nature of the core course.

Sources: [README.md:16-17](), [README.md:68-97]()

## Course Participation Model

The course operates in a self-paced mode, allowing learners to progress through the materials at their own speed.

```mermaid
flowchart TD
    subgraph "Course Participation Model"
        Learner["Course Participant"] --> LearningPath["Learning Path"]
        
        LearningPath --> FreeMaterials["Free Core Content"]
        LearningPath --> OptionalPremium["Optional Premium Content"]
        
        FreeMaterials --> Articles["Articles"]
        FreeMaterials --> VideoLectures["Video Lectures"]
        FreeMaterials --> DemoAssignments["Demo Assignments"]
        FreeMaterials --> KaggleCompetitions["Kaggle Competitions"]
        
        OptionalPremium --> BonusAssignments["Bonus Assignments"]
        OptionalPremium --> Solutions["Detailed Solutions"]
        
        DemoAssignments --> Ratings["Performance Tracking"]
        BonusAssignments --> Ratings
        KaggleCompetitions --> Ratings
    end
```

### Rating System

A motivating feature of previous mlcourse.ai sessions was a leaderboard system that tracked participant performance across:

- Completed assignments
- Kaggle competition results
- Written tutorials
- Individual projects

Top performers from each session are recognized on the [Rating page](#5.2). This recognition system fostered a competitive yet collaborative learning environment during the active sessions of the course.

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:1-10]()

## Academic Citation

For academic purposes, mlcourse.ai can be cited using the following BibTeX record:

```
@misc{mlcourse_ai,
    author = {Kashnitsky, Yury},
    title = {mlcourse.ai – Open Machine Learning Course},
    year = {2020},
    publisher = {GitHub},
    journal = {GitHub repository},
    howpublished = {\url{https://github.com/Yorko/mlcourse.ai}},
}
```

Sources: [README.md:107-120]()

## Community Impact

The mlcourse.ai project represents a significant collaborative achievement in open education. With contributions from over 100 community members and thousands of participants across multiple sessions, it demonstrates the power of community-driven educational initiatives in data science.

The course's structure - balancing theory with practice, maintaining openness while offering premium options, and fostering a supportive community - has created a sustainable model for open source education in the machine learning field.

Sources: [mlcourse_ai_jupyter_book/book/extra/contributors.md:9-19](), [README.md:14-19]()

---

# Page: Rating System

# Rating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/index.md](mlcourse_ai_jupyter_book/book/index.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)
- [mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md](mlcourse_ai_jupyter_book/book/topic02/bonus_assignment02_visual_analysis.md)

</details>



The Rating System is a motivational feature of mlcourse.ai that tracks participant performance across various course activities. It serves as a competitive element to encourage participation and excellence by publicly acknowledging top performers from each course session. For information about the contributors to mlcourse.ai, see [Contributors and Community](#5.1).

## System Overview

The Rating System collects data from various participant activities and calculates a final score for each participant. These scores are used to rank participants on a leaderboard, with the top 100 performers of each session recognized on the Rating page of the mlcourse.ai website.

Sources: [mlcourse_ai_jupyter_book/book/index.md:77-79](), [mlcourse_ai_jupyter_book/book/extra/rating.md:9-10]()

## Contributions to the Rating

The final rating is built from all activities in the course:

- Regular assignments (demo assignments in `book/{topic}/demo.ipynb`)
- Bonus assignments (premium content from Patreon/Boosty)
- Kaggle Inclass competitions (e.g., "Alice" from `bonus04` and "Medium" from `bonus06`)
- ML/DS tutorials (writing assignments, listed in `tutorials.md`)
- Completed individual projects

This comprehensive approach ensures that participants are evaluated across a wide range of skills and knowledge. For more information about assignments, see [Assignments and Evaluation](#3.2).

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:9-10](), [mlcourse_ai_jupyter_book/book/index.md:56-56]()

## Rating Calculation Flow

```mermaid
flowchart TD
    Participant["Participant (User)"] --> RegularAssignments["Regular Assignments (Demo Assignments in book/{topic}/demo.ipynb)"]
    Participant --> BonusAssignments["Bonus Assignments (Premium Content from Patreon/Boosty)"]
    Participant --> KaggleCompetitions["Kaggle Inclass Competitions (e.g., 'Alice', 'Medium' from bonus04, bonus06)"]
    Participant --> Tutorials["ML/DS Tutorials (Writing Assignment, listed in tutorials.md)"]
    Participant --> Projects["Individual Projects"]
    
    RegularAssignments --> FinalRating["Final Rating Calculation (Session Rating)"]
    BonusAssignments --> FinalRating
    KaggleCompetitions --> FinalRating
    Tutorials --> FinalRating
    Projects --> FinalRating
    
    FinalRating --> Leaderboard["Leaderboard Ranking (Top 100 Performers)"]
    Leaderboard --> Recognition["Recognition on Rating Page (mlcourse_ai_jupyter_book/book/extra/rating.md)"]
```

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:9-10](), [mlcourse_ai_jupyter_book/book/index.md:56-56](), [mlcourse_ai_jupyter_book/book/index.md:77-79]()

## Rating System Integration

```mermaid
flowchart TD
    RatingSystem["Rating System (Final Rating Calculation)"] --> Leaderboards["Leaderboards (Top 100 Performers)"]
    
    RegularAssignments["Regular Assignments (Demo Assignments in book/{topic}/demo.ipynb)"] --> RatingSystem
    BonusAssignments["Bonus Assignments (Premium Content from Patreon/Boosty)"] --> RatingSystem
    KaggleCompetitions["Kaggle Inclass Competitions (e.g., 'Alice', 'Medium' from bonus04, bonus06)"] --> RatingSystem
    Tutorials["ML/DS Tutorials (Writing Assignment, listed in tutorials.md)"] --> RatingSystem
    Projects["Individual Projects"] --> RatingSystem
    
    Leaderboards --> Recognition["Recognition on Rating Page (mlcourse_ai_jupyter_book/book/extra/rating.md)"]
    Communication["Communication (Slack channel #mlcourse_ai_eng, Matrix)"] --- RatingSystem
```

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:9-10](), [mlcourse_ai_jupyter_book/book/index.md:56-56](), [mlcourse_ai_jupyter_book/book/index.md:77-79](), [mlcourse_ai_jupyter_book/book/extra/resources.md:11-11]()

## Historical Sessions and Recognition

The top 100 performers of each session are listed on the Rating page of the mlcourse.ai website. This recognition serves as additional motivation for participants and facilitates networking among high-achieving members of the community. The Rating page provides contact information for each top performer, including email addresses, LinkedIn profiles, and GitHub accounts.

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:14-342](), [mlcourse_ai_jupyter_book/book/index.md:77-79]()

### Historical Sessions Overview

The mlcourse.ai course has held several sessions from 2018 to 2019, each with its own set of top performers:

| Session | Time Period | Participants | Notes |
|---------|-------------|--------------|-------|
| 6th | Fall 2019 | ~2300 | Final rating available at [bit.ly/2mbv5FF](https://bit.ly/2mbv5FF) |
| 5th | Spring 2019 | ~1600 | Final rating available at [drive.google.com/open?id=1LAy1eK8vIONzIWgcCEaVmhKPSj579zK5lrECf_tQT60](https://drive.google.com/open?id=1LAy1eK8vIONzIWgcCEaVmhKPSj579zK5lrECf_tQT60) |
| 4th | Fall 2018 | ~2200 | Final rating available at [goo.gl/vMHdED](https://goo.gl/vMHdED) |
| 3rd | Spring 2018 | ~200 (English)<br>~1826 (Russian) | English version was experimental at that time |

For more information about additional learning materials and tutorials, see [Resources and Tutorials](#5.3).

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:11-342](), [mlcourse_ai_jupyter_book/book/index.md:77-79]()

### Historical Sessions Structure

```mermaid
flowchart TD
    Sessions["mlcourse.ai Sessions"] --> Session6["6th Session (Fall 2019, ~2300 participants)"]
    Sessions --> Session5["5th Session (Spring 2019, ~1600 participants)"]
    Sessions --> Session4["4th Session (Fall 2018, ~2200 participants)"]
    Sessions --> Session3["3rd Session (Spring 2018)"]
    
    Session3 --> EnglishVersion["English Version (~200 participants)"]
    Session3 --> RussianVersion["Russian Version (~1826 participants)"]
    
    Session6 --> TopPerformers["Top 100 Performers (Stored in rating.md)"]
    Session5 --> TopPerformers
    Session4 --> TopPerformers
    EnglishVersion --> TopPerformers
    RussianVersion --> TopPerformers
```

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:11-342]()

## Rating Page Structure

The Rating page in the mlcourse.ai website follows a structured format with the following components:

1. **Session Heading**: Identifies the specific course session
2. **Participant Count**: Indicates the total number of participants for context
3. **Final Rating Link**: References the complete ranking document
4. **Numbered List**: Ordered list of top performers (1-100)
5. **Participant Information**:
   - Full name
   - Contact information (email, LinkedIn, GitHub)
   - Additional links when available

The Rating page serves both as recognition for top performers and as a networking resource for the mlcourse.ai community.

Sources: [mlcourse_ai_jupyter_book/book/extra/rating.md:11-342]()

---

# Page: Resources and Tutorials

# Resources and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb](jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb)
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb](jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb)
- [mlcourse_ai_jupyter_book/_static/img/SCORE_CVD_eng.png](mlcourse_ai_jupyter_book/_static/img/SCORE_CVD_eng.png)
- [mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png](mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png)
- [mlcourse_ai_jupyter_book/_static/img/flight_delays.jpg](mlcourse_ai_jupyter_book/_static/img/flight_delays.jpg)
- [mlcourse_ai_jupyter_book/_static/img/topic2-teaser.jpg](mlcourse_ai_jupyter_book/_static/img/topic2-teaser.jpg)
- [mlcourse_ai_jupyter_book/_static/img/tsne_mnist.png](mlcourse_ai_jupyter_book/_static/img/tsne_mnist.png)
- [mlcourse_ai_jupyter_book/_static/program/program.svg](mlcourse_ai_jupyter_book/_static/program/program.svg)
- [mlcourse_ai_jupyter_book/book/extra/contributors.md](mlcourse_ai_jupyter_book/book/extra/contributors.md)
- [mlcourse_ai_jupyter_book/book/extra/rating.md](mlcourse_ai_jupyter_book/book/extra/rating.md)
- [mlcourse_ai_jupyter_book/book/extra/resources.md](mlcourse_ai_jupyter_book/book/extra/resources.md)
- [mlcourse_ai_jupyter_book/book/extra/tutorials.md](mlcourse_ai_jupyter_book/book/extra/tutorials.md)
- [mlcourse_ai_jupyter_book/book/prereqs/docker.md](mlcourse_ai_jupyter_book/book/prereqs/docker.md)
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md](mlcourse_ai_jupyter_book/book/prereqs/software_devops.md)

</details>



This page provides a comprehensive overview of the learning resources and tutorials available for students of mlcourse.ai. Here you'll find information about official course materials, student-created tutorials, and guidance on how to access these resources to enhance your learning experience. For information about the course contributors, see [Contributors](#5.1), and for details about the rating system, see [Rating System](#5.2).

## Official Course Resources

The mlcourse.ai course offers a variety of resources to support your learning journey. These resources are designed to be complementary, allowing you to choose the format that works best for your learning style.

```mermaid
graph TD
    subgraph "Repository Structure"
        Repo["GitHub: yorko/mlcourse.ai"]
        JB["mlcourse_ai_jupyter_book/"]
        JN["jupyter_english/"]
        JR["jupyter_russian/"]
        Data["data/"]
        Docker["docker_files/Dockerfile"]
    end
    
    subgraph "Resources Documentation"
        Resources["book/extra/resources.md"]
        Tutorials["book/extra/tutorials.md"]
        Contributors["book/extra/contributors.md"]
        Rating["book/extra/rating.md"]
        SoftwareSetup["book/prereqs/software_devops.md"]
        DockerSetup["book/prereqs/docker.md"]
    end
    
    Repo --> JB
    Repo --> JN
    Repo --> JR
    Repo --> Data
    Repo --> Docker
    
    JB --> Resources
    JB --> Tutorials
    JB --> Contributors
    JB --> Rating
    JB --> SoftwareSetup
    JB --> DockerSetup
```

Sources: 
- [mlcourse_ai_jupyter_book/book/extra/resources.md]()
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md]()

The following table summarizes the main external resources that complement the course materials:

| Resource | Description | Access Method |
|----------|-------------|------------------|
| OpenDataScience | Community with dedicated channels for course discussions | Slack: #mlcourse_ai_eng (English), #edu_open_mlcourse (Russian), Matrix: chat.ods.ai |
| YouTube Playlists | Video lectures in English and Russian, plus interviews with DS experts | [English Lectures](https://www.youtube.com/watch?v=QKTuw4PNOsU&list=PLVlY_7IJCMJeRfZ68eVfEcu-UcN9BbwiX), [Russian Lectures](https://www.youtube.com/playlist?list=PLVlY_7IJCMJdgcCtQfzj5j8OVB_Y0GJCl), [Interviews](https://www.youtube.com/watch?v=qV3yjIyj7Dc&list=PLVlY_7IJCMJcym_TSmUIHvjplq6OjiFx9) |
| Kaggle Dataset | Materials accessible through browser without local setup | [mlcourse.ai Dataset](https://www.kaggle.com/kashnitsky/mlcourse) |
| Medium Articles | Past course content in English (not updated) | [Open Machine Learning Course](https://medium.com/open-machine-learning-course) |
| Habr.com Articles | Past course content in Russian (not updated) | [ODS Company Blog](https://habr.com/ru/company/ods/blog/322626/) |
| VK Group | Russian-speaking community (updated infrequently) | [mlcourse.ai Group](https://vk.com/mlcourse) |

Sources:
- [mlcourse_ai_jupyter_book/book/extra/resources.md:9-17]()

## Environment Setup Options

To access and work with course materials, several environment options are available to accommodate different preferences and technical constraints:

```mermaid
graph TD
    subgraph "Environment Setup Options"
        Browser["Browser-based Options"]
        Local["Local Installation"]
        Container["Containerized Environment"]
    end
    
    subgraph "Browser Options"
        Kaggle["Kaggle Notebooks<br/>mlcourse.ai Dataset"]
        Azure["Azure ML"]
    end
    
    subgraph "Local Options"
        Poetry["Poetry<br/>pyproject.toml"]
        Anaconda["Anaconda<br/>numpy/pandas/sklearn/jupyter"]
        Pip["Pip<br/>Manual Package Installation"]
    end
    
    subgraph "Container Option"
        Docker["Docker<br/>docker_files/Dockerfile"]
        Scripts["Shell Scripts<br/>run_docker_jupyter.sh"]
        WindowsScript["run_docker_jupyter_windows.cmd"]
    end
    
    Browser --> Kaggle
    Browser --> Azure
    
    Local --> Poetry
    Local --> Anaconda
    Local --> Pip
    
    Container --> Docker
    Container --> Scripts
    Container --> WindowsScript
```

Sources:
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:24-66]()
- [mlcourse_ai_jupyter_book/book/prereqs/docker.md:10-58]()

### Browser-based Options

For the easiest start without any local installations:

- **Kaggle Notebooks**: Visit the [mlcourse.ai Kaggle Dataset](https://www.kaggle.com/kashnitsky/mlcourse) and fork notebooks (recommended for beginners)
- **Azure ML**: Another cloud-based option for running notebooks

### Local Installation

For a setup on your local machine:

- **Poetry**: Install dependencies using:
  ```
  curl -sSL https://raw.githubusercontent.com/python-poetry/poetry/master/get-poetry.py | python -
  poetry install
  ```

- **Anaconda**: Contains most required libraries pre-installed
- **Pip**: Manually install packages like `NumPy`, `Pandas`, `Sklearn`, `Xgboost`, `Vowpal Wabbit`, etc.

### Docker Container

For a containerized approach with all dependencies pre-configured:

- Use the provided Dockerfile in the `docker_files` directory
- Run the script for your OS:
  - Linux/macOS: `bash run_docker_jupyter.sh`
  - Windows: `run_docker_jupyter_windows.cmd`

## Accessing Jupyter Book Content

The mlcourse.ai website is rendered as a Jupyter Book with executable content. You can:

1. Clone the repository: `git clone https://github.com/Yorko/mlcourse.ai`
2. Build the book: `jupyter-book build mlcourse_ai_jupyter_book` (takes about an hour)
3. Open the HTML file: `mlcourse_ai_jupyter_book/_build/html/index.html`
4. Download any page as a Jupyter Notebook using the download button on the website

Sources:
- [mlcourse_ai_jupyter_book/book/prereqs/software_devops.md:86-105]()
- [mlcourse_ai_jupyter_book/_static/img/download_as_jupyter.png]()

## Student-Created Tutorials

As part of the course assignments, students created tutorials on various ML/DS topics. These tutorials provide additional perspectives and hands-on examples that complement the main course materials.

```mermaid
graph TD
    subgraph "Student Tutorial Organization"
        TutPage["tutorials.md (Central Index)"]
        Fall18["Fall 2018 Session<br/>43 Tutorials"]
        Spring19["Spring 2019 Session<br/>30 Tutorials"]
    end
    
    subgraph "Selected Tutorial Topics"
        Vis["Data Visualization<br/>Plotly, Bokeh, Matplotlib"]
        Models["ML Models<br/>Semi-supervised Learning, Neural Nets"]
        FeatureEng["Feature Engineering<br/>Categorical Encoding, Selection"]
        Tools["ML Tools<br/>Hyperopt, Vowpal Wabbit, AutoML"]
        Special["Special Topics<br/>Time Series, Network Analysis"]
        Practical["Practical Skills<br/>Web Scraping, Deployment"]
    end
    
    TutPage --> Fall18
    TutPage --> Spring19
    
    Fall18 --> Vis
    Fall18 --> Models
    Fall18 --> FeatureEng
    Fall18 --> Tools
    Fall18 --> Special
    Fall18 --> Practical
    
    Spring19 --> Vis
    Spring19 --> Models
    Spring19 --> FeatureEng
    Spring19 --> Tools
    Spring19 --> Special
    Spring19 --> Practical
```

Sources:
- [mlcourse_ai_jupyter_book/book/extra/tutorials.md:1-72]()

### Fall 2018 Session Tutorials

The Fall 2018 session produced 43 student tutorials on topics including:

- Plotly for interactive plots
- Network Analysis with NetworkX
- Feature engineering techniques
- Handling categorical data
- Hyperparameter tuning with Hyperopt
- Time series analysis with LSTM
- Statistical hypothesis testing
- ML model deployment
- Regular expressions

### Spring 2019 Session Tutorials

The Spring 2019 session produced about 30 tutorials on topics including:

- Handling imbalanced data with imbalance-learn
- LDA, PCA and topic modeling
- Visualization with Bokeh
- Autoencoders and t-SNE
- Implementing gradient descent algorithms
- ML interpretability techniques
- Chemistry research with RDKit & mol2vec
- Bayesian optimization
- Collaborative filtering with PySpark
- AutoML with H2O

## Advanced Topic Resources

The course covers several advanced topics with additional resources and specialized content.

### Vowpal Wabbit and Stochastic Gradient Descent

Topic 8 covers the following concepts and techniques for working with large-scale machine learning:

- Stochastic Gradient Descent (SGD) algorithm for online learning
- Handling categorical features with Label Encoding, One-Hot Encoding, and Hashing
- Vowpal Wabbit for efficient large-scale learning
- Processing text data efficiently for machine learning
- Multi-class classification and regression tasks

Sources:
- [jupyter_russian/topic08_sgd_hashing_vowpal_wabbit/topic8_sgd_hashing_vowpal_wabbit.ipynb:18-42]()

### Ensemble Methods

Topic 5 covers essential ensemble techniques:

- Bagging (Bootstrap aggregation) for reducing variance
- Bootstrap methods for statistical estimation
- Random Forests implementation and optimization
- Feature importance estimation
- Parallel training strategies

Sources:
- [jupyter_russian/topic05_bagging_rf/topic5_part1_bagging.ipynb:18-63]()

## Visualization Examples

The course and tutorials feature various visualization techniques to help understand complex concepts:

- t-SNE for high-dimensional data visualization
![t-SNE MNIST example](/_static/img/tsne_mnist.png)

- Interactive visualizations for exploratory data analysis
![EDA example](/_static/img/topic2-teaser.jpg)

- Practical applications such as flight delay analysis
![Flight delays](/_static/img/flight_delays.jpg)

Sources:
- [mlcourse_ai_jupyter_book/_static/img/tsne_mnist.png]()
- [mlcourse_ai_jupyter_book/_static/img/topic2-teaser.jpg]()
- [mlcourse_ai_jupyter_book/_static/img/flight_delays.jpg]()

## Community Contributions

The course encourages community contributions. If you'd like to create your own tutorial or improve existing materials, you can:

1. Fork the repository
2. Create or modify content
3. Submit a pull request

For more information about contributors who have helped develop the course, see the [Contributors](#5.1) page.