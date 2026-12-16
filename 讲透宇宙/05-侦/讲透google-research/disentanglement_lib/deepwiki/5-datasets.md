<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/disentanglement_lib · page 5 Datasets · fetched 2026-11-24 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/dlib_download_data](bin/dlib_download_data)
- [disentanglement_lib/data/ground_truth/dsprites.py](disentanglement_lib/data/ground_truth/dsprites.py)
- [disentanglement_lib/data/ground_truth/mpi3d.py](disentanglement_lib/data/ground_truth/mpi3d.py)
- [disentanglement_lib/data/ground_truth/named_data.py](disentanglement_lib/data/ground_truth/named_data.py)

</details>



## Purpose and Scope

This document describes the datasets available in the DisentanglementLib framework and how to use them. The library provides access to several standard datasets with known ground-truth factors of variation, which are essential for research on disentangled representations. These datasets allow for quantitative evaluation of disentanglement methods by comparing learned representations against known factors.

## Dataset Architecture

All datasets in the library implement the `GroundTruthData` interface, which provides a consistent way to sample factors and generate observations.

### Dataset Hierarchy and Interface

```mermaid
graph TD
    gti["GroundTruthData Interface"] --> dsprites["DSprites"]
    gti --> mpi3d["MPI3D"]
    gti --> smallnorb["SmallNORB"]
    gti --> cars3d["Cars3D"]
    gti --> shapes3d["Shapes3D"]
    gti --> dummy["DummyData"]
    
    dsprites --> colords["ColorDSprites"]
    dsprites --> noisyds["NoisyDSprites"]
    dsprites --> screamds["ScreamDSprites"]
    dsprites --> abstractds["AbstractDSprites"]
    
    mpi3d --> mpi3d_toy["MPI3D Toy"]
    mpi3d --> mpi3d_realistic["MPI3D Realistic"]
    mpi3d --> mpi3d_real["MPI3D Real"]
```

Sources: [disentanglement_lib/data/ground_truth/named_data.py:20-65](), [disentanglement_lib/data/ground_truth/dsprites.py:36-268](), [disentanglement_lib/data/ground_truth/mpi3d.py:30-125]()

The `GroundTruthData` interface defines key methods and properties:

| Method/Property | Description |
|----------------|-------------|
| `num_factors` | Number of ground-truth factors |
| `factors_num_values` | Number of possible values for each factor |
| `observation_shape` | Shape of the observation tensors |
| `sample_factors(num, random_state)` | Samples a batch of ground-truth factors |
| `sample_observations_from_factors(factors, random_state)` | Generates observations from sampled factors |

## Available Datasets

### DSprites and Variants

The DSprites dataset was introduced in the "beta-VAE: Learning Basic Visual Concepts with a Constrained Variational Framework" paper and consists of 2D shapes with various properties.

```mermaid
graph LR
    dsprites["DSprites\nClass"] --> shape["shape\n(3 values)"]
    dsprites --> scale["scale\n(6 values)"]
    dsprites --> orientation["orientation\n(40 values)"]
    dsprites --> posX["position_x\n(32 values)"]
    dsprites --> posY["position_y\n(32 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:36-96]()

Ground-truth factors of variation:
- Shape (3 values: square, ellipse, heart)
- Scale (6 values)
- Orientation (40 values)
- Position X (32 values)
- Position Y (32 values)

DSprites has several variants with additional complexities:

#### ColorDSprites

Adds random colors to the sprites while maintaining the same ground-truth factors.

```python
observations = np.repeat(no_color_observations, 3, axis=3)
color = np.repeat(
    np.repeat(
        random_state.uniform(0.5, 1, [observations.shape[0], 1, 1, 3]),
        observations.shape[1],
        axis=1),
    observations.shape[2],
    axis=2)
return observations * color
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:101-131]()

#### NoisyDSprites

Adds random noise to the background while maintaining the same ground-truth factors.

