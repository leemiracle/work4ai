# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [scripts/release_process.txt](scripts/release_process.txt)

</details>



This document provides an introduction to the InterpretML repository, explaining its purpose, main components, and the types of models and explainers it contains. For detailed information about the system architecture, see [System Architecture](#2).

## Purpose and Scope

InterpretML is an open-source package that incorporates state-of-the-art machine learning interpretability techniques under one roof. It allows you to train inherently interpretable models (glassbox) and explain blackbox systems. With InterpretML, you can understand your model's global behavior or the reasons behind individual predictions.

Interpretability is essential for:
- Model debugging - Identifying why models make mistakes
- Feature engineering - Improving model performance
- Detecting fairness issues - Identifying if models discriminate
- Human-AI cooperation - Understanding and trusting model decisions
- Regulatory compliance - Meeting legal requirements
- High-risk applications - Healthcare, finance, judicial, and other domains where decisions have significant consequences

Sources: [README.md:12-24]()

## System Components

InterpretML consists of several key components that work together to provide a comprehensive framework for model interpretability:

```mermaid
flowchart TB
    subgraph "InterpretML System Components"
        direction TB
        
        subgraph "Core Implementation"
            libebm["libebm\nC++ EBM Implementation"]
            interpretCore["interpret-core\nPython Core Package"]
            interpretR["R Package"]
        end
        
        subgraph "Model Types"
            glassbox["Glassbox Models\n(Inherently Interpretable)"]
            blackbox["Blackbox Explainers\n(Model-Agnostic)"]
            greybox["Greybox Models\n(Model-Specific)"]
        end
        
        subgraph "User Interfaces"
            pyAPI["Python API"]
            rAPI["R API"]
            vizSystem["Visualization System"]
        end
        
        libebm --> interpretCore
        libebm --> interpretR
        
        interpretCore --> glassbox
        interpretCore --> blackbox
        interpretCore --> greybox
        
        glassbox --> pyAPI
        blackbox --> pyAPI
        greybox --> pyAPI
        
        interpretR --> rAPI
        
        pyAPI --> vizSystem
        rAPI --> vizSystem
    end
```

Sources: [README.md:16-24](), [.github/workflows/ci.yml:1-764]()

## Model Types and Explainers

InterpretML supports three main types of interpretability approaches:

### Glassbox Models

These are inherently interpretable models that provide transparency by design:

- **Explainable Boosting Machine (EBM)** - The flagship model that combines accuracy and interpretability
- **Linear/Logistic Regression** - Traditional interpretable models
- **Decision Tree** - Tree-based models with transparent decision paths
- **Decision Rule List** - Rule-based models for intuitive decision making
- **APLR (Approximate Piece-wise Linear Regression)** - Piece-wise linear models for interpretable regression

### Blackbox Explainers

These techniques help explain any model, regardless of its internal structure:

- **SHAP** - Shapley values for feature attribution
- **LIME** - Local interpretable model-agnostic explanations
- **Partial Dependence** - Shows the marginal effect of features
- **Morris Sensitivity Analysis** - Identifies influential parameters

### Greybox Explainers

These leverage knowledge of specific model types for better explanations:

- **Tree Interpreter** - Explains tree-based models
- **SHAP Tree** - Optimized SHAP implementation for tree models

```mermaid
flowchart LR
    subgraph "Code-to-Concept Mapping"
        direction TB
        
        subgraph "InterpretML Explainers"
            direction TB
            
            subgraph "Glassbox"
                EBM["ExplainableBoostingClassifier\nExplainableBoostingRegressor"]
                LR["LinearRegression\nLogisticRegression"]
                DT["DecisionTreeClassifier\nDecisionTreeRegressor"]
                DR["RuleListClassifier"]
                APLR["APLRClassifier\nAPLRRegressor"]
            end
            
            subgraph "Blackbox"
                SHAP["ShapKernel"]
                LIME["LimeTabular"]
                PDP["PartialDependence"]
                MORRIS["MorrisSensitivity"]
            end
            
            subgraph "Greybox"
                TI["TreeInterpreter"]
                ST["ShapTree"]
            end
        end
        
        subgraph "import_paths"
            direction TB
            glass_import["from interpret.glassbox import ..."]
            black_import["from interpret.blackbox import ..."]
            grey_import["from interpret.ext import ..."]
        end
        
        glass_import --> EBM & LR & DT & DR & APLR
        black_import --> SHAP & LIME & PDP & MORRIS
        grey_import --> TI & ST
    end
```

Sources: [README.md:53-63]()

## The Explainable Boosting Machine (EBM)

The flagship model in InterpretML is the Explainable Boosting Machine (EBM), which provides state-of-the-art accuracy while maintaining interpretability.

Key features of EBM:
- Combines modern ML techniques (bagging, gradient boosting, automatic interaction detection)
- Built on Generalized Additive Models (GAMs)
- Provides global and local explanations
- Performance comparable to random forests and gradient boosted trees
- Editable by domain experts

EBMs work by learning feature functions for each feature, and interaction functions for pairs of features, making them both flexible and interpretable.

```mermaid
flowchart TB
    subgraph "EBM Data Flow"
        direction LR
        rawData["Raw Input Data"] --> preprocessing["EBMPreprocessor\nData Preprocessing"]
        preprocessing --> binning["Feature Binning\nDiscretization"]
        binning --> boosting["Gradient Boosting\nBoosterCore"]
        boosting --> interactionDetection["Interaction Detection\nInteractionCore"]
        interactionDetection --> finalModel["Trained EBM Model"]
        finalModel --> explanations["Model Explanations\nGlobal & Local"]
        
        subgraph "Performance Optimizations"
            simd["SIMD Acceleration"]
            parallelization["Parallel Processing\nOuter/Inner Bags"]
            bagging["Bagging"]
        end
        
        simd -.-> boosting
        parallelization -.-> boosting
        bagging -.-> boosting
    end
```

Sources: [README.md:37-48](), [docs/interpret/hyperparameters.md:1-142]()

## Explanation Types

InterpretML provides two main types of explanations:

1. **Global Explanations**: Describe overall model behavior and feature importance
2. **Local Explanations**: Explain individual predictions

The visualization system allows you to view and interact with these explanations through a comprehensive dashboard.

```mermaid
flowchart TB
    subgraph "From Model to Explanations"
        direction TB
        
        model["Fitted Model\n(EBM, LIME, SHAP, etc.)"]
        
        model --> global["explain_global()"]
        model --> local["explain_local()"]
        
        global --> globalViz["Global Visualizations\nFeature Importance\nFeature Plots"]
        local --> localViz["Local Visualizations\nIndividual Prediction\nExplanations"]
        
        globalViz & localViz --> dashboard["Interactive Dashboard\nshow()"]
    end
```

Sources: [README.md:79-102]()

## Integration with Existing ML Workflows

InterpretML is designed to be easily integrated into existing machine learning workflows:

```python
# Train a glassbox model
from interpret.glassbox import ExplainableBoostingClassifier
ebm = ExplainableBoostingClassifier()
ebm.fit(X_train, y_train)

# Understand the model
from interpret import show
ebm_global = ebm.explain_global()
show(ebm_global)

# Understand individual predictions
ebm_local = ebm.explain_local(X_test, y_test)
show(ebm_local)
```

InterpretML also supports differential privacy through `DPExplainableBoostingClassifier` and `DPExplainableBoostingRegressor` for privacy-preserving machine learning.

Sources: [README.md:65-116]()

## Distribution and Platforms

InterpretML is available through various distribution channels:

| Platform | Installation Method |
|----------|---------------------|
| PyPI     | `pip install interpret` |
| Conda    | `conda install -c conda-forge interpret` |
| GitHub   | Clone the repository at [https://github.com/interpretml/interpret](https://github.com/interpretml/interpret) |

The package supports Python 3.7+ on Linux, Mac, and Windows platforms.

Sources: [README.md:28-35](), [.github/workflows/ci.yml:167-222](), [scripts/release_process.txt:1-270]()

## Repository Structure

The repository is organized into several key components:

```mermaid
flowchart TB
    subgraph "Repository Structure"
        direction TB
        
        repo["interpretml/interpret"]
        
        repo --> cpp["shared/libebm\nC++ Core Implementation"]
        repo --> pyCore["python/interpret-core\nPython Core Package"]
        repo --> pyInterpret["python/interpret\nPython User Package"]
        repo --> rPackage["R/\nR Package"]
        repo --> vis["shared/vis\nVisualization Components"]
        repo --> docs["docs/\nDocumentation"]
        repo --> examples["docs/interpret/python/examples\nExample Notebooks"]
        
        cpp --> pyCore
        vis --> pyCore
        pyCore --> pyInterpret
    end
```

Sources: [README.md:16-24](), [.github/workflows/ci.yml:110-152](), [R/DESCRIPTION:1-19]()

## Next Steps

For more detailed information about the internal system architecture, see [System Architecture](#2). For information about the Explainable Boosting Machine implementation, see [Explainable Boosting Machine (EBM)](#3).

---

# Page: System Architecture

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

# Page: Core C++ Implementation (libebm)

# Core C++ Implementation (libebm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shared/libebm/ApplyTermUpdate.cpp](shared/libebm/ApplyTermUpdate.cpp)
- [shared/libebm/BoosterCore.cpp](shared/libebm/BoosterCore.cpp)
- [shared/libebm/BoosterCore.hpp](shared/libebm/BoosterCore.hpp)
- [shared/libebm/BoosterShell.cpp](shared/libebm/BoosterShell.cpp)
- [shared/libebm/CalcInteractionStrength.cpp](shared/libebm/CalcInteractionStrength.cpp)
- [shared/libebm/DataSetBoosting.cpp](shared/libebm/DataSetBoosting.cpp)
- [shared/libebm/DataSetBoosting.hpp](shared/libebm/DataSetBoosting.hpp)
- [shared/libebm/DataSetInteraction.cpp](shared/libebm/DataSetInteraction.cpp)
- [shared/libebm/DataSetInteraction.hpp](shared/libebm/DataSetInteraction.hpp)
- [shared/libebm/GenerateTermUpdate.cpp](shared/libebm/GenerateTermUpdate.cpp)
- [shared/libebm/InitializeGradientsAndHessians.cpp](shared/libebm/InitializeGradientsAndHessians.cpp)
- [shared/libebm/InteractionCore.cpp](shared/libebm/InteractionCore.cpp)
- [shared/libebm/InteractionCore.hpp](shared/libebm/InteractionCore.hpp)
- [shared/libebm/InteractionShell.cpp](shared/libebm/InteractionShell.cpp)
- [shared/libebm/PartitionOneDimensionalBoosting.cpp](shared/libebm/PartitionOneDimensionalBoosting.cpp)
- [shared/libebm/PartitionRandomBoosting.cpp](shared/libebm/PartitionRandomBoosting.cpp)
- [shared/libebm/SplitPosition.hpp](shared/libebm/SplitPosition.hpp)
- [shared/libebm/TensorTotalsBuild.cpp](shared/libebm/TensorTotalsBuild.cpp)
- [shared/libebm/TensorTotalsSum.hpp](shared/libebm/TensorTotalsSum.hpp)
- [shared/libebm/TreeNode.hpp](shared/libebm/TreeNode.hpp)
- [shared/libebm/bridge/common.hpp](shared/libebm/bridge/common.hpp)
- [shared/libebm/compute/BinSumsBoosting.hpp](shared/libebm/compute/BinSumsBoosting.hpp)
- [shared/libebm/compute/BinSumsInteraction.hpp](shared/libebm/compute/BinSumsInteraction.hpp)
- [shared/libebm/compute/Objective.hpp](shared/libebm/compute/Objective.hpp)
- [shared/libebm/compute/approximate_math.hpp](shared/libebm/compute/approximate_math.hpp)
- [shared/libebm/compute/avx2_ebm/avx2_32.cpp](shared/libebm/compute/avx2_ebm/avx2_32.cpp)
- [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp](shared/libebm/compute/avx512f_ebm/avx512f_32.cpp)
- [shared/libebm/compute/cpu_ebm/cpu_64.cpp](shared/libebm/compute/cpu_ebm/cpu_64.cpp)
- [shared/libebm/compute/cuda_ebm/cuda_32.cu](shared/libebm/compute/cuda_ebm/cuda_32.cu)
- [shared/libebm/compute/math.hpp](shared/libebm/compute/math.hpp)
- [shared/libebm/compute/objectives/LogLossBinaryObjective.hpp](shared/libebm/compute/objectives/LogLossBinaryObjective.hpp)
- [shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp](shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp)
- [shared/libebm/compute/objectives/RmseRegressionObjective.hpp](shared/libebm/compute/objectives/RmseRegressionObjective.hpp)
- [shared/libebm/dataset_shared.cpp](shared/libebm/dataset_shared.cpp)
- [shared/libebm/dataset_shared.hpp](shared/libebm/dataset_shared.hpp)
- [shared/libebm/ebm_internal.hpp](shared/libebm/ebm_internal.hpp)
- [shared/libebm/ebm_stats.hpp](shared/libebm/ebm_stats.hpp)
- [shared/libebm/tests/boosting_unusual_inputs.cpp](shared/libebm/tests/boosting_unusual_inputs.cpp)

</details>



The Core C++ Implementation (libebm) is the performance-critical foundation of InterpretML, containing the native implementation of the Explainable Boosting Machine (EBM) algorithm. This page describes the architecture, components, and algorithms of the C++ library that powers the higher-level Python and R interfaces. For information about the Python interface, see [Python Interface](#4).

## Architecture Overview

Libebm is designed with performance and portability in mind, leveraging hardware acceleration where available while maintaining a consistent API across platforms.

```mermaid
flowchart TD
    subgraph "libebm Architecture"
        direction TB
        
        core["BoosterCore/InteractionCore
        Core algorithm implementation"]
        
        shell["BoosterShell/InteractionShell
        Memory & state management"]
        
        boosting["Boosting Implementation
        Gradient boosting logic"]
        
        interaction["Interaction Detection
        Feature interaction analysis"]
        
        compute["Compute Layer
        Hardware-specific optimizations"]
        
        objectives["Objective Functions
        Loss functions & metrics"]
        
        binning["Binning & Discretization
        Feature preprocessing"]
        
        tensors["Tensor Operations
        Multidimensional data handling"]
        
        core --> shell
        shell --> boosting
        shell --> interaction
        
        boosting --> compute
        interaction --> compute
        boosting --> objectives
        boosting --> binning
        boosting --> tensors
        
        compute --> |"CPU (64-bit)"| cpu[CPU Implementation]
        compute --> |"AVX2"| avx2[AVX2 Implementation]
        compute --> |"AVX512F"| avx512[AVX512F Implementation]
        compute --> |"CUDA"| cuda[CUDA Implementation]
    end
```

Sources: [shared/libebm/BoosterCore.cpp:132-138](), [shared/libebm/BoosterCore.hpp](), [shared/libebm/InteractionCore.cpp:40-64](), [shared/libebm/BoosterShell.cpp]()

## Core Components

### BoosterCore and BoosterShell

The key classes managing the EBM boosting process are:

- **BoosterCore**: Maintains the algorithm state, model parameters, and training data
- **BoosterShell**: Acts as a wrapper around BoosterCore to manage memory and facilitate operations

```mermaid
classDiagram
    class BoosterCore {
        -m_REFERENCE_COUNT: atomic~size_t~
        -m_cScores: size_t
        -m_cTerms: size_t
        -m_cInnerBags: size_t
        -m_cFeatures: size_t
        -m_apTerms: Term**
        -m_aFeatures: FeatureBoosting*
        -m_trainingSet: DataSetBoosting
        -m_validationSet: DataSetBoosting
        -m_apCurrentTermTensors: Tensor**
        -m_apBestTermTensors: Tensor**
        -m_bUseApprox: BoolEbm
        -m_bHessian: BoolEbm
        -m_objectiveCpu: ObjectiveWrapper
        -m_objectiveSIMD: ObjectiveWrapper
        
        +GetCountScores(): size_t
        +IsHessian(): bool
        +InitializeTensors(): ErrorEbm
        +Free(BoosterCore*): void
    }
    
    class BoosterShell {
        -m_pBoosterCore: BoosterCore*
        -m_iTermCurrent: size_t
        -m_pTermUpdate: Tensor*
        -m_pInnerTermUpdate: Tensor*
        -m_pSmallChangeToModelOverwriteSingleSample: void*
        -m_boostingMainBins: BinBase*
        -m_aTreeNodesSplits: void*
        -m_aGradHess: void*
        
        +GetBoosterCore(): BoosterCore*
        +GetTermIndex(): size_t
        +SetTermIndex(size_t): void
        +Free(BoosterShell*): void
    }
    
    BoosterShell --> BoosterCore: references
```

Sources: [shared/libebm/BoosterCore.cpp:122-137](), [shared/libebm/BoosterCore.hpp](), [shared/libebm/BoosterShell.cpp]()

### InteractionCore and InteractionShell

Similar to the boosting components, interaction detection is managed by:

- **InteractionCore**: Handles feature interaction calculation
- **InteractionShell**: Manages state during interaction detection

Sources: [shared/libebm/InteractionCore.cpp:40-64](), [shared/libebm/InteractionShell.cpp]()

### Tensor Structure

Tensors are multi-dimensional arrays that store model updates and other feature-related data:

```mermaid
classDiagram
    class Tensor {
        -m_cDimensions: size_t
        -m_cTensorScores: size_t
        -m_bExpanded: bool
        -m_aDimensions: size_t[]
        -m_aSplits: UIntSplit*
        -m_aValues: FloatScore*
        
        +Allocate(size_t, size_t): Tensor*
        +Expand(const Term*): ErrorEbm
        +GetTensorScoresPointer(): FloatScore*
        +Reset(): void
    }
```

Sources: [shared/libebm/BoosterCore.cpp:63-120]()

### TreeNode Structure

TreeNodes are used during the partitioning process to find the best splits:

```mermaid
classDiagram
    class TreeNode {
        -m_UNION: union
        -BEFORE_GetBinFirst(): const void**
        -BEFORE_GetBinLast(): const void**
        -AFTER_GetSplitGain(): FloatCalc
        -GetBin(): Bin*
        
        +Init(): void
        +AFTER_IsSplit(): bool
        +AFTER_IsSplittable(): bool
        +AFTER_RejectSplit(): void
        +DECONSTRUCT_TraverseLeftAndMark(): TreeNode*
    }
```

Sources: [shared/libebm/TreeNode.hpp](), [shared/libebm/PartitionOneDimensionalBoosting.cpp:208-258]()

## Boosting Process

The boosting process is the core algorithm of EBM and consists of several key steps:

1. **Generating Term Updates**: The `GenerateTermUpdate` function is the entry point for creating updates for a single term
2. **Partitioning**: Finding the best splits in the feature space
3. **Applying Updates**: Updating the model with the calculated changes

```mermaid
flowchart TD
    generateUpdate["GenerateTermUpdate
    Entry point for boosting"]
    
    subgraph "Boosting Types"
        zeroDim["BoostZeroDimensional
        For intercept terms"]
        singleDim["BoostSingleDimensional
        For individual features"]
        multiDim["BoostMultiDimensional
        For interactions"]
        random["BoostRandom
        For differential privacy"]
    end
    
    subgraph "Partitioning"
        oneDim["PartitionOneDimensionalBoosting
        Find best splits for one feature"]
        multiTree["PartitionMultiDimensionalTree
        Find best splits for interactions"]
        multiCorner["PartitionMultiDimensionalCorner
        Simplified interaction splits"]
        randomSplit["PartitionRandomBoosting
        Random splits for privacy"]
    end
    
    applyUpdate["ApplyTermUpdate
    Update model with new splits"]
    
    generateUpdate --> zeroDim
    generateUpdate --> singleDim
    generateUpdate --> multiDim
    generateUpdate --> random
    
    singleDim --> oneDim
    multiDim --> multiTree
    multiDim --> multiCorner
    random --> randomSplit
    
    zeroDim --> applyUpdate
    oneDim --> applyUpdate
    multiTree --> applyUpdate
    multiCorner --> applyUpdate
    randomSplit --> applyUpdate
```

Sources: [shared/libebm/GenerateTermUpdate.cpp:714-769](), [shared/libebm/GenerateTermUpdate.cpp:160-222](), [shared/libebm/GenerateTermUpdate.cpp:224-283](), [shared/libebm/GenerateTermUpdate.cpp:290-664](), [shared/libebm/GenerateTermUpdate.cpp:666-706](), [shared/libebm/PartitionOneDimensionalBoosting.cpp](), [shared/libebm/ApplyTermUpdate.cpp]()

### Partitioning Algorithm

The partitioning process is a critical step that determines where to split features to maximize gain:

1. **Find Best Split Gain**: Evaluates potential splits to find one with the highest gain
2. **Bin Accumulation**: Accumulates statistics in bins for evaluation
3. **Tree Building**: Constructs a decision tree to represent the partition

Sources: [shared/libebm/PartitionOneDimensionalBoosting.cpp:476-895](), [shared/libebm/compute/BinSumsBoosting.hpp]()

## Interaction Detection

Interaction detection determines the strength of interactions between features:

```mermaid
flowchart LR
    calcInteraction["CalcInteractionStrength
    Entry point for interaction detection"]
    
    subgraph "Interaction Methods"
        straight["PartitionMultiDimensionalStraight
        Direct interaction calculation"]
        full["PartitionMultiDimensionalFull
        Complete interaction analysis"]
    end
    
    subgraph "Supporting Operations"
        binSums["BinSumsInteraction
        Accumulate statistics"]
        tensorTotals["TensorTotalsBuild
        Create feature tensor"]
    end
    
    calcInteraction --> straight
    calcInteraction --> full
    
    straight --> binSums
    full --> binSums
    straight --> tensorTotals
    full --> tensorTotals
```

Sources: [shared/libebm/CalcInteractionStrength.cpp:119-384](), [shared/libebm/compute/BinSumsInteraction.hpp]()

## Performance Optimizations

### SIMD Acceleration

The library includes specialized implementations for different CPU instruction sets:

```mermaid
flowchart TD
    subgraph "Compute Implementations"
        cpu["CPU (64-bit)
        Basic implementation"]
        
        avx2["AVX2 (32-bit)
        8-wide SIMD"]
        
        avx512["AVX512F (32-bit)
        16-wide SIMD"]
        
        cuda["CUDA (32-bit)
        GPU acceleration"]
    end
    
    objective["Objective Functions"]
    
    objective --> cpu
    objective --> avx2
    objective --> avx512
    objective --> cuda
```

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp](), [shared/libebm/compute/cuda_ebm/cuda_32.cu]()

### Bit Packing for Efficient Memory Access

Features are efficiently encoded using bit packing to optimize memory access patterns and improve cache utilization.

Sources: [shared/libebm/compute/BinSumsBoosting.hpp:196-385]()

## Objective Functions

The library supports several objective functions for different types of learning tasks:

| Objective | Type | Link Function | Purpose |
|-----------|------|--------------|---------|
| RMSE | Regression | Identity | Mean squared error regression |
| LogLoss Binary | Binary Classification | Logit | Binary classification with logistic loss |
| LogLoss Multiclass | Multiclass Classification | Multilogit | Multiclass classification with log loss |

Each objective implements methods for calculating gradients, Hessians, and metrics.

Sources: [shared/libebm/compute/objectives/RmseRegressionObjective.hpp](), [shared/libebm/compute/objectives/LogLossBinaryObjective.hpp](), [shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp]()

### Adding New Objectives

New objectives can be added by implementing the required interfaces and registering them in the objective registration system.

Sources: [shared/libebm/compute/Objective.hpp:293-306]()

## Data Flow During Boosting

The following diagram illustrates the data flow during the boosting process:

```mermaid
flowchart TD
    input["Input Data"] --> binning["Feature Binning"]
    binning --> gradients["Calculate Gradients/Hessians"]
    gradients --> partition["Partition Features"]
    partition --> findBest["Find Best Split"]
    findBest --> update["Generate Model Update"]
    update --> apply["Apply Term Update"]
    apply --> next["Next Boosting Round"]
    
    next -->|"Continue boosting"| gradients
    next -->|"Boosting complete"| output["Final Model"]
```

Sources: [shared/libebm/GenerateTermUpdate.cpp](), [shared/libebm/ApplyTermUpdate.cpp]()

## Memory Management

The library uses reference counting for managing the lifecycle of core objects:

```mermaid
flowchart LR
    create["Create Object
    Initialize reference count = 1"]
    
    addRef["AddRef
    Increment reference count"]
    
    release["Free
    Decrement reference count"]
    
    destroy["Destroy object
    When count reaches 0"]
    
    create --> addRef
    addRef --> release
    release -->|"count > 0"| stillAlive["Object remains alive"]
    release -->|"count = 0"| destroy
```

Sources: [shared/libebm/BoosterCore.cpp:139-161](), [shared/libebm/InteractionCore.cpp:40-64]()

## Summary

The Core C++ Implementation (libebm) provides a highly optimized foundation for the Explainable Boosting Machine algorithm. By leveraging advanced techniques like SIMD acceleration, efficient memory layouts, and specialized partitioning algorithms, it delivers the performance required for interpretable machine learning at scale while maintaining a consistent API that can be accessed from higher-level languages like Python and R.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [R/src/Makevars](R/src/Makevars)
- [R/src/Makevars.interpret](R/src/Makevars.interpret)
- [build.sh](build.sh)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [shared/libebm/include_ordering.txt](shared/libebm/include_ordering.txt)
- [shared/libebm/libebm.vcxproj](shared/libebm/libebm.vcxproj)
- [shared/libebm/libebm.vcxproj.filters](shared/libebm/libebm.vcxproj.filters)
- [shared/libebm/tests/libebm_test.bat](shared/libebm/tests/libebm_test.bat)
- [shared/libebm/tests/libebm_test.sh](shared/libebm/tests/libebm_test.sh)
- [shared/vis/package.json](shared/vis/package.json)

</details>



This document describes the build system used in the InterpretML project, which handles the compilation of native C++ code into platform-specific libraries and their integration into the Python and R packages. The build system is responsible for creating optimized binaries for different operating systems (Windows, Linux, macOS) and architectures (x86, x64, ARM).

## Overview

The InterpretML build system primarily focuses on compiling the native C++ implementation of the Explainable Boosting Machine (EBM) algorithm, which resides in the `shared/libebm` directory. This native code is then integrated into both Python and R interfaces to provide high-performance machine learning capabilities while maintaining cross-platform compatibility.

The build system consists of several key components:
- Shell scripts for building on Linux and macOS
- Batch files for building on Windows
- Visual Studio project files for Windows development
- Python setup scripts for packaging
- R Makevars files for R package builds

Sources: [build.sh](), [python/interpret-core/setup.py](), [R/src/Makevars]()

## Build System Architecture

The following diagram illustrates the overall architecture of the build system:

```mermaid
flowchart TD
    subgraph "Build System Architecture"
        direction TB
        
        nativeCode["Native C++ Code\n(libebm)"]
        
        subgraph "Build Scripts"
            buildSh["build.sh\n(Linux/macOS)"]
            buildBat["build.bat\n(Windows)"]
            vcxproj["libebm.vcxproj\n(Visual Studio)"]
        end
        
        subgraph "Package Build Systems"
            pythonSetup["Python setup.py"]
            rMakevars["R Makevars"]
        end
        
        subgraph "Build Outputs"
            soLib["libebm*.so\n(Linux)"]
            dylibLib["libebm*.dylib\n(macOS)"]
            dllLib["libebm*.dll\n(Windows)"]
            jsVis["interpret-inline.js\n(Visualizations)"]
        end
        
        nativeCode --> buildSh
        nativeCode --> buildBat
        nativeCode --> vcxproj
        
        buildSh --> soLib
        buildSh --> dylibLib
        buildBat --> dllLib
        vcxproj --> dllLib
        
        soLib --> pythonSetup
        dylibLib --> pythonSetup
        dllLib --> pythonSetup
        jsVis --> pythonSetup
        
        soLib --> rMakevars
        dylibLib --> rMakevars
        dllLib --> rMakevars
        
        pythonSetup --> pythonWheel["Python Wheel\n(interpret-core)"]
        rMakevars --> rPackage["R Package\n(interpret)"]
    end
```

Sources: [build.sh](), [python/interpret-core/setup.py](), [shared/libebm/libebm.vcxproj]()

## Native Library Build Process

The native library (libebm) is built using shell scripts on Linux/macOS and batch files on Windows. The build process compiles the C++ source code into platform-specific shared libraries.

### Build Script Parameters

The build scripts support various command-line parameters to control which variants of the library are built:

| Parameter | Description |
|-----------|-------------|
| -release_64 | Build 64-bit release variant |
| -debug_64 | Build 64-bit debug variant |
| -release_32 | Build 32-bit release variant |
| -debug_32 | Build 32-bit debug variant |
| -release_arm | Build ARM release variant |
| -debug_arm | Build ARM debug variant |
| -asm | Generate assembly output for inspection |
| -extra_debugging | Include additional debugging information |
| -asan | Enable AddressSanitizer for memory error detection |
| -conda | Use environment-specified compiler (for conda builds) |

Sources: [build.sh:235-276]()

### Build Process Flow

```mermaid
flowchart TB
    subgraph "libebm Build Process Flow"
        direction TB
        
        sourceFiles["Source Files (*.cpp)"]
        
        subgraph "Compilation Phase"
            compileFile["compile_file()\nCompiles single file to .o"]
            compileDir["compile_directory()\nCompiles all files in directory"]
            
            compileCPU["Compile CPU-specific code"]
            compileAVX2["Compile AVX2 optimized code"]
            compileAVX512["Compile AVX512 optimized code"]
            compileMain["Compile main code"]
        end
        
        objectFiles["Object Files (*.o)"]
        
        subgraph "Linking Phase"
            linkFile["link_file()\nLinks objects into shared library"]
        end
        
        sharedLib["Shared Library\n(libebm.so/libebm.dll/libebm.dylib)"]
        
        subgraph "Post-Processing"
            copyBin["copy_bin_files()\nCopies to output directory"]
            copyAsm["copy_asm_files()\nCopies assembly output"]
        end
        
        outputLib["Final Library in bld/lib"]
        
        sourceFiles --> compileDir
        compileDir --> compileFile
        
        compileFile --> compileCPU
        compileFile --> compileAVX2
        compileFile --> compileAVX512
        compileFile --> compileMain
        
        compileCPU --> objectFiles
        compileAVX2 --> objectFiles
        compileAVX512 --> objectFiles
        compileMain --> objectFiles
        
        objectFiles --> linkFile
        linkFile --> sharedLib
        
        sharedLib --> copyBin
        sharedLib --> copyAsm
        
        copyBin --> outputLib
    end
```

Sources: [build.sh:82-215](), [build.sh:424-502]()

### Platform-Specific Compilation

The build system handles platform-specific compilation with different parameters and output formats:

#### Linux
- Uses g++ compiler
- Creates `.so` shared libraries
- Supports x86, x64, and ARM architectures
- Uses version script for symbol visibility

```
g++ [compiler_args] -fpic -shared -Wl,--version-script=libebm_exports.txt [object_files] -o libebm.so
```

Sources: [build.sh:467-518]()

#### macOS
- Uses clang++ compiler
- Creates `.dylib` shared libraries
- Configures rpath for library location resolution

```
clang++ [compiler_args] -fpic -dynamiclib -install_name @rpath/libebm.dylib [object_files] -o libebm.dylib
```

Sources: [build.sh:667-705]()

#### Windows
- Uses Visual Studio for compilation
- Creates `.dll` shared libraries
- Configured via `libebm.vcxproj`

Sources: [shared/libebm/libebm.vcxproj:164-377]()

### Output Libraries

The build system produces multiple variants of the library with naming conventions that indicate the platform, architecture, and build type:

| Filename Pattern | Description |
|------------------|-------------|
| libebm.so/dll/dylib | Default library for the platform |
| libebm_win_x64.dll | Windows 64-bit release build |
| libebm_win_x64_debug.dll | Windows 64-bit debug build |
| libebm_win_x86.dll | Windows 32-bit release build |
| libebm_win_x86_debug.dll | Windows 32-bit debug build |
| libebm_linux_x64.so | Linux 64-bit release build |
| libebm_linux_x64_debug.so | Linux 64-bit debug build |
| libebm_linux_x86.so | Linux 32-bit release build |
| libebm_linux_x86_debug.so | Linux 32-bit debug build |
| libebm_linux_arm.so | Linux ARM release build |
| libebm_linux_arm_debug.so | Linux ARM debug build |
| libebm_mac_x64.dylib | macOS 64-bit release build |
| libebm_mac_x64_debug.dylib | macOS 64-bit debug build |
| libebm_mac_arm.dylib | macOS ARM release build |
| libebm_mac_arm_debug.dylib | macOS ARM debug build |

Sources: [python/interpret-core/setup.py:180-201]()

## Python Package Build

The Python package build process is handled by `setup.py` in the `interpret-core` package. The process integrates the compiled native libraries and JavaScript visualization assets into the package.

```mermaid
flowchart TB
    subgraph "Python Package Build Process"
        direction TB
        
        subgraph "Build Commands"
            buildCmd["BuildCommand Class"]
            installCmd["InstallCommand Class"]
            sdistCmd["SDistCommand Class"]
        end
        
        subgraph "Build Functions"
            buildLibebm["build_libebm()\nBuilds native library"]
            buildVis["build_vis_if_needed()\nBuilds visualization JS"]
            copyNative["_copy_native_code_to_setup()\nCopies native code"]
        end
        
        subgraph "Build Artifacts"
            nativeLibs["Native Libraries\n(.so/.dylib/.dll)"]
            jsFiles["JavaScript Files\n(interpret-inline.js)"]
        end
        
        subgraph "Package Output"
            wheel["Python Wheel\n(interpret-core-*.whl)"]
            sdist["Source Distribution\n(interpret-core-*.tar.gz)"]
        end
        
        buildCmd --> buildLibebm
        buildCmd --> buildVis
        
        sdistCmd --> copyNative
        sdistCmd --> buildVis
        
        buildLibebm --> nativeLibs
        buildVis --> jsFiles
        
        nativeLibs --> wheel
        jsFiles --> wheel
        
        copyNative --> sdist
        nativeLibs --> sdist
        jsFiles --> sdist
    end
```

Sources: [python/interpret-core/setup.py:18-159]()

### Build Command Flow

1. **SDist Command**: For source distributions
   - Copies native C++ code into the package directory
   - Builds visualization JavaScript files
   - Creates a source distribution tarball

2. **Build Command**: For binary distributions
   - Checks if the symbolic path exists (triggered in sdist installations)
   - If it exists, builds the native library
   - Builds visualization JavaScript if needed
   - Ensures all required files are included in the package

3. **Install Command**: Installs the package

Sources: [python/interpret-core/setup.py:113-151]()

### Package Structure

The package includes the following components:

- Native libraries for all supported platforms and architectures
- JavaScript visualization files
- Python code for the interpret-core package

The package structure is defined in `setup.py` with the `package_data` parameter, which lists all the files to include in the package.

Sources: [python/interpret-core/setup.py:180-207]()

## R Package Build

The R package build process uses the standard R package build system with custom Makevars files to compile the native C++ code.

### R Makevars Structure

The R package has two Makevars files:
- `Makevars`: Used during development with `devtools::install_github`
- `Makevars.interpret`: Used for CRAN builds and copied as `Makevars` into the R build directory

Both files define the compilation process for the native library, including compiler flags, include directories, and object files to compile.

```mermaid
flowchart TB
    subgraph "R Package Build Process"
        direction TB
        
        subgraph "Source Files"
            nativeCode["Native C++ Code\n(shared/libebm)"]
            rWrapper["R Wrapper Code\n(interpret_R.o)"]
        end
        
        subgraph "Build Configuration"
            makevars["Makevars/Makevars.interpret\nDefines build parameters"]
        end
        
        subgraph "Compilation"
            compile["R CMD INSTALL\nCompiles source files"]
        end
        
        subgraph "Package Output"
            rPackage["R Package\n(interpret)"]
        end
        
        nativeCode --> makevars
        rWrapper --> makevars
        
        makevars --> compile
        compile --> rPackage
    end
```

Sources: [R/src/Makevars](), [R/src/Makevars.interpret]()

### Makevars Configuration

The Makevars files configure the build process with the following parameters:

- `NATIVEDIR`: Path to the native C++ code
- `CXX_STD`: C++ standard to use (C++17)
- `PKG_CPPFLAGS`: Preprocessor flags, including include directories
- `PKG_CXXFLAGS`: C++ compiler flags
- `OBJECTS`: List of object files to compile

The R package directly compiles the native C++ code rather than linking to the pre-built shared libraries, which ensures compatibility with the R environment.

Sources: [R/src/Makevars:5-52](), [R/src/Makevars.interpret:5-52]()

## Visualization Build Process

The visualization components are built using npm and webpack, producing JavaScript files that are then included in the Python package.

The `build_vis_if_needed()` function in `setup.py` handles the build process:

1. Checks if the JavaScript bundle already exists
2. If not, runs `npm install && npm run build-prod` in the `shared/vis` directory
3. Copies the resulting JavaScript files to the package directory

Sources: [python/interpret-core/setup.py:82-110](), [shared/vis/package.json:8-13]()

## Testing Process

The build system includes testing capabilities to verify the native library functionality:

```mermaid
flowchart TB
    subgraph "Testing Process"
        direction TB
        
        subgraph "Test Scripts"
            testSh["libebm_test.sh\n(Linux/macOS)"]
            testBat["libebm_test.bat\n(Windows)"]
        end
        
        subgraph "Build Native Library"
            buildLib["Build libebm\n(if not using existing)"]
        end
        
        subgraph "Compile Tests"
            compileTests["Compile test source files"]
        end
        
        subgraph "Run Tests"
            normalRun["Run test executable"]
            valgrindRun["Run with Valgrind\n(memory checking)"]
        end
        
        testSh --> buildLib
        testBat --> buildLib
        
        buildLib --> compileTests
        compileTests --> normalRun
        compileTests --> valgrindRun
    end
```

Sources: [shared/libebm/tests/libebm_test.sh](), [shared/libebm/tests/libebm_test.bat]()

The test scripts support various command-line options to control which variants to test and whether to use existing builds or create new ones. On Linux, they can also integrate with Valgrind for memory error detection.

## Version Management

The version number is defined in multiple places within the codebase:

- `python/interpret-core/setup.py`: Version for the interpret-core package
- `python/interpret/setup.py`: Version for the interpret meta-package
- `python/interpret-core/interpret/_version.py`: Version accessible from Python code
- `shared/vis/package.json`: Version for the JavaScript visualization package

When releasing a new version, all these files need to be updated to maintain consistency across the project. The changelog in `CHANGELOG.md` tracks the version history and changes between releases.

Sources: [python/interpret-core/setup.py:15](), [python/interpret/setup.py:8](), [python/interpret-core/interpret/_version.py:5](), [shared/vis/package.json:3](), [CHANGELOG.md:8-37]()

## Conclusion

The InterpretML build system efficiently handles the complexities of building native C++ code for multiple platforms and architectures and integrating it into Python and R packages. It supports various build configurations for debugging, release builds, and different hardware optimizations.

The system is designed to work both in local development environments and continuous integration pipelines, ensuring consistent builds across different platforms.

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [shared/vis/package.json](shared/vis/package.json)

</details>



This document details the package structure of the InterpretML repository, focusing on how the Python packages are organized and related to each other. It covers the structure of the main `interpret` package, the core `interpret-core` package, and how they interact with the native C++ components and visualization components.

For information about the core C++ implementation (libebm), see [Core C++ Implementation (libebm)](#2.1). For details on the build system, see [Build System](#2.2).

## High-Level Package Relationship

The InterpretML project consists of two primary Python packages that work together:

```mermaid
flowchart TD
    subgraph "Python Packages"
        interpret["interpret\n(Meta Package)"]
        interpretCore["interpret-core\n(Core Implementation)"]
        interpret -->|depends on| interpretCore
    end
    
    subgraph "Native Components"
        libebm["libebm\n(C++ EBM Implementation)"]
        visComponents["JavaScript Visualization\nComponents"]
    end
    
    interpretCore -->|integrates| libebm
    interpretCore -->|integrates| visComponents
```

- **interpret**: A meta-package that provides a convenient way to install the full InterpretML functionality, including all recommended extras.
- **interpret-core**: The minimal dependency core package containing the actual implementation.

Sources: [python/interpret/setup.py:1-54](), [python/interpret-core/setup.py:1-282]()

## Package Dependencies

### interpret Package

The `interpret` package has a single dependency: `interpret-core` with all recommended extras.

```python
install_requires=[
    "interpret-core[debug,notebook,plotly,sensitivity,shap,linear,dash,aplr]=={}".format(version)
]
```

Sources: [python/interpret/setup.py:16-53]()

### interpret-core Package

The `interpret-core` package has minimal core dependencies:

```
numpy>=1.25
pandas>=0.19.2
scikit-learn>=0.18.1
joblib>=0.11
```

And optional extras for additional functionality:

| Extra Category | Purpose | Dependencies |
|----------------|---------|--------------|
| debug | Debugging utilities | psutil>=5.6.2 |
| notebook | Jupyter notebook support | ipykernel>=4.10.0, ipython>=5.5.0 |
| plotly | Visualization support | plotly>=3.8.1 |
| lime | LIME explainer | lime>=0.1.1.33 |
| sensitivity | Sensitivity analysis | SALib>=1.3.3 |
| shap | SHAP explainer | shap>=0.28.5, dill>=0.2.5 |
| linear | Linear models | (no additional deps) |
| aplr | Piece-wise Linear Regression | aplr>=10.6.1 |
| dash | Interactive dashboard | dash>=2.0.0,<3.0.0, dash-cytoscape>=0.1.1, gevent>=1.3.6, requests>=2.19.0 |
| testing | Test utilities | scipy>=0.18.1, scikit-learn>=1.0.0, pytest>=4.3.0, etc. |

Sources: [python/interpret-core/setup.py:241-281]()

## interpret-core Module Structure

The `interpret-core` package is organized into several primary modules:

```mermaid
flowchart TD
    interpretCore["interpret-core"]
    
    subgraph "Explainer Types"
        blackbox["blackbox\n(Model-Agnostic Explainers)"]
        glassbox["glassbox\n(Interpretable Models)"]
        greybox["greybox\n(Model-Specific Explainers)"]
        data["data\n(Data Explainers)"]
        perf["perf\n(Performance Metrics)"]
    end
    
    subgraph "Core Systems"
        api["api\n(Base Classes & Templates)"]
        ext["ext\n(Extension System)"]
        utils["utils\n(Utility Functions)"]
        visual["visual\n(Visualization Components)"]
        provider["provider\n(Compute & Viz Providers)"]
    end
    
    interpretCore --> blackbox
    interpretCore --> glassbox
    interpretCore --> greybox
    interpretCore --> data
    interpretCore --> perf
    interpretCore --> api
    interpretCore --> ext
    interpretCore --> utils
    interpretCore --> visual
    interpretCore --> provider
```

Sources: [python/interpret-core/interpret-core.pyproj:34-107]()

### Detailed Module Breakdown

#### Explainer Types

1. **blackbox** - Model-agnostic explainers that can work with any model:
   - `_lime.py` - Local Interpretable Model-agnostic Explanations
   - `_partialdependence.py` - Partial Dependence Plots
   - `_sensitivity.py` - Morris Sensitivity Analysis
   - `_shap.py` - SHAP (SHapley Additive exPlanations)

2. **glassbox** - Inherently interpretable models:
   - `_ebm/` - Explainable Boosting Machine implementation
   - `_linear.py` - Linear/Logistic Regression models
   - `_decisiontree.py` - Decision Tree models
   - `_skoperules.py` - Decision Rule Lists
   - `_aplr.py` - Approximate Piece-wise Linear Regression

3. **greybox** - Model-specific explainers:
   - `_shaptree.py` - SHAP for tree models
   - `_treeinterpreter.py` - Tree Interpreter

4. **data** - Data explainers:
   - `_response.py` - Data response explainers

5. **perf** - Performance metrics and explainers:
   - `_curve.py` - Performance curves
   - `_regression.py` - Regression metrics

#### Core Systems

6. **api** - Base classes and templates:
   - `base.py` - Base explainer classes
   - `templates.py` - Templates for explanations

7. **ext** - Extension system:
   - Enables registering custom explainers and visualization providers
   - Includes extension points for blackbox, glassbox, greybox, data, and perf explainers

8. **utils** - Utility functions:
   - `_explanation.py` - Explanation data structures
   - `_link.py` - Link functions for models
   - `_native.py` - Native code interface
   - `_preprocessor.py` - Data preprocessing
   - `_purify.py` - Model purification utilities
   - `_synthetic.py` - Synthetic data generation
   - And many more utility modules

9. **visual** - Visualization components:
   - `dashboard.py` - Interactive dashboard
   - `_inline.py` - Inline visualizations
   - `_interactive.py` - Interactive visualizations
   - `plot.py` - Static plotting utilities

10. **provider** - Compute and visualization providers:
    - `_compute.py` - Computation providers
    - `_visualize.py` - Visualization providers
    - `_environment.py` - Environment detection

Sources: [python/interpret-core/interpret-core.pyproj:34-107]()

## Extension System

InterpretML includes an extension system that allows adding custom explainers and visualization providers through entry points:

```mermaid
flowchart TD
    subgraph "Extension System"
        extSystem["Extension System\n(interpret.ext)"]
        
        subgraph "Extension Points"
            blackboxExt["interpret_ext_blackbox"]
            dataExt["interpret_ext_data"]
            perfExt["interpret_ext_perf"]
            glassboxExt["interpret_ext_glassbox"]
            greyboxExt["interpret_ext_greybox"]
            providerExt["interpret_ext_provider"]
        end
        
        extSystem --> blackboxExt
        extSystem --> dataExt
        extSystem --> perfExt
        extSystem --> glassboxExt
        extSystem --> greyboxExt
        extSystem --> providerExt
    end
    
    customExplainer["Custom Explainer Implementation"] -->|registers with| extSystem
    customProvider["Custom Visualization Provider"] -->|registers with| extSystem
```

The extension system uses Python entry points to register custom implementations. Example entry points from setup.py:

```python
entry_points={
    "interpret_ext_blackbox": [
        "ExampleBlackboxExplainer = interpret.ext.examples:ExampleBlackboxExplainer"
    ],
    "interpret_ext_data": [
        "ExampleDataExplainer = interpret.ext.examples:ExampleDataExplainer"
    ],
    # ... other extension points
}
```

Sources: [python/interpret-core/setup.py:221-239]()

## Native Components Integration

InterpretML integrates native C++ code and JavaScript visualization components:

```mermaid
flowchart LR
    subgraph "Build Process"
        setup["setup.py\nBuild Command"]
        sdist["sdist Command"]
        
        sdist -->|copies native code| nativeCode
        setup -->|builds| nativeCode
        setup -->|builds| jsVis
    end
    
    subgraph "Native Components"
        nativeCode["libebm\nC++ Implementation"]
        jsVis["JavaScript\nVisualizations"]
    end
    
    subgraph "Python Package"
        pyPackage["interpret-core\nPython Package"]
        
        pyPackage -->|loads at runtime| compiledLibs["Platform-specific\nCompiled Libraries"]
        pyPackage -->|loads at runtime| jsBundle["JavaScript Bundle"]
    end
    
    nativeCode -->|produces| compiledLibs
    jsVis -->|produces| jsBundle
```

### Native Code (libebm)

The native C++ implementation is stored in the repository and copied to the package during build:

1. The `_copy_native_code_to_setup` function copies the C++ code from the repository root to the setup directory.
2. The `build_libebm` function compiles the C++ code into platform-specific libraries.
3. The compiled libraries are included in the package data and loaded at runtime.

### JavaScript Visualization Components

JavaScript visualization components are built from the `shared/vis` directory:

1. The `build_vis_if_needed` function compiles the JavaScript bundle if it doesn't exist.
2. It uses npm to install dependencies and build the production bundle.
3. The compiled JavaScript bundle is included in the package data and loaded by the visualization system.

The JavaScript bundle includes React components and Plotly for interactive visualizations.

Sources: [python/interpret-core/setup.py:18-110](), [python/interpret-core/setup.py:180-204](), [shared/vis/package.json:1-51]()

## Package Distribution

The InterpretML packages are distributed through PyPI with the following components:

1. **interpret-core**: The core package containing the implementation
   - Available with minimal dependencies by default
   - Optional extras can be installed as needed (e.g., `pip install interpret-core[shap,plotly]`)

2. **interpret**: A meta-package that installs interpret-core with all recommended extras
   - Convenient way to install the full functionality (e.g., `pip install interpret`)

Both packages provide platform-specific binaries for Windows, Linux (x64 and ARM), and macOS (x64 and ARM).

Sources: [python/interpret-core/setup.py:162-220](), [python/interpret/setup.py:30-54](), [CHANGELOG.md:1-48]()

---

# Page: Explainable Boosting Machine (EBM)

# Explainable Boosting Machine (EBM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [scripts/release_process.txt](scripts/release_process.txt)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



Explainable Boosting Machine (EBM) is the primary interpretable machine learning model in the InterpretML library. EBM combines the high accuracy of modern machine learning techniques like gradient boosting with the interpretability of traditional Generalized Additive Models (GAMs). This document provides a technical overview of the EBM algorithm, its implementation, and its key features. For details on EBM training process, see [EBM Training Process](#3.1), and for information about how data is preprocessed for EBMs, see [EBM Data Preprocessing](#3.2).

## Algorithm Overview

EBMs are a type of GAM that uses modern machine learning techniques to improve model performance while maintaining interpretability. The core idea is to model the target as a sum of feature functions:

```
y = g(β₀ + f₁(x₁) + f₂(x₂) + ... + fₙ(xₙ) + Σfᵢⱼ(xᵢ, xⱼ))
```

Where:
- g is a link function (e.g., logit for classification, identity for regression)
- β₀ is the intercept
- fᵢ(xᵢ) are feature functions learned from data
- fᵢⱼ(xᵢ, xⱼ) are interaction functions (optional)

EBMs learn these functions using gradient boosting with shallow decision trees (usually stumps), making the model capable of capturing non-linear relationships while remaining interpretable.

Sources:
- [README.md:37-39]()
- [README.md:156-174]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222]()

## Architecture

### Algorithm Implementation Structure

```mermaid
flowchart TB
    subgraph "EBM Implementation Architecture"
        direction TB
        
        libebmCore["libebm (C++ Core)"]
        pythonWrapper["Python EBM Wrapper"]
        
        subgraph "C++ Components"
            booster["Booster - Training Engine"]
            interaction["InteractionDetector"]
            binning["Feature Discretization"]
            compute["SIMD Optimized Computation"]
        end
        
        subgraph "Python Components"
            ebmClass["ExplainableBoostingClassifier/Regressor"]
            dataPrep["EBM Data Preprocessing"]
            explain["Explanation Generation"]
        end
        
        libebmCore --> booster
        libebmCore --> interaction
        libebmCore --> binning
        libebmCore --> compute
        
        pythonWrapper --> libebmCore
        pythonWrapper --> ebmClass
        ebmClass --> dataPrep
        ebmClass --> explain
    end
```

Sources:
- [shared/libebm/inc/libebm.h:1-320]()
- [python/interpret-core/interpret/utils/_native.py:20-67]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436]()

### Training and Data Flow

```mermaid
flowchart LR
    rawData["Raw Input Data"] --> preprocessing["Data Preprocessing\nBinning & Discretization"]
    preprocessing --> training["Model Training"]
    
    subgraph "Training Process"
        boostInit["Initialize Model"]
        boostCycle["Cyclic Boosting"]
        interactionDetect["Interaction Detection"]
        smoothing["Feature Function Smoothing"]
    end
    
    training --> boostInit
    boostInit --> boostCycle
    boostCycle --> interactionDetect
    interactionDetect --> smoothing
    
    training --> finalModel["Trained EBM Model"]
    finalModel --> explanations["Generate Explanations"]
    explanations --> globalExp["Global Explanations"]
    explanations --> localExp["Local Explanations"]
    
    subgraph "Performance Optimizations"
        simd["SIMD Acceleration"]
        parallel["Parallel Processing"]
        bagging["Bagging"]
    end
    
    simd -.-> training
    parallel -.-> training
    bagging -.-> training
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-314]()
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-291]()
- [python/interpret-core/interpret/utils/_rank_interactions.py:18-80]()

## Key Components

### Model Classes

The primary Python interfaces to EBM are the `ExplainableBoostingClassifier` and `ExplainableBoostingRegressor` classes, which inherit from scikit-learn's `BaseEstimator` and appropriate mixins, making them compatible with scikit-learn's API. There are also privacy-preserving variants: `DPExplainableBoostingClassifier` and `DPExplainableBoostingRegressor`.

```mermaid
classDiagram
    class BaseEstimator {
        +fit()
        +predict()
    }
    
    class ClassifierMixin {
        +predict_proba()
        +score()
    }
    
    class RegressorMixin {
        +score()
    }
    
    class ExplainerMixin {
        +explain_global()
        +explain_local()
    }
    
    class EBMModel {
        +feature_names
        +feature_types
        +max_bins
        +interactions
        +learning_rate
        +validation_size
        +fit()
        +eval_terms()
        #_clean_exclude()
    }
    
    class ExplainableBoostingClassifier {
        +predict_proba()
        +predict()
        +decision_function()
    }
    
    class ExplainableBoostingRegressor {
        +predict()
    }
    
    class DPExplainableBoostingClassifier {
        +epsilon
        +delta
        +composition
    }
    
    class DPExplainableBoostingRegressor {
        +epsilon
        +delta
        +composition
    }
    
    BaseEstimator <|-- EBMModel
    ExplainerMixin <|-- EBMModel
    EBMModel <|-- ExplainableBoostingClassifier
    EBMModel <|-- ExplainableBoostingRegressor
    ClassifierMixin <|-- ExplainableBoostingClassifier
    RegressorMixin <|-- ExplainableBoostingRegressor
    ExplainableBoostingClassifier <|-- DPExplainableBoostingClassifier
    ExplainableBoostingRegressor <|-- DPExplainableBoostingRegressor
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-437]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241]()
- [README.md:107-116]()

### Native C++ Interface

The Python implementation interfaces with the C++ core through a native interface defined in `_native.py`. This interface exposes functionalities like:

1. **Booster**: Handles the gradient boosting process
2. **InteractionDetector**: Detects and ranks feature interactions
3. **Feature Binning**: Converts continuous features into discrete bins
4. **SIMD Optimization**: Leverages CPU vector instructions for performance

The native interface handles memory management, threading, and optimization configurations.

Sources:
- [python/interpret-core/interpret/utils/_native.py:20-670]()
- [shared/libebm/inc/libebm.h:130-151]()

## Training Process

The EBM training process consists of the following key steps:

1. **Data Preprocessing and Binning**:
   - Continuous features are discretized into bins
   - Categorical features are encoded
   - Missing values are handled

2. **Boosting**:
   - Initial model is created with just an intercept
   - For each feature, a shallow tree is learned to predict residuals
   - Models are updated in both a cyclic and greedy fashion
   - Bagging is used to improve stability
   - Early stopping prevents overfitting

3. **Interaction Detection**:
   - Feature interactions are scored using the FAST algorithm
   - Top interactions are added to the model
   - Interaction terms are boosted similarly to main effects

4. **Post-processing**:
   - Feature functions may be smoothed for better generalization
   - Feature functions can be monotonized if needed

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-314]()
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-291]()
- [docs/interpret/hyperparameters.md:1-107]()

