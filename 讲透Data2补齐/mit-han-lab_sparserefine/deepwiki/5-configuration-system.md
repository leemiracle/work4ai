<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/sparserefine · page 5 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/default.yaml](configs/default.yaml)
- [sparserefine/utils/instantiators.py](sparserefine/utils/instantiators.py)

</details>



The SparseRefine codebase leverages [Hydra](https://hydra.cc/) for its configuration system, providing a flexible and extensible way to manage experiment parameters. This page offers a high-level overview of the Hydra config tree structure, how configurations are composed, and the conventions used for interpolation. The system is designed to allow easy modification of various components, from data loading and model architecture to training parameters and logging.

For detailed information on specific aspects of the configuration system, please refer to the child pages:
- [Config Groups and Composition](#5.1) covers the `defaults` list, `_target_` instantiation, `${data.*}` interpolation, and overriding configurations from the command-line interface (CLI).
- [Experiment Configs per Baseline](#5.2) provides examples of experiment configuration files for different baselines like HRNet-W48, SegFormer-B5, Mask2Former-T/L, and SegNeXt-L, including their baseline and threshold choices.

## Hydra Config Tree Overview

The core of the configuration system is built around a hierarchical structure of YAML files. These files define various components of the training pipeline, such as the model, optimizer, scheduler, losses, metrics, trainer, loggers, and callbacks. The `configs/default.yaml` file serves as the entry point, defining a `defaults` list that specifies which configuration groups to load.

The `instantiate_*` utility functions in `sparserefine/utils/instantiators.py` are crucial for converting these declarative configurations into executable Python objects. They take a `DictConfig` object (representing a part of the Hydra configuration) and use `hydra.utils.instantiate` to create instances of classes or call functions specified within the configuration.

### Configuration Instantiation Flow

The following diagram illustrates how the main components of the training system are instantiated from the Hydra configuration.

```mermaid
graph TD
    A[scripts/train.py] --> B{Load Hydra Config};
    B --> C[DictConfig];

    C --> D[instantiate_data(cfg)];
    D --> D1[cfg.data.loaders];
    D1 --> D2[DataModule];
    D2 --> D3[L.LightningDataModule];

    C --> E[instantiate_model(cfg)];
    E --> E1[cfg.model];
    E1 --> E2[model = instantiate(cfg.model)];
    E --> E3[cfg.optimizer];
    E3 --> E4[optimizer = instantiate(cfg.optimizer, params=model.parameters())];
    E --> E5[cfg.scheduler];
    E5 --> E6[scheduler = instantiate(cfg.scheduler, optimizer=optimizer)];
    E --> E7[cfg.losses];
    E7 --> E8[losses = LossCollection(**instantiate(cfg.losses))];
    E --> E9[cfg.metrics];
    E9 --> E10[metrics = MetricCollection(dict(instantiate(cfg.metrics)))];
    E --> E11[ModelModule];
    E11 --> E12[L.LightningModule];

    C --> F[instantiate_trainer(cfg)];
    F --> F1[cfg.loggers];
    F1 --> F2[loggers = [instantiate(logger) for logger in cfg.loggers.values()]];
    F --> F3[cfg.callbacks];
    F3 --> F4[callbacks = [instantiate(callback) for callback in cfg.callbacks.values()]];
    F --> F5[cfg.trainer];
    F5 --> F6[L.Trainer(**instantiate(cfg.trainer), logger=loggers, callbacks=callbacks)];

    D3 & E12 & F6 --> G[Training Process];
```
Sources: [sparserefine/utils/instantiators.py:1-39](), [configs/default.yaml:1-11]()

## Defaults List and Configuration Composition

The `defaults` list in `configs/default.yaml` is central to how configurations are composed. It specifies a list of configuration groups that Hydra should load and merge. Each item in the `defaults` list typically refers to a directory within the `configs` folder, allowing for modular organization of configuration components. For example, `data: ???` indicates that a `data` configuration group must be provided, while `losses: default` points to a specific default configuration for losses.

This mechanism enables building complex configurations by combining smaller, reusable parts. For details on how this composition works and how to override default values, see [Config Groups and Composition](#5.1).

```mermaid
graph TD
    A[configs/default.yaml] --> B{defaults:};
    B --> C[data: ???];
    B --> D[model: ???];
    B --> E[optimizer: ???];
    B --> F[scheduler: ???];
    B --> G[losses: default];
    B --> H[metrics: default];
    B --> I[trainer: default];
    B --> J[loggers: default];
    B --> K[callbacks: default];

    subgraph Configuration Groups
        C1[configs/data/*.yaml]
        D1[configs/model/*.yaml]
        E1[configs/optimizer/*.yaml]
        F1[configs/scheduler/*.yaml]
        G1[configs/losses/default.yaml]
        H1[configs/metrics/default.yaml]
        I1[configs/trainer/default.yaml]
        J1[configs/loggers/default.yaml]
        K1[configs/callbacks/default.yaml]
    end

    C --> C1;
    D --> D1;
    E --> E1;
    F --> F1;
    G --> G1;
    H --> H1;
    I --> I1;
    J --> J1;
    K --> K1;

    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style H1 fill:#fff,stroke:#333,stroke-width:2px
    style I1 fill:#fff,stroke:#333,stroke-width:2px
    style J1 fill:#fff,stroke:#333,stroke-width:2px
    style K1 fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [configs/default.yaml:1-11]()

## `_target_` Instantiation and Interpolation

Hydra's `_target_` key is used to specify the Python class or function to be instantiated. When `hydra.utils.instantiate` is called, it looks for this key and uses the specified path to import and create an object. Other keys in the same dictionary are passed as arguments to the constructor or function.

Interpolation, denoted by `${...}`, allows values from one part of the configuration to be referenced in another. This is particularly useful for creating dynamic configurations, such as setting the output directory based on the run ID (`run.dir: ${hydra:runtime.output_dir}`).

For a deeper dive into `_target_` usage and various interpolation patterns, refer to [Config Groups and Composition](#5.1).

## Experiment-Specific Configurations

The codebase includes a set of experiment configuration files, typically found under `configs/experiment/`, that combine various configuration groups to define specific training runs. These files often specify the baseline model, dataset, and other parameters tailored for a particular experiment.

For examples of these experiment configurations and how they are structured for different baselines, see [Experiment Configs per Baseline](#5.2).
Sources: [configs/default.yaml:13-21]()

---

