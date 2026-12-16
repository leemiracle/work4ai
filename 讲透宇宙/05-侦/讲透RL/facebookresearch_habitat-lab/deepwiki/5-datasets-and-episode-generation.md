<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 5 Datasets and Episode Generation · fetched 2026-11-13 -->

# Datasets and Episode Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [DETAILS.md](DETAILS.md)
- [examples/vln_benchmark.py](examples/vln_benchmark.py)
- [examples/vln_reference_path_follower_example.py](examples/vln_reference_path_follower_example.py)
- [habitat-hitl/habitat_hitl/environment/episode_helper.py](habitat-hitl/habitat_hitl/environment/episode_helper.py)
- [habitat-lab/habitat/core/dataset.py](habitat-lab/habitat/core/dataset.py)
- [test/test_object_nav_task.py](test/test_object_nav_task.py)

</details>



This page provides a high-level overview of how Habitat-Lab handles datasets and episode generation. It covers the fundamental dataset formats, how they are loaded, and the mechanisms for procedurally generating episodes, particularly for rearrangement tasks. Detailed explanations and specific implementations are delegated to child pages.

## Dataset Classes and Loaders

Habitat-Lab defines core abstractions for datasets and episodes to facilitate various embodied agent tasks. The `habitat.core.dataset.Dataset` class [habitat-lab/habitat/core/dataset.py:111-112]() serves as the base for dataset specifications, managing a collection of `habitat.core.dataset.Episode` objects [habitat-lab/habitat/core/dataset.py:58-62](). An `Episode` encapsulates a single task instance, including the agent's initial position and rotation, the scene ID, and task-specific information like goal positions or reference paths [habitat-lab/habitat/core/dataset.py:58-82]().

The `Dataset` class provides utilities for filtering episodes by scene, retrieving specific episodes by index, and iterating through them [habitat-lab/habitat/core/dataset.py:163-192](). It also includes methods for extracting scene names from paths and building content scene filters [habitat-lab/habitat/core/dataset.py:117-151]().

Habitat-Lab supports various scene datasets like ReplicaCAD, HM3D, Gibson, and MatterPort3D, as well as task-specific datasets for PointNav, ObjectNav, Rearrange Pick, EQA, and VLN [DATASETS.md:4-34](). These datasets are typically stored in a `data/` folder with a specific structure [DATASETS.md:1-1]().

For details on the core abstractions and how different dataset types are serialized and loaded, see [Dataset Classes and Loaders](#5.1).

### Dataset Class Hierarchy

```mermaid
graph TD
    A[habitat.core.dataset.Dataset] --> B[habitat.datasets.pointnav.pointnav_dataset.PointNavDatasetV1]
    A --> C[habitat.datasets.object_nav.object_nav_dataset.ObjectNavDatasetV1]
    A --> D[habitat.datasets.rearrange.rearrange_dataset.RearrangeDatasetV0]
    A --> E[habitat.datasets.vln.vln_dataset.VLNDatasetV1]
    A --> F[habitat.datasets.eqa.eqa_dataset.EQADatasetV1]

    subgraph Core Abstractions
        A
        G[habitat.core.dataset.Episode]
        H[habitat.core.dataset.BaseEpisode]
    end

    G --> H
    A -- "manages" --> G
```
Sources:
- [habitat-lab/habitat/core/dataset.py:111-112]()
- [habitat-lab/habitat/core/dataset.py:58-62]()
- [habitat-lab/habitat/core/dataset.py:58-82]()
- [habitat-lab/habitat/core/dataset.py:163-192]()
- [habitat-lab/habitat/core/dataset.py:117-151]()

### Dataset Loading and Configuration

Datasets are loaded using `habitat.make_dataset` [test/test_object_nav_task.py:56-57](), which takes a dataset ID and a configuration object. The configuration specifies parameters such as the dataset type, split (e.g., "train", "val"), and `content_scenes` for partial loading [test/test_object_nav_task.py:80-82](). This allows for efficient loading of subsets of scenes, which is useful for distributed training or specific evaluation scenarios [test/test_object_nav_task.py:86-91]().

The `EpisodeHelper` class [habitat-hitl/habitat_hitl/environment/episode_helper.py:13-14]() provides utilities for managing episode iteration within an environment, allowing users to set the next episode by index or ID [habitat-hitl/habitat_hitl/environment/episode_helper.py:36-48]().

```mermaid
graph TD
    User["User/Training Script"] --> GetConfig["get_config(config_file)"]
    GetConfig --> DatasetConfig["habitat.dataset.config"]
    DatasetConfig --> MakeDataset["habitat.make_dataset(id_dataset, config)"]
    MakeDataset --> HabitatDataset["habitat.Dataset"]
    HabitatDataset -- "contains" --> Episodes["List<habitat.core.dataset.Episode>"]
    HabitatDataset -- "provides" --> SceneIDs["scene_ids"]
    HabitatDataset -- "provides" --> GetSceneEpisodes["get_scene_episodes(scene_id)"]
    HabitatDataset -- "provides" --> GetEpisodeIterator["get_episode_iterator()"]

    subgraph Episode Management
        Env["habitat.Env"]
        Env -- "uses" --> EpisodeHelper["habitat_hitl.environment.episode_helper.EpisodeHelper"]
        EpisodeHelper -- "manages" --> EpisodeIterator["habitat.core.dataset.EpisodeIterator"]
        EpisodeIterator -- "provides" --> CurrentEpisode["current_episode"]
        EpisodeHelper -- "set_next_episode_by_index(idx)" --> EpisodeIterator
        EpisodeHelper -- "set_next_episode_by_id(id)" --> EpisodeIterator
    end

    HabitatDataset --> Env
```
Sources:
- [test/test_object_nav_task.py:56-57]()
- [test/test_object_nav_task.py:80-82]()
- [test/test_object_nav_task.py:86-91]()
- [habitat-hitl/habitat_hitl/environment/episode_helper.py:13-14]()
- [habitat-hitl/habitat_hitl/environment/episode_helper.py:36-48]()

## Rearrange Episode Generator

The `RearrangeEpisodeGenerator` is a key component for creating episodes for rearrangement tasks. Instead of relying on pre-recorded episodes, this generator procedurally creates new task instances by sampling objects, target locations, and scene configurations. This allows for a vast and diverse set of training and evaluation scenarios without the need for manually authored datasets.

The generator leverages various samplers for objects, targets, and scenes, and uses configuration files to define the rules and constraints for episode generation. This includes specifying valid receptacles for objects, object categories, and other task-specific parameters.

For a detailed understanding of the `RearrangeEpisodeGenerator`, its samplers, and configuration options, see [Rearrange Episode Generator](#5.2).

## Asset Processing Scripts

Habitat-Lab provides a suite of scripts under `scripts/habitat_dataset_processing` to prepare 3D assets for use within the simulation environment. This pipeline handles tasks such as decimating high-polygon models to optimize performance, packaging assets into efficient formats, and generating necessary metadata. These scripts are crucial for converting raw 3D data into a format that Habitat-Sim can efficiently render and interact with.

Beyond the main processing pipeline, other scripts in the repository assist with various data-related tasks, ensuring that assets are correctly integrated and optimized for different tasks and simulations.

For more information on the asset processing pipeline and other utility scripts, see [Asset Processing Scripts](#5.3).

Sources:
- [DATASETS.md:1-34]()

---

