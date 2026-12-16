<!-- source: DeepWiki mcp.deepwiki.com · repo paperswithbacktest/awesome-systematic-trading · page 4 Development Setup · fetched 2026-11-12 -->

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This page provides instructions for setting up a development environment to work with the awesome-systematic-trading repository. For information about the implemented trading strategies, see [Example Strategy Implementations](#3).

## Environment Overview

The repository uses a standard Python development environment with VSCode as the recommended IDE and Miniconda for Python package management.

### Development Environment Architecture

```mermaid
graph TD
    Dev["Development Environment"] --> Git["Git"]
    Dev --> Python["Python (Miniconda)"]
    Dev --> VSCode["Visual Studio Code"]
    
    VSCode --> Extensions["VSCode Extensions"]
    Extensions --> PythonExt["Python Extension"]
    Extensions --> JupyterExt["Jupyter Extension"]
    
    VSCode --> Config["VSCode Configuration"]
    Config --> Settings["settings.json"]
    Config --> Launch["launch.json"]
    
    Python --> CondaEnv["Conda Environment"]
    CondaEnv --> Packages["Required Packages"]
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Prerequisites

Before setting up the development environment, ensure you have the following components installed:

| Component | Purpose | 
|-----------|---------|
| Git | Version control and repository management |
| Miniconda | Python distribution and package management |
| VSCode | Integrated development environment (IDE) |

## Python Environment Setup

The repository is configured to use Miniconda as the Python distribution:

1. **Install Miniconda**
2. **Create and activate a conda environment**:
   ```bash
   # Clone the repository
   git clone https://github.com/paperswithbacktest/awesome-systematic-trading.git
   cd awesome-systematic-trading
   
   # Create a conda environment
   conda create -n systrade python=3.8
   
   # Activate the environment
   conda activate systrade
   ```

Sources: [.vscode/settings.json:3]()

## VSCode Configuration

The repository includes VSCode configuration files that facilitate seamless development:

### Configuration Components

```mermaid
graph TD
    VSCode["VSCode Configuration"] --> Settings["settings.json"]
    VSCode --> Launch["launch.json"]
    
    Settings --> FormatOnSave["editor.formatOnSave: true"]
    Settings --> PythonPath["python.defaultInterpreterPath: ${env:HOME}/miniconda3/bin/python"]
    
    Launch --> DebugConfig["Debug Configuration"]
    DebugConfig --> PythonDebug["debugpy"]
    DebugConfig --> CurrentFile["program: ${file}"]
    DebugConfig --> Interpreter["python: ${env:HOME}/miniconda3/bin/python"]
    DebugConfig --> ThirdPartyCode["justMyCode: false"]
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

### settings.json

The repository includes the following VSCode settings:

- `editor.formatOnSave`: Set to `true` to enable automatic code formatting when saving files
- `python.defaultInterpreterPath`: Points to the Miniconda Python interpreter at `${env:HOME}/miniconda3/bin/python`

### launch.json

The debugging configuration includes:

- Configuration name: "Current file"
- Debugger type: `debugpy`
- Program to debug: The currently open file (`${file}`)
- Console: Integrated Terminal
- Python interpreter path: `${env:HOME}/miniconda3/bin/python`
- `justMyCode`: Set to `false` to allow stepping into third-party library code

To apply these configurations:

1. **Install required VSCode extensions**:
   - Python extension
   - Jupyter extension (if working with notebooks)

2. **Select the Python interpreter**:
   - Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on macOS)
   - Type "Python: Select Interpreter"
   - Select the interpreter from your conda environment

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Development Workflow

### Workflow Diagram

```mermaid
graph TD
    Start["Start Development"] --> Clone["Clone Repository"]
    Clone --> Setup["Set Up Python Environment"]
    Setup --> OpenVSCode["Open in VSCode"]
    OpenVSCode --> SelectPython["Select Python Interpreter"]
    SelectPython --> Develop["Develop/Modify Code"]
    Develop --> RunDebug["Run/Debug Code"]
    RunDebug --> ViewResults["View Results"]
    ViewResults --> Develop
```

