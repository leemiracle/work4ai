# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Prologue/Prologue.ipynb](Prologue/Prologue.ipynb)
- [README.md](README.md)

</details>



This document provides a technical overview of the "Probabilistic-Programming-and-Bayesian-Methods-for-Hackers" repository, which implements Bayesian methods through Python code examples. It introduces the purpose of the repository, its structure, and the probabilistic programming frameworks it uses.

## Purpose and Approach

The repository contains an educational book on Bayesian inference implemented as Jupyter notebooks. It takes a computational/understanding-first approach rather than focusing on mathematical formalism. For installation instructions, see [Getting Started](#2).

Sources: [README.md:5-11](), [Prologue/Prologue.ipynb:24-33]()

```mermaid
graph LR
    BayesianInference["Bayesian Inference"] --> Traditional["Traditional Path"]
    BayesianInference --> Computational["Computational Path (This Repository)"]
    
    Traditional --> MathTheory["Mathematical Theory"]
    MathTheory --> Analysis["Mathematical Analysis"]
    Analysis --> Implementation["Implementation"]
    
    Computational --> ProbProgramming["Probabilistic Programming"]
    ProbProgramming --> Examples["Practical Examples"]
    Examples --> Understanding["Conceptual Understanding"]
```

Sources: [README.md:5-11](), [Prologue/Prologue.ipynb:31-33]()

The book is designed for:
- Data scientists and developers interested in practical Bayesian methods
- Readers who prefer learning through code examples rather than mathematical proofs
- Both beginners and those with prior probability theory knowledge

## Repository Structure

The repository is organized as a book with chapters, each containing multiple implementations using different probabilistic programming frameworks:

```mermaid
graph TD
    Root["Repository Root"] --> README["README.md"]
    Root --> Prologue["Prologue/Prologue.ipynb"]
    Root --> Ch1["Chapter1_Introduction/"]
    Root --> Ch2["Chapter2_MorePyMC/"]
    Root --> Ch3["Chapter3_MCMC/"]
    Root --> Ch4["Chapter4_TheGreatestTheoremNeverTold/"]
    Root --> Ch5["Chapter5_LossFunctions/"]
    Root --> Ch6["Chapter6_Priorities/"]
    Root --> Styles["styles/custom.css"]
    
    Ch1 --> PyMC2_Ch1["Ch1_Introduction_PyMC2.ipynb"]
    Ch1 --> PyMC3_Ch1["Ch1_Introduction_PyMC3.ipynb"]
    Ch1 --> PyMC_Ch1["Ch1_Introduction_PyMC.ipynb"]
    Ch1 --> TFP_Ch1["Ch1_Introduction_TFP.ipynb"]
```

Sources: [README.md:30-110]()

## Content Progression

The book follows a logical progression, building knowledge sequentially through chapters:

| Chapter | Title | Key Topics |
|---------|-------|------------|
| Prologue | Why Bayesian Methods | Introduction to the philosophy |
| Chapter 1 | Introduction to Bayesian Methods | Basic concepts, text message rate analysis |
| Chapter 2 | More PyMC | Creating Bayesian models, cheating students, Challenger disaster |
| Chapter 3 | Opening the Black Box of MCMC | MCMC operations, Bayesian clustering |
| Chapter 4 | The Greatest Theorem Never Told | Law of Large Numbers, Reddit comment sorting |
| Chapter 5 | Would you rather lose an arm or a leg? | Loss functions, Price is Right optimization |
| Chapter 6 | Getting our prior-ities straight | Prior selection, Multi-Armed Bandits |

Sources: [README.md:42-74](), [Prologue/Prologue.ipynb:48-81]()

## Implementation Frameworks

The book demonstrates Bayesian modeling using four probabilistic programming frameworks:

```mermaid
graph TD
    PyMC2["PyMC2 Implementation"] --> PyMC2_Model["pymc.Model"]
    PyMC2 --> PyMC2_MCMC["pymc.MCMC"]
    PyMC2 --> PyMC2_Dist["pymc.distributions"]
    PyMC2 --> PyMC2_Sample["pymc.sample"]
    
    PyMC3["PyMC3 Implementation"] --> PyMC3_Model["pm.Model"]
    PyMC3 --> PyMC3_Sample["pm.sample"]
    PyMC3 --> PyMC3_Dist["pm.distributions"]
    PyMC3 --> PyMC3_VI["pm.variational"]
    
    Current["Current PyMC"] --> PyMC_Model["pm.Model"]
    Current --> PyMC_Sample["pm.sample"]
    Current --> PyMC_Dist["pm.distributions"]
    Current --> PyMC_VI["pm.variational"]
    
    TFP["TensorFlow Probability"] --> TFP_Dist["tfp.distributions"]
    TFP --> TFP_MCMC["tfp.mcmc"]
    TFP --> TFP_VI["tfp.vi"]
    TFP --> TFP_JointDist["tfp.JointDistribution"]
```

Sources: [README.md:13-15](), [README.md:40-110]()

For more details on specific frameworks, see [PyMC Framework](#3.1) and [TensorFlow Probability Framework](#3.2).

## Example Applications

The repository implements several real-world Bayesian applications:

```mermaid
graph LR
    Examples["Example Applications"] --> SMS["SMS Text Rate Analysis"]
    Examples --> Cheating["Cheating Detection"]
    Examples --> Challenger["Challenger Disaster Analysis"]
    Examples --> Clustering["Bayesian Clustering"]
    Examples --> Reddit["Reddit Comment Sorting"]
    Examples --> PriceRight["Price is Right Optimization"]
    Examples --> MAB["Multi-Armed Bandits"]
    
    SMS --> SMS_Code["- Poisson distribution
    - Exponential prior
    - MCMC sampling"]
    
    Cheating --> Cheating_Code["- Beta distribution
    - Binomial likelihood
    - Student detection model"]
    
    MAB --> MAB_Code["- Beta distribution
    - Thompson sampling
    - Posterior updating"]
```

Sources: [README.md:44-74](), [Prologue/Prologue.ipynb:51-81]()

A more comprehensive list of examples can be found in [Example Applications](#13).

## Technical Stack

The repository relies on these key technical components:

| Component | Purpose | Notes |
|-----------|---------|-------|
| Jupyter Notebook | Interactive environment | Core delivery format |
| Python | Programming language | Primary implementation language |
| PyMC (various versions) | Probabilistic programming | Main Bayesian framework |
| TensorFlow Probability | Probabilistic programming | Alternative framework |
| NumPy | Numerical computation | Core dependency |
| SciPy | Scientific computing | Optional dependency |
| Matplotlib | Data visualization | Used for plotting results |
| Custom CSS | Styling | Enhances notebook appearance |

Sources: [README.md:15](), [README.md:142-146](), [Prologue/Prologue.ipynb:38]()

## Bayesian Workflow

The repository demonstrates the typical Bayesian workflow implemented in code:

```mermaid
graph LR
    ProblemDef["Problem Definition"] --> PriorDef["Prior Definition"]
    PriorDef --> LikelihoodDef["Likelihood Definition"]
    LikelihoodDef --> PosteriorComp["Posterior Computation"]
    PosteriorComp --> Inference["Inference & Decision"]
    
    PriorDef --> PyMC_Prior["pm.Normal/pm.Beta/etc"]
    PriorDef --> TFP_Prior["tfp.distributions"]
    
    LikelihoodDef --> PyMC_Likelihood["pm.Binomial/pm.Poisson/etc"]
    LikelihoodDef --> TFP_Likelihood["tfp.distributions"]
    
    PosteriorComp --> PyMC_MCMC["pm.sample"]
    PosteriorComp --> TFP_MCMC["tfp.mcmc.sample_chain"]
    PosteriorComp --> PyMC_VI["pm.variational.ADVI"]
    PosteriorComp --> TFP_VI["tfp.vi"]
```

Sources: [README.md:42-74]()

## Access Methods

The book content can be accessed in multiple ways:

```mermaid
graph TD
    Access["Access Methods"] --> Clone["Clone Repository"]
    Access --> NBViewer["nbviewer.jupyter.org"]
    Access --> PDF["PDF Generation"]
    Access --> Print["Printed Book"]
    
    Clone --> Requirements["Requirements:
    - Jupyter
    - NumPy
    - SciPy
    - Matplotlib
    - PyMC/TFP"]
    
    NBViewer --> ReadOnly["Read-only access"]
    PDF --> Static["Static version"]
    Print --> Extended["Contains additional chapter on A/B testing"]
```

Sources: [README.md:119-133](), [Prologue/Prologue.ipynb:88-105]()

The preferred method to use the book is cloning the repository, which allows for interactive execution of the code examples. The nbviewer.jupyter.org site provides a convenient read-only alternative without requiring any installation.

For detailed installation instructions, see [Getting Started](#2).

---

# Page: Getting Started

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

# Page: Implementation Frameworks

# Implementation Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb](Chapter1_Introduction/Ch1_Introduction_TFP.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb)
- [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb)
- [Chapter6_Priorities/Ch6_Priors_TFP.ipynb](Chapter6_Priorities/Ch6_Priors_TFP.ipynb)
- [Prologue/Prologue.ipynb](Prologue/Prologue.ipynb)
- [README.md](README.md)

</details>



This page provides an overview of the different probabilistic programming frameworks used throughout the Bayesian Methods for Hackers repository. It explains the characteristics of each framework, their relationships, and how they are implemented across the book's chapters. For information about specific applications of these frameworks, see [Chapter Implementations](#4), [Chapter 1: Introduction to Bayesian Methods](#4), and other chapter-specific pages.

## Overview of Frameworks

The repository implements Bayesian methods and probabilistic programming using several frameworks to provide flexibility to readers with different preferences and experience levels:

1. **PyMC** - Multiple versions represented:
   - PyMC2 (legacy version)
   - PyMC3 (intermediate version)
   - Current PyMC (latest version)

2. **TensorFlow Probability (TFP)** - Google's probabilistic programming library built on TensorFlow

Each chapter in the book contains parallel implementations across these frameworks, allowing readers to choose their preferred implementation or compare approaches.

```mermaid
graph TD
    subgraph "Repository Structure"
        A["Bayesian Methods for Hackers"]
        A --> B["Implementation Frameworks"]
        
        B --> C1["PyMC2 Implementation"]
        B --> C2["PyMC3 Implementation"]
        B --> C3["Current PyMC Implementation"]
        B --> C4["TensorFlow Probability (TFP) Implementation"]
        
        C1 --> D1["Chapter Notebooks (.ipynb)"]
        C2 --> D2["Chapter Notebooks (.ipynb)"]
        C3 --> D3["Chapter Notebooks (.ipynb)"]
        C4 --> D4["Chapter Notebooks (.ipynb)"]
    end
```

Sources: [README.md:32-76](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:25-79]()

## PyMC Framework History

PyMC has evolved through different versions, each maintaining the core probabilistic programming capabilities while improving implementation, features, and performance.

```mermaid
flowchart TD
    PyMC2["PyMC2"] -->|Evolution| PyMC3["PyMC3"]
    PyMC3 -->|Evolution| CurrentPyMC["Current PyMC"]
    
    subgraph "PyMC2 (Legacy)"
        PyMC2_Model["Model definition"]
        PyMC2_MCMC["MCMC sampling"]
        PyMC2_Analysis["Posterior analysis"]
    end
    
    subgraph "PyMC3"
        PyMC3_Model["Model context manager"]
        PyMC3_Theano["Theano backend"]
        PyMC3_NUTS["NUTS sampler"]
        PyMC3_Variational["Variational inference"]
    end
    
    subgraph "Current PyMC"
        PyMC_Model["Enhanced model context"]
        PyMC_PyTensor["PyTensor backend"]
        PyMC_Samplers["Improved samplers"]
        PyMC_API["Streamlined API"]
    end
```

Sources: [README.md:13-16](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:3-20](), [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb:3-17]()

### PyMC2 (Legacy)

PyMC2 is the original version used in early versions of the book. While considered legacy, it's still included in the repository for historical reference and completeness.

Key characteristics:
- Direct variable definitions without context managers
- Simple API focused on defining models and running MCMC
- Compatible with older Python versions
- Older sampling methods that may be less efficient

### PyMC3

PyMC3 represented a significant evolution with major architectural improvements:

- Uses Theano as backend for computation
- Introduces context manager pattern for model definition
- Improved sampling methods including No-U-Turn Sampler (NUTS)
- Support for variational inference
- More streamlined API

### Current PyMC

The latest version (sometimes referred to as "PyMC" without a version number) includes further improvements:

- Uses PyTensor as backend (successor to Theano)
- Enhanced model context manager
- More efficient sampling algorithms
- Streamlined API with more intuitive naming
- Advanced features for complex model building

Example of PyMC model definition pattern:

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:21-67](), [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb:17-31]()

## TensorFlow Probability (TFP)

TensorFlow Probability is Google's probabilistic programming library built on TensorFlow, providing capabilities for building probabilistic models integrated with deep learning and other TensorFlow features.

Key characteristics:
- Built on TensorFlow for GPU acceleration and integration with other TF components
- Supports both graph and eager execution modes
- Comprehensive probability distributions
- Advanced MCMC sampling methods
- Automatic differentiation for gradient-based inference

```mermaid
flowchart TD
    TFP["TensorFlow Probability (TFP)"]
    
    subgraph "Core Components"
        Distributions["tfp.distributions<br/>Probability distributions"]
        Bijectors["tfp.bijectors<br/>Transformations"]
        MCMC["tfp.mcmc<br/>Monte Carlo methods"]
        VI["tfp.vi<br/>Variational inference"]
    end
    
    TFP --> Distributions
    TFP --> Bijectors
    TFP --> MCMC
    TFP --> VI
    
    subgraph "Execution Modes"
        Graph["Graph Mode<br/>(Build then run)"]
        Eager["Eager Mode<br/>(Immediate execution)"]
    end
    
    TFP --- Graph
    TFP --- Eager
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:279-307](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:78-105]()

### Graph vs. Eager Execution

TFP can operate in two primary modes:

1. **Graph Mode**:
   - Build computational graph first, then execute
   - More efficient execution, especially for repeated operations
   - Supports compilation optimizations
   - Used with sessions: `tf.Session()`
   
2. **Eager Mode**:
   - Immediate evaluation of operations
   - More intuitive, Python-like behavior
   - Easier debugging
   - No explicit session management needed

The repository examples typically provide patterns that work in both modes using helper functions:

```python
def evaluate(tensors):
    if tf.executing_eagerly():
        return tf.contrib.framework.nest.pack_sequence_as(
            tensors,
            [t.numpy() if tf.contrib.framework.is_tensor(t) else t
             for t in tf.contrib.framework.nest.flatten(tensors)])
    return sess.run(tensors)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:308-389](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:90-107]()

## Framework Selection Guide

Each framework has strengths that make it appropriate for different use cases:

| Framework | Strengths | Best For |
|-----------|-----------|----------|
| PyMC2 | Simpler API, established literature | Learning basic concepts, following older tutorials |
| PyMC3 | Better performance than PyMC2, good documentation | Production use with established ecosystem |
| Current PyMC | Most up-to-date, best performance of PyMC versions | New projects, latest features, long-term support |
| TFP | GPU acceleration, TensorFlow integration | Large-scale models, deep learning integration, performance-critical applications |

When selecting a framework, consider:
- Your existing experience with related libraries
- Performance requirements
- Integration with other systems
- Long-term support needs
- Hardware capabilities (especially for GPU acceleration)

Sources: [README.md:115-152](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:82-114]()

## Framework Implementation Pattern Across Chapters

Each chapter of the book follows a consistent pattern in implementing examples across frameworks.

```mermaid
flowchart LR
    chapter["Chapter Content"] --> concept["Core Concept<br/>Mathematical Explanation"]
    concept --> ProbModel["Probabilistic Model<br/>Definition"]
    
    ProbModel --> PyMC2Impl["PyMC2 Implementation"]
    ProbModel --> PyMC3Impl["PyMC3 Implementation"]
    ProbModel --> PyMCImpl["Current PyMC Implementation"]
    ProbModel --> TFPImpl["TFP Implementation"]
    
    PyMC2Impl & PyMC3Impl & PyMCImpl & TFPImpl --> Results["Visualization<br/>and Analysis"]
```

The repository follows these implementation principles:

1. Each framework implementation of a chapter can be found in a notebook with a naming pattern:
   - `Ch{N}_{Title}_{Framework}.ipynb`
   - Example: `Ch2_MorePyMC_TFP.ipynb`

2. In TFP implementations, code typically follows this pattern:
   - Build model graph/distributions
   - Define sampling or inference step
   - Execute graph (with helper function) to sample from posterior
   - Plot and analyze results

3. In PyMC implementations, code follows this pattern:
   - Define model using context manager
   - Set up MCMC sampling
   - Run sampler
   - Analyze and visualize traces

Sources: [README.md:30-110](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:25-79](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:1-20]()

## Key Technical Differences

While conceptually similar, the frameworks differ in implementation details:

### Model Definition

**PyMC**:
```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

**TFP**:
```python
parameter = tfd.Exponential(rate=1., name="poisson_param").sample()
rv_data_generator = tfd.Poisson(parameter, name="data_generator")
data_generator = rv_data_generator.sample()
```

### Sampling Execution

**PyMC**:
```python
with model:
    trace = pm.sample(1000, tune=1000)
```

**TFP**:
```python
# Define the joint log probability function
def joint_log_prob(observed_data, parameter):
    rv_parameter = tfd.Exponential(1.)
    rv_observed = tfd.Poisson(parameter)
    return (rv_parameter.log_prob(parameter) + 
            rv_observed.log_prob(observed_data))

# Initial state and step size
initial_state = tf.cast([1.0], dtype=tf.float32)
num_results = 5000
num_burnin_steps = 1000

# Define the kernel
kernel = tfp.mcmc.HamiltonianMonteCarlo(
    target_log_prob_fn=lambda p: joint_log_prob(observed_data, p),
    step_size=0.1,
    num_leapfrog_steps=3)

# Execute sampling
samples, _ = tfp.mcmc.sample_chain(
    num_results=num_results,
    current_state=initial_state,
    kernel=kernel,
    num_burnin_steps=num_burnin_steps)

# Evaluate
samples_ = evaluate(samples)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:30-67](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:400-500]()

## Dependencies and Prerequisites

The frameworks have different dependency requirements:

**PyMC Dependencies**:
- NumPy
- SciPy
- Matplotlib
- PyTensor (for current PyMC)
- Theano (for PyMC3)

**TFP Dependencies**:
- TensorFlow
- NumPy
- SciPy
- Matplotlib

For TFP implementations, the repository notebooks often use Google Colab, which comes with TensorFlow and TFP pre-installed.

Sources: [README.md:139-147](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:75-105](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:90-107]()

## Framework Versioning and Compatibility

The repository provides implementations for specific versions of each framework:

- PyMC2: Last major version before PyMC3
- PyMC3: Version 3.x series
- Current PyMC: Post-PyMC3, now simply called "PyMC"
- TFP: Versions compatible with TensorFlow 2.x

When using the repository, it's important to match the framework versions to ensure compatibility with the examples.

The repository's approach of maintaining parallel implementations across frameworks and versions ensures longevity and wide applicability of the educational content, regardless of changes in the underlying libraries.

Sources: [README.md:136-152](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:82-114]()

---

# Page: PyMC Framework

# PyMC Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter1_Introduction/Ch1_Introduction_PyMC2.ipynb](Chapter1_Introduction/Ch1_Introduction_PyMC2.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb)
- [Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb)
- [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb)

</details>



The PyMC Framework is a probabilistic programming library for Bayesian statistical modeling and inference. This document provides an overview of PyMC (the current version), which evolved from previous versions PyMC2 and PyMC3. It covers the core concepts, structures, and usage patterns of the framework in the context of Bayesian analysis.

For information about specific inference methods like Markov Chain Monte Carlo (MCMC), see [Opening the Black Box of MCMC](#6). For details on specific applications of PyMC in Bayesian methods, see [More PyMC](#5).

## Evolution of PyMC

PyMC has evolved through multiple major versions, each bringing significant improvements and changes to the framework's design and capabilities.

```mermaid
timeline
    title "Evolution of the PyMC Framework"
    section PyMC2
        "Initial version" : "Python 2 compatible"
        "Basic MCMC functionality" : "Less object-oriented approach"
    section PyMC3
        "Major rewrite" : "Python 3 compatible"
        "Theano backend" : "Model context pattern"
        "Variational inference" : "NUTS sampler"
    section PyMC (current)
        "Theano replaced with PyTensor" : "Improved performance"
        "Enhanced API" : "Better integration with Python ecosystem"
        "Advanced sampling methods" : "Improved diagnostics"
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:1-15](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:1-15](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:1-15]()

## Core Concepts and Components

The PyMC framework is built around a few key concepts that enable flexible and powerful probabilistic modeling.

```mermaid
graph TD
    A["PyMC Framework"] --> B["Model Context"]
    A --> C["Variables"]
    A --> D["Inference Methods"]
    A --> E["PyTensor Integration"]
    
    B --> B1["Model Definition"]
    B --> B2["Variable Scope Management"]
    
    C --> C1["Stochastic Variables"]
    C --> C2["Deterministic Variables"]
    C --> C3["Observed Variables"]
    
    D --> D1["MCMC"]
    D --> D2["Variational Inference"]
    
    E --> E1["Computation Graph"]
    E --> E2["Automatic Differentiation"]
    
    C1 --> F["Distributions"]
    F --> F1["Continuous"]
    F --> F2["Discrete"]
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:20-45](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:32-35]()

## Model Context

In PyMC, models are defined within a specific context created by the `Model` class. This context-based approach allows PyMC to automatically track and manage variables that are created within it.

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

The `Model` context serves several important functions:

1. **Variable Registration**: All variables created within the context are automatically registered with the model
2. **Namespace Management**: Provides a clean way to organize model components
3. **Computation Graph Construction**: Facilitates the creation of a PyTensor computation graph
4. **Inference Entry Point**: Acts as the primary object for performing inference

A key aspect of the model context is that variables must be defined within it to be properly tracked by PyMC.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:42-65](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:46-71]()

