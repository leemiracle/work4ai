<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/og-marl · page 2 Datasets · fetched 2026-12-07 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/dataset_cards/alberdice.md](docs/dataset_cards/alberdice.md)
- [docs/dataset_cards/cfcql.md](docs/dataset_cards/cfcql.md)
- [docs/dataset_cards/generate_all_dataset_plots.ipynb](docs/dataset_cards/generate_all_dataset_plots.ipynb)
- [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](docs/dataset_cards/generate_dataset_docs_from_json.ipynb)
- [docs/dataset_cards/og_marl.md](docs/dataset_cards/og_marl.md)
- [docs/dataset_cards/omar.md](docs/dataset_cards/omar.md)
- [docs/dataset_cards/omiga.md](docs/dataset_cards/omiga.md)
- [docs/datasets.md](docs/datasets.md)
- [docs/html_from_dict.py](docs/html_from_dict.py)
- [examples/dataset_analysis_demo.ipynb](examples/dataset_analysis_demo.ipynb)
- [examples/download_dataset.py](examples/download_dataset.py)
- [mkdocs.yml](mkdocs.yml)
- [og_marl/vault_utils/analyse_vault.py](og_marl/vault_utils/analyse_vault.py)
- [og_marl/vault_utils/combine_vaults.py](og_marl/vault_utils/combine_vaults.py)
- [og_marl/vault_utils/download_vault.py](og_marl/vault_utils/download_vault.py)
- [og_marl/vault_utils/subsample_bespoke.py](og_marl/vault_utils/subsample_bespoke.py)
- [og_marl/vault_utils/subsample_similar.py](og_marl/vault_utils/subsample_similar.py)
- [og_marl/vault_utils/subsample_smaller.py](og_marl/vault_utils/subsample_smaller.py)

</details>



This page documents the OG-MARL dataset ecosystem, including storage format, sources, quality levels, and utilities for downloading, analyzing, and manipulating datasets. Datasets in OG-MARL are stored in the Flashbax Vault format and hosted on HuggingFace for easy distribution.

For information about using datasets during training, see the Training Systems documentation (section 4). For details about the environments that datasets are collected from, see Environments (section 3).

---

## Dataset Storage Format

OG-MARL uses **Flashbax Vault** as its dataset storage format. Vaults are JAX-native, memory-mapped data structures that enable efficient reading and writing of large trajectory datasets.

### Directory Structure

Datasets follow a hierarchical file organization:

```
vaults/
└── {source}/                    # Dataset source (og_marl, cfcql, omiga, omar, alberdice)
    └── {env}/                   # Environment name (smac_v1, mamujoco, etc.)
        └── {scenario}.vlt/      # Scenario name with .vlt extension
            └── {uid}/           # Unique identifier (Good, Medium, Poor, Expert, etc.)
                ├── vault data files
                └── metadata files
```

**Example**: `vaults/og_marl/smac_v1/3m.vlt/Good/`

### Data Structure

Each vault contains multi-agent experience tuples with the following structure:

| Field | Shape | Description |
|-------|-------|-------------|
| `observations` | `(1, T, N, obs_dim)` | Agent observations |
| `actions` | `(1, T, N)` or `(1, T, N, act_dim)` | Agent actions (discrete or continuous) |
| `rewards` | `(1, T, N)` | Agent rewards |
| `terminals` | `(1, T, N)` | Episode termination flags |
| `truncations` | `(1, T, N)` | Episode truncation flags |
| `infos` | Dict | Additional information (state, legal actions, etc.) |

Where:
- `T` = number of timesteps
- `N` = number of agents
- `obs_dim` = observation dimensionality
- `act_dim` = action dimensionality (for continuous actions)

**Sources**: [og_marl/vault_utils/analyse_vault.py:29-50](), [examples/dataset_api_demo.ipynb:263-267]()

---

## Dataset Sources and Quality Levels