## Hyperparameters

EBM has several important hyperparameters that can be tuned:

| Parameter | Description | Default (Classification/Regression) |
|-----------|-------------|-------------------------------------|
| `max_leaves` | Maximum number of leaves in feature trees | 3/2 |
| `learning_rate` | Step size for boosting updates | 0.015/0.04 |
| `interactions` | Number of interaction terms to detect | 0.9 (90% of features) |
| `max_bins` | Maximum number of bins for features | 1024 |
| `smoothing_rounds` | Number of rounds for smoothing | 75/500 |
| `validation_size` | Fraction of data used for validation | 0.15 |
| `early_stopping_rounds` | Stop if no improvement after N rounds | 100 |
| `inner_bags` | Number of inner bagging rounds | 0 |

Sources:
- [docs/interpret/hyperparameters.md:8-107]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:333-435]()

## Model Interpretability

One of the key strengths of EBM is its interpretability. The model provides two main types of explanations:

### Global Explanations

Global explanations show how each feature affects predictions across the entire dataset:

1. **Feature Importance**: Shows the overall impact of each feature on the model's predictions
2. **Feature Function Plots**: Visualizes how each feature contributes to predictions across its range of values
3. **Interaction Plots**: Shows how pairs of features interact to affect predictions

```python
# Example from code
ebm_global = ebm.explain_global()
show(ebm_global)  # Displays feature importance and feature functions
```

### Local Explanations

Local explanations show how features contribute to individual predictions:

1. **Feature Contribution Chart**: Shows how much each feature contributed to a specific prediction
2. **Base Value**: Shows the model's average prediction (intercept)
3. **Final Prediction**: Shows the prediction after all feature contributions

