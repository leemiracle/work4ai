# Page: Overview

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

# Page: Book Organization

# Book Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)
- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)
- [README.md](README.md)
- [environment.yml](environment.yml)
- [table_of_contents.ipynb](table_of_contents.ipynb)

</details>



This document provides an overview of the organization and structure of "Kalman and Bayesian Filters in Python." The book is designed as a progressive learning path that introduces filtering concepts incrementally, with each chapter building upon previous knowledge. It combines theoretical explanations with practical Python implementations, allowing readers to gain both conceptual understanding and hands-on experience.

## Book Structure Overview

The book is organized as a series of Jupyter notebooks that can be read sequentially to gain a comprehensive understanding of Bayesian filtering, from basic concepts to advanced techniques. The content follows a logical progression from simple to complex, with each chapter introducing new concepts while reinforcing previous learning.

```mermaid
flowchart TD
    subgraph "Core Learning Path"
        A["Foundations"] --> B["Basic Filters"]
        B --> C["Linear Kalman Filters"]
        C --> D["Nonlinear Filters"]
        D --> E["Advanced Topics"]
    end

    subgraph "Foundations"
        A1["g-h Filter Basics"]
        A2["Discrete Bayes Filter"]
        A3["Gaussians and Probability"]
    end

    subgraph "Basic Filters"
        B1["One-Dimensional Kalman Filter"]
    end

    subgraph "Linear Kalman Filters"
        C1["Multivariate Gaussians"]
        C2["Multivariate Kalman Filters"]
        C3["Kalman Filter Math"]
        C4["Designing Kalman Filters"]
    end

    subgraph "Nonlinear Filters"
        D1["Nonlinear Filtering Intro"]
        D2["Extended Kalman Filter"]
        D3["Unscented Kalman Filter"]
        D4["Particle Filters"]
    end

    subgraph "Advanced Topics"
        E1["Smoothing"]
        E2["Adaptive Filtering"]
    end

    A -.-> A1 & A2 & A3
    B -.-> B1
    C -.-> C1 & C2 & C3 & C4
    D -.-> D1 & D2 & D3 & D4
    E -.-> E1 & E2
```

Sources: [table_of_contents.ipynb:1-60](), [README.md:1-60]()

## Learning Progression

The book is organized to provide an incremental learning experience, starting with intuitive concepts and progressively introducing more complex mathematical and computational techniques.

### Foundational Concepts (Chapters 1-3)

The first three chapters provide essential background knowledge and intuition for understanding filtering:

1. **The g-h Filter**: Introduces filtering concepts through an intuitive approach, establishing fundamental principles that will be expanded in later chapters.

2. **The Discrete Bayes Filter**: Explains probabilistic reasoning and Bayesian methodology that underpins Kalman filters through discrete examples.

3. **Probabilities, Gaussians, and Bayes' Theorem**: Transitions to continuous probability using Gaussian distributions, setting the stage for Kalman filtering.

Sources: [01-g-h-filter.ipynb:1-30](), [02-Discrete-Bayes.ipynb:1-30](), [03-Gaussians.ipynb:1-30]()

### Basic Kalman Filtering (Chapter 4)

4. **One Dimensional Kalman Filters**: Builds on previous chapters to develop a complete Kalman filter in one dimension, demonstrating how Gaussians are used in Bayesian filtering.

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:1-30]()

### Linear Kalman Filters (Chapters 5-8)

These chapters expand Kalman filtering to multiple dimensions and provide deeper mathematical foundations:

5. **Multivariate Gaussians**: Extends Gaussian concepts to multiple dimensions to model relationships between variables.

6. **Multivariate Kalman Filters**: Applies multivariate Gaussians to track objects in multiple dimensions simultaneously.

7. **Kalman Filter Math**: Provides the mathematical foundation and derivation of Kalman filter equations.

8. **Designing Kalman Filters**: Demonstrates practical implementation of Kalman filters for real-world scenarios.

Sources: [05-Multivariate-Gaussians.ipynb:1-30](), [06-Multivariate-Kalman-Filters.ipynb:1-30](), [07-Kalman-Filter-Math.ipynb:1-30](), [08-Designing-Kalman-Filters.ipynb:1-30]()

### Nonlinear Filtering (Chapters 9-12)

These chapters address the challenges of nonlinear systems and introduce various approaches to handling them:

9. **Nonlinear Filtering**: Introduces the challenges of nonlinear systems and why standard Kalman filters are insufficient.

10. **Unscented Kalman Filter**: Covers the UKF approach to nonlinear filtering.

11. **Extended Kalman Filter**: Explains the classic EKF approach using linearization.

12. **Particle Filters**: Presents an alternative Monte Carlo approach to nonlinear filtering.

Sources: [09-Nonlinear-Filtering.ipynb:1-30](), [10-Unscented-Kalman-Filter.ipynb:1-30](), [11-Extended-Kalman-Filters.ipynb:1-30](), [12-Particle-Filters.ipynb:1-30]()

### Advanced Topics (Chapters 13-14)

13. **Smoothing**: Covers techniques for improving filter results by processing data after collection.

14. **Adaptive Filtering**: Addresses filters that can adjust parameters dynamically based on performance.

Sources: [13-Smoothing.ipynb:1-30](), [14-Adaptive-Filtering.ipynb:1-30]()

## Theory-Implementation Relationship

Each chapter follows a consistent pattern that connects theoretical concepts with practical implementation:

```mermaid
flowchart LR
    subgraph "Chapter Structure"
        direction TB
        Theory["Theoretical Explanation"] --> Intuition["Intuitive Example"]
        Intuition --> Implementation["Python Implementation"]
        Implementation --> Demonstration["Practical Demonstration"]
    end

    subgraph "Learning Components"
        direction TB
        Math["Mathematical Foundation"]
        Code["Code Examples"]
        Visualization["Visualizations"]
        Exercises["Exercises"]
    end

    Theory -.-> Math
    Intuition -.-> Visualization
    Implementation -.-> Code
    Demonstration -.-> Exercises
```

Sources: [01-g-h-filter.ipynb:66-100](), [04-One-Dimensional-Kalman-Filters.ipynb:40-80]()

## Code Organization and Dependencies

The book relies on several Python libraries and includes custom support modules to facilitate learning:

```mermaid
graph TD
    subgraph "External Dependencies"
        numpy["numpy: Numerical Computing"]
        matplotlib["matplotlib: Visualization"]
        scipy["scipy: Scientific Computing"]
        filterpy["filterpy: Filter Implementations"]
    end

    subgraph "Book Support Code"
        book_format["book_format.py: Formatting Utilities"]
        kf_book["kf_book: Helper Functions"]
    end

    subgraph "Example Structure"
        chapter["Chapter Notebook"] --> theory["Theory Explanation"]
        theory --> code["Python Code Example"]
        code --> visualization["Results Visualization"]
    end

    numpy --> code
    matplotlib --> visualization
    scipy --> code
    filterpy --> code
    book_format --> chapter
    kf_book --> code
```

Sources: [README.md:92-120](), [environment.yml:1-12]()

## Interactive Nature of the Book

The book is designed to be interactive, allowing readers to run code examples, modify parameters, and see immediate results. This is facilitated through Jupyter notebooks, which combine explanatory text, mathematical equations, Python code, and visualizations.

### Key Interactive Features:

1. **Executable Code Cells**: Readers can run code directly within the notebook to see filtering algorithms in action.

2. **Modifiable Parameters**: Examples are designed to encourage experimentation by modifying parameters and observing effects.

3. **Visual Feedback**: Most examples include plots and visualizations that demonstrate filter behavior.

4. **Incremental Development**: Code examples often build incrementally, showing how each component contributes to the whole solution.

Sources: [README.md:49-60](), [01-g-h-filter.ipynb:134-157]()

## Knowledge Requirements and Progression

The book is designed to accommodate readers with varying levels of mathematical background:

```mermaid
graph TD
    start["Starting Knowledge"]
    basic["Basic Programming"]
    algebra["Linear Algebra"]
    calculus["Calculus"]
    stats["Basic Statistics"]
    
    subgraph "Knowledge Progression"
        direction TB
        foundations["Foundational Chapters (1-4)"] --> linear["Linear Kalman Filters (5-8)"]
        linear --> nonlinear["Nonlinear Filters (9-12)"]
        nonlinear --> advanced["Advanced Topics (13-14)"]
    end
    
    start --> basic
    start -.-> algebra
    start -.-> calculus
    start -.-> stats
    
    basic --> foundations
    algebra -.-> linear
    calculus -.-> nonlinear
    stats --> foundations
```

Sources: [README.md:39-56](), [07-Kalman-Filter-Math.ipynb:66-86]()

## Implementation Examples by Filter Type

The book provides practical implementations for various filter types:

```mermaid
graph LR
    subgraph "Filter Types"
        direction TB
        gh["g-h Filter"]
        discrete["Discrete Bayes Filter"]
        kf1d["1D Kalman Filter"]
        kfnd["ND Kalman Filter"]
        ekf["Extended Kalman Filter"]
        ukf["Unscented Kalman Filter"]
        pf["Particle Filter"]
    end

    subgraph "Example Applications"
        direction TB
        tracking["Object Tracking"]
        radar["Radar Measurement"]
        robot["Robot Navigation"]
        aircraft["Aircraft Navigation"]
        pendulum["Pendulum Motion"]
    end

    gh --> tracking
    discrete --> tracking
    kf1d --> tracking
    kfnd --> radar & robot
    ekf --> aircraft & pendulum
    ukf --> aircraft & radar
    pf --> robot & pendulum
```

Sources: [08-Designing-Kalman-Filters.ipynb:84-100](), [10-Unscented-Kalman-Filter.ipynb:70-90](), [12-Particle-Filters.ipynb:62-80]()

## Dependencies and Setup

The book requires several Python packages to run the examples:

- Python (3.6+)
- NumPy
- SciPy
- Matplotlib
- SymPy
- filterpy (Kalman filter library)
- Jupyter Notebook/IPython

The environment.yml file provides a Conda environment definition for easy setup.

Sources: [environment.yml:1-12](), [README.md:92-106]()

## Reading Approaches

Readers can approach the book in different ways:

1. **Sequential Reading**: Following the chapters in order provides a structured learning path from basic to advanced concepts.

2. **Conceptual Focus**: Readers primarily interested in understanding the concepts can focus on the theoretical explanations and visualizations.

3. **Practical Implementation**: Those interested in implementation can focus on the code examples and exercises.

4. **Reference Usage**: The book can serve as a reference for specific filtering techniques, allowing readers to jump to relevant sections as needed.

Sources: [README.md:10-56]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Preface.ipynb](00-Preface.ipynb)
- [README.md](README.md)
- [book_format.py](book_format.py)
- [environment.yml](environment.yml)
- [table_of_contents.ipynb](table_of_contents.ipynb)

</details>



This page guides you through accessing and setting up the environment for the Kalman and Bayesian Filters in Python book. The instructions provided will help you choose between reading the book online or running it interactively on your local machine. For a broader overview of the book's organization and content, see [Book Organization](#1.1).

## Ways to Access the Book

There are several options to access the Kalman and Bayesian Filters in Python book, depending on your preferences and needs.

### Reading Online (Non-Interactive)

If you just want to read the content without running the code, you can use one of these methods:

```mermaid
flowchart LR
    subgraph "Online Reading Options"
        A["GitHub"] --> D["Static Rendering"]
        B["nbviewer"] --> E["Better Static Rendering"]
        C["PDF"] --> F["Downloadable Document"]
    end
```

- **GitHub**: The simplest way to view the notebooks is directly through GitHub. However, it renders math incorrectly and is not recommended for serious study.
  