```mermaid
graph TB
    subgraph Sources["Dataset Sources"]
        OG["og_marl<br/>(Core Datasets)"]
        CFCQL["cfcql<br/>(Shao et al. 2023)"]
        OMIGA["omiga<br/>(Wang et al. 2023)"]
        OMAR["omar<br/>(Pan et al. 2022)"]
        ALBER["alberdice<br/>(AlberDICE)"]
    end
    
    subgraph Environments["Supported Environments"]
        SMAC1["smac_v1"]
        SMAC2["smac_v2"]
        MAMU["mamujoco"]
        FLAT["flatland"]
        PZ["pettingzoo"]
        RW["rware"]
        MPE["mpe"]
    end
    
    subgraph Quality["Quality Levels"]
        Q1["Good / Medium / Poor"]
        Q2["Expert"]
        Q3["Medium-Replay / Replay"]
        Q4["Mixed / Medium-Expert"]
    end
    
    OG --> SMAC1
    OG --> SMAC2
    OG --> MAMU
    OG --> FLAT
    
    CFCQL --> SMAC1
    
    OMIGA --> SMAC1
    OMIGA --> MAMU
    
    OMAR --> MAMU
    OMAR --> MPE
    
    ALBER --> RW
    
    SMAC1 --> Q1
    SMAC1 --> Q2
    SMAC1 --> Q3
    SMAC1 --> Q4
```

**Dataset Sources Overview**

### OG-MARL Core Datasets

The primary dataset collection, covering diverse MARL environments with three quality levels.

| Environment | Scenarios | Quality Levels | Generation Method |
|-------------|-----------|----------------|-------------------|
| SMAC v1 | 3m, 8m, 5m_vs_6m, 2s3z, 3s5z_vs_3s6z | Good, Medium, Poor | QMIX policy at different performance levels with ε=0.05 |
| SMAC v2 | terran_5_vs_5, terran_10_vs_10, zerg_5_vs_5 | Good, Medium, Poor | QMIX policy at different performance levels with ε=0.05 |
| MAMuJoCo | 2halfcheetah, 2ant | Good, Medium, Poor | Multiple agents controlling MuJoCo robots |
| Flatland | 20_trains, 30_trains | Good, Medium, Poor | Train scheduling with varying performance |

### Prior Work Datasets

Datasets from published offline MARL research, converted to Vault format.

| Source | Paper | Environments | Quality Levels |
|--------|-------|--------------|----------------|
| **cfcql** | Shao et al. (2023) | SMAC v1: 6h_vs_8z, 3s_vs_5z, 5m_vs_6m, 2s3z | Expert, Medium, Medium-Replay, Mixed |
| **omiga** | Wang et al. (2023) | SMAC v1: 2c_vs_64zg, 6h_vs_8z, 5m_vs_6m, corridor<br/>MAMuJoCo: 6halfcheetah, 2ant, 3hopper | Good, Medium, Poor, Expert, Medium-Replay, Medium-Expert |
| **omar** | Pan et al. (2022) | MPE: simple_spread, simple_tag, simple_world<br/>MAMuJoCo: 2halfcheetah | Expert, Medium, Medium-Replay, Random |
| **alberdice** | AlberDICE | RWARE: small-2ag, small-4ag, small-6ag, tiny-2ag, tiny-4ag, tiny-6ag | Expert |

**Sources**: [og_marl/vault_utils/download_vault.py:23-173](), [README.md:119-149]()

---

## Downloading Datasets

### Download Infrastructure

```mermaid
graph LR
    HF["HuggingFace Repository<br/>InstaDeepAI/og-marl"]
    
    subgraph API["Download API"]
        INFO["VAULT_INFO<br/>Dictionary"]
        PRINT["print_download_options()"]
        DOWN["download_and_unzip_vault()"]
        UIDS["get_available_uids()"]
    end
    
    subgraph Local["Local Storage"]
        ZIP["Temporary ZIP"]
        VAULT["Vault Directory<br/>vaults/source/env/scenario.vlt"]
    end
    
    HF -->|"GET request"| DOWN
    INFO --> PRINT
    INFO --> DOWN
    DOWN --> ZIP
    ZIP -->|"unzip"| VAULT
    VAULT --> UIDS
```

### Core Functions

#### `print_download_options()`

Displays all available datasets organized by source, environment, and scenario.