```python
# Example from code
ebm_local = ebm.explain_local(X_test, y_test)
show(ebm_local)  # Displays feature contributions for individual predictions
```

Sources:
- [README.md:79-96]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222]()

## Differential Privacy

EBM supports differential privacy through the `DPExplainableBoostingClassifier` and `DPExplainableBoostingRegressor` classes. These classes add noise during the training process to provide privacy guarantees while maintaining interpretability.

Key privacy parameters:
- `epsilon`: Privacy budget (lower values provide stronger privacy)
- `delta`: Privacy failure probability
- `composition`: Privacy accounting method ("gdp" or "classic")

The implementation adds calibrated noise to both the binning process and the gradient boosting updates, ensuring that the entire training process is privacy-preserving.

Sources:
- [README.md:107-116]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:868-932]()

## Performance Optimizations

EBM includes several performance optimizations:

1. **SIMD Acceleration**: Uses CPU vector instructions (AVX2, AVX512F) for faster computation
2. **Parallel Processing**: Utilizes multiple cores for training
3. **Efficient Binning**: Optimizes feature discretization
4. **Bagging**: Improves model stability and allows parallel training
5. **Early Stopping**: Prevents unnecessary boosting rounds

These optimizations allow EBM to scale to large datasets while maintaining reasonable training times.

Sources:
- [python/interpret-core/interpret/develop.py:12-30]()
- [python/interpret-core/interpret/utils/_native.py:58-66]()
- [README.md:129]()

## Integration with InterpretML

EBM is designed to work seamlessly with the broader InterpretML ecosystem:

1. **Visualization System**: EBM explanations can be displayed using the InterpretML visualization system
2. **Dashboard**: EBM can be compared with other models in the dashboard
3. **scikit-learn Compatibility**: EBM follows scikit-learn's API conventions

```mermaid
flowchart TD
    subgraph "InterpretML Usage Flow"
        createModel["Create EBM Model\n(ExplainableBoostingClassifier/Regressor)"]
        fitModel["Fit Model to Data\n(model.fit(X, y))"]
        evaluate["Evaluate Model\n(model.predict/score)"]
        explainGlobal["Generate Global Explanation\n(model.explain_global())"]
        explainLocal["Generate Local Explanation\n(model.explain_local())"]
        visualize["Visualize Explanations\n(show())"]
    end
    
    createModel --> fitModel
    fitModel --> evaluate
    fitModel --> explainGlobal
    fitModel --> explainLocal
    explainGlobal --> visualize
    explainLocal --> visualize
```

Sources:
- [README.md:66-103]()

## Practical Considerations

When working with EBMs, consider the following practical tips:

1. **Feature Types**: Specify feature types when possible for better handling
2. **Interaction Limits**: Limit the number of interactions for better interpretability
3. **Monotonicity**: Use monotonicity constraints when domain knowledge suggests monotonic relationships
4. **Memory Usage**: Large datasets with many bins can use significant memory
5. **Categorical Features**: EBM handles categorical features natively, no need for one-hot encoding

Sources:
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:400-411]()
- [docs/interpret/hyperparameters.md:29-36]()

---

# Page: EBM Training Process

# EBM Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [shared/libebm/ApplyTermUpdate.cpp](shared/libebm/ApplyTermUpdate.cpp)
- [shared/libebm/BoosterCore.cpp](shared/libebm/BoosterCore.cpp)
- [shared/libebm/BoosterCore.hpp](shared/libebm/BoosterCore.hpp)
- [shared/libebm/BoosterShell.cpp](shared/libebm/BoosterShell.cpp)
- [shared/libebm/CalcInteractionStrength.cpp](shared/libebm/CalcInteractionStrength.cpp)
- [shared/libebm/DataSetBoosting.cpp](shared/libebm/DataSetBoosting.cpp)
- [shared/libebm/DataSetBoosting.hpp](shared/libebm/DataSetBoosting.hpp)
- [shared/libebm/DataSetInteraction.cpp](shared/libebm/DataSetInteraction.cpp)
- [shared/libebm/DataSetInteraction.hpp](shared/libebm/DataSetInteraction.hpp)
- [shared/libebm/GenerateTermUpdate.cpp](shared/libebm/GenerateTermUpdate.cpp)
- [shared/libebm/InitializeGradientsAndHessians.cpp](shared/libebm/InitializeGradientsAndHessians.cpp)
- [shared/libebm/InteractionCore.cpp](shared/libebm/InteractionCore.cpp)
- [shared/libebm/InteractionCore.hpp](shared/libebm/InteractionCore.hpp)
- [shared/libebm/InteractionShell.cpp](shared/libebm/InteractionShell.cpp)
- [shared/libebm/PartitionOneDimensionalBoosting.cpp](shared/libebm/PartitionOneDimensionalBoosting.cpp)
- [shared/libebm/PartitionRandomBoosting.cpp](shared/libebm/PartitionRandomBoosting.cpp)
- [shared/libebm/SplitPosition.hpp](shared/libebm/SplitPosition.hpp)
- [shared/libebm/TensorTotalsBuild.cpp](shared/libebm/TensorTotalsBuild.cpp)
- [shared/libebm/TensorTotalsSum.hpp](shared/libebm/TensorTotalsSum.hpp)
- [shared/libebm/TreeNode.hpp](shared/libebm/TreeNode.hpp)
- [shared/libebm/dataset_shared.cpp](shared/libebm/dataset_shared.cpp)
- [shared/libebm/dataset_shared.hpp](shared/libebm/dataset_shared.hpp)
- [shared/libebm/ebm_internal.hpp](shared/libebm/ebm_internal.hpp)
- [shared/libebm/ebm_stats.hpp](shared/libebm/ebm_stats.hpp)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/boosting_unusual_inputs.cpp](shared/libebm/tests/boosting_unusual_inputs.cpp)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



This page explains the training process for Explainable Boosting Machines (EBMs) in InterpretML. It covers the core boosting algorithm implementation, data flow, and optimization techniques used during model training. For information on data preprocessing before training begins, see [EBM Data Preprocessing](#3.2). For details on how interaction detection works, see [EBM Interaction Detection](#3.3).

## Overview of the Training Process

Explainable Boosting Machines are gradient boosting models that learn a series of feature-based additive terms. The training process follows these high-level steps:

1. **Initialization**: Set up data structures and initialize scores
2. **Intercept Training**: Learn base prediction values
3. **Main Boosting Loop**: Iteratively update feature terms
   - Select terms to update (cyclic or greedy)
   - Generate term updates
   - Apply updates to the model
4. **Early Stopping**: Monitor validation performance to prevent overfitting

EBMs are trained using a modified gradient boosting approach that prioritizes interpretability while maintaining competitive performance.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-327]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:437-576]()

## Training Architecture

The EBM training process spans both Python and C++ code in a hybrid architecture. The Python layer handles orchestration, while performance-critical operations like term updates occur in optimized native C++ code.

```mermaid
flowchart TD
    subgraph "Python Layer"
        direction LR
        fit["fit()"]
        boost["boost()"]
        eval["evaluate()"]
    end

    subgraph "C++ Layer (libebm)"
        direction LR
        booster["BoosterShell"]
        generateUpdate["GenerateTermUpdate()"]
        applyUpdate["ApplyTermUpdate()"]
        partition["PartitionOneDimensional/\nMultiDimensional"]
    end

    fit --> boost
    boost --> |"Initialize model"| booster
    boost --> |"For each term"| generateUpdate
    generateUpdate --> partition
    partition --> |"Best splits & gains"| boost
    boost --> applyUpdate
    applyUpdate --> |"Updated scores"| eval
    eval --> |"Early stopping check"| boost
```

The training process is primarily driven by the `boost()` function in Python, which manages the overall training workflow. It interfaces with the native C++ code via the Booster interface to compute and apply updates efficiently.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:15-327]()
- [shared/libebm/GenerateTermUpdate.cpp:714-1070]()
- [shared/libebm/BoosterCore.cpp:121-161]()

## Training Process Flow

The following diagram illustrates the detailed flow of EBM training:

```mermaid
flowchart TB
    initModel["Initialize Model"]
    trainIntercept["Train Intercept\n(n_intercept_rounds iterations)"]
    mainLoop["Main Boosting Loop\n(max_rounds iterations)"]
    termSelection["Term Selection\n(Cyclic or Greedy)"]
    termUpdate["Generate Term Update"]
    applyUpdate["Apply Term Update"]
    calcMetric["Calculate Validation Metric"]
    earlyStop{"Early\nStopping?"}
    finalModel["Final Model"]

    initModel --> trainIntercept
    trainIntercept --> mainLoop
    mainLoop --> termSelection
    termSelection --> termUpdate
    termUpdate --> applyUpdate
    applyUpdate --> calcMetric
    calcMetric --> earlyStop
    earlyStop -->|"No"| mainLoop
    earlyStop -->|"Yes"| finalModel
```

### Initialization Phase

The training process begins with initialization:

1. Set up data structures for storing gradients, hessians, and scores
2. Initialize empty tensors to store the learned terms
3. Prepare inner bagging structures if bagging is enabled

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:437-576]()
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:56-70]()
- [shared/libebm/DataSetBoosting.cpp:49-93]()

### Intercept Training

The model first learns the intercept term (baseline prediction) through several rounds:

```mermaid
flowchart LR
    subgraph "Intercept Training"
        direction TB
        initIntercept["Initialize\nIntercept"]
        intercept1["Generate Intercept Update\n(Round 1)"]
        interceptN["Generate Intercept Update\n(Round n)"]
        finalIntercept["Final Intercept"]
        
        initIntercept --> intercept1
        intercept1 --> |"..."| interceptN
        interceptN --> finalIntercept
    end
```

This establishes a baseline prediction before learning feature-specific contributions.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:73-92]()
- [shared/libebm/GenerateTermUpdate.cpp:161-222]()

## Main Boosting Process

### Term Selection Strategies

EBMs can use two strategies for selecting which terms to update:

1. **Cyclic Boosting**: Terms are updated in sequence, cycling through all available terms.
   - Can randomize order at the start of each cycle
   - Optionally uses `cyclic_progress` parameter to control how aggressively to make updates

2. **Greedy Boosting**: Terms with the highest gain are prioritized for updates.
   - Maintains a priority queue of terms based on gain
   - Controlled by `greedy_ratio` parameter

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:117-144]()
- [python/interpret-core/interpret/develop.py:13-29]()

### Term Update Generation

For each selected term, the model generates updates through these steps:

```mermaid
flowchart TB
    binSums["Bin Sums\n(Compute gradients/hessians)"]
    findSplits["Find Best Splits"]
    calcGain["Calculate Gain"]
    genUpdate["Generate Score Updates"]
    
    binSums --> findSplits
    findSplits --> calcGain
    calcGain --> genUpdate
```

The specific path depends on term dimensionality:

1. **Zero-dimensional (Intercept)**: Direct update based on sum of gradients
2. **One-dimensional**: Partition feature into bins and find optimal splits
3. **Multi-dimensional**: Handle interaction terms through tensor-based updates

Sources:
- [shared/libebm/GenerateTermUpdate.cpp:161-706]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:476-836]()

### Handling Feature Types

The boosting process adapts based on feature types:

- **Continuous Features**: Splits are determined by examining bin boundaries
- **Nominal Features**: Categorical features get special handling with smoothing
- **Missing Values**: Can be treated as "low", "high", "separate", or by gain

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:146-166]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:249-256]()

## Performance Optimization Techniques

### Bagging and Parallelization

EBMs use several techniques to improve training performance:

1. **Outer Bags**: Multiple models are trained on different bootstrapped samples
   - Helps improve stability and provides variance estimates
   - Each bag can be processed in parallel

2. **Inner Bags**: Each term update can use additional bagging for stability
   - Controlled by `inner_bags` parameter

```mermaid
flowchart TB
    data["Training Data"]
    bag1["Outer Bag 1"]
    bag2["Outer Bag 2"]
    bagN["Outer Bag N"]
    
    model1["EBM Model 1"]
    model2["EBM Model 2"]
    modelN["EBM Model N"]
    
    ensemble["Ensemble Model"]
    
    data --> bag1
    data --> bag2
    data --> bagN
    
    bag1 --> model1
    bag2 --> model2
    bagN --> modelN
    
    model1 --> ensemble
    model2 --> ensemble
    modelN --> ensemble
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:476-487]()
- [shared/libebm/DataSetBoosting.cpp:49-202]()

### Native Code Optimization

The C++ implementation includes several performance optimizations:

1. **SIMD Instructions**: Uses vectorized instructions (AVX2, AVX512F) for computation
2. **Memory Management**: Carefully organizes memory for efficient access patterns
3. **Tensor Operations**: Optimized operations for multi-dimensional interactions

Sources:
- [python/interpret-core/interpret/utils/_native.py:58-66]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:102-467]()

## Early Stopping

To prevent overfitting, EBMs implement early stopping:

1. Track validation metrics in a circular buffer
2. Stop training if no improvement after `early_stopping_rounds` iterations
3. Use `early_stopping_tolerance` to define what counts as an improvement

```mermaid
flowchart LR
    subgraph "Early Stopping Logic"
        direction TB
        trackMetrics["Track Validation\nMetrics"]
        compareMetrics{"Improved over\nbest metric?"}
        updateBest["Update Best\nModel"]
        countRounds["Count Rounds\nwithout Improvement"]
        checkRounds{"Exceeded early\nstopping rounds?"}
        stopTraining["Stop Training"]
        continueTraining["Continue Training"]
        
        trackMetrics --> compareMetrics
        compareMetrics -->|"Yes"| updateBest --> continueTraining
        compareMetrics -->|"No"| countRounds --> checkRounds
        checkRounds -->|"Yes"| stopTraining
        checkRounds -->|"No"| continueTraining
    end
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:93-100]()
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:229-275]()

## Regularization Methods

EBMs incorporate several regularization methods to prevent overfitting:

1. **Min Samples Leaf**: Requires a minimum number of samples in leaf nodes
2. **L1/L2 Regularization**: Controls model complexity via `reg_alpha` and `reg_lambda`
3. **Learning Rate**: Controls step size for updates via `learning_rate`
4. **Max Leaves**: Limits the number of splits per feature
5. **Smoothing**: Special handling for categorical features

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:383-415]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:592-749]()

## Objective Functions and Updates

EBMs support various objective functions that determine how updates are calculated:

```mermaid
flowchart TD
    subgraph "Objective Functions"
        direction LR
        regression["Regression\n(RMSE)"]
        binaryClass["Binary Classification\n(Log Loss)"]
        multiClass["Multiclass Classification\n(Log Loss)"]
        custom["Custom Objectives"]
    end
    
    objective["Objective Function"] --> |"Determines"| gradientCalc["Gradient Calculation"]
    gradientCalc --> |"Feeds"| updateCalc["Update Calculation"]
    updateCalc --> |"Produces"| termScores["Term Scores"]
```

The native layer determines appropriate update values based on the objective function, gradients, and hessians.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:630-675]()
- [shared/libebm/GenerateTermUpdate.cpp:161-222]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:100-148]()

## Special Training Modes

### Differential Privacy

EBMs support differential privacy, which modifies the training process:

1. Uses random splits rather than optimal splits
2. Adds calibrated noise to protect privacy
3. Adjusts parameters for privacy-utility trade-offs

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:726-932]()
- [shared/libebm/PartitionRandomBoosting.cpp:1-40]()

### Monotonic Constraints

EBMs can enforce monotonicity constraints on features:

1. During splitting, only considers splits that maintain monotonicity
2. Can be increasing, decreasing, or automatically determined

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:175-180]()
- [shared/libebm/PartitionOneDimensionalBoosting.cpp:724-749]()

## Model Output and Scoring

After training, the model contains:

1. **Term Scores**: Learned contribution values for each bin of each term
2. **Bin Definitions**: Boundaries that map feature values to bins
3. **Intercept**: Base prediction value

These components work together to produce predictions for new data points by summing the relevant bin scores across all terms.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:215-219]()
- [shared/libebm/ApplyTermUpdate.cpp:34-224]()

---

# Page: EBM Data Preprocessing

# EBM Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interpret-core/interpret/ext/extension_utils.py](python/interpret-core/interpret/ext/extension_utils.py)
- [python/interpret-core/interpret/glassbox/_ebm/_bin.py](python/interpret-core/interpret/glassbox/_ebm/_bin.py)
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py](python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py)
- [python/interpret-core/interpret/glassbox/_ebm/_multiclass.py](python/interpret-core/interpret/glassbox/_ebm/_multiclass.py)
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py](python/interpret-core/interpret/glassbox/_ebm/_utils.py)
- [python/interpret-core/interpret/utils/_clean_simple.py](python/interpret-core/interpret/utils/_clean_simple.py)
- [python/interpret-core/interpret/utils/_clean_x.py](python/interpret-core/interpret/utils/_clean_x.py)
- [python/interpret-core/interpret/utils/_compressed_dataset.py](python/interpret-core/interpret/utils/_compressed_dataset.py)
- [python/interpret-core/interpret/utils/_preprocessor.py](python/interpret-core/interpret/utils/_preprocessor.py)
- [python/interpret-core/interpret/utils/_unify_data.py](python/interpret-core/interpret/utils/_unify_data.py)
- [python/interpret-core/tests/glassbox/ebm/test_bin.py](python/interpret-core/tests/glassbox/ebm/test_bin.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm_exact.py](python/interpret-core/tests/glassbox/ebm/test_ebm_exact.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm_utils.py](python/interpret-core/tests/glassbox/ebm/test_ebm_utils.py)
- [python/interpret-core/tests/greybox/test_treeinterpreter.py](python/interpret-core/tests/greybox/test_treeinterpreter.py)
- [python/interpret-core/tests/test_explainers.py](python/interpret-core/tests/test_explainers.py)
- [python/interpret-core/tests/test_selenium.py](python/interpret-core/tests/test_selenium.py)
- [python/interpret-core/tests/tutils.py](python/interpret-core/tests/tutils.py)
- [python/interpret-core/tests/utils/test_clean_x.py](python/interpret-core/tests/utils/test_clean_x.py)
- [python/interpret-core/tests/utils/test_native.py](python/interpret-core/tests/utils/test_native.py)
- [python/interpret-core/tests/visual/test_inline.py](python/interpret-core/tests/visual/test_inline.py)

</details>



This document describes the data preprocessing pipeline for Explainable Boosting Machine (EBM) models in InterpretML. It covers how raw data is converted into a format suitable for EBM training and prediction, including feature type detection, handling of missing values, binning of continuous features, and encoding of categorical features. For information about the EBM training process itself, see [EBM Training Process](#3.1). For information about interaction detection, see [EBM Interaction Detection](#3.3).

## Core Concepts

The EBM preprocessing system converts input data of varying formats into a standardized representation that can be efficiently processed by the EBM algorithm. The key tasks include:

1. Detecting and validating feature types
2. Binning continuous features into discrete intervals
3. Encoding categorical features as integers
4. Handling missing and unseen values consistently
5. Supporting privacy-preserving data preprocessing options

```mermaid
flowchart TD
    subgraph "EBM Preprocessing Pipeline"
        direction LR
        rawData["Raw Input Data"] --> preClean["Normalize Input Data Format"]
        preClean --> featureDetection["Feature Type Detection"]
        featureDetection --> continuousBranch["Continuous Features"]
        featureDetection --> categoricalBranch["Categorical Features"]
        
        continuousBranch --> binningContinuous["Binning (Discretization)"]
        categoricalBranch --> encodingCategorical["Categorical Encoding"]
        
        binningContinuous --> discretizedData["Discretized Features"]
        encodingCategorical --> encodedData["Encoded Features"]
        
        discretizedData --> finalData["EBM-Ready Data Format"]
        encodedData --> finalData
        
        finalData --> ebmTraining["EBM Model Training"]
        finalData --> ebmPrediction["EBM Model Prediction"]
    end
```

Sources:
- [python/interpret-core/interpret/utils/_preprocessor.py:119-596](python/interpret-core/interpret/utils/_preprocessor.py:119-596)
- [python/interpret-core/interpret/utils/_clean_x.py:4-589](python/interpret-core/interpret/utils/_clean_x.py:4-589)

## EBMPreprocessor

The central component of the data preprocessing system is the `EBMPreprocessor` class, which follows the scikit-learn transformer API pattern. It handles the transformation of raw data into a format suitable for EBM models.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `feature_names` | Names for each feature | Auto-generated |
| `feature_types` | Types of features ('continuous', 'nominal', 'ordinal', 'ignore') | Auto-detected |
| `max_bins` | Maximum number of bins for continuous features | 256 |
| `binning` | Binning strategy ('quantile', 'rounded_quantile', 'uniform', 'winsorized', 'private') | 'quantile' |
| `min_samples_bin` | Minimum number of samples per bin for quantile binning | 1 |
| `min_unique_continuous` | Minimum number of unique values to treat feature as continuous | 0 |
| `epsilon`, `delta` | Differential privacy parameters | None |

### Main Methods

```mermaid
classDiagram
    class EBMPreprocessor {
        +feature_names_in_: list
        +feature_types_in_: list
        +bins_: list
        +bin_weights_: list
        +feature_bounds_: ndarray
        +histogram_weights_: list
        +fit(X, y, sample_weight)
        +transform(X)
        +fit_transform(X, y, sample_weight)
    }
    
    class DataPreprocessing {
        +preclean_X(X, feature_names, feature_types)
        +unify_columns(X, n_samples, feature_names, feature_types)
        +_process_column_initial(X_col, nonmissings, processing, min_unique_continuous)
        +categorical_encode(uniques, indexes, nonmissings, categories)
    }
    
    class NativeInterface {
        +cut_quantile(X_col, min_samples_bin, round_mode, max_cuts)
        +cut_uniform(X_col, max_cuts)
        +cut_winsorized(X_col, max_cuts)
        +discretize(X_col, cuts)
    }
    
    EBMPreprocessor --> DataPreprocessing: uses
    EBMPreprocessor --> NativeInterface: uses for efficient computation
```

Sources:
- [python/interpret-core/interpret/utils/_preprocessor.py:119-187](python/interpret-core/interpret/utils/_preprocessor.py:119-187)
- [python/interpret-core/interpret/utils/_preprocessor.py:163-505](python/interpret-core/interpret/utils/_preprocessor.py:163-505)

## Feature Type Detection

If feature types are not explicitly provided, EBM automatically detects the appropriate type for each feature:

```mermaid
flowchart TD
    input["Input Feature"] --> isExplicit{"Feature Type\nSpecified?"}
    isExplicit -->|"Yes"| useExplicit["Use Specified Type"]
    isExplicit -->|"No"| checkDataType{"Data Type?"}
    
    checkDataType -->|"Object/String"| tryConvertNumeric{"Convertible to\nNumeric?"}
    checkDataType -->|"Numeric"| checkUniqueness{"Unique Values >\nmin_unique_continuous?"}
    
    tryConvertNumeric -->|"Yes"| checkUniqueness
    tryConvertNumeric -->|"No"| setNominal["Set as 'nominal'"]
    
    checkUniqueness -->|"Yes"| setContinuous["Set as 'continuous'"]
    checkUniqueness -->|"No"| setNominal
```

- **continuous**: Numeric features with ordered values
- **nominal**: Categorical features with no inherent order
- **ordinal**: Categorical features with a meaningful order
- **ignore**: Features to be excluded from model

If `min_unique_continuous` is set to a value greater than zero, numeric features with fewer unique values than this threshold will be treated as categorical (nominal).

Sources:
- [python/interpret-core/interpret/utils/_clean_x.py:499-587](python/interpret-core/interpret/utils/_clean_x.py:499-587)
- [python/interpret-core/interpret/utils/_preprocessor.py:272-480](python/interpret-core/interpret/utils/_preprocessor.py:272-480)

## Binning Process

Binning (discretization) transforms continuous features into discrete bins, which makes it possible for EBM to efficiently learn non-linear relationships.

### Binning Strategies

```mermaid
flowchart TD
    feature["Continuous Feature"] --> binningMethod{"Binning Method"}
    
    binningMethod -->|"quantile"| quantileBinning["Equal Sample Count Bins"]
    binningMethod -->|"rounded_quantile"| roundedQuantileBinning["Quantile Bins with\nRounded Cut Points"]
    binningMethod -->|"uniform"| uniformBinning["Equal Width Bins"]
    binningMethod -->|"winsorized"| winsorizedBinning["Handle Outliers, then\nUniform Binning"]
    binningMethod -->|"private"| privateBinning["Differential Privacy\nPreserving Binning"]
    
    quantileBinning & roundedQuantileBinning & uniformBinning & winsorizedBinning & privateBinning --> generateCutPoints["Generate Cut Points"]
    generateCutPoints --> discretizeValues["Discretize Values:\n- Missing → Bin 0\n- < cut[0] → Bin 1\n- ≥ cut[i-1], < cut[i] → Bin i+1\n- ≥ last cut → Bin n+1\n- Unseen values → Bin n+2"]
```

The resulting bins are stored in the `bins_` attribute of the `EBMPreprocessor`, which is a list of bin definitions for each feature. For continuous features, the bin definition is an array of cut points.

Sources:
- [python/interpret-core/interpret/utils/_preprocessor.py:35-70](python/interpret-core/interpret/utils/_preprocessor.py:35-70)
- [python/interpret-core/interpret/utils/_preprocessor.py:345-395](python/interpret-core/interpret/utils/_preprocessor.py:345-395)

## Categorical Encoding

Categorical features (nominal and ordinal) are encoded as integers for efficient processing:

```mermaid
flowchart TD
    catFeature["Categorical Feature"] --> getUniques["Extract Unique Values"]
    getUniques --> createMapping["Create Category to Integer Mapping"]
    createMapping --> applyEncoding["Apply Encoding to Data"]
    applyEncoding --> handleSpecial["Handle Special Cases:\n- Missing → 0\n- Unseen → max_index + 1"]
```

The encodings are stored in the `bins_` attribute of the `EBMPreprocessor`. For categorical features, the bin definition is a dictionary mapping category strings to integer indices.

### Ordering Options for Nominal Features

- **nominal_alphabetical**: Categories are sorted alphabetically 
- **nominal_prevalence**: Categories are sorted by their frequency in the data

Sources:
- [python/interpret-core/interpret/utils/_clean_x.py:442-496](python/interpret-core/interpret/utils/_clean_x.py:442-496)
- [python/interpret-core/interpret/utils/_preprocessor.py:401-478](python/interpret-core/interpret/utils/_preprocessor.py:401-478)

## Missing and Unseen Value Handling

EBM has a consistent approach for handling missing and unseen values:

- **Missing values** (NaN, None): Assigned to bin 0
- **Unseen categories**: Categories not observed during training are assigned to a special "unseen" bin
- **Values outside bin range**: For continuous features, values beyond the observed range during training get assigned to the outer bins

This approach allows the model to learn specific patterns for missing or unseen values rather than requiring imputation.

Sources:
- [python/interpret-core/interpret/utils/_clean_x.py:589-599](python/interpret-core/interpret/utils/_clean_x.py:589-599)
- [python/interpret-core/interpret/utils/_preprocessor.py:542-558](python/interpret-core/interpret/utils/_preprocessor.py:542-558)

## Privacy-Preserving Preprocessing

When the `binning` parameter is set to "private", EBM uses differential privacy techniques to protect sensitive information:

```mermaid
flowchart LR
    subgraph "Privacy-Preserving Binning"
        direction TB
        data["Input Data"] --> validateParams["Validate Privacy Parameters\n(epsilon, delta)"]
        validateParams --> calculateNoiseScale["Calculate Noise Scale\nBased on Privacy Budget"]
        calculateNoiseScale --> applyNoise["Apply Noise to Bin Counts"]
        applyNoise --> createPrivateBins["Create Privacy-Preserving Bins"]
    end
```

The implementation includes:
- Support for different composition methods ("classic" or "gdp")
- Privacy bounds to prevent information leakage
- Appropriate warnings for potential privacy violations

Sources:
- [python/interpret-core/interpret/utils/_preprocessor.py:234-257](python/interpret-core/interpret/utils/_preprocessor.py:234-257) 
- [python/interpret-core/interpret/utils/_preprocessor.py:347-358](python/interpret-core/interpret/utils/_preprocessor.py:347-358)
- [python/interpret-core/interpret/utils/_preprocessor.py:428-439](python/interpret-core/interpret/utils/_preprocessor.py:428-439)

## Integration with EBM

The preprocessed data flows into the EBM model for training and prediction:

```mermaid
flowchart TD
    subgraph "Training Flow"
        rawTrainingData["Raw Training Data"] --> ebmPreprocessorFit["EBMPreprocessor.fit()"]
        ebmPreprocessorFit --> storedBins["Store Bins & Encodings"]
        ebmPreprocessorFit --> ebmPreprocessorTransform["EBMPreprocessor.transform()"]
        ebmPreprocessorTransform --> discretizedTrainingData["Discretized Training Data"]
        discretizedTrainingData --> ebmTraining["EBM Model Training"]
        ebmTraining --> trainedModel["Trained EBM Model"]
    end
    
    subgraph "Prediction Flow"
        rawPredictionData["Raw Prediction Data"] --> reusePreprocessor["Reuse Fitted EBMPreprocessor"]
        storedBins -.-> reusePreprocessor
        reusePreprocessor --> discretizedPredictionData["Discretized Prediction Data"]
        discretizedPredictionData --> evalTerms["eval_terms()"]
        trainedModel -.-> evalTerms
        evalTerms --> ebmPredictScores["ebm_predict_scores()"]
        ebmPredictScores --> predictions["Model Predictions"]
    end
```

During prediction, the same binning/encoding applied during training is reused to ensure consistency. This critical step ensures that the model interprets new data in the same way it was trained.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_bin.py:21-108](python/interpret-core/interpret/glassbox/_ebm/_bin.py:21-108)
- [python/interpret-core/interpret/glassbox/_ebm/_bin.py:111-140](python/interpret-core/interpret/glassbox/_ebm/_bin.py:111-140)

