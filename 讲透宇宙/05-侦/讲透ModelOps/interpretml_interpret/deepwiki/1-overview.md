<!-- source: DeepWiki mcp.deepwiki.com · repo interpretml/interpret · page 1 Overview · fetched 2026-11-28 -->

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