## Variables in PyMC

PyMC uses two primary types of variables to construct probabilistic models:

### Stochastic Variables

Stochastic variables represent random quantities in the model. They have a probability distribution and, even when all their parameters are known, they remain random.

Example of stochastic variable definition:

```python
with pm.Model() as model:
    # Defining a stochastic variable from an exponential distribution
    rate = pm.Exponential("rate", 1.0, initval=0.5)
```

Key characteristics of stochastic variables:

- Defined by their probability distribution
- Can be observed (data) or unobserved (parameters to be inferred)
- Have a `name` parameter for later reference
- Can be initialized with a specific value using `initval`

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:170-304](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:170-301]()

### Deterministic Variables

Deterministic variables are functions of other variables. Given the values of their inputs, their output is fully determined (no randomness).

Example of deterministic variable definition:

```python
with pm.Model() as model:
    x = pm.Normal("x", 0, 1)
    y = pm.Normal("y", 0, 1)
    # Deterministic variable as function of x and y
    z = pm.Deterministic("z", x + y)
```

Deterministic variables are useful for:
- Transforming other variables
- Computing derived quantities of interest
- Building complex model structures

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:305-360](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:305-359]()

## Observed Data and Likelihood

To incorporate data into a PyMC model, variables can be marked as "observed" by providing data to the `observed` parameter:

```python
with pm.Model() as model:
    # Parameter to be inferred
    theta = pm.Uniform("theta", 0, 1)
    # Observed data from a binomial distribution
    data = pm.Binomial("data", n=10, p=theta, observed=observed_data)
```

This setup specifies:
1. A prior distribution for the parameter(s)
2. A likelihood function (the probability of the data given the parameters)

Together, these components enable Bayesian inference to update the prior based on observed data.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:450-510](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:450-512]()

## PyTensor Integration

PyMC uses PyTensor (a fork of Theano) as its computational backend. This integration provides several key benefits:

```mermaid
flowchart TD
    A["PyMC Model Definition"]
    B["PyTensor Computation Graph"]
    C["Symbolic Differentiation"]
    D["Efficient Sampling"]
    
    A -->|"Translated to"| B
    B -->|"Enables"| C
    C -->|"Supports"| D
    D -->|"Results in"| E["Posterior Samples"]
```

PyTensor handles:

1. **Computation Graph Construction**: Converting PyMC models into symbolic computation graphs
2. **Automatic Differentiation**: Computing gradients for efficient sampling methods
3. **Performance Optimization**: Compiling models to efficient code
4. **GPU Acceleration**: Supporting hardware acceleration when available

When working with PyMC, you'll occasionally need to use PyTensor functions directly, especially for custom deterministic variables or complex transformations.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:365-410](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:365-413]()

## Model Building Workflow

The typical workflow for building and using a PyMC model follows these steps:

```mermaid
graph LR
    A["Model Definition"] --> B["Prior Specification"]
    B --> C["Likelihood Definition"]
    C --> D["Inference"]
    D --> E["Posterior Analysis"]
    
    subgraph "Model Context"
        A
        B
        C
    end
    
    subgraph "Analysis"
        E --> F["Point Estimates"]
        E --> G["Credible Intervals"]
        E --> H["Posterior Predictive Checks"]
    end
```

Key phases in the workflow:

1. **Model Definition**: Create a PyMC model and define its structure
2. **Prior Specification**: Specify prior distributions for parameters
3. **Likelihood Definition**: Define how the data relates to the parameters
4. **Inference**: Sample from or approximate the posterior distribution
5. **Posterior Analysis**: Analyze the results to draw conclusions

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:420-550](), [Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb:20-70]()

## Prior Selection

Choosing appropriate priors is a crucial aspect of Bayesian modeling with PyMC. The framework supports both:

### Objective Priors

Priors that aim to be minimally informative, such as:
- Uniform priors across the entire parameter space
- Jeffreys priors
- Reference priors

Example:
```python
with pm.Model() as model:
    # Uniform prior across possible parameter values
    p = pm.Uniform("p", 0, 1)
```

### Subjective/Informative Priors

Priors that incorporate existing knowledge about parameters:
- Based on previous studies or domain expertise
- Concentrated around expected values
- Shaped to reflect uncertainty levels

Example:
```python
with pm.Model() as model:
    # Informative beta prior concentrated around 0.7
    p = pm.Beta("p", alpha=7, beta=3)
```

As datasets grow larger, the influence of priors on posterior inference tends to diminish, with the likelihood (data) dominating the posterior distribution.

Sources: [Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb:25-40](), [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb:25-40]()

## Common Probability Distributions

PyMC provides a wide range of probability distributions for modeling various types of data and parameters:

| Distribution | Usage | Parameters |
|-------------|-------|------------|
| `Normal` | Continuous data with symmetry | `mu` (mean), `sigma` (std) |
| `StudentT` | Continuous data with heavy tails | `nu` (degrees of freedom), `mu`, `sigma` |
| `Uniform` | Equal probability across range | `lower`, `upper` |
| `Exponential` | Waiting times, survival | `lam` (rate) |
| `Poisson` | Count data | `mu` (rate) |
| `Binomial` | Binary outcome counts | `n` (trials), `p` (probability) |
| `Beta` | Proportions, probabilities | `alpha`, `beta` (shape parameters) |
| `Gamma` | Positive continuous data | `alpha` (shape), `beta` (rate) |
| `Dirichlet` | Multinomial proportions | `a` (concentration parameters) |
| `Categorical` | Discrete categories | `p` (probability vector) |

These distributions can be used for both priors and likelihoods in PyMC models.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:295-303](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:295-304]()

## Variable Shapes and Multidimensional Models

PyMC supports multidimensional variables through the `shape` parameter:

```python
with pm.Model() as model:
    # Vector of 10 parameters from normal distribution
    betas = pm.Normal("betas", mu=0, sigma=1, shape=10)
    
    # Matrix of parameters (3x4)
    weights = pm.Normal("weights", mu=0, sigma=0.5, shape=(3, 4))
```

This feature is useful for:
- Vector parameters in regression models
- Factor loadings in latent variable models
- Multi-parameter time series models
- Hierarchical models with group-specific parameters

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:252-270](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:252-270]()

## Model Architecture Diagram

The following diagram illustrates how components of the PyMC framework interact in a typical modeling scenario:

```mermaid
graph TD
    A["PyMC Model"] --> B["Prior Distributions"]
    A --> C["Likelihood Function"]
    A --> D["Deterministic Transformations"]
    
    B --> E["Inference Engine"]
    C --> E
    D --> E
    
    E --> F["MCMC Sampling"]
    E --> G["Variational Inference"]
    
    F --> H["Posterior Samples"]
    G --> I["Approximate Posterior"]
    
    H --> J["Posterior Analysis"]
    I --> J
    
    J --> K["Point Estimates"]
    J --> L["Credible Intervals"]
    J --> M["Posterior Predictive Checks"]
    
    subgraph "PyTensor Backend"
        N["Computation Graph"]
        O["Automatic Differentiation"]
        P["Optimized Execution"]
    end
    
    A -.-> N
    N -.-> O
    O -.-> P
    P -.-> E
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:20-45](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:32-35]()

## Loss Functions and Decision Theory

In addition to inference, PyMC can be used in the context of decision theory by incorporating loss functions:

```mermaid
flowchart LR
    A["Model Definition"]
    B["Inference"]
    C["Posterior Distribution"]
    D["Loss Function"]
    E["Optimal Decision"]
    
    A --> B
    B --> C
    C --> E
    D --> E
```

Loss functions quantify the consequences of making incorrect decisions based on parameter estimates. Common loss functions include:

- **Squared Error Loss**: `L(θ, θ̂) = (θ - θ̂)²`
- **Absolute Error Loss**: `L(θ, θ̂) = |θ - θ̂|`
- **Custom Application-Specific Loss Functions**

By combining Bayesian inference with loss functions, PyMC enables decision-making that considers both uncertainty in parameters and the consequences of different decisions.

Sources: [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb:37-70]()

## Example Modeling Workflow

A typical PyMC modeling process follows these steps:

1. **Define the model structure**:
```python
with pm.Model() as model:
    # Prior distributions
    lambda_1 = pm.Exponential("lambda_1", 1.0)
    lambda_2 = pm.Exponential("lambda_2", 1.0)
    tau = pm.DiscreteUniform("tau", lower=0, upper=10)
    
    # Deterministic relationship
    lambda_ = pm.math.switch(tau >= idx, lambda_1, lambda_2)
    
    # Likelihood
    observation = pm.Poisson("obs", lambda_, observed=data)
```

2. **Perform inference**:
```python
with model:
    # Sample from the posterior
    trace = pm.sample(2000)
```

3. **Analyze results**:
```python
with model:
    # Summary statistics
    summary = pm.summary(trace)
    
    # Posterior plots
    pm.plot_posterior(trace)
    
    # Trace plots
    pm.plot_trace(trace)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:330-345](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:330-345]()

## Implementation Comparison Between Versions

As PyMC has evolved through different versions, the implementation details have changed while maintaining the core Bayesian modeling concepts:

| Feature | PyMC2 | PyMC3 | PyMC (current) |
|---------|-------|-------|----------------|
| Backend | Pure Python | Theano | PyTensor |
| Model Definition | Object-oriented | Context manager | Context manager |
| Variable Definition | Direct instantiation | Within model context | Within model context |
| MCMC Sampling | Custom implementations | NUTS, Metropolis | NUTS, Metropolis, HMC |
| Variational Inference | Limited | ADVI, SVGD | ADVI, SVGD, enhanced methods |
| Initialization | Manual | Automatic with test values | Explicit `initval` parameter |
| GPU Support | No | Limited | Enhanced |
| Diagnostics | Basic | Extensive | Comprehensive |

This evolution reflects the framework's focus on improved performance, usability, and integration with the modern Python scientific stack.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:10-15](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:10-15](), [Chapter1_Introduction/Ch1_Introduction_PyMC2.ipynb:1-20]()

## Conclusion

The PyMC framework provides a flexible and powerful toolkit for Bayesian statistical modeling and inference. By combining an intuitive model specification syntax with advanced computational methods, it enables practitioners to build sophisticated probabilistic models and obtain robust posterior distributions. The framework's evolution from PyMC2 through PyMC3 to the current PyMC reflects continuous improvements in performance, usability, and capabilities.

---

# Page: TensorFlow Probability Framework