## Technical Implementation Details

### Bin Structure

The `bins_` attribute has a complex structure to support both different feature types and interaction terms:

```
bins_ = [
    # For continuous features
    [numpy.array([cut1, cut2, ...])],
    
    # For categorical features
    [{"category1": 1, "category2": 2, ...}],
    
    # For features used in interactions
    [bin_level1, bin_level2, ...]
]
```

For features used in interactions, multiple bin levels may be stored to support different levels of resolution for pairs or higher-order interactions.

### Categorical to String Conversion

A significant amount of code is dedicated to converting various data types to strings for categorical features. This ensures:

1. Cross-platform compatibility (JSON serialization)
2. Consistent handling of edge cases (boolean values, floating-point numbers)
3. Proper handling of numeric values that need to be treated as categories

### Native Code Integration

For performance reasons, many of the computationally intensive operations (binning, discretization) are implemented in C++ and accessed through the `Native` singleton interface.

Sources:
- [python/interpret-core/interpret/utils/_compressed_dataset.py:14-156](python/interpret-core/interpret/utils/_compressed_dataset.py:14-156)
- [python/interpret-core/interpret/utils/_clean_x.py:118-230](python/interpret-core/interpret/utils/_clean_x.py:118-230)

## Common Use Cases

### Basic Usage with Default Settings

```python
from interpret.utils import EBMPreprocessor

# Auto-detect feature types
preprocessor = EBMPreprocessor()
preprocessor.fit(X_train)
X_train_binned = preprocessor.transform(X_train)
X_test_binned = preprocessor.transform(X_test)
```

### Specifying Feature Types Explicitly

```python
# Explicitly define feature types for more control
feature_names = ["age", "gender", "income", "education"]
feature_types = ["continuous", "nominal", "continuous", "ordinal"]
preprocessor = EBMPreprocessor(feature_names=feature_names, feature_types=feature_types)
```

### Using Privacy-Preserving Binning

```python
# Setup for differential privacy
preprocessor = EBMPreprocessor(
    binning="private",
    epsilon=1.0,  # Privacy budget
    delta=1e-5,   # Failure probability
    composition="gdp",  # Gaussian Differential Privacy
    privacy_bounds={"age": [0, 100], "income": [0, 250000]}  # Known public ranges
)
```

## Conclusion

The EBM Data Preprocessing system is an essential component that enables EBMs to handle various data types while maintaining interpretability. By converting raw data into a consistent binned representation, it allows the EBM algorithm to efficiently learn both linear and non-linear patterns in the data, while preserving the ability to generate clear explanations of the model's predictions.

Understanding the preprocessing pipeline is crucial for effectively working with EBMs, especially when dealing with unusual data types, handling missing values, or requiring privacy-preserving machine learning.

Sources:
- [python/interpret-core/interpret/utils/_preprocessor.py](python/interpret-core/interpret/utils/_preprocessor.py)
- [python/interpret-core/interpret/utils/_clean_x.py](python/interpret-core/interpret/utils/_clean_x.py)
- [python/interpret-core/interpret/glassbox/_ebm/_bin.py](python/interpret-core/interpret/glassbox/_ebm/_bin.py)

---

# Page: EBM Interaction Detection

# EBM Interaction Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_link.py](python/interpret-core/interpret/utils/_link.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_purify.py](python/interpret-core/interpret/utils/_purify.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [python/interpret-core/tests/utils/test_link.py](python/interpret-core/tests/utils/test_link.py)
- [python/interpret-core/tests/utils/test_purify.py](python/interpret-core/tests/utils/test_purify.py)
- [shared/libebm/PartitionMultiDimensionalStraight.cpp](shared/libebm/PartitionMultiDimensionalStraight.cpp)
- [shared/libebm/PartitionMultiDimensionalTree.cpp](shared/libebm/PartitionMultiDimensionalTree.cpp)
- [shared/libebm/Purify.cpp](shared/libebm/Purify.cpp)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/PurifyTest.cpp](shared/libebm/tests/PurifyTest.cpp)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



This document explains how InterpretML detects and measures interactions between features in Explainable Boosting Machine (EBM) models. It covers the core interaction detection algorithm, implementation details, and configuration options.

For information about the EBM training process in general, see [EBM Training Process](#3.1).
For information about how EBM models work with the detected interactions, see [EBM Utility Functions](#3.4).

## Overview of Feature Interactions

Feature interactions in machine learning occur when the combined effect of two or more features on the target variable is not purely additive. For example, while age and income might each individually influence loan approval decisions, their interaction might reveal that young high-income applicants have different approval patterns than would be predicted by considering age and income separately.

The EBM interaction detection system identifies and quantifies the strength of these interactions, allowing the model to capture more complex relationships while maintaining interpretability.

```mermaid
flowchart TD
    subgraph "Interaction Detection System"
        direction TB
        input["Input Data"]
        binning["Feature Binning"]
        calculate["Calculate Interaction Strengths"]
        rank["Rank Interactions"]
        output["Ranked Interaction Pairs"]
        
        input --> binning
        binning --> calculate
        calculate --> rank
        rank --> output
    end
```

Sources: [python/interpret-core/interpret/utils/_measure_interactions.py:33-297](). [python/interpret-core/interpret/utils/_rank_interactions.py:18-81]().

## FAST Algorithm Implementation

InterpretML's interaction detection is based on the FAST (Feature Interaction in Additive STatistical models) algorithm, originally described in the paper "Intelligible Models for Classification and Regression" (Lou et al., 2013).

The core idea is to measure how much predictive performance is gained by modeling the interaction between features compared to modeling them independently.

### Core Components and Data Flow

```mermaid
flowchart LR
    subgraph "Python Layer"
        measure["measure_interactions()"]
        rank["rank_interactions()"]
    end
    
    subgraph "C++ Layer"
        native["Native"]
        interaction["InteractionDetector"]
        calcStrength["calc_interaction_strength()"]
    end
    
    subgraph "Data Processing"
        construct["construct_bins()"]
        binNative["bin_native_by_dimension()"]
    end
    
    measure --> construct
    construct --> binNative
    binNative --> rank
    rank --> interaction
    interaction --> calcStrength
    calcStrength -- "return interaction strength" --> rank
    rank -- "return ranked interactions" --> measure
    native --- interaction
```

The interaction detection process follows these steps:

1. **Data Preparation**: The input data is binned (discretized) similarly to the main EBM training process.

2. **Interaction Strength Calculation**: For each feature pair, the system calculates an interaction strength score.

3. **Ranking**: Interactions are ranked by their strength, and the top `n` interactions can be returned.

Sources: [python/interpret-core/interpret/utils/_measure_interactions.py:33-297](). [python/interpret-core/interpret/utils/_rank_interactions.py:18-81](). [shared/libebm/PartitionMultiDimensionalStraight.cpp:31-112]().

## Interaction Strength Calculation

The interaction strength calculation is the core of the FAST algorithm. It works by:

1. Considering a feature pair (or more features for higher-order interactions)
2. Building a model that captures the joint distribution of these features
3. Measuring how much this joint model improves over independent feature models

```mermaid
flowchart LR
    subgraph "Interaction Strength Calculation"
        dimension["Feature Pair"]
        dataset["Binned Dataset"]
        detector["InteractionDetector"]
        strength["Interaction Strength"]
        
        dimension --> detector
        dataset --> detector
        detector --> strength
    end
    
    subgraph "Configuration Flags"
        purify["CalcInteractionFlags_Purify"]
        newton["CalcInteractionFlags_DisableNewton"]
        full["CalcInteractionFlags_Full"]
        flags["interaction_flags"]
        
        purify --> flags
        newton --> flags
        full --> flags
        flags --> detector
    end
```

The calculation leverages C++ for performance, and includes several configuration options to control the calculation behavior:

- `CalcInteractionFlags_Purify`: Uses purification to separate additive and interactive effects
- `CalcInteractionFlags_DisableNewton`: Disables Newton's method for optimization
- `CalcInteractionFlags_Full`: Uses a more comprehensive but slower calculation method

Sources: [python/interpret-core/interpret/utils/_rank_interactions.py:18-81](). [python/interpret-core/interpret/develop.py:14-29](). [shared/libebm/inc/libebm.h:238-241]().

## Purification in Interaction Detection

Purification is a key technique used in EBM interaction detection. It separates a multi-dimensional tensor (representing feature interactions) into additive components and pure interaction components.

### What is Purification?

Purification transforms a tensor of scores into:
1. A purified tensor where the weighted sum along any dimension is zero
2. A set of lower-dimensional tensors representing main effects 
3. An intercept term

This decomposition makes the interaction effects more interpretable by separating them from main effects.

```mermaid
flowchart LR
    subgraph "Purification Process"
        scores["Feature Interaction\nScores Tensor"]
        purify["purify()"]
        purified["Purified Tensor"]
        impurities["Main Effects"]
        intercept["Intercept"]
        
        scores --> purify
        purify --> purified
        purify --> impurities
        purify --> intercept
    end
```

The purification algorithm is based on the paper "Purifying Interaction Effects with the Functional ANOVA: An Efficient Algorithm for Recovering Identifiable Additive Models" (Lengerich et al., 2019).

Sources: [python/interpret-core/interpret/utils/_purify.py:18-127](). [shared/libebm/Purify.cpp:1-216]().

## Measuring Interactions in EBM

The primary function for measuring interactions is `measure_interactions()`. This function:

1. Takes a dataset and optionally a list of specific interactions to evaluate
2. Performs data binning/discretization
3. Creates an interaction detector for measuring interaction strengths
4. Returns ranked interactions with their strengths

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `X` | Feature data |
| `y` | Target values |
| `interactions` | Specific interactions to evaluate or max number to return |
| `init_score` | Optional initialization scores |
| `max_interaction_bins` | Maximum number of bins for interaction features |
| `min_samples_leaf` | Minimum samples required for tree splits |
| `objective` | Objective function (e.g., "rmse", "log_loss") |

### Example Output

The function returns a list of tuples where each tuple contains:
1. A feature interaction pair (or tuple for higher-order interactions)
2. The interaction strength (higher values indicate stronger interactions)

For example: `[((1, 2), 0.134), ((3, 7), 0.0842)]`

Sources: [python/interpret-core/interpret/utils/_measure_interactions.py:33-297](). [python/interpret-core/interpret/utils/_rank_interactions.py:18-81]().

## Integration with EBM Models

Interaction detection is tightly integrated with the EBM model training process. In the EBM class, interaction detection happens through:

1. The `interactions` parameter in the constructor, which can be:
   - An integer specifying how many interaction terms to include
   - A list of specific feature pairs to consider
   - None to disable interaction detection

2. During model fitting, after the main features are trained, interaction terms are detected and then trained.

```mermaid
flowchart TD
    subgraph "EBM Model Training"
        initEBM["Initialize EBM"]
        trainMain["Train Main Features"]
        detectInt["Detect Interactions"]
        trainInt["Train Interaction Terms"]
        finalModel["Final Model"]
        
        initEBM --> trainMain
        trainMain --> detectInt
        detectInt --> trainInt
        trainInt --> finalModel
    end
    
    subgraph "Interaction Detection Settings"
        intParam["interactions parameter"]
        maxBins["max_interaction_bins"]
        
        intParam --> detectInt
        maxBins --> detectInt
    end
```

Sources: [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:828-996](). [python/interpret-core/interpret/utils/_measure_interactions.py:33-297]().

## Advanced Configuration

Interaction detection can be customized through several configuration options:

### Flags

The `calc_interaction_flags` parameter controls how interactions are calculated:

| Flag | Description |
|------|-------------|
| `CalcInteractionFlags_Default` | Standard calculation |
| `CalcInteractionFlags_Purify` | Use purification |
| `CalcInteractionFlags_DisableNewton` | Disable Newton's method |
| `CalcInteractionFlags_Full` | More thorough (but slower) calculation |

### Developer Options

The `develop` module provides additional options for advanced users:

| Option | Description |
|--------|-------------|
| `full_interaction` | Enables more comprehensive interaction calculations |
| `purify_result` | Controls purification of results |

Example:
```python
from interpret import develop
develop.set_option("full_interaction", True)
```

Sources: [python/interpret-core/interpret/develop.py:14-29](). [shared/libebm/inc/libebm.h:238-241]().

## Performance Considerations

Interaction detection can be computationally intensive, especially for datasets with many features. Some considerations:

1. **Binning Strategy**: The `max_interaction_bins` parameter controls the granularity of binning for interactions. Lower values improve performance but may reduce accuracy.

2. **Selective Detection**: Instead of examining all possible interactions, consider specifying the ones you're interested in.

3. **Hardware Acceleration**: The system leverages SIMD instructions when available for performance.

```mermaid
flowchart LR
    subgraph "Performance Optimizations"
        binning["Binning Control"]
        selective["Selective Detection"]
        accel["Hardware Acceleration"]
    end
    
    subgraph "Key Parameters"
        maxBins["max_interaction_bins"]
        interactions["interactions parameter"]
        acceleration["acceleration flag"]
        
        maxBins --- binning
        interactions --- selective
        acceleration --- accel
    end
```

Sources: [python/interpret-core/interpret/utils/_measure_interactions.py:41-72](). [python/interpret-core/interpret/utils/_native.py:58-66]().

---

# Page: EBM Utility Functions

# EBM Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interpret/python/examples/images/group-importances-global-lstat.png](docs/interpret/python/examples/images/group-importances-global-lstat.png)
- [docs/interpret/python/examples/images/group-importances-local-exp.png](docs/interpret/python/examples/images/group-importances-local-exp.png)
- [docs/interpret/python/examples/interpretable-regression-synthetic.ipynb](docs/interpret/python/examples/interpretable-regression-synthetic.ipynb)
- [docs/interpret/python/examples/merge-ebms.ipynb](docs/interpret/python/examples/merge-ebms.ipynb)
- [python/interpret-core/interpret/ext/extension_utils.py](python/interpret-core/interpret/ext/extension_utils.py)
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py](python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py)
- [python/interpret-core/interpret/glassbox/_ebm/_multiclass.py](python/interpret-core/interpret/glassbox/_ebm/_multiclass.py)
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py](python/interpret-core/interpret/glassbox/_ebm/_utils.py)
- [python/interpret-core/interpret/utils/_synthetic.py](python/interpret-core/interpret/utils/_synthetic.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm_exact.py](python/interpret-core/tests/glassbox/ebm/test_ebm_exact.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm_utils.py](python/interpret-core/tests/glassbox/ebm/test_ebm_utils.py)
- [python/interpret-core/tests/glassbox/ebm/test_merge_ebms.py](python/interpret-core/tests/glassbox/ebm/test_merge_ebms.py)
- [python/interpret-core/tests/greybox/test_treeinterpreter.py](python/interpret-core/tests/greybox/test_treeinterpreter.py)
- [python/interpret-core/tests/test_explainers.py](python/interpret-core/tests/test_explainers.py)
- [python/interpret-core/tests/test_selenium.py](python/interpret-core/tests/test_selenium.py)
- [python/interpret-core/tests/tutils.py](python/interpret-core/tests/tutils.py)
- [python/interpret-core/tests/utils/test_native.py](python/interpret-core/tests/utils/test_native.py)
- [python/interpret-core/tests/visual/test_inline.py](python/interpret-core/tests/visual/test_inline.py)

</details>



This page documents the utility functions that support Explainable Boosting Machine (EBM) models in the InterpretML framework. These utilities handle various tasks such as data manipulation, model processing, term management, and model merging. For information about the core EBM training process, see [EBM Training Process](#3.1).

## Core Utility Functions

The core utility functions provide fundamental operations for EBM models, arranged in several categories based on their purpose.

```mermaid
flowchart TB
    subgraph "EBM Utility Functions"
        direction TB
        
        subgraph "Data Manipulation"
            midpoint["_midpoint()"]
            convertCat["convert_categorical_to_continuous()"]
            proportionalTensor["_create_proportional_tensor()"]
        end
        
        subgraph "Term Processing"
            processBagTerms["process_bag_terms()"]
            processTerms["process_terms()"]
            restoreMissing["restore_missing_value_zeros()"]
        end
        
        subgraph "Term Management"
            generateNames["generate_term_names()"]
            generateTypes["generate_term_types()"]
            orderTerms["order_terms()"]
            removeExtraBins["remove_extra_bins()"]
        end
        
        subgraph "Interval Handling"
            convertIntervals["convert_to_intervals()"]
            convertCuts["convert_to_cuts()"]
        end
        
        subgraph "Bag Creation"
            makeBag["make_bag()"]
        end
        
        subgraph "Model Merging"
            mergeEBMs["merge_ebms()"]
            harmonizeTensor["_harmonize_tensor()"]
        end
        
        subgraph "Synthetic Data"
            makeSynthetic["make_synthetic()"]
            normalizeCategoricals["_normalize_categoricals()"]
            checkSyntheticDataset["_check_synthetic_dataset()"]
        end
    end
```

Sources: 
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:20-40]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:43-114]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:117-147]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:150-197]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:200-230]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:233-241]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:244-256]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:259-296]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:299-347]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:352-388]()
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:23-277]()
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:280-1095]()
- [python/interpret-core/interpret/utils/_synthetic.py:16-111]()
- [python/interpret-core/interpret/utils/_synthetic.py:393-436]()

### Data Manipulation Functions

#### _midpoint Function

The `_midpoint` function calculates the midpoint between two values with high numerical accuracy, which is important for binning continuous features.

```python
def _midpoint(low: float, high: float) -> float:
    """Return midpoint between `low` and `high` with high numerical accuracy."""
    # Implementation handles special cases for numerical stability
```

Sources: [python/interpret-core/interpret/glassbox/_ebm/_utils.py:20-40]()

#### convert_categorical_to_continuous Function

This function converts categorical features to continuous features, which is useful when merging models or handling categorical data that was originally continuous.

```mermaid
flowchart TD
    start["convert_categorical_to_continuous()"]
    cluster["Group categories into clusters"]
    compute["Compute cut points between clusters"]
    map["Create mapping between old and new bin indices"]
    result["Return cuts, mapping, min/max values"]
    
    start --> cluster
    cluster --> compute
    compute --> map
    map --> result
```

Sources: [python/interpret-core/interpret/glassbox/_ebm/_utils.py:43-114]()

#### _create_proportional_tensor Function

Creates a tensor with values proportioned according to weights on each axis. This is used for distributing weights in interaction terms.

Sources: [python/interpret-core/interpret/glassbox/_ebm/_utils.py:117-147]()

### Term Processing Functions

#### process_bag_terms and process_terms Functions

These functions process the scores and weights of EBM terms:

- `process_bag_terms`: Processes a single bag's terms, normalizing scores and handling missing values
- `process_terms`: Processes terms across all bags, computing weighted averages and standard deviations

```mermaid
flowchart TD
    processBag["process_bag_terms()"]
    processTerms["process_terms()"]
    
    purify["purify() - Optional score purification"]
    mean["Compute and subtract mean"]
    restore["restore_missing_value_zeros()"]
    
    average["Compute weighted average across bags"]
    stddev["Compute standard deviation across bags"]
    
    processBag --> purify
    processBag --> mean
    processBag --> restore
    
    processTerms --> processBag
    processTerms --> average
    processTerms --> stddev
```

Sources: 
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:150-197]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:200-230]()

### Name Generation and Organization Functions

#### Term Name and Type Generation

- `generate_term_names`: Creates human-readable names for feature terms and interactions
- `generate_term_types`: Creates type descriptions for terms (continuous, nominal, or interaction)
- `order_terms`: Sorts terms by complexity (number of features) and feature indices

```python
def generate_term_names(feature_names, term_features):
    return [" & ".join(feature_names[i] for i in grp) for grp in term_features]

def generate_term_types(feature_types, term_features):
    return [
        feature_types[grp[0]] if len(grp) == 1 else "interaction"
        for grp in term_features
    ]
```

Sources: 
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:233-241]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:244-256]()

#### remove_extra_bins Function

Simplifies the model by removing unnecessary higher interaction level bins that aren't used in any terms.

Sources: [python/interpret-core/interpret/glassbox/_ebm/_utils.py:259-296]()

### Interval and Cut Handling Functions

#### convert_to_intervals and convert_to_cuts Functions

These functions convert between cut points and intervals for binning continuous features:
- `convert_to_intervals`: Converts a list of cut points to a list of intervals
- `convert_to_cuts`: Converts a list of intervals to a list of cut points

Sources: 
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:299-314]()
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:317-347]()

### Bag Creation Function

#### make_bag Function

Creates train/validation splits for bagging, with support for stratified sampling:

```python
def make_bag(y, n_classes, test_size, rng, is_stratified):
    # Creates indices for validation samples, with the rest used for training
```

Sources: [python/interpret-core/interpret/glassbox/_ebm/_utils.py:352-388]()

## Model Merging Utilities

The EBM framework includes utilities for merging multiple trained EBM models, which is useful for ensemble methods or distributed training.

```mermaid
flowchart TD
    mergeEBMs["merge_ebms()"]
    validateModels["Validate models"]
    mergeFeatures["Merge feature information"]
    harmonizeTensor["Harmonize tensors"]
    process["Process terms and compute weights"]
    
    mergeEBMs --> validateModels
    validateModels --> mergeFeatures
    mergeFeatures --> harmonizeTensor
    harmonizeTensor --> process
```

Sources: [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:280-1095]()

### merge_ebms Function

The `merge_ebms` function allows multiple EBM models trained on similar datasets to be combined into a single model. This is particularly useful for:

1. Creating ensemble models
2. Merging models trained on different subsets of data
3. Combining independently trained models

The function ensures that feature binnings, term structures, and weights are properly harmonized across models.

```python
def merge_ebms(models):
    """Merges EBM models trained on similar datasets that have the same set of features.

    Args:
        models: List of EBM models to be merged.

    Returns:
        An EBM model with averaged mean and standard deviation of input models.
    """
```

The merged model preserves the interpretability features of the original models, making it possible to view feature importances, interactions, and explanations.

Sources: 
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:280-334]()
- [docs/interpret/python/examples/merge-ebms.ipynb:1-150]()

### _harmonize_tensor Function

This internal function is used by `merge_ebms` to align tensors from different models that may have different bin structures:

```python
def _harmonize_tensor(
    new_feature_idxs,
    new_bounds,
    new_bins,
    old_feature_idxs,
    old_bounds,
    old_bins,
    old_mapping,
    old_tensor,
    bin_evidence_weight,
):
    # Aligns tensors across models with different binning structures
```

The function handles the complex task of mapping different bin structures between models and proportionally distributing weights and scores.

Sources: [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:23-277]()

## Synthetic Data Generation Utilities

InterpretML includes utilities for generating synthetic data to test EBM models and demonstrate their capabilities.

```mermaid
flowchart LR
    makeSynthetic["make_synthetic()"]
    makeFeatures["_make_synthetic_features()"]
    makeCategorical["_make_categorical_float()/_make_categorical_str()"]
    normalize["_normalize_categoricals()"]
    check["_check_synthetic_dataset()"]
    
    makeSynthetic --> makeFeatures
    makeFeatures --> makeCategorical
    makeSynthetic --> normalize
    check --> normalize
```

Sources: 
- [python/interpret-core/interpret/utils/_synthetic.py:16-111]()
- [python/interpret-core/interpret/utils/_synthetic.py:114-318]()
- [python/interpret-core/interpret/utils/_synthetic.py:322-366]()
- [python/interpret-core/interpret/utils/_synthetic.py:369-436]()
- [python/interpret-core/interpret/utils/_synthetic.py:439-492]()

### make_synthetic Function

This function generates synthetic datasets with known patterns for testing and demonstrating EBM models:

```python
def make_synthetic(
    classes=("class_0", "class_1"),
    n_samples=1000,
    missing=False,
    seed=None,
    output_type="object",
    noise_scale=0.25,
    # ... additional parameters
):
    """
    Creates a synthetic dataset with predefined patterns including:
    - Cosine/sine waves
    - Parabolic relationships
    - Linear terms
    - Square/sawtooth waves
    - Exponential relationships
    - Interaction effects
    """
```

The generated data includes a variety of feature types and relationships, allowing for comprehensive testing of EBM capabilities:

1. Continuous features with various distributions
2. Categorical features with different cardinalities
3. Built-in interaction effects
4. Optional missing values
5. Various output formats (numpy, pandas, sparse matrices)

Sources: 
- [python/interpret-core/interpret/utils/_synthetic.py:16-111]()
- [docs/interpret/python/examples/interpretable-regression-synthetic.ipynb:1-308]()

### _normalize_categoricals Function

Internal function that normalizes categorical features to a numerical representation for EBM processing:

```python
def _normalize_categoricals(X, types, clip_low, clip_high):
    # Converts categorical features to normalized numerical values
```

This function handles both string and float-encoded categorical values, ensuring they can be properly processed by EBM algorithms.

Sources: [python/interpret-core/interpret/utils/_synthetic.py:393-436]()

## Usage Examples

### Merging EBM Models

```python
from interpret.glassbox import ExplainableBoostingClassifier, merge_ebms

# Train multiple EBM models
ebm1 = ExplainableBoostingClassifier(random_state=1)
ebm1.fit(X_train1, y_train1)

ebm2 = ExplainableBoostingClassifier(random_state=2)
ebm2.fit(X_train2, y_train2)

# Merge the models
merged_ebm = merge_ebms([ebm1, ebm2])

# The merged model can be used like any other EBM
predictions = merged_ebm.predict(X_test)
explanations = merged_ebm.explain_global()
```

Sources: [docs/interpret/python/examples/merge-ebms.ipynb:95-139]()

### Creating Synthetic Data for Testing

```python
from interpret.utils import make_synthetic

# Generate regression data
X, y, names, types = make_synthetic(
    classes=None,  # None for regression
    n_samples=5000,
    noise_scale=0.25
)

# Generate classification data
X, y, names, types = make_synthetic(
    classes=["negative", "positive"],  # Binary classification
    n_samples=5000,
    noise_scale=0.25
)

# Generate multiclass data
X, y, names, types = make_synthetic(
    classes=["class_0", "class_1", "class_2"],  # Multiclass
    n_samples=5000
)
```

Sources: [docs/interpret/python/examples/interpretable-regression-synthetic.ipynb:38-52]()

## Relationship with Other EBM Components

The utility functions integrate with other EBM components, particularly the core training engine, interaction detection, and the explanation system.

```mermaid
flowchart TB
    subgraph "InterpretML EBM Components"
        train["EBM Training Core\n(see #3.1)"]
        interact["EBM Interaction Detection\n(see #3.3)"]
        preprocess["EBM Data Preprocessing\n(see #3.2)"]
        utils["EBM Utility Functions"]
        
        subgraph "Utility Function Categories"
            dataManip["Data Manipulation"]
            termProc["Term Processing"]
            nameGen["Name Generation"]
            intervalFuncs["Interval Functions"]
            mergeUtils["Model Merging"]
            synthetic["Synthetic Data"]
        end
        
        train --> termProc
        train --> intervalFuncs
        
        interact --> termProc
        interact --> nameGen
        
        preprocess --> dataManip
        preprocess --> intervalFuncs
        
        utils --> dataManip
        utils --> termProc
        utils --> nameGen
        utils --> intervalFuncs
        utils --> mergeUtils
        utils --> synthetic
    end
```

The utility functions provide essential support for all aspects of EBM functionality, enabling:

