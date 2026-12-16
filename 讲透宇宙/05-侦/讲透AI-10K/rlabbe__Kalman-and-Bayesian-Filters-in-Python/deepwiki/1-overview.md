<!-- source: DeepWiki mcp.deepwiki.com · repo rlabbe/Kalman-and-Bayesian-Filters-in-Python · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Preface.ipynb](00-Preface.ipynb)
- [README.md](README.md)
- [book_format.py](book_format.py)
- [environment.yml](environment.yml)
- [table_of_contents.ipynb](table_of_contents.ipynb)

</details>



## Purpose and Scope

"Kalman and Bayesian Filters in Python" is an educational book designed to teach Kalman and Bayesian filtering techniques in an interactive, code-driven format. The book uses Jupyter Notebooks to combine explanatory text, mathematical equations, Python code, and visualizations, allowing readers to understand and experiment with filtering algorithms in real-time.

This overview page introduces the purpose of the repository, its organization, and ways to access and use the content. For specific information about setting up your environment and running the code, see [Getting Started](#1.2).

Sources: [README.md:4-4](), [README.md:19-36]()

## What are Kalman and Bayesian Filters?

Kalman and Bayesian filters are algorithms used to estimate the state of a system when measurements are noisy and uncertain. These filters mathematically combine noisy sensor data with predictions from system models to produce more accurate estimates than either source alone.

As described in the book:

> The world is full of data and events that we want to measure and track, but we cannot rely on sensors to give us perfect information. [...] Kalman and Bayesian filters blend our noisy and limited knowledge of how a system behaves with the noisy and limited sensor readings to produce the best possible estimate of the state of the system.

First used on the Apollo missions to the moon, these filters now appear in aircraft, submarines, cruise missiles, financial market prediction, robotics, IoT sensors, laboratory instruments, chemical plants, medical imaging, and more.

Sources: [README.md:21-36](), [00-Preface.ipynb:80-96]()

## Book Organization and Learning Path

The book follows a progressive learning path, introducing concepts in a logical sequence that builds from simple to complex:

```mermaid
graph TD
    subgraph "Introductory Concepts"
        A["g-h Filter<br>(01-g-h-filter.ipynb)"]
        B["Discrete Bayes Filter<br>(02-Discrete-Bayes.ipynb)"]
        C["Gaussians & Probability<br>(03-Gaussians.ipynb)"]
    end
    
    subgraph "Kalman Filter Fundamentals"
        D["1D Kalman Filter<br>(04-One-Dimensional-Kalman-Filters.ipynb)"]
        E["Multivariate Gaussians<br>(05-Multivariate-Gaussians.ipynb)"]
        F["Multivariate Kalman Filter<br>(06-Multivariate-Kalman-Filters.ipynb)"]
        G["Kalman Filter Math<br>(07-Kalman-Filter-Math.ipynb)"]
    end
    
    subgraph "Advanced Filtering Techniques"
        H["Nonlinear Filtering<br>(09-Nonlinear-Filtering.ipynb)"]
        I["Extended Kalman Filter<br>(11-Extended-Kalman-Filters.ipynb)"]
        J["Unscented Kalman Filter<br>(10-Unscented-Kalman-Filter.ipynb)"]
        K["Particle Filter<br>(12-Particle-Filters.ipynb)"]
        L["Smoothing<br>(13-Smoothing.ipynb)"]
        M["Adaptive Filtering<br>(14-Adaptive-Filtering.ipynb)"]
    end
    
    A --> D
    B --> D
    C --> D & E
    D --> F
    E --> F
    F --> G
    G --> H
    H --> I & J & K
    I & J & K --> L
    I & J & K --> M
```

This structure allows readers to grasp fundamental concepts before tackling more complex material. The book includes exercises with answers, offering readers the opportunity to test their understanding.

Sources: [table_of_contents.ipynb:12-86](), [README.md:40-51]()

## Repository Structure and Components

The repository consists of educational content (Jupyter notebooks), supporting code, and build infrastructure:

```mermaid
graph TD
    subgraph "Content Structure"
        A["Repository Root"]
        A --> B["Jupyter Notebooks (.ipynb files)"]
        A --> C["Supporting Code"]
        A --> D["Build Infrastructure"]
        
        B --> E["Main Chapter Notebooks<br>(e.g., 01-g-h-filter.ipynb)"]
        B --> F["Supporting Notebooks Directory<br>(Supporting_Notebooks/)"]
        
        C --> G["book_format.py<br>(Notebook Styling)"]
        C --> H["FilterPy Library<br>(filter implementations)"]
        C --> I["kf_book Package<br>(utilities)"]
        
        I --> L["book_plots.py<br>(visualization functions)"]
        I --> M["gh_internal.py<br>(g-h filter internals)"]
        I --> N["kf_internal.py<br>(Kalman filter internals)"]
        
        D --> O["PDF Generation Scripts"]
        D --> P["environment.yml<br>(dependency specifications)"]
    end
```

### Key Files and Their Purposes:

| Component | Description | Location |
|-----------|-------------|----------|
| Main Chapter Notebooks | Primary educational content | Root directory (e.g., `01-g-h-filter.ipynb`) |
| Supporting Notebooks | Supplementary material and animations | `Supporting_Notebooks/` directory |
| Book Formatting | Styling for notebooks | `book_format.py` |
| Visualization Utilities | Functions for consistent plotting | `kf_book/book_plots.py` |
| FilterPy Library | Implementation of all filters | External package (`pip install filterpy`) |
| Environment Configuration | Dependency specifications | `environment.yml` |

Sources: [README.md:87-106](), [book_format.py:1-184]()

## Ways to Access and Use the Book

The book can be accessed and used in several ways:

```mermaid
flowchart LR
    subgraph "Book Access Methods"
        A["Access Options"] --> B["Static Reading<br>(No Code Execution)"]
        A --> C["Interactive Reading<br>(With Code Execution)"]
        
        B --> D["GitHub<br>(github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python)"]
        B --> E["nbviewer<br>(Better Math Rendering)"]
        B --> F["PDF Download<br>(Static Document)"]
        
        C --> G["Binder<br>(Online Execution)"]
        C --> H["Local Installation"]
        
        H --> I["1. Git Clone Repository"]
        I --> J["2. pip install filterpy"]
        J --> K["3. jupyter notebook"]
    end
```

### Static Reading Options:
- **GitHub**: Navigate to the repository and click on notebook files
- **nbviewer**: Better rendering of mathematical equations
- **PDF**: Download the complete book as a PDF file

### Interactive Reading Options:
- **Binder**: Run notebooks in your browser without installation
- **Local Installation**: Full setup for running and modifying the code

Sources: [README.md:60-107](), [00-Preface.ipynb:134-202]()

## Installation and Dependencies

To run the book locally, you'll need:

### System Requirements:
- Python 3.6 or later
- Jupyter Notebook or Jupyter Lab

### Required Python Packages:

| Package | Purpose |
|---------|---------|
| FilterPy | Implementation of all filters described in the book |
| NumPy | Array operations and linear algebra |
| SciPy | Scientific computing functions |
| Matplotlib | Plotting and visualization |
| SymPy | Symbolic mathematics (for some derivations) |

### Installation Options:

**Option 1: Using pip (standard Python installation)**
```
git clone --depth=1 https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python.git
pip install filterpy
pip install numpy scipy matplotlib sympy jupyter
```

**Option 2: Using conda environment**
```
git clone --depth=1 https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python.git
conda env update -f environment.yml
conda activate kf_bf
```

After installation, navigate to the repository directory and run:
```
jupyter notebook
```
This will open a browser window where you can navigate to individual chapters.

Sources: [README.md:92-106](), [environment.yml:1-12]()

## Using the Jupyter Notebooks

Each chapter is contained in a separate Jupyter Notebook file (`.ipynb`). When working with the notebooks:

1. Always run the first code cell with `#format the book` before any other cells
2. Run cells in order from top to bottom
3. Use `%matplotlib inline` to display plots within the notebook
4. Modify code to experiment with different parameters

The book combines text, equations, code, and visualizations to provide an interactive learning experience. You can modify values, rerun cells, and immediately see the effects of your changes.

Sources: [00-Preface.ipynb:209-230](), [book_format.py:142-183]()

## Companion Software: FilterPy

The book is complemented by the FilterPy library, which implements all the filters described in the book. This Python library provides:

- Kalman filters (linear, extended, unscented)
- Particle filters
- Discrete Bayes filters
- g-h (alpha-beta) filters
- Smoothers and more

You can install FilterPy using pip:
```
pip install filterpy
```

The library is designed to be used both within the book's notebooks and in your own projects.

Sources: [README.md:112-126]()

---

