<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Prologue/Prologue.ipynb](Prologue/Prologue.ipynb)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides comprehensive instructions for setting up and using the "Probabilistic Programming and Bayesian Methods for Hackers" repository. It covers installation requirements, environment configuration, and different methods to access the book content. For specific information about the implementation frameworks used in the book, see [Implementation Frameworks](#3).

Sources: [README.md:119-153]()

## Prerequisites

Before getting started with the repository, ensure you have the following components installed on your system:

| Requirement | Description | Required/Optional |
|-------------|-------------|-------------------|
| Python | Programming language used throughout the book | Required |
| Jupyter | Needed to view and interact with .ipynb notebook files | Required |
| NumPy | Library for numerical computing | Required |
| SciPy | Library for scientific computing | Required |
| Matplotlib | Library for data visualization | Required |
| PyMC variants | Probabilistic programming library (PyMC2, PyMC3, or current PyMC) | Required |
| TensorFlow Probability | For TFP implementations | Optional |

Sources: [README.md:13-15](), [README.md:139-152]()

## Installation Options

### Book Access Methods

```mermaid
flowchart TD
    subgraph "AccessMethods"
        Clone["1. Clone Repository (Recommended)"] --> JupyterLocal["Run Jupyter Locally"]
        NBViewer["2. nbviewer.jupyter.org"] --> ReadOnly["Read-Only Access"]
        PDFOption["3. PDF Generation"] --> StaticDocs["Static Documentation"]
    end
    
    subgraph "Interaction"
        JupyterLocal --> CodeExecution["Execute Code"]
        JupyterLocal --> Experimentation["Modify Examples"]
        ReadOnly --> NoExecution["No Code Execution"]
        StaticDocs --> NoDynamicContent["No Interactive Elements"]
    end
    
    subgraph "Prerequisites"
        PythonReq["Python"]
        JupyterReq["Jupyter"]
        PyMCReq["PyMC"]
        NumPyReq["NumPy"]
        MatplotlibReq["Matplotlib"]
        SciPyReq["SciPy"]
    end
    
    PythonReq --> Clone
    JupyterReq --> Clone
    PyMCReq --> Clone
    NumPyReq --> Clone
    MatplotlibReq --> Clone
    SciPyReq --> Clone
```

Sources: [README.md:122-133]()

## Installation Instructions

Follow these steps to set up your environment for running the book's notebooks locally:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers.git
   cd Probabilistic-Programming-and-Bayesian-Methods-for-Hackers
   ```

2. **Install Jupyter**:
   Jupyter is required to view and interact with the notebook files:
   ```bash
   pip install jupyter
   ```

3. **Install required packages**:
   ```bash
   pip install numpy scipy matplotlib pymc
   ```

   For TensorFlow Probability implementations:
   ```bash
   pip install tensorflow tensorflow-probability
   ```

4. **Additional packages** (optional, for data-mining exercises):
   ```bash
   pip install praw requests
   ```

Sources: [README.md:139-152]()

### Platform-Specific Notes

- **Linux/macOS users**: Package installation should be straightforward, except Matplotlib on macOS might require additional configuration.
- **Windows users**: If you encounter installation difficulties, use pre-compiled versions from [www.lfd.uci.edu/~gohlke/pythonlibs/](http://www.lfd.uci.edu/~gohlke/pythonlibs/).

Sources: [README.md:143-146]()

## Repository Structure and Framework Implementations

```mermaid
flowchart TD
    subgraph "Repository_Structure"
        Book["Probabilistic-Programming-and-Bayesian-Methods-for-Hackers"]
        Prologue["Prologue/Prologue.ipynb"]
        Chapters["Chapter Content"]
        Styles["styles/ Directory"]
        
        Book --> Prologue
        Book --> Chapters
        Book --> Styles
        
        Chapters --> Ch1["Chapter1_Introduction/"]
        Chapters --> Ch2["Chapter2_MorePyMC/"]
        Chapters --> Ch3["Chapter3_MCMC/"]
        Chapters --> Ch4["Chapter4_TheGreatestTheoremNeverTold/"]
        Chapters --> Ch5["Chapter5_LossFunctions/"]
        Chapters --> Ch6["Chapter6_Priorities/"]
        
        Ch1 --> PyMC2_Ch1["Ch1_Introduction_PyMC2.ipynb"]
        Ch1 --> PyMC3_Ch1["Ch1_Introduction_PyMC3.ipynb"]
        Ch1 --> PyMC_Ch1["Ch1_Introduction_PyMC.ipynb"]
        Ch1 --> TFP_Ch1["Ch1_Introduction_TFP.ipynb"]
        
        Ch2 --> PyMC2_Ch2["Ch2_MorePyMC_PyMC2.ipynb"]
        Ch2 --> PyMC3_Ch2["Ch2_MorePyMC_PyMC3.ipynb"]
        Ch2 --> PyMC_Ch2["Ch2_MorePyMC_PyMC.ipynb"]
        Ch2 --> TFP_Ch2["Ch2_MorePyMC_TFP.ipynb"]
    end
```

Sources: [README.md:30-110]()

Each chapter of the book is implemented across multiple probabilistic programming frameworks, allowing you to choose the one that best suits your needs:

| Framework | Description | File Naming Convention |
|-----------|-------------|------------------------|
| PyMC2 | Older version of PyMC | `*_PyMC2.ipynb` |
| PyMC3 | Previous major version | `*_PyMC3.ipynb` |
| Current PyMC | Latest version | `*_PyMC.ipynb` |
| TensorFlow Probability | Google's probabilistic programming framework | `*_TFP.ipynb` |

Sources: [README.md:40-76](), [README.md:77-110]()

## Using the Book

### Option 1: Run Jupyter Notebooks Locally (Recommended)

This option offers the full interactive experience:

1. Launch Jupyter Notebook from the repository directory:
   ```bash
   jupyter notebook
   ```

2. In your browser, navigate to the chapter you want to read.

3. Execute code cells to see results and experiment with modifications.

4. The custom styling from the `styles/` directory will be automatically applied.

Sources: [README.md:124-129](), [README.md:149-152]()

### Option 2: Use nbviewer.jupyter.org

For a read-only experience without local installation:

1. Visit the nbviewer links provided in the repository's README.md
2. The contents are updated synchronously as commits are made to the book

Sources: [README.md:130-132]()

### Option 3: PDF Versions

PDFs can be generated using the `nbconvert` utility but are the least recommended option as they lack interactivity:

```bash
jupyter nbconvert --to pdf path/to/notebook.ipynb
```

Sources: [README.md:133]()

## Technical Implementation Environment

```mermaid
flowchart TD
    subgraph "User_Environment"
        JupyterNotebook["Jupyter Notebook Interface"]
        PythonKernel["Python Kernel"]
        CSS["Custom CSS (styles/custom.css)"]
        MathJax["MathJax Configuration"]
    end
    
    subgraph "Core_Libraries"
        NumPy["NumPy"]
        SciPy["SciPy"]
        Matplotlib["Matplotlib"]
    end
    
    subgraph "Probabilistic_Programming_Frameworks"
        PyMC2["PyMC2"]
        PyMC3["PyMC3"]
        PyMC["Current PyMC"]
        TFP["TensorFlow Probability"]
    end
    
    subgraph "Optional_Libraries"
        PRAW["PRAW"]
        Requests["Requests"]
    end
    
    JupyterNotebook -- "Executes" --> PythonKernel
    CSS -- "Styles" --> JupyterNotebook
    MathJax -- "Renders Math" --> JupyterNotebook
    
    PythonKernel -- "Imports" --> Core_Libraries
    PythonKernel -- "Imports" --> Probabilistic_Programming_Frameworks
    PythonKernel -- "May Import" --> Optional_Libraries
```

Sources: [README.md:139-152](), [Prologue/Prologue.ipynb:172-252]()

## Custom Styling

The repository includes custom styling in the `styles/` directory:

- Custom CSS improves the appearance of notebooks and matplotlib visualizations
- MathJax configuration enhances the rendering of mathematical formulas
- These styles are applied automatically when you run the notebooks locally

To apply custom styling in your own notebook, you can use:

```python
from IPython.core.display import HTML

def css_styling():
    styles = open("../styles/custom.css", "r").read()
    return HTML(styles)
css_styling()
```

Sources: [Prologue/Prologue.ipynb:164-253]()

## Getting Help

If you have questions about PyMC modeling, convergence, or other technical issues, post them on [stats.stackexchange.com](https://stats.stackexchange.com/), the statistics stack-exchange.

Sources: [README.md:115-116]()

---