1. Proper handling of different data types
2. Processing and normalization of model terms
3. Management of feature interactions
4. Creation of human-readable explanations
5. Merging of independently trained models
6. Generation of synthetic data for testing and examples

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_utils.py:1-388]()
- [python/interpret-core/interpret/glassbox/_ebm/_merge_ebms.py:1-1095]()
- [python/interpret-core/interpret/utils/_synthetic.py:1-492]()

---

# Page: Differential Privacy in EBMs

# Differential Privacy in EBMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [scripts/release_process.txt](scripts/release_process.txt)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



Differential Privacy (DP) in Explainable Boosting Machines (EBMs) provides a rigorous privacy guarantee while maintaining the interpretability benefits of standard EBMs. This page documents the implementation, usage, and technical details of Differentially Private EBMs in the InterpretML library.

For information about standard EBMs without privacy guarantees, see [Explainable Boosting Machine (EBM)](#3).

## Overview of Differential Privacy

Differential privacy is a mathematical framework that provides formal privacy guarantees for machine learning models. It ensures that the presence or absence of any single data point doesn't significantly affect the model's output, thus protecting individuals' privacy while allowing useful insights to be extracted from the data.

Differential privacy works by adding carefully calibrated noise to the learning process. The privacy guarantee is controlled by two parameters:
- **ε (epsilon)**: Controls the privacy-utility trade-off (smaller values = more privacy)
- **δ (delta)**: Represents the probability of privacy failure

```mermaid
flowchart LR
    subgraph "Key Concepts"
        direction TB
        EBM["Explainable Boosting Machine"]
        DP["Differential Privacy"]
        DPEBM["DP-EBM"]
        
        EBM --> DPEBM
        DP --> DPEBM
    end
    
    subgraph "Privacy Guarantees"
        direction TB
        LocalDP["Local Privacy"]
        GlobalDP["Global Privacy"]
        epsilon["ε-DP Parameter"]
        delta["δ-DP Parameter"]
        
        GlobalDP --- epsilon
        GlobalDP --- delta
    end
    
    subgraph "Privacy-Utility Tradeoff"
        utility["Model Accuracy"]
        privacy["Privacy Level"]
        
        utility <-->|"Tradeoff"| privacy
    end
    
    DPEBM --> GlobalDP
    DPEBM --> "Privacy-Utility Tradeoff"
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:224-242]()
- [README.md:107-116]()

## DP-EBM Model Classes

The InterpretML library provides two dedicated model classes for differential privacy:

- **DPExplainableBoostingClassifier**: For classification tasks with privacy protection
- **DPExplainableBoostingRegressor**: For regression tasks with privacy protection

These classes inherit from their non-private counterparts but implement the necessary modifications to ensure differential privacy guarantees.

```mermaid
classDiagram
    class BaseEstimator {
        +fit()
        +predict()
    }
    
    class ExplainerMixin {
        +explain_global()
        +explain_local()
    }
    
    class EBMModel {
        +feature_names
        +feature_types
        +term_scores_
        +bin_weights_
        +fit()
        +predict()
    }
    
    class ExplainableBoostingClassifier {
        +predict_proba()
    }
    
    class ExplainableBoostingRegressor {
        +predict()
    }
    
    class DPExplainableBoostingClassifier {
        +epsilon
        +delta
        +composition
        +bin_budget_frac
        +privacy_bounds
        +privacy_target_min
        +privacy_target_max
    }
    
    class DPExplainableBoostingRegressor {
        +epsilon
        +delta
        +composition
        +bin_budget_frac
        +privacy_bounds
        +privacy_target_min
        +privacy_target_max
    }
    
    BaseEstimator <|-- EBMModel
    ExplainerMixin <|-- EBMModel
    EBMModel <|-- ExplainableBoostingClassifier
    EBMModel <|-- ExplainableBoostingRegressor
    ExplainableBoostingClassifier <|-- DPExplainableBoostingClassifier
    ExplainableBoostingRegressor <|-- DPExplainableBoostingRegressor
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241]()
- [README.md:110-111]()

## Privacy Parameters

DP-EBMs require several parameters to control the privacy guarantees:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `epsilon` | Privacy budget (ε) | Required | Controls privacy-utility tradeoff |
| `delta` | Probability of privacy failure (δ) | Required | Typically set to 1/n² where n is dataset size |
| `composition` | Method for privacy accounting | "gdp" | Options: "gdp" (Gaussian DP) or "classic" |
| `bin_budget_frac` | Fraction of budget for binning | 0.15 | Between 0 and 1 |
| `privacy_bounds` | Custom bounds for features | None | Optional |
| `privacy_target_min` | Lower bound for target | None | Required for regression |
| `privacy_target_max` | Upper bound for target | None | Required for regression |

The choice of these parameters affects both the privacy guarantee and the model's utility.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:374-381]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:712-754]()
- [python/interpret-core/interpret/utils/_privacy.py]() (referenced in the imports)

## Architecture of DP-EBM

The DP-EBM architecture modifies the standard EBM pipeline to incorporate differential privacy at two key stages:

```mermaid
flowchart TD
    data["Input Data"] --> preprocessing["Preprocessing"]
    preprocessing --> bin["Privatized Binning<br>(Uses bin_eps Budget)"]
    bin --> boost["Privatized Boosting<br>(Uses training_eps Budget)"]
    boost --> model["Trained DP-EBM Model"]
    model --> explain["Private Explanations"]
    
    subgraph "Privacy Budget"
        eps["Total Budget (ε, δ)"] --> split["Split Budget"]
        split --> bin_eps["Binning Budget<br>ε * bin_budget_frac"]
        split --> training_eps["Training Budget<br>ε - bin_eps"]
    end
    
    eps -.-> preprocessing
    bin_eps -.-> bin
    training_eps -.-> boost
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:757-932]()
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:221-253]()

## Implementation Details

### Privacy Budget Allocation

The privacy budget (ε, δ) is divided between two main phases:

1. **Binning Phase**: A fraction of the budget (`bin_budget_frac`) is allocated to create private binned representations of features.
2. **Training Phase**: The remaining budget is used for the private boosting process.

```python
# Privacy budget allocation
bin_eps = self.epsilon * self.bin_budget_frac
bin_delta = self.delta / 2
training_eps = self.epsilon - bin_eps
training_delta = self.delta - bin_delta
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:758-760]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:909-910]()

### Noise Addition in Training

During training, noise is added to the gradient updates to ensure privacy:

1. The noise scale is calculated based on:
   - The privacy parameters (ε, δ)
   - The composition method (classic or GDP)
   - The sensitivity of the learning algorithm
   - The number of iterations

2. Noise is then added to the updates in each boosting round:

```mermaid
flowchart LR
    subgraph "Standard EBM"
        direction TB
        grads1["Compute Gradients"] --> updates1["Apply Updates"]
        updates1 --> model1["Updated Model"]
    end
    
    subgraph "DP-EBM"
        direction TB
        grads2["Compute Gradients"] --> noise["Add Gaussian Noise<br>N(0, σ²)"]
        noise --> updates2["Apply Noisy Updates"]
        updates2 --> model2["Privacy-Preserving Model"]
    end
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:221-253]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:912-932]()

### Privacy Accounting

Two methods of privacy accounting are supported:

1. **Classic Composition**: Uses the classic composition theorem with a direct relationship between noise scale and privacy.
   ```python
   noise_scale_boosting = calc_classic_noise_multi(
       total_queries=self.max_rounds * len(term_features) * self.outer_bags,
       target_epsilon=training_eps,
       delta=training_delta,
       sensitivity=domain_size * self.learning_rate * max_weight,
   )
   ```

2. **Gaussian Differential Privacy (GDP)**: Uses an advanced composition method for tighter privacy accounting.
   ```python
   noise_scale_boosting = calc_gdp_noise_multi(
       total_queries=self.max_rounds * len(term_features) * self.outer_bags,
       target_epsilon=training_eps,
       delta=training_delta,
   )
   # Scale by sensitivity
   noise_scale_boosting *= domain_size * self.learning_rate * max_weight
   ```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:912-932]()
- [python/interpret-core/interpret/utils/_privacy.py]() (referenced in the imports)

### Handling Regression Targets

For regression tasks, the range of target values must be bounded to control sensitivity:

```python
if n_classes < Native.Task_GeneralClassification:
    is_privacy_warning = False
    is_clipping = False

    if self.privacy_target_min is None or isnan(self.privacy_target_min):
        is_privacy_warning = True
    else:
        is_clipping = True
        min_target = float(self.privacy_target_min)

    if self.privacy_target_max is None or isnan(self.privacy_target_max):
        is_privacy_warning = True
    else:
        is_clipping = True
        max_target = float(self.privacy_target_max)

    if is_privacy_warning:
        warn(
            "Possible privacy violation: assuming min/max values for "
            "target are public info. Pass in privacy_target_min and "
            "privacy_target_max with known public values to avoid "
            "this warning.",
            stacklevel=1,
        )

    if is_clipping:
        y = np.clip(y, min_target, max_target)
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:722-752]()

### Modifications to the Training Process

When differential privacy is enabled, several modifications are made to the training process:

1. Random feature order and random splits are enforced
2. Specific boosting flags are set: `Native.TermBoostFlags_GradientSums | Native.TermBoostFlags_RandomSplits`
3. Inner bags are disabled (`inner_bags = 0`)
4. Early stopping is disabled
5. Interactions are treated differently (multiclass interactions are not supported)

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:938-955]()
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:221-253]()

## Usage Example

Using DP-EBMs is similar to using standard EBMs, with the addition of privacy parameters:

```python
from interpret.privacy import DPExplainableBoostingClassifier, DPExplainableBoostingRegressor

# For classification
dp_ebm = DPExplainableBoostingClassifier(
    epsilon=1.0,           # Privacy budget
    delta=1e-5,            # Privacy failure probability
    composition="gdp",     # GDP composition (default)
    bin_budget_frac=0.15,  # Fraction of budget for binning
)

# For regression
dp_ebm_reg = DPExplainableBoostingRegressor(
    epsilon=1.0,
    delta=1e-5,
    privacy_target_min=0.0,  # Required for regression
    privacy_target_max=100.0  # Required for regression
)

# Fit and use like a standard EBM
dp_ebm.fit(X_train, y_train)
predictions = dp_ebm.predict(X_test)
explanations = dp_ebm.explain_global()
```

Sources:
- [README.md:110-116]()

## Limitations and Considerations

When using DP-EBMs, be aware of the following limitations:

1. **Multiclass Classification**: Multiclass classification with more than two classes is not supported for DP-EBMs.
   ```python
   elif n_classes >= Native.Task_MulticlassPlus:  # pragma: no cover
       msg = "Multiclass not supported for Differentially Private EBMs."
       raise ValueError(msg)
   ```

2. **Random State**: For production use, you should not set a fixed random state as it would create deterministic noise:
   ```python
   if self.random_state is not None:
       warn(
           f"Privacy violation: using a fixed random_state of {self.random_state} "
           "will cause deterministic noise additions. This capability is only "
           "for debugging/testing. Set random_state to None to remove this warning.",
           stacklevel=1,
       )
   ```

3. **Performance Impact**: The addition of noise can decrease model accuracy, especially with small epsilon values.

4. **Regression Bounds**: For regression problems, you must specify target bounds or the library will use empirical bounds with a warning.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:752-754]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:713-720]()
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:726-748]()

## Internal Implementation Details

The key components in the codebase implementing differential privacy include:

1. **Native Code Flags**: 
   ```python
   # Native flags for differential privacy
   LinkFlags_DifferentialPrivacy = 0x00000001
   CreateBoosterFlags_DifferentialPrivacy = 0x00000001
   ```

2. **Privacy Calculation Utilities**:
   - `validate_eps_delta`: Validates epsilon and delta parameters
   - `calc_classic_noise_multi`: Calculates noise for classic composition
   - `calc_gdp_noise_multi`: Calculates noise for Gaussian DP composition

3. **DP-Specific Code Paths**:
   - `is_private`: Function to check if an estimator is a differentially private EBM
   - Noise addition in the boosting process
   - Privacy budget splitting and accounting

Sources:
- [python/interpret-core/interpret/utils/_native.py:25-30]()
- [python/interpret-core/interpret/utils/_privacy.py]() (referenced in imports)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:224-241]()
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py:221-253]()

## Further Reading

For more information about the theoretical foundations and empirical evaluation of DP-EBMs, refer to the paper:

"Accuracy, Interpretability, and Differential Privacy via Explainable Boosting" (Nori et al., 2021)

Sources:
- [README.md:350-366]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)
- [python/interpret-core/interpret/develop.py](python/interpret-core/interpret/develop.py)
- [python/interpret-core/interpret/glassbox/_ebm/_boost.py](python/interpret-core/interpret/glassbox/_ebm/_boost.py)
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_measure_interactions.py](python/interpret-core/interpret/utils/_measure_interactions.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret/utils/_rank_interactions.py](python/interpret-core/interpret/utils/_rank_interactions.py)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py](python/interpret-core/tests/glassbox/ebm/test_ebm.py)
- [shared/libebm/inc/libebm.h](shared/libebm/inc/libebm.h)
- [shared/libebm/tests/libebm_test.cpp](shared/libebm/tests/libebm_test.cpp)
- [shared/libebm/tests/libebm_test.hpp](shared/libebm/tests/libebm_test.hpp)

</details>



This document provides an overview of the Python interface for the InterpretML library, explaining how users interact with the interpretable machine learning models through Python. For information about the core C++ implementation, see [Core C++ Implementation (libebm)](#2.1).

## Purpose and Structure

The Python interface of InterpretML serves as a bridge between users and the native C++ implementation, providing a scikit-learn compatible API for training, evaluating, and interpreting machine learning models. It focuses on explainability, allowing users to understand model predictions through global and local explanations.

```mermaid
flowchart TD
    subgraph "Python Interface Architecture"
        direction TB
        
        user["Python User"]
        
        subgraph "Interface Layers"
            pyAPI["Python API\n(interpret package)"]
            nativeBinding["Native Interface\n(interpret.utils._native)"]
            cppImpl["C++ Implementation\n(libebm)"]
        end
        
        subgraph "Core Components"
            explainerTypes["Explainer Types"]
            explainableModels["Explainable Models"]
            visualizations["Visualization System"]
        end
        
        user --> pyAPI
        pyAPI --> nativeBinding
        nativeBinding --> cppImpl
        
        pyAPI --> explainerTypes
        explainerTypes --> explainableModels
        explainableModels --> visualizations
    end
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)

## Package Structure

The Python interface is organized around the following key modules:

| Module | Description |
|--------|-------------|
| `interpret.glassbox` | Inherently interpretable models (EBM, Decision Tree, Linear) |
| `interpret.blackbox` | Model-agnostic explainers (SHAP, LIME, PDP) |
| `interpret.greybox` | Model-specific explainers (TreeInterpreter) |
| `interpret.utils` | Utility functions for preprocessing, interactions, etc. |
| `interpret.visual` | Visualization utilities for explanations |
| `interpret.api` | Base classes for the API |
| `interpret.privacy` | Privacy-preserving interpretable models |

Sources:
- [python/interpret-core/interpret-core.pyproj:26-157](python/interpret-core/interpret-core.pyproj:26-157)

## Explainer Types

The Python interface provides three main types of explainers:

```mermaid
flowchart LR
    subgraph "InterpretML Explainer Types"
        direction TB
        
        subgraph "Glassbox Models"
            ebm["ExplainableBoostingMachine\n(Classifier/Regressor)"]
            linear["Linear/Logistic Models"]
            tree["Decision Tree"]
            rules["Decision Rule List"]
        end
        
        subgraph "Blackbox Explainers"
            shap["SHAP"]
            lime["LIME"]
            pdp["Partial Dependence"]
            morris["Morris Sensitivity"]
        end
        
        subgraph "Greybox Explainers"
            treeInt["TreeInterpreter"]
            shapTree["SHAP Tree"]
        end
        
        user["User"] --> glassbox["Glassbox\n(Inherently Interpretable)"]
        user --> blackbox["Blackbox\n(Model-Agnostic)"]
        user --> greybox["Greybox\n(Model-Specific)"]
        
        glassbox --> ebm
        glassbox --> linear
        glassbox --> tree
        glassbox --> rules
        
        blackbox --> shap
        blackbox --> lime
        blackbox --> pdp
        blackbox --> morris
        
        greybox --> treeInt
        greybox --> shapTree
    end
```

Sources:
- [python/interpret-core/interpret-core.pyproj:34-73](python/interpret-core/interpret-core.pyproj:34-73)

## Core Classes and Interfaces

### Native Interface

The `Native` class serves as the bridge between Python and the C++ implementation:

```mermaid
flowchart TD
    subgraph "Native Interface"
        direction TB
        
        native["Native Singleton"]
        
        subgraph "Core Functions"
            rng["Random Number Generation"]
            binning["Data Binning"]
            booster["Boosting Operations"]
            interaction["Interaction Detection"]
            math["Mathematical Operations"]
        end
        
        native --> rng
        native --> binning
        native --> booster
        native --> interaction
        native --> math
    end
```

The `Native` class provides methods for:
- Handling C++ memory and data structures
- Creating and managing boosters and interaction detectors
- Data binning and preprocessing operations
- Mathematical operations (safe summation, mean, etc.)
- Random number generation

Sources:
- [python/interpret-core/interpret/utils/_native.py:20-763](python/interpret-core/interpret/utils/_native.py:20-763)
- [shared/libebm/inc/libebm.h:307-758](shared/libebm/inc/libebm.h:307-758)

### Explainable Boosting Machine (EBM)

The EBM models are the flagship interpretable models in InterpretML:

```mermaid
flowchart TD
    subgraph "EBM Class Hierarchy"
        direction TB
        
        baseEstimator["BaseEstimator (sklearn)"]
        explainerMixin["ExplainerMixin"]
        
        ebmModel["EBMModel"]
        ebmClassifier["ExplainableBoostingClassifier"]
        ebmRegressor["ExplainableBoostingRegressor"]
        dpEbmClassifier["DPExplainableBoostingClassifier"]
        dpEbmRegressor["DPExplainableBoostingRegressor"]
        
        baseEstimator --> ebmModel
        explainerMixin --> ebmModel
        
        ebmModel --> ebmClassifier
        ebmModel --> ebmRegressor
        ebmClassifier --> dpEbmClassifier
        ebmRegressor --> dpEbmRegressor
    end
```

Key EBM classes:
- `EBMModel`: Base class for all EBM models
- `ExplainableBoostingClassifier`: For classification tasks
- `ExplainableBoostingRegressor`: For regression tasks
- `DPExplainableBoostingClassifier`: For privacy-preserving classification
- `DPExplainableBoostingRegressor`: For privacy-preserving regression

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-6000](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-6000)

### Explanation Classes

The explanation classes handle the representation and visualization of model explanations:

- `EBMExplanation`: For visualizing EBM-specific explanations
- `FeatureValueExplanation`: Base class for feature-based explanations

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:77-222)

## Usage Workflow

The typical workflow for using the Python interface involves the following steps:

```mermaid
flowchart LR
    subgraph "EBM Workflow"
        direction LR
        
        data["Input Data"]
        preprocess["Data Preprocessing"]
        binning["Feature Binning"]
        training["Model Training"]
        fit["Fit EBM Model"]
        explain["Generate Explanations"]
        visualize["Visualize Results"]
        
        data --> preprocess
        preprocess --> binning
        binning --> training
        training --> fit
        fit --> explain
        explain --> visualize
    end
```

### Example Usage

```python
from interpret.glassbox import ExplainableBoostingClassifier
from interpret import show
import numpy as np
from sklearn.model_selection import train_test_split

# Create sample data
X = np.random.rand(1000, 5)
y = (X[:, 0] > 0.5).astype(int)

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# Train EBM model
ebm = ExplainableBoostingClassifier(
    # Basic parameters
    feature_names=['Feature1', 'Feature2', 'Feature3', 'Feature4', 'Feature5'],
    feature_types=['continuous', 'continuous', 'continuous', 'continuous', 'continuous'],
    
    # Training parameters
    max_rounds=100,
    learning_rate=0.01,
    
    # Structure parameters
    max_bins=256,
    max_leaves=3,
    
    # Bagging parameters
    outer_bags=5,
    inner_bags=0,
    validation_size=0.15
)

ebm.fit(X_train, y_train)

# Generate explanations
global_explanation = ebm.explain_global()
local_explanation = ebm.explain_local(X_test[:5], y_test[:5])

# Visualize explanations
show(global_explanation)
show(local_explanation)
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:433-6000](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:433-6000)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:55-840](python/interpret-core/tests/glassbox/ebm/test_ebm.py:55-840)

## Key Methods and Functions

### EBM Model Methods

| Method | Description |
|--------|-------------|
| `fit(X, y, sample_weight=None)` | Trains the EBM model |
| `predict(X)` | Makes predictions for classification/regression |
| `predict_proba(X)` | Generates probability scores for classification |
| `decision_function(X)` | Computes raw model scores |
| `explain_global()` | Creates global explanations of the model |
| `explain_local(X, y=None)` | Creates local explanations for specific samples |
| `eval_terms(X)` | Evaluates individual term contributions for each sample |

### Feature Interaction Detection

The Python interface provides utilities for detecting and ranking feature interactions:

```python
from interpret.utils import measure_interactions

# Measure all pairwise interactions
interactions = measure_interactions(X, y)

# Get the top 5 interactions
top_interactions = measure_interactions(X, y, interactions=5)

# Measure specific interactions
specific_interactions = measure_interactions(X, y, interactions=[(0, 1), (2, 3)])
```

Sources:
- [python/interpret-core/interpret/utils/_measure_interactions.py:33-297](python/interpret-core/interpret/utils/_measure_interactions.py:33-297)
- [python/interpret-core/interpret/utils/_rank_interactions.py:18-80](python/interpret-core/interpret/utils/_rank_interactions.py:18-80)

## Advanced Features

### Customizing Model Parameters

EBM models offer extensive customization options:

| Parameter | Description |
|-----------|-------------|
| `max_bins` | Maximum number of bins for continuous features |
| `max_interaction_bins` | Maximum number of bins for interaction terms |
| `interactions` | Number or list of feature interactions to include |
| `outer_bags` | Number of bagged models for ensembling |
| `inner_bags` | Number of inner bags for stability |
| `learning_rate` | Step size for boosting updates |
| `validation_size` | Fraction of data used for validation |
| `min_samples_leaf` | Minimum samples required for a leaf node |
| `max_leaves` | Maximum leaf nodes in boosting trees |
| `monotone_constraints` | Enforce monotonicity in feature effects |

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:330-436)

### Differential Privacy

InterpretML supports privacy-preserving models through differential privacy:

```python
from interpret.privacy import DPExplainableBoostingClassifier

dp_ebm = DPExplainableBoostingClassifier(
    epsilon=1.0,  # Privacy budget
    delta=1e-5,   # Relaxation parameter
    # Other standard EBM parameters
)
dp_ebm.fit(X_train, y_train)
```

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241](python/interpret-core/interpret/glassbox/_ebm/_ebm.py:225-241)
- [python/interpret-core/tests/glassbox/ebm/test_ebm.py:748-778](python/interpret-core/tests/glassbox/ebm/test_ebm.py:748-778)

### Development Utilities

The `develop` module provides utilities for debugging and development:

```python
import interpret.develop as dev

# Print debug information
dev.print_debug_info()

# Set development options
dev.set_option("purify_boosting", True)

# Get current option value
value = dev.get_option("acceleration")
```

Sources:
- [python/interpret-core/interpret/develop.py:10-241](python/interpret-core/interpret/develop.py:10-241)

## Summary

The Python interface of InterpretML provides a comprehensive set of tools for interpretable machine learning, with the Explainable Boosting Machine (EBM) at its core. It offers a scikit-learn compatible API, extensive customization options, and powerful visualization capabilities, all designed to make model interpretability accessible to data scientists and practitioners.

The interface bridges the gap between the high-performance C++ implementation and the user-friendly Python ecosystem, enabling users to build accurate yet interpretable models with minimal effort.

Sources:
- [python/interpret-core/interpret/glassbox/_ebm/_ebm.py](python/interpret-core/interpret/glassbox/_ebm/_ebm.py)
- [python/interpret-core/interpret/utils/_native.py](python/interpret-core/interpret/utils/_native.py)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)

---

# Page: Explainer Types

# Explainer Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [python/interpret-core/interpret-core.pyproj](python/interpret-core/interpret-core.pyproj)
- [scripts/release_process.txt](scripts/release_process.txt)

</details>



This page documents the different categories of model explanation techniques available in InterpretML and their implementation in the codebase. InterpretML organizes its explanation methods into three distinct categories, each designed for different scenarios and model types.

Sources: [README.md:52-64]()

## Overview of Explainer Categories

InterpretML provides three primary categories of explainers, each serving different purposes in the model interpretability ecosystem:

```mermaid
flowchart TD
    subgraph "InterpretML Explainer Types"
        direction TB
        
        subgraph "Glassbox Models"
            direction LR
            glassbox["Glassbox Models"]
            ebm["ExplainableBoostingClassifier/Regressor"]
            aplr["APLR"]
            dt["DecisionTreeClassifier/Regressor"]
            drl["RuleListClassifier"]
            lr["LinearClassifier/Regressor"]
            
            glassbox --> ebm
            glassbox --> aplr
            glassbox --> dt
            glassbox --> drl
            glassbox --> lr
        end
        
        subgraph "Blackbox Explainers"
            direction LR
            blackbox["Blackbox Explainers"]
            shap["ShapKernel"]
            lime["LimeTabular"]
            morris["MorrisSensitivity"]
            pdp["PartialDependence"]
            
            blackbox --> shap
            blackbox --> lime
            blackbox --> morris
            blackbox --> pdp
        end
        
        subgraph "Greybox Explainers"
            direction LR
            greybox["Greybox Explainers"]
            treeint["TreeInterpreter"]
            shaptree["ShapTree"]
            
            greybox --> treeint
            greybox --> shaptree
        end
    end
```

Sources: [README.md:52-64](), [python/interpret-core/interpret-core.pyproj:37-73]()

## Glassbox Models

Glassbox models are inherently interpretable machine learning algorithms where the internal working mechanisms are transparent by design. These models provide interpretability without sacrificing predictive power.

### Implemented Glassbox Models

| Model | Description | File Location | Global/Local |
|-------|-------------|---------------|--------------|
| Explainable Boosting Machine (EBM) | GA2M model enhanced with boosting techniques | [interpret/glassbox/_ebm/]() | Both |
| APLR | Approximate Piecewise Linear Regression | [interpret/glassbox/_aplr.py]() | Both |
| Decision Tree | Classic decision tree implementation | [interpret/glassbox/_decisiontree.py]() | Global |
| Decision Rule List | Rule-based classifier | [interpret/glassbox/_skoperules.py]() | Global |
| Linear/Logistic Regression | Classical linear models with interpretable coefficients | [interpret/glassbox/_linear.py]() | Both |

Glassbox models are directly importable from the glassbox module:

```python
from interpret.glassbox import ExplainableBoostingClassifier, ExplainableBoostingRegressor, 
                               APLRClassifier, APLRRegressor,
                               DecisionTreeClassifier, DecisionTreeRegressor,
                               RuleListClassifier,
                               LinearClassifier, LinearRegressor
```

Sources: [README.md:55-59](), [python/interpret-core/interpret-core.pyproj:55-70]()

## Blackbox Explainers

Blackbox explainers are post-hoc interpretation techniques that can explain any machine learning model regardless of its internal structure. These explainers treat the model as a "black box" and analyze the relationships between inputs and outputs.

### Implemented Blackbox Explainers

| Explainer | Description | File Location | Global/Local |
|-----------|-------------|---------------|--------------|
| SHAP Kernel Explainer | Feature importance based on Shapley values | [interpret/blackbox/_shap.py]() | Local |
| LIME | Local surrogate models for individual predictions | [interpret/blackbox/_lime.py]() | Local |
| Morris Sensitivity | Global sensitivity analysis | [interpret/blackbox/_sensitivity.py]() | Global |
| Partial Dependence | Shows relationship between target and features | [interpret/blackbox/_partialdependence.py]() | Global |

Blackbox explainers are imported from the blackbox module:

```python
from interpret.blackbox import ShapKernel, LimeTabular, MorrisSensitivity, PartialDependence
```

Sources: [README.md:60-63](), [python/interpret-core/interpret-core.pyproj:37-41]()

## Greybox Explainers

Greybox explainers are designed for specific types of models where some internal structure is known. These explainers leverage knowledge of the model architecture to provide more accurate and efficient explanations.

### Implemented Greybox Explainers

| Explainer | Description | File Location | Global/Local |
|-----------|-------------|---------------|--------------|
| Tree Interpreter | Explains predictions for tree-based models | [interpret/greybox/_treeinterpreter.py]() | Local |
| SHAP Tree | SHAP implementation optimized for tree models | [interpret/greybox/_shaptree.py]() | Local |