# TensorFlow Probability Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb](Chapter1_Introduction/Ch1_Introduction_TFP.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb)
- [Chapter6_Priorities/Ch6_Priors_TFP.ipynb](Chapter6_Priorities/Ch6_Priors_TFP.ipynb)

</details>



This document explains how TensorFlow Probability (TFP) is utilized in the Probabilistic Programming and Bayesian Methods for Hackers project. It covers the key components, execution modes, distribution types, and common usage patterns that appear throughout the codebase.

## Overview and Purpose

TensorFlow Probability is a Python library built on TensorFlow that enables probabilistic modeling and Bayesian inference through a combination of:

- Probability distributions
- Sampling methods
- Statistical tools
- Integration with TensorFlow's computational capabilities

In the context of Bayesian Methods for Hackers, TFP serves as the computational engine that allows implementation of Bayesian techniques with both flexibility and performance. For information about specific applications of TFP to problems like multi-armed bandits, see [Example Applications](#13).

Sources: [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:36-44](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:38-42]()

## TFP Architecture and Components

### Key TFP Components

TFP provides several core modules, with the most important in this codebase being:

1. **Distributions (`tfp.distributions`)**: Probabilistic distributions used as building blocks for Bayesian models
2. **Bijectors (`tfp.bijectors`)**: Transformations that map between constrained and unconstrained spaces
3. **MCMC**: Markov Chain Monte Carlo sampling methods for posterior inference
4. **TF Integration**: Mechanisms to work with TensorFlow's computational model

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:278-306](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:138-143]()

### TFP Integration with TensorFlow

```mermaid
flowchart TB
    subgraph "TensorFlow Core"
        tensor["Tensor Operations"]
        graph["Computational Graph"]
        grad["Automatic Differentiation"]
        exec["Execution Engine"]
    end
    
    subgraph "TensorFlow Probability"
        tfd["tfp.distributions (tfd)"]
        tfb["tfp.bijectors (tfb)"]
        mcmc["MCMC Samplers"]
        vi["Variational Inference"]
    end
    
    subgraph "Execution Modes"
        eager["Eager Execution"]
        graph_mode["Graph Mode"]
    end
    
    tensor --> tfd
    tensor --> tfb
    graph --> mcmc
    grad --> mcmc
    grad --> vi
    exec --> eager
    exec --> graph_mode
    
    tfd --> models["Bayesian Models"]
    tfb --> models
    mcmc --> inference["Posterior Inference"]
    vi --> inference
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:138-202](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:159-178]()

## Execution Modes

TFP supports two execution paradigms, which affects how you write code and work with distributions:

### Graph Mode

In graph mode (the default in TensorFlow 1.x):
- Operations are defined first to construct a computational graph
- The graph is executed later in a TensorFlow session
- Sampling from distributions returns tensors that must be evaluated in a session

```python
# Graph mode example
parameter = tfd.Exponential(rate=1.).sample()
# parameter is a tensor object, not a numeric value yet
parameter_value = sess.run(parameter)  # or use the evaluate() helper
```

### Eager Execution

In eager mode:
- Operations execute immediately as they're called
- Results are returned as concrete values
- More intuitive for debugging and interactive development

```python
# Eager mode example (if enabled)
parameter = tfd.Exponential(rate=1.).sample()
# parameter is already a numeric value (numpy array)
```

The codebase provides a utility function `evaluate()` that works consistently across both modes:

```python
parameter = tfd.Exponential(rate=1.).sample()
[parameter_] = evaluate([parameter])  # Works in both eager and graph mode
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:291-306](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:176-202]()

## Working with Distributions

### Distribution Types and Usage

TFP distributions are the fundamental building blocks for Bayesian modeling. They're imported via the conventional alias `tfd`:

```python
import tensorflow_probability as tfp
tfd = tfp.distributions
```

Common distributions used throughout the codebase include:

| Distribution | Purpose | Example Usage |
|--------------|---------|---------------|
| `tfd.Exponential` | Models time between events | Modeling arrival rates, decay processes |
| `tfd.Poisson` | Models count data | Modeling event counts, frequencies |
| `tfd.Normal` | Models continuous values | General purpose continuous variables |
| `tfd.Uniform` | Models values equally likely in a range | Uninformative priors |
| `tfd.Beta` | Models probabilities | Modeling probabilities, proportions |
| `tfd.Bernoulli` | Models binary outcomes | Modeling success/failure events |

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:485-544](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:393-407]()

### Stochastic vs Deterministic Variables

TFP distinguishes between two types of variables:

- **Stochastic variables**: Random variables that follow a probability distribution even when all their parameters are known.
- **Deterministic variables**: Variables that are fully determined by their inputs (no randomness).

```mermaid
flowchart LR
    subgraph "Variable Types"
        direction TB
        stochastic["Stochastic Variables"]
        deterministic["Deterministic Variables"]
    end
    
    subgraph "Implementation in TFP"
        direction TB
        dist["tfd.Distribution Objects"]
        sample["Sampled Tensors"]
        func["Functional Transformations"]
        det["tfd.Deterministic"]
    end
    
    stochastic --> dist
    dist -- "sample()" --> sample
    deterministic --> func
    deterministic --> det
    
    sample -- "Used as input" --> func
    sample -- "Used as parameters" --> dist
    
    func -- "Creates" --> new_var["New Variables"]
    det -- "Wraps" --> const["Constants/Transforms"]
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:547-573](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:597-636]()

## Data Flow and Sampling Pattern

### Typical Bayesian Workflow

The common pattern for Bayesian analysis in the codebase follows these steps:

1. Define prior distributions
2. Create a model relating variables
3. Incorporate observed data
4. Sample from the posterior distribution
5. Analyze results

```mermaid
flowchart TD
    priors["Define Prior Distributions"]
    model["Create Probabilistic Model"]
    data["Incorporate Observed Data"]
    posterior["Sample from Posterior"]
    analysis["Analyze Results"]
    
    priors --> model
    model --> data
    data --> posterior
    posterior --> analysis
    
    subgraph "TFP Implementation"
        define_dist["Create tfd.Distribution Objects"]
        transform["Apply transformations (if needed)"]
        joint_log["Specify joint log density"]
        sampler["Configure MCMC sampler"]
        execute["Execute TF graph"]
        convert["Convert to NumPy arrays"]
    end
    
    priors -.-> define_dist
    model -.-> transform
    data -.-> joint_log
    posterior -.-> sampler
    posterior -.-> execute
    analysis -.-> convert
```

Sources: [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:393-407](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:266-319]()

### Sampling and Evaluation Pattern

A consistent pattern is used for sampling and evaluation:

```python
# 1. Define distributions and model
rv_lambda_1 = tfd.Exponential(rate=1., name="lambda_1")
lambda_1 = rv_lambda_1.sample(sample_shape=1000)

# 2. Execute graph (for graph mode) or convert to NumPy (for eager mode)
[lambda_1_] = evaluate([lambda_1])

# 3. Analyze results (using NumPy arrays)
plt.hist(lambda_1_, bins=70)
```

The `evaluate()` function handles both graph and eager execution modes, providing consistent behavior:

```python
def evaluate(tensors):
    if tf.executing_eagerly():
        return tf.contrib.framework.nest.pack_sequence_as(
            tensors,
            [t.numpy() if tf.contrib.framework.is_tensor(t) else t
             for t in tf.contrib.framework.nest.flatten(tensors)])
    return sess.run(tensors)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:671-684](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:176-202]()

## MCMC Implementation

Markov Chain Monte Carlo (MCMC) is a key technique for sampling from posterior distributions. The codebase uses TFP's MCMC capabilities for Bayesian inference:

```python
# Define target distribution (posterior)
def target_log_prob_fn(x):
    # Implement log probability of the posterior
    return ...

# Set up the MCMC transition kernel
kernel = tfp.mcmc.HamiltonianMonteCarlo(
    target_log_prob_fn=target_log_prob_fn,
    step_size=0.1,
    num_leapfrog_steps=3)

# Run the chain
samples, kernel_results = tfp.mcmc.sample_chain(
    num_results=1000,
    current_state=initial_state,
    kernel=kernel,
    num_burnin_steps=300)

# Evaluate the samples
samples_ = evaluate(samples)
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:266-319]()

## Common Usage Patterns

### Creating Dependent Distributions

One common pattern is creating distributions whose parameters depend on other distributions:

```python
# Parameter comes from another distribution
parameter = tfd.Exponential(rate=1., name="poisson_param").sample()
# Use that parameter in a new distribution
rv_data_generator = tfd.Poisson(parameter, name="data_generator")
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:320-343]()

### Conditional Logic with Distributions

Another pattern implements conditional logic in probabilistic models:

```python
# Example: Switching between two parameters based on a condition
rv_lambda_deterministic = tfd.Deterministic(
    tf.gather([lambda_1.sample(), lambda_2.sample()],
              indices=tf.to_int32(tau.sample() >= idx)))
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:597-622]()

## Best Practices and Tips

1. **Session Management**:
   - Use the `reset_sess()` function to ensure clean TensorFlow state
   - Configure session options like GPU memory management appropriately

2. **Working with Both Modes**:
   - Always use the `evaluate()` function to handle both eager and graph modes
   - Follow the pattern of defining variables with standard names and evaluated versions with underscore suffix (`parameter` vs `parameter_`)

3. **Model Building**:
   - Build complex models incrementally
   - Test each component separately
   - Use meaningful names for distributions (`name="lambda_1"`)

4. **Debugging**:
   - For debugging complex models, eager mode is often easier
   - Use TensorFlow's debugging tools when necessary

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:227-253](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:168-185]()

---

This page has provided an overview of how TensorFlow Probability is used in the Probabilistic Programming and Bayesian Methods for Hackers codebase. For specific applications of these techniques to various problems, refer to the individual chapter documentation.

---

# Page: Chapter 1: Introduction to Bayesian Methods

# Chapter 1: Introduction to Bayesian Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter1_Introduction/README.md](Chapter1_Introduction/README.md)
- [Chapter2_MorePyMC/README.md](Chapter2_MorePyMC/README.md)
- [ExamplesFromChapters/Chapter1/SMS_behaviour.py](ExamplesFromChapters/Chapter1/SMS_behaviour.py)
- [ExamplesFromChapters/Chapter2/ABtesting.py](ExamplesFromChapters/Chapter2/ABtesting.py)
- [ExamplesFromChapters/Chapter2/FreqOfCheaters.py](ExamplesFromChapters/Chapter2/FreqOfCheaters.py)
- [ExamplesFromChapters/Chapter2/ORingFailure.py](ExamplesFromChapters/Chapter2/ORingFailure.py)
- [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py](ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py)
- [styles/custom.css](styles/custom.css)

</details>



## Purpose and Scope

This document covers the system components related to Chapter 1 of "Probabilistic Programming and Bayesian Methods for Hackers," which serves as an introduction to Bayesian methodology through computational techniques. This chapter establishes the foundational concepts of Bayesian inference and demonstrates practical implementation using probabilistic programming frameworks. 

For more advanced PyMC usage, see [Chapter 2: More PyMC](#5). For details about specific implementation frameworks like PyMC and TensorFlow Probability, see [Implementation Frameworks](#3).

Sources: [Chapter1_Introduction/README.md]()

## Conceptual Overview

Chapter 1 introduces Bayesian inference as an approach to statistical modeling that updates beliefs based on observed evidence. The chapter emphasizes a computational approach rather than focusing heavily on mathematical theory.

```mermaid
flowchart LR
    A["Prior Distribution P(θ)"] --> B["Likelihood Function P(data|θ)"]
    C["Observed Data"] --> B
    B --> D["Posterior Distribution P(θ|data)"]
    D --> E["Inference & Decisions"]
```

The chapter demonstrates how Bayesian inference differs from frequentist methods by treating parameters as random variables with probability distributions rather than fixed but unknown constants.

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:10-24]()

## SMS Behavior Analysis Example

The primary example in Chapter 1 is a changepoint detection model analyzing text message frequency. This example demonstrates how to identify when a person's texting behavior changed.

### Model Structure

```mermaid
flowchart TD
    A["SMS Count Data"] --> M["Bayesian Model"]
    
    subgraph M["Bayesian Model"]
        B["lambda_1 (Exponential Prior)"] --> D["lambda_ (Combined Rate)"]
        C["lambda_2 (Exponential Prior)"] --> D
        E["tau (Discrete Uniform Prior)"] --> D
        D --> F["Poisson Observation Model"]
    end
    
    M --> G["MCMC Sampling"]
    G --> H["Posterior Distributions"]
```

### Implementation Details

The SMS example uses PyMC to implement the model with:

1. Two rate parameters (`lambda_1` and `lambda_2`) with Exponential priors
2. A changepoint parameter (`tau`) with a Discrete Uniform prior
3. A deterministic function to combine the rates based on the changepoint time
4. A Poisson likelihood for modeling count data

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-28]()

#### Key Code Components

The SMS behavior analysis model is constructed with these primary components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Prior Distributions | Exponential priors for rate parameters | `lambda_1 = pm.Exponential("lambda_1", alpha)` <br> `lambda_2 = pm.Exponential("lambda_2", alpha)` |
| Changepoint Parameter | Discrete uniform distribution for the change time | `tau = pm.DiscreteUniform("tau", lower=0, upper=n_count_data)` |
| Rate Function | Deterministic function combining rates | `@pm.deterministic` decorator with function that switches between rates |
| Observation Model | Poisson likelihood for count data | `observation = pm.Poisson("obs", lambda_, value=count_data, observed=True)` |
| Model Construction | Combining all components | `model = pm.Model([observation, lambda_1, lambda_2, tau])` |
| Inference | MCMC sampling | `mcmc.sample(100000, 50000, 1)` |

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:10-28]()

## Probabilistic Programming Workflow

Chapter 1 introduces the general workflow for Bayesian modeling using probabilistic programming:

```mermaid
flowchart LR
    A["Define Prior Distributions"] --> B["Specify Model Structure"]
    B --> C["Connect to Observed Data"]
    C --> D["Create Model Object"]
    D --> E["Perform Inference (MCMC)"]
    E --> F["Analyze Posterior Distributions"]
```

This workflow is implemented across different probabilistic programming frameworks, including PyMC2, PyMC3, current PyMC, and TensorFlow Probability, with appropriate syntax adaptations for each framework.

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-28]()

## Implementation Frameworks

Chapter 1 is implemented across multiple probabilistic programming frameworks to accommodate different preferences and requirements:

```mermaid
flowchart TD
    A["Chapter 1: Introduction to Bayesian Methods"] --> B["Framework Implementations"]
    
    subgraph B["Framework Implementations"]
        C["PyMC2 Implementation"]
        D["PyMC3 Implementation"]
        E["Current PyMC Implementation"]
        F["TensorFlow Probability Implementation"]
    end
    
    B --> G["Common Components: SMS Example, Visualization, Posterior Analysis"]
```

Each implementation maintains the same conceptual model but adapts the syntax and features according to the specific framework. This approach allows readers to choose their preferred framework while learning the same fundamental concepts.

Sources: [Chapter1_Introduction/README.md]()

## Related Concepts from Other Chapters

While Chapter 1 focuses on the foundational aspects of Bayesian inference, it connects to more advanced topics covered in subsequent chapters:

| Chapter | Connection to Chapter 1 |
|---------|-------------------------|
| Chapter 2: More PyMC | Expands on the PyMC usage introduced in Chapter 1 with more advanced models |
| Chapter 3: MCMC | Explains the sampling methods used in Chapter 1's examples |
| Chapter 6: Priors | Elaborates on prior selection, which is introduced in Chapter 1's model |

Sources: [ExamplesFromChapters/Chapter2/ABtesting.py:1-39](), [ExamplesFromChapters/Chapter2/ORingFailure.py:1-32](), [ExamplesFromChapters/Chapter2/FreqOfCheaters.py:1-17]()

## Styling and Presentation

The chapter utilizes custom CSS styling and MathJax configuration to enhance readability and properly display mathematical notation:

- Custom fonts (Computer Modern) for improved readability
- Cell width and margin settings for better layout
- MathJax configuration for mathematical expressions
- Custom styling for headers, text, and code cells

Sources: [styles/custom.css:1-76]()

## Conclusion

Chapter 1 establishes the foundation for Bayesian thinking through computational methods rather than mathematical formalism. By introducing a concrete example (SMS behavior analysis) and implementing it across multiple frameworks, the chapter provides a practical entry point for understanding Bayesian inference and probabilistic programming.

The concepts introduced here are expanded upon in subsequent chapters, building towards more complex models and applications while maintaining the practical, code-first approach that characterizes the entire book.

---

# Page: Chapter 2: More PyMC

# Chapter 2: More PyMC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb)
- [Chapter2_MorePyMC/daft_plot.py](Chapter2_MorePyMC/daft_plot.py)
- [Chapter2_MorePyMC/separation_plot.py](Chapter2_MorePyMC/separation_plot.py)
- [Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb)

</details>



This page introduces more advanced PyMC syntax and concepts, building on the basics covered in Chapter 1. It explains how to work with PyMC's model context, various types of variables, integrating Theano operations, including observations in models, and developing Bayesian modeling approaches. For fundamental PyMC concepts, see [Chapter 1: Introduction to Bayesian Methods](#4).

## Model Context in PyMC3

In PyMC3, variables are defined and managed within a `Model` context. This context-based approach provides a clean way to organize variables and their relationships.

```mermaid
flowchart TB
    subgraph "PyMC Model Context"
        M["with pm.Model() as model:"]
        V1["parameter = pm.Exponential(...)"]
        V2["data_generator = pm.Poisson(...)"]
        V3["observed_data = pm.Poisson(..., observed=data)"]
        
        M --> V1
        M --> V2
        M --> V3
    end
    
    subgraph "Outside Context"
        access["Access variables outside context"]
        create["Cannot create new model variables"]
    end
    
    V1 --> access
    V2 --> access
    V3 --> access