- **nbviewer**: Provides better rendering of notebooks including mathematical notation. Access via [nbviewer.ipython.org](http://nbviewer.ipython.org/github/rlabbe/Kalman-and-Bayesian-Filters-in-Python/blob/master/table_of_contents.ipynb)

- **PDF Version**: A PDF version is available for those who prefer a static document format. This might lag behind the latest GitHub content.

Sources: [README.md:60-79](), [00-Preface.ipynb:134-178]()

### Interactive Online Experience

To run the code in your browser without local installation:

```mermaid
flowchart TD
    A["binder Service"] --> B["Interactive Notebooks"]
    B --> C["Run Code in Browser"]
    B --> D["Modify Examples"]
    B --> E["Visualize Results"]
```

- **binder**: Provides a fully interactive environment where you can run and modify the code directly in your browser. Click the binder badge in the repository README or use the link provided in the preface.

Sources: [README.md:14-16](), [00-Preface.ipynb:150-154]()

## Local Installation

For the best experience, especially if you plan to experiment with the code or work offline, we recommend installing the book locally.

### System Prerequisites

Before installation, ensure your system has:
- Python 3.6 or later
- pip (Python package installer)

```mermaid
flowchart LR
    subgraph "Required Components"
        A["Python ≥ 3.6"] --> D["Core Programming Language"]
        B["Jupyter"] --> E["Notebook Interface"]
        C["FilterPy"] --> F["Companion Library"]
    end
    
    subgraph "Required Libraries"
        G["NumPy"] --> H["Array Processing"]
        I["SciPy"] --> J["Scientific Computing"]
        K["Matplotlib"] --> L["Visualization"]
        M["SymPy"] --> N["Symbolic Mathematics"]
    end
```

Sources: [book_format.py:24-75](), [README.md:92-106](), [environment.yml:1-11]()

### Option 1: Installation with pip

1. Clone the repository:
   ```
   git clone --depth=1 https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python.git
   ```

2. Install FilterPy:
   ```
   pip install filterpy
   ```

3. Install required dependencies:
   ```
   pip install numpy scipy matplotlib jupyter sympy
   ```

Sources: [README.md:95-99]()

### Option 2: Installation with conda

If you use Anaconda or miniconda:

1. Clone the repository:
   ```
   git clone --depth=1 https://github.com/rlabbe/Kalman-and-Bayesian-Filters-in-Python.git
   ```

2. Navigate to the repository directory and create the environment:
   ```
   conda env update -f environment.yml
   ```

3. Activate the environment:
   ```
   conda activate kf_bf
   ```

Sources: [README.md:128-140](), [environment.yml:1-11]()

## Running the Book

After installation, you can start the Jupyter notebook server to access the book's content interactively.

```mermaid
flowchart TD
    A["Start Jupyter Notebook Server"] -->|"jupyter notebook"| B["Browser Opens"]
    B --> C["Navigate to table_of_contents.ipynb"]
    C --> D["Access Individual Chapters"]
    D --> E["Run Code Cells"]
    E --> F["Modify Parameters"]
    F --> G["See Results"]
```

1. Navigate to the repository directory in your terminal/command prompt
2. Launch Jupyter notebook:
   ```
   jupyter notebook
   ```
3. This will open a browser window showing the contents of the base directory
4. Click on `table_of_contents.ipynb` to see the book's structure
5. Navigate to specific chapters by clicking on their links

Sources: [README.md:103-106](), [00-Preface.ipynb:196-198]()

## Working with the Notebooks

When using the interactive notebooks, follow these best practices:

### Important Steps for Each Notebook

1. **Always run the first code cell** in every notebook. It loads necessary formatting and modules:
   ```python
   # Format the book
   import book_format
   book_format.set_style()
   ```

2. **Run cells in order** - cells depend on previous cells being executed first.

3. **Use `%matplotlib inline`** - This ensures plots appear within the notebook.

### Notebook Navigation

Each chapter is organized into one or more notebooks with the naming convention `xx-name.ipynb`, where `xx` is the chapter number.

| Component | Purpose |
|-----------|---------|
| `table_of_contents.ipynb` | Main index and navigation |
| `xx-chapter-name.ipynb` | Main content for each chapter |
| `Supporting_Notebooks/*` | Helper notebooks for animations and examples |
| `book_format.py` | Formatting utilities for the book |
| `kf_book/*` | Support modules for visualization and examples |

Sources: [00-Preface.ipynb:185-202](), [00-Preface.ipynb:209-230]()

## Notebook Architecture and Dependencies

The following diagram illustrates how the book components interact:

```mermaid
graph TD
    subgraph "User Interface"
        A["Jupyter Notebook"] --> B["Chapter Notebooks"]
        B --> C["Code Cells"]
        B --> D["Markdown Text"]
        B --> E["Interactive Elements"]
    end
    
    subgraph "Core Dependencies"
        F["FilterPy Library"] --> G["Kalman Filter Implementations"]
        H["NumPy/SciPy"] --> I["Mathematical Operations"]
        J["Matplotlib"] --> K["Visualization"]
    end
    
    subgraph "Book Internals"
        L["book_format.py"] --> M["Styling & Formatting"]
        N["kf_book Package"] --> O["Book-specific Utilities"]
    end
    
    C --> F
    C --> H
    C --> J
    C --> L
    C --> N
```

Sources: [book_format.py:16-23](), [README.md:112-126]()

## Troubleshooting Common Issues

### Package Installation Problems

If you encounter import errors:

1. Verify your Python version is 3.6 or higher:
   ```
   python --version
   ```

2. The `book_format.py` module performs automatic verification of required packages. If you see error messages when running the first cell, follow the instructions to install the missing packages.

3. Ensure FilterPy version is 1.4.4 or higher:
   ```
   pip show filterpy
   ```

### Notebook Display Issues

- If animated plots don't work in your browser, try changing:
  ```python
  %matplotlib notebook
  ```
  to:
  ```python
  %matplotlib inline
  ```

- If your notebook appears truncated, run the first cell with `book_format.set_style()` to configure proper display settings.

Sources: [book_format.py:24-75](), [00-Preface.ipynb:227-230]()

## Companion Software

The book uses the FilterPy library, which implements the filters discussed in the book.

```mermaid
graph TD
    subgraph "FilterPy Library Structure"
        A["filterpy"] --> B["kalman"]
        A --> C["common"]
        A --> D["discrete"]
        A --> E["monte_carlo"]
        
        B --> F["KalmanFilter"]
        B --> G["ExtendedKalmanFilter"]
        B --> H["UnscentedKalmanFilter"]
        D --> I["DiscreteFilter"]
        E --> J["ParticleFilter"]
    end
```

- FilterPy is available on PyPI and can be installed with `pip install filterpy`
- The library provides production-ready implementations of the algorithms discussed in the book
- The source code is available at https://github.com/rlabbe/filterpy
- You can use the library independently of the book for your own filtering projects

Sources: [README.md:112-126]()

By following this guide, you should be able to access and work with the Kalman and Bayesian Filters in Python book in your preferred format, whether reading online or running the interactive notebooks locally.

---

# Page: Core Filtering Concepts

# Core Filtering Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)

</details>



This page provides an overview of the core concepts that underpin filtering and state estimation in the Kalman-and-Bayesian-Filters-in-Python repository. It covers the fundamental mathematical principles, filter types, and relationships between them. For specific implementation details of individual filters, please see related wiki pages like [g-h Filter](#2.1), [Discrete Bayes Filter](#2.2), [Gaussian Models](#2.3), and [One-Dimensional Kalman Filter](#2.4).

## Filtering Fundamentals

Filtering is the process of estimating the state of a system from noisy or uncertain measurements. This is a fundamental problem in tracking, navigation, and control systems. All filters in this repository follow a similar pattern:

1. **Predict**: Use a model to predict the next state based on the current state
2. **Update**: Incorporate new measurements to refine the prediction

```mermaid
flowchart LR
    A["Initial State\nEstimate"] --> B["Predict"]
    B --> C["Predicted State"]
    D["Measurement"] --> E["Update"]
    C --> E
    E --> F["Updated State\nEstimate"]
    F -->|Next Timestep| B
```

**Diagram: Basic Filtering Cycle**

Sources: [01-g-h-filter.ipynb:72-88](), [02-Discrete-Bayes.ipynb:78-106](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

The key difference between various filters is how they represent uncertainty and perform the predict and update steps.

## Filter Types and Progression

The repository presents a progression of increasingly sophisticated filtering techniques:

```mermaid
flowchart TD
    A["g-h Filter"] -->|"Adds Probability\nTheory"| B["Discrete Bayes Filter"]
    B -->|"Adds Continuous\nState Space"| C["Gaussian Filter"]
    C -->|"Adds Optimal\nUpdates"| D["Kalman Filter"]
    D -->|"Adds Multi-\nDimensional States"| E["Multivariate Kalman Filter"]
    E -->|"Adds Nonlinear\nTransformations"| F["Extended & Unscented\nKalman Filters"]
    F -->|"Adds Non-Gaussian\nDistributions"| G["Particle Filters"]
```

**Diagram: Filter Progression**

Sources: [01-g-h-filter.ipynb:72-95](), [02-Discrete-Bayes.ipynb:66-77](), [03-Gaussians.ipynb:62-96](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

### g-h Filter

The g-h filter (also known as the alpha-beta filter) is the simplest form of filter presented. It uses weighted averages to combine predictions with measurements.

Key characteristics:
- Uses simple weighted averaging
- No probability theory
- Easy to implement and computationally efficient
- Limited handling of uncertainty

Sources: [01-g-h-filter.ipynb:72-95]()

### Discrete Bayes Filter

The Discrete Bayes filter introduces probability theory to filtering. It represents the state as a discrete probability distribution.

Key characteristics:
- Handles uncertainty through probability distributions
- Can represent multimodal beliefs (multiple possible states)
- Requires discretization of the state space
- Computationally expensive for large state spaces

Sources: [02-Discrete-Bayes.ipynb:66-106]()

### Gaussian Models

Gaussian (normal) distributions provide a way to represent continuous probability distributions with just two parameters: mean and variance/covariance.

Key characteristics:
- Enables continuous state representation
- Computationally efficient
- Requires only mean and variance to represent uncertainty
- Limited to unimodal, symmetric uncertainty

Sources: [03-Gaussians.ipynb:62-106]()

### Kalman Filter

The Kalman filter combines Gaussian representations with optimal update equations to provide the best possible state estimate under certain assumptions.

Key characteristics:
- Optimal for linear systems with Gaussian noise
- Computationally efficient
- Handles continuous states
- Maintains uncertainty representation throughout the filtering process

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Mathematical Representations

The different filters use different mathematical representations for states and uncertainty:

```mermaid
graph TB
    subgraph "Discrete Representations"
        A["Discrete State Vector"]
        B["Discrete Probability\nDistribution"]
    end
    
    subgraph "Continuous Representations"
        C["Single Point\nEstimate"]
        D["Gaussian\nDistribution"]
        E["Multivariate\nGaussian"]
        F["Particle Set"]
    end
    
    A -->|"Used in"| G["Simple trackers"]
    B -->|"Used in"| H["Discrete Bayes Filter"]
    C -->|"Used in"| I["g-h Filter"]
    D -->|"Used in"| J["One-Dimensional\nKalman Filter"]
    E -->|"Used in"| K["Multivariate\nKalman Filter"]
    F -->|"Used in"| L["Particle Filter"]
```

**Diagram: Mathematical Representations in Different Filters**

Sources: [02-Discrete-Bayes.ipynb:113-169](), [03-Gaussians.ipynb:96-145](), [04-One-Dimensional-Kalman-Filters.ipynb:92-117]()

### Bayesian Framework

All the filters in this repository (except the basic g-h filter) can be understood within the Bayesian framework, which gives us:

1. **Prior Probability**: Our belief about the state before a measurement
2. **Likelihood**: The probability of a measurement given a state
3. **Posterior Probability**: Our updated belief after incorporating the measurement

The Bayes' theorem that relates these is:

```
P(state|measurement) ∝ P(measurement|state) × P(state)
```

Where:
- P(state|measurement) is the posterior
- P(measurement|state) is the likelihood
- P(state) is the prior

Sources: [02-Discrete-Bayes.ipynb:115-144](), [03-Gaussians.ipynb:102-124]()

## Prediction and Update Equations

Each filter has specific equations for the predict and update steps:

### g-h Filter:
- Predict: `x_pred = x + dx`
- Update: `x = x_pred + g × (z - x_pred)`
- Update: `dx = dx + h × (z - x_pred) / dt`

Where:
- `x` is the state
- `dx` is the rate of change
- `z` is the measurement
- `g` and `h` are filter parameters

Sources: [01-g-h-filter.ipynb:200-225]()

### Discrete Bayes Filter:
- Predict: `prior = convolve(posterior, motion_model)`
- Update: `posterior = prior * likelihood`
- Normalize: `posterior = posterior / sum(posterior)`

Sources: [02-Discrete-Bayes.ipynb:490-512]()

### Kalman Filter:
- Predict: `x = F·x + B·u`
- Predict: `P = F·P·Fᵀ + Q`
- Update (Kalman Gain): `K = P·Hᵀ·(H·P·Hᵀ + R)⁻¹`
- Update (State): `x = x + K·(z - H·x)`
- Update (Covariance): `P = (I - K·H)·P`

Where:
- `x` is the state
- `P` is the covariance
- `F` is the state transition matrix
- `B` is the control input matrix
- `u` is the control input
- `Q` is the process noise covariance
- `H` is the measurement matrix
- `R` is the measurement noise covariance
- `z` is the measurement
- `K` is the Kalman gain

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:400-430]()

## Implementation Structure

The filters in this repository are implemented with a common structure:

```mermaid
classDiagram
    class "Filter" {
        +predict()
        +update()
        +get_state()
        +get_uncertainty()
    }
    
    class "g-h Filter" {
        +x (state)
        +dx (velocity)
        +g, h (parameters)
        +predict()
        +update(z)
    }
    
    class "Discrete Bayes Filter" {
        +belief (probability distribution)
        +predict(motion_model)
        +update(likelihood)
    }
    
    class "Kalman Filter" {
        +x (state mean)
        +P (state covariance)
        +F, Q (prediction parameters)
        +H, R (measurement parameters)
        +predict()
        +update(z)
    }
    
    "Filter" <|-- "g-h Filter"
    "Filter" <|-- "Discrete Bayes Filter"
    "Filter" <|-- "Kalman Filter"
```

**Diagram: Filter Class Structure**

Sources: [01-g-h-filter.ipynb:310-350](), [02-Discrete-Bayes.ipynb:490-520](), [04-One-Dimensional-Kalman-Filters.ipynb:530-580]()

## Key Concepts Summary

| Filter Type | State Representation | Uncertainty Representation | Advantages | Limitations |
|-------------|----------------------|---------------------------|------------|-------------|
| g-h Filter | Point estimate | None (implicit in g and h) | Simple, computationally efficient | Limited handling of uncertainty |
| Discrete Bayes | Discrete probability | Full probability distribution | Can handle multimodal distributions | Computationally expensive for large state spaces |
| Kalman Filter | Continuous Gaussian mean | Covariance matrix | Optimal for linear systems, efficient | Limited to Gaussian uncertainty, linear systems |

Sources: [01-g-h-filter.ipynb:72-95](), [02-Discrete-Bayes.ipynb:66-106](), [03-Gaussians.ipynb:62-106](), [04-One-Dimensional-Kalman-Filters.ipynb:66-95]()

## Common Applications

State estimation filters are used in a wide range of applications:

1. **Navigation Systems**:
   - GPS position filtering
   - Inertial navigation systems
   - Autonomous vehicle localization

2. **Control Systems**:
   - Robot control
   - Aircraft autopilots
   - Process control

3. **Signal Processing**:
   - Noise reduction
   - Signal tracking
   - Sensor fusion

4. **Financial Analysis**:
   - Stock price prediction
   - Economic indicator filtering
   - Trend analysis

Sources: [01-g-h-filter.ipynb:80-88](), [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Mathematical Foundation

At their core, all these filters are based on:

1. **Probability Theory**: Representing uncertainty through probability distributions
2. **Bayes' Theorem**: Updating beliefs based on evidence
3. **Linear Algebra**: Matrix operations for efficient computation in higher dimensions

The power of these filtering techniques comes from their ability to:
- Handle noise and uncertainty in both the system and measurements
- Incorporate prior knowledge and models
- Optimally combine information from different sources
- Provide estimates of the uncertainty in the results

Sources: [02-Discrete-Bayes.ipynb:115-144](), [03-Gaussians.ipynb:102-124]()

The material presented in this wiki page provides the foundation for understanding the more complex filtering techniques detailed in subsequent pages, where multidimensional states, nonlinear systems, and non-Gaussian distributions are addressed.

---

# Page: g-h Filter

# g-h Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)
- [experiments/ILS.py](experiments/ILS.py)
- [experiments/gauss.py](experiments/gauss.py)
- [experiments/two_radar.py](experiments/two_radar.py)
- [experiments/ukf_range.py](experiments/ukf_range.py)
- [kf_book/538.json](kf_book/538.json)
- [kf_book/book_plots.py](kf_book/book_plots.py)
- [kf_book/gh_internal.py](kf_book/gh_internal.py)
- [kf_book/kf_internal.py](kf_book/kf_internal.py)
- [kf_book/mkf_internal.py](kf_book/mkf_internal.py)

</details>



The g-h filter, also known as the Alpha-Beta filter, is a simple recursive estimator for tracking position and velocity of an object. It serves as a foundational concept before introducing more complex filters like the Kalman filter. This page explains how g-h filters work, their implementation in the codebase, and their relationship to other filtering techniques.

For information about more advanced filtering techniques, see [One Dimensional Kalman Filters](#2.4) and [Multivariate Kalman Filters](#3.1).

## Introduction and Basic Principles

The g-h filter is a simple yet powerful algorithm that can be used for state estimation and tracking. It uses two gain parameters: 
- g (position gain): determines how much to correct the position estimate
- h (velocity gain): determines how much to correct the velocity estimate

The filter works by alternating between two steps:
1. **Predict**: Use current state estimates to predict the next state
2. **Update**: Use measurement data to correct the prediction

This pattern forms the basis for many more sophisticated filters, including the Kalman filter.

```mermaid
flowchart LR
    A["Initial State\n(Position/Velocity)"] --> B["Predict Step"]
    B --> C["Measurement"]
    C --> D["Update Step"]
    D --> E["Updated State"]
    E -->|Next iteration| B
```

Sources: [01-g-h-filter.ipynb:66-89](), [kf_book/gh_internal.py:112-197]()

## Mathematical Foundation

The g-h filter uses the following equations for prediction and update:

**Prediction Equations:**
- Predicted position: $x_{k|k-1} = x_{k-1} + v_{k-1}dt$
- Predicted velocity: $v_{k|k-1} = v_{k-1}$

**Update Equations:**
- Updated position: $x_k = x_{k|k-1} + g(z_k - x_{k|k-1})$
- Updated velocity: $v_k = v_{k|k-1} + \frac{h}{dt}(z_k - x_{k|k-1})$

Where:
- $x_k$ is the position estimate
- $v_k$ is the velocity estimate
- $z_k$ is the measurement
- $dt$ is the time interval
- $g$ and $h$ are the filter gains

The selection of appropriate g and h values significantly impacts filter performance, balancing responsiveness and stability.

Sources: [01-g-h-filter.ipynb:356-432]()

## Implementation in the Codebase

The g-h filter is implemented in several places in the codebase, with the core functionality contained in the `gh_internal.py` module.

```mermaid
classDiagram
    class "GHFilterImplementation" {
        +plot_estimate_chart()
        +plot_g_h_results()
        +plot_hypothesis1()
        +plot_hypothesis2()
        +plot_measurements()
    }
    
    class "g-h_filter_examples" {
        +g_h_filter()
        +fixed_lag_smoother()
        +discrete_bayes_filter()
    }
    
    "GHFilterImplementation" -- "g-h_filter_examples" : supports
```

The core g-h filter function is implemented with position and velocity tracking capabilities:

```mermaid
flowchart TD
    A["g_h_filter function"] -->|"Inputs"| B["Initial Estimates\nMeasurements\nGain values"]
    B --> C["For each measurement"]
    C -->|"Step 1"| D["Predict position and velocity"]
    D -->|"Step 2"| E["Update with measurement"]
    E -->|"Loop"| C
    C -->|"Complete"| F["Return filtered estimates"]
```

Sources: [kf_book/gh_internal.py:27-111](), [01-g-h-filter.ipynb:540-570]()

## Common g-h Filter Variants

The codebase implements several variants of g-h filters:

1. **Constant g-h Filter**: Uses fixed gain values for the entire tracking process
2. **Critically Dampened Filter**: Uses g = 2(2-α) and h = α², where α = 1-g
3. **Benedict-Bordner Filter**: Minimizes transient error while constraining noise
4. **Least Squares Filter**: Minimizes least squares error (g = 2(2-α)/α and h = 6(1-α)/α)

Each variant offers different trade-offs between:
- Tracking accuracy
- Smoothness of output
- Response to maneuvers
- Noise reduction

The following table summarizes these variants:

| Filter Type | Position Gain (g) | Velocity Gain (h) | Optimized For |
|-------------|------------------|-------------------|---------------|
| Constant    | Fixed value      | Fixed value       | Simplicity    |
| Critically Dampened | 2(2-α)   | α²               | Damping overshoot |
| Benedict-Bordner | 1-α²        | (1-α)²           | Transient error |
| Least Squares | 2(2-α)/α       | 6(1-α)/α         | Minimizing squared error |

Sources: [01-g-h-filter.ipynb:600-739]()

## Relationship to Other Filters

The g-h filter serves as a conceptual foundation for more advanced filters in the codebase.

```mermaid
flowchart TB
    A["g-h Filter"] -->|"Extends to"| B["Kalman Filter"]
    A -->|"Informs"| C["Discrete Bayes Filter"]
    B -->|"Generalizes to"| D["Multivariate Kalman Filter"]
    D -->|"Handles nonlinearity"| E["Extended Kalman Filter"]
    D -->|"Alternative nonlinear"| F["Unscented Kalman Filter"]
    
    subgraph "Basic Filters"
        A
        C
    end
    
    subgraph "Advanced Filters"
        B
        D
        E
        F
    end
```

Key relationships:
- The g-h filter is simpler than the Kalman filter but follows the same predict-update pattern
- The Kalman filter automatically computes optimal gain values, unlike the g-h filter
- Moving from g-h to Kalman filter involves introducing statistical concepts like covariance
- The g-h filter uses two parameters, while the Kalman filter uses matrices for multiple dimensions

Sources: [01-g-h-filter.ipynb:1030-1100](), [04-One-Dimensional-Kalman-Filters.ipynb:62-73]()

## Performance Considerations

The g-h filter performance depends heavily on the selection of gain parameters:

1. **High gains (g, h close to 1)**:
   - More responsive to new measurements
   - More susceptible to measurement noise
   - Better for tracking fast maneuvers

2. **Low gains (g, h close to 0)**:
   - Less responsive to new measurements
   - Better noise filtering
   - Slower response to actual changes in motion

```mermaid
graph TD
    A["g-h Filter Tuning"] --> B["Select g and h values"]
    B --> C{"Performance\nAcceptable?"}
    C -->|"Too noisy"| D["Decrease g and h"]
    C -->|"Too sluggish"| E["Increase g and h"]
    C -->|"Yes"| F["Finalize implementation"]
    D --> C
    E --> C
```

Fine-tuning these parameters often requires experimentation and domain knowledge of the specific tracking problem.

Sources: [01-g-h-filter.ipynb:950-1000]()

## Practical Examples

The codebase contains several examples of g-h filters in action:

1. **Weight Tracking**: Using a g-h filter to estimate a person's weight over time
2. **Robot Position Tracking**: Tracking a robot moving along a line
3. **Aircraft Tracking**: Using a g-h filter for basic aircraft position and velocity estimation

These examples demonstrate the filter's ability to:
- Smooth noisy measurements
- Estimate velocity even when only position is measured
- Respond appropriately to changes in system dynamics

Sources: [01-g-h-filter.ipynb:250-300](), [01-g-h-filter.ipynb:400-500]()

## Implementation Details

The core g-h filter function is implemented in the codebase as follows:

```python
def g_h_filter(data, x0, dx, g, h, dt):
    """
    g-h filter implementation for position and velocity tracking
    
    Parameters
    ----------
    data : ndarray
        array of measurements
    x0 : float
        initial position
    dx : float
        initial velocity
    g : float
        position gain parameter
    h : float
        velocity gain parameter
    dt : float
        time step
        
    Returns
    -------
    ndarray, ndarray
        filtered position and velocity
    """
```

The function processes each measurement through the predict-update cycle, accumulating filtered position and velocity estimates.

The filter implementation relies on the following support functions:
- `plot_estimate_chart()`: Visualize filter estimates
- `plot_g_h_results()`: Compare filter results with measurements
- `plot_hypothesis()`: Visualize different hypotheses for the tracked object

Sources: [01-g-h-filter.ipynb:550-580](), [kf_book/gh_internal.py:115-180]()

## Limitations and Considerations

While the g-h filter is useful for many applications, it has important limitations:

1. **Assumes constant velocity**: The basic g-h filter assumes the target moves with constant velocity between measurements
2. **Limited to two state variables**: Typically only tracks position and velocity (compared to Kalman filters which can track many variables)
3. **Manual parameter selection**: Requires manual tuning of g and h parameters
4. **No statistical framework**: Doesn't account for measurement and process noise statistics

These limitations lead to the development of more sophisticated filters like the Kalman filter, which addresses many of these challenges.

Sources: [01-g-h-filter.ipynb:1000-1030](), [04-One-Dimensional-Kalman-Filters.ipynb:62-73]()

## Conclusion

The g-h filter provides a simple yet effective method for state estimation, particularly for tracking position and velocity. Its straightforward implementation makes it valuable for educational purposes, prototyping, and applications where computational resources are limited. While more advanced filters like the Kalman filter offer greater capabilities, the g-h filter remains relevant for many tracking problems and provides a strong foundation for understanding more complex filtering techniques.

Sources: [01-g-h-filter.ipynb:1100-1130]()

---

# Page: Discrete Bayes Filter

# Discrete Bayes Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)
- [animations/02_no_info.gif](animations/02_no_info.gif)
- [animations/02_simulate.gif](animations/02_simulate.gif)
- [animations/05_dog_track.gif](animations/05_dog_track.gif)
- [animations/05_volt_animate.gif](animations/05_volt_animate.gif)
- [animations/Kalman_Filters_Animations.ipynb](animations/Kalman_Filters_Animations.ipynb)
- [animations/discrete_bayes_animations.ipynb](animations/discrete_bayes_animations.ipynb)

</details>



The Discrete Bayes Filter is a probabilistic method for state estimation that uses Bayesian statistics to track an object's position in a discrete state space. This page explains the fundamental concepts, implementation, and applications of the Discrete Bayes Filter as implemented in this codebase. For information about continuous filters like the Kalman filter, see [One-Dimensional Kalman Filters](#2.4), and for background on Gaussian distributions, see [Gaussian Models](#2.3).

## Concept and Theory

The Discrete Bayes Filter uses Bayesian probability theory to estimate the state of a system given uncertain measurements and state transitions. Unlike continuous filters, it works with a finite set of discrete states.

### Key Components

The filter operates using two primary operations: predict (motion update) and measurement update.

**Prediction Diagram**

```mermaid
flowchart LR
    A["Prior Belief"] --> B["Motion Model"]
    B --> C["Predicted Belief"]
    
    subgraph Prediction
    B
    end
```

Sources: [02-Discrete-Bayes.ipynb:78-126]()

**Update Diagram**

```mermaid
flowchart LR
    A["Predicted Belief"] --> B["Measurement Update"]
    D["Sensor Reading"] --> B
    B --> C["Posterior Belief"]
    
    subgraph Update
    B
    end
```

Sources: [02-Discrete-Bayes.ipynb:138-220]()

### Complete Filter Process

```mermaid
flowchart TB
    Start["Initial Belief"] --> Predict["Predict Step"]
    Predict --> Update["Update Step"]
    Motion["Motion Information"] --> Predict
    Measurement["Sensor Data"] --> Update
    Update --> Normalize["Normalize"]
    Normalize --> NewBelief["New Belief"]
    NewBelief --> |"Next iteration"| Predict
    
    subgraph "Discrete Bayes Filter"
        Predict
        Update
        Normalize
    end
```

Sources: [02-Discrete-Bayes.ipynb:350-400](), [animations/discrete_bayes_animations.ipynb:67-99]()

## Implementation Details

The Discrete Bayes Filter is implemented with three main functions: predict, update, and normalize.

### Predict Function

The prediction step models how the state changes over time, accounting for uncertainty in movement:

```mermaid
flowchart LR
    subgraph "predict(pos, move, p_correct, p_under, p_over)"
        A["Calculate probability of being at each position"] --> B["Consider correct movement"]
        B --> C["Consider overshooting"]
        C --> D["Consider undershooting"]
        D --> E["Return new probability distribution"]
    end
```

Sources: [animations/discrete_bayes_animations.ipynb:73-82](), [02-Discrete-Bayes.ipynb:367-380]()

### Update Function

The update step incorporates sensor measurements to refine the state estimate:

```mermaid
flowchart LR
    subgraph "update(pos, measure, p_hit, p_miss)"
        A["For each possible position"] --> B["If measurement matches expected value"]
        B -->|"Yes"| C["Multiply by p_hit"]
        B -->|"No"| D["Multiply by p_miss"]
        C --> E["Normalize probabilities"]
        D --> E
    end
```

Sources: [animations/discrete_bayes_animations.ipynb:91-98](), [02-Discrete-Bayes.ipynb:398-415]()

### Normalize Function

Ensures that probabilities sum to 1:

```mermaid
flowchart LR
    subgraph "normalize(p)"
        A["Sum all probabilities"] --> B["Divide each probability by sum"]
        B --> C["Return normalized distribution"]
    end
```

Sources: [animations/discrete_bayes_animations.ipynb:85-88](), [02-Discrete-Bayes.ipynb:417-420]()

## Code Structure

The core implementation of the Discrete Bayes Filter consists of the following components:

```mermaid
classDiagram
    class predict {
        +function(pos, move, p_correct, p_under, p_over)
        Returns updated belief after motion
    }
    
    class update {
        +function(pos, measure, p_hit, p_miss)
        Returns updated belief after measurement
    }
    
    class normalize {
        +function(p)
        Normalizes probabilities to sum to 1
    }
    
    predict --> normalize: may call
    update --> normalize: calls
```

Sources: [animations/discrete_bayes_animations.ipynb:67-99](), [02-Discrete-Bayes.ipynb:350-420]()

## Example: Dog Tracking Problem

The implementation uses the example of tracking a dog in a hallway with discrete positions. The hallway has doors at certain positions, and a sensor reports whether the dog is in front of a door.

### Problem Setup

```mermaid
flowchart LR
    subgraph "Hallway with 10 positions [0-9]"
        direction LR
        0["0"] --- 1["1"] --- 2["2"] --- 3["3"] --- 4["4"] --- 5["5"] --- 6["6"] --- 7["7"] --- 8["8"] --- 9["9"]
        
        0 -.- Door0["Door"]
        1 -.- Door1["Door"]
        8 -.- Door8["Door"]
    end
```

Sources: [02-Discrete-Bayes.ipynb:79-93](), [02-Discrete-Bayes.ipynb:127-136]()

### Initial Belief

When no information is available, the initial belief is a uniform distribution:

```
belief = np.array([1/10]*10)
```

This represents a 10% probability of the dog being at each position.

Sources: [02-Discrete-Bayes.ipynb:106-109](), [animations/02_no_info.gif]()

### Process Flow

```mermaid
sequenceDiagram
    participant Init as "Initial Belief"
    participant Sensor as "Sensor Reading"
    participant Update as "Update Step"
    participant Motion as "Motion Information"
    participant Predict as "Predict Step"
    participant Final as "Final Belief"
    
    Init->>Update: Pass initial uniform belief
    Sensor->>Update: Door detected
    Update->>Predict: Updated belief (doors only)
    Motion->>Predict: Dog moved right 1 position
    Predict->>Update: Predicted belief
    Sensor->>Update: No door detected
    Update->>Final: Updated belief
```

Sources: [02-Discrete-Bayes.ipynb:221-275](), [animations/02_simulate.gif](), [animations/05_dog_track.gif]()

## Mathematical Formulation

### Prediction Step (Motion Model)

For each position `i` in the state space, the predicted belief is calculated as:

```
predicted_belief[i] = sum(p(i|j) * prior_belief[j]) for all j
```

where `p(i|j)` is the probability of moving to position `i` given the system was at position `j`.

### Update Step (Measurement Model)

For each position `i`, the posterior belief after a measurement `z` is:

```
posterior_belief[i] = η * p(z|i) * predicted_belief[i]
```

where `p(z|i)` is the probability of observing measurement `z` given the system is at position `i`, and `η` is a normalizing constant.

Sources: [02-Discrete-Bayes.ipynb:141-220](), [02-Discrete-Bayes.ipynb:367-415]()

## Limitations and Considerations

The Discrete Bayes Filter has several limitations:

1. It can only handle discrete state spaces
2. The computational complexity grows with the number of states
3. It may not be efficient for high-dimensional problems
4. Cannot represent multimodal distributions efficiently

For continuous state spaces or when efficiency in high dimensions is needed, Kalman filters or particle filters are often more appropriate.

Sources: [02-Discrete-Bayes.ipynb:63-72](), [04-One-Dimensional-Kalman-Filters.ipynb:62-72]()

## Practical Applications

The Discrete Bayes Filter is useful for:

- Robot localization in discrete environments
- Object tracking with discrete states
- System monitoring with discrete fault states
- Any situation where the state space can be divided into a finite number of discrete states

Sources: [02-Discrete-Bayes.ipynb:80-93](), [animations/05_dog_track.gif]()

## Implementation in the Codebase

The core implementation of the Discrete Bayes Filter can be found in:

1. The predict function: [animations/discrete_bayes_animations.ipynb:73-82]()
2. The update function: [animations/discrete_bayes_animations.ipynb:91-98]()
3. The normalize function: [animations/discrete_bayes_animations.ipynb:85-88]()

These functions form the backbone of the filter and are used throughout the examples and animations.

---

# Page: Gaussian Models

# Gaussian Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)
- [Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb](Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb)
- [Supporting_Notebooks/Converting-Multivariate-Equations-to-Univariate.ipynb](Supporting_Notebooks/Converting-Multivariate-Equations-to-Univariate.ipynb)
- [Supporting_Notebooks/Iterative-Least-Squares-for-Sensor-Fusion.ipynb](Supporting_Notebooks/Iterative-Least-Squares-for-Sensor-Fusion.ipynb)
- [Supporting_Notebooks/Taylor-Series.ipynb](Supporting_Notebooks/Taylor-Series.ipynb)

</details>



## Purpose and Scope

This document explains Gaussian models (also called normal distributions) and their role in Bayesian filtering and Kalman filters. Gaussian models provide a computationally efficient way to represent uncertainty in a continuous, unimodal form, making them ideal for tracking and filtering applications. They serve as the mathematical foundation for Kalman filtering by representing both state estimates and measurements as probability distributions.

For information about using Gaussian models in one-dimensional Kalman filters, see [One-Dimensional Kalman Filter](#2.4). For multivariate Gaussian implementations used in multi-dimensional Kalman filters, see [Multivariate Kalman Filters](#3.1).

## Introduction to Gaussian Models

Gaussian models address limitations of the discrete Bayesian approach by providing a continuous probability representation that can be fully defined with just two parameters: the mean (μ) and variance (σ²). This makes them computationally efficient while maintaining the ability to represent uncertainty accurately.

Unlike discrete probability distributions that require potentially large arrays to represent beliefs, Gaussian distributions can be managed with simple parameters regardless of the precision required. They are unimodal (having a single peak) which matches our physical intuition for many real-world tracking problems.

```mermaid
flowchart TB
    subgraph "Representation Types"
        A["Discrete Probability"] -->|"Transitions to"| B["Gaussian (Normal) Distribution"]
        
        A --> C["Multiple arrays of values"]
        A --> D["Multimodal (can have multiple peaks)"]
        A --> E["Computationally expensive at high precision"]
        
        B --> F["Represented by mean (μ) and variance (σ²)"]
        B --> G["Unimodal (single peak)"]
        B --> H["Computationally efficient"]
    end
```

Sources: [03-Gaussians.ipynb:66-70](), [04-One-Dimensional-Kalman-Filters.ipynb:72-81]()

## Univariate Gaussian Distribution

A univariate Gaussian distribution represents a continuous random variable with probability density function:

$$f(x) = \frac{1}{\sigma\sqrt{2\pi}}e^{-\frac{1}{2}(\frac{x-\mu}{\sigma})^2}$$

Where:
- μ (mu) is the mean, representing the central value
- σ (sigma) is the standard deviation, representing the spread
- σ² is the variance

The Gaussian is often written in shorthand as N(μ, σ²) where the parameters fully define the distribution.

### Properties of Gaussian Distributions

- The total area under the curve equals 1.0
- Approximately 68% of values fall within one standard deviation of the mean
- Approximately 95% of values fall within two standard deviations
- Approximately 99.7% of values fall within three standard deviations

```mermaid
graph TD
    subgraph "Univariate Gaussian Distribution"
        A[Distribution] --> B["Mean (μ)"]
        A --> C["Variance (σ²)"]
        A --> D["PDF: f(x) = (1/σ√2π)e^(-(x-μ)²/2σ²)"]
        
        B --> E["Center of distribution"]
        C --> F["Spread/uncertainty"]
        C --> G["σ = √σ² (standard deviation)"]
        
        H["Probability regions"] --> I["68% within ±1σ"]
        H --> J["95% within ±2σ"]
        H --> K["99.7% within ±3σ"]
    end
```

Sources: [03-Gaussians.ipynb:102-154](), [Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb:54-95]()

### Working with Gaussians in Python

The repository provides functions to work with Gaussian distributions for Bayesian filtering. Key implementations include:

1. Computing Gaussian PDFs using `scipy.stats.norm`
2. Performing Bayesian updates by multiplying Gaussians
3. Implementing process noise through convolution of Gaussians

Example from the repository calculating a Gaussian PDF:

```python
from scipy.stats import norm
mu = 10  # mean
sigma = 1  # standard deviation
gaussian = norm(mu, sigma)
x = 9.5
probability = gaussian.pdf(x)
```

Sources: [03-Gaussians.ipynb:156-239](), [Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb:96-108]()

## Gaussian Fusion (Bayesian Updates)

A key property of Gaussians is their behavior during Bayesian updates. When we multiply two Gaussian distributions (such as a prior belief and a measurement likelihood), the result is another Gaussian with:

$$\mu = \frac{\sigma_1^2 \mu_2 + \sigma_2^2 \mu_1}{\sigma_1^2 + \sigma_2^2}$$

$$\sigma^2 = \frac{\sigma_1^2 \sigma_2^2}{\sigma_1^2 + \sigma_2^2}$$

This allows for efficient updates when new measurements arrive without complex calculations.

```mermaid
graph LR
    subgraph "Gaussian Multiplication (Bayesian Update)"
        A["Prior: N(μ₁, σ₁²)"] --> C
        B["Measurement: N(μ₂, σ₂²)"] --> C
        C["Multiply PDFs"] --> D["Posterior: N(μ, σ²)"]
        
        D --> E["μ = (σ₁²μ₂ + σ₂²μ₁)/(σ₁² + σ₂²)"]
        D --> F["σ² = (σ₁²σ₂²)/(σ₁² + σ₂²)"]
        
        G["Key property: Result is always a Gaussian"]
    end
```

Sources: [03-Gaussians.ipynb:289-376]()

## Multivariate Gaussian Distributions

When tracking multiple variables (e.g., position and velocity), we use multivariate Gaussian distributions. A multivariate Gaussian extends the univariate case to multiple dimensions and is defined by:

- A vector of means μ (instead of a single value)
- A covariance matrix Σ (instead of a single variance value)

The covariance matrix contains:
- Variances for each variable along the diagonal
- Covariances between variables in the off-diagonal elements

The covariance measures how two variables change together, with positive values indicating they increase together and negative values indicating inverse relationships.

```mermaid
graph TD
    subgraph "Multivariate Gaussian Components"
        A["Multivariate Gaussian"] --> B["Mean Vector (μ)"]
        A --> C["Covariance Matrix (Σ)"]
        
        B --> D["μ = [μ₁, μ₂, ..., μₙ]ᵀ"]
        
        C --> E["Σ = [σ_ij] where:"]
        E --> F["σ_ii = variance of dimension i"]
        E --> G["σ_ij = covariance between dimensions i and j"]
        
        H["Example 2D Covariance Matrix"] --> I["Σ = [[σ_x², σ_xy], [σ_xy, σ_y²]]"]
        
        J["Correlation ρ = σ_xy/(σ_x·σ_y)"]
        J --> K["ρ = 1: perfect positive correlation"]
        J --> L["ρ = 0: no correlation"]
        J --> M["ρ = -1: perfect negative correlation"]
    end
```

Sources: [05-Multivariate-Gaussians.ipynb:70-109](), [05-Multivariate-Gaussians.ipynb:117-157]()

### Correlation and Covariance

A key advantage of multivariate Gaussians is their ability to represent relationships between variables through correlation and covariance:

- **Covariance**: Measures how two variables vary together
- **Correlation**: Normalized covariance (ranges from -1 to 1)

For example, position and velocity are positively correlated when tracking an object - knowing an object is ahead of its expected position suggests it's moving faster than expected. The multivariate Gaussian captures this relationship, improving estimation accuracy.

Sources: [05-Multivariate-Gaussians.ipynb:116-122](), [05-Multivariate-Gaussians.ipynb:123-168]()

## Gaussians in Kalman Filtering

The Kalman filter uses Gaussian distributions to represent:
1. The system state (e.g., position and velocity)
2. The process model (how the state evolves)
3. Measurements (sensor readings)
4. Uncertainties in both the process and measurements

The key operations in Kalman filtering involve:
- **Prediction**: Propagating a Gaussian through a linear function
- **Update**: Multiplying Gaussians to incorporate new measurements

The filter alternates between these two steps, continuously refining the state estimate.

```mermaid
sequenceDiagram
    participant State as "State Estimate N(μₓ, Σₓ)"
    participant Prediction as "Prediction Step"
    participant Measurement as "Measurement N(μᵤ, Σᵤ)"
    participant Update as "Update Step"
    
    State->>Prediction: Current state
    Prediction->>State: Predicted state N(μₓ⁻, Σₓ⁻)
    Measurement->>Update: New measurement
    State->>Update: Predicted state
    Update->>State: Updated state N(μₓ⁺, Σₓ⁺)
    
    Note over Prediction: Apply state transition<br>Add process noise
    Note over Update: Compute Kalman gain<br>Fuse predictions with measurements
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:62-81](), [04-One-Dimensional-Kalman-Filters.ipynb:79-96]()

## Linearization for Non-linear Systems

For non-linear systems, Gaussians can be used through linearization techniques such as Taylor series expansion. This forms the basis for the Extended Kalman Filter (EKF) where the system is linearized around the current state estimate.

The Taylor series allows approximating a non-linear function as:

$$f(x) \approx f(a) + f'(a)(x-a)$$

Where:
- f(a) is the function evaluated at point a
- f'(a) is the derivative at point a

This linearization enables the application of Gaussian-based filters to non-linear problems.

Sources: [Supporting_Notebooks/Taylor-Series.ipynb:47-103]()

## Practical Applications

Gaussian models are used throughout the filtering process:

1. **State Representation**: Representing position, velocity, or other state variables
2. **Measurement Models**: Modeling sensor measurements with appropriate noise
3. **Sensor Fusion**: Combining data from multiple sensors
4. **Process Models**: Describing how the state evolves over time

### Sensor Fusion Example

One powerful application is sensor fusion, where measurements from multiple sensors are combined using Gaussian principles:

```mermaid
graph TD
    subgraph "Gaussian-based Sensor Fusion"
        A["Sensor 1: N(μ₁, σ₁²)"] --> D
        B["Sensor 2: N(μ₂, σ₂²)"] --> D
        C["Sensor 3: N(μ₃, σ₃²)"] --> D
        
        D["Fusion Algorithm"] --> E["Fused Estimate: N(μ, σ²)"]
        
        F["Properties:"]
        F --> G["More precise than any individual sensor"]
        F --> H["Weights sensors by their reliability (1/σ²)"]
        F --> I["Automatically handles conflicting measurements"]
    end
```

Sources: [Supporting_Notebooks/Iterative-Least-Squares-for-Sensor-Fusion.ipynb:54-59]()

## Conclusion

Gaussian models form the mathematical foundation of Kalman filtering, enabling efficient representation of continuous probability distributions with only a few parameters. They allow for computational simplicity while maintaining the ability to express uncertainty and properly weight both predictions and measurements. Their properties make them ideal for tracking, filtering, and sensor fusion applications.

The transition from discrete Bayesian methods to Gaussian-based methods represents a major leap in capability, enabling more precise and efficient filtering algorithms.

---

# Page: One-Dimensional Kalman Filter

# One-Dimensional Kalman Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)

</details>



This page describes the One-Dimensional Kalman Filter, which is a fundamental building block in the Kalman filter family. The one-dimensional (1D) Kalman filter tracks a single state variable, such as position along a straight line, and provides a probabilistic approach to state estimation. This acts as a stepping stone to understanding the more general multidimensional Kalman filters described in [Multivariate Kalman Filters](#3.1).

The 1D Kalman filter is a Bayesian filter that specifically uses Gaussian probability distributions to represent beliefs about system states and sensor measurements.

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Conceptual Overview

A one-dimensional Kalman filter is essentially a recursive algorithm that uses Gaussian distributions to represent uncertainty in both the system state and measurements. It provides optimal state estimation for linear systems with Gaussian noise. The Kalman filter combines predictions based on system dynamics with measurements to produce more accurate estimates than either approach alone could achieve.

### Key Characteristics

- Tracks a single state variable (such as position)
- Represents beliefs as Gaussian distributions (with mean and variance)
- Performs recursive estimation (each estimate builds on previous estimates)
- Handles noisy measurements optimally (in a mathematical sense)
- Balances prediction uncertainty with measurement uncertainty

### Kalman Filter in the Filter Ecosystem

```mermaid
flowchart TD
    subgraph "Filter Evolution"
        direction LR
        GH["g-h Filter"] --> DB["Discrete Bayes Filter"]
        DB --> G["Gaussian Models"] 
        G --> KF1D["One-Dimensional Kalman Filter"]
        KF1D --> KFM["Multivariate Kalman Filter"]
        KFM --> NLF["Nonlinear Filters\n(EKF, UKF, Particle)"]
    end
    
    subgraph "Complexity"
        direction TB
        SIMPLE["Simple"] --- COMPLEX["Complex"]
    end
    
    GH -.- SIMPLE
    NLF -.- COMPLEX
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:62-72](), [01-g-h-filter.ipynb:14-15](), [02-Discrete-Bayes.ipynb:14-16](), [03-Gaussians.ipynb:14-15]()

## Mathematical Foundation

The one-dimensional Kalman filter relies heavily on Gaussian (normal) distributions to model both the system state and measurement uncertainty. A Gaussian distribution is fully characterized by two parameters:

- **Mean (μ)**: The most likely value
- **Variance (σ²)**: A measure of the uncertainty or spread

### Beliefs as Gaussians

In the Kalman filter, beliefs about the state are represented as Gaussian probability distributions. For example, we might believe a dog is at position 10 meters with a variance of 1 m², or N(10, 1).

```mermaid
graph LR
    subgraph "Gaussian Belief"
        direction TB
        GP["Gaussian PDF"] --> MEAN["Mean: Most Likely Position"]
        GP --> VAR["Variance: Uncertainty of Position"]
    end
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:92-117](), [03-Gaussians.ipynb:102-118]()

## Kalman Filter Algorithm

The Kalman filter operates in a two-step recursive process: predict and update.

```mermaid
flowchart LR
    subgraph "Kalman Filter Cycle"
        direction LR
        PRIOR["Prior State Estimate\nN(x̂ₖ₋₁, Pₖ₋₁)"] --> PREDICT["Predict Step\n(Time Update)"]
        PREDICT --> PRED_STATE["Predicted State\nN(x̂ₖ⁻, Pₖ⁻)"]
        PRED_STATE --> UPDATE["Update Step\n(Measurement Update)"]
        UPDATE --> POSTERIOR["Posterior State Estimate\nN(x̂ₖ, Pₖ)"]
        POSTERIOR --> |"Next time step"| PRIOR
    end
    
    MEAS["Measurement\nN(zₖ, R)"] --> UPDATE
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

### Predict Step

The predict step projects the current state and error covariance forward in time:

1. State prediction: x̂ₖ⁻ = F·x̂ₖ₋₁ + B·uₖ
2. Error covariance prediction: Pₖ⁻ = F·Pₖ₋₁·F + Q

Where:
- x̂ₖ⁻ is the predicted state
- F is the state transition model
- B is the control input model
- uₖ is the control input
- Pₖ⁻ is the predicted error covariance
- Q is the process noise covariance

### Update Step

The update step incorporates a new measurement into the current state estimate:

1. Compute Kalman gain: Kₖ = Pₖ⁻·H'·(H·Pₖ⁻·H' + R)⁻¹
2. Update state estimate: x̂ₖ = x̂ₖ⁻ + Kₖ·(zₖ - H·x̂ₖ⁻)
3. Update error covariance: Pₖ = (I - Kₖ·H)·Pₖ⁻

Where:
- Kₖ is the Kalman gain
- H is the observation model
- zₖ is the measurement
- R is the measurement noise covariance

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Problem Example: Dog Tracking

Similar to the discrete Bayes filter example, the one-dimensional Kalman filter can be used to track a dog moving in a hallway. The key difference is that the Kalman filter uses continuous values (represented by Gaussian distributions) rather than discrete probabilities.

```mermaid
flowchart TD
    subgraph "Dog Tracking Problem"
        DOG["Dog with RFID Sensor"] --> SENSOR["Sensor Readings"]
        SENSOR --> FILTER["1D Kalman Filter"]
        FILTER --> BELIEF["Position Belief\nN(μ, σ²)"]
    end
    
    subgraph "Position Tracking"
        P0["Position at t=0\nN(10, 1)"] --> |"Prediction"| P1["Predicted Position\nN(12, 2)"]
        P1 --> |"Measurement\nN(11.5, 0.5)"| P2["Updated Position\nN(11.67, 0.4)"]
    end
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:79-86]()

## Implementation Structure

The one-dimensional Kalman filter implementation is relatively straightforward, consisting of the predict and update steps. Here's how the components relate:

```mermaid
classDiagram
    class KalmanFilter1D {
        +float x_est    
        +float P_est
        +float Q       
        +float R       
        +predict()
        +update(z)
    }
    
    class GaussianPDF {
        +float mean
        +float variance
        +evaluate(x)
    }
    
    KalmanFilter1D --> GaussianPDF : uses
```

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72](), [03-Gaussians.ipynb:92-117]()

## Advantages and Limitations

### Advantages
- Computationally efficient (closed-form solution)
- Optimal for linear systems with Gaussian noise
- Provides both state estimate and associated uncertainty
- Works recursively (no need to store history)

### Limitations
- Limited to one state variable
- Assumes linear system dynamics
- Assumes Gaussian noise distributions
- Cannot represent multimodal beliefs (multiple possible states)

For more complex problems requiring tracking of multiple state variables (like position and velocity), see [Multivariate Kalman Filters](#3.1).

For nonlinear problems, refer to [Nonlinear Filtering Introduction](#3.3), [Extended Kalman Filter](#3.4), [Unscented Kalman Filter](#3.5), or [Particle Filters](#3.6).

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

## Practical Considerations

When implementing a one-dimensional Kalman filter, consider:

1. **System modeling**: Define state transition and measurement models
2. **Noise characterization**: Determine process and measurement noise covariances
3. **Initialization**: Start with reasonable initial state and covariance estimates
4. **Computational requirements**: Though minimal for 1D, ensure resources are sufficient

## Summary

The one-dimensional Kalman filter is a fundamental building block in estimation theory. By representing state uncertainties with Gaussian distributions, it provides an optimal recursive solution for state estimation in linear systems with Gaussian noise. It balances predictions based on system dynamics with noisy measurements to produce more accurate estimates than either method alone.

This page has covered the conceptual understanding, mathematical framework, and practical implementation considerations of the one-dimensional Kalman filter. For more complex extensions, refer to the pages on multidimensional and nonlinear filters.

Sources: [04-One-Dimensional-Kalman-Filters.ipynb:66-72]()

---

# Page: Advanced Filtering Techniques

# Advanced Filtering Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)

</details>



This page provides an overview of the advanced filtering techniques implemented in the repository, focusing on handling nonlinear systems and more complex filtering scenarios. It covers techniques beyond the basic Kalman filter, including Extended Kalman Filters (EKF), Unscented Kalman Filters (UKF), Particle Filters, and Adaptive Filtering. For information on basic filtering concepts and fundamental Kalman filter implementations, see [Core Filtering Concepts](#2).

## Overview of Advanced Filtering Challenges

The standard Kalman filter works effectively for linear systems with Gaussian noise. However, real-world systems frequently exhibit nonlinear behavior or have non-Gaussian distributions. Advanced filtering techniques address these challenges by providing various approaches to handle:

1. **Nonlinear process models** - Systems where the state transition cannot be described linearly
2. **Nonlinear measurement models** - When sensors provide measurements that relate nonlinearly to the state
3. **Non-Gaussian distributions** - When noise or uncertainty cannot be adequately modeled with Gaussian distributions
4. **Changing system dynamics** - Systems that maneuver or change behavior unexpectedly

Sources:
[09-Nonlinear-Filtering.ipynb:66-90]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()

### Progression of Filtering Techniques

Nonlinear Filtering Diagram: Relationship Between Advanced Filtering Techniques

```mermaid
flowchart TB
    KF["Basic Kalman Filter
    (Linear Systems)"]

    subgraph "Nonlinear System Handling"
        NF["Nonlinear Filtering Approaches"]
        EKF["Extended Kalman Filter
        (EKF)"]
        UKF["Unscented Kalman Filter
        (UKF)"]
        PF["Particle Filter
        (Monte Carlo Methods)"]
    end

    subgraph "Special Cases"
        AF["Adaptive Filtering
        (Maneuvering Targets)"]
    end

    KF --> NF
    NF --> EKF
    NF --> UKF
    NF --> PF
    
    EKF -.-> AF
    UKF -.-> AF
    PF -.-> AF

    classDef default stroke:#333,stroke-width:1px;
```

Sources:
[09-Nonlinear-Filtering.ipynb:66-96]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[11-Extended-Kalman-Filters.ipynb:66-69]()
[12-Particle-Filters.ipynb:66-95]()

## Understanding Nonlinearity in Filtering

Nonlinearity creates several fundamental challenges for filtering algorithms:

1. **Loss of Gaussianity**: When a Gaussian distribution passes through a nonlinear function, the result is no longer Gaussian.
2. **No Closed-Form Solution**: Many nonlinear equations cannot be solved analytically.
3. **Linearization Errors**: Approximations made to handle nonlinearity can lead to accumulated errors and filter divergence.

Common sources of nonlinearity include:
- Trigonometric functions (e.g., radar measurements using sine and cosine)
- Square roots (e.g., distance calculations)
- Exponential relationships (e.g., atmospheric models)

Nonlinearity Effect Diagram: Impact of Nonlinearity on Distributions

```mermaid
graph LR
    A["Gaussian Input"] --> B["Nonlinear
    Function"]
    B --> C["Non-Gaussian
    Output"]
    
    subgraph "Linear Case"
        D["Gaussian Input"] --> E["Linear
        Function"]
        E --> F["Gaussian
        Output"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources:
[09-Nonlinear-Filtering.ipynb:97-122]()

## Extended Kalman Filter (EKF)

The Extended Kalman Filter (EKF) is one of the earliest and most widely used approaches for nonlinear filtering. It works by linearizing the system around the current estimate using Taylor series expansion.

### EKF Approach

1. **Linearization**: Uses first-order Taylor series expansion (Jacobian matrices) to linearize the system
2. **Standard KF Algorithm**: Applies the standard Kalman filter equations to the linearized system

### EKF Algorithm Structure

EKF Function Flow Diagram: Key Components of Extended Kalman Filter

```mermaid
flowchart TD
    F["System Model:
    f(x,u) - Nonlinear State Transition
    h(x) - Nonlinear Measurement"]
    
    subgraph "Linearization"
        J1["Compute Jacobians:
        F = ∂f/∂x (State Jacobian)
        H = ∂h/∂x (Measurement Jacobian)"]
    end
    
    subgraph "Kalman Filter Steps"
        P1["Predict:
        x̂ = f(x,u)
        P = FPF' + Q"]
        
        P2["Update:
        K = PH'(HPH' + R)⁻¹
        x̂ = x̂ + K(z - h(x̂))
        P = (I - KH)P"]
    end
    
    F --> J1
    J1 --> P1
    P1 --> P2
    
    classDef default stroke:#333,stroke-width:1px;
```

### EKF Limitations

- **Linearization Error**: First-order approximation can be inadequate for highly nonlinear systems
- **Jacobian Requirement**: Requires analytic derivatives, which can be difficult to compute
- **Divergence Risk**: Prone to divergence when initial estimate is poor or system is highly nonlinear

Sources:
[11-Extended-Kalman-Filters.ipynb:66-103]()
[11-Extended-Kalman-Filters.ipynb:104-139]()

## Unscented Kalman Filter (UKF)

The Unscented Kalman Filter addresses the limitations of the EKF by using a deterministic sampling approach called the unscented transform, which better captures nonlinear behavior without requiring Jacobian calculation.

### UKF Approach

1. **Sigma Points**: Uses a set of carefully chosen sample points around the current state estimate
2. **Nonlinear Propagation**: Passes these sigma points through the nonlinear functions directly
3. **Statistical Recovery**: Reconstructs the mean and covariance from the transformed points

### UKF Algorithm Structure

UKF Processing Diagram: Unscented Transform and Filtering Process

```mermaid
flowchart TD
    I["State Estimate
    and Covariance"]
    
    subgraph "Unscented Transform"
        S1["Generate Sigma Points
        Around Current Estimate"]
        S2["Propagate Points Through
        Nonlinear Functions"]
        S3["Reconstruct Statistics
        from Transformed Points"]
    end
    
    subgraph "UKF Algorithm"
        P1["Prediction Step:
        Propagate Sigma Points
        Through Process Model"]
        
        P2["Update Step:
        Propagate Sigma Points
        Through Measurement Model
        Calculate Kalman Gain"]
    end
    
    I --> S1
    S1 --> S2
    S2 --> S3
    
    S1 --> P1
    P1 --> P2
    
    classDef default stroke:#333,stroke-width:1px;
```

### UKF Advantages

- **No Jacobians**: Doesn't require analytic derivatives
- **Higher Accuracy**: Generally provides better performance for nonlinear systems
- **Robustness**: More stable for highly nonlinear systems and poor initial estimates

Sources:
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[10-Unscented-Kalman-Filter.ipynb:104-139]()

## Particle Filters

Particle filters use Monte Carlo sampling to represent arbitrary probability distributions, making them suitable for highly nonlinear systems and non-Gaussian distributions.

### Particle Filter Approach

1. **Particles**: Represents the state distribution using a large number of samples (particles)
2. **Propagation**: Moves each particle according to the process model
3. **Weighting**: Assigns weights based on how well particles match measurements
4. **Resampling**: Replaces unlikely particles with copies of more likely ones

### Particle Filter Algorithm

Particle Filter Diagram: Monte Carlo Sampling Process

```mermaid
flowchart TB
    I["Initial Particle
    Distribution"]
    
    subgraph "Particle Filter Cycle"
        P1["Propagate Particles
        Through Process Model"]
        P2["Weight Particles
        Based on Measurements"]
        P3["Resample Particles
        Based on Weights"]
    end
    
    I --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P1
    
    O["Output:
    State Estimate from
    Particle Statistics"]
    
    P3 --> O
    
    classDef default stroke:#333,stroke-width:1px;
```

### Particle Filter Strengths

- **Arbitrary Distributions**: Can handle any probability distribution
- **Highly Nonlinear Systems**: Performs well even with extreme nonlinearities
- **Multi-Modal Tracking**: Can track multiple hypotheses simultaneously

### Particle Filter Challenges

- **Computational Cost**: Requires many particles for high-dimensional problems
- **Particle Degeneracy**: Can suffer from sample impoverishment
- **Parameter Tuning**: Performance sensitive to number of particles and resampling strategy

Sources:
[12-Particle-Filters.ipynb:66-95]()
[12-Particle-Filters.ipynb:101-104]()

## Adaptive Filtering

Adaptive filtering techniques modify filter parameters dynamically to handle targets that change behavior, like maneuvering aircraft or vehicles with changing dynamics.

### Adaptive Approach

1. **Maneuver Detection**: Identifies when target behavior changes
2. **Parameter Adjustment**: Dynamically adjusts process noise or other parameters
3. **Innovation Monitoring**: Uses measurement residuals to detect model inadequacy

### Common Adaptive Techniques

Adaptive Filtering Diagram: Approaches to Handling Maneuvers

```mermaid
flowchart TD
    D["Target with
    Changing Dynamics"]
    
    subgraph "Adaptive Methods"
        A1["Variable Process Noise
        Adjusts Q Matrix"]
        
        A2["Multiple Model Approach
        Runs Several Filters in Parallel"]
        
        A3["Residual Monitoring
        Detects Model Mismatch"]
    end
    
    D --> A1
    D --> A2
    D --> A3
    
    O["Improved Tracking
    During Maneuvers"]
    
    A1 --> O
    A2 --> O
    A3 --> O
    
    classDef default stroke:#333,stroke-width:1px;
```

### Adaptive Filter Examples

1. **Variable Process Noise**: Increases process noise covariance when maneuvers are detected
2. **IMM (Interacting Multiple Model)**: Runs multiple models simultaneously and combines results
3. **Fading Memory**: Reduces the influence of past measurements during maneuvers

Sources:
[14-Adaptive-Filtering.ipynb:66-77]()
[14-Adaptive-Filtering.ipynb:84-90]()

## Comparison of Advanced Filtering Techniques

The following table compares the key characteristics of the advanced filtering techniques:

| Feature | Extended Kalman Filter | Unscented Kalman Filter | Particle Filter | Adaptive Filtering |
|---------|------------------------|-------------------------|----------------|-------------------|
| **Nonlinearity Handling** | First-order linearization | Sigma point sampling | Monte Carlo sampling | Varies by technique |
| **Computational Cost** | Low to moderate | Moderate | High | Depends on method |
| **Implementation Complexity** | Moderate (requires Jacobians) | Moderate | Simple algorithm, complex tuning | Moderate to high |
| **Distribution Types** | Gaussian approximation | Better Gaussian approximation | Any distribution | Varies by technique |
| **State Dimension Scalability** | Good | Good | Poor (curse of dimensionality) | Depends on method |
| **Parameter Knowledge Required** | Analytical derivatives | None | None | Model-dependent |
| **Robustness to Poor Initial Estimate** | Limited | Good | Excellent | Varies by technique |

Sources:
[09-Nonlinear-Filtering.ipynb:66-90]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[11-Extended-Kalman-Filters.ipynb:66-69]()
[12-Particle-Filters.ipynb:66-95]()
[14-Adaptive-Filtering.ipynb:66-77]()

## Implementation in FilterPy

The repository implements these advanced filtering techniques in the FilterPy library. Below is a diagram showing the key classes and their relationships:

FilterPy Class Structure Diagram: Advanced Filter Implementation

```mermaid
classDiagram
    class KalmanFilter {
        predict()
        update()
    }
    
    class ExtendedKalmanFilter {
        predict()
        update()
        JacobianF()
        JacobianH()
    }
    
    class UnscentedKalmanFilter {
        predict()
        update()
        create_sigma_points()
        unscented_transform()
    }
    
    class ParticleFilter {
        predict()
        update()
        resample()
        estimate()
    }
    
    class AdaptiveFilter {
        predict()
        update()
        adapt_noise()
    }
    
    KalmanFilter <|-- ExtendedKalmanFilter
    KalmanFilter <|-- UnscentedKalmanFilter
    
    note for ExtendedKalmanFilter "Uses Jacobian matrices\nfor linearization"
    note for UnscentedKalmanFilter "Uses sigma points\nfor nonlinear transformation"
    note for ParticleFilter "Uses Monte Carlo sampling\nto represent distributions"
    note for AdaptiveFilter "Adjusts parameters\ndynamically based on residuals"
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources:
[11-Extended-Kalman-Filters.ipynb:104-139]()
[10-Unscented-Kalman-Filter.ipynb:104-139]()
[12-Particle-Filters.ipynb:101-104]()
[14-Adaptive-Filtering.ipynb:84-90]()

## Selection Guide: Which Advanced Filter to Use?

Deciding which advanced filtering technique to use depends on several factors. This flowchart provides guidance:

Filter Selection Diagram: Decision Process for Choosing Advanced Filters

```mermaid
flowchart TD
    start["Filtering Problem"] --> q1{"Is System Linear?"}
    
    q1 -->|"Yes"| kf["Use Standard
    Kalman Filter"]
    
    q1 -->|"No"| q2{"How Nonlinear?"}
    
    q2 -->|"Mildly"| q3{"Need Jacobians?"}
    q2 -->|"Highly"| q4{"Computational
    Resources?"}
    
    q3 -->|"Can derive"| ekf["Use Extended
    Kalman Filter"]
    q3 -->|"Difficult/Impossible"| ukf["Use Unscented
    Kalman Filter"]
    
    q4 -->|"Limited"| ukf
    q4 -->|"Abundant"| q5{"Non-Gaussian or
    Multi-modal?"}
    
    q5 -->|"Yes"| pf["Use Particle
    Filter"]
    q5 -->|"No"| ukf
    
    ekf --> q6{"Maneuvering
    Target?"}
    ukf --> q6
    pf --> q6
    
    q6 -->|"Yes"| af["Add Adaptive
    Techniques"]
    q6 -->|"No"| done["Done"]
    
    af --> done
    kf --> done
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources:
[09-Nonlinear-Filtering.ipynb:66-90]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[11-Extended-Kalman-Filters.ipynb:66-69]()
[12-Particle-Filters.ipynb:66-95]()
[14-Adaptive-Filtering.ipynb:66-77]()

## Practical Implementation Considerations

When implementing advanced filtering techniques, consider the following factors:

1. **Numerical Stability**: Nonlinear filters are more prone to numerical issues. Consider:
   - Using square-root forms for covariance matrices
   - Implementing careful matrix inversion techniques
   - Checking for divergence during operation

2. **Parameter Tuning**:
   - Process noise (`Q`) and measurement noise (`R`) significantly impact performance
   - For EKF and UKF, larger process noise can help compensate for linearization errors
   - For particle filters, the number of particles affects accuracy and computational cost

3. **Initialization**:
   - Poor initial state estimates can cause filter divergence, especially in EKF
   - UKF and particle filters are more robust to initialization errors
   - Consider multiple initializations for challenging scenarios

4. **Computational Demands**:
   - EKF: Lightweight but requires Jacobian computations
   - UKF: Moderate computational demand, scales with state dimension
   - Particle Filter: Most computationally intensive, scales with number of particles

Sources:
[11-Extended-Kalman-Filters.ipynb:66-103]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[12-Particle-Filters.ipynb:66-95]()
[14-Adaptive-Filtering.ipynb:66-77]()

## Common Applications of Advanced Filtering

Different advanced filtering techniques excel in different application domains:

| Application | Recommended Filters | Key Considerations |
|-------------|---------------------|-------------------|
| **Aircraft Tracking** | EKF, UKF, IMM | Maneuvering targets, radar measurements |
| **Robot Localization** | EKF, UKF, Particle Filter | Complex environments, multiple sensors |
| **Financial Forecasting** | Particle Filter, UKF | Non-Gaussian distributions, regime changes |
| **Biological Systems** | UKF, Particle Filter | Highly nonlinear dynamics, sparse measurements |
| **Computer Vision** | Particle Filter | Multi-modal distributions, occlusions |
| **GPS/INS Navigation** | EKF, Error-State EKF | Sensor fusion, quaternion rotations |
| **Weather Forecasting** | Ensemble Kalman Filter | High-dimensional state space |

Sources:
[12-Particle-Filters.ipynb:66-95]()
[11-Extended-Kalman-Filters.ipynb:66-69]()
[10-Unscented-Kalman-Filter.ipynb:66-73]()
[14-Adaptive-Filtering.ipynb:66-77]()

---

# Page: Multivariate Kalman Filters

# Multivariate Kalman Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01-g-h-filter.ipynb](01-g-h-filter.ipynb)
- [02-Discrete-Bayes.ipynb](02-Discrete-Bayes.ipynb)
- [03-Gaussians.ipynb](03-Gaussians.ipynb)
- [04-One-Dimensional-Kalman-Filters.ipynb](04-One-Dimensional-Kalman-Filters.ipynb)
- [05-Multivariate-Gaussians.ipynb](05-Multivariate-Gaussians.ipynb)
- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)

</details>



## Purpose and Scope

This document explains multivariate Kalman filters, which extend one-dimensional Kalman filtering to handle multiple related variables simultaneously, such as position and velocity in multiple dimensions. Multivariate Kalman filters enable significantly improved tracking by modeling the correlation between these variables. For basic one-dimensional Kalman filtering, see [One Dimensional Kalman Filters](#2.4). For the underlying mathematical theory, see [Kalman Filter Math](#3.2).

## Introduction to Multivariate Kalman Filters

Multivariate Kalman filters allow us to simultaneously track and filter multiple related variables. While one-dimensional Kalman filters can only track a single state variable (like position along the x-axis), multivariate filters can handle complex systems with multiple states (position and velocity in x, y, and z dimensions) and their correlations.

The key advantages of multivariate Kalman filters include:

1. Ability to model relationships between variables (e.g., how position and velocity affect each other)
2. Support for multidimensional tracking problems
3. Improved accuracy through the use of correlation between variables
4. Capability to fuse data from multiple sensors

This chapter focuses on discretized continuous-time kinematic filters that use Newton's equations of motion.

Sources: [06-Multivariate-Kalman-Filters.ipynb:66-79]()

## Kalman Filter Algorithm

The multivariate Kalman filter follows the same Bayesian filter algorithm used throughout, with slight modifications to handle multiple variables:

```mermaid
flowchart TD
    subgraph "Kalman Filter Algorithm"
        A["Initialization"] --> B["Prediction"]
        B --> C["Update"]
        C --> B
    end

    subgraph "Initialization"
        A1["Initialize state vector"]
        A2["Initialize covariance matrix"]
    end

    subgraph "Prediction"
        B1["Use process model to predict next state"]
        B2["Update covariance to account for uncertainty"]
    end

    subgraph "Update"
        C1["Get measurement and accuracy belief"]
        C2["Compute residual between estimate and measurement"]
        C3["Compute Kalman gain based on relative accuracies"]
        C4["Set state between prediction and measurement"]
        C5["Update belief state covariance"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
```

Sources: [06-Multivariate-Kalman-Filters.ipynb:122-146]()

## Newton's Equations of Motion

Multivariate Kalman filters for physical systems often rely on Newton's equations of motion. These equations allow us to predict how systems evolve over time based on physical laws.

The basic equations include:

- Position from velocity: `x = vt + x₀`
- Position from acceleration: `x = ½at² + v₀t + x₀`
- Position from jerk: `x = ⅙jt³ + ½a₀t² + v₀t + x₀`

In calculus notation:
- `v = dx/dt`
- `a = dv/dt = d²x/dt²`

These equations provide the foundation for the process models used in Kalman filters for tracking moving objects.

Sources: [06-Multivariate-Kalman-Filters.ipynb:86-115]()

## State-Space Representation

In multivariate Kalman filters, we use state vectors to represent multiple variables simultaneously. The state typically includes position, velocity, and sometimes acceleration in various dimensions, organized in a vector.

### State Vector

A state vector for a 2D tracking problem might look like:

```
x = [ position_x ]
    [ position_y ]
    [ velocity_x ]
    [ velocity_y ]
```

### Process and Measurement Models

The multivariate Kalman filter relies on two matrix equations:

1. **Process Model**: `x_k = Fx_{k-1} + Bu + w`
   - `F` = State transition matrix
   - `B` = Control input matrix
   - `u` = Control input
   - `w` = Process noise

2. **Measurement Model**: `z = Hx + v`
   - `H` = Measurement function
   - `v` = Measurement noise

```mermaid
flowchart LR
    subgraph "State Space Representation"
        direction TB
        X1["State Vector x_{k-1}"] --> |"State Transition (F)"| X2["Predicted State x_k"]
        U["Control Input u"] --> |"Input Matrix (B)"| X2
        X2 --> |"Measurement Matrix (H)"| Z["Measurement z"]
        W["Process Noise w"] --> X2
        V["Measurement Noise v"] --> Z
    end
```

Sources: [06-Multivariate-Kalman-Filters.ipynb:122-146](), [07-Kalman-Filter-Math.ipynb:121-128]()

## Implementation of Multivariate Kalman Filter

The implementation of a multivariate Kalman filter requires several key components:

### State Transition Matrix (F)

The state transition matrix defines how the state evolves from one time step to the next. For a system tracking position and velocity in 2D with a constant time step dt:

```
F = [ 1  0  dt 0  ]
    [ 0  1  0  dt ]
    [ 0  0  1  0  ]
    [ 0  0  0  1  ]
```

This matrix advances position by velocity * dt and keeps velocity constant.

### Process Noise Covariance (Q)

The process noise covariance matrix represents uncertainty in the process model. It grows with each prediction step, reflecting increasing uncertainty over time.

### Measurement Matrix (H)

The measurement matrix maps the state vector to the measurement space. If we directly measure position but not velocity:

```
H = [ 1  0  0  0 ]
    [ 0  1  0  0 ]
```

### Kalman Gain (K)

The Kalman gain determines how much to trust the measurement versus the prediction:

```
K = P_pred H^T (H P_pred H^T + R)^-1
```

Where P_pred is the predicted covariance and R is the measurement noise covariance.

```mermaid
flowchart TD
    subgraph "Multivariate Kalman Filter Implementation"
        direction TB
        A["Initial State & Covariance"] --> B["Predict"]
        B --> C["Update"]
        C --> |"Next time step"| B
    end

    subgraph "Predict"
        B1["State Prediction: x_pred = Fx + Bu"]
        B2["Covariance Prediction: P_pred = FPF^T + Q"]
    end

    subgraph "Update"
        C1["Calculate Kalman gain: K = P_pred H^T (H P_pred H^T + R)^-1"]
        C2["Update state: x = x_pred + K(z - Hx_pred)"]
        C3["Update covariance: P = (I - KH)P_pred"]
    end

    B --> B1
    B1 --> B2
    C --> C1
    C1 --> C2
    C2 --> C3
```

Sources: [06-Multivariate-Kalman-Filters.ipynb:122-146](), [07-Kalman-Filter-Math.ipynb:144-149]()

## Handling Multiple Dimensions

Multivariate Kalman filters excel at handling multidimensional problems by:

1. **Capturing correlations**: The covariance matrix represents not just variance in each variable but also covariance between variables
2. **Unified updates**: All states are updated simultaneously using matrix operations
3. **Proper propagation of uncertainty**: Cross-correlations between variables are maintained and updated correctly

For example, in a position-velocity tracking problem, if we have high confidence in our velocity measurement, this affects our position estimate even if we don't directly measure position.

Sources: [05-Multivariate-Gaussians.ipynb:66-77](), [06-Multivariate-Kalman-Filters.ipynb:75-79]()

## Advantages Over One-Dimensional Filters

Multivariate Kalman filters provide significant advantages over using multiple independent one-dimensional filters:

1. **Correlation modeling**: They capture relationships between variables that independent filters cannot
2. **Better accuracy**: By using correlations, they achieve more accurate estimates, especially when some variables are measured more precisely than others
3. **Comprehensive uncertainty quantification**: The covariance matrix provides a complete picture of uncertainty across all variables
4. **Natural handling of derived measurements**: They can readily incorporate measurements that depend on multiple state variables

```mermaid
flowchart LR
    subgraph "One-Dimensional Filter"
        A1["Position Filter"] 
        A2["Velocity Filter"]
        A1 --- |"No information sharing"| A2
    end

    subgraph "Multivariate Filter"
        B["Position-Velocity Filter"]
        B1["Position component"] <--> |"Shares information via covariance"| B2["Velocity component"]
    end

    A1 --> |"Less accurate"| O1["Position estimate"]
    A2 --> |"Less accurate"| O2["Velocity estimate"]
    B --> |"More accurate"| O3["Joint position-velocity estimate"]
```

Sources: [05-Multivariate-Gaussians.ipynb:66-78](), [06-Multivariate-Kalman-Filters.ipynb:75-79]()

## Common Applications

Multivariate Kalman filters are widely used in various applications:

1. **Navigation systems**: Tracking position, velocity, and orientation of vehicles
2. **Robotics**: Estimating robot state for control and planning
3. **Aerospace**: Tracking aircraft and spacecraft
4. **Financial modeling**: Forecasting multiple related economic indicators
5. **Sensor fusion**: Combining data from multiple sensors to get better estimates

Sources: [06-Multivariate-Kalman-Filters.ipynb:75-79](), [08-Designing-Kalman-Filters.ipynb:84-97]()

## Limitations and Challenges

While powerful, multivariate Kalman filters have limitations:

1. **Linearity assumption**: Standard Kalman filters assume linear relationships between variables and linear measurements
2. **Gaussian noise**: They assume Gaussian noise distributions
3. **Computational complexity**: Operations on large matrices can be computationally expensive
4. **Parameter tuning**: Correctly setting process and measurement noise parameters can be challenging

For nonlinear problems, extensions like the Extended Kalman Filter (EKF) or Unscented Kalman Filter (UKF) are required, which are covered in later chapters.

Sources: [06-Multivariate-Kalman-Filters.ipynb:65-69](), [09-Nonlinear-Filtering.ipynb:66-74]()

## Implementation Example: Position-Velocity Tracking

A common application of multivariate Kalman filters is tracking position and velocity in multiple dimensions. Here's how the key matrices would be defined for a 2D tracking problem with constant time step dt:

### State Vector
```
x = [position_x, position_y, velocity_x, velocity_y]^T
```

### State Transition Matrix
```
F = [1, 0, dt, 0,
     0, 1, 0, dt,
     0, 0, 1, 0,
     0, 0, 0, 1]
```

### Process Noise Covariance (simplified)
```
Q = [dt^4/4, 0, dt^3/2, 0,
     0, dt^4/4, 0, dt^3/2,
     dt^3/2, 0, dt^2, 0,
     0, dt^3/2, 0, dt^2] * variance
```

### Measurement Matrix (measuring only position)
```
H = [1, 0, 0, 0,
     0, 1, 0, 0]
```

Sources: [06-Multivariate-Kalman-Filters.ipynb:86-115](), [08-Designing-Kalman-Filters.ipynb:84-97]()

## Further Reading

For more advanced topics related to Kalman filtering:

1. [Kalman Filter Math](#3.2) - For deeper mathematical foundations
2. [Designing Kalman Filters](#3.3) - For practical design considerations
3. [Nonlinear Filtering](#3.4) - For handling nonlinear systems
4. [Extended Kalman Filter](#3.5) - For linearization approaches to nonlinear problems
5. [Unscented Kalman Filter](#3.6) - For sigma-point approaches to nonlinear problems

Sources: [06-Multivariate-Kalman-Filters.ipynb:65-79]()

---

# Page: Kalman Filter Mathematics

# Kalman Filter Mathematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)
- [Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb](Supporting_Notebooks/Computing_and_plotting_PDFs.ipynb)
- [Supporting_Notebooks/Converting-Multivariate-Equations-to-Univariate.ipynb](Supporting_Notebooks/Converting-Multivariate-Equations-to-Univariate.ipynb)
- [Supporting_Notebooks/Iterative-Least-Squares-for-Sensor-Fusion.ipynb](Supporting_Notebooks/Iterative-Least-Squares-for-Sensor-Fusion.ipynb)
- [Supporting_Notebooks/Taylor-Series.ipynb](Supporting_Notebooks/Taylor-Series.ipynb)

</details>



This document provides the mathematical foundations necessary for understanding Kalman filters. It covers the representation of dynamic systems, state-space modeling, and the matrix math required to implement Kalman filters. For specifics about implementation of multivariate Kalman filters, see [Multivariate Kalman Filters](#3.1) and for nonlinear extensions of these equations, see [Nonlinear Filtering Introduction](#3.3).

## Modeling a Dynamic System

A dynamic system is any physical system whose state (position, velocity, temperature, etc.) evolves over time. Since calculus is the mathematics of changing values, we use differential equations to model these systems.

In a Kalman filter context, we need to account for three key components when modeling a system:

1. **The process model**: How the system evolves over time
2. **Process noise**: Unpredictable elements affecting the system
3. **Control inputs**: Known forces or inputs applied to the system

At any time t, the true state of a system can be expressed as:
```
x(t) = x_pred(t) + noise(t)
```

Where x_pred is the predicted value from our model, and noise represents the difference between our prediction and reality.

For Kalman filtering, we represent a dynamic system with a set of first-order differential equations in the form:

```
dx/dt = Ax + Bu + w
```

Where:
- A is the system dynamics matrix
- B converts control inputs (u) into effects on the system
- w represents process noise

Sources: [07-Kalman-Filter-Math.ipynb:65-128]()

## State-Space Representation of Dynamic Systems

The state-space representation allows us to convert differential equations into a form that can be used by the Kalman filter algorithm. 

We need to transform the continuous differential equation `dx/dt = Ax + Bu + w` into a discrete, recursive equation that computes the state at time step k based on time step k-1:

```
x_k = Fx_{k-1} + Bu_k
```

Where:
- F is the state transition matrix (also called the fundamental matrix)
- B transforms control inputs for the discrete case

The matrix F transforms the state from one time step to the next and is related to the system dynamics matrix A. Converting from A to F is a key mathematical challenge in Kalman filter design.

```mermaid
flowchart LR
    subgraph "Continuous Time Domain"
        A[["System Dynamics Matrix (A)"]]
        DE["dx/dt = Ax + Bu + w"]
    end
    
    subgraph "Discrete Time Domain"
        F[["State Transition Matrix (F)"]]
        DE2["x_k = Fx_{k-1} + Bu_k"]
    end
    
    A -->|"Conversion (Matrix Exponential)"| F
    DE -->|"Discretization"| DE2
```
**Diagram: Transformation from Continuous to Discrete Time Domains**

Sources: [07-Kalman-Filter-Math.ipynb:135-180]()

## Forming First Order Equations from Higher Order Equations

Most physical systems are described with higher-order differential equations. The Kalman filter requires a set of first-order equations, so we must convert higher-order equations to first-order systems.

For example, given a second-order equation `ẍ - 6ẋ + 9x = u`, we can convert it to first-order by:

1. Defining new variables: `x₁ = x` and `x₂ = ẋ`
2. Using these substitutions to get a system of first-order equations:
   - `ẋ₁ = x₂`
   - `ẋ₂ = 6x₂ - 9x₁ + u`

In vector-matrix form, this becomes:

```
[ ẋ₁ ]   [ 0  1 ] [ x₁ ]   [ 0 ] 
[ ẋ₂ ] = [ -9 6 ] [ x₂ ] + [ 1 ] u
```

Which has the form `ẋ = Ax + Bu` that we need.

Sources: [07-Kalman-Filter-Math.ipynb:182-256]()

## Finding the Fundamental Matrix for Time Invariant Systems

The Kalman filter needs to predict the state at time k based on time k-1. To do this, we need the fundamental matrix (F) that satisfies:

```
x_k = Fx_{k-1}
```

There are three common methods to find this matrix:

1. **Matrix exponential** (most common)
2. **Linear Time Invariant (LTI) System Theory**
3. **Numerical techniques**

### The Matrix Exponential

The solution to the first-order equation `ẋ = Ax` with initial condition `x(0) = x₀` is:

```
x = e^(At)x₀
```

The matrix exponential `e^(At)` is our fundamental matrix F. It can be computed with:

```
F = e^(At) = I + At + (At)²/2! + (At)³/3! + ...
```

For many practical systems, this series can be truncated after a few terms.

```mermaid
graph TD
    A[["System Dynamics Matrix (A)"]] -->|"Matrix Exponential"| F[["Fundamental Matrix (F)"]];
    F --> KF["Kalman Filter Prediction Step"];
    
    subgraph "Example: Newton's Motion"
        N1["A = [ [0,1], [0,0] ]"];
        N1 -->|"Matrix Exponential"| N2["F = [ [1,Δt], [0,1] ]"];
        N3["Position/Velocity System"];
    end
    
    A -.->|"Example"| N1;
    F -.->|"Example"| N2;
```
**Diagram: Computing Fundamental Matrix via Matrix Exponential**

Sources: [07-Kalman-Filter-Math.ipynb:282-384](), [06-Multivariate-Kalman-Filters.ipynb:75-115]()

### Time Invariance

A system is time-invariant if its behavior depends only on its current state, not explicitly on time. For time-invariant systems, special techniques can be used to compute the fundamental matrix.

If we can express the system as:
```
ẋ = f(x)
```
rather than:
```
ẋ = g(t)
```
then the system is time-invariant.

Sources: [07-Kalman-Filter-Math.ipynb:385-422]()

## Linearization

For nonlinear systems, we need linearization techniques to apply Kalman filtering. The most common approach uses Taylor series expansion to approximate a nonlinear function around a specific point.

A Taylor series expands a function f(x) around point a:

```
f(x) = f(a) + f'(a)(x-a) + f''(a)(x-a)²/2! + ...
```

For Kalman filtering, we typically use only the first two terms (first-order approximation):

```
f(x) ≈ f(a) + f'(a)(x-a)
```

This linearization is the basis for the Extended Kalman Filter (EKF), which linearizes nonlinear systems at each time step.

```mermaid
graph TD
    subgraph "Nonlinear System"
        NLS1["dx/dt = f(x,u) + w"]
        NLS2["z = h(x) + v"]
    end
    
    subgraph "Linearized System"
        LS1["dx/dt = Ax + Bu + w"]
        LS2["z = Hx + v"]
    end
    
    NLS1 -->|"Linearize at current estimate"| LS1
    NLS2 -->|"Linearize at current estimate"| LS2
    
    LS1 --> KF["Kalman Filter Algorithm"]
    LS2 --> KF
```
**Diagram: Linearization Process for Nonlinear Systems**

Sources: [09-Nonlinear-Filtering.ipynb:65-104](), [11-Extended-Kalman-Filters.ipynb:75-104]()

## Computing the Kalman Filter Equations

With the mathematical foundations established, we can now apply these concepts to the Kalman filter algorithm. The core Kalman filter equations come in two groups:

### Prediction Step
```
x̂_k|k-1 = Fx̂_k-1|k-1 + Bu_k
P_k|k-1 = FP_k-1|k-1F^T + Q
```

### Update Step
```
K_k = P_k|k-1H^T(HP_k|k-1H^T + R)^-1
x̂_k|k = x̂_k|k-1 + K_k(z_k - Hx̂_k|k-1)
P_k|k = (I - K_kH)P_k|k-1
```

Where:
- x̂ is the state estimate
- P is the error covariance matrix
- K is the Kalman gain
- Q is the process noise covariance
- R is the measurement noise covariance

These equations implement the Bayesian filtering algorithm: predict, then update with measurements.

```mermaid
graph TD
    subgraph "State-Space Representation"
        SSR1["x_k = Fx_{k-1} + Bu_k + w_k"]
        SSR2["z_k = Hx_k + v_k"]
    end
    
    subgraph "Kalman Filter Algorithm"
        KF1["Prediction: x̂_k|k-1 = Fx̂_k-1|k-1 + Bu_k"]
        KF2["Predict Covariance: P_k|k-1 = FP_k-1|k-1F^T + Q"]
        KF3["Kalman Gain: K_k = P_k|k-1H^T(HP_k|k-1H^T + R)^-1"]
        KF4["Update: x̂_k|k = x̂_k|k-1 + K_k(z_k - Hx̂_k|k-1)"]
        KF5["Update Covariance: P_k|k = (I - K_kH)P_k|k-1"]
        
        KF1 --> KF2
        KF2 --> KF3
        KF3 --> KF4
        KF4 --> KF5
        KF5 -->|"Next time step"| KF1
    end
    
    SSR1 --> KF1
    SSR2 --> KF4
```
**Diagram: Kalman Filter Algorithm Workflow**

Sources: [06-Multivariate-Kalman-Filters.ipynb:122-146]()

## Practical Example: Newton's Equations of Motion

A classic example for Kalman filtering is tracking an object moving according to Newton's equations of motion. The differential equations are:

```
ẋ = v
v̇ = a
```

In matrix form:
```
[ ẋ ]   [ 0 1 ] [ x ]
[ v̇ ] = [ 0 0 ] [ v ]
```

Computing the fundamental matrix using the matrix exponential:
```
F = e^(AΔt) = I + AΔt + (AΔt)²/2! + ...
F = [ 1 Δt ]
    [ 0  1 ]
```

This example demonstrates how we calculate the state transition matrix for a constant velocity model.

Below is a table summarizing the matrices used in various motion models:

| Motion Model | System Dynamics Matrix (A) | State Transition Matrix (F) | Process Noise (Q) |
|--------------|----------------------------|------------------------------|-------------------|
| Constant Position | [0] | [1] | [σ²] |
| Constant Velocity | [[0, 1], [0, 0]] | [[1, Δt], [0, 1]] | [[Δt⁴/4, Δt³/2], [Δt³/2, Δt²]]·σ² |
| Constant Acceleration | [[0, 1, 0], [0, 0, 1], [0, 0, 0]] | [[1, Δt, Δt²/2], [0, 1, Δt], [0, 0, 1]] | (Complex, depends on Δt)·σ² |

Sources: [06-Multivariate-Kalman-Filters.ipynb:86-115](), [07-Kalman-Filter-Math.ipynb:326-347]()

## Conclusion

This document has covered the essential mathematical foundations of the Kalman filter, from modeling dynamic systems to computing the fundamental matrices needed for implementation. These concepts bridge the gap between the physical systems we want to track and the algorithms that enable optimal state estimation.

For practical implementations and extensions of these concepts, refer to the other wiki pages on multivariate Kalman filters, nonlinear filtering methods, and specific applications like adaptive filtering.

---

# Page: Nonlinear Filtering Introduction

# Nonlinear Filtering Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)

</details>



## Purpose and Scope

This document introduces the concept of nonlinear filtering in the context of Kalman and Bayesian filters. While linear filtering techniques like the standard Kalman filter work well for linear systems, many real-world problems involve nonlinear dynamics or measurements. This introduction explains why nonlinearity poses challenges for filtering algorithms and provides an overview of different approaches for handling nonlinear systems.

For specific nonlinear filtering implementations, see the Extended Kalman Filter [3.4], Unscented Kalman Filter [3.5], and Particle Filters [3.6] pages.

Sources: [09-Nonlinear-Filtering.ipynb:65-92]()

## The Problem with Nonlinearity

Linear Kalman filters rely on linear equations and only work with linear problems. However, the real world is fundamentally nonlinear. Nonlinearity can appear in two key areas:

1. **Process model nonlinearity**: The dynamics of the system being tracked may be nonlinear. For example, an object falling through the atmosphere encounters drag that varies with altitude, resulting in nonlinear equations of motion.

2. **Measurement nonlinearity**: Sensors may provide measurements that are nonlinearly related to the state we're interested in. For instance, radar measures slant range, which requires nonlinear transformations (like square roots) to determine position coordinates.

The fundamental issue with nonlinearity in filtering is that passing a Gaussian distribution through a nonlinear function results in a non-Gaussian distribution. This breaks the core assumptions of the Kalman filter, which assumes all distributions remain Gaussian throughout the filtering process.

**Effects of Nonlinearity on Gaussian Distributions**

```mermaid
graph LR
    subgraph "Linear Transformation"
        A1["Gaussian Input"] --> B1["Linear Function"] --> C1["Gaussian Output"]
    end
    
    subgraph "Nonlinear Transformation"
        A2["Gaussian Input"] --> B2["Nonlinear Function"] --> C2["Non-Gaussian Output"]
    end
```

Sources: [09-Nonlinear-Filtering.ipynb:66-83](), [09-Nonlinear-Filtering.ipynb:97-111]()

## Mathematical Challenge

The mathematical elegance of the Kalman filter largely comes from the special properties of Gaussian distributions. When Gaussians are multiplied or added, the result is still a Gaussian. However, this property doesn't hold when Gaussians are passed through nonlinear functions.

Linear systems satisfy two key properties:
- Additivity: f(x+y) = f(x) + f(y)
- Homogeneity: f(ax) = af(x)

Most real-world systems violate these properties. For example, a nonlinear function like f(x) = x² clearly doesn't satisfy these conditions:
- f(1+2) = 9, but f(1) + f(2) = 1 + 4 = 5
- f(2×3) = 36, but 2×f(3) = 2×9 = 18

This means we need special techniques to handle nonlinear filtering problems.

Sources: [09-Nonlinear-Filtering.ipynb:97-112]()

## Approaches to Nonlinear Filtering

Several approaches have been developed to handle nonlinear filtering problems. Each has its own strengths, weaknesses, and application domains:

**Nonlinear Filtering Approaches**

```mermaid
graph TD
    A["Nonlinear Filtering Problem"] --> B["Extended Kalman Filter (EKF)"]
    A --> C["Unscented Kalman Filter (UKF)"]
    A --> D["Particle Filter"]
    A --> E["Adaptive Filtering"]
    
    B --> B1["Linearizes at current estimate"]
    B --> B2["Uses Jacobian matrices"]
    B --> B3["Traditional approach, widely used"]
    
    C --> C1["Uses sigma points to represent distribution"]
    C --> C2["Better handling of nonlinearity than EKF"]
    C --> C3["No need for Jacobian calculations"]
    
    D --> D1["Uses particles to represent any distribution"]
    D --> D2["Handles strong nonlinearity"]
    D --> D3["Computationally intensive"]
    
    E --> E1["Adapts to changing system dynamics"]
    E --> E2["Useful for maneuvering targets"]
```

Sources: [11-Extended-Kalman-Filters.ipynb:65-74](), [10-Unscented-Kalman-Filter.ipynb](), [12-Particle-Filters.ipynb:65-95](), [14-Adaptive-Filtering.ipynb:65-78]()

### Extended Kalman Filter (EKF)

The Extended Kalman Filter handles nonlinearity by linearizing the system at the point of the current estimate, and then applying the linear Kalman filter to this linearized system. It was one of the first techniques developed for nonlinear problems and remains widely used.

The EKF uses Jacobian matrices to linearize the nonlinear functions at the current estimate. However, the linearization introduces errors, especially for highly nonlinear systems or when the state estimate is far from the true state.

Sources: [11-Extended-Kalman-Filters.ipynb:65-74]()

### Unscented Kalman Filter (UKF)

The Unscented Kalman Filter takes a different approach. Instead of linearizing the nonlinear function, it uses a deterministic sampling technique known as the unscented transform. This approach selects a minimal set of sample points (sigma points) around the current state estimate, passes these points through the nonlinear functions, and then reconstructs the transformed mean and covariance.

The UKF generally performs better than the EKF for systems with significant nonlinearity and doesn't require the calculation of Jacobian matrices, which can be difficult to derive analytically for complex systems.

Sources: [10-Unscented-Kalman-Filter.ipynb:66-74]()

### Particle Filter

For highly nonlinear systems or when the noise is non-Gaussian, particle filters offer a more robust solution. These filters use Monte Carlo sampling to represent and propagate probability distributions through nonlinear functions.

Particle filters can handle:
- Multimodal distributions
- Strong nonlinearities
- Non-Gaussian noise
- Multiple simultaneous targets
- Occlusions and complex scenarios

The main drawback is their computational intensity, especially for high-dimensional state spaces.

Sources: [12-Particle-Filters.ipynb:65-95]()

## Filter Selection Guide

When deciding which nonlinear filter to use, consider these factors:

| Filter Type | Strengths | Weaknesses | Best For |
|-------------|-----------|------------|----------|
| Extended Kalman Filter | - Computationally efficient<br>- Well-established<br>- Simple implementation | - Requires Jacobian matrices<br>- Poor performance with high nonlinearity<br>- Can diverge | Mildly nonlinear systems with good initial estimates |
| Unscented Kalman Filter | - Better accuracy than EKF<br>- No Jacobian needed<br>- Handles moderate nonlinearity | - More computation than EKF<br>- Still assumes Gaussian distributions | Moderately nonlinear systems |
| Particle Filter | - Handles any distribution<br>- Works with strong nonlinearity<br>- Can track multiple targets | - Computationally intensive<br>- Requires many particles for high dimensions | Highly nonlinear systems, non-Gaussian noise, or multimodal distributions |
| Adaptive Filter | - Adjusts to changing dynamics<br>- Good for maneuvering targets | - Added complexity<br>- Parameter tuning | Targets with varying dynamics (e.g., aircraft making turns) |

Sources: [09-Nonlinear-Filtering.ipynb:84-92](), [12-Particle-Filters.ipynb:66-95](), [14-Adaptive-Filtering.ipynb:65-78]()

## Filter Comparison Based on Problem Characteristics

```mermaid
flowchart TD
    A["Nonlinear Filtering Problem"] --> B{"How nonlinear is your system?"}
    B -->|"Mildly nonlinear"| C["Extended Kalman Filter\n(EKF)"]
    B -->|"Moderately nonlinear"| D["Unscented Kalman Filter\n(UKF)"]
    B -->|"Highly nonlinear"| E{"Other factors?"}
    
    E -->|"Multimodal distribution"| F["Particle Filter"]
    E -->|"Non-Gaussian noise"| F
    E -->|"Multiple targets"| F
    E -->|"Maneuvering targets"| G["Adaptive Filter\n(may be combined with EKF/UKF)"]
    
    C --> H["Implementation in\nFilterPy library"]
    D --> H
    F --> H
    G --> H
```

Sources: [09-Nonlinear-Filtering.ipynb:84-92](), [12-Particle-Filters.ipynb:66-94]()

## Mathematical Representation

Nonlinear systems can be represented with the following equations, where the linear expressions from the Kalman filter are replaced with nonlinear functions:

For a linear Kalman filter:
```
ẋ = Ax + w
z = Hx + v
```

For a nonlinear system:
```
ẋ = f(x, u) + w
z = h(x) + v
```

Where:
- f(x, u) is a nonlinear function representing system dynamics
- h(x) is a nonlinear measurement function
- w and v are process and measurement noise

The challenge for nonlinear filtering is to estimate the state x given these nonlinear relationships.

Sources: [09-Nonlinear-Filtering.ipynb:75-107](), [11-Extended-Kalman-Filters.ipynb:75-102]()

## Nonlinearity in Practice

Understanding the specific nonlinearities in your system is crucial for selecting and implementing the appropriate filter. Some common examples of nonlinearity include:

1. **Radar measurements**: Converting range and bearing to Cartesian coordinates
2. **Atmospheric effects**: Modeling objects falling with air resistance
3. **Turning vehicles**: Tracking objects that change direction
4. **Orbital mechanics**: Tracking satellites or space debris
5. **Robot navigation**: Handling complex environment interactions

Each nonlinear filter implementation in this codebase provides specific techniques to address these challenges, with different trade-offs in accuracy, computational complexity, and ease of implementation.

Sources: [09-Nonlinear-Filtering.ipynb:65-92](), [14-Adaptive-Filtering.ipynb:65-78]()

---

# Page: Extended Kalman Filter

# Extended Kalman Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)

</details>



The Extended Kalman Filter (EKF) is a nonlinear version of the Kalman filter that linearizes the system at the current estimate to handle nonlinear systems. This page explains how the EKF works, when to use it, its mathematical foundations, implementation considerations, and its relationship to other filtering techniques. For information about other nonlinear filters, see [Unscented Kalman Filter](#3.5) and [Particle Filters](#3.6).

## Overview

The standard Kalman filter only works with linear models, but real-world problems often exhibit nonlinear behavior. The Extended Kalman Filter addresses this limitation by linearizing the nonlinear functions at the current estimate using partial derivatives.

Nonlinearity can occur in two ways:
1. The process model might be nonlinear (e.g., an object falling with drag)
2. The measurement model might be nonlinear (e.g., radar providing range and bearing)

The EKF handles these nonlinearities by using local linearization techniques, primarily through Taylor series expansion.

Sources: [11-Extended-Kalman-Filters.ipynb:65-104]()

## Linearization Concept

The fundamental concept behind the EKF is replacing nonlinear functions with linear approximations.

### EKF Linearization Process

```mermaid
flowchart LR
    A["Nonlinear System"] --> B["Compute Jacobian Matrices"]
    B --> C["Linearize Around Current Estimate"]
    C --> D["Apply Standard Kalman Filter"]
    D --> E["Update Estimate"]
    E --> |"For next time step"| B
```

For a nonlinear process model f(x,u) and measurement model h(x), the EKF computes Jacobian matrices (matrices of partial derivatives) to linearize these functions at the current state estimate. This linearization allows the use of the standard Kalman filter equations on the linearized system.

Sources: [11-Extended-Kalman-Filters.ipynb:76-103](), [09-Nonlinear-Filtering.ipynb:66-90]()

## Mathematical Foundation

In the linear Kalman filter, we have these equations:

```
ẋ = Ax + wx
z = Hx + wz
```

Where A is the system dynamics matrix and H is the measurement matrix.

For nonlinear systems, these equations become:

```
ẋ = f(x, u) + wx
z = h(x) + wz
```

Where f(x,u) is a nonlinear function of the state and control inputs, and h(x) is a nonlinear measurement function.

The EKF linearizes these functions using the Jacobian matrices:

```
F = ∂f/∂x (Jacobian of process model)
H = ∂h/∂x (Jacobian of measurement model)
```

These Jacobians are used in the standard Kalman filter equations.

Sources: [11-Extended-Kalman-Filters.ipynb:80-103](), [07-Kalman-Filter-Math.ipynb:78-129]()

## The EKF Algorithm

### EKF Algorithm Flowchart

```mermaid
flowchart TD
    subgraph "Initialization"
        A["Initialize state x̂₀ and covariance P₀"]
    end
    
    subgraph "Prediction Step"
        B["Predict state: x̂ₖ⁻ = f(x̂ₖ₋₁, uₖ₋₁)"]
        C["Compute Jacobian: Fₖ = ∂f/∂x at x̂ₖ₋₁"]
        D["Predict covariance: Pₖ⁻ = FₖPₖ₋₁Fₖᵀ + Q"]
    end
    
    subgraph "Update Step"
        E["Compute Jacobian: Hₖ = ∂h/∂x at x̂ₖ⁻"]
        F["Predict measurement: ẑₖ = h(x̂ₖ⁻)"]
        G["Compute Kalman gain: Kₖ = Pₖ⁻Hₖᵀ(HₖPₖ⁻Hₖᵀ + R)⁻¹"]
        H["Update state: x̂ₖ = x̂ₖ⁻ + Kₖ(zₖ - ẑₖ)"]
        I["Update covariance: Pₖ = (I - KₖHₖ)Pₖ⁻"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> |"Next time step"| B
```

The EKF algorithm follows the same predict-update cycle as the standard Kalman filter but with additional steps to linearize the nonlinear functions.

Sources: [11-Extended-Kalman-Filters.ipynb:101-144]()

## Key Implementation Considerations

1. **Computing Jacobians**: The most challenging aspect of implementing an EKF is calculating the Jacobian matrices. This requires partial derivatives of your system's nonlinear functions.

2. **Local Linearization Errors**: The EKF uses first-order Taylor series approximation, which introduces linearization errors. These errors grow with the degree of nonlinearity.

3. **Initialization**: Proper initialization of the state and covariance is critical, as the EKF's performance depends on having a good initial estimate.

4. **Computational Complexity**: Computing Jacobians can be computationally expensive for complex systems.

Sources: [11-Extended-Kalman-Filters.ipynb:144-200]()

## Comparison with Other Nonlinear Filters

### Filtering Techniques Comparison

```mermaid
graph TD
    subgraph "Nonlinear Filtering Techniques"
        A["Kalman Filter"]
        B["Extended Kalman Filter (EKF)"]
        C["Unscented Kalman Filter (UKF)"]
        D["Particle Filter"]
    end
    
    subgraph "Properties"
        A1["Linear Systems Only"]
        B1["Linearizes Nonlinear Functions"]
        B2["Requires Jacobian Calculation"]
        B3["First-Order Approximation"]
        C1["Sigma Point Approximation"]
        C2["No Jacobian Required"]
        C3["Better for Highly Nonlinear Systems"]
        D1["Monte Carlo Sampling"]
        D2["Can Handle Any Distribution"]
        D3["Computationally Expensive"]
    end
    
    A --- A1
    B --- B1
    B --- B2
    B --- B3
    C --- C1
    C --- C2
    C --- C3
    D --- D1
    D --- D2
    D --- D3
```

### Filtering Approach Comparison

| Filter Type | Approach to Nonlinearity | Advantages | Disadvantages |
|-------------|--------------------------|------------|---------------|
| EKF | Linearizes using Jacobians | Computationally efficient, works well for mild nonlinearities | Requires derivation of Jacobians, poor performance with high nonlinearity |
| UKF | Sample points around estimate (sigma points) | No Jacobians needed, better approximation for nonlinear systems | More computationally expensive than EKF |
| Particle Filter | Monte Carlo sampling with many particles | Can handle any nonlinearity or non-Gaussian distributions | Most computationally expensive, requires tuning |

Sources: [10-Unscented-Kalman-Filter.ipynb:66-73](), [12-Particle-Filters.ipynb:66-94]()

## Example: Radar Tracking Problem

A classic example of EKF application is tracking an aircraft using radar measurements. Radar provides range and bearing measurements (r, θ), but we want to track the aircraft's position and velocity in Cartesian coordinates (x, y, vx, vy).

### Radar Tracking System

```mermaid
graph TD
    A["Aircraft"] --> B["Radar Sensor"]
    B --> C["Measurement: Range, Bearing (r, θ)"]
    C --> D["EKF"]
    E["Motion Model: x = x + vx*dt\ny = y + vy*dt"] --> D
    D --> F["State Estimate:\nPosition (x,y)\nVelocity (vx,vy)"]
    
    subgraph "Measurement Function h(x)"
        H1["r = √(x² + y²)"]
        H2["θ = atan2(y, x)"]
    end
    
    subgraph "Jacobian H"
        J1["∂r/∂x = x/r"]
        J2["∂r/∂y = y/r"]
        J3["∂θ/∂x = -y/(x²+y²)"]
        J4["∂θ/∂y = x/(x²+y²)"]
    end
    
    C -.-> H1
    C -.-> H2
    H1 -.-> J1
    H1 -.-> J2
    H2 -.-> J3
    H2 -.-> J4
```

The measurement function is nonlinear (involving square roots and arctangent), requiring the EKF approach.

Sources: [11-Extended-Kalman-Filters.ipynb:203-250]()

## Strengths and Limitations

### Strengths
- Works well for mildly nonlinear systems
- Computationally efficient compared to other nonlinear filters
- Well-established technique with extensive literature

### Limitations
- Performance degrades with highly nonlinear systems
- Requires calculation of Jacobian matrices, which can be challenging
- Linearization introduces errors that may cause filter divergence
- Assumes Gaussian noise and distributions

Sources: [11-Extended-Kalman-Filters.ipynb:66-75](), [09-Nonlinear-Filtering.ipynb:88-106]()

## Implementation in Code

The implementation of an EKF requires the following key components:

1. Nonlinear process model function f(x,u)
2. Nonlinear measurement model function h(x)
3. Process model Jacobian ∂f/∂x
4. Measurement model Jacobian ∂h/∂x
5. Standard Kalman filter equations using these Jacobians

### Implementation Components

```mermaid
graph TD
    subgraph "EKF Implementation"
        A["Nonlinear Process Model f(x,u)"]
        B["Process Jacobian F = ∂f/∂x"]
        C["Nonlinear Measurement Model h(x)"]
        D["Measurement Jacobian H = ∂h/∂x"]
        E["Predict Step"]
        F["Update Step"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> F
    E --> F
    F --> |"Next Iteration"| E
```

Sources: [11-Extended-Kalman-Filters.ipynb:250-300]()

## When to Use EKF vs. Other Approaches

The EKF is most appropriate when:
- Your system has mild nonlinearities
- You can calculate Jacobian matrices
- Computational efficiency is important
- The system can be reasonably approximated by Gaussian distributions

Consider alternative approaches like UKF or Particle Filters when:
- The system has strong nonlinearities
- Calculating Jacobians is difficult or impossible
- The system has non-Gaussian noise or multi-modal distributions
- Computational efficiency is less critical than accuracy

Sources: [09-Nonlinear-Filtering.ipynb:85-90](), [10-Unscented-Kalman-Filter.ipynb:66-73](), [12-Particle-Filters.ipynb:66-94]()

## Conclusion

The Extended Kalman Filter is a powerful technique for nonlinear state estimation that balances computational efficiency with the ability to handle nonlinear systems. By linearizing the system at each time step, it extends the applicability of the Kalman filter to a wide range of real-world problems.

While the EKF has limitations with highly nonlinear systems and requires the potentially complex calculation of Jacobian matrices, it remains one of the most widely used techniques for nonlinear filtering due to its relative simplicity and proven effectiveness in many applications.

---

# Page: Unscented Kalman Filter

# Unscented Kalman Filter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)
- [experiments/ukfloc.py](experiments/ukfloc.py)
- [experiments/ukfloc2.py](experiments/ukfloc2.py)

</details>



The Unscented Kalman Filter (UKF) is a powerful algorithm designed to handle nonlinear state estimation problems. It addresses limitations of the standard Kalman filter when dealing with nonlinear systems by avoiding direct linearization in favor of a deterministic sampling approach. This page explains the theory, implementation, and applications of the UKF, showing how it fits between the Extended Kalman Filter ([Extended Kalman Filter](#3.4)) and Particle Filters ([Particle Filters](#3.6)) in terms of performance and complexity.

## Overview of Nonlinear Filtering Problems

Nonlinear filters tackle problems where either the process model or the measurement model (or both) involve nonlinear functions. These nonlinearities present challenges because, unlike linear systems, passing Gaussian distributions through nonlinear functions produces non-Gaussian results.

Common nonlinear filtering examples include:
- Radar tracking (nonlinear measurements involving square roots)
- Object tracking with drag or wind effects (nonlinear process models)
- Navigation systems with heading/bearing information

Sources: [09-Nonlinear-Filtering.ipynb:1-97](), [10-Unscented-Kalman-Filter.ipynb:65-72]()

## Diagram: Filtering Algorithm Spectrum

```mermaid
flowchart LR
    KF["Kalman Filter"]
    EKF["Extended Kalman Filter"]
    UKF["Unscented Kalman Filter"]
    PF["Particle Filter"]

    KF --> EKF --> UKF --> PF

    KF["Kalman Filter\n(Linear systems only)"]
    EKF["Extended Kalman Filter\n(Linearization approach)"]
    UKF["Unscented Kalman Filter\n(Sigma point approach)"]
    PF["Particle Filter\n(Monte Carlo approach)"]

    style KF fill:white,stroke:black
    style EKF fill:white,stroke:black
    style UKF fill:white,stroke:black,stroke-width:4px
    style PF fill:white,stroke:black
```

Sources: [09-Nonlinear-Filtering.ipynb:65-97](), [10-Unscented-Kalman-Filter.ipynb:65-72]()

## The Problem with Nonlinearity

When a Gaussian distribution passes through a nonlinear function, the resulting distribution is no longer Gaussian. This creates issues for traditional Kalman filters, which assume Gaussian distributions throughout.

### Diagram: Effect of Nonlinearity on Probability Distributions

```mermaid
graph TD
    subgraph "Linear System"
        A1["Gaussian Input"] --> B1["Linear Function"] --> C1["Gaussian Output"]
    end
    
    subgraph "Nonlinear System"
        A2["Gaussian Input"] --> B2["Nonlinear Function"] --> C2["Non-Gaussian Output"]
    end
    
    style A1 fill:white,stroke:black
    style B1 fill:white,stroke:black
    style C1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style C2 fill:white,stroke:black
```

Sources: [09-Nonlinear-Filtering.ipynb:66-90](), [10-Unscented-Kalman-Filter.ipynb:73-104]()

## The Unscented Transform

The UKF addresses the nonlinearity problem using the unscented transform, which:

1. Selects a set of deterministically chosen sigma points that represent the original distribution
2. Passes these sigma points through the nonlinear function
3. Reconstructs a Gaussian approximation from the transformed sigma points

### Diagram: Unscented Transform Process

```mermaid
flowchart LR
    subgraph "Input Distribution"
        A["Gaussian\nState Estimate"]
    end
    
    subgraph "Sigma Points"
        B1["Sigma Point 1"]
        B2["Sigma Point 2"]
        B3["..."]
        B4["Sigma Point 2n+1"]
    end
    
    subgraph "Transformed Points"
        C1["Transformed Point 1"]
        C2["Transformed Point 2"]
        C3["..."]
        C4["Transformed Point 2n+1"]
    end
    
    subgraph "Output Distribution"
        D["New Gaussian\nApproximation"]
    end
    
    A --> B1 & B2 & B3 & B4
    B1 --> |"Nonlinear Function"| C1
    B2 --> |"Nonlinear Function"| C2
    B3 --> |"Nonlinear Function"| C3
    B4 --> |"Nonlinear Function"| C4
    C1 & C2 & C3 & C4 --> D
    
    style A fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style B4 fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
    style C4 fill:white,stroke:black
    style D fill:white,stroke:black
```

Sources: [10-Unscented-Kalman-Filter.ipynb:105-173]()

## Sigma Points Generation

### Merwe Scaled Sigma Points

The most common sigma point selection method is the Merwe Scaled Sigma Points, which offers tunable parameters to control the distribution of the sigma points:

| Parameter | Description |
|-----------|-------------|
| Alpha (α) | Controls spread of sigma points (typically 1e-3 to 1) |
| Beta (β)  | Prior knowledge of distribution (2 is optimal for Gaussians) |
| Kappa (κ) | Secondary scaling parameter (typically 0 or 3-n) |

Sigma points are calculated using these formulas:
- First sigma point: current mean (x)
- Additional sigma points: x ± √((n+λ)P), where λ = α²(n+κ)-n
- Each point has a specific weight for mean and covariance calculations

Sources: [10-Unscented-Kalman-Filter.ipynb:174-240](), [experiments/ukfloc.py:113-114]()

## The UKF Algorithm

The UKF algorithm follows a predict-update cycle similar to the Kalman filter, but using sigma points to handle nonlinearities:

### Prediction Step
1. Generate sigma points from the current state estimate and covariance
2. Propagate sigma points through the nonlinear process model
3. Calculate predicted mean and covariance from transformed sigma points

### Update Step
1. Generate sigma points from the predicted state and covariance
2. Project sigma points through the measurement function
3. Calculate measurement mean and covariance
4. Calculate cross-correlation between state and measurements
5. Calculate Kalman gain
6. Update state estimate and covariance

Sources: [10-Unscented-Kalman-Filter.ipynb:241-301]()

### Diagram: UKF Algorithm Flow

```mermaid
flowchart TD
    A["Initial State & Covariance"] --> B["Generate Sigma Points"]
    B --> C["Propagate Sigma Points\nthrough Process Model"]
    C --> D["Calculate Predicted\nMean & Covariance"]
    D --> E["Generate New Sigma Points\nfrom Prediction"]
    E --> F["Project Sigma Points\nthrough Measurement Function"]
    F --> G["Calculate Measurement\nMean & Covariance"]
    G --> H["Calculate Cross-Correlation\nMatrix"]
    H --> I["Calculate Kalman Gain"]
    I --> J["Update State Estimate\n& Covariance"]
    J --> K["Next Time Step"] --> B

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [10-Unscented-Kalman-Filter.ipynb:241-301]()

## Handling Non-Additive Noise

The UKF can handle both additive and non-additive noise. For non-additive noise, the augmented state approach is used:

1. Augment the state vector with the process and measurement noise components
2. Generate sigma points for this augmented state
3. Process the sigma points with the noise components included

This approach allows the UKF to handle complex noise models more effectively than the EKF.

Sources: [10-Unscented-Kalman-Filter.ipynb:302-350]()

## Angle Normalization and Special States

For states involving angles (like bearing or heading), special handling is required because angles wrap around (e.g., 359° and 1° are close but numerically far apart). The UKF implementation uses:

1. Residual functions that normalize angle differences
2. Special mean calculation functions that handle circular quantities correctly

```python
def normalize_angle(x):
    x = x % (2 * np.pi)    # force in range [0, 2 pi)
    if x > np.pi:          # move to [-pi, pi]
        x -= 2 * np.pi
    return x

def state_mean(sigmas, Wm):
    # Special mean calculation for states with angles
    x = np.zeros(3)
    sum_sin, sum_cos = 0., 0.
    
    for i in range(len(sigmas)):
        s = sigmas[i]
        x[0] += s[0] * Wm[i]
        x[1] += s[1] * Wm[i]
        sum_sin += sin(s[2])*Wm[i]
        sum_cos += cos(s[2])*Wm[i]
    
    x[2] = atan2(sum_sin, sum_cos)
    return x
```

Sources: [experiments/ukfloc.py:19-86]()

## Comparison with Other Filters

| Feature | Extended Kalman Filter | Unscented Kalman Filter | Particle Filter |
|---------|------------------------|-------------------------|-----------------|
| Approach | Linearization (Taylor series) | Deterministic sampling | Monte Carlo sampling |
| Computational cost | Lower | Medium | Higher |
| Accuracy for mild nonlinearities | Good | Better | Best |
| Accuracy for strong nonlinearities | Poor | Good | Best |
| Handles multimodal distributions | No | No | Yes |
| Ease of implementation | Complex (requires Jacobians) | Medium (no derivatives) | Simple |
| Memory requirements | Low | Medium | High |

Sources: [09-Nonlinear-Filtering.ipynb:80-97](), [10-Unscented-Kalman-Filter.ipynb:351-400](), [12-Particle-Filters.ipynb:66-95]()

## Implementation in Code

The UKF is implemented using classes and functions that handle the algorithm steps. Key components include:

### Diagram: UKF Implementation Structure

```mermaid
classDiagram
    class UnscentedKalmanFilter {
        -dim_x: int
        -dim_z: int
        -fx: function
        -hx: function
        -points: SigmaPoints
        -Q: matrix
        -R: matrix
        -x: vector
        -P: matrix
        +predict()
        +update()
    }
    
    class SigmaPoints {
        <<Interface>>
        +compute_points()
        +weights()
    }
    
    class MerweScaledSigmaPoints {
        -n: int
        -alpha: float
        -beta: float
        -kappa: float
        +compute_points()
        +weights()
    }
    
    class JulierSigmaPoints {
        -n: int
        -kappa: float
        +compute_points()
        +weights()
    }
    
    SigmaPoints <|-- MerweScaledSigmaPoints
    SigmaPoints <|-- JulierSigmaPoints
    UnscentedKalmanFilter o-- SigmaPoints
```

Sources: [10-Unscented-Kalman-Filter.ipynb:401-500](), [experiments/ukfloc.py:9-114]()

## Example Applications

The UKF is particularly well-suited for several applications:

### Nonlinear Measurement Problems

When measurement functions involve nonlinear operations, such as:
- Radar measurements (range and bearing)
- GPS measurements (latitude/longitude to Cartesian)
- Vision-based sensors

### Tracking with Motion Models

When objects follow nonlinear motion:
- Aircraft tracking with turn models
- Ballistic trajectory tracking
- Vehicles with nonholonomic constraints

### Navigation and Localization

The UKF is excellent for navigation problems where:
- State includes heading/orientation
- Movement involves rotational components
- Measurements come from different sensor types

Sources: [10-Unscented-Kalman-Filter.ipynb:501-700](), [experiments/ukfloc.py:89-114]()

## Tuning the UKF

Proper tuning is crucial for optimal UKF performance:

1. **Sigma Point Parameters**:
   - Small α (0.001 to 0.1) for highly nonlinear problems
   - β = 2 is optimal for Gaussian distributions
   - κ = 0 is often sufficient or κ = 3-n

2. **Process Noise Covariance (Q)**:
   - Should reflect system dynamics uncertainty
   - Too small: overconfidence, potential divergence
   - Too large: slow response to real changes

3. **Measurement Noise Covariance (R)**:
   - Should match actual sensor noise characteristics
   - Can be estimated from sensor specifications or calibration

Sources: [10-Unscented-Kalman-Filter.ipynb:701-800]()

## Advantages and Limitations

### Advantages
- No need to calculate Jacobian or Hessian matrices
- More accurate for nonlinear systems than EKF
- More computationally efficient than particle filters
- Handles non-additive noise well with augmented state approach

### Limitations
- Cannot handle multimodal distributions
- Requires careful tuning of parameters
- More computationally intensive than EKF
- Less accurate than particle filters for highly nonlinear systems

Sources: [10-Unscented-Kalman-Filter.ipynb:801-850](), [12-Particle-Filters.ipynb:66-95]()

## Related Techniques

### Square Root UKF
A numerically stable variant that operates on the square root of the covariance matrix to improve numerical stability in limited-precision environments.

### Unscented Rauch-Tung-Striebel Smoother
An extension that performs both forward and backward passes through data to provide improved estimates when the entire dataset is available.

Sources: [10-Unscented-Kalman-Filter.ipynb:851-end](), [13-Smoothing.ipynb:62-73]()

## Integration with Adaptive Techniques

The UKF can be enhanced with adaptive methods that detect and respond to changes in system dynamics:

- Process noise adaptation to handle maneuvers
- Innovation-based adaptation to detect model mismatch
- Multiple model approaches using several UKFs in parallel

These adaptations help overcome limitations when system characteristics change during operation.

Sources: [14-Adaptive-Filtering.ipynb:62-77]()

---

# Page: Particle Filters

# Particle Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)
- [animations/04_gaussian_animate.gif](animations/04_gaussian_animate.gif)
- [animations/Gaussians_Animations.ipynb](animations/Gaussians_Animations.ipynb)
- [animations/particle_animate.ipynb](animations/particle_animate.ipynb)
- [animations/particle_filter_anim.gif](animations/particle_filter_anim.gif)

</details>



This document covers particle filters, a powerful approach to state estimation that excels at handling highly nonlinear systems and non-Gaussian noise. Unlike Kalman filters which use Gaussian distributions to represent uncertainty, particle filters use a set of weighted samples (particles) to represent probability distributions of the system state.

For information about other nonlinear filtering techniques like the Extended Kalman Filter, see [Extended Kalman Filters](#3.4), or the Unscented Kalman Filter, see [Unscented Kalman Filters](#3.5).

## Motivation: Limitations of Other Filters

Traditional filtering techniques struggle with several challenging characteristics common in real-world problems:

- **Multimodal distributions**: Tracking multiple objects simultaneously
- **Occlusions**: Objects hiding behind other objects
- **Nonlinear behavior**: Objects with complex motion patterns like aircraft buffeted by winds
- **Nonlinear measurements**: Sensors like radar that provide nonlinear measurements
- **Non-Gaussian noise**: Noise that cannot be accurately modeled by Gaussian distributions
- **Continuous state space**: State variables that vary smoothly over time
- **Multivariate systems**: Tracking multiple attributes simultaneously
- **Unknown process models**: Systems where the underlying model is not fully known

Each traditional filter has significant limitations:

| Filter Type | Limitations |
|-------------|-------------|
| Discrete Bayes filter | Discrete and univariate |
| Kalman filter | Only optimal for linear systems with Gaussian noise |
| Extended Kalman filter | Struggles with strong nonlinearities and non-Gaussian noise |
| Unscented Kalman filter | Not multimodal, cannot handle occlusions |

Particle filters address these limitations by using a fundamentally different approach to state estimation.

Sources: [12-Particle-Filters.ipynb:65-94]()

## Monte Carlo Sampling and Particle Representation

### Monte Carlo Sampling

Rather than assuming Gaussian distributions, particle filters use Monte Carlo sampling to represent arbitrary probability distributions. This allows them to handle nonlinear transformations that would distort Gaussian distributions.

The key insight is that passing samples through a nonlinear function preserves the statistical properties of the underlying distribution, even when the shape of that distribution changes dramatically.

```mermaid
flowchart LR
    subgraph "Gaussian Distribution"
        A["PDF"]
    end
    subgraph "Particle Representation"
        B["Samples/Particles"]
    end
    subgraph "Non-Gaussian Result"
        C["Transformed Particles"]
    end
    
    A --> B
    B --"Nonlinear Function"--> C
```

Sources: [12-Particle-Filters.ipynb:100-105]()

### Particle Representation of State

In a particle filter, the state distribution is represented by a set of weighted samples or "particles":

- Each particle represents a possible state of the system
- Particles have weights representing their probability
- The collection of particles approximates the probability distribution
- More particles in a region indicate higher probability

This representation can model any probability distribution, including multimodal distributions where multiple distinct possibilities exist simultaneously.

```mermaid
flowchart TD
    subgraph "Particle Filter Representation"
        P1["Particle 1: State=s1, Weight=w1"]
        P2["Particle 2: State=s2, Weight=w2"]
        P3["Particle 3: State=s3, Weight=w3"]
        PN["Particle N: State=sN, Weight=wN"]
        P1 --- P2
        P2 --- P3
        P3 --- PN
        P3 -.- More["..."]
        More -.- PN
    end
```

Sources: [12-Particle-Filters.ipynb:100-125](), [animations/particle_animate.ipynb:55-68]()

## Particle Filter Algorithm

The particle filter algorithm consists of four main steps:

### 1. Initialization

- Create a set of particles
- Distribute them according to initial belief about the state
- Assign equal weights to all particles initially

```mermaid
graph TD
    A["Initialize N particles"] --> B["Set equal weights (1/N)"]
    B --> C["Distribute particles across state space"]
```

Sources: [animations/particle_animate.ipynb:55-68]()

### 2. Prediction

For each particle:
- Apply the process model to move the particle's state forward in time
- Add random noise to model uncertainty in the process

```mermaid
graph TD
    A["Previous particles"] --> B["Apply process model to each particle"]
    B --> C["Add random noise to each particle"]
    C --> D["New predicted particles"]
```

Sources: [animations/particle_animate.ipynb:71-79]()

### 3. Update

When a measurement arrives:
- Calculate the likelihood of the measurement for each particle
- Update the weight of each particle based on this likelihood
- Particles that align well with measurements get higher weights

```mermaid
graph TD
    A["Predicted particles"] --> B["New measurement arrives"]
    B --> C["Calculate likelihood for each particle"]
    C --> D["Update particle weights"]
```

Sources: [animations/particle_animate.ipynb:81-97]()

### 4. Resampling

To prevent degeneracy (where most particles have negligible weight):
- Resample particles with probability proportional to their weights
- Reset all weights to be equal after resampling
- This concentrates particles in high-probability regions

```mermaid
graph TD
    A["Weighted particles"] --> B["Sample new particles based on weights"]
    B --> C["Reset weights to 1/N"]
    C --> D["New particle set"]
```

Sources: [animations/particle_animate.ipynb:99-126]()

## Implementation Details

The particle filter is implemented in the `ParticleFilter` class, which provides methods for prediction, update, and resampling.

### Core Class Structure

```mermaid
classDiagram
    class ParticleFilter {
        +particles
        +weights
        +N
        +x_dim
        +y_dim
        +predict(u, std)
        +update(z, R, landmarks)
        +resample()
        +estimate()
    }
```

### Initialization

The `ParticleFilter` class is initialized with a number of particles `N` and the dimensions of the state space:

```python
def __init__(self, N, x_dim, y_dim):
    self.particles = np.empty((N, 3))  # x, y, heading
    self.N = N
    self.x_dim = x_dim
    self.y_dim = y_dim
    
    # distribute particles randomly with uniform weight
    self.weights = np.empty(N)
    self.weights.fill(1./N)
    self.particles[:, 0] = uniform(0, x_dim, size=N)
    self.particles[:, 1] = uniform(0, y_dim, size=N)
    self.particles[:, 2] = uniform(0, 2*np.pi, size=N)
```

Sources: [animations/particle_animate.ipynb:55-68]()

### Prediction Step

The `predict` method applies the process model to each particle:

```python
def predict(self, u, std):
    """ move according to control input u with noise std"""
    
    self.particles[:, 2] += u[0] + randn(self.N) * std[0]
    self.particles[:, 2] %= 2 * np.pi
    
    d = u[1] + randn(self.N)
    self.particles[:, 0] += np.cos(self.particles[:, 2]) * d
    self.particles[:, 1] += np.sin(self.particles[:, 2]) * d
```

Sources: [animations/particle_animate.ipynb:71-79]()

### Update Step

The `update` method incorporates measurements to update particle weights:

```python
def update(self, z, R, landmarks):
    """Update the weights based on the likelihood of the measurement z"""
    
    for i, landmark in enumerate(landmarks):
        # Calculate expected measurement for each particle
        # Update weights based on how well particles match measurements
        distance = np.linalg.norm(self.particles[:, 0:2] - landmark, axis=1)
        weight = scipy.stats.norm(distance, R).pdf(z[i])
        self.weights *= weight
    
    # Normalize weights
    self.weights += 1.e-300  # avoid division by zero
    self.weights /= sum(self.weights)
```

Sources: [animations/particle_animate.ipynb:81-97]()

### Resampling Step

The `resample` method creates a new set of particles based on the current weights:

```python
def resample(self):
    """Resample particles according to their weights"""
    
    cumulative_sum = np.cumsum(self.weights)
    cumulative_sum[-1] = 1.  # avoid round-off error
    
    # Draw N samples from [0, 1) and find which particles they map to
    indexes = np.searchsorted(cumulative_sum, random(self.N))
    
    # Create new particles and reset weights
    self.particles = self.particles[indexes]
    self.weights = np.full(self.N, 1.0 / self.N)
```

Sources: [animations/particle_animate.ipynb:99-126]()

## Advantages and Limitations

### Advantages

- Can represent any probability distribution, not just Gaussians
- Handles highly nonlinear systems and measurements
- Can track multiple hypotheses simultaneously (multimodal distributions)
- Relatively simple to implement
- Does not require linearization of nonlinear functions
- Can incorporate non-Gaussian noise models
- Suitable for problems with unknown process models

### Limitations

- Computationally intensive, especially with high-dimensional state spaces
- Requires many particles for accurate representation
- Can suffer from particle degeneracy (too many particles with negligible weight)
- May need sophisticated resampling strategies for complex problems
- Not as efficient as Kalman filters for linear systems with Gaussian noise

Sources: [12-Particle-Filters.ipynb:65-94]()

## Visualization of Particle Filters

The behavior of particle filters can be visualized through animations that show how particles evolve over time. An example animation is provided in the `particle_filter_anim.gif` file, which demonstrates how particles:

1. Initially spread across the state space
2. Gradually concentrate in high-probability regions as measurements arrive
3. Follow the true state as it changes over time
4. Maintain multiple hypotheses when measurements are ambiguous

The animation code in `particle_animate.ipynb` creates these visualizations by plotting particles at each step of the algorithm.

Sources: [animations/particle_animate.ipynb](), [animations/particle_filter_anim.gif]()

## Summary

Particle filters provide a powerful approach to state estimation for nonlinear systems with non-Gaussian noise. They represent probability distributions using weighted particles, which allows them to model complex uncertainty that cannot be captured by parametric distributions. The algorithm consists of prediction, update, and resampling steps that evolve the particle set over time.

While computationally more intensive than Kalman filters, particle filters excel at handling the complex, nonlinear, and multimodal distributions that arise in many real-world problems. This makes them particularly valuable for challenging applications like robot localization, object tracking with occlusions, and navigation with ambiguous landmarks.

---

# Page: Smoothing and Adaptive Filtering

# Smoothing and Adaptive Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [06-Multivariate-Kalman-Filters.ipynb](06-Multivariate-Kalman-Filters.ipynb)
- [07-Kalman-Filter-Math.ipynb](07-Kalman-Filter-Math.ipynb)
- [08-Designing-Kalman-Filters.ipynb](08-Designing-Kalman-Filters.ipynb)
- [09-Nonlinear-Filtering.ipynb](09-Nonlinear-Filtering.ipynb)
- [10-Unscented-Kalman-Filter.ipynb](10-Unscented-Kalman-Filter.ipynb)
- [11-Extended-Kalman-Filters.ipynb](11-Extended-Kalman-Filters.ipynb)
- [12-Particle-Filters.ipynb](12-Particle-Filters.ipynb)
- [13-Smoothing.ipynb](13-Smoothing.ipynb)
- [14-Adaptive-Filtering.ipynb](14-Adaptive-Filtering.ipynb)

</details>



This page documents the advanced filtering techniques of smoothing and adaptive filtering in the Kalman-and-Bayesian-Filters-in-Python repository. While standard Kalman filtering techniques work well for objects with predictable behavior, they struggle with maneuvering targets or situations where measurements from both past and future need to be combined. Smoothing and adaptive filtering address these challenges.

For information about other nonlinear filtering techniques, see [Nonlinear Filtering Introduction](#3.3), [Extended Kalman Filter](#3.4), [Unscented Kalman Filter](#3.5), and [Particle Filters](#3.6).

## Smoothing

Smoothing refers to the process of estimating the state of a system using measurements from both past and future time steps. Unlike filtering, which only uses measurements up to the current time, smoothers use additional information to produce more accurate state estimates, especially for historical data analysis.

### Fixed-Interval Smoothing

Fixed-interval smoothing is particularly useful for post-processing applications where all measurements are already available and the goal is to obtain the most accurate estimate of the state at each time point.

Diagram: Smoothing Process Flow

```mermaid
flowchart LR
    A["Raw Measurements"] --> B["Forward Filter Pass"]
    B --> C["Filtered Estimates"]
    C --> D["Backward Smoother Pass"]
    D --> E["Smoothed Estimates"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [06-Multivariate-Kalman-Filters.ipynb](), [09-Nonlinear-Filtering.ipynb]()

The Rauch-Tung-Striebel (RTS) smoother is a common implementation that consists of:
1. Forward pass: Running a Kalman filter forward in time
2. Backward pass: Starting from the final state estimate and working backward to update each state

### Advantages of Smoothing

1. More accurate state estimates than filtering alone, especially for historical data
2. Better estimation of system dynamics when both past and future measurements are considered
3. Reduced error covariance compared to filtering
4. Smoother trajectories in tracking applications

Diagram: Filtering vs Smoothing Comparison

```mermaid
graph TD
    subgraph "Filtering"
        F1["Initial State"] --> F2["Predict"]
        F2 --> F3["Update with Measurement"]
        F3 --> F4["Final Filtered Estimate"]
        F3 -->|"Next Timestep"| F2
    end
    
    subgraph "Smoothing"
        S1["Forward Pass\nFiltering"] --> S2["Final Filtered Estimate"]
        S2 --> S3["Backward Pass\nSmoothing"]
        S3 --> S4["Final Smoothed Estimate"]
    end
    
    style F1 fill:white,stroke:black
    style F2 fill:white,stroke:black
    style F3 fill:white,stroke:black
    style F4 fill:white,stroke:black
    style S1 fill:white,stroke:black
    style S2 fill:white,stroke:black
    style S3 fill:white,stroke:black
    style S4 fill:white,stroke:black
```

Sources: [07-Kalman-Filter-Math.ipynb](), [09-Nonlinear-Filtering.ipynb]()

## Adaptive Filtering

Adaptive filtering addresses situations where the process model inadequately represents the system dynamics, such as with maneuvering targets or in environments with changing conditions.

### The Maneuvering Target Problem

Standard Kalman filters assume a consistent process model (often constant velocity or constant acceleration). However, real-world objects like aircraft, cars, or sailboats may maneuver unexpectedly or encounter changing environmental factors that the process model doesn't capture.

Diagram: Adaptive Filtering Components

```mermaid
flowchart TD
    A["Measurements"] --> B["Kalman Filter"]
    B --> C["State Estimates"]
    D["Residual\nMonitoring"] --> E["Parameter\nAdjustment"]
    E --> B
    C --> D
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [14-Adaptive-Filtering.ipynb:69-78]()

### Adaptive Approaches

Several approaches exist for implementing adaptive filtering:

1. **Residual-Based Adaptation**: Monitoring the residual (difference between predicted and measured values) to detect maneuvers and adjust filter parameters.

2. **Multiple Model Approaches**: Running multiple filters with different parameters in parallel and combining their results based on which model best matches the current behavior.

3. **Process Noise Adaptation**: Dynamically adjusting the process noise covariance matrix (Q) based on detected maneuvers.

4. **Fading Memory Filters**: Reducing the influence of past measurements when maneuvers are detected.

### Implementation Example: ManeuveringTarget Class

The repository includes a `ManeuveringTarget` class that simulates targets that can change speed and direction:

[14-Adaptive-Filtering.ipynb:105-149]()

This class allows for:
- Setting initial position, velocity, and heading
- Updating position based on current state
- Changing commanded heading and speed over a specified number of steps

### NoisySensor for Testing

To test adaptive filters, the repository includes a `NoisySensor` class:

[14-Adaptive-Filtering.ipynb:167-176]()

This simulates sensor readings with Gaussian noise, allowing for realistic testing of filtering algorithms against maneuvering targets.

## Adaptive Filtering Techniques

The repository implements several adaptive filtering techniques to handle maneuvering targets:

### Process Noise Adaptation

This approach dynamically adjusts the process noise (Q) when maneuvers are detected:

Diagram: Process Noise Adaptation

```mermaid
graph TD
    A["Compute Innovation/Residual"] --> B["Check Residual\nAgainst Threshold"]
    B -->|"Residual > Threshold"| C["Increase Process Noise"]
    B -->|"Residual <= Threshold"| D["Maintain or Decrease\nProcess Noise"]
    C --> E["Apply Updated Filter"]
    D --> E
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [14-Adaptive-Filtering.ipynb]()

### Interacting Multiple Model (IMM)

IMM uses multiple Kalman filters, each with different process models, and combines their outputs based on likelihood:

Diagram: Interacting Multiple Model

```mermaid
flowchart TD
    A["Input\nMeasurement"] --> B1["Model 1\nKalman Filter"]
    A --> B2["Model 2\nKalman Filter"]
    A --> B3["Model N\nKalman Filter"]
    B1 --> C["Model\nProbability\nCalculation"]
    B2 --> C
    B3 --> C
    C --> D["Combined\nState Estimate"]
    C --> E["Model\nMixing/Interaction"]
    E -->|"Next cycle"| B1
    E -->|"Next cycle"| B2
    E -->|"Next cycle"| B3
    
    style A fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [14-Adaptive-Filtering.ipynb]()

## Integration with Other Filtering Techniques

Smoothing and adaptive filtering techniques can be combined with other nonlinear filtering approaches for more robust solutions:

Diagram: Integration with Other Filters

```mermaid
graph TD
    subgraph "Measurement Processing"
        A["Raw Measurements"] --> B["Filtering"]
        B --> C["State Estimates"]
    end
    
    subgraph "Filter Options"
        D["Standard\nKalman Filter"]
        E["Extended\nKalman Filter"]
        F["Unscented\nKalman Filter"]
        G["Particle Filter"]
    end
    
    subgraph "Advanced Techniques"
        H["Adaptive\nFiltering"]
        I["Smoothing"]
    end
    
    B --- D
    B --- E
    B --- F
    B --- G
    C --- H
    C --- I
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
```

Sources: [09-Nonlinear-Filtering.ipynb](), [14-Adaptive-Filtering.ipynb]()

## Practical Applications

Smoothing and adaptive filtering techniques find applications in:

1. **Vehicle Tracking**: Tracking cars, aircraft, or ships that maneuver unexpectedly
2. **Robotics**: Handling changing dynamics and environmental conditions
3. **Financial Analysis**: Processing historical data for more accurate trend identification
4. **Weather Forecasting**: Adapting to changing meteorological conditions
5. **Post-Processing Analysis**: Improving historical data accuracy using smoother estimates

### Performance Considerations

- Smoothing requires storing the entire sequence of measurements and state estimates
- Adaptive filtering can be computationally intensive, particularly for multiple model approaches
- There is often a trade-off between responsiveness to maneuvers and filter stability

## Implementation in FilterPy

The FilterPy library provides implementations for both smoothing and adaptive filtering:

```python
# Example of RTS Smoother usage
from filterpy.kalman import KalmanFilter
from filterpy.common import rts_smoother

# Run Kalman filter forward
kf = KalmanFilter(dim_x=4, dim_z=2)
# Configure kf...
filtered, covariances = kf.batch_filter(measurements)

# Apply smoother to the filtered results
smoothed, smoothed_covariances = rts_smoother(filtered, covariances, kf.F, kf.Q)
```

Sources: [07-Kalman-Filter-Math.ipynb](), [14-Adaptive-Filtering.ipynb]()

## Summary

Smoothing and adaptive filtering extend the capabilities of standard Kalman filtering techniques to handle:

- Historical data analysis with both past and future measurements (smoothing)
- Maneuvering targets or systems with changing dynamics (adaptive filtering)

By implementing these advanced techniques, more accurate state estimates can be achieved in a wider range of application scenarios, particularly those involving dynamic changes in system behavior.

---

# Page: Implementation and Utilities

# Implementation and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [experiments/ILS.py](experiments/ILS.py)
- [experiments/gauss.py](experiments/gauss.py)
- [experiments/two_radar.py](experiments/two_radar.py)
- [experiments/ukf_range.py](experiments/ukf_range.py)
- [kf_book/538.json](kf_book/538.json)
- [kf_book/book_plots.py](kf_book/book_plots.py)
- [kf_book/gh_internal.py](kf_book/gh_internal.py)
- [kf_book/kf_internal.py](kf_book/kf_internal.py)
- [kf_book/mkf_internal.py](kf_book/mkf_internal.py)
- [table_of_contents.ipynb](table_of_contents.ipynb)

</details>



This page provides an overview of the supporting software components that enable the Kalman and Bayesian Filters in Python book. These utilities include visualization tools, implementation modules, the FilterPy library, and animation systems that collectively make the educational content interactive and accessible. For information about the book building system, see [Book Building System](#5).

## System Architecture Overview

The implementation utilities consist of several interconnected components that support the educational content of the book.

### Component Relationships

```mermaid
flowchart TD
    subgraph "Core Utilities"
        BP["book_plots.py"] -.-> BF["book_format.py"]
        GH["gh_internal.py"] --> BP
        MKF["mkf_internal.py"] --> BP
        KF["kf_internal.py"] --> BP
    end
    
    subgraph "External Library"
        FP["FilterPy Library"]
        FPK["filterpy.kalman"] --> FP
        FPC["filterpy.common"] --> FP
        FPD["filterpy.discrete"] --> FP
        FPMC["filterpy.monte_carlo"] --> FP
    end
    
    subgraph "Visualization System"
        ANI["Animation Notebooks"]
        VIZ["Visualization Tools"]
        BP --> VIZ
        VIZ --> ANI
    end
    
    subgraph "Example Scripts"
        UKF["ukf_range.py"]
        TR["two_radar.py"]
        ILS["ILS.py"]
    end
    
    FP --> GH
    FP --> MKF
    FP --> KF
    FP --> UKF
    FP --> TR
    FP --> ILS
    
    BP --> JN["Jupyter Notebooks"]
    JN --> BOOK["Kalman and Bayesian Filters"]
```

Sources: [kf_book/book_plots.py:1-460](), [kf_book/gh_internal.py:1-228](), [kf_book/mkf_internal.py:1-481](), [README.md:112-127]()

## FilterPy Library

The FilterPy library provides the implementations of the filtering algorithms discussed in the book. It is developed as a separate project but is tightly integrated with the book's examples and exercises.

### FilterPy Structure and Integration

```mermaid
flowchart LR
    subgraph "FilterPy Library"
        KM["filterpy.kalman"]
        CM["filterpy.common"]
        DM["filterpy.discrete"]
        MC["filterpy.monte_carlo"]
        
        KM --> KF["KalmanFilter"]
        KM --> EKF["ExtendedKalmanFilter"]
        KM --> UKF["UnscentedKalmanFilter"]
        DM --> DBF["DiscreteFilter"]
        MC --> PF["ParticleFilter"]
    end
    
    subgraph "Book Examples"
        CH4["Ch 4: 1D Kalman Filter"] --> KF
        CH6["Ch 6: Multivariate KF"] --> KF
        CH10["Ch 10: Unscented KF"] --> UKF
        CH11["Ch 11: Extended KF"] --> EKF
        CH2["Ch 2: Discrete Bayes"] --> DBF
        CH12["Ch 12: Particle Filters"] --> PF
    end
```

FilterPy can be installed using pip:

```
pip install filterpy
```

The book uses FilterPy for all filter implementations, allowing readers to focus on understanding the algorithms rather than implementation details.

Sources: [README.md:112-127](), [table_of_contents.ipynb:112-117]()

## Book-Specific Utilities

The `kf_book` package contains various modules that provide visualization and implementation support for the book's examples.

### Key Visualization Functions in book_plots.py

The `book_plots.py` module provides a comprehensive set of plotting functions used throughout the book to visualize filter behavior, measurements, and ground truth.

```mermaid
flowchart TD
    subgraph "book_plots.py Functions"
        PTrack["plot_track()"] 
        PMeas["plot_measurements()"]
        PFilter["plot_filter()"]
        PResid["plot_residual_limits()"]
        BPlot["bar_plot()"]
        SetSize["set_figsize()"]
        
        PTrack --"Visualizes"--> GT["Ground Truth Trajectory"]
        PMeas --"Visualizes"--> SM["Sensor Measurements"]
        PFilter --"Visualizes"--> FO["Filter Output"]
        PResid --"Visualizes"--> FR["Filter Residuals/Covariance"]
        BPlot --"Visualizes"--> PD["Probability Distributions"]
        SetSize --"Configures"--> PS["Plot Size/Appearance"]
    end
```

| Function | Purpose |
|----------|---------|
| `plot_track()` | Plots the ground truth trajectory of an object |
| `plot_measurements()` | Plots sensor measurements with optional line connections |
| `plot_filter()` | Plots filter estimates, optionally with variance |
| `plot_residual_limits()` | Plots standard deviation limits as a shaded region |
| `bar_plot()` | Creates bar plots for discrete probability distributions |
| `set_figsize()` | Sets the figure size for plots |
| `show_legend()` | Displays the legend in a consistent position |
| `predict_update_chart()` | Creates a diagram showing the Kalman filter's predict-update cycle |

Sources: [kf_book/book_plots.py:27-409]()

### Filter-Specific Internal Modules

Several modules provide internal implementation support for specific filter types covered in the book:

- **gh_internal.py**: Support for g-h filters (Chapter 1)
- **mkf_internal.py**: Support for multivariate Kalman filters (Chapter 6)
- **kf_internal.py**: Support for Kalman filters (Chapter 4)

These modules contain functions to generate examples, visualize filter behavior, and implement filter internals that are explained in the book.

```mermaid
flowchart LR
    subgraph "Internal Implementation Modules"
        GH["gh_internal.py"]
        MKF["mkf_internal.py"]
        KF["kf_internal.py"]
        
        GH --> GHP["plot_hypothesis1-5()"]
        GH --> GHPG["plot_gh_results()"]
        MKF --> MKFP["plot_track_ellipses()"]
        MKF --> MKF3D["plot_3d_covariance()"]
        KF --> KFP["plot_dog_track()"]
    end
    
    subgraph "Book Chapters"
        GHP --> CH1["Chapter 1: g-h Filter"]
        GHPG --> CH1
        MKFP --> CH6["Chapter 6: Multivariate KF"]
        MKF3D --> CH6
        KFP --> CH4["Chapter 4: 1D Kalman Filter"]
    end
```

Sources: [kf_book/gh_internal.py:27-226](), [kf_book/mkf_internal.py:37-476](), [kf_book/kf_internal.py:27-92]()

## Animation System

The book includes an animation system that generates visual demonstrations of filter behavior. These animations help to build intuition for how the filters work.

### Animation System Components

```mermaid
flowchart TD
    subgraph "Animation Notebooks"
        DBA["discrete_bayes_animations.ipynb"]
        PA["particle_animate.ipynb"]
        KFA["Kalman_Filters_Animations.ipynb"]
    end
    
    subgraph "Animation Output"
        GIF["GIF Animations"]
        MP4["MP4 Videos"]
    end
    
    subgraph "Supporting Code"
        BP["book_plots.py"]
        MP["matplotlib"]
    end
    
    DBA --> GIF
    PA --> GIF
    KFA --> GIF
    DBA --> MP4
    PA --> MP4
    KFA --> MP4
    
    BP --> DBA
    BP --> PA
    BP --> KFA
    MP --> DBA
    MP --> PA
    MP --> KFA
```

The animation notebooks generate visualizations like the dog tracking example seen in the README, which shows a Kalman filter tracking a moving object.

Sources: [README.md:17](), [table_of_contents.ipynb:117-130]()

## Experiment Scripts

The `experiments` directory contains standalone Python scripts that demonstrate the use of various filters in practical applications. These scripts provide more complex and realistic examples than those in the main book.

### Key Experiment Scripts

```mermaid
flowchart TD
    subgraph "Experiment Scripts"
        UKF["ukf_range.py"]
        TR["two_radar.py"]
        ILS["ILS.py"]
        
        UKF --> RS["RadarSim Class"]
        RS --> GR["get_range()"]
        
        TR --> RST["RadarStation Class"]
        TR --> ACS["ACSim Class"]
        
        ILS --> TRF["transmitter_range()"]
        ILS --> LOP["lop_ils()"]
    end
    
    subgraph "FilterPy Components Used"
        FPUKF["UnscentedKalmanFilter"]
        FPQ["Q_discrete_white_noise"]
    end
    
    UKF --> FPUKF
    TR --> FPUKF
    TR --> FPQ
```

| Script | Purpose |
|--------|---------|
| `ukf_range.py` | Demonstrates an Unscented Kalman Filter for range-only tracking of a moving object |
| `two_radar.py` | Implements multi-sensor fusion using two radar stations to track an aircraft |
| `ILS.py` | Demonstrates iterative least squares for position estimation from multiple transmitters |

These experiments provide practical examples of how to apply the filtering techniques to real-world problems.

Sources: [experiments/ukf_range.py:18-114](), [experiments/two_radar.py:28-282](), [experiments/ILS.py:9-141]()

## Environment Setup

The book provides an environment.yml file that specifies the dependencies required to run the code:

```yaml
name: kf_bf
dependencies:
- python
- pip
- ipython
- jupyter
- matplotlib
- scipy
- sympy
- pip:
  - filterpy
```

You can create a conda environment using:

```
conda env update -f environment.yml
conda activate kf_bf
```

This sets up all necessary dependencies for running the book's code and utilities.

Sources: [environment.yml:1-12](), [README.md:128-141]()

## Summary

The implementation and utilities components of the Kalman and Bayesian Filters in Python repository provide a comprehensive set of tools for visualizing, implementing, and understanding filtering algorithms. These components are carefully designed to support the educational goals of the book, making complex concepts accessible through interactive examples and visualizations.

The integration with the FilterPy library ensures that readers can easily move from the book's examples to implementing filters for their own applications. The book-specific utilities, particularly the visualization functions in `book_plots.py`, enable the creation of clear and consistent visualizations throughout the book.

Together, these components create a powerful learning environment that combines theoretical explanations with practical implementations and visual demonstrations.

---

# Page: FilterPy Library

# FilterPy Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)
- [table_of_contents.ipynb](table_of_contents.ipynb)

</details>



## Purpose and Scope

FilterPy is an open-source Python library that implements the Bayesian and Kalman filtering algorithms described in the "Kalman and Bayesian Filters in Python" book. It provides production-ready implementations of filtering algorithms, allowing readers to apply theoretical concepts to real-world problems without having to implement these complex algorithms from scratch.

The library supports all the filtering techniques discussed in the book, including Kalman filters (standard, extended, unscented), discrete Bayes filters, g-h filters, particle filters, smoothers, and more. It's designed to be accessible for hobbyists and engineers while still being robust enough for serious applications.

For information about the visualization tools used to demonstrate these filters in the book, see [Visualization Tools](#4.2).

Sources: README.md

## Installation

FilterPy can be installed from PyPI using pip:

```bash
pip install filterpy
```

For the latest development version, you can clone the GitHub repository:

```bash
git clone https://github.com/rlabbe/filterpy
```

The library is included as a dependency in the book's environment configuration:

Sources: README.md, environment.yml:11-11

## Library Architecture

### FilterPy Component Structure

```mermaid
graph TD
    A["FilterPy Library"] --> B["kalman"]
    A --> C["common"]
    A --> D["discrete"]
    A --> E["monte_carlo"]
    
    B --> F["KalmanFilter"]
    B --> G["ExtendedKalmanFilter"]
    B --> H["UnscentedKalmanFilter"]
    B --> I["MerweScaledSigmaPoints"]
    B --> J["IMMEstimator"]
    B --> K["Smoothers"]
    
    C --> L["StateFunctions"]
    C --> M["MeasurementFunctions"]
    C --> N["Discretization"]
    
    D --> O["DiscreteFilter"]
    D --> P["GHFilter"]
    
    E --> Q["ParticleFilter"]
    E --> R["ResamplingFunctions"]
```

This diagram shows the major components of FilterPy, organized by subpackage. The `kalman` subpackage is the most extensive, containing various Kalman filter implementations and supporting classes.

Sources: README.md

### Relationship Between FilterPy and Book Content

```mermaid
graph TD
    subgraph "FilterPy Library"
        A["kalman Subpackage"]
        B["discrete Subpackage"]
        C["monte_carlo Subpackage"]
    end
    
    subgraph "Book Chapters"
        D["Ch 1: g-h Filter"]
        E["Ch 2: Discrete Bayes"]
        F["Ch 4-6: Kalman Filters"]
        G["Ch 10: Unscented KF"]
        H["Ch 11: Extended KF"]
        I["Ch 12: Particle Filters"]
        J["Ch 13: Smoothing"]
        K["Ch 14: Adaptive Filtering"]
    end
    
    B --> D
    B --> E
    A --> F
    A --> G
    A --> H
    A --> J
    A --> K
    C --> I
```

This diagram illustrates how FilterPy's components directly support the concepts taught in each chapter of the book. Each chapter introduces theoretical concepts which are then implemented using FilterPy classes and functions.

Sources: README.md, table_of_contents.ipynb:14-90

## Key Subpackages

### kalman Subpackage

The `kalman` subpackage is the most comprehensive part of FilterPy, containing implementations of:

- `KalmanFilter`: Standard Kalman filter for linear systems
- `ExtendedKalmanFilter`: For nonlinear systems using linearization
- `UnscentedKalmanFilter`: For highly nonlinear systems
- `IMMEstimator`: Interacting Multiple Model estimator for systems with multiple behaviors
- Various smoothers: Rauch-Tung-Striebel (RTS) smoother and others
- Sigma point calculation functions for the UKF

These implementations correspond to the material covered in chapters 4 through 11 of the book.

Sources: README.md, table_of_contents.ipynb:32-48, table_of_contents.ipynb:59-71

### discrete Subpackage

The `discrete` subpackage implements fundamental filters that serve as building blocks for understanding more complex algorithms:

- `DiscreteFilter`: Implementation of the discrete Bayes filter (Chapter 2)
- `GHFilter`: Implementation of the g-h (alpha-beta) filter (Chapter 1)

These filters introduce core concepts that underpin all other Bayesian filters.

Sources: README.md, table_of_contents.ipynb:18-25

### monte_carlo Subpackage

The `monte_carlo` subpackage implements:

- `ParticleFilter`: For highly nonlinear and non-Gaussian problems
- Resampling algorithms: Essential for preventing particle degeneracy

These components support Chapter 12 on particle filters.

Sources: README.md, table_of_contents.ipynb:72-74

### common Subpackage

The `common` subpackage provides utility functions and classes used across all filters:

- State transition functions
- Measurement functions
- Discretization utilities
- Statistical operations

These utilities make it easier to implement and configure the various filters.

Sources: README.md

## Usage Patterns

### Typical Kalman Filter Workflow

```mermaid
sequenceDiagram
    participant User
    participant Filter as "FilterPy KalmanFilter"
    
    User->>Filter: Initialize (dim_x, dim_z)
    User->>Filter: Set F (state transition matrix)
    User->>Filter: Set H (measurement function)
    User->>Filter: Set R (measurement noise)
    User->>Filter: Set Q (process noise)
    User->>Filter: Set initial x (state) and P (covariance)
    
    loop For each measurement z
        User->>Filter: predict()
        User->>Filter: update(z)
        Filter-->>User: Return x (state estimate)
    end
```

This sequence diagram shows the typical workflow when using a Kalman filter from FilterPy. After initialization and configuration, the filter repeatedly predicts and updates as new measurements arrive.

Sources: README.md

### Comparison of Filter Implementation Complexity

| Filter Type | Implementation Complexity | Key FilterPy Class | Best For |
|-------------|---------------------------|-------------------|----------|
| g-h Filter | Low | `GHFilter` | Simple tracking with constant behavior |
| Discrete Bayes | Low | `DiscreteFilter` | Systems with discrete states |
| Kalman Filter | Medium | `KalmanFilter` | Linear systems with Gaussian noise |
| Extended KF | High | `ExtendedKalmanFilter` | Mildly nonlinear systems |
| Unscented KF | Medium-High | `UnscentedKalmanFilter` | Highly nonlinear systems |
| Particle Filter | High | `ParticleFilter` | Non-Gaussian, highly nonlinear systems |

This table compares the different filter types implemented in FilterPy, their relative complexity, and their ideal use cases.

Sources: table_of_contents.ipynb:18-74

## Examples and Documentation

The FilterPy library is designed to work seamlessly with the examples in the book. Most chapters contain code examples that use FilterPy classes and functions to implement the concepts being taught.

Additionally, the FilterPy GitHub repository contains test scripts that demonstrate how to use the library in standalone applications outside of the Jupyter Notebook environment.

A detailed listing of important FilterPy classes and their implementations can be found in Appendix F of the book.

Sources: README.md:115-127, table_of_contents.ipynb:112-115

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [00-Preface.ipynb](00-Preface.ipynb)
- [book_format.py](book_format.py)
- [experiments/ILS.py](experiments/ILS.py)
- [experiments/gauss.py](experiments/gauss.py)
- [experiments/two_radar.py](experiments/two_radar.py)
- [experiments/ukf_range.py](experiments/ukf_range.py)
- [kf_book/538.json](kf_book/538.json)
- [kf_book/book_plots.py](kf_book/book_plots.py)
- [kf_book/gh_internal.py](kf_book/gh_internal.py)
- [kf_book/kf_internal.py](kf_book/kf_internal.py)
- [kf_book/mkf_internal.py](kf_book/mkf_internal.py)

</details>



## Purpose and Scope

The Visualization Tools system provides specialized plotting and graphical display capabilities for Kalman and Bayesian filters in Python. These tools support the educational content of the book by creating clear, consistent, and informative visualizations that help readers understand filter concepts, behaviors, and mathematical properties. This page documents the core visualization components, their functionality, and how they are used throughout the book to illustrate filtering concepts.

For information about the animation system that builds on these visualization tools, see [Animation System](#4.3).

## Architecture Overview

The visualization system is built on top of Matplotlib and includes specialized functions for plotting Kalman filter concepts, Bayesian probability distributions, and filter performance metrics.

```mermaid
flowchart TD
    subgraph "Core Visualization Components"
        BP["book_plots.py"]
        BF["book_format.py"]
        styles["538.json\nMatplotlib Style"]
    end
    
    subgraph "Filter-Specific Visualizations"
        GH["gh_internal.py\n(g-h Filter)"]
        KF["kf_internal.py\n(Kalman Filter)"]
        MKF["mkf_internal.py\n(Multivariate KF)"]
    end
    
    subgraph "External Dependencies"
        MPL["matplotlib"]
        NP["numpy"]
        IPY["IPython"]
    end
    
    subgraph "Book Content"
        notebooks["Jupyter Notebooks"]
    end
    
    MPL --> BP
    NP --> BP
    IPY --> BF
    styles --> BF
    
    BP --> GH
    BP --> KF
    BP --> MKF
    
    BP --> notebooks
    BF --> notebooks
    GH --> notebooks
    KF --> notebooks
    MKF --> notebooks
```

Sources: [kf_book/book_plots.py:1-460](), [book_format.py:1-184](), [kf_book/gh_internal.py:1-228](), [kf_book/mkf_internal.py:1-481](), [kf_book/kf_internal.py:1-92](), [kf_book/538.json:1-31]()

## Core Visualization Components

### Book Plots Module

The `book_plots.py` module is the central component of the visualization system, providing a comprehensive set of functions for creating consistent plots throughout the book.

```mermaid
classDiagram
    class book_plots {
        +set_figsize(x, y) : None
        +reset_figsize() : None
        +figsize(x, y) : context_manager
        +plot_measurements(xs, ys, dt, color, lw, label, lines) : plots
        +plot_track(xs, ys, dt, label, c, lw) : plots
        +plot_filter(xs, ys, dt, c, label, var) : plots
        +plot_kf_output(xs, filter_xs, zs, title, aspect_equal) : None
        +plot_residual_limits(Ps, stds) : None
        +bar_plot(pos, x, ylim, title, c) : None
        +plot_belief_vs_prior(belief, prior) : None
        +plot_prior_vs_posterior(prior, posterior, reverse) : None
        +hinton(W, maxweight) : None
        +show_legend() : None
        +set_labels(title, x, y) : None
        +set_limits(x, y) : None
    }
```

Sources: [kf_book/book_plots.py:1-460]()

### Book Format Module

The `book_format.py` module handles the overall formatting and style of visualizations, ensuring a consistent look across all notebooks in the book.

```mermaid
classDiagram
    class book_format {
        +test_installation() : None
        +set_style() : HTML
        +numpy_precision(precision) : context_manager
        +printoptions() : context_manager
    }
```

Sources: [book_format.py:1-184]()

## Visualization Functions by Category

### General Plot Utilities

These functions handle basic plot setup and configuration:

| Function | Purpose |
|----------|---------|
| `set_figsize(x, y)` | Sets the figure size to specific dimensions in inches |
| `reset_figsize()` | Resets figure size to default dimensions |
| `figsize(x, y)` | Context manager for temporarily changing figure size |
| `set_labels(title, x, y)` | Sets the title, x-label, and y-label of a plot |
| `set_limits(x, y)` | Sets the x and y axis limits |
| `show_legend()` | Displays the legend in a consistent position |

Sources: [kf_book/book_plots.py:29-44](), [kf_book/book_plots.py:279-296](), [kf_book/book_plots.py:209-210]()

### Measurement and Filter Visualizations

These functions create standardized plots for measurements, filter outputs, and truth data:

| Function | Purpose |
|----------|---------|
| `plot_measurements(xs, ys, dt, color, lw, label, lines)` | Plots measurement data with consistent formatting |
| `plot_filter(xs, ys, dt, c, label, var)` | Plots filter estimates with optional variance bands |
| `plot_track(xs, ys, dt, label, c, lw)` | Plots ground truth or reference tracks |
| `plot_kf_output(xs, filter_xs, zs, title, aspect_equal)` | Plots measurements, filter output, and truth together |
| `plot_predictions(p, rng, label)` | Plots prediction points with distinctive marker |

Sources: [kf_book/book_plots.py:335-408](), [kf_book/book_plots.py:298-303]()

### Probability and Belief Visualizations

These functions visualize probability distributions and Bayesian concepts:

| Function | Purpose |
|----------|---------|
| `bar_plot(pos, x, ylim, title, c)` | Creates bar plots for discrete probability distributions |
| `plot_belief_vs_prior(belief, prior)` | Plots belief and prior distributions side by side |
| `plot_prior_vs_posterior(prior, posterior, reverse)` | Plots prior and posterior distributions side by side |

Sources: [kf_book/book_plots.py:213-276]()

### Educational Concept Visualizations

These functions create specialized plots for teaching filter concepts:

| Function | Purpose |
|----------|---------|
| `predict_update_chart()` | Creates a diagram showing the prediction-update cycle of Kalman filters |
| `show_residual_chart(show_eq, show_H)` | Creates a chart explaining the concept of residuals in Kalman filters |
| `plot_errorbars(bars, xlims, ylims)` | Plots error bars for comparing uncertainty |

Sources: [kf_book/book_plots.py:103-164](), [kf_book/book_plots.py:167-207](), [kf_book/book_plots.py:64-100]()

## Filter-Specific Visualization Modules

Each filter type has specialized visualization functions in separate modules:

### g-h Filter Visualizations

The `gh_internal.py` module provides visualizations specific to g-h filters, including hypothesis testing and estimation charts.

```mermaid
flowchart LR
    subgraph "gh_internal.py"
        direction TB
        plot_hypothesis["plot_hypothesis1-5()"]
        plot_estimate["plot_estimate_chart_1-3()"]
        plot_gh_results["plot_gh_results()"]
        plot_g_h_results["plot_g_h_results()"]
    end
    
    book_plots --> plot_hypothesis
    book_plots --> plot_estimate
    book_plots --> plot_gh_results
    book_plots --> plot_g_h_results
```

Sources: [kf_book/gh_internal.py:27-225]()

### Multivariate Kalman Filter Visualizations

The `mkf_internal.py` module contains functions for visualizing multivariate concepts, covariance ellipses, and multi-dimensional state spaces.

```mermaid
flowchart LR
    subgraph "mkf_internal.py"
        direction TB
        plot_track_ellipses["plot_track_ellipses()"]
        plot_gaussian_multiply["plot_gaussian_multiply()"]
        show_position["show_position_chart()\nshow_position_prediction_chart()"]
        plot_3d["plot_3d_covariance()\nplot_3d_sampled_covariance()"]
        plot_covariance["plot_covariance()\nplot_3_covariances()"]
    end
    
    book_plots --> plot_track_ellipses
    book_plots --> plot_gaussian_multiply
    book_plots --> show_position
    book_plots --> plot_3d
    book_plots --> plot_covariance
```

Sources: [kf_book/mkf_internal.py:65-470]()

## Visualization Styling System

The visualization system uses a consistent visual style based on a custom Matplotlib style configuration.

```mermaid
flowchart TD
    subgraph "Styling Components"
        style_json["538.json"]
        set_style["book_format.set_style()"]
        mpl_params["matplotlib.rcParams"]
    end
    
    subgraph "Plot Functions"
        book_plots
    end
    
    style_json --> set_style
    set_style --> mpl_params
    mpl_params --> book_plots
```

The style settings include:
- Grid line styles and colors
- Line widths and face colors
- Tick sizes and formatting
- Font sizes and plot colors
- Figure margins and spacing

Sources: [book_format.py:143-183](), [kf_book/538.json:1-31]()

## Usage Patterns

### Basic Plotting Workflow

The typical workflow for creating visualizations in the book follows this pattern:

```mermaid
sequenceDiagram
    participant NB as "Jupyter Notebook"
    participant BF as "book_format"
    participant BP as "book_plots"
    participant MP as "matplotlib.pyplot"
    
    NB->>BF: set_style()
    BF->>MP: Set visual style
    NB->>BP: set_figsize()
    
    NB->>NB: Run simulation/filter
    NB->>BP: plot_measurements(measurements)
    BP->>MP: Create measurement plot
    NB->>BP: plot_filter(filter_results)
    BP->>MP: Create filter plot
    NB->>BP: plot_track(true_path)
    BP->>MP: Create truth plot
    
    NB->>BP: show_legend()
    BP->>MP: Add legend
    NB->>BP: set_labels(title, xlabel, ylabel)
    BP->>MP: Add labels
    
    NB->>MP: show()
    MP->>NB: Display plot in notebook
```

Sources: [00-Preface.ipynb:25-42](), [kf_book/book_plots.py:335-408]()

### Specialized Filter Visualization

For specific filter types, the book uses dedicated visualization modules that build on the core functionality:

```mermaid
flowchart TD
    subgraph "Book Notebook"
        simulation["Run Simulation"]
        filter["Apply Filter"]
        comparison["Compare Results"]
    end
    
    subgraph "Filter-Specific Module"
        special_plot["Filter-Specific Plot Functions"]
    end
    
    subgraph "Core Visualization"
        book_plots
    end
    
    simulation --> filter
    filter --> comparison
    comparison --> special_plot
    special_plot --> book_plots
    book_plots --> matplotlib
```

Sources: [kf_book/gh_internal.py:175-204](), [kf_book/mkf_internal.py:420-470]()

## Integration with Educational Content

The visualization tools are tightly integrated with the educational content of the book, providing a consistent way to illustrate filter concepts and demonstrate filter behavior.

### Interactive Widgets Support

The system includes support for IPython widgets to create interactive visualizations:

```python
FloatSlider(value, **kwargs)  # Creates a slider with continuous_update=False
IntSlider(value, **kwargs)    # Creates an integer slider with continuous_update=False
```

Sources: [kf_book/book_plots.py:319-332]()

### Consistent Visual Language

The visualization tools establish a consistent visual language throughout the book:
- Measurements are typically displayed as hollow circles
- Filter estimates appear as solid lines
- Ground truth is shown as dotted lines
- Uncertainty is represented with shaded regions or error bars

Sources: [kf_book/book_plots.py:335-408]()

## Conclusion

The Visualization Tools system provides a rich set of functions for creating informative and educational visualizations of Kalman and Bayesian filtering concepts. By standardizing the visual style and offering specialized plotting functions, it enables consistent and clear illustrations throughout the book, helping readers better understand complex filtering concepts through visual representations.

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animations/02_no_info.gif](animations/02_no_info.gif)
- [animations/02_simulate.gif](animations/02_simulate.gif)
- [animations/04_gaussian_animate.gif](animations/04_gaussian_animate.gif)
- [animations/05_dog_track.gif](animations/05_dog_track.gif)
- [animations/05_volt_animate.gif](animations/05_volt_animate.gif)
- [animations/Gaussians_Animations.ipynb](animations/Gaussians_Animations.ipynb)
- [animations/Kalman_Filters_Animations.ipynb](animations/Kalman_Filters_Animations.ipynb)
- [animations/discrete_bayes_animations.ipynb](animations/discrete_bayes_animations.ipynb)
- [animations/particle_animate.ipynb](animations/particle_animate.ipynb)
- [animations/particle_filter_anim.gif](animations/particle_filter_anim.gif)

</details>



The animation system provides utilities for creating animated visualizations that demonstrate filtering algorithms in action. These animations help make abstract concepts more concrete by visualizing how algorithms like Kalman filters, particle filters, and Bayesian filters process data incrementally. This page explains how animations are generated and how to create new ones.

## Overview

The animation system leverages Python's matplotlib animation capabilities combined with custom utilities to create GIF animations. These animations are integrated into the Jupyter notebooks to illustrate key concepts in a dynamic way that static images cannot achieve.

Sources:
[animations/discrete_bayes_animations.ipynb:1-46]()
[animations/particle_animate.ipynb:1-43]()

## Architecture

```mermaid
flowchart TD
    subgraph "Animation Creation Process"
        A["Matplotlib Figure"] --> B["Update Function"]
        B --> C["Animate Function"]
        C --> D["GIF File"]
    end
    
    subgraph "System Components"
        E["gif_animate Module"] --> C
        F["Domain-Specific Classes"]
        G["Visualization Functions"]
        G --> B
        F --> B
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
```

The animation system follows a three-step process:
1. Create a Matplotlib figure
2. Define an update function that changes the figure for each frame
3. Use the custom `animate` function to convert the sequence of frames into a GIF file

Sources:
[animations/discrete_bayes_animations.ipynb:162-177]()
[animations/particle_animate.ipynb:127-133]()

## Key Components

### gif_animate Module

The core of the animation system is the `gif_animate` module, which contains the `animate` function. This function accepts:

- A filename for the output GIF
- An animation update function
- A figure object (optional)
- Number of frames
- Frame interval (in milliseconds)

```python
animate('filename.gif', update_function, fig=fig, frames=75, interval=75)
```

Sources:
[animations/discrete_bayes_animations.ipynb:177]()

### Animation Update Functions

Update functions are responsible for modifying the figure for each frame of the animation. These functions generally:

1. Clear the current plot or update it
2. Draw the new state of the system
3. Update any text, titles, or annotations
4. Return any artists that have been modified

Here's an example of an update function from the discrete Bayes animations:

```mermaid
flowchart LR
    A["Update Function"] --> B["Clear Plot"]
    B --> C["Draw New State"]
    C --> D["Update Title"]
    D --> E["Update Data"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources:
[animations/discrete_bayes_animations.ipynb:166-172]()
[animations/discrete_bayes_animations.ipynb:206-222]()

## Animation Types

The repository includes several types of animations that visualize different concepts:

### 1. Discrete Bayes Filter Animations

These animations visualize probability distributions evolving through prediction and update steps in Bayesian filtering.

```mermaid
flowchart LR
    A["Initial Probability Distribution"] --> B["Prediction Step"]
    B --> C["Updated Distribution"]
    C --> D["Measurement Update"]
    D --> E["Final Distribution"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources:
[animations/discrete_bayes_animations.ipynb:67-96]()
[animations/discrete_bayes_animations.ipynb:163-177]()
[animations/discrete_bayes_animations.ipynb:206-226]()

### 2. Particle Filter Animations

These visualize particle filters in action, showing particles moving and being resampled based on measurements.

The `ParticleFilter` class implements core functionality:
- Particle initialization
- Prediction (movement)
- Weighting (based on measurements)
- Resampling
- State estimation

Sources:
[animations/particle_animate.ipynb:50-124]()
[animations/particle_animate.ipynb:127-133]()

### 3. Gaussian Distribution Animations

These animations visualize properties of Gaussian distributions, including mean, variance, and their evolution in filtering algorithms.

Sources:
[animations/Gaussians_Animations.ipynb:1-43]()
[animations/04_gaussian_animate.gif]()

## Animation Components and Code Organization

```mermaid
classDiagram
    class gif_animate {
        +animate(filename, update_func, fig, frames, interval)
    }
    
    class ParticleFilter {
        -particles
        -weights
        +predict(u, std)
        +weight(z, var)
        +resample()
        +estimate()
    }
    
    class BayesFilters {
        +predict(pos, move, p_correct, p_under, p_over)
        +update(pos, measure, p_hit, p_miss)
        +normalize(p)
    }
    
    gif_animate --> ParticleFilter: Uses for animation
    gif_animate --> BayesFilters: Uses for animation
```

Sources:
[animations/discrete_bayes_animations.ipynb:67-99]()
[animations/particle_animate.ipynb:50-124]()

## Creating New Animations

To create a new animation:

1. **Set up the figure**: Create a matplotlib figure to serve as the canvas for your animation
2. **Define an update function**: Create a function that updates the figure for each frame
3. **Generate the GIF**: Use the `animate` function to generate the GIF file

Here's a basic template:

```python
import matplotlib.pyplot as plt
from kf_book.gif_animate import animate

# Create a figure
fig = plt.figure(figsize=(width, height))

# Define update function
def update_function(frame_number):
    plt.cla()  # Clear axis
    # Draw your frame here
    plt.title(f'Frame {frame_number}')

# Generate the GIF
animate('output.gif', update_function, fig=fig, frames=50, interval=100)
```

Sources:
[animations/discrete_bayes_animations.ipynb:162-177]()
[animations/discrete_bayes_animations.ipynb:206-225]()

## Example Animations in the Codebase

| Animation Name | Description | Source File |
|----------------|-------------|-------------|
| 02_no_info.gif | Shows Bayes filter prediction without new information | discrete_bayes_animations.ipynb |
| 02_simulate.gif | Simulates Bayes filter with predictions and updates | discrete_bayes_animations.ipynb |
| particle_filter_anim.gif | Visualizes particle filter operation | particle_animate.ipynb |
| 04_gaussian_animate.gif | Visualizes Gaussian distribution properties | Gaussians_Animations.ipynb |
| 05_dog_track.gif | Demonstrates tracking example with Kalman filter | Not shown in snippets |

Sources:
[animations/discrete_bayes_animations.ipynb:184-185]()
[animations/discrete_bayes_animations.ipynb:232-233]()
[animations/particle_filter_anim.gif]()
[animations/04_gaussian_animate.gif]()
[animations/05_dog_track.gif]()

## Integration with Book Content

The animations are an integral part of the educational content, helping to illustrate concepts that are difficult to convey with text and static images alone. They are typically embedded directly in the Jupyter notebooks that form the basis of the book chapters.

```mermaid
flowchart TD
    A["Book Chapter (Jupyter Notebook)"] --> B["Animation Creation Code"]
    B --> C["Generated GIF"]
    C --> D["Embedded in Notebook"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

The animation system is part of the supporting infrastructure that enhances the learning experience by providing visual, dynamic representations of the filtering algorithms described in the book.

Sources:
[animations/discrete_bayes_animations.ipynb:184-185]()
[animations/discrete_bayes_animations.ipynb:232-233]()

---

# Page: Book Building System

# Book Building System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf/book.tplx](pdf/book.tplx)
- [pdf/build_book](pdf/build_book)
- [pdf/build_book.bat](pdf/build_book.bat)
- [pdf/build_book_html.sh](pdf/build_book_html.sh)
- [pdf/clean_book](pdf/clean_book)
- [pdf/clean_book.bat](pdf/clean_book.bat)
- [pdf/html_book](pdf/html_book)
- [pdf/merge_book.py](pdf/merge_book.py)
- [pdf/rm_notebook.py](pdf/rm_notebook.py)
- [pdf/run_notebooks.bat](pdf/run_notebooks.bat)
- [pdf/short_build_book](pdf/short_build_book)
- [pdf/short_merge_book.py](pdf/short_merge_book.py)
- [pdf/to_pdf.py](pdf/to_pdf.py)
- [pdf/update_pdf.sh](pdf/update_pdf.sh)

</details>



## Purpose and Scope

The Book Building System is responsible for converting the Jupyter notebooks that make up the Kalman and Bayesian Filters in Python educational content into publishable formats, primarily PDF and HTML. This system enables readers to consume the content in their preferred format while maintaining the integrity of the educational material across different output formats.

For information about how the PDF is specifically generated, see [PDF Generation](#5.1). For details on HTML generation and deployment, see [HTML and Deployment](#5.2).

## System Overview

The Book Building System takes individual Jupyter notebooks containing the educational content, processes them to ensure compatibility with the output formats, merges them into a single document, and then converts this merged document into the desired output formats (PDF and HTML).

```mermaid
flowchart TD
    subgraph "Input"
        A["Jupyter Notebooks"]
    end
    
    subgraph "Processing"
        B["Run Notebooks"]
        C["Clean Notebooks"]
        D["Merge Notebooks"]
        E["Convert to Target Format"]
    end
    
    subgraph "Output"
        F["PDF Book"]
        G["HTML Book"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
```

Sources: [pdf/merge_book.py](), [pdf/build_book](), [pdf/html_book]()

## Build Pipeline Architecture

The Book Building System consists of several interconnected components that work together to transform the source notebooks into the final book formats.

```mermaid
flowchart TD
    A["Source Notebooks (.ipynb)"] --> B["Temporary Directory"]
    B --> C["run_notebooks.bat/sh"]
    C --> D["rm_notebook.py"]
    D --> E["Executed Notebooks"]
    E --> F["merge_book.py"]
    F --> G["book.ipynb"]
    
    G --> H1["PDF Conversion"]
    G --> H2["HTML Conversion"]
    
    H1 --> I1["nbconvert with book.tplx"]
    I1 --> J1["book.tex"]
    J1 --> K1["to_pdf.py"]
    K1 --> L1["book.pdf"]
    L1 --> M1["Renamed Final PDF"]
    
    H2 --> I2["nbconvert to HTML"]
    I2 --> J2["Final HTML"]
    
    M1 --> N["update_pdf.sh"]
    N --> O["GitHub Pages Deployment"]
    J2 --> O
```

Sources: [pdf/build_book.bat](), [pdf/run_notebooks.bat](), [pdf/merge_book.py](), [pdf/to_pdf.py](), [pdf/update_pdf.sh]()

## Key Components

### Notebook Preparation and Execution

Before merging and converting notebooks, they need to be prepared by removing problematic code that could interfere with the build process.

```mermaid
flowchart LR
    A["Source Notebooks"] --> B["Copy to tmp directory"]
    B --> C["Modify Notebooks"]
    C --> D["Execute Notebooks"]
    
    subgraph "Modifications in rm_notebook.py"
        E["Comment out %matplotlib notebook"]
        F["Comment out additional %matplotlib inline"]
        G["Comment out time.sleep calls"]
        H["Comment out canvas.draw calls"]
    end
    
    C -.-> E & F & G & H
```

Sources: [pdf/run_notebooks.bat](), [pdf/rm_notebook.py:12-27]()

The `rm_notebook.py` script makes the following modifications to each notebook:
- Keeps the first `%matplotlib inline` but comments out subsequent ones
- Comments out all `%matplotlib notebook` commands
- Comments out all `time.sleep()` calls
- Comments out all canvas drawing commands (`fig.canvas.draw`, `plt.gcf().canvas.draw`)

These modifications prevent issues during the notebook execution and PDF generation processes.

### Notebook Merging Process

The notebook merging process combines all individual chapter notebooks into a single notebook file according to the book's structure.

```mermaid
flowchart TD
    A["merge_notebooks function"] --> B["Process each input notebook"]
    B --> C{"Is this an Appendix?"}
    C -->|Yes| D["remove_links_add_appendix"]
    C -->|No| E["remove_links"]
    D & E --> F["Merge cells into master notebook"]
    F --> G["Write combined notebook"]
    G --> H["Clean merged notebook"]
    
    subgraph "Post-Processing"
        I["Remove IPython display objects"]
    end
    
    H --> I
```

Sources: [pdf/merge_book.py:21-39](), [pdf/merge_book.py:42-64]()

The `merge_book.py` script:
1. Takes a list of notebook files in the order they should appear in the book
2. Removes table of contents links from each notebook
3. Adds special LaTeX appendix marker when processing appendix notebooks
4. Merges all notebook cells into a single notebook
5. Performs post-processing to clean up display objects

### PDF Generation

The PDF generation process converts the merged notebook into LaTeX and then to PDF.

| Step | Tool | Purpose |
|------|------|---------|
| 1. Convert to LaTeX | nbconvert with book.tplx template | Transforms Jupyter notebook to LaTeX with book formatting |
| 2. Post-process LaTeX | to_pdf.py | Makes specific adjustments to the LaTeX file |
| 3. Generate PDF | PDFExporter | Runs the LaTeX engine to produce the final PDF |
| 4. Rename and move | build_book script | Positions the final PDF in the repository root |

Sources: [pdf/build_book:6-10](), [pdf/to_pdf.py](), [pdf/book.tplx]()

The `book.tplx` template file is crucial for the PDF output, as it:
- Sets the document class to "book"
- Defines the title and author
- Configures chapter numbering
- Sets up the table of contents structure
- Defines how markdown cells are converted to LaTeX

### HTML Generation

The HTML generation process is more straightforward than PDF generation.

```mermaid
flowchart LR
    A["Merged Notebook"] --> B["nbconvert to HTML"]
    B --> C["HTML Output"]
    C --> D["Move to Repository Root"]
```

Sources: [pdf/html_book]()

## Build Scripts

The repository contains several build scripts for different purposes:

| Script | Platform | Purpose |
|--------|----------|---------|
| build_book | Linux/macOS | Main script to build full PDF book |
| build_book.bat | Windows | Windows version of the main build script |
| html_book | Linux/macOS | Builds HTML version of the book |
| short_build_book | Linux/macOS | Builds shortened version of the book |
| clean_book | Linux/macOS | Removes temporary build files |
| clean_book.bat | Windows | Windows version of clean script |
| update_pdf.sh | Linux/macOS | Updates the PDF on the gh-pages branch |

Sources: [pdf/build_book](), [pdf/build_book.bat](), [pdf/html_book](), [pdf/short_build_book](), [pdf/clean_book](), [pdf/clean_book.bat](), [pdf/update_pdf.sh]()

## Deployment Process

The final step in the Book Building System is deploying the generated files. The PDF is committed to both the master branch and the gh-pages branch for web access.

```mermaid
flowchart TD
    A["Generated PDF"] --> B["update_pdf.sh"]
    B --> C["Checkout gh-pages branch"]
    C --> D["Pull latest changes"]
    D --> E["Copy PDF from master"]
    E --> F["Copy README from master"]
    F --> G["Commit changes"]
    G --> H["Push to GitHub"]
    H --> I["Return to master branch"]
```

Sources: [pdf/update_pdf.sh:1-12]()

The `update_pdf.sh` script ensures that the latest version of the PDF is always available on the project's GitHub Pages site without requiring manual synchronization between branches.

## Book Structure

The structure of the book is defined in the `merge_book.py` file, which specifies the order of the notebooks to be merged:

1. Preface
2. g-h filter
3. Discrete Bayes
4. Gaussians
5. One-Dimensional Kalman Filters
6. Multivariate Gaussians
7. Multivariate Kalman Filters
8. Kalman Filter Math
9. Designing Kalman Filters
10. Nonlinear Filtering
11. Unscented Kalman Filter
12. Extended Kalman Filters
13. Particle Filters
14. Smoothing
15. Adaptive Filtering
16. Appendix A - Installation
17. Appendix B - Symbols and Notations
18. Appendix D - HInfinity Filters
19. Appendix E - Ensemble Kalman Filters

Sources: [pdf/merge_book.py:45-64]()

This structure represents the logical progression of topics in the book, starting with basic concepts and building up to more advanced filtering techniques.

---

# Page: PDF Generation

# PDF Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pdf/6x9build_book.bat](pdf/6x9build_book.bat)
- [pdf/book.tplx](pdf/book.tplx)
- [pdf/build_book](pdf/build_book)
- [pdf/build_book.bat](pdf/build_book.bat)
- [pdf/clean_book.bat](pdf/clean_book.bat)
- [pdf/merge_book.py](pdf/merge_book.py)
- [pdf/rm_notebook.py](pdf/rm_notebook.py)
- [pdf/run_notebooks.bat](pdf/run_notebooks.bat)
- [pdf/to_pdf.py](pdf/to_pdf.py)

</details>



## Purpose and Scope

The PDF Generation system converts the Jupyter notebooks containing Kalman and Bayesian filters educational content into a formatted PDF document. This system handles preprocessing notebooks, merging them into a single document, converting to LaTeX, and finally generating a properly formatted PDF with a table of contents and chapter structure.

For information about HTML generation and web deployment, see [HTML and Deployment](#5.2).

## System Overview

The PDF generation pipeline transforms multiple Jupyter notebooks into a single cohesive book in PDF format through a series of automated steps.

```mermaid
flowchart TD
    A["Individual Jupyter Notebooks"] --> B["run_notebooks.bat"]
    B --> C["Executed Notebooks in tmp/"]
    C --> D["merge_book.py"]
    D --> E["Single Merged book.ipynb"]
    E --> F["nbconvert with book.tplx template"]
    F --> G["LaTeX file (book.tex)"]
    G --> H["to_pdf.py"]
    H --> I["Final PDF: Kalman_and_Bayesian_Filters_in_Python.pdf"]
    
    J["rm_notebook.py"] --> B
    K["book.tplx"] --> F
```

Sources:
- [pdf/build_book.bat]()
- [pdf/build_book]()
- [pdf/merge_book.py]()
- [pdf/run_notebooks.bat]()

## Components and Workflow

### Preprocessing Notebooks

The preprocessing phase prepares notebooks for PDF conversion by removing elements that would cause issues during the conversion process.

```mermaid
flowchart LR
    A["Original Notebooks"] --> B["Copy to tmp/"]
    B --> C["rm_notebook.py processing"]
    C --> D["Modified Notebooks"]
    D --> E["Execute with nbconvert"]
    E --> F["Ready for Merging"]
    
    subgraph "Commands Modified by rm_notebook.py"
        G["%matplotlib notebook → commented out"]
        H["time.sleep calls → commented out"]
        I["canvas.draw calls → commented out"]
        J["Additional %matplotlib inline → commented out"]
    end
    
    C --> G & H & I & J
```

The `run_notebooks.bat` script:
1. Creates a temporary directory (`tmp`)
2. Copies all notebooks and Python files to this directory
3. Runs `rm_notebook.py` on each notebook to comment out problematic commands
4. Executes all notebooks to ensure outputs are properly generated

The `rm_notebook.py` script specifically targets and comments out:
- Additional `%matplotlib inline` commands (keeps only the first one)
- All `%matplotlib notebook` commands
- `time.sleep()` calls that would delay execution
- Canvas draw commands that require interactive environments

Sources:
- [pdf/run_notebooks.bat]()
- [pdf/rm_notebook.py]()

### Merging Notebooks

After preprocessing, individual notebooks are merged into a single notebook file using the `merge_book.py` script.

| Source Notebook | Target Chapter |
|-----------------|---------------|
| 00-Preface.ipynb | Preface |
| 01-g-h-filter.ipynb | Chapter 1 |
| 02-Discrete-Bayes.ipynb | Chapter 2 |
| ... | ... |
| Appendix-*.ipynb | Appendices |

The `merge_book.py` script:
1. Reads each notebook in the specified order (defined on lines 45-64)
2. Removes hyperlinks from regular chapters using `remove_links()`
3. Applies special formatting to appendix chapters using `remove_links_add_appendix()`
4. Merges all cells into a single notebook structure
5. Writes the merged notebook to `book.ipynb`
6. Cleans up display objects that don't translate well to PDF

Sources:
- [pdf/merge_book.py:21-39]()
- [pdf/merge_book.py:42-64]()

### LaTeX Conversion and PDF Generation

The merged notebook is converted to LaTeX and then to PDF using custom templates and processing scripts.

```mermaid
flowchart TD
    A["book.ipynb"] --> B["nbconvert with book.tplx template"]
    B --> C["book.tex"]
    C --> D["to_pdf.py processing"]
    D --> E["PDFExporter"]
    E --> F["Kalman_and_Bayesian_Filters_in_Python.pdf"]
    
    G["book.tplx Template"] --> B
```

The `book.tplx` template defines the LaTeX structure:
- Sets document class to 'book' (line 14)
- Defines title and author (lines 24-25)
- Includes table of contents (line 30)
- Configures chapter formatting
- Defines markdown and code cell rendering (lines 33-35)

After conversion to LaTeX, the `to_pdf.py` script:
1. Opens the generated LaTeX file
2. Makes additional adjustments (e.g., changing `\chapter{Preface}` to `\chapter*{Preface}` for unnumbered preface)
3. Uses `PDFExporter` to compile the LaTeX into a PDF

The build scripts (`build_book.bat` for Windows and `build_book` for Unix) orchestrate this entire process and move the final PDF to the project root directory.

Sources:
- [pdf/to_pdf.py]()
- [pdf/book.tplx]()
- [pdf/build_book]()
- [pdf/build_book.bat]()

### Special Formats

The system also supports generating a 6x9 format PDF suitable for print publication:

```mermaid
flowchart LR
    A["book.ipynb"] --> B["nbconvert with book6x9.tplx template"]
    B --> C["book.tex"]
    C --> D["to_pdf.py"]
    D --> E["book6x9.pdf"]
```

The `6x9build_book.bat` script handles this alternative format generation using a special template optimized for 6x9 inch paper size.

Sources:
- [pdf/6x9build_book.bat]()

## Cleanup and Maintenance

After PDF generation, temporary files and build artifacts can be removed using the `clean_book.bat` script, which:
- Deletes intermediate LaTeX files (`.tex`, `.toc`, `.aux`, `.log`, `.out`)
- Removes the merged notebook (`book.ipynb`)
- Deletes generated folders (`book_files`, `chapter_files`, `tmp`)

This helps maintain a clean repository and prevents git from tracking unnecessary files, as evidenced by the extensive exclusions in `.gitignore`.

Sources:
- [pdf/clean_book.bat]()
- [.gitignore:5-16]()

## Common Issues

Several challenges can occur during PDF generation:

1. **LaTeX Compilation Errors**: The current build script comments indicate that automatic PDF generation might not work properly on some systems. The workaround mentioned in `build_book.bat` (lines 10-14) suggests manually running:
   ```
   jupyter nbconvert --to pdf --template book book.ipynb
   ```
   followed by running lualatex conversion twice in a LaTeX editor.

2. **Interactive Elements**: Jupyter interactive elements must be disabled for PDF generation, which is the purpose of the preprocessing stage.

3. **Math Rendering**: Complex mathematical notation in the notebooks must be properly formatted for LaTeX compatibility.

Sources:
- [pdf/build_book.bat:10-14]()

## Integration with Book Building System

The PDF generation is a critical component of the overall book building system:

```mermaid
flowchart TD
    subgraph "Book Building System"
        A["Jupyter Notebooks"] --> B["PDF Generation"]
        A --> C["HTML Generation"]
        
        B --> D["Kalman_and_Bayesian_Filters_in_Python.pdf"]
        C --> E["GitHub Pages Website"]
    end
    
    subgraph "PDF Generation Pipeline"
        F["run_notebooks.bat"] --> G["merge_book.py"]
        G --> H["nbconvert + book.tplx"]
        H --> I["to_pdf.py"]
    end
    
    B --- F
```

The generated PDF file is moved to the repository root for distribution and is also added to `.gitignore` to prevent it from being tracked by version control, allowing users to download the most current version from GitHub releases or the project website.

Sources:
- [pdf/build_book:9-10]()
- [.gitignore:14]()

---

# Page: HTML and Deployment

# HTML and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf/build_book_html.sh](pdf/build_book_html.sh)
- [pdf/clean_book](pdf/clean_book)
- [pdf/html_book](pdf/html_book)
- [pdf/short_build_book](pdf/short_build_book)
- [pdf/short_merge_book.py](pdf/short_merge_book.py)
- [pdf/update_pdf.sh](pdf/update_pdf.sh)

</details>



This document describes the HTML generation and deployment processes for the Kalman and Bayesian Filters in Python book. It covers how Jupyter notebooks are converted to HTML format and deployed to GitHub Pages for public access, enabling readers to engage with the educational content online without setting up a Python environment.

For information about the PDF generation process, see the [PDF Generation](#5.1) page.

## HTML Generation Process Overview

The HTML generation process transforms the individual Jupyter notebooks that comprise the book into HTML format for web-based viewing. Two primary approaches are implemented in the codebase:

1. **Merged Book Approach**: All notebooks are combined into a single file before conversion
2. **Individual Notebook Approach**: Each notebook is converted separately

### Merged Book Workflow

This diagram illustrates the primary workflow for generating a single HTML document from all notebooks:

```mermaid
flowchart TD
    A["Individual Jupyter Notebooks"] --> B["merge_book.py Script"]
    B --> C["Kalman_and_Bayesian_Filters_in_Python.ipynb"]
    C --> D["nbconvert Command"]
    D --> E["Kalman_and_Bayesian_Filters_in_Python.html"]
    E --> F["mv Command to Parent Directory"]
```

Sources: [pdf/html_book:1-11]()

### Individual Notebook Conversion

For situations where separate HTML files are preferred:

```mermaid
flowchart TD
    A1["table_of_contents.ipynb"] --> B["ipython nbconvert Command"]
    A2["Preface.ipynb"] --> B
    A3["01_gh_filter/g-h_filter.ipynb"] --> B
    B --> C["Individual HTML Files"]
```

Sources: [pdf/build_book_html.sh:1-14]()

## Notebook Merging Process

Before HTML conversion in the merged approach, the individual notebooks are combined into a single file. This creates a cohesive document with consistent styling and navigation.

### Merging Workflow

```mermaid
flowchart TD
    A["Input Notebooks"] --> B["merge_notebooks() Function"]
    B --> C["Process Each Notebook"]
    C --> D["remove_formatting() Function"]
    C --> E["remove_links() Function"]
    C --> F["remove_links_add_appendix() For Appendices"]
    D & E & F --> G["Concatenate Notebook Cells"]
    G --> H["Output Combined Notebook"]
```

The merging process handles several specialized tasks:

1. **Formatting Cell Removal**: Eliminates cells used for book formatting to prevent duplication
2. **Navigation Link Removal**: Removes table of contents links that would be redundant
3. **Appendix Handling**: Inserts special markers when processing appendix notebooks

While we don't have direct access to the main `merge_book.py` in the provided files, the similar `short_merge_book.py` demonstrates the approach:

```python
def remove_formatting(nb):
    c = nb['cells']
    for i in range (len(c)):
        if 'source' in c[i].keys():
            if c[i]['source'][0:16] == '#format the book':
                del c[i]
                return
```

For appendices, special handling inserts LaTeX markers:

```python
def remove_links_add_appendix(nb):
    c = nb['cells']
    for i in range (len(c)):
        if 'source' in c[i].keys():
            if c[i]['source'][0:19] == '[Table of Contents]':
                c[i]['source'] = '\\appendix'
                return
```

Sources: [pdf/short_merge_book.py:1-61]()

## HTML Conversion

After notebook merging (or for individual notebooks), the conversion to HTML is performed using Jupyter's `nbconvert` utility.

### Conversion Process

```mermaid
flowchart TD
    A["Input .ipynb File"] --> B["ipython nbconvert Command"]
    B --> C["HTML Output File"]
    C --> D["Supporting _files Directory"]
    
    E["Notebook Content"] -.-> B
    F["Conversion Parameters"] -.-> B
```

For the merged notebook, the conversion is straightforward:

```bash
ipython nbconvert Kalman_and_Bayesian_Filters_in_Python.ipynb
mv -f Kalman_and_Bayesian_Filters_in_Python.html ..
```

For individual notebooks, the `--to=html` parameter is explicitly specified:

```bash
ipython nbconvert --to=html table_of_contents.ipynb
ipython nbconvert --to=html Preface.ipynb
ipython nbconvert --to=html 01_gh_filter/g-h_filter.ipynb
```

The `nbconvert` tool handles:
- Converting notebook cells to HTML
- Preserving code execution outputs
- Converting Markdown to HTML
- Processing LaTeX math expressions
- Managing supporting files (images, CSS)

Sources: [pdf/html_book:7-9](), [pdf/build_book_html.sh:6-9]()

## Deployment Process

The HTML files are deployed to GitHub Pages to make them publicly accessible. This requires moving files to a special `gh-pages` branch that GitHub uses for web hosting.

### GitHub Pages Deployment Workflow

```mermaid
flowchart TD
    A["Generated HTML and PDF Files"] --> B["update_pdf.sh Script"]
    B --> C["git checkout gh-pages"]
    C --> D["git pull"]
    D --> E["git checkout master <files>"]
    E --> F["git add <files>"]
    F --> G["git commit -m 'updating PDF'"]
    G --> H["git push"]
    H --> I["GitHub Pages Website Update"]
```

While the provided `update_pdf.sh` script focuses on updating the PDF file, it demonstrates the overall deployment workflow:

1. Switch to the `gh-pages` branch
2. Pull the latest changes
3. Checkout specific files from the master branch
4. Stage and commit the changes
5. Push to GitHub, triggering a website update
6. Return to the master branch

This process ensures that the latest HTML and PDF versions are available on the public website.

Sources: [pdf/update_pdf.sh:1-12]()

## Cleaning Process

The build system includes utilities to clean up temporary files generated during the HTML and PDF creation processes:

```mermaid
flowchart LR
    A["clean_book Script"] --> B["Remove Temporary Files"]
    B --> C1["Remove .tex Files"]
    B --> C2["Remove .toc Files"]
    B --> C3["Remove .aux/.log Files"]
    B --> C4["Remove Generated .ipynb"]
    B --> C5["Remove Image Directories"]
```

The `clean_book` script removes various temporary files:

```bash
rm --f *.tex
rm --f *.toc
rm --f *.aux
rm --f *.log
rm --f *.out
rm --f ./*_files/*.png
rm --f Kalman_and_Bayesian_Filters_in_Python.ipynb
# ...additional cleanup commands
```

Sources: [pdf/clean_book:1-22]()

## Integration with Overall Build System

The HTML generation and deployment are part of the larger book building system, which also includes PDF generation and other processes.

### Book Building Pipeline

```mermaid
flowchart TD
    A["Jupyter Notebooks"] --> B["Book Building System"]
    
    B --> C["HTML Generation"]
    C --> D["html_book Script"]
    D --> E["merge_book.py"]
    E --> F["nbconvert to HTML"]
    F --> G["HTML Files"]
    
    B --> H["PDF Generation"]
    H --> I["Similar Merging Process"]
    I --> J["nbconvert to LaTeX/PDF"]
    J --> K["PDF Files"]
    
    G & K --> L["Deployment Process"]
    L --> M["update_pdf.sh Script"]
    M --> N["GitHub Pages Website"]
    
    O["clean_book Script"] -.-> B
```

This diagram illustrates how the HTML generation fits into the broader book building system:

1. Both HTML and PDF processes start with the same Jupyter notebooks
2. They share similar merging mechanisms but with different output formats
3. Both outputs are deployed through the GitHub Pages system
4. Common cleaning utilities support both processes

The HTML generation provides web accessibility while the PDF version offers a downloadable format for offline use.

Sources: [pdf/html_book:1-11](), [pdf/update_pdf.sh:1-12](), [pdf/clean_book:1-22]()

## Short Book Generation

For testing or specialized purposes, the repository also includes tools to generate a shortened version of the book:

```mermaid
flowchart TD
    A["Selected Notebooks"] --> B["short_merge_book.py"]
    B --> C["short.ipynb"]
    C --> D["nbconvert to PDF"]
    D --> E["short.pdf"]
```

The `short_merge_book.py` script merges a subset of notebooks:

```python
merge_notebooks(
    ['../00_Preface.ipynb',
     '../01_g-h_filter.ipynb',
     '../Appendix_A_Installation.ipynb'])
```

This allows for quick testing of the build system or creating condensed versions of the content.

Sources: [pdf/short_merge_book.py:55-60](), [pdf/short_build_book:1-12]()

## Summary

The HTML generation and deployment system transforms Jupyter notebooks into web-accessible content through these key steps:

1. **Merging**: Combining individual notebooks into a cohesive document
2. **Conversion**: Transforming notebook content to HTML format
3. **Deployment**: Publishing to GitHub Pages
4. **Cleaning**: Removing temporary files

This system works alongside the PDF generation to provide multiple access methods to the educational content, supporting different reader preferences and use cases.