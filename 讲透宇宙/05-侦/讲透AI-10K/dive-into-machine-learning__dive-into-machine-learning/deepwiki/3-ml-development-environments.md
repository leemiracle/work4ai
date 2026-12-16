<!-- source: DeepWiki mcp.deepwiki.com · repo dive-into-machine-learning/dive-into-machine-learning · page 3 ML Development Environments · fetched 2026-11-19 -->

# ML Development Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the machine learning development environment options recommended in the Dive Into Machine Learning repository. It explains both local installation options and cloud-based alternatives, providing guidance on how to set up your environment for learning machine learning. For information about using these environments within the learning path, see [Learning Path Structure](#2).

## Overview of ML Development Environments

Machine learning development requires specific tools and packages to work with data, build models, and visualize results. The guide recommends several environment options based on different needs and preferences.

### ML Development Environment Structure

```mermaid
flowchart TD
    A["ML Development Environment"] --> B["Local Installation"]
    A --> C["Cloud-Based Options"]
    
    B --> D["Python 3"]
    B --> F["Python Distributions"]
    
    D --> E["Scientific Packages"]
    E --> E1["numpy"]
    E --> E2["pandas"]
    E --> E3["scikit-learn"]
    E --> E4["matplotlib"]
    
    F --> F1["Anaconda"]
    
    C --> G["Binder"]
    C --> H["Deepnote"]
    C --> I["Google Colab"]
    I --> I1["GPU Access"]
```

Sources: [README.md:45-70]()

## Local Installation Options

For learners who prefer to install tools on their own machine, the repository recommends installing:

1. **Python 3**: The recommended Python version for machine learning
2. **Jupyter Notebook**: Interactive computational environment for creating and sharing documents containing live code, equations, visualizations, and text
3. **Scientific computing packages**:
   - `numpy`: Essential for numerical computing
   - `pandas`: Data manipulation and analysis library
   - `scikit-learn`: Machine learning algorithms and tools
   - `matplotlib`: Visualization library

### Anaconda Distribution