```

### Creating and Using Model Contexts

Models in PyMC3 are created using Python's context manager syntax (`with` statement). All variables created within this context are automatically assigned to the model.

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

You can continue working with the same model by using the model object in another context:

```python
with model:
    data_plus_one = data_generator + 1
```

Variables assigned to a model have their own names, which are used for reference in sampling and posterior analysis:

```python
with pm.Model() as model:
    theta = pm.Exponential("theta", 2.0)
    data_generator = pm.Poisson("data_generator", theta)
```

Variables can be examined outside the model context once they've been defined, but new variables must be created within the model context.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:22-71](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:106-107]()

## PyMC3 Variables

PyMC3 deals with two types of programming variables: stochastic and deterministic.

```mermaid
flowchart TB
    subgraph "PyMC3 Variable Types"
        SV["Stochastic Variables"]
        DV["Deterministic Variables"]
        
        SV --> |"Examples"| S1["pm.Poisson(...)"]
        SV --> |"Examples"| S2["pm.DiscreteUniform(...)"]
        SV --> |"Examples"| S3["pm.Exponential(...)"]
        
        DV --> |"Examples"| D1["pm.Deterministic(...)"]
        DV --> |"Examples"| D2["lambda_1 + lambda_2"]
        DV --> |"Examples"| D3["pm.math.switch(...)"]
    end
    
    SV --> |"Has randomness\neven with known\nparameters"| uncertainty["Inherent Uncertainty"]
    DV --> |"No randomness\nwhen parameters\nknown"| certainty["Deterministic Output"]
```

### Test Values

All PyMC3 variables have an initial value called a `test_value`, which is used as the starting point for sampling if no other start is specified:

```python
print("parameter.tag.test_value =", parameter.tag.test_value)
print("data_generator.tag.test_value =", data_generator.tag.test_value)
print("data_plus_one.tag.test_value =", data_plus_one.tag.test_value)
```

This initial state can be changed at variable creation by specifying a value for the `testval` parameter:

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0, testval=0.5)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:169-227]()

### Stochastic Variables

Stochastic variables are variables that remain random even if you know all their parameter values. They're initialized with a `name` argument and additional parameters specific to their distribution:

```python
some_variable = pm.DiscreteUniform("discrete_uni_var", 0, 4)
```

For multivariable problems, the `shape` keyword can create arrays of independent stochastic variables:

```python
betas = pm.Uniform("betas", 0, 1, shape=N)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:235-263]()

### Deterministic Variables

Deterministic variables are completely determined by their inputs - they have no randomness if their inputs are known. They can be created explicitly or implicitly:

Explicit creation:
```python
deterministic_variable = pm.Deterministic("deterministic variable", some_function_of_variables)
```

Implicit creation (through basic operations):
```python
new_deterministic_variable = lambda_1 + lambda_2
```

An example from the text message model:
```python
lambda_ = pm.math.switch(tau >= idx, lambda_1, lambda_2)
```

This creates a deterministic variable that switches between `lambda_1` and `lambda_2` based on the value of `tau`.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:271-359]()

## Theano Integration in PyMC3

PyMC3 uses the Theano framework for computational efficiency. Unlike NumPy, which immediately executes computations, Theano builds a computational graph first and executes it later.

```mermaid
flowchart LR
    subgraph "Theano in PyMC3"
        TT["Theano Tensors"]
        CG["Compute Graph"]
        LE["Lazy Evaluation"]
        OPT["Optimization"]
        GRAD["Auto-differentiation"]
    end
    
    TT --> CG
    CG --> LE
    CG --> OPT
    CG --> GRAD
    
    subgraph "Applications"
        StackTensors["tt.stack([p1, p2])"]
        Switch["pm.math.switch(...)"]
        Operations["Math Operations"]
    end
```

Theano allows PyMC3 to:
1. Build computational graphs instead of immediately executing operations
2. Perform mathematical optimizations on these graphs
3. Compute gradients automatically (for MCMC methods)
4. Compile to C or GPU code for speed

Example of using Theano in PyMC3:
```python
import theano.tensor as tt

with pm.Model() as theano_test:
    p1 = pm.Uniform("p", 0, 1)
    p2 = 1 - p1
    p = tt.stack([p1, p2])
    
    assignment = pm.Categorical("assignment", p)
```

Here, `tt.stack()` combines two separate Theano variables into a vector that can be used by the `Categorical` variable.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:365-406]()

## Including Observations in the Model

To incorporate data into PyMC3 models, we use the `observed` parameter when defining stochastic variables. This fixes the variable's value to the given data:

```python
data = np.array([10, 5])
with model:
    fixed_variable = pm.Poisson("fxd", 1, observed=data)
```

For the text message example from Chapter 1, we incorporate the observed data as follows:

```python
data = np.array([10, 25, 15, 20, 35])
with model:
    obs = pm.Poisson("obs", lambda_, observed=data)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:457-511]()

## Bayesian Modeling Approach

A good starting approach to Bayesian modeling is to think about how your data might have been generated. This "data generation story" helps structure your model.

```mermaid
flowchart TD
    subgraph "Data Generation Story"
        direction TB
        Q1["What random variable best describes the data?"]
        Q2["What parameters does this distribution need?"]
        Q3["Do we know these parameters?"]
        Q4["What distributions describe these parameters?"]
        Q5["What are good priors for hyperparameters?"]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 -->|"No"| Q4
        Q4 --> Q5
    end
    
    subgraph "SMS Example Model"
        SMS_Count["SMS count data: Poisson"]
        Lambda["λ parameter: Changes over time"]
        Switch["Switchpoint τ: When behavior changes"]
        Lambda1["λ₁: Exponential prior"]
        Lambda2["λ₂: Exponential prior"]
        Tau["τ: DiscreteUniform prior"]
        
        SMS_Count --> Lambda
        Lambda --> Switch
        Switch --> Lambda1
        Switch --> Lambda2
        Switch --> Tau
    end
```

### Directed Acyclic Graph (DAG) Representation

The text message example can be visualized as a directed acyclic graph:

```mermaid
graph TD
    subgraph "Text Message Model DAG"
        alpha["α (rate parameter)"]
        tau["τ (switchpoint)"]
        lambda1["λ₁ (rate before switch)"]
        lambda2["λ₂ (rate after switch)"]
        lambda["λ (actual rate used)"]
        obs["Observed SMS counts"]
        
        alpha --> lambda1
        alpha --> lambda2
        tau --> lambda
        lambda1 --> lambda
        lambda2 --> lambda
        lambda --> obs
    end
```

This diagram shows that:
1. `α` is a hyperparameter that influences both `λ₁` and `λ₂`
2. The actual rate `λ` depends on both the switchpoint `τ` and the two rate parameters
3. The observed data depends on `λ`

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:517-545](), [Chapter2_MorePyMC/daft_plot.py:1-31]()

### Creating New Datasets by Retelling the Story

We can generate synthetic data by following the data generation story in reverse:

1. Sample a switchpoint from a Discrete Uniform distribution:
   ```python
   tau = np.random.randint(0, 80)
   ```

2. Draw λ₁ and λ₂ from an Exponential distribution:
   ```python
   alpha = 1./20.
   lambda_1, lambda_2 = np.random.exponential(scale=1/alpha, size=2)
   ```

3. Generate text message counts from Poisson distributions with appropriate rates:
   ```python
   data = np.r_[stats.poisson.rvs(mu=lambda_1, size=tau), 
               stats.poisson.rvs(mu=lambda_2, size=80-tau)]
   ```

This process allows us to create artificial datasets that follow our model assumptions, which can be useful for model validation and simulation studies.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:551-631]()

## Visualizing Model Results

PyMC3 provides various visualization tools for assessing model fit and exploring posterior distributions.

### Separation Plots

Separation plots are useful for visualizing the fit of binary classification models:

```python
from separation_plot import separation_plot
separation_plot(predictions, actual_outcomes)
```

This visualization sorts predictions from lowest to highest and shows the actual outcomes, helping to assess model calibration.

Sources: [Chapter2_MorePyMC/separation_plot.py:1-53]()

## Summary

Chapter 2 builds on the PyMC foundations by:
1. Explaining model contexts and variable management
2. Distinguishing between stochastic and deterministic variables
3. Introducing Theano integration for computational efficiency
4. Showing how to incorporate observations into models
5. Presenting a framework for developing Bayesian models as data generation stories
6. Demonstrating how to visualize and assess model results

This knowledge enables more complex and expressive probabilistic programming with PyMC3.

---

# Page: Chapter 3: Opening the Black Box of MCMC

# Chapter 3: Opening the Black Box of MCMC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC2.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC2.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb)
- [Chapter3_MCMC/data/github_data.csv](Chapter3_MCMC/data/github_data.csv)
- [Chapter3_MCMC/github_pull.py](Chapter3_MCMC/github_pull.py)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb)
- [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb)
- [Chapter7_BayesianMachineLearning/auc.py](Chapter7_BayesianMachineLearning/auc.py)
- [sandbox/Chapter10_/github_datapull.py](sandbox/Chapter10_/github_datapull.py)

</details>



## Purpose and Scope

This chapter explores the inner workings of Markov Chain Monte Carlo (MCMC) methods, which form the computational backbone of Bayesian inference in probabilistic programming. While previous chapters used MCMC techniques without diving into the mechanics, this chapter provides insights into how MCMC algorithms actually work and why they're useful for approximating posterior distributions. Understanding these concepts helps practitioners diagnose convergence issues, interpret results correctly, and understand why we obtain thousands of samples as a solution rather than a point estimate.

## The Bayesian Landscape

When we set up a Bayesian inference problem with multiple unknown parameters, we create a multidimensional space where the prior probability distributions live. This space has an additional dimension representing the probability density at each point.

```mermaid
flowchart TD
    A["Prior Distribution Space"] --> B["Bayesian Landscape"]
    C["Parameter Values"] --> B
    B --> D["Posterior Distribution"]
    E["Data"] --> D
    F["Likelihood Function"] --> D
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:18-36](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:22-32]()

For example, with two unknown parameters p1 and p2 with uniform priors from 0 to 5, the space is a 5×5 square with a flat probability surface (representing equal probability throughout). When data is incorporated through Bayes' rule, this landscape is transformed into the posterior distribution, which often has complex shapes that can't be directly sampled or analytically computed.

### The Challenge of Bayesian Computation

```mermaid
flowchart TD
    A["Bayesian Inference Challenge"] --> B["Direct Integration\n(Analytically Intractable)"]
    A --> C["Grid Approximation\n(Computationally Expensive)"]
    A --> D["MCMC Methods\n(Computationally Efficient)"]
    
    D --> E["Metropolis Algorithm"]
    D --> F["Hamiltonian Monte Carlo"]
    D --> G["No-U-Turn Sampler\n(NUTS)"]
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:18-36](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:22-32]()

The challenge in Bayesian inference is efficiently computing or estimating the posterior distribution. Direct analytical solutions are rarely possible for real-world problems, especially with many parameters. Grid approximation becomes computationally infeasible as dimensions increase. This is where MCMC methods come in - they efficiently sample from complex posterior distributions.

## Understanding MCMC

MCMC stands for Markov Chain Monte Carlo, where:
- Monte Carlo: Using random sampling to approximate numerical results
- Markov Chain: A sequence of random states where each state depends only on the previous state

MCMC methods generate samples from the posterior distribution by constructing a Markov chain that has the target posterior as its equilibrium distribution.

```mermaid
flowchart LR
    A["Initial Position"] --> B["Propose Move"]
    B --> C["Accept/Reject Move"]
    C --> D["Record Position"]
    D --> B
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:37-150](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:33-120]()

The key insight of MCMC is that we can "walk around" the parameter space in a way that guarantees we'll visit regions proportional to their posterior probability. By recording the path of this walk, we collect samples that represent the posterior distribution. 

### The Metropolis Algorithm

The Metropolis algorithm is one of the simplest and most fundamental MCMC methods:

```mermaid
flowchart TD
    A["Current Position θ"] --> B["Generate Proposal θ*\nfrom Symmetric Distribution"]
    B --> C{"Calculate Acceptance Ratio\nα = min(1, p(θ*|data)/p(θ|data))"}
    C -->|"Random Number < α"| D["Accept: Move to θ*"]
    C -->|"Random Number > α"| E["Reject: Stay at θ"]
    D --> F["Record New Position"]
    E --> F
    F --> A
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:151-260](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:121-200]()

The algorithm works as follows:
1. Start at a random position in parameter space
2. Propose a new position by adding random noise
3. Calculate how likely the new position is compared to the current position
4. Accept the move with probability proportional to this likelihood ratio
5. Record the position and repeat

This approach ensures that the algorithm:
- Explores the entire parameter space
- Spends more time in high-probability regions
- Eventually converges to sampling from the target posterior

## MCMC in PyMC

PyMC implements several sophisticated MCMC variants with the No-U-Turn Sampler (NUTS) being the default. Here's how the MCMC implementation relates to the overall PyMC architecture:

```mermaid
graph TD
    A["PyMC Model Definition"] --> B["MCMC Sampling"]
    B --> C["Model Fitting"]
    B --> D["Convergence Diagnostics"]
    
    B1["MCMC Sampling Methods in PyMC"] --> B11["NUTS\n(Default)"]
    B1 --> B12["Metropolis"]
    B1 --> B13["Slice Sampler"]
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:261-400](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:201-300]()

In PyMC, the MCMC sampling process typically follows these steps:

1. Define your model with priors, likelihood, and observed data
2. Initialize the sampler
3. Run the sampler to collect samples
4. Check diagnostics for convergence
5. Analyze the posterior samples

Example workflow:
```python
with pm.Model() as model:
    # Define priors
    parameter = pm.Normal('parameter', mu=0, sigma=10)
    
    # Define likelihood
    likelihood = pm.Normal('likelihood', mu=parameter, sigma=1, observed=data)
    
    # Run MCMC
    trace = pm.sample(1000, tune=1000)
    
    # Check convergence
    pm.summary(trace)
    
    # Analyze posterior
    pm.plot_posterior(trace)
```

## Diagnosing MCMC Convergence

A critical aspect of MCMC is determining whether the chain has "converged" to the target distribution. Several diagnostics are used:

