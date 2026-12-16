<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 9 Installation and Requirements · fetched 2026-11-19 -->

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page documents the installation process and requirements for the ML-From-Scratch library. It provides detailed instructions for setting up the environment needed to run the machine learning algorithm implementations. For information about the codebase structure and implemented algorithms, see [Overview](#1).

## System Requirements

ML-From-Scratch is implemented in Python with minimal system requirements, focusing on educational clarity rather than computational performance.

| Requirement | Details |
|-------------|---------|
| Python | Python 3.6 or higher |
| Package Manager | pip (Python package installer) |
| Version Control | Git (for cloning the repository) |

## Dependencies

The library relies on several Python packages listed in the requirements.txt file.

| Dependency | Purpose |
|------------|---------|
| numpy | Core numerical computations and array operations |
| matplotlib | Data visualization and plotting |
| sklearn | Dataset loading and utility functions |
| pandas | Data manipulation and analysis |
| cvxopt | Convex optimization (primarily for SVM implementation) |
| scipy | Scientific computing and optimization algorithms |
| progressbar33 | Progress bar visualization during training |
| terminaltables | Terminal-based table formatting for model summaries |
| gym | OpenAI Gym for reinforcement learning environments |

Additionally, the setup file specifies minimum versions for some core dependencies:
- numpy >= 1.10
- scipy >= 0.17

Sources: [requirements.txt:1-10](), [setup.py:27]()

## Installation Process

### Installation Workflow

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"From GitHub Repository"| C["git clone repository"]
    B -->|"Using setup.py"| D["python setup.py install"]
    C --> E["cd ML-From-Scratch"]
    E --> D
    D --> F["Dependencies Auto-Installed"]
    F --> G["Verify Installation"]
    G --> H["Run Example Script"]
    H -->|"Success"| I["Installation Complete"]
    H -->|"Error"| J["Troubleshooting"]
```

Sources: [README.md:31-34](), [setup.py:16-29]()

### Method 1: Direct Installation from GitHub

The recommended installation method as specified in the README.md file:

```bash
git clone https://github.com/eriklindernoren/ML-From-Scratch
cd ML-From-Scratch
python setup.py install
```

This approach ensures you have the complete codebase including all example files and documentation.

Sources: [README.md:31-34]()

### Method 2: Installation Using setup.py

The repository includes a standard `setup.py` file that handles dependency management and package installation. The package is named `mlfromscratch` with version `0.0.4`.

```python
python setup.py install
```

This command reads the dependencies from `requirements.txt` and installs them automatically.

Sources: [setup.py:5](), [setup.py:10-14](), [setup.py:16-29]()

## Dependency Management

The repository uses a standard requirements.txt file for dependency management. Dependencies are automatically installed during the setup process, but can also be installed manually:

```bash
pip install -r requirements.txt
```

Sources: [requirements.txt:1-10](), [setup.py:10-14]()

## Package Architecture and Dependencies

```mermaid
flowchart TD
    subgraph "ML-From-Scratch Package"
        ML["mlfromscratch (v0.0.4)"]
        ML --> SL["supervised_learning"]
        ML --> UL["unsupervised_learning"]
        ML --> RL["reinforcement_learning"]
        ML --> DL["deep_learning"]
        ML --> EX["examples"]
    end
    
    subgraph "Dependencies Relationships"
        numpy["numpy >= 1.10"] --> |"Core numerics"| ML
        scipy["scipy >= 0.17"] --> |"Scientific computing"| ML
        matplotlib --> |"Visualization"| EX
        sklearn --> |"Utility functions"| ML
        pandas --> |"Data handling"| ML
        cvxopt --> |"Used by"| SVM["support_vector_machine.py"]
        gym --> |"Used by"| DQN["deep_q_network.py"]
        progressbar33 --> |"Training progress"| ML
        terminaltables --> |"Model summaries"| ML
    end
    
    SVM --> SL
    DQN --> RL
```

Sources: [setup.py:5-29](), [requirements.txt:1-10]()

## Verifying Installation

To verify that your installation was successful, you can run one of the example scripts:

```bash
python mlfromscratch/examples/polynomial_regression.py
```

A successful installation will execute the script and generate a polynomial regression visualization fitting temperature data.

Sources: [README.md:36-38]()

## Algorithm-Specific Dependencies

Different algorithms in ML-From-Scratch utilize different dependencies:

| Algorithm/Feature | Key Dependency | File Path |
|-------------------|----------------|-----------|
| Support Vector Machine | cvxopt | mlfromscratch/supervised_learning/support_vector_machine.py |
| Deep Q-Network | gym | mlfromscratch/reinforcement_learning/deep_q_network.py |
| Visualizations | matplotlib | Various example files |
| Model Summary Display | terminaltables | Various model implementations |
| Progress Tracking | progressbar33 | Various training implementations |

Sources: [requirements.txt:1-10]()

## Troubleshooting

### Common Installation Issues

| Issue | Error Message | Solution |
|-------|--------------|----------|
| Missing Dependencies | `ImportError: No module named X` | Install the missing dependency: `pip install X` |
| Version Conflicts | `X requires Y>=Z but you have Y==W` | Update the conflicting dependency: `pip install --upgrade Y` |
| Permission Issues | `Permission denied` | Use appropriate permissions: `sudo python setup.py install` (Linux/Mac) or run as administrator (Windows) |
| Python Version | Syntax errors or unexpected behavior | Ensure Python 3.6+ is being used |

Sources: [setup.py:27]()

## Conclusion

The ML-From-Scratch library is designed to be lightweight and educational, with straightforward installation requirements. Once installed, you can explore the various machine learning algorithms implemented from scratch. For details on the available algorithms and their usage, see [Core Architecture](#2).