<!-- source: DeepWiki mcp.deepwiki.com · repo cs231n/cs231n.github.io · page 4 Tutorials · fetched 2026-11-19 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/cvplot.png](assets/cvplot.png)
- [assignments/2019/assignment1.md](assignments/2019/assignment1.md)
- [assignments/2019/spring1819_assignment1.zip](assignments/2019/spring1819_assignment1.zip)
- [classification.md](classification.md)
- [python-numpy-tutorial.md](python-numpy-tutorial.md)
- [setup.md](setup.md)

</details>



This page provides an overview of the supplementary learning materials and setup instructions available in the CS231n (Deep Learning for Computer Vision) course. These tutorials are designed to help students acquire the necessary foundational skills and set up their development environments before diving into the course assignments.

## Overview

The CS231n tutorials consist of three main components:

1. Python and NumPy Tutorial - A comprehensive introduction to Python programming and scientific computing using NumPy
2. Environment Setup - Instructions for configuring either local or cloud-based development environments
3. Jupyter and Colab - Guide to using Jupyter notebooks and Google Colaboratory for assignments

These materials are especially helpful for students without prior experience in Python, scientific computing, or machine learning development environments.

```mermaid
graph TD
    Tutorials["Tutorials"] --> PythonNumpy["Python/NumPy Tutorial"]
    Tutorials --> Setup["Environment Setup"]
    Tutorials --> JupyterColab["Jupyter/Colab Tutorial"]
    
    PythonNumpy --> PythonBasics["Python Basics"]
    PythonNumpy --> NumPyArrays["NumPy Arrays"]
    PythonNumpy --> SciPyLib["SciPy Library"]
    PythonNumpy --> MatplotlibLib["Matplotlib"]
    
    Setup --> GoogleColab["Google Colaboratory"]
    Setup --> LocalSetup["Local Environment"]
    LocalSetup --> AnacondaEnv["Anaconda Virtual Env"]
    LocalSetup --> PythonVenv["Python venv"]
    
    JupyterColab --> JupyterNotebooks["Jupyter Notebooks"]
    JupyterColab --> ColabFeatures["Colab Features"]
    
    Tutorials -.-> Assignments["Course Assignments"]
```

Sources: 
- [python-numpy-tutorial.md:1-59]()
- [setup.md:1-16]()

## Python and NumPy Tutorial

The Python and NumPy tutorial provides a crash course on both the Python programming language and its use for scientific computing. This tutorial was originally contributed by Justin Johnson and is available as both a static document and an interactive Jupyter/Colab notebook.

### Content Overview

The tutorial covers the following topics:

| Section | Description |
|---------|-------------|
| Python Basics | Introduction to Python, basic data types, containers, functions, and classes |
| NumPy | Arrays, indexing, data types, array math, broadcasting, and documentation |
| SciPy | Image operations, MATLAB files, distance calculations |
| Matplotlib | Plotting, subplots, and image visualization |

### Accessing the Tutorial

The tutorial can be accessed in two ways:

1. **Google Colab (Recommended)** - Open directly in Google Colab by clicking the "Open in Colab" badge at the top of the tutorial page
2. **Jupyter Notebook** - Download the notebook and run it locally using Jupyter after setting up your environment

```mermaid
graph LR
    Start["Tutorial Start"] --> PythonIntro["Python Introduction"]
    PythonIntro --> DataTypes["Basic Data Types"]
    DataTypes --> Containers["Containers (Lists, Dicts, Sets, Tuples)"]
    Containers --> Functions["Functions"]
    Functions --> Classes["Classes"]
    Classes --> NumPyIntro["NumPy Introduction"]
    NumPyIntro --> Arrays["NumPy Arrays"]
    Arrays --> Indexing["Array Indexing"]
    Indexing --> DataTypes2["NumPy Data Types"]
    DataTypes2 --> ArrayMath["Array Math"]
    ArrayMath --> Broadcasting["Broadcasting"]
    Broadcasting --> SciPyIntro["SciPy Introduction"]
    SciPyIntro --> MatplotlibIntro["Matplotlib Introduction"]
```

Sources:
- [python-numpy-tutorial.md:12-58]()
- [python-numpy-tutorial.md:59-446]()
- [python-numpy-tutorial.md:447-905]()
- [python-numpy-tutorial.md:906-969]()

## Environment Setup

The course provides two options for setting up your development environment:

1. **Working remotely on Google Colaboratory (recommended)**
2. **Working locally on your machine**

### Google Colaboratory

Google Colaboratory (Colab) is a cloud-based Jupyter notebook environment that requires no setup and provides free access to hardware accelerators like GPUs and TPUs. It's the recommended option for this course.

**Setup Process:**
1. Connect Colab to your Google Drive
2. Upload the assignment folder to Drive
3. Open notebooks in Colab and work on them
4. Save your progress back to Drive

**Key Benefits:**
- No local setup required
- Pre-installed packages (PyTorch, TensorFlow, etc.)
- Free GPU/TPU access
- Easy sharing capabilities

