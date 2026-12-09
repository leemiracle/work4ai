<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 2 System Architecture · fetched 2026-11-28 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [scripts/release_process.txt](scripts/release_process.txt)
- [shared/vis/package.json](shared/vis/package.json)

</details>



This document provides an overview of the InterpretML system architecture, explaining the relationship between its core components, package structure, and interfaces. It focuses on the high-level design of the system rather than specific algorithms or models. For information about specific explainers like the Explainable Boosting Machine (EBM), see [EBM](#3). For details on the Python interface, see [Python Interface](#4).

## High-Level Architecture Overview

InterpretML consists of several key components that work together to provide interpretable machine learning capabilities.

```mermaid
flowchart TB
    subgraph "InterpretML System Architecture"
        direction TB
        
        libebm["libebm (C++ Core)"]
        interpCore["interpret-core Package"]
        interpPy["interpret Package"]
        interpR["R Package"]
        
        subgraph "Explainer Types"
            glassbox["Glassbox Models
            (Inherently Interpretable)"]
            blackbox["Blackbox Explainers
            (Model-Agnostic)"]
            greybox["Greybox Explainers
            (Model-Specific)"]
        end
        
        subgraph "Interfaces"
            pyAPI["Python API"]
            rAPI["R API"]
        end
        
        subgraph "Visualization"
            vizSystem["Visualization System"]
        end
        
        libebm --> interpCore
        libebm --> interpR
        
        interpCore --> interpPy
        interpCore --> glassbox
        interpCore --> blackbox
        interpCore --> greybox
        
        interpCore --> vizSystem
        interpR --> vizSystem
        
        interpPy --> pyAPI
        interpR --> rAPI
    end
```

Sources:
- [README.md:16-25]()
- [python/interpret-core/setup.py:1-50]()
- [python/interpret/setup.py:1-54]()

The architecture follows a core-wrapper pattern where performance-critical algorithms are implemented in C++ (libebm) with Python and R wrappers providing higher-level interfaces. This enables efficient computation while maintaining language-specific idioms.

## Package Structure

InterpretML's codebase is organized into several packages with different responsibilities:

```mermaid
flowchart TB
    subgraph "Package Structure"
        direction TB
        
        interpret_core["interpret-core
        Core functionality
        Lower-level APIs"]
        
        interpret["interpret
        Meta-package
        User-friendly APIs"]
        
        libebm["libebm
        C++ EBM Implementation
        Performance-critical code"]
        
        vis["shared/vis
        JavaScript visualization
        components"]
        
        r_pkg["R Package
        R language interface"]
        
        libebm --> interpret_core
        libebm --> r_pkg
        vis --> interpret_core
        interpret_core --> interpret
    end
```

Sources:
- [python/interpret-core/setup.py:161-208]()
- [python/interpret/setup.py:16-53]()
- [CHANGELOG.md:513-520]()

### interpret-core

The `interpret-core` package is the foundation of the Python implementation. It provides the core functionality with minimal dependencies. This package includes:

- Native C++ bindings to libebm
- Core explainer implementations
- Base visualization system
- Data handling utilities

The package uses an extension system for optional components, making it more modular and reducing unnecessary dependencies.

### interpret

The `interpret` package is a meta-package that includes `interpret-core` with all optional dependencies. It provides a more convenient installation experience for users who want the full functionality without worrying about individual dependencies.

Sources:
- [python/interpret/setup.py:16-53]()
- [CHANGELOG.md:513-520]()

## Core Components

### libebm (C++ Implementation)

`libebm` is the native C++ implementation of the Explainable Boosting Machine algorithm. It's designed for performance and efficiency, handling the computationally intensive aspects of model training and inference.

```mermaid
flowchart TB
    subgraph "libebm Architecture"
        direction TB
        
        booster["BoosterCore
        Training Engine"]
        
        interaction["InteractionCore
        Feature Interaction Detection"]
        
        dataset["Dataset Processing"]
        
        binning["Binning & Discretization"]
        
        compute["SIMD-Optimized Computation"]
        
        booster <--> dataset
        booster <--> binning
        booster <--> compute
        
        interaction <--> dataset
        interaction <--> binning
        interaction <--> compute
    end
```

Sources:
- [.github/workflows/ci.yml:18-106]()
- [README.md:38-39]()
- [CHANGELOG.md:42-67]()

The native C++ layer is optimized using SIMD (Single Instruction, Multiple Data) instructions for parallel processing, which significantly improves performance. The library supports various CPU architectures and operating systems, including:

| Platform | Architectures | File Format |
|----------|--------------|-------------|
| Windows  | x64, x86     | .dll, .pdb  |
| Linux    | x64, ARM     | .so         |
| macOS    | x64, ARM     | .dylib      |

Sources:
- [python/interpret-core/setup.py:180-201]()
- [CHANGELOG.md:42-67]()
- [CHANGELOG.md:138-140]()

### Python Packages

The Python interface consists of two main packages:

1. **interpret-core**: Core functionality with minimal dependencies
2. **interpret**: Meta-package that includes interpret-core with all optional dependencies

```mermaid
flowchart TB
    subgraph "Python Package Structure"
        direction TB
        
        subgraph "interpret-core"
            api["interpret.api
            Base classes and templates"]
            
            blackbox["interpret.blackbox
            Model-agnostic explainers"]
            
            glassbox["interpret.glassbox
            Inherently interpretable models"]
            
            greybox["interpret.greybox
            Model-specific explainers"]
            
            utils["interpret.utils
            Shared utilities"]
            
            visual["interpret.visual
            Visualization components"]
            
            provider["interpret.provider
            Compute and visualization providers"]
            
            native["interpret.root
            Native code bindings"]
        end
        
        subgraph "interpret"
            meta["Meta-package importing
            from interpret-core"]
        end
        
        meta --> api
        meta --> blackbox
        meta --> glassbox
        meta --> greybox
        meta --> utils
        meta --> visual
        meta --> provider
    end
```

Sources:
- [python/interpret-core/interpret-core.pyproj:25-109]()
- [python/interpret/setup.py:16-53]()

The `interpret-core` package has a modular structure with subpackages organized by functionality:

- **interpret.api**: Contains base classes and templates for explainers
- **interpret.blackbox**: Model-agnostic explainers like LIME, SHAP, PDP
- **interpret.glassbox**: Inherently interpretable models like EBM, APLR, Decision Trees
- **interpret.greybox**: Model-specific explainers like TreeInterpreter
- **interpret.utils**: Shared utilities for data handling, preprocessing
- **interpret.visual**: Components for visualizing explanations
- **interpret.provider**: Compute and visualization providers for different environments
- **interpret.ext**: Extension system for optional components

Sources:
- [python/interpret-core/interpret-core.pyproj:33-107]()

## Build and Distribution System

InterpretML employs a sophisticated build system to support multiple platforms and programming languages.

```mermaid
flowchart TB
    subgraph "Build and Distribution"
        direction TB
        
        source["Source Code Repository"]
        
        subgraph "Build Process"
            native["Native Code Build (libebm)"]
            python["Python Package Build"]
            r["R Package Build"]
            js["JavaScript Visualization Build"]
        end
        
        subgraph "Artifacts"
            lib["Shared Libraries
            (.dll, .so, .dylib)"]
            
            bdist["Python Wheel Packages
            (bdist)"]
            
            sdist["Source Distributions
            (sdist)"]
            
            npm["NPM Package
            (interpret-inline)"]
            
            r_pkg["R Package
            (interpret)"]
        end
        
        subgraph "Distribution Channels"
            pypi["PyPI"]
            conda["conda-forge"]
            cran["CRAN"]
            npm_reg["NPM Registry"]
        end
        
        source --> native
        source --> python
        source --> r
        source --> js
        
        native --> lib
        python --> bdist
        python --> sdist
        js --> npm
        r --> r_pkg
        
        lib --> bdist
        npm --> bdist
        
        bdist --> pypi
        sdist --> pypi
        bdist --> conda
        sdist --> conda
        r_pkg --> cran
        npm --> npm_reg
    end
```

Sources:
- [.github/workflows/ci.yml:177-284]()
- [scripts/release_process.txt:14-221]()

The build process is orchestrated through GitHub Actions workflows. The key steps include:

1. Building native code (libebm) for multiple platforms and architectures
2. Building the JavaScript visualization components
3. Creating Python packages (bdist and sdist)
4. Building the R package
5. Publishing to distribution channels (PyPI, conda-forge, CRAN, NPM)

The system uses setuptools commands to handle different build scenarios:

- **SDistCommand**: Creates source distributions with native code included
- **BuildCommand**: Builds the package, handling native code appropriately
- **InstallCommand**: Installs the package

Sources:
- [python/interpret-core/setup.py:112-151]()
- [.github/workflows/ci.yml:177-284]()

## Extension System

InterpretML provides an extension system that allows for modular components and optional dependencies.

```mermaid
flowchart TB
    subgraph "Extension System"
        direction TB
        
        entry["Entry Points System"]
        
        subgraph "Extension Types"
            blackbox_ext["blackbox_explainer"]
            data_ext["data_explainer"]
            perf_ext["perf_explainer"]
            glassbox_ext["glassbox_explainer"]
            greybox_ext["greybox_explainer"]
            provider_ext["provider"]
        end
        
        subgraph "Optional Dependencies"
            lime["lime"]
            sensitivity["sensitivity (SALib)"]
            shap["shap"]
            skoperules["skope-rules"]
            treeinterpreter["treeinterpreter"]
            aplr["aplr"]
            dash["dash"]
        end
        
        entry --> blackbox_ext
        entry --> data_ext
        entry --> perf_ext
        entry --> glassbox_ext
        entry --> greybox_ext
        entry --> provider_ext
        
        lime --> blackbox_ext
        sensitivity --> blackbox_ext
        shap --> blackbox_ext
        skoperules --> glassbox_ext
        treeinterpreter --> greybox_ext
        aplr --> glassbox_ext
        dash --> provider_ext
    end
```

Sources:
- [python/interpret-core/setup.py:221-239]()
- [python/interpret-core/setup.py:247-281]()
- [python/interpret/setup.py:16-53]()

The extension system uses Python's entry points mechanism to register components. This allows for:

- Optional dependencies that are only loaded when needed
- Third-party extensions without modifying the core codebase
- Modular architecture that supports different environments

The entry points are defined in the `setup.py` file:

```
entry_points={
    "interpret_ext_blackbox": [
        "ExampleBlackboxExplainer = interpret.ext.examples:ExampleBlackboxExplainer"
    ],
    "interpret_ext_data": [
        "ExampleDataExplainer = interpret.ext.examples:ExampleDataExplainer"
    ],
    # ...other entry points
}
```

Sources:
- [python/interpret-core/setup.py:221-239]()

## Visualization System

The visualization system is a critical component that makes explanations accessible and understandable.

```mermaid
flowchart TB
    subgraph "Visualization Architecture"
        direction TB
        
        explanation["Explanation Object"]
        
        provider["Visualize Provider
        (select appropriate renderer)"]
        
        subgraph "Renderers"
            dashboard["Dashboard Renderer
            (Interactive multi-viz)"]
            
            inline["Inline Renderer
            (Notebook environments)"]
            
            viz_plotly["Plotly Renderer
            (Direct visualization)"]
        end
        
        subgraph "JavaScript Components"
            js_bundle["interpret-inline.js
            (NPM Package)"]
            
            plotly["Plotly.js"]
            
            dash_comp["Dash Components"]
        end
        
        explanation --> provider
        provider --> dashboard
        provider --> inline
        provider --> viz_plotly
        
        dashboard --> dash_comp
        inline --> js_bundle
        viz_plotly --> plotly
    end
```

Sources:
- [shared/vis/package.json:1-51]()
- [python/interpret-core/setup.py:82-111]()
- [README.md:79-103]()

The visualization system supports different environments:

- **Jupyter notebooks** with interactive visualizations
- **Cloud notebook environments** (like Azure ML) using CDN-hosted JavaScript
- **Standalone dashboard** applications
- **Local web server** for detailed explorations

The system detects the environment and selects the appropriate visualization provider. Users can also explicitly set the provider:

```python
from interpret import set_visualize_provider
from interpret.provider import InlineProvider
set_visualize_provider(InlineProvider())
```

Sources:
- [CHANGELOG.md:376-389]()
- [README.md:79-103]()

## Integration with External Systems

InterpretML is designed to integrate with various external systems and environments.

```mermaid
flowchart TB
    subgraph "External Integrations"
        direction TB
        
        interpret["InterpretML"]
        
        subgraph "Development Environments"
            jupyter["Jupyter Notebooks"]
            colab["Google Colab"]
            az_notebooks["Azure Notebooks"]
            streamlit["Streamlit"]
        end
        
        subgraph "ML Frameworks"
            sklearn["scikit-learn"]
            custom["Custom Models"]
            pandas["Pandas DataFrames"]
        end
        
        subgraph "Deployment Environments"
            docker["Docker Containers"]
            conda["Conda Environments"]
            pip["Pip Installations"]
        end
        
        interpret <--> jupyter
        interpret <--> colab
        interpret <--> az_notebooks
        interpret <--> streamlit
        
        interpret <--> sklearn
        interpret <--> custom
        interpret <--> pandas
        
        interpret <--> docker
        interpret <--> conda
        interpret <--> pip
    end
```

Sources:
- [README.md:3-8]()
- [CHANGELOG.md:186-191]()
- [CHANGELOG.md:369-372]()

InterpretML provides integration with:

- **Notebook environments**: Jupyter, Google Colab, Azure Notebooks
- **ML frameworks**: scikit-learn compatible API
- **Data formats**: Native support for pandas DataFrames, numpy arrays
- **Deployment environments**: Docker, conda, pip

The system also provides compatibility with cloud environments, including automatic detection and adaptation:

| Environment | Visualization Approach | Notes |
|-------------|------------------------|-------|
| Local Jupyter | Interactive dashboard | Full functionality |
| Google Colab | Inline rendering | Uses CDN for JavaScript |
| Azure ML | Inline rendering | Uses CDN for JavaScript |
| Streamlit | Custom rendering | Added in v0.4.1 |

Sources:
- [CHANGELOG.md:186-191]()
- [README.md:3-8]()

## Dependencies and Requirements

InterpretML has been designed with careful consideration of dependencies to ensure wide compatibility while providing rich functionality.

### Core Dependencies

The essential dependencies required for the base functionality:

- **numpy** (≥1.25): For numerical operations
- **pandas** (≥0.19.2): For data handling
- **scikit-learn** (≥0.18.1): For model integration
- **joblib** (≥0.11): For parallel processing

### Optional Dependencies

Additional dependencies for extended functionality:

| Component | Dependencies | Purpose |
|-----------|--------------|---------|
| Visualization | plotly (≥3.8.1) | Interactive plots |
| Dashboard | dash (≥2.0.0, <3.0.0), dash-cytoscape (≥0.1.1), gevent (≥1.3.6) | Interactive dashboard |
| LIME | lime (≥0.1.1.33) | Local explanations |
| SHAP | shap (≥0.28.5), dill (≥0.2.5) | Feature contribution |
| Sensitivity | SALib (≥1.3.3) | Sensitivity analysis |
| APLR | aplr (≥10.6.1) | Automatic Piecewise Linear Regression |

Sources:
- [python/interpret-core/setup.py:241-281]()
- [python/interpret/setup.py:16-53]()

## Platform Support

InterpretML is designed to work across multiple platforms and environments:

- **Operating Systems**: Windows, Linux, macOS
- **Python Versions**: 3.9, 3.10, 3.11, 3.12
- **CPU Architectures**: x64, ARM (macOS and Linux)

Native code optimizations are provided for different architectures:

- **SIMD Acceleration**: AVX2, AVX-512 on supported CPUs
- **ARM Support**: Optimized code for ARM processors

Sources:
- [python/interpret-core/setup.py:180-201]()
- [python/interpret-core/setup.py:209-219]()
- [CHANGELOG.md:42-67]()
- [CHANGELOG.md:139-140]()

---