**Location**: [og_marl/vault_utils/download_vault.py:176-185]()

```python
from og_marl.vault_utils.download_vault import print_download_options

# Display all available datasets
vault_info = print_download_options()
# Output:
# VAULT_INFO:
#     og_marl
#         smac_v1
#             3m
#             8m
#             ...
```

#### `download_and_unzip_vault()`

Downloads a dataset from HuggingFace and extracts it locally.

**Location**: [og_marl/vault_utils/download_vault.py:188-253]()

**Parameters**:
- `dataset_source`: Source identifier (e.g., "og_marl", "cfcql")
- `env_name`: Environment name (e.g., "smac_v1", "mamujoco")
- `scenario_name`: Scenario name (e.g., "3m", "2halfcheetah")
- `dataset_base_dir`: Base directory for storage (default: "./vaults")
- `dataset_download_url`: Optional custom download URL

**Returns**: Path to the extracted vault

**Example**:
```python
from og_marl.vault_utils.download_vault import download_and_unzip_vault

vault_path = download_and_unzip_vault(
    dataset_source="og_marl",
    env_name="smac_v1", 
    scenario_name="3m",
    dataset_base_dir="./vaults"
)
# Returns: "./vaults/og_marl/smac_v1/3m.vlt"
```

#### `get_available_uids()`

Retrieves the list of UIDs (quality levels) available in a vault.

**Location**: [og_marl/vault_utils/download_vault.py:269-275]()

```python
from og_marl.vault_utils.download_vault import get_available_uids

uids = get_available_uids("./vaults/og_marl/smac_v1/3m.vlt")
# Returns: ['Poor', 'Medium', 'Good']
```

### Command-Line Tool

A standalone script for downloading datasets:

**Location**: [examples/download_dataset.py]()

```bash
python examples/download_dataset.py \
    --source=og_marl \
    --env=smac_v1 \
    --scenario=3m
```

**Sources**: [og_marl/vault_utils/download_vault.py:176-275](), [examples/download_dataset.py:24-27]()

---

## Dataset Analysis Tools

The `analyse_vault` module provides comprehensive tools for understanding dataset characteristics.

```mermaid
graph TB
    subgraph Input["Vault Data"]
        EXP["Experience Dictionary<br/>{obs, actions, rewards, terminals, infos}"]
    end
    
    subgraph Descriptors["Analysis Functions"]
        STRUCT["describe_structure()<br/>Shapes, transitions, episodes"]
        RET["describe_episode_returns()<br/>Mean, std, distribution"]
        COV["describe_coverage()<br/>Joint SACo, Average OACo"]
        SUMM["descriptive_summary()<br/>Comprehensive report"]
    end
    
    subgraph Metrics["Computed Metrics"]
        M1["Structure: shapes, counts"]
        M2["Returns: mean, std, quartiles,<br/>skewness, kurtosis"]
        M3["Coverage: Joint SACo,<br/>Average OACo"]
    end
    
    subgraph Visualizations["Visualizations"]
        HIST["Episode Return Histograms"]
        VIOLIN["Violin Plots"]
        LOGLOG["Log-Log Power Law Plots"]
        QQ["QQ Plots"]
    end
    
    EXP --> STRUCT
    EXP --> RET
    EXP --> COV
    EXP --> SUMM
    
    STRUCT --> M1
    RET --> M2
    COV --> M3
    SUMM --> M1
    SUMM --> M2
    SUMM --> M3
    
    RET --> HIST
    RET --> VIOLIN
    COV --> LOGLOG
    SUMM --> QQ
```

### Structure Analysis

#### `describe_structure()`

Analyzes dataset structure including array shapes, number of transitions, and episodes.

**Location**: [og_marl/vault_utils/analyse_vault.py:53-87]()

**Parameters**:
- `vault_name`: Name of the vault (e.g., "3m.vlt")
- `vault_uids`: List of UIDs to analyze (default: all)
- `rel_dir`: Relative directory (default: "vaults")
- `n_head`: Number of initial samples to display (default: 0)
- `done_flags`: Tuple of terminal/truncation flags (default: `("terminals",)`)

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_structure