The guide specifically recommends the [Anaconda Python distribution](https://www.anaconda.com/download/) for convenient installation. Anaconda bundles Python with numerous data science and machine learning packages in a single, easy installation.

For those with specific virtual environment preferences, the guide notes that you can use any package management tool that works for you (conda, virtualenv, poetry, pipenv).

Sources: [README.md:48-57]()

## Cloud-Based Options

For those who prefer not to install software locally or who need more computing power, several browser-based options are available:

### Comparison of Cloud Platforms

| Platform | Key Features | Best For |
|----------|-------------|----------|
| **Binder** | Jupyter's official choice to try JupyterLab; No account required | Quick experimentation without setup |
| **Deepnote** | Real-time collaboration capabilities | Team projects and collaboration |
| **Google Colab** | Free GPU access; Google Drive integration | Computationally intensive ML tasks |

### Cloud Environment Architecture

```mermaid
flowchart LR
    A["User"] --> B["Web Browser"]
    B --> C["Cloud Platform"]
    C --> D["Jupyter Notebook"]
    D --> E["Python Kernel"]
    E --> F["ML Libraries"]
    F --> F1["numpy"]
    F --> F2["pandas"]
    F --> F3["scikit-learn"]
    F --> F4["matplotlib"]
    
    C --> G["Compute Resources"]
    G --> G1["CPU"]
    G --> G2["RAM"]
    G --> G3["GPU (Colab)"]
    
    C --> H["Storage"]
    H --> H1["Temporary (Binder)"]
    H --> H2["Persistent (Deepnote/Colab)"]
```

The repository also provides links to additional resources for hosted notebook solutions:
- [markusschanta/awesome-jupyter, "Hosted Notebook Solutions"](https://github.com/markusschanta/awesome-jupyter#hosted-notebook-solutions)
- [ml-tooling/best-of-jupyter, "Notebook Environments"](https://github.com/ml-tooling/best-of-jupyter)

Sources: [README.md:60-70]()

## Environment Selection Considerations

When choosing between local installation and cloud-based options, consider these factors:

| Factor | Local Installation | Cloud-Based Options |
|--------|-------------------|---------------------|
| **Setup complexity** | Initial setup required | Minimal to no setup |
| **Computing power** | Limited by local hardware | Access to powerful GPUs/TPUs |
| **Internet requirement** | Works offline | Requires internet connection |
| **Data privacy** | Data stays on your machine | Data stored in cloud |
| **Customization** | Full control over environment | Limited control in some platforms |
| **Persistence** | Always available locally | May have session timeouts |
| **Cost** | Free (uses local resources) | Free tiers available, may have costs for extended use |

Sources: [README.md:47-70]()

## Getting Started with Your Environment

After setting up your environment, the repository recommends:

1. **Learn Jupyter Notebook** (5-10 minutes):
   - Text tutorial: [Learn how to use Jupyter Notebook](http://opentechschool.github.io/python-data-intro/core/notebook.html)
   - Video tutorial: [Jupyter Notebook screencast](https://www.youtube.com/watch?v=qb7FT68tcA8)

2. **Complete an introductory exercise**:
   - Follow [An introduction to machine learning with scikit-learn](http://scikit-learn.org/stable/tutorial/basic/tutorial.html)
   - Practice classifying hand-written digits using scikit-learn

Sources: [README.md:74-82]()

## Environment Setup Workflow

```mermaid
flowchart TD
    A["Start ML Environment Setup"] --> B{"Choose Environment Type"}
    B -->|"Local"| C["Install Python 3"]
    B -->|"Cloud"| D["Choose Cloud Platform"]
    
    C --> E["Option 1: Manual Package Installation"]
    C --> F["Option 2: Install Anaconda"]
    
    E --> G["Install Jupyter Notebook"]
    E --> H["Install numpy, pandas, scikit-learn, matplotlib"]
    
    F --> I["Launch Anaconda Navigator"]
    I --> J["Launch Jupyter Notebook"]
    
    D --> K["Binder: No account needed"]
    D --> L["Deepnote: Create account"]
    D --> M["Google Colab: Use Google account"]
    
    G --> N["Configure Jupyter"]
    H --> N
    J --> N
    K --> O["Start coding in browser"]
    L --> O
    M --> O
    
    N --> P["Launch notebook server"]
    P --> Q["Create new notebook"]
    O --> Q
    
    Q --> R["Begin ML tutorial"]
```

Sources: [README.md:45-77]()

## Troubleshooting Tools

The repository also mentions several useful debugging tools that can be used inside Jupyter notebooks:

- `birdseye`: Visualizes code execution
- `snoop`: Provides detailed logs of execution
- `pandas-log`: Specifically for tracking pandas operations

These tools can be particularly helpful while learning and debugging machine learning workflows.

Sources: [README.md:226-235]()

## Supplement: Learning Pandas

The repository emphasizes the importance of becoming familiar with pandas, which is essential for data manipulation in machine learning. It recommends several resources for learning pandas:

- [Things in Pandas I Wish I'd Had Known Earlier](http://nbviewer.jupyter.org/github/rasbt/python_reference/blob/master/tutorials/things_in_pandas.ipynb)
- [10 Minutes to Pandas](http://pandas.pydata.org/pandas-docs/stable/10min.html)
- [Real World Data Cleanup with Python and Pandas](https://trendct.org/2016/08/05/real-world-data-cleanup-with-python-and-pandas/)

For handling larger-than-memory data, the guide mentions alternatives like `dask` and `vaex`.

Sources: [README.md:205-223]()

## Conclusion

Setting up an appropriate development environment is a crucial first step in your machine learning journey. Whether you choose a local installation with Anaconda or a cloud-based solution like Google Colab, the key is to get started with a functioning environment that allows you to begin exploring machine learning concepts hands-on.

After setting up your environment, you'll be ready to move on to the [Core ML Concepts and Tools](#2.2) section of the learning path.

---

