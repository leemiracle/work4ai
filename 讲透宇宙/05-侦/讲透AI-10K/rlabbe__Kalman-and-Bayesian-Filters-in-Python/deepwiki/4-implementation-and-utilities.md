<!-- source: DeepWiki mcp.deepwiki.com · repo rlabbe/Kalman-and-Bayesian-Filters-in-Python · page 4 Implementation and Utilities · fetched 2026-11-19 -->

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

