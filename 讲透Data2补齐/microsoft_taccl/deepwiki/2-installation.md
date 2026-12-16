<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 2 Installation · fetched 2026-11-22 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing TACCL (Tool for Algorithm Construction for Collectives). TACCL is a tool for generating efficient algorithms for collective communications on specific hardware configurations. This page covers the installation process and requirements.

For information about using TACCL after installation, please refer to the [Command-Line Interface](#4) documentation.

## System Requirements

TACCL has the following requirements:

- **Python**: Version 3.6 or later
- **Gurobi Optimizer**: Required for solving optimization problems during algorithm synthesis
- **Dependencies**: Several Python packages (see dependency list below)

Sources: [setup.py:23]()

## Installation Process

The installation of TACCL involves three main steps: setting up an environment, installing and configuring Gurobi, and installing TACCL itself.

### Installation Workflow

```mermaid
flowchart TD
    StartInstall["Start Installation"] --> SetupEnv["Setup Python Environment"]
    SetupEnv --> InstallGurobi["Install Gurobi"]
    InstallGurobi --> GurobiLicense["Obtain & Apply Gurobi License"]
    GurobiLicense --> InstallTACCL["Install TACCL Package"]
    InstallTACCL --> Verify["Verify Installation"]
    Verify --> EndInstall["Installation Complete"]
```

Sources: [README.md:15-26]()

### 1. Setting Up the Environment

We recommend using Anaconda to manage your Python environment for TACCL. This helps isolate dependencies and avoid conflicts.

```bash
# Create a new conda environment for TACCL
conda create -n taccl python=3.8
# Activate the environment
conda activate taccl
```

### 2. Installing Gurobi

TACCL uses Gurobi to solve optimization problems. Follow these steps:

1. Obtain a Gurobi license from the Gurobi website
2. Install Gurobi in your conda environment:

```bash
conda config --add channels http://conda.anaconda.org/gurobi
conda install -c conda-forge gurobi -y
# Replace with your actual Gurobi license activation command
```

Sources: [README.md:15-22]()

### 3. Installing TACCL

Once Gurobi is set up, install TACCL and its dependencies:

```bash
# Clone the repository (if needed)
git clone https://github.com/microsoft/taccl.git
cd taccl
# Install TACCL
pip install .
```

This will install TACCL along with all required dependencies listed in the setup.py file.

Sources: [README.md:23-26](), [setup.py:15-22]()

## TACCL Dependencies

The following table outlines the major dependencies of TACCL and their purposes:

| Dependency | Purpose |
|------------|---------|
| gurobipy | Optimization solver used for algorithm synthesis |
| z3-solver | SMT solver used for constraint solving |
| argcomplete | Command-line argument completion |
| lxml | XML processing for TACCL-EF format |
| numpy | Numerical computing for algorithm optimization |

```mermaid
graph TD
    TACCLApp["TACCL Application"]
    TACCLApp -->|"uses"| GurobiOpt["Gurobi Optimizer"]
    TACCLApp -->|"uses"| Z3Solver["Z3 Solver"]
    TACCLApp -->|"uses"| NumPyLib["NumPy"]
    TACCLApp -->|"uses"| LXMLLib["LXML Library"]
    TACCLApp -->|"uses"| ArgCompLib["ArgComplete"]
    
    subgraph "ExternalDependencies"
        GurobiOpt
        Z3Solver
        NumPyLib
        LXMLLib
        ArgCompLib
    end
    
    UserNode["User"] -->|"installs"| TACCLApp
    UserNode -->|"obtains license for"| GurobiOpt
```

Sources: [setup.py:15-22]()

## TACCL Installation Structure

The following diagram shows how the installation process connects to the TACCL codebase components:

```mermaid
graph TD
    SetupPy["setup.py"] -->|"defines dependencies"| Deps["Dependencies"]
    Deps -->|"includes"| Gurobi["gurobipy"]
    Deps -->|"includes"| Z3["z3-solver"]
    Deps -->|"includes"| Numpy["numpy"]
    Deps -->|"includes"| LXML["lxml"]
    Deps -->|"includes"| ArgComp["argcomplete"]
    
    SetupPy -->|"defines"| EntryPoint["taccl/__main__.py"]
    EntryPoint -->|"dispatches to"| CLICommands["CLI Commands"]
    CLICommands -->|"includes"| SolvePy["taccl/cli/solve.py"]
    CLICommands -->|"includes"| NcclizePy["taccl/cli/ncclize.py"]
    CLICommands -->|"includes"| CombinePy["taccl/cli/combine.py"]
    
    UserNode["User"] -->|"runs"| PipInstall["pip install ."]
    PipInstall -->|"executes"| SetupPy
```

Sources: [setup.py:6-24]()

## Verifying Installation

To verify that TACCL has been installed correctly, run a simple command:

```bash
taccl --help
```

You can also try running one of the examples provided in the repository:

```bash
cd taccl/examples
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This should generate an algorithm for Allgather on a DGX2 topology configuration.

Sources: [README.md:38-42]()

## Next Steps

After installing TACCL, you can:
- Learn about [Core Concepts](#3) to understand how TACCL works
- Check out the [Command-Line Interface](#4) for usage instructions
- Explore [Examples](#6) to see TACCL in action
- View [Input Formats](#5) to understand how to define topologies and sketches

## Troubleshooting

### Common Issues

1. **Gurobi License Issues**
   - Ensure you've correctly installed and activated your Gurobi license
   - Verify that the license is valid for your Gurobi version

2. **Dependency Conflicts**
   - If experiencing dependency conflicts, try installing TACCL in a fresh conda environment

3. **Python Version Compatibility**
   - TACCL requires Python 3.6 or later. If using an older version, you'll need to upgrade

4. **Installation Path Issues**
   - If the `taccl` command is not found after installation, check your PATH environment variable

Sources: [README.md:15-26](), [setup.py:23]()

---

