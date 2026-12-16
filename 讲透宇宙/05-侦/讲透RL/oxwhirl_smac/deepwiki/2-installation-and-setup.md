<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page guides you through the complete installation process for the SMAC (StarCraft Multi-Agent Challenge) environment. We'll cover everything you need to get started, including installing SMAC, setting up StarCraft II, downloading the required maps, and verifying your installation works correctly.

For information about using the environment after installation, see [Core Environment](#3).

## Prerequisites

Before installing SMAC, ensure you have:

- Python 3.6 or higher
- pip package manager (preferably the latest version)
- Sufficient disk space (approximately 5GB for StarCraft II)
- Internet connection for downloading StarCraft II and SMAC maps

## Installation Workflow

```mermaid
flowchart TD
    A["Install SMAC Package"] --> B["Install StarCraft II Game"]
    B --> C["Download & Install SMAC Maps"]
    C --> D["Set Environment Variables (if needed)"]
    D --> E["Test Installation"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [README.md:25-38](), [README.md:52-65](), [README.md:63-67](), [README.md:87-93]()

## Installing SMAC

There are three methods to install SMAC, depending on your needs:

### Method 1: Direct pip installation

For users who simply want to use SMAC:

```bash
pip install git+https://github.com/oxwhirl/smac.git
```

### Method 2: Clone and install

For users who want access to the source code:

```bash
git clone https://github.com/oxwhirl/smac.git
pip install -e smac/
```

### Method 3: Developer installation

For developers who want to extend or modify SMAC:

```bash
git clone https://github.com/oxwhirl/smac.git
cd smac
pip install -e ".[dev]"
pre-commit install
```

The developer installation includes additional tools for code formatting and linting.

Sources: [README.md:25-47](), [setup.py:21-28](), [.pre-commit-config.yaml:1-13]()

## Dependencies

SMAC relies on several dependencies that will be automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| protobuf | <3.21 | Protocol Buffers for SC2 API communication |
| pysc2 | >=3.0.0 | DeepMind's Python environment for StarCraft II |
| s2clientprotocol | >=4.10.1.75800.0 | StarCraft II client protocol |
| absl-py | >=0.1.0 | Google's Python library for flags |
| numpy | >=1.10 | Numerical computing library |
| pygame | >=2.0.0 | Graphics library used for rendering |

Sources: [setup.py:53-60]()

## Component Relationships

```mermaid
graph TD
    subgraph "User Installation"
        SC2["StarCraft II Game"]
        SMAC["SMAC Package"]
        Maps["SMAC Maps"]
        Deps["Python Dependencies"]
        
        SMAC --> Deps
        SC2 <--> SMAC
        Maps --> SC2
    end
    
    subgraph "Python Dependencies"
        pysc2["pysc2 ≥ 3.0.0"]
        s2protocol["s2clientprotocol ≥ 4.10.1"]
        protobuf["protobuf < 3.21"]
        numpy["numpy ≥ 1.10"]
        pygame["pygame ≥ 2.0.0"]
        absl["absl-py ≥ 0.1.0"]
    end
    
    SMAC -.- pysc2
    pysc2 -.- s2protocol
    s2protocol -.- protobuf
```

Sources: [setup.py:53-60](), [README.md:13-15]()

## Installing StarCraft II

SMAC is based on the full game of StarCraft II (versions ≥ 3.16.1). The installation process varies by operating system.

### Linux Installation

1. Download StarCraft II from Blizzard's repository: [https://github.com/Blizzard/s2client-proto#downloads](https://github.com/Blizzard/s2client-proto#downloads)
2. Extract the game to your preferred location (default: `~/StarCraftII/`)
3. If you install to a non-default location, set the environment variable:
   ```bash
   export SC2PATH=/path/to/StarCraftII
   ```

### MacOS/Windows Installation

1. Install StarCraft II from [Battle.net](https://battle.net)
2. The free [Starter Edition](http://battle.net/sc2/en/legacy-of-the-void/) is sufficient
3. If using the default install location, PySC2 will find the game automatically
4. Otherwise, set the environment variable:
   - Windows: `set SC2PATH=C:\path\to\StarCraftII`
   - MacOS: `export SC2PATH=/Applications/StarCraft II`

> **Important Note**: Pay attention to the version of StarCraft II used for your experiments. Performance is not always comparable between versions. The results in the original SMAC paper used SC2.4.6.2.69232, not SC2.4.10.

Sources: [README.md:52-61](), [README.md:8-9]()

## Directory Structure After Installation

```mermaid
graph TD
    Root["SC2PATH (e.g. ~/StarCraftII)"]
    Maps["Maps/"]
    SMAC_Maps["SMAC_Maps/"]
    SC2_Bin["Versions/"]
    
    Root --> Maps
    Root --> SC2_Bin
    Maps --> SMAC_Maps
    
    SMAC_Maps --> Map1["3m.SC2Map"]
    SMAC_Maps --> Map2["8m.SC2Map"]
    SMAC_Maps --> Map3["2s3z.SC2Map"]
    SMAC_Maps --> MapN["...other maps"]
```

Sources: [README.md:63-67]()

## Installing SMAC Maps

SMAC includes pre-configured combat scenarios with custom maps. These must be installed into your StarCraft II directory.

### Method 1: Download and extract

1. Download the [SMAC Maps](https://github.com/oxwhirl/smac/releases/download/v0.1-beta1/SMAC_Maps.zip)
2. Extract the downloaded ZIP file
3. Move or copy the extracted `SMAC_Maps` directory to your `$SC2PATH/Maps` directory

### Method 2: Copy from SMAC repository

If you installed SMAC via git clone:

1. Locate the SMAC maps in the repository: `smac/env/starcraft2/maps/SMAC_Maps`
2. Copy this directory to your `$SC2PATH/Maps` directory

### Verifying Available Maps

To see a list of all available SMAC maps, along with information about each scenario:

```bash
python -m smac.bin.map_list
```

This command displays map names, the number of ally and enemy units, and the episode limit for each map.

Sources: [README.md:63-75]()

## Testing Your Installation

To verify that SMAC, StarCraft II, and the maps are correctly installed:

```bash
python -m smac.examples.random_agents
```

This command runs a simple example where random agents control units in the "8m" scenario. If everything is installed correctly, you should see StarCraft II launch, and output in the console showing episodes running and rewards being calculated.

Sources: [README.md:87-93](), [README.md:151-188]()

## Troubleshooting Common Issues

### Environment Variable Not Set

**Issue**: SMAC cannot find StarCraft II installation
**Solution**: Set the `SC2PATH` environment variable to point to your StarCraft II installation directory

### Maps Not Found

**Issue**: Error about missing maps when running examples
**Solution**: Verify that the SMAC maps are correctly installed in `$SC2PATH/Maps/SMAC_Maps/`

### Dependencies Conflicts

**Issue**: Errors related to protobuf or other dependencies
**Solution**: Try upgrading pip and reinstalling with specific versions:
```bash
pip install --upgrade pip
pip install protobuf==3.20.0 pysc2>=3.0.0
```

### Python Version Compatibility

**Issue**: Errors related to Python version compatibility
**Solution**: SMAC works best with Python 3.6-3.8. Consider creating a dedicated virtual environment:
```bash
python3 -m venv smac_env
source smac_env/bin/activate  # On Windows: smac_env\Scripts\activate
pip install --upgrade pip
# Then install SMAC
```

Sources: [setup.py:53-60](), [README.md:49]()

## Next Steps

After completing the installation, you can:

1. Run the SMAC examples to explore the environment
2. Learn about the [Core Environment](#3) features
3. Explore the [Maps and Scenarios](#4) included with SMAC
4. Try the [Framework Integrations](#5) with PettingZoo and RLlib

The [Examples and Usage](#6) page provides more detailed information on how to use SMAC with different reinforcement learning frameworks and algorithms.

---

