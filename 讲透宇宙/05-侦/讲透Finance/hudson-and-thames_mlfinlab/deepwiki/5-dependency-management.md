<!-- source: DeepWiki mcp.deepwiki.com · repo hudson-and-thames/mlfinlab · page 5 Dependency Management · fetched 2026-11-12 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/requirements.txt](docs/source/requirements.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document explains how dependencies are managed in the MLFinLab repository, detailing the requirements files and version constraint strategies used to maintain compatibility between packages. It covers both production and development dependencies, version management approaches, and best practices for dependency resolution when working with the codebase.

For information about the overall system architecture that these dependencies support, see [System Architecture](#2).

## Overview of Dependency Structure

MLFinLab uses a two-tiered approach to dependency management, separating production dependencies required for the library's functionality from development dependencies used for testing, documentation, and code quality.

```mermaid
flowchart TD
    subgraph "MLFinLab Dependencies"
        subgraph "Production Dependencies"
            direction TB
            DP["Data Processing
            numpy, pandas, scipy, statsmodels"] --> 
            ML["Machine Learning
            scikit-learn, tensorflow, POT"] --> 
            VIZ["Visualization
            matplotlib, dash, dash-cytoscape, 
            dash-bootstrap-components, jupyter-dash"]
            
            DP --> PERF["Performance Optimization
            cython, numba, joblib"]
            DP --> NET["Network Analysis
            networkx"]
            NET --> VIZ
            PERF --> ML
            
            UTILS["Utilities
            analytics-python, getmac, decorator"]
        end
        
        subgraph "Development Dependencies"
            direction TB
            TEST["Testing & Quality
            codecov, coverage, pylint"] -->
            DOC["Documentation
            sphinx, sphinx-themes, releases"]
            
            VER["Version Management
            bump2version, bumpversion"]
        end
    end
```

Sources: [requirements.txt:1-31](), [docs/source/requirements.txt:1-32]()

## Requirements Files

MLFinLab maintains two separate requirements files to manage dependencies:

1. **Root requirements file** (`requirements.txt`): Primary dependency specifications with version ranges
2. **Documentation requirements file** (`docs/source/requirements.txt`): Exact versions for documentation building

### Comparison of Requirements Files

| Feature | Root requirements.txt | docs/source/requirements.txt |
|---------|----------------------|------------------------------|
| Version constraints | Mostly minimum versions (>=) | Exact versions (==) |
| Purpose | General library usage and development | Documentation building |
| Dependency coverage | Production and development | Production and documentation-specific |
| Version range approach | Flexible with some upper bounds | Strictly pinned versions |

Sources: [requirements.txt:1-31](), [docs/source/requirements.txt:1-32]()

## Version Constraint Strategies

MLFinLab employs different version constraint strategies depending on the dependency type and its role in the system.

```mermaid
flowchart TD
    subgraph "Version Constraint Strategies"
        direction LR
        MIN["Minimum Version (>=)
        numpy>=0.16.0
        pandas>=1.0.0"] -->|"Used for most libraries"| COMPAT["Ensures compatibility 
        with newer versions"]
        
        RANGE["Version Range
        networkx>=2.2, <2.6
        decorator>=4.0.0, <5.0.0"] -->|"Used for libraries with 
        breaking changes"| STABLE["Maintains stability
        by avoiding incompatible versions"]
        
        EXACT["Exact Version (==)
        numpy==1.18.5
        pandas==1.1.5"] -->|"Used in documentation builds"| REPRO["Ensures reproducible
        documentation environment"]
    end
```

Sources: [requirements.txt:2-20](), [docs/source/requirements.txt:2-19]()

## Production Dependencies

The production dependencies in MLFinLab can be categorized into several functional groups:

### Data Processing Libraries

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| numpy | >=0.16.0 | Numerical computation and array operations |
| pandas | >=1.0.0 | Data manipulation and analysis |
| scipy | >=1.2.0 | Scientific computing and advanced algorithms |
| statsmodels | >=0.9.0 | Statistical models and hypothesis testing |

### Machine Learning Libraries

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| scikit-learn | >=0.20.0 | Traditional machine learning algorithms |
| tensorflow | >=2.0.0 | Deep learning capabilities |
| POT | >=0.7.0 | Python Optimal Transport for optimization problems |

### Visualization Libraries

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| matplotlib | >=3.0.0 | Basic plotting and visualization |
| dash | >=1.0.0 | Interactive web dashboards |
| dash-cytoscape | >=0.1.0 | Network and graph visualizations |
| dash-bootstrap-components | >=0.10.0 | Styled UI components |
| jupyter-dash | >=0.2.0 | Dash integration with Jupyter notebooks |

### Performance Optimization

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| cython | >=0.29 | C-level performance for critical code sections |
| numba | >=0.40.0 | JIT compilation of performance-critical functions |
| joblib | >=1.0.0 | Parallel computing and efficient caching |

### Network Analysis

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| networkx | >=2.2, <2.6 | Creating, manipulating, and studying complex networks |

### Utilities

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| decorator | >=4.0.0, <5.0.0 | Function decorator utilities |
| analytics-python | >=1.2.7 | Analytics tracking |
| getmac | >=0.8.0 | MAC address retrieval |

Sources: [requirements.txt:2-20](), [docs/source/requirements.txt:2-19]()

## Development Dependencies

Development dependencies facilitate testing, documentation, code quality, and release management:

### Testing and Code Quality

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| codecov | ==2.1.11 | Code coverage reporting |
| coverage | ==5.4 | Code coverage measurement |
| pylint | ==2.6.0 | Code linting and style checking |

### Documentation

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| sphinx | ==3.4.3 | Documentation generation |
| hudsonthames-sphinx-theme | ==0.1.5 | Custom Sphinx theme |
| sphinx-rtd-theme | ==0.5.2 | Read the Docs theme for Sphinx |
| releases | ==1.6.3 | Release notes management |

### Version Management

| Library | Version Constraint | Purpose |
|---------|-------------------|---------|
| bump2version | ==1.0.1 | Version number management |
| bumpversion | ==0.6.0 | Alternative/complementary version tool |

Sources: [requirements.txt:23-30](), [docs/source/requirements.txt:22-31]()

## Dependency Resolution Process

The following diagram illustrates how dependencies are resolved when working with MLFinLab:

```mermaid
flowchart TD
    START["Start MLFinLab Installation"] --> INSTALL["pip install -r requirements.txt"]
    INSTALL --> CHECK{"Package conflict?"}
    CHECK -->|"Yes"| RESOLUTION["Resolve Conflicts:
    1. Check version constraints
    2. Install compatible versions"]
    RESOLUTION --> CHECK
    
    CHECK -->|"No"| PROD["Production Dependencies Installed"]
    
    PROD --> DEV{"Need development 
    environment?"}
    DEV -->|"Yes"| DEVDEPS["Install Development Dependencies"]
    DEV -->|"No"| END["Ready to use MLFinLab"]
    
    DEVDEPS --> DOCS{"Building 
    documentation?"}
    DOCS -->|"Yes"| DOCSREQ["pip install -r docs/source/requirements.txt"]
    DOCS -->|"No"| END
    DOCSREQ --> END
```

Sources: [requirements.txt:1-31](), [docs/source/requirements.txt:1-32]()

## Version Constraints Analysis

### Libraries with Specific Version Bounds

Some libraries in MLFinLab have both lower and upper version bounds to prevent compatibility issues:

1. **networkx** (`>=2.2, <2.6`): 
   - Constrains to versions before 2.6 which may contain breaking changes affecting MLFinLab's network analysis functionality

2. **decorator** (`>=4.0.0, <5.0.0`):
   - Limits to versions before 5.0.0 which introduced API changes

This approach balances allowing bug fixes and minor improvements while preventing breaking changes.

### Development Dependencies Pinning

Development dependencies are strictly pinned to exact versions to ensure:

1. Consistent code quality checks across all developers
2. Reliable documentation building
3. Predictable test execution

Sources: [requirements.txt:11-18](), [docs/source/requirements.txt:22-31]()

## Best Practices for MLFinLab Dependency Management

1. **Installation Order**:
   - Install production dependencies first
   - Add development dependencies as needed

2. **Virtual Environment Usage**:
   - Always use virtual environments to isolate MLFinLab dependencies

3. **Dependency Conflicts Resolution**:
   - Check version constraints in both requirements files
   - Prioritize the stricter constraint when conflicts occur

4. **Documentation Building**:
   - Use the documentation requirements file for consistent docs generation

5. **Upgrading Dependencies**:
   - Test thoroughly when upgrading dependencies, especially those with version ranges
   - Check for compatibility with core functionality in data processing and machine learning components

Sources: [requirements.txt:1-31](), [docs/source/requirements.txt:1-32]()

## Relationship to System Architecture

The dependency structure directly maps to the MLFinLab system architecture, with each major component supported by specific libraries:

```mermaid
flowchart TD
    subgraph "MLFinLab System"
        direction TB
        subgraph "Data Processing Layer"
            direction LR
            PD["pandas (>=1.0.0)"] <--> NP["numpy (>=0.16.0)"]
            PD <--> SC["scipy (>=1.2.0)"]
            SC <--> SM["statsmodels (>=0.9.0)"]
        end
        
        subgraph "Machine Learning Layer"
            direction LR
            SKL["scikit-learn (>=0.20.0)"]
            TF["tensorflow (>=2.0.0)"]
            PT["POT (>=0.7.0)"]
        end
        
        subgraph "Optimization Layer"
            direction LR
            CY["cython (>=0.29)"]
            NB["numba (>=0.40.0)"]
            JB["joblib (>=1.0.0)"]
        end
        
        subgraph "Visualization Layer"
            direction LR
            MPL["matplotlib (>=3.0.0)"]
            DASH["dash (>=1.0.0)"]
            DASHC["dash-cytoscape (>=0.1.0)"]
            DASHB["dash-bootstrap-components (>=0.10.0)"]
            JDASH["jupyter-dash (>=0.2.0)"]
        end
        
        subgraph "Network Analysis"
            NX["networkx (>=2.2, <2.6)"]
        end
        
        subgraph "Analytics & Utilities"
            AN["analytics-python (>=1.2.7)"]
            GM["getmac (>=0.8.0)"]
            DEC["decorator (>=4.0.0, <5.0.0)"]
        end
        
        "Data Processing Layer" --> "Machine Learning Layer"
        "Data Processing Layer" --> "Network Analysis"
        "Optimization Layer" --> "Machine Learning Layer"
        "Machine Learning Layer" --> "Visualization Layer"
        "Network Analysis" --> "Visualization Layer"
    end
```

Sources: [requirements.txt:2-20](), [docs/source/requirements.txt:2-19]()

## Summary

MLFinLab's dependency management employs a dual strategy with flexible version ranges for production dependencies and pinned versions for development tools. This approach balances flexibility with stability, ensuring that the library can incorporate improvements from its dependencies while maintaining compatibility. The two requirements files serve different purposes: general usage/development and documentation building, respectively.

Key dependencies are organized into functional groups that align with the system's architecture, from data processing and machine learning to visualization and optimization. Libraries with specific version bounds (networkx, decorator) are managed carefully to prevent breaking changes from affecting the system's functionality.