### Local Environment

For those preferring to work locally, two options are provided:

#### Anaconda Virtual Environment (Recommended for Local Setup)

```
# Create a conda environment named cs231n with Python 3.7
conda create -n cs231n python=3.7

# Activate the environment
conda activate cs231n
```

#### Python venv

```
# Create a virtual environment named cs231n
python3.7 -m venv ~/cs231n

# Activate the environment
source ~/cs231n/bin/activate
```

#### Installing Required Packages

After setting up and activating either environment, install the required packages:

```
# Navigate to the assignment directory
cd assignment1

# Install dependencies
pip install -r requirements.txt
```

```mermaid
graph TD
    Start["Start Setup"] --> ChooseEnv["Choose Environment"]
    ChooseEnv --> Colab["Google Colaboratory"]
    ChooseEnv --> Local["Local Machine"]
    
    Colab --> ConnectDrive["Connect to Google Drive"]
    ConnectDrive --> UploadAssignment["Upload Assignment Folder"]
    UploadAssignment --> OpenNotebook["Open Notebook in Colab"]
    OpenNotebook --> EnableGPU["Enable GPU (optional)"]
    EnableGPU --> WorkOnAssignments["Work on Assignments"]
    
    Local --> ChooseVirtual["Choose Virtual Environment"]
    ChooseVirtual --> Anaconda["Anaconda"]
    ChooseVirtual --> Venv["Python venv"]
    
    Anaconda --> CreateCondaEnv["Create conda environment\n(conda create -n cs231n python=3.7)"]
    CreateCondaEnv --> ActivateCondaEnv["Activate environment\n(conda activate cs231n)"]
    ActivateCondaEnv --> InstallReqs["Install Requirements\n(pip install -r requirements.txt)"]
    
    Venv --> CreateVenv["Create Python venv\n(python3.7 -m venv ~/cs231n)"]
    CreateVenv --> ActivateVenv["Activate environment\n(source ~/cs231n/bin/activate)"]
    ActivateVenv --> InstallReqs
    
    InstallReqs --> StartJupyter["Start Jupyter Notebook"]
    StartJupyter --> WorkOnAssignments
```

Sources:
- [setup.md:7-42]()
- [setup.md:43-70]()
- [setup.md:71-94]()
- [setup.md:95-109]()

## Jupyter and Colab

This section covers the use of Jupyter notebooks and Google Colaboratory for working on assignments.

### Jupyter Notebooks

Jupyter notebooks are a web-based interactive computing platform that allows you to create and share documents containing:
- Live code
- Visualizations
- Explanatory text

They run locally in your web browser and are ideal for experimentation and rapid prototyping.

### Google Colaboratory

Colab is Google's version of Jupyter notebooks with enhanced features:

**Key Features:**
- Cloud-based (no local setup required)
- Pre-installed packages
- Free GPU/TPU access
- Integration with Google Drive
- Easy sharing capabilities

**Best Practices:**
- Save your work frequently as resources aren't guaranteed
- For GPU access: Select `Runtime -> Change runtime type -> Hardware Accelerator -> GPU`
- Maximum connection time is approximately 12 hours

### Relationship to Assignments

The tutorials and setup instructions prepare you for working on the course assignments. Each assignment is provided as a set of Jupyter notebooks and Python files that can be run either locally or in Colab.

```mermaid
graph TD
    subgraph "Development Environment"
        PythonNumpy["Python/NumPy\nKnowledge"]
        Env["Environment Setup\n(Colab or Local)"]
        JupyterColab["Jupyter/Colab\nProficiency"]
    end
    
    subgraph "Course Assignments"
        Assignment1["Assignment 1:\nImage Classification\n(kNN, SVM, Softmax, Neural Nets)"]
        Assignment2["Assignment 2:\nNeural Networks\n(CNN, BatchNorm, Dropout)"]
        Assignment3["Assignment 3:\nAdvanced Techniques\n(RNN, GANs, Style Transfer)"]
    end
    
    PythonNumpy --> Assignment1
    PythonNumpy --> Assignment2
    PythonNumpy --> Assignment3
    
    Env --> Assignment1
    Env --> Assignment2
    Env --> Assignment3
    
    JupyterColab --> Assignment1
    JupyterColab --> Assignment2
    JupyterColab --> Assignment3
```

Sources:
- [python-numpy-tutorial.md:60-87]()
- [setup.md:15-42]()
- [assignments/2019/assignment1.md:17-41]()

## Additional Resources

For more information on specific topics, refer to the following pages:

- For course content overview, see [Course Content](#2)
- For detailed assignment information, see [Assignments](#3)
- For Python and NumPy tutorial details, see [Python and NumPy Tutorial](#4.1)
- For environment setup details, see [Environment Setup](#4.2)
- For Jupyter and Colab details, see [Jupyter and Colab](#4.3)

Sources:
- [python-numpy-tutorial.md:13-15]()
- [python-numpy-tutorial.md:25-28]()
- [setup.md:37-41]()

---