```mermaid
flowchart TD
    A["MCMC Convergence Diagnostics"] --> B["Trace Plots"]
    A --> C["Gelman-Rubin Statistic\n(R-hat)"]
    A --> D["Effective Sample Size\n(ESS)"]
    A --> E["Auto-correlation Plots"]
    
    B --> F["Visual inspection of mixing\nand stationarity"]
    C --> G["R-hat close to 1.0\nindicates convergence"]
    D --> H["Higher ESS means better\nposterior approximation"]
    E --> I["Quickly decreasing auto-correlation\nindicates good mixing"]
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:401-500](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:301-400]()

### Common MCMC Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Poor convergence | High R-hat, unstable trace plots | Increase tuning iterations, reparameterize model |
| Low effective sample size | High autocorrelation | Increase number of samples, use better proposal distribution |
| Divergences | Warning messages from sampler | Reparameterize model, use more informative priors |
| Multimodal posterior | Multiple "islands" in trace plot | Try multiple chains with different starting points |

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:501-600](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:401-500]()

## MCMC Implementations Across PyMC Versions

PyMC has evolved over time, with different MCMC implementations in different versions:

```mermaid
timeline
    title "PyMC Evolution and MCMC Implementations"
    section PyMC2
        "MCMC" : "Metropolis, Slice, Adaptive Metropolis"
    section PyMC3
        "MCMC" : "NUTS as default, Metropolis, Slice"
        "Variational Inference" : "ADVI"
    section PyMC (current)
        "MCMC" : "NUTS as default, Metropolis, Slice"
        "Variational Inference" : "Improved ADVI"
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:1-17](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:1-21](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC2.ipynb:1-16]()

## Why We Need Multiple Samples

MCMC methods return thousands of samples rather than a single point estimate because:

1. **Parameter Uncertainty**: Samples represent the full posterior distribution, showing uncertainty
2. **Derived Quantities**: Samples allow calculation of derived quantities and their uncertainties
3. **Model Checking**: Multiple samples facilitate posterior predictive checks
4. **Decision Making**: Full distribution enables better decision-making under uncertainty

```mermaid
graph TD
    A["MCMC Posterior Samples"] --> B["Parameter Estimation\n(Mean, Median, Mode)"]
    A --> C["Uncertainty Quantification\n(Credible Intervals)"]
    A --> D["Posterior Predictive Checks"]
    A --> E["Hypothesis Testing"]
    
    classDef default font-size:14px;
```

Sources: [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:22-36](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC3.ipynb:22-32]()

## Conclusion

MCMC methods are essential tools for Bayesian inference in complex probabilistic models. By understanding how MCMC works, practitioners can better diagnose sampling issues, interpret results correctly, and build more robust models. The PyMC library provides efficient implementations of advanced MCMC methods like NUTS, making sophisticated Bayesian modeling accessible to Python users.

---

# Page: Chapter 4: The Greatest Theorem Never Told

# Chapter 4: The Greatest Theorem Never Told

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC2.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC2.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC3.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC3.ipynb)

</details>



## Purpose and Scope

This document provides technical documentation for Chapter 4 of the "Probabilistic Programming and Bayesian Methods for Hackers" repository. The chapter focuses on the Law of Large Numbers (LLN), a fundamental statistical theorem that underpins many Bayesian computational methods. This page explains the theoretical concepts, implementation approaches across different frameworks (PyMC and TensorFlow Probability), and practical applications demonstrated in the chapter.

For information about MCMC methods, see [Chapter 3: Opening the Black Box of MCMC](#6). For applications of Bayesian decision theory that build on these concepts, see [Chapter 5: Loss Functions](#8).

## Theoretical Foundation: The Law of Large Numbers

The Law of Large Numbers (LLN) represents a cornerstone theorem in probability theory that demonstrates how the average of many independent observations of a random variable converges to its expected value as the number of observations increases.

```mermaid
flowchart TB
    subgraph "Law of Large Numbers Concept"
        A["Sample Mean (x̄ₙ)"] -->|"n → ∞"| B["Expected Value (μ)"]
        C["Variance of Estimate"] -->|"decreases with n"| D["More Precise Inference"]
    end
    
    subgraph "Applications in Bayesian Methods"
        E["Monte Carlo Integration"] 
        F["Expectation Approximation"]
        G["Posterior Sampling"]
    end
    
    B --> E
    B --> F
    B --> G
```

The chapter presents two main variants:

1. **Weak Law of Large Numbers (WLLN)**: States that the sample average converges in probability to the expected value
2. **Strong Law of Large Numbers (SLLN)**: States that the sample average converges almost surely to the expected value

These concepts are foundational for understanding Monte Carlo methods, which are computational techniques that use repeated random sampling to obtain numerical results.

## Implementation in Probabilistic Programming

Chapter 4 demonstrates how the Law of Large Numbers is implemented and leveraged in probabilistic programming frameworks. Different implementations are provided across PyMC and TensorFlow Probability (TFP).

```mermaid
flowchart LR
    subgraph "Implementation Patterns"
        A["Random Sample Generation"]
        B["Aggregation Functions"]
        C["Convergence Evaluation"]
    end
    
    subgraph "Framework Components"
        D["PyMC Sampling Methods"]
        E["TFP Distribution Objects"]
        F["NumPy/SciPy Statistical Tools"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> E
    B --> F
    C --> F
```

### PyMC Implementation

In PyMC implementations, the Law of Large Numbers is demonstrated through:

1. Generating samples from probability distributions
2. Calculating sample means and variances
3. Showing convergence as sample size increases
4. Visualizing how estimates become more precise with larger samples

The chapter uses PyMC's random variable objects and sampling methods to demonstrate these principles in action.

### TensorFlow Probability Implementation

The TFP implementation follows similar patterns but leverages TensorFlow's computational graph approach:

1. Using TFP distribution objects to generate samples
2. Utilizing TensorFlow operations for efficient aggregation
3. Demonstrating convergence in a vectorized manner
4. Taking advantage of GPU acceleration for large sample calculations

## Practical Applications

The chapter demonstrates several practical applications of the Law of Large Numbers in Bayesian inference:

### Monte Carlo Integration

```mermaid
flowchart TD
    subgraph "Monte Carlo Integration Process"
        A["Define Target Function f(x)"]
        B["Generate Random Samples"]
        C["Evaluate Function at Samples"]
        D["Calculate Sample Average"]
        E["Estimate Integral Value"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Error Analysis"
        F["Error Decreases at Rate O(1/√n)"]
        G["Confidence Intervals Shrink"]
    end
    
    D --> F
    F --> G
```

### Importance Sampling

The chapter covers importance sampling as an extension of basic Monte Carlo methods:

1. Sampling from a proposal distribution instead of the target distribution
2. Weighting samples to account for the difference between distributions
3. Demonstrating how this can be more efficient for certain problems

### Convergence Diagnostics

Chapter 4 also introduces methods to evaluate when "enough" samples have been collected:

1. Monitoring the running mean
2. Calculating effective sample size
3. Assessing Monte Carlo error

## Connection to Bayesian Inference

```mermaid
flowchart LR
    subgraph "Bayesian Workflow"
        A["Define Model"]
        B["Sample from Posterior"]
        C["Calculate Expectations"]
        D["Make Decisions"]
    end
    
    subgraph "LLN Applications"
        E["Posterior Sampling"]
        F["Expectation Estimation"]
        G["Uncertainty Quantification"]
    end
    
    A --> B
    B --> C
    C --> D
    
    B --- E
    C --- F
    D --- G
```

The chapter demonstrates how the Law of Large Numbers underpins computational Bayesian methods by:

1. Enabling posterior approximation through sampling
2. Providing theoretical guarantees for Monte Carlo methods
3. Establishing convergence rates for expectation estimates
4. Forming the foundation for more complex sampling methods like MCMC

## Technical Implementation Details

### Random Number Generation

The implementations leverage random number generators from both PyMC and TFP to create samples from various probability distributions:

1. Uniform distributions
2. Normal distributions
3. More complex distributions like Beta and Gamma

### Demonstration of Convergence

Both implementations include code to demonstrate convergence by:

1. Generating increasingly large sample sizes
2. Computing running means
3. Visualizing convergence through plots
4. Calculating error bounds based on sample variance

## Summary

Chapter 4 provides a thorough technical exploration of the Law of Large Numbers and its central role in computational Bayesian methods. It bridges theoretical statistical concepts with practical implementation approaches in multiple probabilistic programming frameworks. The chapter forms a crucial link between the MCMC methods introduced in [Chapter 3](#6) and the decision theory concepts developed in [Chapter 5](#8).

---

# Page: Chapter 5: Loss Functions

# Chapter 5: Loss Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb)
- [Chapter5_LossFunctions/DarkWorldsMetric.py](Chapter5_LossFunctions/DarkWorldsMetric.py)
- [Chapter5_LossFunctions/draw_sky2.py](Chapter5_LossFunctions/draw_sky2.py)

</details>



This chapter explores loss functions in the context of Bayesian inference and decision theory. Loss functions provide a framework for quantifying the consequences of estimation errors, going beyond simple accuracy metrics. By focusing on outcomes rather than just precision, loss functions help create estimates that are optimized for specific applications.

## 1. Introduction to Loss Functions

Statisticians traditionally measure loss rather than gain, considering wins as "negative losses." The key insight isn't just that they measure loss, but *how* they measure it.

Consider this example from the chapter:

> A meteorologist predicts with 95% confidence that the probability of a hurricane *not* striking is between 99% - 100%. Despite this precise estimate, the hurricane strikes and floods the city.

This example illustrates the problem with focusing solely on accuracy. Although the prediction was technically precise, it failed to account for the severe consequences of being wrong. As Nassim Taleb says, "I would rather be vaguely right than very wrong."

Loss functions address this by formalizing how we evaluate the consequences of estimation errors.

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:15-28]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:15-22]()

## 2. Defining Loss Functions

A loss function is a function of the true parameter and an estimate of that parameter:

$$L(\theta, \hat{\theta}) = f(\theta, \hat{\theta})$$

The larger the loss, the worse the estimate is according to the loss function. Below are common loss functions:

| Loss Function | Formula | Description |
|---------------|---------|-------------|
| Squared-error | $L(\theta, \hat{\theta}) = (\theta - \hat{\theta})^2$ | Common in regression; emphasizes large errors |
| Absolute-loss | $L(\theta, \hat{\theta}) = |\theta - \hat{\theta}|$ | More robust to outliers than squared-error |
| Zero-one loss | $L(\theta, \hat{\theta}) = \mathbb{1}_{\hat{\theta} \neq \theta}$ | Used in classification; 1 if wrong, 0 if right |
| Log-loss | $L(\theta, \hat{\theta}) = -\theta\log(\hat{\theta}) - (1-\theta)\log(1-\hat{\theta})$ | Used in binary classification |

The choice of loss function significantly affects the resulting estimate and should reflect the specific consequences of errors in your application.

```mermaid
flowchart LR
    subgraph "Loss Function Behavior"
        T["True Value θ"] --> |"Compare"| E["Estimate θ̂"]
        E --> L["Loss Function L(θ,θ̂)"]
        L --> |"Squared Error"| SE["(θ-θ̂)²"]
        L --> |"Absolute Error"| AE["|θ-θ̂|"]
        L --> |"Zero-one"| ZO["1 if θ≠θ̂, 0 otherwise"]
        L --> |"Custom"| CL["Application-specific loss"]
    end
```

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:29-94]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:28-88]()

## 3. Custom Loss Functions

One of the most powerful aspects of loss functions is that they can be customized for specific applications. With modern computing power, we're no longer constrained by mathematical convenience.

Examples of custom loss functions include:

1. **Asymmetric squared-error loss**: Penalizes underestimates more than overestimates (or vice versa)
   ```
   L(θ, θ̂) = {
       (θ - θ̂)² if θ̂ < θ
       c(θ - θ̂)² if θ̂ ≥ θ, where 0 < c < 1
   }
   ```

2. **Confidence-oriented loss**: Emphasizes estimates closer to 0 or 1 for probability parameters
   ```
   L(θ, θ̂) = |θ - θ̂|/(θ(1-θ))
   ```

3. **Bounded loss**: Reflects indifference to sufficiently large errors
   ```
   L(θ, θ̂) = 1 - exp(-(θ - θ̂)²)
   ```

4. **Programmatic complex loss**: Implemented directly as code
   ```python
   def loss(true_value, estimate):
       if estimate*true_value > 0:
           return abs(estimate - true_value)
       else:
           return abs(estimate)*(estimate - true_value)**2
   ```

Weather forecasters provide a practical example of custom loss functions. They slightly exaggerate the probability of rain when it's unlikely to occur because people tend to notice the failure to predict rain more than false alarms.

```mermaid
graph TD
    subgraph "Custom Loss Function Design Process"
        A["Identify Consequences"] --> B["Map Consequences to Mathematical Form"]
        B --> C["Implement Loss Function"]
        C --> D["Test with Simulated Data"]
        D --> E["Refine Function"]
        E -->|"Iterate"| B
    end
```

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:46-94]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:39-88]()

## 4. Expected Loss in Bayesian Analysis

In Bayesian inference, the unknown parameter θ is treated as a random variable with a posterior distribution. Since we're uncertain about the true value, we calculate the *expected loss* over the posterior distribution:

$$l(\hat{\theta}) = E_{\theta}[L(\theta, \hat{\theta})]$$

This is also known as the *risk* of estimate θ̂. Calculating this expected loss:

1. Draw samples θᵢ from the posterior distribution P(θ|X)
2. For each sample, calculate the loss L(θᵢ, θ̂)
3. Compute the average loss across all samples

Mathematically, using the Law of Large Numbers:

$$\frac{1}{N} \sum_{i=1}^N L(\theta_i, \hat{\theta}) \approx E_{\theta}[L(\theta, \hat{\theta})] = l(\hat{\theta})$$

This approach uses more information from the posterior distribution than point estimates like MAP (Maximum A Posteriori), which only use the mode of the distribution and ignore its shape.

```mermaid
flowchart LR
    subgraph "Expected Loss Calculation"
        P["Posterior Distribution P(θ|X)"] --> S["Sample θ₁,θ₂,...,θₙ"]
        S --> LC["Calculate Loss for Each Sample L(θᵢ,θ̂)"]
        LC --> EL["Average Losses to Get Expected Loss"]
        EL --> OE["Choose Estimate θ̂ That Minimizes Expected Loss"]
    end
```

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:95-121]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:94-116]()

## 5. The Price is Right Example

The chapter includes a practical example of optimizing bids for the Showcase round on "The Price is Right" game show. This example demonstrates how to apply loss functions to real-world decision problems.

### Game Rules:
1. Two contestants bid on a unique suite of prizes
2. If a bid exceeds the actual price, the contestant is disqualified
3. The contestant with the closest bid under the actual price wins
4. If a bid is within $250 of the actual price, the contestant wins both prize suites

The goal is to optimize the bid based on uncertainty about the true prices of items.

### Bayesian Approach:
1. Model prior beliefs about prize values using normal distributions
2. Create a probabilistic model of the showcase total price
3. Design a loss function that incorporates the game's rules
4. Minimize expected loss to find the optimal bid

In the example, priors for individual prizes are:
- Snowblower: Normal(3000, 500)
- Trip to Toronto: Normal(12000, 3000)

The model uses PyMC to perform inference on the true price distribution.

```mermaid
graph TD
    subgraph "Price is Right Bidding Strategy"
        A["Prior Beliefs About Prize Values"] --> B["Posterior Distribution of True Price"]
        B --> C["Custom Loss Function Based on Game Rules"]
        C --> D["Calculate Expected Loss for Different Bids"]
        D --> E["Choose Bid with Minimum Expected Loss"]
    end
```

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:122-177]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:121-170]()

## 6. Implementation with PyMC

The chapter demonstrates using PyMC (both PyMC2 and PyMC3 versions) to implement the Bayesian models and calculate expected losses. The example creates models for estimating the true price of the prize showcase and optimizing bids.

The Price is Right example uses the following basic implementation pattern:

1. Define the model structure
2. Set prior distributions for parameters
3. Sample from the posterior distribution
4. Define a custom loss function
5. Calculate expected loss for various estimates
6. Select the estimate with minimum expected loss

The exact implementation details differ between PyMC2 and PyMC3 due to syntactic differences between the libraries, but the underlying approach remains the same.

```mermaid
flowchart TB
    subgraph "PyMC Implementation Flow"
        A["Define Probabilistic Model"] --> B["Set Prior Distributions"]
        B --> C["Sample from Posterior Distribution"]
        C --> D["Define Custom Loss Function"]
        D --> E["Calculate Expected Loss for Different Estimates"]
        E --> F["Select Optimal Estimate"]
    end
```

This computational approach to decision theory allows practitioners to go beyond simple parameter estimation to making decisions optimized for their specific context and consequences.

Sources:
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC3.ipynb:178-300]()
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC2.ipynb:170-300]()

