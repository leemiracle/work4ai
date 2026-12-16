<!-- source: DeepWiki mcp.deepwiki.com · repo AbertayMachineLearningGroup/CryptoKnight · page 5 Datasets and Experimental Results · fetched 2026-11-16 -->

# Datasets and Experimental Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/dist/testing](data/dist/testing)
- [data/dist/training](data/dist/training)

</details>



The `data/` directory in CryptoKnight serves as the centralized repository for generated cryptographic samples, extracted dynamic binary instrumentation features, dataset scale splits, and empirical evaluation artifacts. This subsystem manages the transition from raw binary execution traces into structured feature vectors used by the Deep Convolutional Neural Network (DCNN).

For an overview of how these datasets are produced and evaluated, refer to the following child pages:
- For distribution file structures and dataset scales, see [Distribution Files and Scales](#5.1).
- For experimental ablation variants and training metrics, see [Ablation Experiments (data/dist/main)](#5.2).

---

## 5.1 Distribution Files and Scales

The distribution files within the `data/` directory store flattened feature vectors emitted by the dynamic binary instrumentation pintool. Each line in a distribution file represents a single compiled cryptographic sample, formatted as a classification label followed by a semicolon and a colon-delimited feature matrix (`label;feature_matrix`). The dataset uses a standard split (such as a 75/25 training-to-testing ratio) to evaluate model generalization. 

Additionally, CryptoKnight organizes datasets across multiple scaling tiers—specifically directories `1`, `3`, `10`, `50`, and `100`—to test model robustness under varying sample densities and class distributions. These scale directories isolate experimental runs and determine how data volume affects classification convergence.

For full technical details, formatting specifications, and scale directory structures, see [Distribution Files and Scales](#5.1).

```mermaid
graph TD
    A["RootDataDirectory"] --> B["TrainingDistributionFile"]
    A --> C["TestingDistributionFile"]
    A --> D["ScaleDirectory1"]
    A --> E["ScaleDirectory10"]
    
    B --> F["FeatureMatrixFormat"]
    C --> F
    F --> G["LabelAndColonDelimitedVectors"]

    style A fill:#none,stroke:#000,stroke-width:2px
    style B fill:#none,stroke:#000,stroke-width:2px
    style C fill:#none,stroke:#000,stroke-width:2px
    style D fill:#none,stroke:#000,stroke-width:2px
    style E fill:#none,stroke:#000,stroke-width:2px
    style F fill:#none,stroke:#000,stroke-width:2px
    style G fill:#none,stroke:#000,stroke-width:2px
```

*Figure 1: Natural Language to Code Entity Mapping for Distribution Scales.*

Sources: `data/dist/training()`, `data/dist/testing()`

---

## 5.2 Ablation Experiments (data/dist/main)

To measure the contribution of individual feature extraction mechanisms, CryptoKnight maintains specialized ablation directories under `data/dist/main`. These experiments evaluate the performance impact of disabling specific instrumentation features, resulting in three primary experimental variants:
1. `normal`: The baseline configuration including all basic block, loop, and entropy features.
2. `no_ent`: A variant where Shannon entropy calculations are disabled during dynamic instrumentation.
3. `no_loops`: A variant with basic-block loop tracking disabled.

Each experiment variant records detailed evaluation artifacts including convergence logs (`conv.data`), loss trajectories (`loss`), and accuracy benchmarks (`accuracy`). Additional datasets such as `data/dist/10/data` provide fine-grained intermediate states for validation.

For comprehensive documentation on ablation variants, metric schemas, and specific performance outcomes, see [Ablation Experiments (data/dist/main)](#5.2).

```mermaid
graph TD
    Root["AblationRoot(data/dist/main)"] --> Normal["VariantNormal"]
    Root --> NoEnt["VariantNoEnt"]
    Root --> NoLoops["VariantNoLoops"]
    
    Normal --> MetricsN["AccuracyLossConvData"]
    NoEnt --> MetricsNE["AccuracyLossConvData"]
    NoLoops --> MetricsNL["AccuracyLossConvData"]

    style Root fill:#none,stroke:#000,stroke-width:2px
    style Normal fill:#none,stroke:#000,stroke-width:2px
    style NoEnt fill:#none,stroke:#000,stroke-width:2px
    style NoLoops fill:#none,stroke:#000,stroke-width:2px
    style MetricsN fill:#none,stroke:#000,stroke-width:2px
    style MetricsNE fill:#none,stroke:#000,stroke-width:2px
    style MetricsNL fill:#none,stroke:#000,stroke-width:2px
```

*Figure 2: Natural Language to Code Entity Mapping for Ablation Experiments.*

Sources: `.gitignore()`, `data/dist/training()`

---