Greybox explainers are imported from the greybox module:

```python
from interpret.greybox import TreeInterpreter, ShapTree
```

Sources: [python/interpret-core/interpret-core.pyproj:71-73]()

## Code Structure for Explainers

The InterpretML codebase organizes explainers into separate modules based on their category:

```mermaid
flowchart TB
    subgraph "Explainer Code Organization"
        direction TB
        
        subgraph "Python API"
            direction LR
            interpret["interpret/__init__.py"]
            glassboxModule["interpret/glassbox/__init__.py"]
            blackboxModule["interpret/blackbox/__init__.py"]
            greyboxModule["interpret/greybox/__init__.py"]
            
            interpret --> glassboxModule
            interpret --> blackboxModule
            interpret --> greyboxModule
        end
        
        subgraph "Implementation Files"
            direction TB
            
            subgraph "Glassbox Implementation"
                ebmImpl["_ebm/ (directory)"]
                aplrImpl["_aplr.py"]
                dtImpl["_decisiontree.py"]
                skopImpl["_skoperules.py"]
                linearImpl["_linear.py"]
            end
            
            subgraph "Blackbox Implementation"
                shapImpl["_shap.py"]
                limeImpl["_lime.py"]
                morrisImpl["_sensitivity.py"]
                pdpImpl["_partialdependence.py"]
            end
            
            subgraph "Greybox Implementation"
                treeintImpl["_treeinterpreter.py"]
                shaptreeImpl["_shaptree.py"]
            end
        end
        
        glassboxModule --> ebmImpl
        glassboxModule --> aplrImpl
        glassboxModule --> dtImpl
        glassboxModule --> skopImpl
        glassboxModule --> linearImpl
        
        blackboxModule --> shapImpl
        blackboxModule --> limeImpl
        blackboxModule --> morrisImpl
        blackboxModule --> pdpImpl
        
        greyboxModule --> treeintImpl
        greyboxModule --> shaptreeImpl
    end
```

Sources: [python/interpret-core/interpret-core.pyproj:34-73]()

## Global vs. Local Explanations

The explainers in InterpretML provide two main types of explanations:

```mermaid
flowchart LR
    subgraph "Explanation Types"
        direction LR
        
        global["Global Explanations\n(Overall Model Behavior)"]
        local["Local Explanations\n(Individual Predictions)"]
    end
    
    subgraph "Explanation Methods"
        ebm["EBM.explain_global()\nEBM.explain_local()"]
        shap["ShapKernel.explain_local()"]
        pdp["PartialDependence.explain_global()"]
        lime["LimeTabular.explain_local()"]
    end
    
    ebm --> global
    ebm --> local
    shap --> local
    pdp --> global
    lime --> local
```

### Global Explanations
Global explanations help understand the overall behavior of a model across the entire dataset. They reveal which features are most important for the model and how these features generally impact predictions.

#### Methods that provide global explanations:
- All glassbox models (using `explain_global()`)
- Morris Sensitivity Analysis
- Partial Dependence

### Local Explanations
Local explanations focus on explaining individual predictions. They show how each feature contributed to a specific prediction for a single instance.

#### Methods that provide local explanations:
- EBM, APLR, and Linear models (using `explain_local()`)
- SHAP Kernel Explainer
- LIME
- Tree Interpreter
- SHAP Tree

Sources: [README.md:79-95]()

## When to Use Each Explainer Type

The choice of explainer depends on your specific scenario:

```mermaid
flowchart TD
    start["Choose Explainer Type"]
    q1{"Is interpretability\na key requirement?"}
    q2{"Are you working with\na tree-based model?"}
    q3{"Do you need\nmodel-specific insights?"}
    
    glassbox["Use Glassbox Model:\nEBM, Linear, Decision Tree, etc."]
    greybox["Use Greybox Explainer:\nTreeInterpreter, ShapTree"]
    blackbox["Use Blackbox Explainer:\nSHAP, LIME, etc."]
    
    start --> q1
    q1 -->|"Yes"| glassbox
    q1 -->|"No"| q2
    q2 -->|"Yes"| q3
    q2 -->|"No"| blackbox
    q3 -->|"Yes"| greybox
    q3 -->|"No"| blackbox
```

### Guidelines for Choosing an Explainer

1. **Use Glassbox Models when**:
   - Interpretability is a primary requirement
   - You need both accuracy and explainability
   - You're building a new model from scratch

2. **Use Blackbox Explainers when**:
   - You have an existing model that needs explanation
   - You need to explain any arbitrary model
   - The internal structure of the model is unknown or complex

3. **Use Greybox Explainers when**:
   - You're working with tree-based models (Random Forests, Gradient Boosted Trees)
   - You need more efficient explanations than generic blackbox methods
   - You want to leverage the model's internal structure for better explanations

Sources: [README.md:16-24](), [README.md:52-64]()

## Common Usage Patterns

### Using a Glassbox Model
```python
# Train a model
from interpret.glassbox import ExplainableBoostingClassifier
ebm = ExplainableBoostingClassifier()
ebm.fit(X_train, y_train)

# Get and visualize global explanation
from interpret import show
global_explanation = ebm.explain_global()
show(global_explanation)

# Get and visualize local explanations
local_explanation = ebm.explain_local(X_test, y_test)
show(local_explanation)
```

### Using a Blackbox Explainer
```python
# Train any model (example with sklearn)
from sklearn.ensemble import RandomForestClassifier
rf = RandomForestClassifier()
rf.fit(X_train, y_train)

# Create explainer
from interpret.blackbox import ShapKernel
explainer = ShapKernel(rf.predict_proba, X_train)

# Get and visualize local explanations
local_explanation = explainer.explain_local(X_test, y_test)
show(local_explanation)
```

### Using a Greybox Explainer
```python
# Train a tree-based model
from sklearn.ensemble import RandomForestClassifier
rf = RandomForestClassifier()
rf.fit(X_train, y_train)

# Create explainer
from interpret.greybox import TreeInterpreter
explainer = TreeInterpreter(rf, X_train, y_train)

# Get and visualize local explanations
local_explanation = explainer.explain_local(X_test, y_test)
show(local_explanation)
```

Sources: [README.md:65-103]()

## Integration with the Visualization System

All explainers in InterpretML are designed to work with the built-in visualization system. The common interface across explainer types allows for consistent visualization across different explanation methods.

```mermaid
flowchart LR
    subgraph "Explainers"
        glassbox["Glassbox Models"]
        blackbox["Blackbox Explainers"]
        greybox["Greybox Explainers"]
    end
    
    subgraph "Explanation Objects"
        globalExp["GlobalExplanation"]
        localExp["LocalExplanation"]
    end
    
    subgraph "Visualization"
        showFunc["show()"]
        viz["Interactive Visualizations"]
    end
    
    glassbox --> globalExp
    glassbox --> localExp
    blackbox --> localExp
    blackbox --> globalExp
    greybox --> localExp
    
    globalExp --> showFunc
    localExp --> showFunc
    
    showFunc --> viz
```

The common usage pattern is:
1. Create an explainer
2. Generate explanations using `explain_global()` or `explain_local()`
3. Visualize the explanations using the `show()` function

Sources: [README.md:79-103](), [python/interpret-core/interpret-core.pyproj:100-104]()

## Summary

InterpretML provides a comprehensive suite of explanation tools categorized into three types:

1. **Glassbox Models**: Inherently interpretable models like EBM, Decision Trees, and Linear Models
2. **Blackbox Explainers**: Model-agnostic explainers like SHAP, LIME, and PDP
3. **Greybox Explainers**: Model-specific explainers optimized for certain model types

Each category serves different use cases and can provide either global explanations (about overall model behavior) or local explanations (about individual predictions). Understanding these categories helps in selecting the appropriate explanation technique for your specific machine learning task.