describe_structure(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium"],
    rel_dir="vaults"
)
# Output:
# Good
# -----
# observations:    (1, 996366, 3, 30)
# actions:         (1, 996366, 3)
# rewards:         (1, 996366, 3)
# terminals:       (1, 996366, 3)
# ...
#
# Uid         Transitions    Trajectories
# Good        996366        43559
# Medium      995313        41619
```

### Episode Return Analysis

#### `describe_episode_returns()`

Computes and visualizes episode return distributions.

**Location**: [og_marl/vault_utils/analyse_vault.py:169-234]()

**Parameters**:
- `vault_name`: Vault name
- `vault_uids`: UIDs to analyze
- `rel_dir`: Relative directory
- `plot_hist`: Generate histogram (default: True)
- `save_hist`: Save histogram to file (default: False)
- `plot_violin`: Generate violin plot (default: True)
- `save_violin`: Save violin plot (default: False)
- `n_bins`: Number of histogram bins (default: 50)
- `done_flags`: Terminal flags to use

**Computed Statistics**:

| Statistic | Description |
|-----------|-------------|
| Mean | Average episode return |
| Standard Deviation | Spread of returns |
| Min / Max | Range of returns |
| Mode | Most common return value |
| Median | 50th percentile |
| Quartiles | 25th and 75th percentiles |
| Interquartile Range | Q3 - Q1 |
| Skewness | Distribution asymmetry |
| Kurtosis | Distribution tail heaviness |

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_episode_returns

describe_episode_returns(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_hist=True,
    save_hist=True,
    n_bins=40
)
# Outputs table and generates histogram visualization
```

### Coverage Analysis

Coverage metrics measure the diversity of state-action pairs in a dataset.

#### `describe_coverage()`

Computes coverage metrics and power law distributions.

**Location**: [og_marl/vault_utils/analyse_vault.py:389-445]()

**Coverage Metrics**:

1. **Joint SACo (State-Action Coverage)**: 
   - Ratio of unique (state, joint_action) pairs to total transitions
   - Measures joint policy diversity
   - Computed by: [og_marl/vault_utils/analyse_vault.py:294-318]()

2. **Average OACo (Observation-Action Coverage)**:
   - Average per-agent observation-action coverage
   - Measures individual agent diversity
   - Computed by: [og_marl/vault_utils/analyse_vault.py:320-347]()

**Example**:
```python
from og_marl.vault_utils.analyse_vault import describe_coverage

describe_coverage(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uids=["Good", "Medium", "Poor"],
    rel_dir="vaults",
    plot_count_freq=True,
    save_plot=True
)
# Output:
# Uid      Joint SACo
# Good     0.80
# Medium   0.85
# Poor     0.81
```

### Comprehensive Analysis

#### `descriptive_summary()`

Combines structure, return, and coverage analysis into a single report.

**Location**: [og_marl/vault_utils/analyse_vault.py:448-543]()

**Returns**: Dictionary mapping UIDs to arrays of episode returns

**Example Output**:
```
Uid     Mean    Stddev  Min     Max     Transitions  Trajectories  Joint SACo  Average OACo
Good    16.49   5.92    0.00    20.00   996366       43559         0.80        0.85
Medium  9.96    6.06    0.00    20.00   995313       41619         0.85        0.88
Poor    4.69    2.14    0.00    20.00   997370       48779         0.81        0.83
```

**Sources**: [og_marl/vault_utils/analyse_vault.py:53-543]()

---

## Dataset Manipulation Tools

OG-MARL provides utilities for subsampling and combining datasets to create custom dataset configurations.