## 7. Additional Tools

The chapter includes supporting modules like `DarkWorldsMetric.py` and `draw_sky2.py` that provide functionality related to a dark matter detection example. These tools help visualize and evaluate astronomical data, particularly for identifying dark matter halos based on galaxy observations.

### DarkWorldsMetric

This module calculates evaluation metrics for predicting dark matter halo positions. It computes:

1. Radial distance between predicted and true halo positions
2. Angular alignment of predictions
3. A weighted combination of these metrics as a final score

Key functions include:
- `calc_delta_r`: Computes scalar distances between predicted and true halo centers
- `calc_theta`: Calculates angles between predicted and true positions
- `main_score`: Evaluates overall prediction quality

### Draw Sky

The `draw_sky2.py` module provides visualization capabilities for astronomical data, helping to visualize galaxies and their elliptical shapes which are distorted by gravitational lensing from dark matter halos.

```mermaid
graph TD
    subgraph "Dark Matter Analysis Tools"
        A["Simulated Galaxy Data"] --> B["draw_sky Function"]
        B --> C["Visualization of Galaxy Shapes"]
        A --> D["DarkWorldsMetric"]
        D --> E["Evaluation of Halo Position Predictions"]
        E --> F["Radial Distance Score"]
        E --> G["Angular Alignment Score"]
        F --> H["Combined Metric"]
        G --> H
    end
```

Sources:
- [Chapter5_LossFunctions/DarkWorldsMetric.py:1-433]()
- [Chapter5_LossFunctions/draw_sky2.py:1-22]()

## Summary

Chapter 5 demonstrates how loss functions provide a framework for moving beyond simple accuracy metrics to making decisions optimized for specific outcomes. Key takeaways include:

1. Loss functions quantify the consequences of estimation errors
2. Custom loss functions can be designed for specific applications
3. Bayesian expected loss incorporates uncertainty from the posterior distribution
4. Optimal decisions minimize expected loss, not just estimation error
5. Practical applications include game shows, weather forecasting, and astronomical analysis

This approach exemplifies how Bayesian methods can be applied to real-world decision problems, creating estimates that are optimized for their intended use rather than just statistical accuracy.

---

# Page: Chapter 6: Getting our Prior-ities Straight

# Chapter 6: Getting our Prior-ities Straight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter6_Priorities/other_strats.py](Chapter6_Priorities/other_strats.py)

</details>



## Purpose and Scope

