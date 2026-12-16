<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/self-organising-systems · page 5 Utilities and Infrastructure · fetched 2026-11-24 -->

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [self_organising_systems/biomakerca/cells_logic.py](self_organising_systems/biomakerca/cells_logic.py)
- [self_organising_systems/biomakerca/display_utils.py](self_organising_systems/biomakerca/display_utils.py)
- [self_organising_systems/biomakerca/extensions/eruption.py](self_organising_systems/biomakerca/extensions/eruption.py)
- [self_organising_systems/biomakerca/utils.py](self_organising_systems/biomakerca/utils.py)
- [setup.py](setup.py)

</details>



This page documents supporting utilities and infrastructure components used throughout the Biomaker CA system. These utilities provide essential functionality for array manipulation, DNA persistence, visualization, and helper functions that enable the core simulation and evolution frameworks.

For information about the simulation engine that uses these utilities, see [Simulation Engine and Step Execution](#2.3). For details on video generation patterns in evolution experiments, see [Video Generation and Visualization](#8.2).

## Overview of Utility Modules

The Biomaker CA system relies on two primary utility modules that provide infrastructure across all components:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `utils.py` | Core utilities for array operations, DNA persistence, and helper functions | `dotdict`, `vmap2`, `split_2d`, `conditional_update`, `arrayContains`, `save_dna`, `load_dna`, `stringify_class` |
| `display_utils.py` | Visualization and image manipulation utilities | `zoom`, `add_text_to_img`, `imshow`, `np2pil`, `tile2d`, `grab_plot` |

Sources: [self_organising_systems/biomakerca/utils.py:1-146](), [self_organising_systems/biomakerca/display_utils.py:1-105]()

## Array Operations and JAX Utilities

### Core Array Utilities

The `utils.py` module provides several JAX-compatible array operation utilities that are used extensively throughout the codebase:

```mermaid
graph TD
    subgraph "Array Utilities in utils.py"
        vmap2["vmap2<br/>Double vectorization"]
        split_2d["split_2d<br/>2D PRNG key splitting"]
        conditional_update["conditional_update<br/>Conditional array updates"]
        arrayContains["arrayContains<br/>Membership testing"]
    end
    
    subgraph "Usage Locations"
        cell_logic["cells_logic.py<br/>Material behaviors"]
        env_logic["env_logic.py<br/>Environment updates"]
        eruption["eruption.py<br/>Extension logic"]
        agent_logic["agent_logic.py<br/>Agent decisions"]
    end
    
    vmap2 --> agent_logic
    split_2d --> agent_logic
    conditional_update --> cell_logic
    conditional_update --> eruption
    arrayContains --> cell_logic
    arrayContains --> eruption
```

**Diagram: Array Operation Utilities and Their Usage**

Sources: [self_organising_systems/biomakerca/utils.py:30-49](), [self_organising_systems/biomakerca/cells_logic.py:38-39](), [self_organising_systems/biomakerca/extensions/eruption.py:31-32]()

### vmap2: Double Vectorization

The `vmap2` function provides convenient double vectorization for operations on 2D grids:

[self_organising_systems/biomakerca/utils.py:30]()

```python
vmap2 = lambda f: vmap(vmap(f))
```

This utility applies JAX's `vmap` twice, enabling efficient vectorization of cell-level operations across entire 2D grids. It is commonly used in agent logic for processing perception data.

### split_2d: 2D Random Key Generation

The `split_2d` function generates a 2D grid of random keys for parallel random number generation:

[self_organising_systems/biomakerca/utils.py:33-34]()

This function splits a JAX random key into a `w × h` grid of independent keys, ensuring that each cell in the simulation has access to its own random state without correlation artifacts.

### conditional_update: Masked Array Updates

The `conditional_update` function performs conditional array updates based on boolean conditions:

[self_organising_systems/biomakerca/utils.py:37-39]()

This utility updates `arr[idx]` to `val` only when `cond` is `True`, implemented using JAX's functional array update API. It is critical for material behavior implementations where updates depend on environmental conditions.

**Example usage in EARTH material logic:**

[self_organising_systems/biomakerca/cells_logic.py:127-128]()

The function enables conditional updates to the `t_upd_mask` array when `can_fall_to_side_i` is true, allowing EARTH cells to move sideways only when conditions permit.

### arrayContains: Batched Membership Testing

The `arrayContains` function checks if an array contains specific values, supporting batched queries:

[self_organising_systems/biomakerca/utils.py:41-49]()

This utility works with both NumPy and JAX arrays and handles batched values efficiently. It is used extensively in material logic to check if neighboring cells belong to specific material types (e.g., checking if a cell is in `intangible_mats`).

**Example usage in EARTH material logic:**

[self_organising_systems/biomakerca/cells_logic.py:107-108]()

Sources: [self_organising_systems/biomakerca/utils.py:30-49](), [self_organising_systems/biomakerca/cells_logic.py:80-147]()

## DNA Persistence System

The DNA persistence system provides standardized methods for saving and loading agent programs (DNA) with associated metadata. This system ensures reproducibility and enables DNA transfer across different environments and experiments.

```mermaid
graph LR
    subgraph "DNA Creation"
        program["Agent Program<br/>jp.array"]
        config["EnvConfig"]
        agent_logic["AgentLogic"]
        mutator["Mutator"]
        metadata["Metadata<br/>author, notes, env_h, env_w"]
    end
    
    subgraph "save_dna Function"
        save_dna["save_dna()<br/>utils.py:71-122"]
        timestamp["Generate timestamp<br/>time.time_ns()"]
        npy_file[".npy File<br/>Binary array data"]
        txt_file[".txt File<br/>Configuration metadata"]
    end
    
    subgraph "Storage"
        filesystem["File System<br/>or dnalib package"]
    end
    
    subgraph "DNA Loading"
        load_dna["load_dna()<br/>utils.py:125-144"]
        pkg_resources["pkg_resources<br/>Package resource loader"]
    end
    
    subgraph "Usage"
        experiments["Evolution Experiments<br/>interactive_evolution.ipynb<br/>run_configuration.ipynb"]
    end
    
    program --> save_dna
    config --> save_dna
    agent_logic --> save_dna
    mutator --> save_dna
    metadata --> save_dna
    
    save_dna --> timestamp
    save_dna --> npy_file
    save_dna --> txt_file
    
    npy_file --> filesystem
    txt_file --> filesystem
    
    filesystem --> load_dna
    pkg_resources --> load_dna
    load_dna --> experiments
```

**Diagram: DNA Persistence System Data Flow**

Sources: [self_organising_systems/biomakerca/utils.py:71-144]()

### save_dna: Saving Agent Programs

The `save_dna` function persists agent programs (DNA) along with their configuration metadata:

[self_organising_systems/biomakerca/utils.py:71-122]()

**Function signature:**
```python
save_dna(dna, configuration_name, config, agent_logic, mutator, 
         env_h=None, env_w=None, author="anonymous", notes="", out_dir="./")
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dna` | `jp.array` | The agent program to save (neural network parameters) |
| `configuration_name` | `str` | Prefix for the output files (typically the environment configuration name) |
| `config` | `EnvConfig` | Environment configuration used with this DNA |
| `agent_logic` | `AgentLogic` | Agent logic implementation used with this DNA |
| `mutator` | `Mutator` | Mutator used for this DNA's evolution |
| `env_h`, `env_w` | `int` (optional) | Environment dimensions |
| `author` | `str` | Author metadata |
| `notes` | `str` | Additional notes about the DNA |
| `out_dir` | `str` | Output directory path |

**Output files:**

The function generates two files with a timestamp-based identifier:

1. **`.npy` file**: Binary NumPy array containing the DNA (program parameters)
2. **`.txt` file**: Human-readable metadata including:
   - Configuration name
   - `EnvConfig` string representation
   - `AgentLogic` string representation
   - `Mutator` string representation
   - Optional environment dimensions
   - Author and notes

**Example metadata format:**

[self_organising_systems/biomakerca/utils.py:110-120]()

The function returns the output file path (without extension), which can be used to reference both the `.npy` and `.txt` files.

Sources: [self_organising_systems/biomakerca/utils.py:71-122]()

### load_dna: Loading Agent Programs

The `load_dna` function loads DNA from `.npy` files, with support for loading from the package's built-in `dnalib` directory:

[self_organising_systems/biomakerca/utils.py:125-144]()

**Function signature:**
```python
load_dna(file, load_from_this_package=True)
```

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `file` | `str` | Path to the DNA file (with or without `.npy` extension) |
| `load_from_this_package` | `bool` | If `True`, loads from the package's `dnalib` directory; otherwise loads from file system path |

**Loading from package resources:**

When `load_from_this_package=True`, the function uses `pkg_resources` to extract DNA from the installed package:

[self_organising_systems/biomakerca/utils.py:137-142]()

This enables distribution of pre-evolved DNA files as part of the package installation.

**Security considerations:**

The function explicitly disables pickle to prevent security risks:

[self_organising_systems/biomakerca/utils.py:132-133](), [self_organising_systems/biomakerca/utils.py:142-144]()

Sources: [self_organising_systems/biomakerca/utils.py:125-144]()

## Visualization Utilities

The `display_utils.py` module provides utilities for image manipulation, zooming, text overlay, and visualization output used across the system.

```mermaid
graph TD
    subgraph "Core Image Operations"
        np2pil["np2pil<br/>NumPy to PIL conversion"]
        zoom_fn["zoom<br/>Pixel replication scaling"]
        tile2d["tile2d<br/>Grid layout of images"]
    end
    
    subgraph "Image I/O"
        imwrite["imwrite<br/>Write image to file"]
        imencode["imencode<br/>Encode to bytes"]
        imshow["imshow<br/>Display in notebook"]
    end
    
    subgraph "Annotation"
        add_text["add_text_to_img<br/>OpenCV text overlay"]
    end
    
    subgraph "Plotting Integration"
        grab_plot["grab_plot<br/>Capture matplotlib figure"]
    end
    
    subgraph "Usage in Experiments"
        evolution["Evolution Experiments<br/>e2e_evolution.ipynb<br/>interactive_evolution.ipynb"]
        eruption["Eruption Testing<br/>test_freq_lava<br/>test_wave_lava"]
        visualization["Video Generation<br/>mediapy.VideoWriter"]
    end
    
    zoom_fn --> eruption
    add_text --> eruption
    zoom_fn --> visualization
    imshow --> evolution
    np2pil --> imwrite
    imwrite --> imencode
    imencode --> imshow
```

**Diagram: Visualization Utilities and Usage Patterns**

Sources: [self_organising_systems/biomakerca/display_utils.py:1-105](), [self_organising_systems/biomakerca/extensions/eruption.py:29]()

### zoom: Image Scaling

The `zoom` function performs nearest-neighbor upscaling by pixel replication:

[self_organising_systems/biomakerca/display_utils.py:70-73]()

This simple but effective function repeats each pixel `scale` times in both dimensions, creating crisp pixelated visualization suitable for cellular automata. It is extensively used in video generation to make small simulation grids visible.

**Example usage in Eruption extension:**

[self_organising_systems/biomakerca/extensions/eruption.py:348]()

The function is often combined with `grab_image_from_env` to create frames for video output.

### add_text_to_img: Text Overlay

The `add_text_to_img` function uses OpenCV to overlay text on images:

[self_organising_systems/biomakerca/display_utils.py:88-104]()

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `img` | `np.array` | Input image |
| `text` | `str` | Text to overlay |
| `origin` | `tuple` | (x, y) coordinates for text position |
| `thickness` | `int` | Text line thickness (default: 2) |
| `color` | `str` | "white" or "black" |
| `fontScale` | `float` | Font size scaling factor |

**Example usage in Eruption testing:**

[self_organising_systems/biomakerca/extensions/eruption.py:405-409]()

This function displays lava frequency percentage on test videos, providing visual feedback during resilience testing.

### Image Conversion Utilities

The module provides a suite of image format conversion functions:

**np2pil: NumPy to PIL Image**

[self_organising_systems/biomakerca/display_utils.py:28-31]()

Converts NumPy arrays to PIL Images, handling float (0-1) and uint8 formats automatically.

**imwrite: Save Images to Files**

[self_organising_systems/biomakerca/display_utils.py:34-41]()

Saves images to files with automatic format detection from file extension, using high-quality JPEG encoding (quality=95).

**imencode: Encode to Bytes**

[self_organising_systems/biomakerca/display_utils.py:44-50]()

Encodes images to byte streams (JPEG or PNG), useful for embedding images in notebooks or web interfaces.

**imshow: Display in Jupyter**

[self_organising_systems/biomakerca/display_utils.py:53-54]()

Displays images in Jupyter notebooks using IPython's display system.

### tile2d: Grid Layout

The `tile2d` function arranges multiple images in a grid layout:

[self_organising_systems/biomakerca/display_utils.py:57-67]()

This utility automatically determines grid dimensions (width `w`) and pads the array to fill the grid completely. It is useful for visualizing multiple simulation states or comparing different agent programs side-by-side.

### grab_plot: Capture Matplotlib Figures

The `grab_plot` function captures the current Matplotlib figure as a NumPy array:

[self_organising_systems/biomakerca/display_utils.py:76-85]()

This utility enables integration of Matplotlib plots into video generation pipelines, allowing animated graphs to be embedded in simulation videos.

Sources: [self_organising_systems/biomakerca/display_utils.py:28-105]()

## Helper Functions

### dotdict: Dictionary with Attribute Access

The `dotdict` class provides dot-notation access to dictionary attributes:

[self_organising_systems/biomakerca/utils.py:23-27]()

This simple utility class enables cleaner syntax when accessing configuration dictionaries:

```python
# Instead of: config['etd']['types']['AIR']
# Can write:  config.etd.types.AIR
```

### stringify_class: Class Serialization

The `stringify_class` function creates string representations of class instances for logging:

[self_organising_systems/biomakerca/utils.py:51-69]()

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `instance` | `object` | Class instance to stringify |
| `exclude_list` | `list[str]` | Attribute names to exclude |
| `include_list` | `list[str]` or `None` | If set, only include these attributes |

**Output format:**

```
ClassName: {attr1: value1, attr2: value2, ...}
```

This function is used extensively in DNA persistence to create human-readable metadata files. The string representations of `EnvConfig`, `AgentLogic`, and `Mutator` are generated using this utility or similar `__str__` implementations.

Sources: [self_organising_systems/biomakerca/utils.py:51-69]()

## Dependencies and Installation

The utility infrastructure requires specific external dependencies defined in the package setup:

[setup.py:16-19]()

**Core dependencies:**

| Package | Purpose | Used By |
|---------|---------|---------|
| `evojax` | PGPE algorithm and evolution utilities | Meta-evolution experiments (e2e_evolution, petri_evolution) |
| `mediapy` | Video writing and reading | All video generation pipelines |
| JAX ecosystem | Array operations, JIT compilation | All Biomaker CA modules |
| OpenCV (`cv2`) | Image processing and text overlay | `display_utils.py`, Eruption extension |

**Import patterns:**

The utilities are designed for minimal dependencies and broad reusability:

```python
# Array utilities - pure JAX
from jax import vmap
import jax.numpy as jp
import jax.random as jr

# Visualization utilities - standard libraries
import cv2
import PIL
import numpy as np

# DNA persistence - standard + pkg_resources
import time
import pkg_resources
```

Sources: [setup.py:16-19](), [self_organising_systems/biomakerca/utils.py:16-21](), [self_organising_systems/biomakerca/display_utils.py:16-22]()

## Usage Patterns Across the System

The utility functions are used pervasively throughout the Biomaker CA system:

```mermaid
graph TB
    subgraph "Material Logic Layer"
        air["AIR Material<br/>air_cell_op"]
        earth["EARTH Material<br/>earth_cell_op"]
        lava["LAVA Material<br/>lava_cell_op"]
        fire["FIRE Material<br/>fire_cell_op"]
    end
    
    subgraph "Utility Functions"
        cond_upd["conditional_update"]
        arr_contains["arrayContains"]
        save_load["save_dna / load_dna"]
        zoom_text["zoom / add_text_to_img"]
    end
    
    subgraph "Experiment Layer"
        interactive["interactive_evolution.ipynb"]
        run_config["run_configuration.ipynb"]
        eruption_tests["test_freq_lava / test_wave_lava"]
    end
    
    air --> arr_contains
    earth --> cond_upd
    earth --> arr_contains
    lava --> cond_upd
    lava --> arr_contains
    fire --> arr_contains
    
    interactive --> save_load
    run_config --> save_load
    
    eruption_tests --> zoom_text
```

**Diagram: Utility Function Call Hierarchy**

**Common patterns:**

1. **Material behavior implementation**: Uses `conditional_update` and `arrayContains` extensively to implement state transitions based on neighborhood conditions

2. **Evolution experiment workflows**: Use `save_dna` and `load_dna` to persist evolved programs between sessions and experiments

3. **Video generation pipelines**: Combine `zoom` and `add_text_to_img` to create annotated visualization frames

4. **Cross-environment DNA transfer**: Use `load_dna` to load pre-evolved programs and `adapt_dna_to_different_basic_logic` (documented in [DNA Persistence and Transfer](#2.5)) to adapt them to new environments

Sources: [self_organising_systems/biomakerca/cells_logic.py:38-147](), [self_organising_systems/biomakerca/extensions/eruption.py:31-32](), [self_organising_systems/biomakerca/extensions/eruption.py:348](), [self_organising_systems/biomakerca/extensions/eruption.py:405-409]()

---