```mermaid
graph TB
    subgraph Input["Source Vaults"]
        V1["Vault 1<br/>(Large dataset)"]
        V2["Vault 2<br/>(Different distribution)"]
        V3["Vault 3"]
    end
    
    subgraph Operations["Manipulation Operations"]
        SUBSAMPLE["subsample_smaller_vault()<br/>Uniform random sampling<br/>to target size"]
        SIMILAR["subsample_similar()<br/>Match return distributions<br/>between datasets"]
        COMBINE["combine_vaults()<br/>Concatenate multiple<br/>datasets"]
    end
    
    subgraph Output["Output Vaults"]
        O1["Vault_20000.vlt<br/>(Smaller)"]
        O2["Vault_similar.vlt<br/>(Matched distributions)"]
        O3["Vault_combined.vlt<br/>(Merged data)"]
    end
    
    V1 --> SUBSAMPLE
    V1 --> SIMILAR
    V2 --> SIMILAR
    
    V1 --> COMBINE
    V2 --> COMBINE
    V3 --> COMBINE
    
    SUBSAMPLE --> O1
    SIMILAR --> O2
    COMBINE --> O3
```

### Uniform Subsampling

#### `subsample_smaller_vault()`

Creates a smaller dataset by uniformly sampling complete episodes until reaching a target transition count.

**Location**: [og_marl/vault_utils/subsample_smaller.py:151-216]()

**Key Features**:
- Preserves complete episodes (no partial trajectories)
- Uniform random selection
- Actual size within one episode length of target

**Parameters**:
- `vaults_dir`: Directory containing vaults
- `vault_name`: Vault to subsample
- `vault_uids`: UIDs to subsample (default: all)
- `target_number_of_transitions`: Target size (default: 500,000)

**Returns**: Name of the new subsampled vault

**Implementation Details**:

1. **Episode Selection**: [og_marl/vault_utils/subsample_smaller.py:66-89]()
   - Computes episode lengths and boundaries
   - Shuffles episodes randomly
   - Selects episodes until cumulative sum ≥ target

2. **Vault Construction**: [og_marl/vault_utils/subsample_smaller.py:92-148]()
   - Creates new Flashbax buffer
   - Adds selected episodes sequentially
   - Writes to new vault

**Example**:
```python
from og_marl.vault_utils.subsample_smaller import subsample_smaller_vault

new_vault_name = subsample_smaller_vault(
    vaults_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uids=["Good", "Medium"],
    target_number_of_transitions=20000
)
# Returns: "3m_20000.vlt"
# Creates: vaults/og_marl/smac_v1/3m_20000.vlt/{Good,Medium}/
```

**Sources**: [og_marl/vault_utils/subsample_smaller.py:34-216]()

### Distribution Matching

#### `subsample_similar()`

Creates subsampled datasets with similar episode return distributions between two source datasets.

**Location**: [og_marl/vault_utils/subsample_similar.py:119-200]()

**Algorithm**:
1. Sort episodes by return in both datasets
2. For each episode in dataset A, find an episode in dataset B with return within tolerance
3. Select matched episode pairs
4. Write selected episodes to new vaults

**Parameters**:
- `first_vault_info`: Dictionary with `rel_dir`, `vault_name`, `uid`
- `second_vault_info`: Dictionary with `rel_dir`, `vault_name`, `uid`
- `new_rel_dir`: Output directory
- `new_vault_name`: Output vault name
- `done_flags`: Terminal flags (default: `("terminals",)`)

**Matching Tolerance**: Default 0.01 (configurable in [og_marl/vault_utils/subsample_similar.py:172]())

**Example**:
```python
from og_marl.vault_utils.subsample_similar import subsample_similar

first_vault = {
    "rel_dir": "vaults/og_marl/smac_v1",
    "vault_name": "3m.vlt",
    "uid": "Good"
}

second_vault = {
    "rel_dir": "vaults/cfcql/smac_v1",
    "vault_name": "3m.vlt", 
    "uid": "Expert"
}

subsample_similar(
    first_vault_info=first_vault,
    second_vault_info=second_vault,
    new_rel_dir="vaults/matched",
    new_vault_name="3m_matched.vlt"
)
# Creates: vaults/matched/3m_matched.vlt/{Good,Expert}/
```

**Sources**: [og_marl/vault_utils/subsample_similar.py:29-211]()

### Dataset Combination

#### `combine_vaults()`

Merges multiple datasets from different UIDs in a vault into a single combined dataset.

**Location**: [og_marl/vault_utils/combine_vaults.py:88-122]()

**Parameters**:
- `rel_dir`: Vault directory
- `vault_name`: Vault to combine
- `vault_uids`: UIDs to merge (default: all)