### Steps:

1. **Clone the repository**:
   ```bash
   git clone https://github.com/paperswithbacktest/awesome-systematic-trading.git
   cd awesome-systematic-trading
   ```

2. **Set up the Python environment**:
   ```bash
   conda create -n systrade python=3.8
   conda activate systrade
   ```

3. **Run and debug code**:
   - Open the file you want to run
   - Press F5 or use the Run and Debug panel in VSCode
   - Select the "Current file" configuration

Sources: [.vscode/launch.json:1-15]()

## Code-Repository Integration

This diagram illustrates how the development setup components connect to the actual code files in the repository:

```mermaid
graph TD
    Setup["Development Setup"] --> Git["Git Repository"]
    Setup --> Miniconda["Miniconda Python"]
    Setup --> VSCode["VSCode IDE"]
    
    Git --> RepoStructure["Repository Structure"]
    RepoStructure --> README["README.md"]
    RepoStructure --> Static["static/"]
    Static --> Strategies["strategies/"]
    
    VSCode --> VSCodeConfig["VSCode Configuration"]
    VSCodeConfig --> SettingsJson[".vscode/settings.json"]
    VSCodeConfig --> LaunchJson[".vscode/launch.json"]
    
    Miniconda --> CondaEnv["Conda Environment"]
    CondaEnv --> Packages["Required Packages"]
    
    Strategies --> Strategy1["FEDModel.py"]
    Strategies --> Strategy2["ForexCarryTrade.py"]
    Strategies --> Strategy3["ValueFactorCAPEEffect.py"]
    
    LaunchJson --> DebugSettings["Debug Settings"]
    DebugSettings --> Debugpy["debugpy"]
    DebugSettings --> CurrentFile["${file}"]
    
    DebugSettings --> |"Debug"| Strategy1
```

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

## Running Strategy Examples

The repository contains several trading strategy implementations that can be run and debugged:

```mermaid
graph TD
    Repo["awesome-systematic-trading"] --> Static["static/"]
    Static --> Strategies["strategies/"]
    
    Strategies --> FedModel["FEDModel"]
    Strategies --> ForexCarry["ForexCarryTrade"]
    Strategies --> ValueFactor["ValueFactorCAPEEffect"]
    Strategies --> CrudeOil["CrudeOilPredictsEquity"]
    Strategies --> ValueMomentum["ValueandMomentumFactors"]
    Strategies --> AssetClass["AssetClassTrendFollowing"]
    Strategies --> FSScore["CombiningFSCOREShortTerm"]
    Strategies --> PairedSwitching["PairedSwitching"]
    
    VSCode["VSCode with Debugger"] --> |"Debug"| Strategies
```

To run a strategy:

1. Navigate to the strategy file in the `static/strategies/` directory
2. Open the file in VSCode
3. Press F5 to run with the debugger
4. Observe the results in the debug console

## Required Packages

The repository may require several Python packages for systematic trading implementations:

| Package | Purpose |
|---------|---------|
| pandas | Data manipulation and analysis |
| numpy | Numerical computations |
| matplotlib | Data visualization |
| scikit-learn | Machine learning algorithms |
| pyfolio | Portfolio and risk analytics |
| ta-lib | Technical analysis indicators |
| quantstats | Portfolio analytics |
| backtrader | Backtesting framework |

## Cross-Platform Considerations

The repository supports multiple operating systems:

- **macOS**: The `.gitignore` file includes `.DS_Store`, a macOS-specific file
- **Windows/Linux**: The VSCode configuration uses environment variables to handle path differences

Sources: [.gitignore:1]()

## Troubleshooting

Common issues and solutions:

| Issue | Solution |
|-------|----------|
| Python interpreter not found | Ensure Miniconda is installed and the path in `settings.json` matches your system |
| Missing packages | Install required packages with `conda install package_name` or `pip install package_name` |
| Debugging not working | Verify the debug configuration in `launch.json` and ensure debugpy is installed |
| Git issues | Check that Git is properly installed and configured |

Sources: [.vscode/settings.json:1-4](), [.vscode/launch.json:1-15]()

---