```python
observations = np.repeat(no_color_observations, 3, axis=3)
color = random_state.uniform(0, 1, [observations.shape[0], 64, 64, 3])
return np.minimum(observations + color, 1.)
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:134-158]()

#### ScreamDSprites

Uses a patch from "The Scream" painting as the background and embeds sprites by inverting colors.

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:161-198]()

#### AbstractDSprites

Modified for abstract reasoning tasks with background and object color as additional factors.

```mermaid
graph LR
    abstractds["AbstractDSprites\nClass"] --> bg["background_color\n(5 values)"]
    abstractds --> obj["object_color\n(6 values)"]
    abstractds --> shape["shape\n(3 values)"]
    abstractds --> scale["scale\n(6 values)"]
    abstractds --> posX["position_x\n(32 values)"]
    abstractds --> posY["position_y\n(32 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/dsprites.py:220-268]()

### MPI3D Dataset

The MPI3D dataset was introduced as part of the NEURIPS 2019 Disentanglement Competition and consists of 3D objects with various properties.

```mermaid
graph LR
    mpi3d["MPI3D\nClass"] --> objColor["object_color\n(4-6 values)"]
    mpi3d --> objShape["object_shape\n(4-6 values)"]
    mpi3d --> objSize["object_size\n(2 values)"]
    mpi3d --> camHeight["camera_height\n(3 values)"]
    mpi3d --> bgColor["background_color\n(3 values)"]
    mpi3d --> firstDOF["first_DOF\n(40 values)"]
    mpi3d --> secondDOF["second_DOF\n(40 values)"]
```

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-125]()

MPI3D has three different variants:
1. **MPI3D Toy**: Simplistic rendered images
2. **MPI3D Realistic**: Realistic rendered images
3. **MPI3D Real**: Real world images

The real dataset has 6 values for object color and shape, while the simulated datasets have 4 values.

Sources: [disentanglement_lib/data/ground_truth/mpi3d.py:30-55]()

### Other Datasets

The library includes several other datasets not detailed in the provided code snippets:

- **SmallNORB**: 3D objects from 5 categories with different lighting and viewpoints
- **Cars3D**: 3D renderings of cars with different elevations and azimuths
- **Shapes3D**: 3D shapes with different floor/wall/object colors, object size, and camera viewpoints
- **DummyData**: A simple dataset for testing purposes

These datasets are accessible through the same interface as DSprites and MPI3D.

Sources: [disentanglement_lib/data/ground_truth/named_data.py:40-65]()

## Working with Datasets

### Downloading Datasets

The library provides a command-line tool called `dlib_download_data` to download the various datasets:

```bash
# Download all datasets
./bin/dlib_download_data

# This will download:
# - small_norb dataset
# - cars dataset
# - dsprites dataset
# - scream image for ScreamDSprites
# - mpi3d_toy dataset
```

Sources: [bin/dlib_download_data:1-76]()

### Dataset Workflow

```mermaid
flowchart TD
    download["Download Dataset\ndlib_download_data"] --> configure["Configure Experiment\ngin configuration"]
    configure --> sample["Sample Factors\ndata.sample_factors()"]
    sample --> generate["Generate Observations\ndata.sample_observations_from_factors()"]
    generate --> train["Train Disentanglement Model"]
    
    subgraph "Factory Function"
        named["get_named_ground_truth_data()"] --> data["GroundTruthData Instance"]
    end
    
    configure --> named
```

Sources: [disentanglement_lib/data/ground_truth/named_data.py:29-65]()

### Using Datasets in Experiments

To use a dataset in an experiment, specify it using the gin configuration system:

```python
dataset.name = "dsprites_full"
```

The available dataset names include:

| Dataset Name | Description |
|-------------|-------------|
| `dsprites_full` | Full DSprites dataset with all factors |
| `dsprites_noshape` | DSprites without the shape factor |
| `color_dsprites` | ColorDSprites variant |
| `noisy_dsprites` | NoisyDSprites variant |
| `scream_dsprites` | ScreamDSprites variant |
| `smallnorb` | SmallNORB dataset |
| `cars3d` | Cars3D dataset |
| `mpi3d_toy` | MPI3D Toy variant |
| `mpi3d_realistic` | MPI3D Realistic variant |
| `mpi3d_real` | MPI3D Real variant |
| `shapes3d` | Shapes3D dataset |
| `dummy_data` | Dummy dataset for testing |

Sources: [disentanglement_lib/data/ground_truth/named_data.py:40-65]()

### Accessing Factors and Observations

After configuring the dataset, you can sample factors and observations using:

```python
from disentanglement_lib.data.ground_truth import named_data

# Get dataset by name
data = named_data.get_named_ground_truth_data("dsprites_full")

# Sample factors
factors = data.sample_factors(num_samples, random_state)

# Generate observations from factors
observations = data.sample_observations_from_factors(factors, random_state)
```

This pattern is consistent across all datasets in the library, making it easy to switch between different datasets in experiments.

---