**Returns**: Name of combined vault

**Example**:
```python
from og_marl.vault_utils.combine_vaults import combine_vaults

combined_vault = combine_vaults(
    rel_dir="vaults/og_marl/smac_v1",
    vault_name="3m.vlt",
    vault_uids=["Good", "Medium", "Poor"]
)
# Returns: "3m_combined.vlt"
# Creates: vaults/og_marl/smac_v1/3m_combined.vlt/Good_Medium_Poor/
```

**Sources**: [og_marl/vault_utils/combine_vaults.py:28-122]()

---

## Working with Dataset API

### Basic Usage

```python
from flashbax.vault import Vault
import jax
import numpy as np

# Load a dataset
vault = Vault(
    vault_name="og_marl/smac_v1/3m.vlt",
    vault_uid="Good",
    rel_dir="vaults"
)

# Read data
all_data = vault.read()
experience = all_data.experience

# Convert to numpy
numpy_experience = jax.tree.map(lambda x: np.array(x), experience)

# Access specific fields
observations = experience["observations"]  # (1, T, N, obs_dim)
actions = experience["actions"]            # (1, T, N)
rewards = experience["rewards"]            # (1, T, N)
terminals = experience["terminals"]        # (1, T, N)
state = experience["infos"]["state"]       # (1, T, state_dim)
```

### Computing Episode Returns

The `calculate_returns()` function extracts individual episode returns from experience data.

**Location**: [og_marl/vault_utils/analyse_vault.py:237-291]()

```python
from og_marl.vault_utils.analyse_vault import calculate_returns

episode_returns = calculate_returns(
    experience,
    reward_key="rewards",
    done_flags=("terminals", "truncations")
)
# Returns: Array of shape (num_episodes,) containing episode returns
```

### Dataset Statistics Summary

| Metric | OG-MARL Datasets | Prior Work Datasets |
|--------|------------------|---------------------|
| Total Environments | 5 | 4 |
| Total Scenarios | 11 | 17 |
| Total Datasets | ~33 | ~32 |
| Typical Size per UID | ~1M transitions | 100K-2M transitions |
| Storage Format | Flashbax Vault (.vlt) | Flashbax Vault (.vlt) |
| Hosting | HuggingFace | HuggingFace |

**Sources**: [examples/dataset_api_demo.ipynb:17-267](), [og_marl/vault_utils/analyse_vault.py:237-291]()

---

## Interactive Examples

The repository includes Jupyter notebooks demonstrating dataset workflows:

1. **Dataset API Demo**: [examples/dataset_api_demo.ipynb]()
   - Basic Vault API usage
   - Loading and inspecting data
   - Converting between JAX and NumPy
   - Subsampling and manipulation examples

2. **Dataset Analysis Demo**: [examples/dataset_analysis_demo.ipynb]()
   - Complete analysis workflows
   - Visualization generation
   - Comparing datasets
   - Distribution matching

3. **Generate All Plots**: [docs/dataset_cards/generate_all_dataset_plots.ipynb]()
   - Automated plot generation for documentation
   - Batch processing multiple vaults
   - Saving visualizations

**Sources**: [examples/dataset_api_demo.ipynb](), [examples/dataset_analysis_demo.ipynb](), [docs/dataset_cards/generate_all_dataset_plots.ipynb]()

---

## Dataset Cards and Documentation

Automated dataset cards are generated for the documentation website, providing:
- Environment metadata
- Generation procedures
- Summary statistics
- Episode return visualizations
- Download links

**Generation Script**: [docs/dataset_cards/generate_dataset_docs_from_json.ipynb]()

**Output Locations**:
- [docs/dataset_cards/og_marl.md]()
- [docs/dataset_cards/cfcql.md]()
- [docs/dataset_cards/omiga.md]()
- [docs/dataset_cards/omar.md]()
- [docs/dataset_cards/alberdice.md]()

**Website Configuration**: [mkdocs.yml:46-52]()

**Sources**: [docs/dataset_cards/generate_dataset_docs_from_json.ipynb](), [mkdocs.yml:46-52]()

---

