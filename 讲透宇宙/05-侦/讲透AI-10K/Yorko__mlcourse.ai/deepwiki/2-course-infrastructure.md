<!-- source: DeepWiki mcp.deepwiki.com · repo Yorko/mlcourse.ai · page 2 Course Infrastructure · fetched 2026-11-19 -->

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