Sources: [README.md:16-24](), [README.md:52-64]()

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [python/interpret-core/.flake8](python/interpret-core/.flake8)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/interpret/api/templates.py](python/interpret-core/interpret/api/templates.py)
- [python/interpret-core/interpret/provider/__init__.py](python/interpret-core/interpret/provider/__init__.py)
- [python/interpret-core/interpret/utils/_unify_predict.py](python/interpret-core/interpret/utils/_unify_predict.py)
- [python/interpret-core/interpret/visual/plot.py](python/interpret-core/interpret/visual/plot.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [shared/vis/package.json](shared/vis/package.json)

</details>



The Visualization System in InterpretML provides mechanisms for rendering interactive visualizations of model explanations. This document describes how visualizations are generated, managed, and displayed across different environments for the various explainer types covered in [Explainer Types](#4.1). The system supports both static and interactive visualizations in environments such as Jupyter notebooks, Streamlit applications, and standalone Dash applications.

## Architecture Overview

The visualization system sits between explanation objects and the end user, transforming model explanations into interactive visual elements.

```mermaid
flowchart TD
    subgraph "Visualization System Architecture"
        direction TB
        
        subgraph "Core Components"
            explain["Explanation Objects"]
            plotUtil["Plotting Utilities"]
            visProvider["Visualization Providers"]
            jsRenderer["JavaScript Renderer"]
        end
        
        subgraph "Input"
            ebm["EBM Explanations"]
            lime["LIME Explanations"]
            shap["SHAP Explanations"]
            other["Other Explanations"]
        end
        
        subgraph "Output Environments"
            jupyter["Jupyter/Colab"]
            vsCode["VS Code"]
            dash["Dash Dashboard"]
            streamlit["Streamlit"]
            static["Static HTML"]
        end
        
        ebm --> explain
        lime --> explain
        shap --> explain
        other --> explain
        
        explain --> plotUtil
        plotUtil --> visProvider
        visProvider --> jsRenderer
        
        jsRenderer --> jupyter
        jsRenderer --> vsCode
        jsRenderer --> dash
        jsRenderer --> streamlit
        jsRenderer --> static
    end
```

Sources: [python/interpret-core/interpret/visual/plot.py:1-876](), [python/interpret-core/interpret/provider/__init__.py:1-12]()

## Visualization Flow

The sequence below shows how a model explanation is transformed into an interactive visualization:

```mermaid
sequenceDiagram
    participant User
    participant Explainer as "ExplainableModel"
    participant Explanation as "ExplanationObject"
    participant Plot as "plot.py Functions"
    participant Provider as "VisualizeProvider"
    participant Renderer as "JavaScript Renderer"
    
    User->>Explainer: explain_global() or explain_local()
    Explainer->>Explanation: create explanation
    User->>Explanation: show()
    Explanation->>Plot: visualize(data)
    Plot->>Provider: render(plotly_figure)
    Provider->>Renderer: display(html_content)
    Renderer-->>User: interactive visualization
```

Sources: [python/interpret-core/interpret/api/templates.py:1-169]()

## Key Components

### Plotting Utilities

The `plot.py` module provides functions to generate various visualization types based on explanation data:

| Function | Purpose | Used For |
|----------|---------|----------|
| `plot_horizontal_bar` | Creates horizontal bar charts | Feature importance |
| `plot_continuous_bar` | Creates continuous bar charts | Feature effects |
| `plot_bar` | Creates bar charts | Categorical features |
| `plot_line` | Creates line charts | Continuous features |
| `plot_pairwise_heatmap` | Creates heatmaps | Interaction effects |
| `plot_performance_curve` | Creates performance curves | Model evaluation |
| `plot_density` | Creates density plots | Feature distributions |

Each function transforms explanation data into a Plotly figure object that can be rendered interactively.

Sources: [python/interpret-core/interpret/visual/plot.py:19-430](), [python/interpret-core/interpret/visual/plot.py:427-491]()

### Visualization Providers

The system uses different providers to handle rendering based on the execution environment:

```mermaid
classDiagram
    class "VisualizeProvider" {
        +render(explanation)
        +get_visualizations()
    }
    
    class "DashProvider" {
        +render(explanation)
        -_initialize_dash()
    }
    
    class "InlineProvider" {
        +render(explanation)
        -_js_url: String
    }
    
    class "PreserveProvider" {
        +render(explanation)
        -_filepath: String
    }
    
    class "AutoVisualizeProvider" {
        +render(explanation)
        -_detect_environment()
    }
    
    "VisualizeProvider" <|-- "DashProvider"
    "VisualizeProvider" <|-- "InlineProvider" 
    "VisualizeProvider" <|-- "PreserveProvider"
    "VisualizeProvider" <|-- "AutoVisualizeProvider"
```

The `AutoVisualizeProvider` detects the runtime environment and selects the appropriate visualization method:
- In notebooks: renders visualizations inline
- In Streamlit: uses Streamlit-compatible rendering
- In regular Python: launches a Dash server for interactive dashboards

Sources: [python/interpret-core/interpret/provider/__init__.py:1-12]()

### JavaScript Components

The JavaScript components are bundled into `interpret-inline.js`, which provides the interactive visualization capabilities:

```mermaid
flowchart LR
    subgraph "interpret-inline.js"
        entryPoint["Entry Point"]
        plotlyInt["Plotly Integration"]
        reactApp["React Application"]
        cytoViz["Cytoscape Visualizations"]
    end
    
    subgraph "Dependencies"
        plotlyJs["plotly.js"]
        react["React"]
        reactDom["ReactDOM"] 
        cytoscape["Cytoscape"]
    end
    
    entryPoint --> plotlyInt
    entryPoint --> reactApp
    entryPoint --> cytoViz
    
    plotlyInt --> plotlyJs
    reactApp --> react
    reactApp --> reactDom
    cytoViz --> cytoscape
```

The JavaScript bundle is built during package installation via the `build_vis_if_needed` function in the setup process.

Sources: [python/interpret-core/setup.py:82-110](), [shared/vis/package.json:1-52]()

## Visualization Types

The system supports different visualization types depending on the explanation data:

1. **Global Explanations**:
   - Feature importance bar charts
   - Feature effect plots for continuous features
   - Interaction heatmaps for feature interactions

2. **Local Explanations**:
   - Contribution bar charts showing how each feature impacts a specific prediction
   - Comparison views for understanding prediction differences

3. **Performance Visualizations**:
   - ROC curves
   - Precision-Recall curves
   - Calibration plots

Sources: [python/interpret-core/interpret/visual/plot.py:30-87](), [python/interpret-core/interpret/visual/plot.py:89-202](), [python/interpret-core/interpret/visual/plot.py:427-594]()

## Environment Support

The visualization system automatically adapts to different execution environments:

```mermaid
flowchart TD
    start["Visualization Request"]
    envCheck{"Environment\nCheck"}
    notebook["Notebook\nEnvironment?"]
    streamlit["Streamlit\nEnvironment?"]
    cloud["Cloud\nEnvironment?"]
    
    inlineRender["InlineProvider\n(In-cell rendering)"]
    streamlitRender["Streamlit-compatible\nrendering"]
    dashRender["DashProvider\n(Dashboard server)"]
    cloudRender["CDN-based\nrendering"]
    
    start --> envCheck
    envCheck --> notebook
    notebook -->|Yes| inlineRender
    notebook -->|No| streamlit
    streamlit -->|Yes| streamlitRender
    streamlit -->|No| cloud
    cloud -->|Yes| cloudRender
    cloud -->|No| dashRender
```

Special handling for cloud environments was introduced in v0.2.0 to fix rendering issues in platforms like Azure Notebooks and Google Colab.

Sources: [CHANGELOG.md:367-389](), [CHANGELOG.md:188-191]()

## Usage

### Basic Usage

To display visualizations of model explanations:

```python
from interpret import show

# Create and fit an explainer
explainer = SomeExplainer(...)
explanation = explainer.explain_global(X)

# Show the explanation
show(explanation)
```

### Customizing Visualization Behavior

To control how visualizations are displayed:

```python
from interpret import set_visualize_provider
from interpret.provider import InlineProvider, DashProvider, PreserveProvider

# For notebook environments
set_visualize_provider(InlineProvider())

# For standalone dashboard
set_visualize_provider(DashProvider(port=7001))

# To save visualizations to HTML files
set_visualize_provider(PreserveProvider("path/to/output"))
```

### Preserving Visualizations

To save visualizations for later viewing:

```python
from interpret import preserve

# Create an explanation
explanation = explainer.explain_global(X)

# Save the visualization to a file
preserve(explanation, "my_explanation.html")
```

Sources: [CHANGELOG.md:638-646]()

## Integration with Explainer Types

The visualization system supports all explainer types in InterpretML:

```mermaid
flowchart LR
    subgraph "Explainer Types"
        glassbox["Glassbox Models\n(EBM, Linear, etc.)"]
        blackbox["Blackbox Explainers\n(LIME, SHAP, etc.)"]
        greybox["Greybox Explainers\n(TreeInterpreter, etc.)"]
    end
    
    subgraph "VisualSystem"
        expObjects["Explanation Objects"]
        visRenderers["Visualization Renderers"]
    end
    
    glassbox --> expObjects
    blackbox --> expObjects
    greybox --> expObjects
    
    expObjects --> visRenderers
```

Each explainer type produces explanation objects with a consistent interface that includes a `visualize()` method, allowing the visualization system to render them appropriately.

Sources: [python/interpret-core/interpret/api/templates.py:64-168]()

## JavaScript Bundling and Delivery

The JavaScript components are bundled during the Python package build process:

```mermaid
flowchart TD
    setup["setup.py build"]
    buildVis["build_vis_if_needed()"]
    npmBuild["npm run build-prod"]
    copy["Copy JS to package"]
    include["Include in package_data"]
    
    setup --> buildVis
    buildVis --> npmBuild
    npmBuild --> copy
    copy --> include
```

For cloud environments, the system can use a CDN to deliver JavaScript assets, which improves performance and reliability:

```python
from interpret import set_visualize_provider
from interpret.provider import InlineProvider
from interpret.version import __version__

# Use a custom CDN
JS_URL = f"https://unpkg.com/@interpretml/interpret-inline@{__version__}/dist/interpret-inline.js"
set_visualize_provider(InlineProvider(js_url=JS_URL))
```

Sources: [python/interpret-core/setup.py:82-110](), [CHANGELOG.md:367-389]()

## Recent Enhancements

Recent improvements to the visualization system include:

- Support for Streamlit applications (v0.4.1)
- Improved cloud environment detection and rendering (v0.3.1)
- Visualization support for ARM-based platforms (v0.6.10)
- Multiclass EBM visualization improvements (v0.5.1)
- APRL (Automatic Piecewise Linear Regression) visualizations (v0.6.3)

Sources: [CHANGELOG.md:188-191](), [CHANGELOG.md:58-69](), [CHANGELOG.md:67-69]()

---

# Page: R Interface

# R Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [R/DESCRIPTION](R/DESCRIPTION)
- [R/R/binning.R](R/R/binning.R)
- [R/R/booster.R](R/R/booster.R)
- [R/R/ebm.R](R/R/ebm.R)
- [R/R/random_numbers.R](R/R/random_numbers.R)
- [R/R/sampling.R](R/R/sampling.R)
- [R/src/interpret_R.cpp](R/src/interpret_R.cpp)
- [README.md](README.md)
- [docs/interpret/hyperparameters.md](docs/interpret/hyperparameters.md)
- [scripts/release_process.txt](scripts/release_process.txt)

</details>



This page documents the R interface for InterpretML, which allows R users to train Explainable Boosting Machine (EBM) models, make predictions, and visualize results. This interface wraps the high-performance C++ implementation of the EBM algorithm and provides an R-native experience. For information about the Python counterpart, see [Python Interface](#4).

## Architecture Overview

The R interface consists of several R scripts that provide a user-friendly API for interacting with the underlying C++ implementation. The interface is bridged by C++ code that provides the bindings between R and the native EBM algorithm.

```mermaid
flowchart TB
    subgraph "R_Interface"
        RAPI["R API"]
        ebmR["ebm.R"]
        boosterR["booster.R"]
        binningR["binning.R"]
        randomR["random_numbers.R"]
        samplingR["sampling.R"]
    end
    
    subgraph "Native_Implementation"
        interpretRcpp["interpret_R.cpp"]
        libebm["libebm C++ Core"]
    end
    
    RAPI --> ebmR
    RAPI --> boosterR
    ebmR --> interpretRcpp
    boosterR --> interpretRcpp
    binningR --> interpretRcpp
    randomR --> interpretRcpp
    samplingR --> interpretRcpp
    interpretRcpp --> libebm
```

Sources: [R/R/ebm.R:1-197](), [R/R/booster.R:1-241](), [R/R/binning.R:1-38](), [R/R/random_numbers.R:1-42](), [R/R/sampling.R:1-18](), [R/src/interpret_R.cpp:1-843]()

The R interface comprises several key components:

1. **ebm.R**: Contains the main user-facing functions for training EBM models, making predictions, and visualization
2. **booster.R**: Implements the booster functionality, the core of the EBM algorithm
3. **binning.R**: Handles the discretization of continuous features, a critical preprocessing step
4. **random_numbers.R**: Provides utilities for random number generation
5. **sampling.R**: Implements functionality for splitting data into training and validation sets

## Data Flow

The following diagram illustrates how data flows through the R interface:

```mermaid
flowchart LR
    RData["R Data Matrix/Dataframe"]
    RModel["R EBM Model"]
    CDataset["C++ Dataset"]
    CBooster["C++ Booster"]
    CModel["C++ Model"]
    Predictions["Probability Predictions"]
    
    RData -->|"make_dataset()"| CDataset
    CDataset -->|"booster()"| CBooster
    CBooster -->|"generate_term_update()"| CModel
    CModel -->|"get_best_model()"| RModel
    RModel -->|"ebm_predict_proba()"| Predictions
```

Sources: [R/R/ebm.R:42-165](), [R/R/booster.R:135-241]()

1. R data is converted to a C++ dataset via internal functions
2. A booster is created to handle the gradient boosting process
3. The booster iteratively generates updates for the model
4. The best model version is retrieved and converted back to an R model
5. Predictions are made using the R model with `ebm_predict_proba()`

## R to C++ Function Mapping

The following diagram shows how R functions map to their C++ implementations:

```mermaid
flowchart TB
    subgraph "R_Functions"
        ebm_classify["ebm_classify()"]
        ebm_predict_proba["ebm_predict_proba()"]
        ebm_show["ebm_show()"]
        cut_quantile["cut_quantile()"]
        discretize["discretize()"]
        create_rng["create_rng()"]
        sample_without_replacement["sample_without_replacement()"]
    end
    
    subgraph "C++_Functions"
        CreateBooster_R["CreateBooster_R()"]
        GenerateTermUpdate_R["GenerateTermUpdate_R()"]
        ApplyTermUpdate_R["ApplyTermUpdate_R()"]
        GetBestTermScores_R["GetBestTermScores_R()"]
        CutQuantile_R["CutQuantile_R()"]
        Discretize_R["Discretize_R()"]
        CreateRNG_R["CreateRNG_R()"]
        SampleWithoutReplacement_R["SampleWithoutReplacement_R()"]
    end
    
    ebm_classify --> CreateBooster_R
    ebm_classify --> GenerateTermUpdate_R
    ebm_classify --> ApplyTermUpdate_R
    ebm_classify --> GetBestTermScores_R
    ebm_predict_proba --> Discretize_R
    cut_quantile --> CutQuantile_R
    discretize --> Discretize_R
    create_rng --> CreateRNG_R
    sample_without_replacement --> SampleWithoutReplacement_R
```

Sources: [R/R/ebm.R:42-134](), [R/R/ebm.R:141-165](), [R/R/ebm.R:167-197](), [R/R/binning.R:5-24](), [R/R/binning.R:26-38](), [R/R/random_numbers.R:32-42](), [R/R/sampling.R:5-18](), [R/src/interpret_R.cpp:249-265](), [R/src/interpret_R.cpp:648-773](), [R/src/interpret_R.cpp:777-846](), [R/src/interpret_R.cpp:103-117](), [R/src/interpret_R.cpp:267-317](), [R/src/interpret_R.cpp:319-362](), [R/src/interpret_R.cpp:591-646]()

## Data Structures

The R interface uses several key data structures that map to C++ counterparts:

```mermaid
flowchart TB
    subgraph "R_Data_Structures"
        ebm_term["ebm_term - Feature grouping"]
        ebm_model["ebm_model - Trained model"]
        booster["booster - Training engine"]
    end
    
    subgraph "C++_Data_Structures"
        BoosterHandle["BoosterHandle"]
        DataSetHandle["DataSetHandle"]
        RngHandle["RngHandle"]
    end
    
    ebm_term --> BoosterHandle
    ebm_model --> BoosterHandle
    booster --> BoosterHandle
    booster --> DataSetHandle
    booster --> RngHandle
```

Sources: [R/R/ebm.R:25-29](), [R/R/ebm.R:131-133](), [R/R/booster.R:157-164](), [R/src/interpret_R.cpp:227-247](), [R/src/interpret_R.cpp:216-225](), [R/src/interpret_R.cpp:205-214]()

## Key Components

### EBM Classification

The main function for training an EBM classification model is `ebm_classify()`:

```R
ebm_classify(
   X, 
   y, 
   max_bins = 255, 
   outer_bags = 16, 
   inner_bags = 0, 
   learning_rate = 0.01, 
   validation_size = 0.15, 
   early_stopping_rounds = 50, 
   early_stopping_tolerance = 1e-4, 
   max_rounds = 5000, 
   min_hessian = 1e-3, 
   max_leaves = 3, 
   random_state = 42
)
```

Sources: [R/R/ebm.R:42-134]()

This function takes a feature matrix `X`, a target vector `y`, and hyperparameters to train an EBM model. Key hyperparameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_bins | Maximum number of bins for discretizing features | 255 |
| outer_bags | Number of ensemble models to train | 16 |
| inner_bags | Number of data samples per outer bag | 0 |
| learning_rate | Learning rate for gradient boosting | 0.01 |
| validation_size | Proportion of data for validation | 0.15 |
| early_stopping_rounds | Rounds without improvement before stopping | 50 |
| max_leaves | Maximum leaves in the tree per feature | 3 |

### Boosting

The boosting process is managed by several functions in `booster.R`:

- `booster()`: Creates a booster object
- `cyclic_gradient_boost()`: Performs gradient boosting
- `generate_term_update()`: Generates updates for a term
- `apply_term_update()`: Applies updates to the model

Sources: [R/R/booster.R:135-241](), [R/R/booster.R:67-92](), [R/R/booster.R:94-101]()

### Feature Binning

The binning process is handled by functions in `binning.R`:

- `cut_quantile()`: Discretizes continuous features into bins
- `discretize()`: Maps values to bin indexes

Sources: [R/R/binning.R:5-24](), [R/R/binning.R:26-38]()

### Prediction and Visualization

Predictions are made using `ebm_predict_proba()`, which takes an EBM model and a feature matrix to produce probability predictions:

```R
ebm_predict_proba(model, X)
```

Sources: [R/R/ebm.R:141-165]()

Feature contribution visualization is handled by `ebm_show()`:

```R
ebm_show(model, feature_name)
```

Sources: [R/R/ebm.R:167-197]()

## Native Implementation

The R interface is bridged to the C++ implementation through `interpret_R.cpp`, which provides the following functionality:

1. Data type conversion between R and C++ (e.g., `ConvertDouble()`, `ConvertIndex()`)
2. Dataset creation and management (e.g., `CreateDataSet_R()`, `FillDataSetHeader_R()`)
3. Model training (e.g., `CreateBooster_R()`, `GenerateTermUpdate_R()`)
4. Prediction (e.g., `GetBestTermScores_R()`)

Memory management for C++ objects is handled through R's external pointer mechanism with appropriate finalizers to prevent memory leaks.

Sources: [R/src/interpret_R.cpp:45-77](), [R/src/interpret_R.cpp:450-508](), [R/src/interpret_R.cpp:648-840](), [R/src/interpret_R.cpp:103-117](), [R/src/interpret_R.cpp:205-247]()

## Building and Deployment

The R package is built and tested using standard R package infrastructure and continuous integration tools:

1. The C++ code is compiled into a shared library
2. The R package is built with appropriate dependencies
3. Tests are run to ensure correctness

The continuous integration process is defined in `.github/workflows/ci.yml` and includes building and testing the R package on various platforms.

Sources: [.github/workflows/ci.yml:154-175](), [scripts/release_process.txt:79-108]()

## Current Limitations

The R interface currently has some limitations compared to the Python interface:

1. It currently supports only binary classification (not regression or multiclass)
2. Interaction detection and fitting is not yet implemented
3. Differential privacy EBMs are not available in the R interface

These features may be added in future releases of the package.

Sources: [R/R/ebm.R:41-42](), [R/R/ebm.R:60](), [R/DESCRIPTION:1-19]()

## References

- [Python Interface](#4): Comprehensive Python API for InterpretML
- [Explainable Boosting Machine (EBM)](#3): Details on the core EBM algorithm
- [Package Structure](#2.3): Information about InterpretML package organization
- [Hyperparameters](docs/interpret/hyperparameters.md): Guidance on tuning EBM parameters

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/benchmarks/ebm-benchmark.ipynb](docs/benchmarks/ebm-benchmark.ipynb)
- [python/powerlift/powerlift/bench/benchmark.py](python/powerlift/powerlift/bench/benchmark.py)
- [python/powerlift/powerlift/bench/experiment.py](python/powerlift/powerlift/bench/experiment.py)
- [python/powerlift/powerlift/bench/store.py](python/powerlift/powerlift/bench/store.py)
- [python/powerlift/powerlift/db/__init__.py](python/powerlift/powerlift/db/__init__.py)
- [python/powerlift/powerlift/db/schema.py](python/powerlift/powerlift/db/schema.py)
- [python/powerlift/powerlift/executors/azure_ci.py](python/powerlift/powerlift/executors/azure_ci.py)
- [python/powerlift/powerlift/executors/base.py](python/powerlift/powerlift/executors/base.py)
- [python/powerlift/powerlift/executors/docker.py](python/powerlift/powerlift/executors/docker.py)
- [python/powerlift/powerlift/executors/localmachine.py](python/powerlift/powerlift/executors/localmachine.py)
- [python/powerlift/powerlift/measures/task_measures.py](python/powerlift/powerlift/measures/task_measures.py)
- [python/powerlift/powerlift/run/__main__.py](python/powerlift/powerlift/run/__main__.py)

</details>



## Purpose and Scope

The InterpretML Benchmarking System provides a comprehensive framework for evaluating and comparing the performance of machine learning models across datasets. This system focuses on empirical assessment, enabling quantitative comparison between different interpretable models (like EBM) and traditional ML algorithms (like XGBoost, LightGBM, Random Forests).

The benchmarking system handles dataset management, trial execution, result tracking, and performance analysis, with support for both local and distributed execution environments.

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()
- [docs/benchmarks/ebm-benchmark.ipynb:1-55]()

## Architecture Overview

### Benchmarking System Architecture

```mermaid
flowchart TD
    subgraph "Benchmarking System Components"
        direction TB
        
        benchmark["Benchmark\nMain orchestration class"]
        store["Store\nDatabase access layer"]
        experiment["Experiment\nDefines trial configuration"]
        task["Task\nDataset wrapper"]
        trial["Trial\nSingle model evaluation"]
        
        subgraph "Executors"
            direction TB
            localMachine["LocalMachine\nRuns locally"]
            docker["InsecureDocker\nRuns in Docker"]
            aci["AzureContainerInstance\nRuns in Azure"]
        end
        
        benchmark --> store
        benchmark --> experiment
        experiment --> task
        experiment --> trial
        benchmark --> localMachine
        benchmark --> docker
        benchmark --> aci
        trial --> store
    end
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()
- [python/powerlift/powerlift/bench/experiment.py:16-159]()
- [python/powerlift/powerlift/executors/base.py:1-84]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Benchmark Execution Flow"
        direction LR
        
        start["Benchmark Creation"] --> config["Configure Trial Generator"]
        config --> taskSelection["Task Selection"]
        taskSelection --> trialGeneration["Trial Generation"]
        trialGeneration --> execution["Parallel Execution"]
        execution --> results["Result Collection"]
        results --> analysis["Analysis and Visualization"]
        
        subgraph "Per-Trial Processing"
            direction TB
            trialStart["Trial Start"] --> dataPrep["Data Preparation"]
            dataPrep --> modelFit["Model Fitting"]
            modelFit --> evaluation["Evaluation"]
            evaluation --> metrics["Metrics Logging"]
        end
        
        trialGeneration -.-> trialStart
        metrics -.-> results
    end
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:48-159]()
- [docs/benchmarks/ebm-benchmark.ipynb:108-210]()
- [docs/benchmarks/ebm-benchmark.ipynb:219-574]()

## Core Components

### Benchmark Class

The `Benchmark` class serves as the primary orchestrator for designing and executing benchmarks. It connects all components and provides interfaces for running trials and collecting results.

```python
benchmark = Benchmark(store, name="experiment_name")
benchmark.run(trial_run_fn, trial_gen_fn, timeout=3600, n_replicates=5)
results = benchmark.results()
```

Key methods:
- `run()`: Executes the benchmark with specified trial functions
- `status()`: Retrieves the current status of all trials 
- `results()`: Collects all measurements from completed trials
- `wait_until_complete()`: Blocks until all trials finish

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:19-242]()

### Store

The `Store` class provides database access for persisting experiment configurations, trials, and results. It supports both SQLite and PostgreSQL backends.

```mermaid
flowchart TD
    subgraph "Store Database Operations"
        createExperiment["create_experiment()"]
        createTrials["create_trials()"]
        pickTrial["pick_trial()"]
        addMeasure["add_measure()"]
        getResults["get_results()"]
        
        createExperiment --> createTrials
        createTrials --> pickTrial
        pickTrial --> addMeasure
        addMeasure --> getResults
    end
```

Sources:
- [python/powerlift/powerlift/bench/store.py:105-898]()

### Task and Trial

- **Task**: Represents a machine learning problem and associated dataset, with metadata about features and target
- **Trial**: Represents a single evaluation of a specific model on a specific task

```python
# Task properties
task.name        # Dataset name
task.problem     # "binary", "multiclass", or "regression"
task.n_samples   # Number of instances
task.n_features  # Number of features
task.meta        # Additional metadata dictionary

# Trial methods
trial.log("metric_name", value)  # Log a measurement
```

Sources:
- [python/powerlift/powerlift/bench/experiment.py:40-159]()

## Execution Environments

The benchmarking system supports multiple execution environments through different executor implementations:

### Execution Options

| Executor | Description | Key Features |
|----------|-------------|--------------|
| `LocalMachine` | Runs trials on the local machine using multiprocessing | Simple setup, uses local CPU cores |
| `InsecureDocker` | Runs trials in Docker containers on the local machine | Isolation, reproducible environment |
| `AzureContainerInstance` | Runs trials in Azure Container Instances | Scalable, cloud-based execution |

```mermaid
flowchart TD
    subgraph "Executor Hierarchy"
        direction TB
        
        executor["Executor\nBase abstract class"]
        localMachine["LocalMachine\nLocal execution"]
        docker["InsecureDocker\nLocal Docker-based"]
        aci["AzureContainerInstance\nCloud execution"]
        
        executor --> localMachine
        executor --> docker
        executor --> aci
        
        subgraph "Key Methods"
            direction LR
            submit["submit()\nStart execution"]
            join["join()\nWait for completion"]
            cancel["cancel()\nStop execution"]
        end
    end
```

Sources:
- [python/powerlift/powerlift/executors/base.py:11-51]()
- [python/powerlift/powerlift/executors/localmachine.py:14-115]()
- [python/powerlift/powerlift/executors/docker.py:37-101]()
- [python/powerlift/powerlift/executors/azure_ci.py:15-147]()

## Database Schema

The benchmarking system uses a relational database schema to store experiments, tasks, trials, and measurements.

```mermaid
erDiagram
    Experiment ||--o{ Wheel : contains
    Experiment ||--o{ Trial : has
    Trial }o--|| Task : runs_on
    Trial ||--o{ MeasureOutcome : produces
    
    Experiment {
        int id
        string name
        string description
        text script
        text trial_fn
    }
    
    Wheel {
        int experiment_id
        string name
        binary embedded
    }
    
    Task {
        int id
        string name
        string problem
        string origin
        int n_samples
        int n_features
        int n_classes
        binary x
        binary y
    }
    
    Trial {
        int id
        int experiment_id
        int task_id
        string method
        int replicate_num
        text meta
        datetime start_time
        datetime end_time
    }
    
    MeasureOutcome {
        int id
        int trial_id
        string name
        int type
        int seq_num
        text val
    }
```

Sources:
- [python/powerlift/powerlift/db/schema.py:31-168]()

## Usage Example

### Creating and Running a Benchmark

Below is a typical workflow for creating and running a benchmark:

```python
# 1. Create a store (database connection)
store = Store("sqlite:///benchmark.db")

# 2. Define trial generator function
def trial_gen_fn(task):
    # Return list of models to evaluate on this task
    return [
        "ebm",         # Explainable Boosting Machine
        "xgb",         # XGBoost
        "lgbm",        # LightGBM
        "rf_sk",       # Random Forest
        "elastic"      # Elastic Net
    ]

# 3. Define trial runner function
def trial_run_fn(trial):
    # Load data
    X, y = trial.task.data()
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y)
    
    # Train model based on trial.method
    if trial.method == "ebm":
        model = ExplainableBoostingClassifier()
    elif trial.method == "xgb":
        model = XGBClassifier()
    # ... other models
    
    # Fit and evaluate
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    
    # Log metrics
    accuracy = accuracy_score(y_test, predictions)
    trial.log("accuracy", accuracy)
    trial.log("fit_time", fit_time)

# 4. Create and run benchmark
benchmark = Benchmark(store, name="model_comparison")
benchmark.run(
    trial_run_fn=trial_run_fn,
    trial_gen_fn=trial_gen_fn,
    timeout=3600,
    n_replicates=5
)
benchmark.wait_until_complete()

# 5. Analyze results
results = benchmark.results()
```

Sources:
- [docs/benchmarks/ebm-benchmark.ipynb:108-210]()
- [docs/benchmarks/ebm-benchmark.ipynb:219-574]()

### Analyzing Results

The benchmark results are returned as a pandas DataFrame with the following structure:

| task | method | replicate_num | name | seq_num | type | num_val | str_val | json_val |
|------|--------|---------------|------|---------|------|---------|---------|----------|
| adult | ebm | 0 | accuracy | 0 | NUMBER | 0.8765 | null | null |
| adult | ebm | 0 | fit_time | 0 | NUMBER | 2.45 | null | null |
| adult | xgb | 0 | accuracy | 0 | NUMBER | 0.8831 | null | null |
| adult | xgb | 0 | fit_time | 0 | NUMBER | 3.21 | null | null |

You can then pivot this data and create comparison charts:

```python
# Pivot to get accuracy by model and task
accuracy_df = results[results["name"] == "accuracy"].pivot_table(
    values="num_val", 
    index="task", 
    columns="method",
    aggfunc="mean"  # Average across replicates
)

# Display results
accuracy_df.sort_values("ebm", ascending=False)
```

Sources:
- [python/powerlift/powerlift/bench/benchmark.py:192-220]()

## Extending the Benchmarking System

### Adding New Models

To benchmark a new model, simply add it to your trial generator function and handle it in your trial runner:

```python
def trial_gen_fn(task):
    return [
        "ebm",
        "xgb",
        "my_new_model"  # Add your model here
    ]

def trial_run_fn(trial):
    if trial.method == "my_new_model":
        # Initialize and evaluate your model
        model = MyNewModel()
        # ...rest of your evaluation code
```

### Adding New Datasets

The benchmarking system supports multiple dataset sources, which can be extended by implementing a custom dataset loader:

```python
# Example of adding a custom dataset
from powerlift.bench.store import SupervisedDataset

# Load your data
X = pd.read_csv("my_data.csv")
y = X.pop("target")

# Create metadata
meta = {
    "name": "my_dataset",
    "problem": "binary",  # or "multiclass" or "regression"
    "origin": "custom",
    # ...other metadata
}

# Create a supervised dataset
dataset = SupervisedDataset(X, y, meta)

# Add to store
store.create_task_with_data(dataset, exist_ok=True)
```

Sources:
- [python/powerlift/powerlift/bench/store.py:899-945]()

## Conclusion

The InterpretML Benchmarking System provides a robust framework for comparing machine learning models across different datasets. By standardizing the evaluation process, it enables fair comparisons between interpretable models like EBM and traditional black-box models.

The system's flexibility allows for local testing during development and distributed execution for large-scale benchmarks, making it suitable for both research and production evaluations.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [shared/libebm/bridge/common.hpp](shared/libebm/bridge/common.hpp)
- [shared/libebm/compute/BinSumsBoosting.hpp](shared/libebm/compute/BinSumsBoosting.hpp)
- [shared/libebm/compute/BinSumsInteraction.hpp](shared/libebm/compute/BinSumsInteraction.hpp)
- [shared/libebm/compute/Objective.hpp](shared/libebm/compute/Objective.hpp)
- [shared/libebm/compute/approximate_math.hpp](shared/libebm/compute/approximate_math.hpp)
- [shared/libebm/compute/avx2_ebm/avx2_32.cpp](shared/libebm/compute/avx2_ebm/avx2_32.cpp)
- [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp](shared/libebm/compute/avx512f_ebm/avx512f_32.cpp)
- [shared/libebm/compute/cpu_ebm/cpu_64.cpp](shared/libebm/compute/cpu_ebm/cpu_64.cpp)
- [shared/libebm/compute/cuda_ebm/cuda_32.cu](shared/libebm/compute/cuda_ebm/cuda_32.cu)
- [shared/libebm/compute/math.hpp](shared/libebm/compute/math.hpp)
- [shared/libebm/compute/objectives/LogLossBinaryObjective.hpp](shared/libebm/compute/objectives/LogLossBinaryObjective.hpp)
- [shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp](shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp)
- [shared/libebm/compute/objectives/RmseRegressionObjective.hpp](shared/libebm/compute/objectives/RmseRegressionObjective.hpp)
- [shared/vis/package.json](shared/vis/package.json)

</details>



This page covers advanced aspects of the InterpretML system, focusing on performance optimization techniques and extension mechanisms. It explains how the system achieves high performance through hardware acceleration, memory optimization, and mathematical approximations, as well as how developers can extend the system with custom components.

For information about the EBM algorithm itself, see [Explainable Boosting Machine (EBM)](#3).

## Performance Optimization

InterpretML incorporates several performance optimization techniques to ensure efficient execution, especially for the computationally intensive EBM algorithm.

### SIMD Acceleration

Single Instruction, Multiple Data (SIMD) instruction sets are leveraged to accelerate numerical computations by processing multiple data elements simultaneously.

```mermaid
flowchart TB
    subgraph "SIMD Implementation Architecture"
        direction TB
        
        accel["Acceleration Detection"]
        accel --> |"AVX-512 Available"| avx512["AVX512F Implementation"]
        accel --> |"AVX2 Available"| avx2["AVX2 Implementation"]
        accel --> |"No SIMD Available"| cpu["Basic CPU Implementation"]
        
        avx512 --> ebm["EBM Core Algorithms"]
        avx2 --> ebm
        cpu --> ebm
        
        ebm --> boosting["Gradient Boosting<br>Operations"]
        ebm --> interaction["Interaction<br>Detection"]
        
        subgraph "Key Optimized Operations"
            simdmath["Vector Math Operations"]
            fastexp["Fast Exponential/Logarithm"]
            binning["Optimized Binning"]
        end
        
        boosting --> simdmath
        interaction --> simdmath
        simdmath --> fastexp
        fastexp --> binning
    end
```

The codebase includes multiple implementations optimized for different CPU architectures:

1. **AVX-512 Implementation**: Uses 512-bit SIMD registers allowing operations on 16 single-precision floating-point values simultaneously.
   - Implementation: [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp]()
   - Data structures: `Avx512f_32_Float` and `Avx512f_32_Int` for vectorized operations

2. **AVX2 Implementation**: Uses 256-bit SIMD registers for 8 single-precision values at once.
   - Implementation: [shared/libebm/compute/avx2_ebm/avx2_32.cpp]()
   - Data structures: `Avx2_32_Float` and `Avx2_32_Int`

3. **Fallback Implementation**: Standard scalar operations when SIMD is unavailable.
   - Implementation: [shared/libebm/compute/cpu_ebm/cpu_64.cpp]()
   - Data structures: `Cpu_64_Float` and `Cpu_64_Int`

The system automatically selects the most efficient implementation at runtime based on CPU feature detection.

Sources: [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp](), [shared/libebm/compute/cpu_ebm/cpu_64.cpp]()

### Disabling SIMD for Debugging

For debugging purposes, SIMD acceleration can be disabled using the `debug_mode` function:

```python
from interpret.develop import debug_mode
debug_mode(False)  # Disables SIMD optimizations
```

This is particularly useful when troubleshooting numerical discrepancies or when you need deterministic behavior across different platforms.

Sources: [CHANGELOG.md:139-141]()

### Memory Optimization

Efficient memory usage and access patterns are critical for performance. InterpretML implements several techniques:

1. **Bit Packing**: Data compression to reduce memory footprint and improve cache utilization.
   - Implementation: [shared/libebm/compute/BinSumsBoosting.hpp]()
   - Allows multiple indices to be stored in a single memory word

2. **Memory Alignment**: Ensures data structures are properly aligned for SIMD operations.
   - Alignment requirements: 32 bytes for AVX2, 64 bytes for AVX-512
   - Examples: `alignas(k_cAlignment)` directive in SIMD struct definitions

3. **Cache-Friendly Algorithms**: Optimized data access patterns to maximize cache hits.
   - Prefetching techniques in binning operations
   - Strategic memory layouts to minimize cache misses

Sources: [shared/libebm/compute/BinSumsBoosting.hpp](), [shared/libebm/compute/common.hpp]()

### Mathematical Approximations

Fast approximations of expensive mathematical functions significantly improve performance while maintaining acceptable accuracy.

```mermaid
flowchart LR
    subgraph "Mathematical Approximations"
        direction TB
        
        log["Fast Logarithm<br>Implementation"]
        exp["Fast Exponential<br>Implementation"]
        
        log --> schrauLog["Schraudolph<br>Algorithm"]
        exp --> schrauExp["Schraudolph<br>Algorithm"]
        
        schrauLog --> bitManip1["Bit Manipulation<br>Techniques"]
        schrauExp --> bitManip2["Bit Manipulation<br>Techniques"]
        
        bitManip1 --> accuracy1["Adjustable<br>Accuracy"]
        bitManip2 --> accuracy2["Adjustable<br>Accuracy"]
    end
```

Key approximation implementations:

1. **Fast Exponential Function**: Based on Schraudolph's algorithm.
   - Implementation: [shared/libebm/compute/approximate_math.hpp]()
   - Uses bit manipulation to approximate exp(x) much faster than standard library functions
   - Configurable precision through template parameters

2. **Fast Logarithm Function**: Also based on Schraudolph's technique.
   - Implementation: [shared/libebm/compute/approximate_math.hpp]()
   - Complements the exponential function for operations requiring both

These approximations are particularly important for logistic functions in classification models.

Sources: [shared/libebm/compute/approximate_math.hpp](), [shared/libebm/compute/math.hpp]()

### Performance Impact

Recent performance improvements have been substantial:

| Version | Improvement |
|---------|-------------|
| v0.4.3  | ~2.75x faster for classification and 1.3x faster for regression using SIMD |
| v0.5.0  | ~20x less memory required during fitting |
| v0.5.0  | ~50x faster prediction for Pandas CategoricalDType |

Sources: [CHANGELOG.md:166-169](), [CHANGELOG.md:245-246](), [CHANGELOG.md:246-247]()

## Extending InterpretML

InterpretML is designed to be extensible, allowing developers to add custom components.

```mermaid
flowchart TB
    subgraph "InterpretML Extension System"
        direction TB
        
        entryPoints["Entry Point Registration"]
        
        entryPoints --> blackbox["interpret_ext_blackbox<br>Black-box Explainers"]
        entryPoints --> glassbox["interpret_ext_glassbox<br>Glass-box Models"]
        entryPoints --> greybox["interpret_ext_greybox<br>Model-specific Explainers"]
        entryPoints --> data["interpret_ext_data<br>Data Explainers"]
        entryPoints --> perf["interpret_ext_perf<br>Performance Explainers"]
        entryPoints --> provider["interpret_ext_provider<br>Visualization Providers"]
        
        blackbox --> customImpl["Custom Implementation"]
        glassbox --> customImpl
        greybox --> customImpl
        data --> customImpl
        perf --> customImpl
        provider --> customImpl
        
        customImpl --> register["Registration via Entry Points"]
        register --> available["Available in InterpretML"]
    end
```

### Adding Custom Explainers

The system supports multiple types of explainers through entry points defined in `setup.py`:

```python
entry_points={
    "interpret_ext_blackbox": [
        "ExampleBlackboxExplainer = interpret.ext.examples:ExampleBlackboxExplainer"
    ],
    "interpret_ext_glassbox": [
        "ExampleGlassboxExplainer = interpret.ext.examples:ExampleGlassboxExplainer"
    ],
    "interpret_ext_greybox": [
        "ExampleGreyboxExplainer = interpret.ext.examples:ExampleGreyboxExplainer"
    ],
    # Other entry points...
}
```

To create a custom explainer:

1. Implement a class that follows the appropriate interface
2. Register it using one of the entry points:
   - `interpret_ext_blackbox`: Model-agnostic explainers (e.g., SHAP, LIME)
   - `interpret_ext_glassbox`: Inherently interpretable models (e.g., EBM)
   - `interpret_ext_greybox`: Model-specific explainers (e.g., TreeInterpreter)
   - `interpret_ext_data`: Data exploration tools
   - `interpret_ext_perf`: Performance analysis tools

Sources: [python/interpret-core/setup.py:222-238](), [python/interpret/setup.py:30-54]()

### Creating Custom Visualization Providers

Visualization providers handle the rendering of explanations in different environments:

1. Create a provider class:
   ```python
   class MyCustomProvider:
       def render(self, explanation, **kwargs):
           # Custom rendering logic
           pass
   ```

2. Register it using the `interpret_ext_provider` entry point:
   ```python
   # In setup.py
   entry_points={
       "interpret_ext_provider": [
           "MyCustomProvider = mymodule:MyCustomProvider"
       ],
   }
   ```

3. Set it as the active provider:
   ```python
   from interpret import set_visualize_provider
   set_visualize_provider(MyCustomProvider())
   ```

The visualization system is based on JavaScript with React and Plotly.js components.

Sources: [shared/vis/package.json](), [python/interpret-core/setup.py:235-238]()

### Implementing New Objectives

Objective functions define the loss function to optimize during model training. The system supports custom objectives through a flexible class hierarchy.

```mermaid
classDiagram
    class Objective {
        +StaticApplyUpdate()
        +StaticFinishMetric()
        +FillWrapper()
    }
    
    class RegressionObjective {
        +LinkParam()
        +CheckRegressionTarget()
    }
    
    class BinaryObjective {
        +LinkParam()
        +CheckClassificationTarget()
    }
    
    class MulticlassObjective {
        +LinkParam()
        +CheckClassificationTarget()
    }
    
    class RmseRegressionObjective {
        +CalcMetric()
        +CalcGradient()
        +InjectedApplyUpdate()
    }
    
    class LogLossBinaryObjective {
        +CalcMetric()
        +CalcGradient()
        +CalcGradientHessian()
        +InjectedApplyUpdate()
    }
    
    class LogLossMulticlassObjective {
        +CalcMetric()
        +CalcGradient()
        +CalcGradientHessian()
        +InjectedApplyUpdate()
    }
    
    Objective <|-- RegressionObjective
    Objective <|-- BinaryObjective
    Objective <|-- MulticlassObjective
    
    RegressionObjective <|-- RmseRegressionObjective
    BinaryObjective <|-- LogLossBinaryObjective
    MulticlassObjective <|-- LogLossMulticlassObjective
```

To implement a new objective:

1. Create a class inheriting from the appropriate base objective
2. Implement required methods like `CalcGradient`, `CalcMetric`, etc.
3. Register the objective in `objective_registrations.hpp`

Examples of existing objectives:
- `RmseRegressionObjective`: Mean squared error for regression
- `LogLossBinaryObjective`: Log loss for binary classification
- `LogLossMulticlassObjective`: Log loss for multiclass classification

Sources: [shared/libebm/compute/objectives/RmseRegressionObjective.hpp](), [shared/libebm/compute/objectives/LogLossBinaryObjective.hpp](), [shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp](), [shared/libebm/compute/Objective.hpp]()

## Cross-Platform Architecture

InterpretML is designed to work across multiple operating systems (Windows, macOS, Linux) and CPU architectures (x86, x64, ARM).

```mermaid
flowchart TB
    subgraph "Cross-Platform Build System"
        direction TB
        
        buildSys["Build System"]
        
        buildSys --> windows["Windows Build<br>(build.bat)"]
        buildSys --> unix["Unix Build<br>(build.sh)"]
        
        windows --> msvc["MSVC Compiler"]
        unix --> gcc["GCC/Clang Compiler"]
        
        msvc --> winLib["Windows Shared Libraries<br>(.dll, .pdb)"]
        gcc --> unixLib["Unix Shared Libraries<br>(.so, .dylib)"]
        
        subgraph "Platform-Specific Components"
            winLib --> win["Windows Package"]
            unixLib --> linux["Linux Package"]
            unixLib --> mac["macOS Package"]
        end
        
        win --> pypi["PyPI Distribution"]
        linux --> pypi
        mac --> pypi
        
        win --> conda["Conda-Forge Distribution"]
        linux --> conda
        mac --> conda
    end
```

### Native Code Integration

The system integrates native C++ code with Python through a carefully designed build process:

1. **Building Native Libraries**:
   - Windows: Uses `build.bat` script
   - Linux/macOS: Uses `build.sh` script
   - Compiles optimized versions for different architectures

2. **Platform Detection**:
   - Runtime detection of operating system and CPU capabilities
   - Selection of appropriate shared library (.dll, .so, .dylib)

3. **Distribution Packaging**:
   - PyPI packages include precompiled binaries for common platforms
   - Conda-forge support for wider platform compatibility

Sources: [python/interpret-core/setup.py:41-77](), [python/interpret-core/setup.py:113-145]()

### Supported Platforms

The library supports:

| Platform | Architecture | Accelerations |
|----------|--------------|---------------|
| Windows  | x64          | AVX2, AVX-512 |
| Linux    | x64          | AVX2, AVX-512 |
| Linux    | ARM          | NEON          |
| macOS    | x64          | AVX2          |
| macOS    | ARM (M1/M2)  | NEON          |

Recent additions include:
- ARM-based Linux support (v0.6.10)
- Mac M1 support (v0.3.0)

Sources: [CHANGELOG.md:9-12](), [CHANGELOG.md:218-219](), [python/interpret-core/setup.py:180-202]()

## CUDA GPU Acceleration

InterpretML includes experimental support for NVIDIA GPUs through CUDA.

```mermaid
flowchart TB
    subgraph "GPU Acceleration System"
        direction TB
        
        detector["GPU/CUDA Detection"]
        
        detector --> |"CUDA Available"| gpuImpl["CUDA Implementation"]
        detector --> |"No GPU/CUDA"| cpuFallback["CPU Fallback"]
        
        gpuImpl --> cudaKernels["CUDA Kernels"]
        cpuFallback --> cpuImpl["CPU Implementation"]
        
        cudaKernels --> memTransfer["Memory Transfer<br>CPU ↔ GPU"]
        memTransfer --> gpuComp["GPU Computation"]
        gpuComp --> memTransferBack["Results Transfer<br>GPU → CPU"]
        
        memTransferBack --> results["Processing Results"]
        cpuImpl --> results
    end
```

The CUDA implementation:

1. **CUDA Kernels**:
   - Implementation: [shared/libebm/compute/cuda_ebm/cuda_32.cu]()
   - Specialized for EBM gradient boosting operations

2. **Integration with CPU Code**:
   - Memory transfers between CPU and GPU
   - Fallback to CPU implementation when CUDA is unavailable

This is an experimental feature and may not be fully optimized for all workloads.

Sources: [shared/libebm/compute/cuda_ebm/cuda_32.cu]()

## Conclusion

This page has covered the advanced topics in InterpretML, focusing on performance optimization techniques and extension mechanisms. The system's architecture is designed to deliver high performance across a wide range of platforms while maintaining flexibility for customization and extension.

For developers looking to extend the system or optimize their usage of InterpretML, understanding these advanced topics is essential. The combination of hardware acceleration, memory optimization, and a flexible extension system makes InterpretML both powerful and adaptable.

---

# Page: SIMD Optimization

# SIMD Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [R/src/Makevars](R/src/Makevars)
- [R/src/Makevars.interpret](R/src/Makevars.interpret)
- [build.sh](build.sh)
- [shared/libebm/bridge/common.hpp](shared/libebm/bridge/common.hpp)
- [shared/libebm/compute/BinSumsBoosting.hpp](shared/libebm/compute/BinSumsBoosting.hpp)
- [shared/libebm/compute/BinSumsInteraction.hpp](shared/libebm/compute/BinSumsInteraction.hpp)
- [shared/libebm/compute/Objective.hpp](shared/libebm/compute/Objective.hpp)
- [shared/libebm/compute/approximate_math.hpp](shared/libebm/compute/approximate_math.hpp)
- [shared/libebm/compute/avx2_ebm/avx2_32.cpp](shared/libebm/compute/avx2_ebm/avx2_32.cpp)
- [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp](shared/libebm/compute/avx512f_ebm/avx512f_32.cpp)
- [shared/libebm/compute/cpu_ebm/cpu_64.cpp](shared/libebm/compute/cpu_ebm/cpu_64.cpp)
- [shared/libebm/compute/cuda_ebm/cuda_32.cu](shared/libebm/compute/cuda_ebm/cuda_32.cu)
- [shared/libebm/compute/math.hpp](shared/libebm/compute/math.hpp)
- [shared/libebm/compute/objectives/LogLossBinaryObjective.hpp](shared/libebm/compute/objectives/LogLossBinaryObjective.hpp)
- [shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp](shared/libebm/compute/objectives/LogLossMulticlassObjective.hpp)
- [shared/libebm/compute/objectives/RmseRegressionObjective.hpp](shared/libebm/compute/objectives/RmseRegressionObjective.hpp)
- [shared/libebm/include_ordering.txt](shared/libebm/include_ordering.txt)
- [shared/libebm/libebm.vcxproj](shared/libebm/libebm.vcxproj)
- [shared/libebm/libebm.vcxproj.filters](shared/libebm/libebm.vcxproj.filters)
- [shared/libebm/tests/libebm_test.bat](shared/libebm/tests/libebm_test.bat)
- [shared/libebm/tests/libebm_test.sh](shared/libebm/tests/libebm_test.sh)

</details>



This document explains how SIMD (Single Instruction, Multiple Data) optimizations are implemented in the InterpretML codebase to accelerate machine learning operations. It covers the architecture of the SIMD implementation, specialized data structures, key algorithms, and how they integrate with the build system. This documentation focuses on the C++ native library (`libebm`) SIMD optimizations that significantly boost the performance of Explainable Boosting Machines.

## Introduction to SIMD in InterpretML

SIMD allows a single instruction to operate on multiple data elements simultaneously, which can significantly accelerate numerical computations in machine learning. The InterpretML codebase uses SIMD instructions to boost performance of the computationally intensive parts of the EBM algorithm, particularly gradient boosting operations and objective function evaluations.

The codebase supports multiple SIMD instruction sets:
- Standard scalar operations (no SIMD)
- AVX2 (Advanced Vector Extensions 2)
- AVX512F (Advanced Vector Extensions 512-bit Foundation)

Each implementation provides the same functionality but with different levels of parallelism:
- Standard operations process 1 element at a time
- AVX2 processes 8 32-bit elements at a time
- AVX512F processes 16 32-bit elements at a time

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:62-66](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:64-66](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:64-66]()

## SIMD Architecture

The SIMD architecture in InterpretML is built around templated data structures that provide consistent interfaces but different implementations depending on the available hardware capabilities.

```mermaid
flowchart TD
    subgraph "SIMD Implementation Architecture"
        direction TB
        
        cpu_64["Cpu_64_Float\n(No SIMD)"]
        avx2_32["Avx2_32_Float\n(AVX2 - 8-way SIMD)"]
        avx512f_32["Avx512f_32_Float\n(AVX512F - 16-way SIMD)"]
        
        compute_wrapper["Compute Wrapper Layer\n(Templates)"]
        
        algorithms["Algorithm Implementations\n- BinSumsBoosting\n- Objective Functions\n- Math Operations"]
        
        runtime_detection["Runtime Capability Detection"]
        
        runtime_detection --> |"Select implementation"| cpu_64
        runtime_detection --> |"Select implementation"| avx2_32
        runtime_detection --> |"Select implementation"| avx512f_32
        
        cpu_64 --> compute_wrapper
        avx2_32 --> compute_wrapper
        avx512f_32 --> compute_wrapper
        
        compute_wrapper --> algorithms
    end
```

At runtime, the system detects the available SIMD capabilities and selects the appropriate implementation. The code is organized to maintain the same functionality across all implementations while leveraging hardware-specific optimizations.

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:427-483](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:1122-1178](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:1044-1100]()

## Core SIMD Data Structures

The SIMD implementation is built around two primary templated data structures:

1. `TInt` - Handles integer operations (e.g., `Cpu_64_Int`, `Avx2_32_Int`, `Avx512f_32_Int`)
2. `TFloat` - Handles floating-point operations (e.g., `Cpu_64_Float`, `Avx2_32_Float`, `Avx512f_32_Float`)

Each implementation provides consistent interfaces with specialized implementations for the different SIMD instruction sets.

```mermaid
classDiagram
    class TFloat {
        <<interface>>
        +static T k_cSIMDPack
        +static Load()
        +static Store()
        +operator+()
        +operator-()
        +operator*()
        +operator/()
    }
    
    class TInt {
        <<interface>>
        +static T k_cSIMDPack
        +static Load()
        +static Store()
        +operator+()
        +operator-()
        +operator>>()
        +operator<<()
    }
    
    class Cpu_64_Float {
        +static k_cSIMDPack = 1
        +using TPack = double
        +using TInt = Cpu_64_Int
    }
    
    class Avx2_32_Float {
        +static k_cSIMDPack = 8
        +using TPack = __m256
        +using TInt = Avx2_32_Int
    }
    
    class Avx512f_32_Float {
        +static k_cSIMDPack = 16
        +using TPack = __m512
        +using TInt = Avx512f_32_Int
    }
    
    TFloat <|.. Cpu_64_Float
    TFloat <|.. Avx2_32_Float
    TFloat <|.. Avx512f_32_Float
    
    Cpu_64_Float --> "uses" Cpu_64_Int
    Avx2_32_Float --> "uses" Avx2_32_Int
    Avx512f_32_Float --> "uses" Avx512f_32_Int
```

Key characteristics of these data structures:

1. **SIMD Parallelism**: Defined by `k_cSIMDPack`, which indicates how many elements are processed simultaneously
   - `Cpu_64_Float`: `k_cSIMDPack = 1` (no SIMD parallelism)
   - `Avx2_32_Float`: `k_cSIMDPack = 8` (8-way SIMD parallelism)
   - `Avx512f_32_Float`: `k_cSIMDPack = 16` (16-way SIMD parallelism)

2. **Memory Alignment**: AVX operations require proper memory alignment
   - AVX2: 32-byte alignment
   - AVX512F: 64-byte alignment

3. **Common Interface**: All implementations provide the same operations (arithmetic operators, loading/storing, etc.), allowing the same algorithm code to work with any implementation

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:52-112](), [shared/libebm/compute/cpu_ebm/cpu_64.cpp:122-408](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:56-158](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:162-698](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:56-168](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:172-562]()

## SIMD-Optimized Algorithms

### Bin Sums Boosting

One of the most performance-critical operations in EBM is the computation of bin sums for gradient boosting. This operation is heavily optimized for SIMD execution:

```mermaid
flowchart LR
    subgraph "BinSumsBoosting SIMD Optimization"
        direction TB
        
        samples["Sample Data\n(Features, Gradients)"]
        
        subgraph "Template Specialization"
            collapsed["Collapsed Bins\n(Single Update)"]
            non_collapsed["Non-Collapsed Bins\n(Multiple Updates)"]
            
            parallelized["Parallelized Bins"]
            non_parallelized["Non-Parallelized Bins"]
        end
        
        binning["SIMD Binning\nProcess k_cSIMDPack samples at once"]
        
        result["Bin Gradient Sums"]
        
        samples --> binning
        binning --> collapsed
        binning --> non_collapsed
        
        collapsed --> result
        non_collapsed --> parallelized
        non_collapsed --> non_parallelized
        
        parallelized --> result
        non_parallelized --> result
    end
```

The `BinSumsBoostingInternal` function is heavily templated to optimize for different scenarios:
- `bCollapsed`: Whether all samples go to a single bin
- `bHessian`: Whether hessians are being computed
- `bWeight`: Whether weights are being used
- `bParallel`: Whether bins can be updated in parallel safely
- `cCompilerScores`: Number of output scores (templated at compile time)
- `cCompilerPack`: Number of items per bit pack (for bit-packed data)

For SIMD implementations, the algorithm uses:
- Prefetching to load data ahead of usage
- Memory layout optimizations to maximize SIMD efficiency
- Bit packing optimization for feature bin indices
- Specialized gather/scatter operations for memory access

Sources: [shared/libebm/compute/BinSumsBoosting.hpp:394-559](), [shared/libebm/compute/BinSumsBoosting.hpp:569-749]()

### Mathematical Operations

Mathematical operations like exponentiation and logarithm are optimized for SIMD execution, with both exact and approximate versions:

```mermaid
flowchart TD
    subgraph "SIMD Math Optimizations"
        direction TB
        
        math_op["Mathematical Operation\n(exp, log, etc.)"]
        
        check_approx{"Use approximation?"}
        
        exact["Exact Computation\n(Standard Math)"]
        approx["Approximated Computation\n(Schraudolph Method)"]
        
        special_case{"Special cases?"}
        
        special_handling["Special Case Handling\n- NaN\n- Underflow\n- Overflow"]
        normal_path["Normal Computation Path"]
        
        math_op --> check_approx
        
        check_approx -->|"No"| exact
        check_approx -->|"Yes"| approx
        
        exact --> special_case
        approx --> special_case
        
        special_case -->|"Yes"| special_handling
        special_case -->|"No"| normal_path
        
        special_handling --> result
        normal_path --> result
        
        result["SIMD Result"]
    end
```

The implementation uses template specialization to optimize for different scenarios:
- Exact vs. approximate computation
- Special case handling (NaN, underflow, overflow)
- Negated input/output variants

Approximate math functions (e.g., `ExpApproxSchraudolph`, `LogApproxSchraudolph`) provide significant performance improvements with minimal precision loss for machine learning applications.

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:412-425](), [shared/libebm/compute/approximate_math.hpp:28-100]()

## Template-Based Specialization for Performance

The SIMD implementation heavily uses C++ templates to generate specialized code for different scenarios at compile time. This approach allows:

1. **Minimal Runtime Overhead**: Most decisions are made at compile time
2. **Optimized Code Generation**: The compiler can fully optimize each specialized implementation
3. **Consistent Interface**: All specialized implementations maintain the same interface

```mermaid
flowchart TD
    subgraph "Template Specialization Architecture"
        direction TB
        
        algo["Generic Algorithm"]
        
        template_params["Template Parameters\n- Float Type (SIMD implementation)\n- Boolean Flags\n- Compile-time Constants"]
        
        specialization["Template Specialization"]
        
        compiler["Compiler"]
        
        optimized_code["Optimized Machine Code"]
        
        algo --> template_params
        template_params --> specialization
        specialization --> compiler
        compiler --> optimized_code
    end
```

Key template parameters include:
- `TFloat`: The floating-point implementation (SIMD or non-SIMD)
- `bHessian`: Whether hessian computation is needed
- `bWeight`: Whether weights are being used
- `bCollapsed`: Whether all samples go to a single bin
- `cCompilerScores`: Number of output scores
- `cCompilerPack`: Number of items per bit pack

Sources: [shared/libebm/compute/Objective.hpp:73-93](), [shared/libebm/compute/Objective.hpp:390-415]()

## Memory Access Optimization

SIMD operations are particularly sensitive to memory access patterns. The codebase implements several optimizations:

1. **Memory Alignment**: All SIMD operations ensure proper alignment
   ```cpp
   static constexpr size_t k_cAlignment = 32; // For AVX2
   static constexpr size_t k_cAlignment = 64; // For AVX512F
   ```

2. **Prefetching**: Data is loaded ahead of use to hide memory latency
   ```cpp
   // We want to structure the loop below so that the load happens immediately after the store
   // because that allows the maximum possible time for the gathering load to happen in the CPU pipeline.
   ```

3. **Gathering Optimization**: Special handling for non-contiguous memory access
   ```cpp
   // these loads are unpredictable loads, and therefore take the most time in this loop
   pGradientPair = IndexBin(aBins, iTensorBin << cFixedShift)->GetGradientPairs();
   ```

4. **Interleaving Operations**: Operations are interleaved to maximize pipeline utilization
   ```cpp
   // Interleaf pattern optimizes SIMD register usage
   TFloat::Interleaf(gradient, hessian, gradhess0, gradhess1);
   ```

Sources: [shared/libebm/compute/BinSumsBoosting.hpp:686-749](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:37-38](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:37-38]()

## Build System Integration

The InterpretML build system compiles multiple versions of the code with different SIMD optimizations:

```mermaid
flowchart TD
    subgraph "Build System for SIMD"
        direction TB
        
        source["Source Code with Templates"]
        
        compiler_flags{"Compiler Flags"}
        
        cpu_build["Standard Build\nNo SIMD flags"]
        avx2_build["AVX2 Build\n-mavx2 -mfma flags"]
        avx512f_build["AVX512F Build\n-mavx512f flag"]
        
        lib_std["libebm_std.so/dll"]
        lib_avx2["libebm_avx2.so/dll"]
        lib_avx512f["libebm_avx512f.so/dll"]
        
        runtime_lib["Combined Runtime Library\nwith capability detection"]
        
        source --> compiler_flags
        
        compiler_flags -->|"No SIMD flags"| cpu_build
        compiler_flags -->|"-mavx2 -mfma"| avx2_build
        compiler_flags -->|"-mavx512f"| avx512f_build
        
        cpu_build --> lib_std
        avx2_build --> lib_avx2
        avx512f_build --> lib_avx512f
        
        lib_std --> runtime_lib
        lib_avx2 --> runtime_lib
        lib_avx512f --> runtime_lib
    end
```

The build process:
1. Compiles different versions of the code with appropriate compiler flags
2. Creates specialized libraries for each SIMD instruction set
3. Integrates capability detection to select the appropriate implementation at runtime

Example build commands from the build script:
```bash
# Standard build (no SIMD)
compile_directory "$cpp_compiler" "$specific_args $compute_args" "$src_path_unsanitized/compute/cpu_ebm" "$obj_path_unsanitized" "$is_asm"

# AVX2 build
compile_directory "$cpp_compiler" "$specific_args $compute_args -mavx2 -mfma" "$src_path_unsanitized/compute/avx2_ebm" "$obj_path_unsanitized" "$is_asm"

# AVX512F build
compile_directory "$cpp_compiler" "$specific_args $compute_args -mavx512f" "$src_path_unsanitized/compute/avx512f_ebm" "$obj_path_unsanitized" "$is_asm"
```

Sources: [build.sh:532-535](), [build.sh:724-727]()

## Performance Considerations and Tradeoffs

The SIMD optimization architecture in InterpretML involves several important performance considerations and tradeoffs:

### 1. Precision vs. Speed

For mathematical functions, the code provides both exact and approximate implementations:
- `Exp` and `Log` for exact computation
- `ApproxExp` and `ApproxLog` for approximate computation (using Schraudolph's method)

The approximate methods are significantly faster but introduce small errors, which are generally acceptable for machine learning applications where the overall model convergence is more important than exact computation of individual values.

### 2. Memory Layout and Access Patterns

SIMD operations perform best with:
- Aligned memory addresses (32-byte for AVX2, 64-byte for AVX512F)
- Contiguous memory access for loads and stores
- Predictable memory access patterns

The codebase includes techniques to optimize these patterns:
- Careful management of struct layouts and memory alignment
- Prefetching to hide memory latency
- Specialized gathering and scattering operations for non-contiguous access

### 3. Templating Complexity vs. Performance

The extensive use of templates allows for highly optimized code but increases:
- Compilation time
- Code size (due to multiple specialized versions)
- Complexity of the codebase

This tradeoff is justified by the significant performance improvements gained from specialized implementations, particularly for the computationally intensive parts of the EBM algorithm.

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:340-356](), [shared/libebm/compute/BinSumsBoosting.hpp:423-440](), [shared/libebm/compute/Objective.hpp:423-470]()

## Integration with Other Acceleration Techniques

SIMD optimization works in conjunction with other acceleration techniques in the EBM implementation:

```mermaid
flowchart LR
    subgraph "Acceleration Techniques Integration"
        direction TB
        
        simd["SIMD\nSingle Instruction Multiple Data"]
        parallel["Parallelization\nMulti-threading"]
        bagging["Bagging\nEnsemble Technique"]
        bit_packing["Bit Packing\nMemory Optimization"]
        
        compute["Compute-Intensive Operations"]
        
        compute --> simd
        compute --> parallel
        compute --> bagging
        compute --> bit_packing
        
        simd --> performance
        parallel --> performance
        bagging --> performance
        bit_packing --> performance
        
        performance["Optimized Performance"]
    end
```

Key integration points:
1. **SIMD + Bit Packing**: Specialized SIMD operations for packed feature indices
2. **SIMD + Parallelization**: Each thread can use SIMD instructions for maximum throughput
3. **SIMD + Bagging**: Both techniques can be applied simultaneously for multiplicative performance gains

The codebase is designed to leverage the strengths of each acceleration technique while minimizing interference between them.

Sources: [shared/libebm/compute/BinSumsBoosting.hpp:386-560](), [shared/libebm/compute/Objective.hpp:402-523]()

## Conclusion

SIMD optimization is a crucial performance feature in the InterpretML codebase, particularly for the EBM algorithm. The implementation uses a templated architecture to support multiple SIMD instruction sets while maintaining a consistent interface. Key algorithms like bin sums computation and objective function evaluation are heavily optimized for SIMD execution.

The SIMD optimization strategy demonstrates several best practices:
- Template-based specialization for different scenarios
- Memory access pattern optimization
- Integration with other acceleration techniques
- Approximate math functions for additional performance

These optimizations contribute significantly to the overall performance of the EBM algorithm, making it competitive with more complex, less interpretable models.

Sources: [shared/libebm/compute/cpu_ebm/cpu_64.cpp:385-397](), [shared/libebm/compute/avx2_ebm/avx2_32.cpp:686-698](), [shared/libebm/compute/avx512f_ebm/avx512f_32.cpp:617-629]()

---

# Page: Extending InterpretML

# Extending InterpretML

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [python/interpret-core/.flake8](python/interpret-core/.flake8)
- [python/interpret-core/interpret/_version.py](python/interpret-core/interpret/_version.py)
- [python/interpret-core/interpret/api/templates.py](python/interpret-core/interpret/api/templates.py)
- [python/interpret-core/interpret/provider/__init__.py](python/interpret-core/interpret/provider/__init__.py)
- [python/interpret-core/interpret/utils/_unify_predict.py](python/interpret-core/interpret/utils/_unify_predict.py)
- [python/interpret-core/interpret/visual/plot.py](python/interpret-core/interpret/visual/plot.py)
- [python/interpret-core/setup.py](python/interpret-core/setup.py)
- [python/interpret/setup.py](python/interpret/setup.py)
- [shared/vis/package.json](shared/vis/package.json)

</details>



This document explains how to extend the InterpretML framework by creating custom explainers, visualizations, and providers. InterpretML is designed with extensibility in mind, allowing developers to add new explanation methods and visualizations while maintaining compatibility with the core framework.

## Overview of the Extension System

InterpretML's extension system enables developers to create and integrate custom components that work seamlessly with the existing codebase. The framework supports various types of extensions through a standardized entry point mechanism.

```mermaid
flowchart TD
    subgraph "InterpretML Extension System"
        direction LR
        
        core["Core Framework"]
        
        subgraph "Explainer Types"
            blackbox["Blackbox Explainers\n(Model-Agnostic)"]
            glassbox["Glassbox Models\n(Inherently Interpretable)"]
            greybox["Greybox Explainers\n(Model-Specific)"]
            dataExp["Data Explainers"]
            perfExp["Performance Explainers"]
        end
        
        subgraph "Provider System"
            visualizeProviders["Visualization Providers"]
            computeProviders["Compute Providers"]
        end
        
        core --> blackbox
        core --> glassbox
        core --> greybox
        core --> dataExp
        core --> perfExp
        core --> visualizeProviders
        core --> computeProviders
    end
```

Sources: [python/interpret-core/setup.py:222-239](), [CHANGELOG.md:425-431]()

## Entry Points for Extensions

InterpretML uses Python's setuptools entry points to discover and register extensions. There are six main entry points:

| Entry Point | Purpose | Example |
|-------------|---------|---------|
| `interpret_ext_blackbox` | Model-agnostic explainers | SHAP, LIME |
| `interpret_ext_glassbox` | Inherently interpretable models | EBM, Linear models |
| `interpret_ext_greybox` | Model-specific explainers | TreeInterpreter |
| `interpret_ext_data` | Data explanation methods | Feature analysis |
| `interpret_ext_perf` | Performance explanation methods | Error analysis |
| `interpret_ext_provider` | Visualization providers | Custom dashboards |

Sources: [python/interpret-core/setup.py:222-239]()

## Creating a Custom Explainer

To create a custom explainer, you need to implement the appropriate interface and register it through the entry point system.

```mermaid
classDiagram
    class ExplanationMixin {
        +name: str
        +explanation_type: str
        +data(key)
        +visualize(key)
    }
    
    class BaseExplainer {
        +__init__()
        +explain_local()
        +explain_global()
    }
    
    class CustomBlackboxExplainer {
        +__init__()
        +explain_local()
        +explain_global()
        +_explain_local_impl()
        +_explain_global_impl()
    }
    
    ExplanationMixin <|-- BaseExplainer
    BaseExplainer <|-- CustomBlackboxExplainer
```

### Implementation Steps

1. Create a new Python class that inherits from the appropriate base explainer
2. Implement required methods (like `explain_local` and `explain_global`)
3. Return properly formatted explanation objects
4. Register your explainer in your package's `setup.py`

### Registering Your Explainer

In your package's `setup.py`, add an entry point:

```python
setup(
    # ... other package information
    entry_points={
        "interpret_ext_blackbox": [
            "MyCustomExplainer = mypackage.explainers:MyCustomExplainer"
        ],
    },
)
```

Sources: [python/interpret-core/setup.py:222-239](), [python/interpret-core/interpret/api/templates.py:7-168]()

## Creating Custom Visualizations

InterpretML uses Plotly for visualizations. You can extend the visualization system by:

1. Creating new plotting functions that return Plotly figures
2. Using the `FeatureValueExplanation` template for standardized explanation objects
3. Implementing a custom visualization provider

```mermaid
flowchart LR
    subgraph "Custom Visualization Flow"
        direction TB
        
        explainer["Custom Explainer"]
        expObj["Explanation Object"]
        vizMethod["visualize() Method"]
        plotly["Plotly Figure"]
        provider["Visualization Provider"]
        display["Web/Notebook Display"]
        
        explainer --> expObj
        expObj --> vizMethod
        vizMethod --> plotly
        plotly --> provider
        provider --> display
    end
```

### Creating Plotting Functions

Custom visualizations can be created by implementing new plotting functions that:
- Accept a standardized data dictionary
- Return a Plotly figure object
- Support appropriate interactivity and formatting

### Using the Template System

The `FeatureValueExplanation` class can be extended or used directly:

```python
from interpret.api.templates import FeatureValueExplanation

explanation = FeatureValueExplanation(
    explanation_type="my_custom_type",
    internal_obj={
        "overall": {...},  # Global data
        "specific": {...}   # Local data
    },
    feature_names=["feature1", "feature2", ...],
    feature_types=["continuous", "nominal", ...],
    name="My Custom Explanation"
)
```

Sources: [python/interpret-core/interpret/api/templates.py:7-168](), [python/interpret-core/interpret/visual/plot.py:19-875]()

## Creating Custom Visualization Providers

You can extend how visualizations are displayed by creating a custom visualization provider:

```mermaid
classDiagram
    class VisualizeProvider {
        +render(explanation)
        +render_html(explanation)
    }
    
    class CustomVisualizeProvider {
        +render(explanation)
        +render_html(explanation)
        +custom_render_method()
    }
    
    VisualizeProvider <|-- CustomVisualizeProvider
```

### Implementing a Provider

1. Create a class that inherits from `VisualizeProvider`
2. Implement the required methods (`render` and `render_html`)
3. Register your provider via the entry point system

```python
from interpret.provider._visualize import VisualizeProvider

class MyCustomProvider(VisualizeProvider):
    def render(self, explanation, key=None, **kwargs):
        # Custom rendering logic
        pass
        
    def render_html(self, explanation, key=None, **kwargs):
        # Generate HTML for the explanation
        return html_string
```

### Registering Your Provider

```python
setup(
    # ... other package information
    entry_points={
        "interpret_ext_provider": [
            "MyCustomProvider = mypackage.providers:MyCustomProvider"
        ],
    },
)
```

Sources: [python/interpret-core/interpret/provider/__init__.py:1-11]()

## Working with JavaScript Visualizations

InterpretML uses a JavaScript layer for interactive visualizations. If you need to create custom interactive visualizations, you'll need to:

1. Create JavaScript components in the `shared/vis` directory
2. Build the components using webpack
3. Ensure the JS bundle is included in the package

```mermaid
flowchart TB
    subgraph "Visualization Build System"
        direction LR
        
        jsCode["JavaScript Component Code"]
        webpack["Webpack Build Process"]
        bundle["interpret-inline.js Bundle"]
        pythonPackage["Python Package"]
        
        jsCode --> webpack
        webpack --> bundle
        bundle --> pythonPackage
    end
```

### Building JavaScript Components

The JavaScript build system uses:
- React for component-based UI
- Plotly.js for interactive charts
- Webpack for bundling

To build the JS components:
```
cd shared/vis
npm install
npm run build-prod
```

Sources: [shared/vis/package.json:1-51](), [python/interpret-core/setup.py:82-110]()

## Creating Custom Compute Providers

InterpretML allows you to customize how computation is handled through compute providers:

```mermaid
classDiagram
    class ComputeProvider {
        +parallel(func, items)
    }
    
    class JobLibProvider {
        +parallel(func, items)
    }
    
    class CustomComputeProvider {
        +parallel(func, items)
        +custom_method()
    }
    
    ComputeProvider <|-- JobLibProvider
    ComputeProvider <|-- CustomComputeProvider
```

To implement a custom compute provider:

1. Create a class that inherits from `ComputeProvider`
2. Implement the `parallel` method
3. Register your provider through the entry point system

Sources: [python/interpret-core/interpret/provider/__init__.py:1-11]()

## Extension Examples

### Example: Custom Blackbox Explainer

```python
from interpret.api.base import ExplainerMixin
from interpret.api.templates import FeatureValueExplanation

class MyCustomExplainer(ExplainerMixin):
    """A custom blackbox explainer."""
    
    def __init__(self, model, data):
        self.model = model
        self.data = data
        
    def explain_local(self, X):
        # Implement local explanation logic
        internal_obj = {
            "overall": None,
            "specific": your_explanation_data
        }
        
        return FeatureValueExplanation(
            explanation_type="local",
            internal_obj=internal_obj,
            feature_names=self.feature_names,
            feature_types=self.feature_types,
            name="My Custom Local Explanation"
        )
```

### Example: Registration in setup.py

```python
setup(
    name="my-interpret-extension",
    version="0.1.0",
    # ...
    entry_points={
        "interpret_ext_blackbox": [
            "MyCustomExplainer = my_package.explainers:MyCustomExplainer"
        ],
        "interpret_ext_provider": [
            "MyCustomProvider = my_package.providers:MyCustomProvider"
        ],
    },
)
```

Sources: [python/interpret-core/setup.py:222-239](), [python/interpret/setup.py:16-53]()

## Unifying Predictions Across Models

When implementing explainers, it's important to handle different model types consistently. InterpretML provides utilities to unify prediction functions:

```python
from interpret.utils._unify_predict import unify_predict_fn, determine_classes

# Convert the model to a standardized prediction function
model, n_classes, classes = determine_classes(model, X, n_samples)
predict_fn = unify_predict_fn(model, X, class_idx)
```

This utility helps handle:
- Classifiers vs. regressors
- Single-class vs. multi-class
- Pandas DataFrame inputs
- Consistent prediction interface

Sources: [python/interpret-core/interpret/utils/_unify_predict.py:22-149]()

## Best Practices

When extending InterpretML, follow these best practices:

1. **Consistent Interfaces**: Follow the existing patterns for explainers and visualizations
2. **Proper Documentation**: Document your extensions thoroughly
3. **Type Annotations**: Use type hints to make your code more maintainable
4. **Testing**: Write tests to verify that your extensions work correctly
5. **Version Compatibility**: Note the version of InterpretML your extension is compatible with

## Conclusion

InterpretML provides a flexible extension system that allows you to add custom explainers, visualizations, and compute providers. By following the patterns established in the framework, you can create extensions that integrate seamlessly with the rest of the ecosystem.

For more information on the InterpretML system architecture, see [System Architecture](#2).