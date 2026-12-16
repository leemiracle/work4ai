<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 7 Utilities and I/O · fetched 2026-11-13 -->

# Utilities and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/firedrake/utils/io.py](hydrogym/firedrake/utils/io.py)
- [hydrogym/firedrake/utils/modeling.py](hydrogym/firedrake/utils/modeling.py)
- [hydrogym/firedrake/utils/utils.py](hydrogym/firedrake/utils/utils.py)
- [notebooks/flow-config.ipynb](notebooks/flow-config.ipynb)
- [notebooks/overview.ipynb](notebooks/overview.ipynb)

</details>



This page documents the utility functions, callback systems, and I/O capabilities that support simulation workflows in HydroGym. These tools provide essential functionality for monitoring simulations, saving results, visualizing data, and managing computational resources during fluid dynamics computations.

For information about the core simulation framework and solver interfaces, see [Core Architecture](#2). For details about specific flow environments and their configurations, see [Flow Environments](#3).

## Callback System Architecture

HydroGym implements a flexible callback system that enables monitoring, logging, and data export during simulation execution. The system is built around the `CallbackBase` class and provides specialized implementations for different I/O tasks.

```mermaid
graph TB
    subgraph "Callback System"
        CallbackBase["CallbackBase"]
        ParaviewCallback["ParaviewCallback"]
        CheckpointCallback["CheckpointCallback"] 
        LogCallback["LogCallback"]
        SnapshotCallback["SnapshotCallback"]
        GenericCallback["GenericCallback"]
    end
    
    subgraph "Core Integration"
        PDEBase["PDEBase"]
        TransientSolver["TransientSolver"]
    end
    
    subgraph "Output Destinations"
        PVD["Paraview (.pvd)"]
        H5["HDF5 Checkpoints"]
        TXT["Text Logs"]
        NPY["NumPy Arrays"]
    end
    
    CallbackBase --> ParaviewCallback
    CallbackBase --> CheckpointCallback
    CallbackBase --> LogCallback
    CallbackBase --> SnapshotCallback
    CallbackBase --> GenericCallback
    
    PDEBase --> CallbackBase
    TransientSolver --> CallbackBase
    
    ParaviewCallback --> PVD
    CheckpointCallback --> H5
    LogCallback --> TXT
    SnapshotCallback --> NPY
```

**Core Callback Framework**

The `CallbackBase` class provides the fundamental interface for all callback implementations. Each callback can be configured with an execution interval and is called during simulation time steps.

Sources: [hydrogym/core:CallbackBase](), [hydrogym/firedrake/utils/io.py:12-33]()

## Visualization and Post-processing

HydroGym provides multiple pathways for visualizing simulation results, from real-time monitoring during execution to comprehensive post-processing workflows.

```mermaid
graph LR
    subgraph "Simulation Data"
        FlowState["Flow State (u, p)"]
        Vorticity["Computed Vorticity"]
        Forces["Lift/Drag Forces"]
    end
    
    subgraph "Visualization Tools"
        ParaviewCallback["ParaviewCallback"]
        FD_Plot["firedrake.plot"]
        Matplotlib["matplotlib"]
    end
    
    subgraph "Output Formats"
        PVD_Files["Paraview (.pvd)"]
        PNG_Plots["Static Plots (.png)"]
        Interactive["Interactive Plots"]
    end
    
    FlowState --> ParaviewCallback
    Vorticity --> ParaviewCallback
    Forces --> LogCallback
    
    ParaviewCallback --> PVD_Files
    FD_Plot --> PNG_Plots
    Matplotlib --> Interactive
    
    FlowState --> FD_Plot
    Vorticity --> Matplotlib
```

**Paraview Integration**

The `ParaviewCallback` class enables real-time export of simulation data to Paraview format, allowing for sophisticated 3D visualization and analysis of flow fields.

**Real-time Visualization**

HydroGym integrates with Firedrake's built-in plotting capabilities and matplotlib for generating plots during simulation execution, as demonstrated in the overview notebook.

Sources: [hydrogym/firedrake/utils/io.py:12-33](), [notebooks/overview.ipynb:108-111](), [notebooks/flow-config.ipynb:52-67]()

## Data Management and Checkpointing

The framework provides robust data management capabilities for saving simulation state, enabling restart functionality, and supporting analysis workflows.

```mermaid
graph TB
    subgraph "Checkpoint Types"
        CheckpointCallback["CheckpointCallback"]
        SnapshotCallback["SnapshotCallback"]
    end
    
    subgraph "Storage Formats"
        HDF5["HDF5 Files (.h5)"]
        NumPy["NumPy Arrays (.npy)"]
    end
    
    subgraph "Use Cases"
        Restart["Simulation Restart"]
        Analysis["Modal Analysis"]
        Postprocess["Post-processing"]
    end
    
    CheckpointCallback --> HDF5
    SnapshotCallback --> NumPy
    
    HDF5 --> Restart
    NumPy --> Analysis
    HDF5 --> Postprocess
```

**Checkpoint Management**

The `CheckpointCallback` provides comprehensive state saving with configurable intervals. Checkpoints can include mesh data and support both single-state and time-series storage modes.

**Snapshot Collection**

The `SnapshotCallback` specializes in collecting flow field snapshots for modal analysis and reduced-order modeling workflows. It efficiently stores velocity and pressure fields in formats suitable for analysis tools.

Sources: [hydrogym/firedrake/utils/io.py:35-53](), [hydrogym/firedrake/utils/io.py:85-111]()

## Parallel Computing Utilities

HydroGym includes utilities for managing parallel simulations and ensuring consistent behavior across distributed computing environments.

| Function | Purpose | Location |
|----------|---------|----------|
| `print()` | MPI-aware printing from rank 0 only | [hydrogym/firedrake/utils/utils.py:6-8]() |
| `is_rank_zero()` | Check if current process is rank 0 | [hydrogym/firedrake/utils/utils.py:11-13]() |
| `set_from_array()` | Set function values from array | [hydrogym/firedrake/utils/utils.py:16-18]() |
| `get_array()` | Extract array from function | [hydrogym/firedrake/utils/utils.py:21-24]() |
| `white_noise()` | Generate synchronized noise | [hydrogym/firedrake/utils/utils.py:27-48]() |

**MPI Communication**

The utility functions handle MPI communication patterns common in parallel simulations, ensuring consistent output and synchronized random number generation across processes.

**Array Conversion**

Helper functions facilitate conversion between Firedrake function objects and NumPy arrays, essential for interfacing with external analysis tools and machine learning frameworks.

Sources: [hydrogym/firedrake/utils/utils.py:1-49]()

## Matrix Conversion and Analysis Tools

The framework provides tools for converting between different matrix formats and extracting linearized system representations for stability analysis.

```mermaid
graph LR
    subgraph "Source Formats"
        PETSc["PETSc Matrices"]
        Firedrake["Firedrake Forms"]
    end
    
    subgraph "Conversion Tools"
        petsc_to_scipy["petsc_to_scipy()"]
        system_to_scipy["system_to_scipy()"]
        linearize["linearize()"]
    end
    
    subgraph "Target Formats"
        SciPy["SciPy Sparse"]
        NumPy["NumPy Arrays"]
        CSR["CSR Format"]
    end
    
    PETSc --> petsc_to_scipy
    Firedrake --> linearize
    
    petsc_to_scipy --> SciPy
    system_to_scipy --> NumPy
    linearize --> CSR
```

**Matrix Format Conversion**

The `petsc_to_scipy()` function converts PETSc matrices to SciPy sparse format, enabling integration with Python scientific computing ecosystems.

**System Linearization**

The `linearize()` function extracts linearized dynamics from flow configurations, producing system matrices suitable for stability analysis and control design.

**Snapshot Processing**

Tools for converting checkpoint files to NumPy arrays support modal analysis workflows and data export for external analysis tools.

Sources: [hydrogym/firedrake/utils/modeling.py:28-43](), [hydrogym/firedrake/utils/modeling.py:90-121](), [hydrogym/firedrake/utils/modeling.py:68-88]()

## Logging and Monitoring

The logging system provides configurable data collection and real-time monitoring capabilities for simulation diagnostics.

```mermaid
graph TB
    subgraph "Data Sources"
        Forces["Force Computation"]
        Residuals["Solver Residuals"]
        Custom["Custom Metrics"]
    end
    
    subgraph "LogCallback"
        Postprocess["postprocess()"]
        Format["print_fmt"]
        Storage["Data Array"]
    end
    
    subgraph "Output Options"
        Console["Console Output"]
        Files["Text Files"]
        Arrays["In-Memory Arrays"]
    end
    
    Forces --> Postprocess
    Residuals --> Postprocess
    Custom --> Postprocess
    
    Postprocess --> Storage
    Format --> Console
    Storage --> Files
    Storage --> Arrays
```

**Flexible Data Collection**

The `LogCallback` class accepts user-defined postprocessing functions to extract arbitrary quantities from simulation state, supporting custom monitoring and diagnostics workflows.

**Output Formatting**

Configurable formatting options support both human-readable console output and structured file formats for downstream analysis.

Sources: [hydrogym/firedrake/utils/io.py:55-83]()

---