This chapter focuses on the critical role of prior distributions in Bayesian modeling and explores different approaches to prior selection. It builds upon the concepts introduced in [Chapter 5: Loss Functions](#8) and demonstrates how thoughtful selection of priors can significantly impact model performance and inference. The chapter uses the Multi-Armed Bandit problem as a practical case study to illustrate these concepts.

For information about applying Bayesian methods to machine learning problems, see [Chapter 7: Bayesian Machine Learning](#10).

## The Importance of Priors in Bayesian Modeling

In Bayesian statistics, the prior distribution represents our beliefs about parameters before observing any data. Prior selection is not merely a mathematical formality but a fundamental aspect that affects posterior inference, decision-making, and model performance.

This chapter explores:
- The philosophical and mathematical foundations of priors
- Different types of priors (informative, uninformative, weakly informative)
- Methods for selecting appropriate priors based on domain knowledge
- The impact of prior selection on posterior distributions and decision-making
- Practical strategies for implementing priors in probabilistic programming

```mermaid
flowchart LR
    subgraph "Prior Selection Process"
        A["Domain Knowledge"] --> B["Prior Formulation"]
        B --> C["Model Implementation"]
        C --> D["Posterior Inference"]
        D --> E["Decision Making"]
        E --> F["Model Evaluation"]
        F --> |"Refine"| B
    end
```

Sources: [Chapter6_Priorities/other_strats.py:66-101]()

## The Multi-Armed Bandit Problem

The Multi-Armed Bandit problem serves as an excellent case study for understanding the importance of priors. This problem involves a decision-maker who must choose between multiple options (arms) with unknown reward probabilities, balancing exploration (learning about the arms) and exploitation (selecting the best-known arm).

```mermaid
flowchart TD
    subgraph "Multi-Armed Bandit Framework"
        A["Agent"] --> B["Choose Arm"]
        B --> C["Receive Reward"]
        C --> D["Update Beliefs"]
        D --> B
    end

    subgraph "Bayesian Approach"
        E["Prior Distribution\nBeta(1,1)"] --> F["Observe Outcome"]
        F --> G["Update to Posterior\nBeta(1+wins, 1+trials-wins)"]
        G --> H["Make Decision Based on Posterior"]
        H --> F
    end
```

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Implementation Architecture

The chapter implements various strategies for the Multi-Armed Bandit problem, centered around a `GeneralBanditStrat` class that serves as the framework for testing different decision strategies.

```mermaid
classDiagram
    class GeneralBanditStrat {
        +bandits
        +wins[]
        +trials[]
        +N
        +choices[]
        +score[]
        +choice_function
        +__init__(bandits, choice_function)
        +sample_bandits(n)
    }
    
    class Bandits {
        +p[]
        +optimal
        +__init__(p_array)
        +pull(i)
        +__len__()
    }
    
    class ChoiceFunctions {
        <<interface>>
        +bayesian_bandit_choice()
        +max_mean()
        +lower_credible_choice()
        +upper_credible_choice()
        +random_choice()
        +ucb_bayes()
    }
    
    GeneralBanditStrat --> Bandits : uses
    GeneralBanditStrat --> ChoiceFunctions : implements
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

## Choice Strategies and Prior Selection

The implementation includes several strategies that demonstrate different approaches to using priors for decision-making:

### 1. Bayesian Bandit Choice

This strategy uses the Beta distribution as a conjugate prior for the Bernoulli distribution (representing wins/losses). It samples from the posterior distribution and selects the arm with the highest sample value.

```mermaid
flowchart LR
    A["Beta Prior\nBeta(1,1)"] --> B["Observe Outcomes\nwins and trials"]
    B --> C["Update to Beta Posterior\nBeta(1+wins, 1+trials-wins)"]
    C --> D["Sample from Posterior\nfor Each Arm"]
    D --> E["Choose Arm with\nHighest Sample Value"]
```

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

### 2. Other Decision Strategies

The implementation includes several alternative strategies that showcase different ways to use posterior distributions for decision-making:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| `max_mean` | Selects the arm with highest observed win proportion | [Chapter6_Priorities/other_strats.py:69-71]() |
| `lower_credible_choice` | Selects the arm with the best lower bound of credible interval | [Chapter6_Priorities/other_strats.py:73-79]() |
| `upper_credible_choice` | Selects the arm with the best upper bound of credible interval | [Chapter6_Priorities/other_strats.py:81-87]() |
| `random_choice` | Selects a random arm (baseline strategy) | [Chapter6_Priorities/other_strats.py:89-90]() |
| `ucb_bayes` | Uses Upper Confidence Bound with Bayesian approach | [Chapter6_Priorities/other_strats.py:93-99]() |

Sources: [Chapter6_Priorities/other_strats.py:69-101]()

## The `GeneralBanditStrat` Class

The `GeneralBanditStrat` class provides a framework for testing different bandit strategies:

```mermaid
flowchart TB
    subgraph "GeneralBanditStrat Implementation"
        A["Initialize\nwins, trials arrays"] --> B["Accept choice_function\nas strategy"]
        B --> C["sample_bandits method"]
        C --> D["Apply choice_function\nto select arm"]
        D --> E["Pull selected arm"]
        E --> F["Update wins, trials\nand other statistics"]
        F --> G["Return to step D\nfor next iteration"]
    end
```

The class tracks:
- Wins for each arm (`wins`)
- Number of trials for each arm (`trials`)
- Total number of samples (`N`)
- Historical choices (`choices`)
- Historical scores (`score`)

It accepts a custom choice function that determines the arm selection strategy, allowing for flexible experimentation with different prior-based approaches.

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

## The `Bandits` Class

The `Bandits` class represents the multi-armed bandit environment:

```mermaid
flowchart LR
    subgraph "Bandits Implementation"
        A["Initialize with\nprobability array"] --> B["Track optimal arm"]
        B --> C["pull method\nreturns 0 or 1"]
    end
```

The class:
- Maintains an array of true probabilities for each arm
- Identifies the optimal arm (highest probability)
- Provides a `pull` method that returns a reward based on the probability of the selected arm

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Bayesian Strategy Implementation Details

The Bayesian bandit strategy uses the Beta distribution as a conjugate prior for the Bernoulli distribution:

1. Each arm starts with a Beta(1,1) prior (uniform distribution)
2. As outcomes are observed, the posterior is updated to Beta(1+wins, 1+trials-wins)
3. For decision-making, a sample is drawn from each arm's posterior distribution
4. The arm with the highest sample is selected

This approach naturally balances exploration and exploitation:
- Arms with less data have wider distributions, increasing the chance of being selected (exploration)
- Arms with more positive data have distributions shifted higher, also increasing selection chance (exploitation)

```mermaid
graph TD
    subgraph "Bayesian Bandit Decision Process"
        A["For each arm i"] --> B["Sample from Beta(1+wins[i], 1+trials[i]-wins[i])"]
        B --> C["Select arm with highest sample value"]
    end
```

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

## Alternative Strategies

### UCB Bayes

The Upper Confidence Bound (UCB) Bayesian approach:
- Uses the Beta distribution's percentile point function (ppf)
- Selects increasingly conservative confidence levels as more trials are conducted
- Chooses the arm with the highest upper bound at the current confidence level

```python
def ucb_bayes(self):
    alpha = 1 - 1./((self.N+1))
    return np.argmax(beta.ppf(alpha, 1 + self.wins, 1 + self.trials - self.wins))
```

Sources: [Chapter6_Priorities/other_strats.py:93-99]()

### Credible Interval Approaches

The lower and upper credible choice strategies use credible intervals to make decisions:

```mermaid
flowchart TD
    A["Compute credible interval\nfor each arm"] --> B["lower_credible_choice:\nSelect arm with highest lower bound"]
    A --> C["upper_credible_choice:\nSelect arm with highest upper bound"]
```

These strategies relate to concepts from [Chapter 5: Loss Functions](#8), specifically the use of credible intervals for decision-making.

Sources: [Chapter6_Priorities/other_strats.py:73-87]()

## Practical Considerations for Prior Selection

When selecting priors for Bayesian models, consider:

1. **Domain knowledge**: Incorporate existing knowledge about parameters
2. **Sensitivity analysis**: Test how different priors affect your conclusions
3. **Regularization**: Use priors to prevent overfitting in complex models
4. **Computational efficiency**: Choose conjugate priors when possible
5. **Default priors**: Use established defaults when limited information is available

```mermaid
flowchart TD
    A["Prior Selection Considerations"] --> B["Domain Knowledge"]
    A --> C["Sensitivity Analysis"]
    A --> D["Regularization Needs"]
    A --> E["Computational Constraints"]
    A --> F["Default/Reference Priors"]
    
    B --> G["Informative Prior"]
    C --> H["Multiple Prior Analysis"]
    D --> I["Weakly Informative Prior"]
    E --> J["Conjugate Prior"]
    F --> K["Uninformative Prior"]
```

Sources: [Chapter6_Priorities/other_strats.py:66-101]()

## Summary

Chapter 6 emphasizes the importance of thoughtful prior selection in Bayesian modeling through:

1. Exploring theoretical foundations of prior distributions
2. Demonstrating multiple strategies for using priors in decision-making
3. Implementing the Multi-Armed Bandit problem as a case study
4. Comparing different choice strategies based on Bayesian principles
5. Providing a flexible framework for experimenting with custom strategies

The chapter illustrates how proper prior selection can significantly impact model performance and the balance between exploration and exploitation in sequential decision problems.

---

# Page: Chapter 7: Bayesian Machine Learning

# Chapter 7: Bayesian Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb](Chapter7_BayesianMachineLearning/DontOverfit.ipynb)
- [Chapter7_BayesianMachineLearning/MachineLearning.ipynb](Chapter7_BayesianMachineLearning/MachineLearning.ipynb)

</details>



This page covers how Bayesian methods can be applied to machine learning problems, focusing on the implementation and application of Bayesian techniques to handle uncertainty, prevent overfitting, and make robust predictions with limited data. The chapter demonstrates how Bayesian probability provides a principled approach to machine learning by incorporating prior knowledge and updating beliefs based on evidence.

For more fundamental information about Bayesian inference and methods, see [Chapter 1: Introduction to Bayesian Methods](#4) and [Chapter 6: Getting our Prior-ities Straight](#9).

## Introduction to Bayesian Machine Learning

Bayesian Machine Learning combines traditional machine learning techniques with Bayesian inference to create models that:

1. Express uncertainty about predictions
2. Incorporate prior knowledge
3. Update beliefs based on observed data
4. Handle overfitting naturally through regularization

Unlike purely frequentist approaches, Bayesian methods don't just provide point estimates but full probability distributions over model parameters, allowing for more nuanced decision-making and better quantification of uncertainty.

The key distinction is that parameters are treated as random variables with distributions, rather than fixed unknown quantities. This perspective provides several advantages when dealing with limited data, complex models, or when uncertainty quantification is important.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:1-20]()

## Bayesian Machine Learning Workflow

```mermaid
flowchart TD
    subgraph "Bayesian Machine Learning Process"
        A["Prior Distribution p(θ)"] --> B["Likelihood Function p(D|θ)"]
        B --> C["Posterior Distribution p(θ|D)"]
        C --> D["Predictions p(y*|x*,D)"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
    end
    
    subgraph "Components"
        E["Model Definition"] --> A
        F["Data Collection"] --> B
        G["MCMC Sampling"] --> C
        H["Prediction & Uncertainty"] --> D
        
        style E fill:white
        style F fill:white
        style G fill:white
        style H fill:white
    end
```

In the Bayesian framework:
- We start with prior beliefs about model parameters
- Incorporate evidence through the likelihood function
- Compute the posterior distribution using Bayes' theorem
- Make predictions by integrating over the parameter space

The process provides not just predictions but distributions over possible outcomes, effectively capturing uncertainty in the model.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:113-135]()

## The Overfitting Challenge

Overfitting is a common problem in machine learning, especially when:
- The number of features exceeds the number of training examples
- The model is overly complex for the available data
- The signal-to-noise ratio in the data is low

Bayesian methods address overfitting through several mechanisms:

1. **Priors as regularization**: Prior distributions effectively regularize the model by penalizing overly complex solutions
2. **Automatic feature selection**: Bayesian models can include parameters that determine feature relevance
3. **Uncertainty quantification**: Predictions include uncertainty estimates that reflect data limitations
4. **Model averaging**: Predictions average over multiple models, weighted by their posterior probabilities

```mermaid
flowchart LR
    subgraph "Traditional ML Risk"
        A1["Limited Training Data"] --> B1["Model With Many Parameters"]
        B1 --> C1["Overfitting"]
        C1 --> D1["Poor Generalization"]
        
        style A1 fill:white
        style B1 fill:white
        style C1 fill:white
        style D1 fill:white
    end
    
    subgraph "Bayesian Solution"
        A2["Limited Training Data"] --> B2["Bayesian Model With Priors"]
        B2 --> C2["Regularization Effect"]
        C2 --> D2["Better Generalization"]
        
        style A2 fill:white
        style B2 fill:white
        style C2 fill:white
        style D2 fill:white
    end
```

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:10-20]()
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:317-321]()

## Case Study: Don't Overfit Challenge

The chapter presents a practical implementation addressing the "Don't Overfit" challenge from Kaggle, which illustrates the strengths of Bayesian approaches for machine learning problems with limited data.

### Problem Description

The challenge involves:
- A dataset with 200 variables but only 250 training examples
- The task is to build a model that generalizes well to 19,750 test cases
- A classic scenario where traditional models are prone to overfitting

This represents a common situation in real-world data science, where collecting data is expensive or time-consuming, but the dimensionality of the problem is high.

```mermaid
flowchart TD
    subgraph "Don't Overfit Challenge"
        A["Dataset: 20,000 cases with 200 variables"] --> B["Training: Only 250 labeled cases"]
        B --> C["Challenge: Predict remaining 19,750 cases"]
        C --> D["Difficulty: p >> n problem (more features than samples)"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
    end
```

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:10-15]()
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:175-235]()

### Bayesian Model Implementation

The implemented Bayesian model uses:

1. **Feature selection variables**: Bernoulli variables that determine whether each feature should be included in the model
2. **Coefficient priors**: Uniform priors for feature coefficients, representing initial uncertainty
3. **Model definition**: Deterministic functions that connect parameters to predictions
4. **Markov Chain Monte Carlo (MCMC)**: For sampling from the posterior distribution

```mermaid
flowchart TD
    subgraph "PyMC Model Structure"
        A["to_include ~ Bernoulli(0.5, size=200)"] --> C["Deterministic Function Z"]
        B["coef ~ Uniform(0, 1, size=200)"] --> C
        C --> D["Target Probability T = 0.45 * (sign(Z) + 1.1)"]
        D --> E["obs ~ Bernoulli(T)"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
        style E fill:white
    end
```

The model uses the following key components:

```python
# Feature inclusion indicators
to_include = pm.Bernoulli("to_include", 0.5, size=200)

# Feature coefficients
coef = pm.Uniform("coefs", 0, 1, size=200)

# Deterministic prediction function
@pm.deterministic
def Z(coef=coef, to_include=to_include, data=training_data):
    ym = np.dot(to_include * training_data, coef)
    return ym - ym.mean()

# Target probability transformation
@pm.deterministic
def T(z=Z):
    return 0.45 * (np.sign(z) + 1.1)

# Observations
obs = pm.Bernoulli("obs", T, value=training_labels, observed=True)
```

This model structure represents an elegant Bayesian approach to feature selection and prediction, naturally balancing model complexity with data fit.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:127-173]()
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:327-371]()

### Training and Inference

To train the model and make predictions:

1. The model is fit using Maximum A Posteriori (MAP) estimation
2. MCMC sampling is used to explore the posterior distribution
3. Posterior samples are averaged to make robust predictions
4. The model's accuracy is evaluated on both training and validation data

```mermaid
flowchart LR
    subgraph "Bayesian Inference Process"
        A["Define Model"] --> B["MAP Estimation"]
        B --> C["MCMC Sampling"]
        C --> D["Posterior Analysis"]
        D --> E["Prediction"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
        style E fill:white
    end
```

The sampling approach is shown in this code:

```python
# Initialize the model
model = pm.Model([to_include, coef, Z, T, obs])

# MAP estimation for initialization
map_ = pm.MAP(model)
map_.fit()

# MCMC sampling
mcmc = pm.MCMC(model)
mcmc.sample(100000, 90000, 1)
```

Predictions from the model are created by averaging across many samples from the posterior distribution, which effectively accounts for parameter uncertainty.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:372-423]()
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:425-480]()

### Results and Visualization

The results show the model's ability to make accurate predictions while avoiding overfitting. The heatmap visualization demonstrates the distribution of predicted probabilities across samples and observations:

```mermaid
flowchart TD
    subgraph "Results Analysis"
        A["Training Accuracy: ~74%"] --> C["MCMC Trace Analysis"]
        B["Posterior Distributions"] --> C
        C --> D["Feature Importance Evaluation"]
        D --> E["Uncertainty Quantification"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
        style E fill:white
    end
```

The model achieves approximately 74% accuracy, balancing fit to training data while maintaining generalization ability.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:425-509]()

## Advantages of the Bayesian Approach

The implementation showcases several key advantages of Bayesian methods in machine learning:

| Advantage | Description | Implementation |
|-----------|-------------|----------------|
| **Automatic Feature Selection** | Model learns which features are relevant | Bernoulli variables for feature inclusion |
| **Regularization** | Prior distributions prevent overfitting | Uniform priors on coefficients |
| **Uncertainty Quantification** | Posterior distributions capture uncertainty | MCMC sampling of parameter space |
| **Model Averaging** | Predictions average across many models | Aggregating predictions from MCMC samples |
| **Interpretability** | Clear probabilistic interpretation | Explicit model of data generation process |

The Bayesian approach provides a principled way to handle the classic machine learning problem of model complexity versus data fit, especially valuable in high-dimensional settings with limited data.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:425-509]()

## Model Diagnosis and Evaluation

Bayesian models can be diagnosed and evaluated through:

1. **MCMC Trace Analysis**: Examining parameter traces for proper mixing and convergence
2. **Posterior Predictive Checks**: Comparing model predictions to observed data
3. **Prediction Performance**: Evaluating accuracy on held-out data
4. **Feature Importance Assessment**: Analyzing which features have high inclusion probabilities

```mermaid
flowchart TD
    subgraph "Bayesian Model Diagnosis"
        A["MCMC Sampling"] --> B["Trace Analysis"]
        B --> C["Convergence Assessment"]
        A --> D["Posterior Predictive Check"]
        D --> E["Model Evaluation"]
        A --> F["Feature Importance"]
        F --> G["Model Interpretation"]
        
        style A fill:white
        style B fill:white
        style C fill:white
        style D fill:white
        style E fill:white
        style F fill:white
        style G fill:white
    end
```

In the case study, model performance is evaluated by comparing model predictions to the true labels, showing good classification accuracy despite the limited training data.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:477-509]()

## Connection to Other Bayesian Methods

Bayesian machine learning builds on the foundational concepts covered in earlier chapters:

1. **Bayesian Inference**: Updates beliefs based on observed data using Bayes' theorem
2. **Prior Selection**: Choosing appropriate prior distributions to encode knowledge
3. **MCMC Methods**: Sampling techniques for approximating complex posterior distributions
4. **Hierarchical Models**: Building models with multiple levels of parameters

The application to machine learning represents a natural extension of Bayesian thinking to supervised learning problems, showcasing how Bayesian methods can be applied to practical prediction tasks.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:127-173]()

## Summary

Chapter 7 demonstrates how Bayesian principles can be applied to machine learning problems, providing a powerful framework for handling uncertainty, incorporating prior knowledge, and making robust predictions with limited data. The case study of the "Don't Overfit" challenge illustrates the practical implementation of these concepts in PyMC.

Key takeaways include:

1. Bayesian methods naturally address overfitting through prior distributions
2. Feature selection can be incorporated directly into the probabilistic model
3. Uncertainty quantification comes naturally in the Bayesian framework
4. MCMC sampling enables exploration of complex posterior distributions
5. The approach scales to high-dimensional problems with appropriate implementation

The chapter bridges theoretical Bayesian concepts with practical machine learning applications, demonstrating how probabilistic programming can be used to solve real-world prediction challenges.

Sources:
- [Chapter7_BayesianMachineLearning/DontOverfit.ipynb:1-509]()

---

# Page: Multi-Armed Bandits Example

# Multi-Armed Bandits Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter6_Priorities/other_strats.py](Chapter6_Priorities/other_strats.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Multi-Armed Bandit (MAB) problem implementation in the repository. It covers the Bayesian solution to the problem, the underlying code structure, and various bandit strategies implemented. The MAB example serves as a practical application of Bayesian methods for decision-making under uncertainty.

## Problem Overview

The Multi-Armed Bandit problem is a classic decision-making scenario where a gambler must choose between multiple slot machines (bandits), each with an unknown probability of success. The goal is to maximize the total reward by balancing exploration (trying different bandits to learn their probabilities) and exploitation (playing the bandit with the highest expected payoff).

```mermaid
flowchart LR
    G["Gambler"] --> D["Decision Phase"]
    D -->|"Choose Bandit"| B["Bandits"]
    B --> R["Result: Win/Loss"]
    R --> U["Update Knowledge"]
    U --> D
```

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Implementation Architecture

The implementation consists of two main classes that model the Multi-Armed Bandit problem:

```mermaid
classDiagram
    class Bandits {
        +p_array: np.array
        +optimal: int
        +pull(i): bool
        +__len__(): int
    }
    
    class GeneralBanditStrat {
        +bandits: Bandits
        +wins: np.array
        +trials: np.array
        +N: int
        +choices: list
        +score: list
        +choice_function: function
        +sample_bandits(n): void
    }
    
    GeneralBanditStrat --> Bandits: uses
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

### Bandits Class

The `Bandits` class represents a collection of bandit machines, each with a fixed (but unknown to the algorithm) probability of success.

Key components:
- Initialize with an array of probabilities
- The `pull` method simulates pulling the arm of a specific bandit
- Keeps track of the optimal bandit (for evaluation purposes)

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

### GeneralBanditStrat Class

The `GeneralBanditStrat` class implements the learning strategy to solve the MAB problem. This is the primary class users interact with to test different bandit strategies.

Key components:
- Maintains state about wins and trials for each bandit
- Uses a pluggable `choice_function` to determine which bandit to pull
- Records choices and scores through time
- The `sample_bandits` method runs the strategy for n iterations

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

## Bandit Strategies

The implementation provides several strategy functions that can be used with the `GeneralBanditStrat` class:

```mermaid
flowchart TD
    GBS["GeneralBanditStrat"]
    
    GBS --> CF["choice_function"]
    
    CF --> BBC["bayesian_bandit_choice()"]
    CF --> MM["max_mean()"]
    CF --> LCC["lower_credible_choice()"]
    CF --> UCC["upper_credible_choice()"]
    CF --> RC["random_choice()"]
    CF --> UCB["ucb_bayes()"]
    
    BBC -->|"Beta sampling"| Select["Select bandit"]
    MM -->|"Max observed mean"| Select
    LCC -->|"Lower bound"| Select
    UCC -->|"Upper bound"| Select
    RC -->|"Random"| Select
    UCB -->|"Upper confidence"| Select
```

Sources: [Chapter6_Priorities/other_strats.py:66-103]()

### Strategy Options

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| Bayesian Bandit | Draws samples from Beta distribution based on observed wins and trials | [Chapter6_Priorities/other_strats.py:66-67]() |
| Max Mean | Selects the bandit with highest observed win rate | [Chapter6_Priorities/other_strats.py:69-71]() |
| Lower Credible Choice | Selects based on lower bound of confidence interval | [Chapter6_Priorities/other_strats.py:73-79]() |
| Upper Credible Choice | Selects based on upper bound of confidence interval | [Chapter6_Priorities/other_strats.py:81-87]() |
| Random Choice | Selects a random bandit | [Chapter6_Priorities/other_strats.py:89-90]() |
| UCB Bayes | Uses Bayesian Upper Confidence Bound | [Chapter6_Priorities/other_strats.py:93-99]() |

### Bayesian Bandit Strategy

The Bayesian Bandit strategy (also known as Thompson Sampling) is the primary Bayesian approach implemented. It models each bandit's win probability with a Beta distribution:

```mermaid
flowchart LR
    Prior["Prior: Beta(1,1)"] --> Posterior["Posterior: Beta(1+wins, 1+losses)"]
    Posterior --> Sample["Sample from each bandit's posterior"]
    Sample --> Select["Select bandit with highest sample"]
    Select --> Pull["Pull selected bandit"]
    Pull --> Update["Update wins/trials"]
    Update --> Posterior
```

In this approach:
1. Each bandit starts with a uniform prior: Beta(1,1)
2. After observing wins and losses, the posterior becomes Beta(1+wins, 1+trials-wins)
3. To make a choice, a random sample is drawn from each bandit's posterior
4. The bandit with the highest sample is selected

Sources: [Chapter6_Priorities/other_strats.py:66-67]()

## Example Usage Flow

The following diagram illustrates the typical usage flow:

```mermaid
sequenceDiagram
    participant User
    participant Bandits
    participant Strategy as GeneralBanditStrat
    
    User->>Bandits: Create with probabilities
    User->>Strategy: Initialize with bandits and choice function
    loop n times
        Strategy->>Strategy: Apply choice function
        Strategy->>Bandits: pull(choice)
        Bandits-->>Strategy: result (win/loss)
        Strategy->>Strategy: Update wins/trials
    end
    User->>Strategy: Access performance metrics
```

Sources: [Chapter6_Priorities/other_strats.py:11-63](), [Chapter6_Priorities/other_strats.py:104-124]()

## Performance Comparison

Different strategies have different exploration-exploitation trade-offs:
- **Random**: Pure exploration, no exploitation
- **Max Mean**: Greedy approach, mostly exploitation
- **Bayesian Bandit**: Balanced approach that naturally transitions from exploration to exploitation
- **UCB Bayes**: More aggressive exploration with theoretical guarantees
- **Credible Interval approaches**: Risk-sensitive strategies

The Bayesian approach is particularly powerful because it naturally balances exploration and exploitation based on uncertainty, and this uncertainty decreases as more data is collected.

Sources: [Chapter6_Priorities/other_strats.py:66-103]()

## Implementation Details

### GeneralBanditStrat Initialization and Sampling

The `GeneralBanditStrat` class is initialized with a `Bandits` instance and a choice function. The sampling process works as follows:

1. For each iteration:
   - Call the choice function to select a bandit
   - Pull the selected bandit's arm and observe the result
   - Update the wins and trials counters
   - Record the choice and result

The state maintained includes:
- `wins`: Number of successful pulls for each bandit
- `trials`: Total number of pulls for each bandit
- `N`: Total number of pulls across all bandits
- `choices`: History of bandit selections
- `score`: History of results (0 or 1)

Sources: [Chapter6_Priorities/other_strats.py:11-63]()

### Bandits Simulation

The `Bandits` class simulates the bandits with fixed probabilities:

1. Initialize with an array of success probabilities
2. When `pull(i)` is called, generates a random number and compares it to the probability
3. Returns 1 (win) or 0 (loss) based on the comparison

The `optimal` attribute identifies which bandit has the highest success probability (for evaluation purposes only, not used by the strategies).

Sources: [Chapter6_Priorities/other_strats.py:104-124]()

## Conclusion

The Multi-Armed Bandit example demonstrates practical applications of Bayesian methods for sequential decision-making under uncertainty. The implementation allows for easy comparison of different strategies, showcasing the effectiveness of Bayesian approaches in balancing exploration and exploitation.

The example's modular design with pluggable strategy functions makes it a valuable educational tool for understanding the trade-offs in decision-making algorithms. It also serves as a foundation for more complex reinforcement learning algorithms.

---

# Page: Styling and Visualization

# Styling and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [styles/bmh_matplotlibrc.json](styles/bmh_matplotlibrc.json)
- [styles/custom.css](styles/custom.css)
- [styles/matplotlibrc](styles/matplotlibrc)

</details>



This document covers the styling and visualization configuration systems used throughout the Probabilistic Programming and Bayesian Methods for Hackers codebase. The repository employs custom styling for Jupyter notebooks and standardized visualization settings for Matplotlib to create a consistent, readable learning experience.

## Overview and Purpose

The styling and visualization system serves several key purposes:

1. Providing consistent typography and layout for Jupyter notebooks
2. Enabling clear mathematical notation through MathJax configuration
3. Establishing a unified visual identity for plots and visualizations
4. Enhancing readability of code and text content

For information about specific visualization techniques used in examples, see [Example Applications](#13).

## Styling Architecture

The styling system consists of three main components that work together to create the visual experience of the notebooks.

```mermaid
graph TD
    JN["Jupyter Notebook"]
    CustomCSS["styles/custom.css"]
    MathJaxJS["MathJax Configuration"]
    MPLConfig["Matplotlib Configuration"]
    
    JN -->|applies| CustomCSS
    JN -->|uses| MathJaxJS
    JN -->|renders plots with| MPLConfig
    
    CustomCSS -->|defines| Fonts["Font Settings"]
    CustomCSS -->|controls| Layout["Layout & Margins"]
    CustomCSS -->|embeds| MathJaxJS
    
    MPLConfig -->|includes| BMHJSON["bmh_matplotlibrc.json"]
    MPLConfig -->|includes| MPLRC["matplotlibrc"]
```

Sources: [styles/custom.css](), [styles/bmh_matplotlibrc.json](), [styles/matplotlibrc]()

## Custom CSS Styling

The notebook styling is defined in `custom.css`, which controls the overall look and feel, including fonts, layout, and text rendering.

### Font Configuration

The CSS defines Computer Modern as the primary font family, with specific font files for different styles:

```mermaid
graph TD
    CM["Computer Modern Font Family"]
    CM -->|regular| Regular["cmunss.otf"]
    CM -->|bold| Bold["cmunsx.otf"]
    CM -->|italic| Italic["cmunsi.otf"]
    CM -->|bold italic| BoldItalic["cmunso.otf"]
    
    CodeFont["Source Code Pro"]
    CodeFont -->|used for| CodeMirror["Code Cells"]
```

Sources: [styles/custom.css:2-21](), [styles/custom.css:42-44]()

### Layout Settings

The notebook cells have explicit width settings to ensure consistent layout:

| Element | Width | Margins |
|---------|-------|---------|
| Cell | 800px | 16% left margin |
| Text cell | 800px | Auto left/right margins |

The styling also removes prompt indicators (`In []:` and `Out []:`) to create a cleaner appearance.

Sources: [styles/custom.css:22-26](), [styles/custom.css:34-41](), [styles/custom.css:45-47]()

### Header Styling

Headers receive special styling for visual hierarchy:

| Element | Font | Size | Color | Style |
|---------|------|------|-------|-------|
| H1 | Helvetica | Default | Default | Default |
| H5 | Computer Modern | 22pt | #4057A1 | Italic |

Sources: [styles/custom.css:27-33](), [styles/custom.css:48-56]()

### Special Elements

The CSS also defines a warning class with red text for highlighting critical information.

Sources: [styles/custom.css:58-60]()

## MathJax Configuration

MathJax is configured in the JavaScript section of `custom.css` to properly render mathematical notation.

```mermaid
graph TD
    MathJax["MathJax Configuration"]
    MathJax -->|enables| AMSMath["AMSmath Extension"]
    MathJax -->|configures| InlineMath["Inline Math Delimiters<br>$ $ and \\( \\)"]
    MathJax -->|configures| DisplayMath["Display Math Delimiters<br>$$ $$ and \\[ \\]"]
    MathJax -->|sets| Alignment["Center Alignment"]
    MathJax -->|sets| Margins["4px Margins for Display"]
```

Sources: [styles/custom.css:62-76]()

## Matplotlib Visualization Styling

Matplotlib styling is controlled by two files: `bmh_matplotlibrc.json` and `matplotlibrc`. These files define a consistent visual style for all plots in the notebooks.

### Color Scheme

The color cycle defined in `bmh_matplotlibrc.json` provides a consistent palette for plot elements:

```mermaid
graph LR
    ColorCycle["Color Cycle"]
    ColorCycle -->|primary| Blue["#348ABD"]
    ColorCycle -->|secondary| Red["#A60628"]
    ColorCycle -->|tertiary| Purple["#7A68A6"]
    ColorCycle -->|quaternary| Green["#467821"]
    ColorCycle -->|others| More["Additional Colors..."]
```

Sources: [styles/bmh_matplotlibrc.json:6-14]()

### Plot Element Configuration

The `matplotlibrc` file defines numerous settings for plot elements:

| Element | Setting | Value |
|---------|---------|-------|
| Lines | linewidth | 2.0 |
| Patch | linewidth | 0.5 |
| Axes | facecolor | #eeeeee (light gray) |
| Axes | edgecolor | #bcbcbc (medium gray) |
| Axes | grid | True |
| Legend | fancybox | True |

Sources: [styles/matplotlibrc:61](), [styles/matplotlibrc:78-81](), [styles/matplotlibrc:218-223](), [styles/matplotlibrc:280]()

### Figure Settings

Plot figures have standardized dimensions and resolution settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| Figure size | 11 × 8 inches | Consistent sizing for inline display |
| Figure DPI | 100 | Screen resolution |
| Save DPI | 300 | High resolution for export |

Sources: [styles/matplotlibrc:304-305](), [styles/matplotlibrc:355]()

## Applying Styling in Notebooks

The following diagram illustrates how styling and visualization components are applied to different elements in the Jupyter notebooks:

```mermaid
flowchart TD
    subgraph "Jupyter Notebook"
        MD["Markdown Cell"]
        Code["Code Cell"]
        Plot["Plot Output"]
        MathEq["Math Equation"]
    end
    
    subgraph "Styling Components"
        CSS["custom.css"]
        MathJS["MathJax Config"]
        MPL["Matplotlib Config"]
    end
    
    CSS -->|typography| MD
    CSS -->|code font| Code
    CSS -->|hide prompts| Code
    MathJS -->|render formulas| MathEq
    MPL -->|style visualization| Plot
    
    Code -->|generates| Plot
    MD -->|may contain| MathEq
```

Sources: [styles/custom.css](), [styles/bmh_matplotlibrc.json](), [styles/matplotlibrc]()

## Usage Examples

### Text and Mathematical Expressions

When writing in Jupyter notebook markdown cells, the following styling is applied:

- Computer Modern font at 130% size with 145% line height
- Centered cell content with 800px width
- Mathematical expressions rendered by MathJax:
  - Inline math using `$...$` or `\(...\)`
  - Display math using `$$...$$` or `\[...\]`

### Plot Styling

When creating Matplotlib visualizations, the styling is automatically applied:

1. Light gray background (#eeeeee) for plot areas
2. Medium gray edges (#bcbcbc) for axes
3. Enabled grid lines
4. 2.0 line width for plot lines
5. Consistent color cycle (#348ABD blue, #A60628 red, etc.)

## Implementation Details

### Font Source Configuration

The custom fonts are loaded from a CDN to ensure they're available across different environments. The font files are referenced by absolute URLs in the CSS.

Sources: [styles/custom.css:2-21]()

### MathJax Extensions

The MathJax configuration loads the AMSmath extension to support advanced mathematical notation common in Bayesian methods and statistical formulas.

Sources: [styles/custom.css:64-66]()

### Visualization Export Settings

For saving high-quality figures, the Matplotlib configuration sets a higher DPI (300) for saved figures compared to screen display (100).

Sources: [styles/matplotlibrc:355]()

## Related Files

The styling system is primarily defined in these files:

1. `styles/custom.css` - Jupyter notebook styling and MathJax configuration
2. `styles/bmh_matplotlibrc.json` - Color scheme for Matplotlib
3. `styles/matplotlibrc` - Comprehensive Matplotlib configuration

These files work together to create a consistent, readable presentation for the educational content in the repository.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExamplesFromChapters/Chapter1/SMS_behaviour.py](ExamplesFromChapters/Chapter1/SMS_behaviour.py)
- [ExamplesFromChapters/Chapter2/ABtesting.py](ExamplesFromChapters/Chapter2/ABtesting.py)
- [ExamplesFromChapters/Chapter2/FreqOfCheaters.py](ExamplesFromChapters/Chapter2/FreqOfCheaters.py)
- [ExamplesFromChapters/Chapter2/ORingFailure.py](ExamplesFromChapters/Chapter2/ORingFailure.py)
- [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py](ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py)
- [sandbox/ABCtests.ipynb](sandbox/ABCtests.ipynb)
- [sandbox/CommitDataForChapter1.ipynb](sandbox/CommitDataForChapter1.ipynb)
- [sandbox/GithubUsers.ipynb](sandbox/GithubUsers.ipynb)
- [sandbox/SpaceShuttleBayesFactor.ipynb](sandbox/SpaceShuttleBayesFactor.ipynb)
- [sandbox/Sum of Gaussian Distributions + noise.ipynb](sandbox/Sum of Gaussian Distributions + noise.ipynb)

</details>



This page documents the practical example applications included in the Probabilistic-Programming-and-Bayesian-Methods-for-Hackers repository. These examples demonstrate how to apply Bayesian methods to real-world problems using probabilistic programming frameworks. Each example showcases a different application area of Bayesian statistics, serving as a reference for implementing similar solutions to your own data analysis challenges.

## Overview of Example Applications

The repository contains several example applications that demonstrate practical implementations of Bayesian methods. These range from change-point detection to A/B testing, clustering, and estimation problems. Each example illustrates a different approach to probabilistic modeling and inference.

### Example Application Types Diagram

```mermaid
flowchart TD
    subgraph "Example Applications"
        CP["Change Point Detection"]
        AB["A/B Testing"]
        EST["Parameter Estimation"]
        CLU["Clustering"]
        BF["Bayes Factor Analysis"]
    end
    
    subgraph "Implementation Frameworks"
        PYMC["PyMC"]
        TFP["TensorFlow Probability"]
    end
    
    subgraph "Real-world Problems"
        SMS["SMS Message Analysis"]
        GH["GitHub Users Estimation"]
        OR["O-Ring Failure Analysis"]
        GMM["Gaussian Mixture Modeling"]
        CHT["Cheating Detection"]
    end
    
    CP --> SMS
    EST --> GH
    EST --> CHT
    CLU --> GMM
    AB --> AB_IMPL["Conversion Rate Comparison"]
    BF --> OR
    
    SMS --> PYMC
    GH --> PYMC
    OR --> PYMC
    GMM --> PYMC
    CHT --> PYMC
    AB_IMPL --> PYMC
```

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29](), [sandbox/GithubUsers.ipynb:1-244](), [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42](), [ExamplesFromChapters/Chapter2/ABtesting.py:1-40](), [ExamplesFromChapters/Chapter2/ORingFailure.py:1-33](), [ExamplesFromChapters/Chapter2/FreqOfCheaters.py:1-18]()

## Change Point Detection

One of the fundamental applications demonstrated is change point detection in time series data. This is particularly useful for identifying when a significant shift occurs in a process.

### SMS Message Frequency Analysis

This example analyzes the frequency of text messages over time to detect when a significant change in behavior occurred. The model uses a Poisson distribution to model message counts and tries to identify the point where the rate parameter changes.

```mermaid
sequenceDiagram
    participant D as "Data Source"
    participant M as "PyMC Model"
    participant CP as "Change Point Detection"
    participant V as "Visualization"
    
    D->>M: "Text message counts"
    M->>CP: "Define Poisson model with<br/>two different lambda parameters"
    CP->>M: "Infer when rate parameter<br/>changes (tau)"
    M->>V: "Posterior distributions<br/>of lambda_1, lambda_2, tau"
    Note over V: "Plot shows most likely<br/>change point in messaging behavior"
```

The implementation uses:
- Exponential priors for the rate parameters (`lambda_1` and `lambda_2`)
- A discrete uniform prior for the change point (`tau`)
- A Poisson likelihood for the observed data

Key code components:
- The `lambda_` deterministic function pieces together the two rate parameters based on the change point
- MCMC sampling to infer the posterior distributions

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29]()

## Parameter Estimation Examples

### GitHub User Count Estimation

This example demonstrates how to estimate the total number of GitHub users based on a sample of user IDs observed from the GitHub public timeline feed. It uses the maximum observed ID and Bayesian inference to estimate the total population size.

```mermaid
flowchart TD
    A["GitHub API<br/>Timeline Feed"] --> B["Extract User IDs"]
    B --> C["Find Maximum User ID"]
    C --> D["Create Uniform Model<br/>for Population Size"]
    D --> E["MCMC Sampling"]
    E --> F["Posterior Distribution<br/>of Total User Count"]
    
    subgraph "Bayesian Model"
        D
        E
        F
    end
```

The model assumptions include:
- User IDs are assigned sequentially
- Every user is equally likely to perform an event (this is acknowledged as a simplification)
- The uniform prior distribution for the total population extends beyond the maximum observed ID

This example illustrates how to make inferences about population sizes from limited observations, a common challenge in many domains.

Sources: [sandbox/GithubUsers.ipynb:1-244]()

### Cheating Detection

This example estimates the prevalence of cheating in a population using a clever survey technique called the "unmatched count technique." This method provides respondents with anonymity to encourage honest reporting of sensitive behaviors.

The implementation:
- Uses a binomial model with a skewed probability function
- Accounts for the survey design where only some respondents are asked about the sensitive behavior
- Demonstrates how to extract hidden information from aggregate statistics

Sources: [ExamplesFromChapters/Chapter2/FreqOfCheaters.py:1-18]()

## A/B Testing and Hypothesis Evaluation

### Bayesian A/B Testing

This example demonstrates how to perform A/B testing using Bayesian methods, which offers advantages over traditional frequentist approaches, especially with unequal sample sizes.

The implementation:
- Sets up two conversion rate parameters (`p_A` and `p_B`)
- Creates a deterministic variable `delta` to track the difference between the rates
- Uses a Bernoulli likelihood model for the observed conversion events
- Samples from the posterior to assess the probability that one version outperforms the other

```mermaid
flowchart LR
    A["Observation Data<br/>Group A"] --> C["Bernoulli Model<br/>Parameter p_A"]
    B["Observation Data<br/>Group B"] --> D["Bernoulli Model<br/>Parameter p_B"]
    C --> E["Delta = p_A - p_B"]
    D --> E
    E --> F["Posterior Probability<br/>that A > B"]
```

This approach provides not just a binary answer but a full distribution showing the probability and magnitude of the difference between variants.

Sources: [ExamplesFromChapters/Chapter2/ABtesting.py:1-40]()

### Space Shuttle O-Ring Failure Analysis

This example analyzes the relationship between temperature and O-ring failures in space shuttle launches, famous for its connection to the Challenger disaster.

The model:
- Uses a logistic regression to relate temperature to failure probability
- Implements Bayes factors to compare competing hypotheses about the temperature-failure relationship
- Demonstrates prediction under uncertainty for future launches

The analysis shows how to quantify the relationship between temperature and failure risk, highlighting the value of Bayesian methods for risk assessment.

Sources: [ExamplesFromChapters/Chapter2/ORingFailure.py:1-33](), [sandbox/SpaceShuttleBayesFactor.ipynb:1-266]()

## Clustering with Mixture Models

### Gaussian Mixture Modeling

This example demonstrates using Bayesian methods to perform clustering with Gaussian mixture models. The implementation allows the model to automatically discover the underlying clusters in the data.

```mermaid
flowchart TB
    A["Input Data"] --> B["Define Mixture Model"]
    B --> C["Categorical Assignment Variable"]
    B --> D["Normal Distributions<br/>with Unknown Parameters"]
    C --> E["Assign Data Points<br/>to Components"]
    D --> E
    E --> F["Infer Component<br/>Parameters"]
    F --> G["Clustering Result"]
    
    subgraph "PyMC Implementation"
        B
        C
        D
        E
        F
    end
```

The implementation:
- Uses a categorical variable to assign data points to clusters
- Defines normal distributions with unknown means and standard deviations
- Uses deterministic functions to map assignments to parameters
- Performs MCMC sampling to infer the posterior distributions of all parameters

This approach shows the flexibility of Bayesian methods for unsupervised learning tasks.

Sources: [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42]()

## Application Data Flow Pattern

Most examples in the repository follow a similar pattern for data processing and analysis, as illustrated below:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Prior Specification"]
    C --> D["Likelihood Definition"]
    D --> E["Posterior Sampling"]
    E --> F["Posterior Analysis<br/>and Visualization"]
    
    subgraph "PyMC Framework"
        C
        D
        E
    end
```

This pattern demonstrates the typical workflow in Bayesian analysis:
1. Prepare and understand your data
2. Define an appropriate probabilistic model
3. Specify prior distributions based on domain knowledge
4. Define the likelihood function connecting data to the model
5. Sample from the posterior distribution using MCMC methods
6. Analyze the posterior samples to answer research questions

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29](), [ExamplesFromChapters/Chapter2/ABtesting.py:1-40](), [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42]()

## Summary Table of Example Applications

| Example | Problem Type | Implementation | Key Features |
|---------|--------------|----------------|--------------|
| SMS Message Analysis | Change Point Detection | PyMC | Detects behavior change in time series data |
| GitHub User Estimation | Parameter Estimation | PyMC | Uses maximum observed value to estimate population size |
| Cheating Detection | Parameter Estimation | PyMC | Estimates hidden variables from aggregated data |
| A/B Testing | Hypothesis Testing | PyMC | Compares conversion rates between variants |
| O-Ring Failure Analysis | Risk Assessment | PyMC | Models failure probability as a function of temperature |
| Gaussian Mixture Modeling | Clustering | PyMC | Performs unsupervised learning to identify clusters |

## Adapting These Examples

These examples serve as templates that can be adapted to similar problems in various domains. When adapting an example to your specific problem:

1. **Identify the closest matching example** from the repository
2. **Modify the data input** to match your dataset structure
3. **Adjust the model parameters** to fit your domain knowledge
4. **Update the priors** based on what you know about your problem
5. **Customize the visualizations** to answer your specific questions

The flexibility of Bayesian methods and probabilistic programming allows these examples to be extended to a wide range of applications beyond those explicitly demonstrated in the repository.

Sources: All example files