<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 25 Image Quality Metrics · fetched 2026-11-19 -->

# Image Quality Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/metrics/__init__.py](diffsynth/metrics/__init__.py)
- [diffsynth/utils/state_dict_converters/image_metrics.py](diffsynth/utils/state_dict_converters/image_metrics.py)
- [docs/en/Model_Details/Image-Quality-Metrics.md](docs/en/Model_Details/Image-Quality-Metrics.md)
- [docs/en/Model_Details/Overview.md](docs/en/Model_Details/Overview.md)
- [docs/zh/Model_Details/Image-Quality-Metrics.md](docs/zh/Model_Details/Image-Quality-Metrics.md)
- [docs/zh/Model_Details/Overview.md](docs/zh/Model_Details/Overview.md)

</details>



The `diffsynth.metrics` module provides a comprehensive suite of evaluation tools designed to assess generated images across multiple dimensions: text-to-image alignment, aesthetic quality, human preference, and statistical distribution [docs/en/Model_Details/Image-Quality-Metrics.md:3-3](). These metrics serve both as standalone evaluation tools and as reward models for training feedback loops.

### Metric Framework Architecture

All metrics in DiffSynth-Studio inherit from a base `Metric` class [diffsynth/metrics/__init__.py:3-3](), ensuring a consistent interface for model loading via `from_pretrained` and score calculation via `compute` or `evaluate` [docs/en/Model_Details/Image-Quality-Metrics.md:33-37, 102-102]().

The following diagram illustrates the relationship between the metric classes and their specialized categories:

**Metric Hierarchy and Category Mapping**
```mermaid
graph TD
    subgraph "Base Classes"
        [Metric] --> [AestheticMetric]
        [Metric] --> [RewardModelBase]
        [Metric] --> [DistributionMetric]
    end

    subgraph "Preference & Aesthetic"
        [PickScoreMetric]
        [ImageRewardMetric]
        [HPSv2Metric]
        [HPSv3Metric]
        [CLIPMetric]
        [BioCLIPMetric]
        [AestheticMetric]
    end

    subgraph "Reward & Distribution"
        [UnifiedReward2Metric]
        [UnifiedRewardEditMetric]
        [QwenImageBenchMetric]
        [FIDMetric]
        [LPIPSMetric]
    end

    [RewardModelBase] -.-> [PickScoreMetric]
    [RewardModelBase] -.-> [UnifiedReward2Metric]
    [DistributionMetric] -.-> [FIDMetric]
```
**Sources:** [diffsynth/metrics/__init__.py:1-32](), [docs/en/Model_Details/Image-Quality-Metrics.md:43-54]()

### Preference and Aesthetic Metrics
These metrics focus on evaluating individual images against human preferences or inherent visual quality. They typically utilize CLIP-based backbones or specialized aesthetic predictors.

*   **Human Preference:** Models like `PickScoreMetric`, `ImageRewardMetric`, and `HPSv2/v3Metric` are trained on human preference datasets to predict which images users would prefer [docs/en/Model_Details/Image-Quality-Metrics.md:45-48]().
*   **Semantic Alignment:** `CLIPMetric` and `BioCLIPMetric` measure the cosine similarity between image and text embeddings to ensure the generation follows the prompt [docs/en/Model_Details/Image-Quality-Metrics.md:49-49]().
*   **Visual Quality:** `AestheticMetric` operates without a prompt, scoring images based on composition, color, and clarity [docs/en/Model_Details/Image-Quality-Metrics.md:143-154]().

For details on usage and model loading, see [Preference and Aesthetic Metrics](#25.1).

**Sources:** [diffsynth/metrics/__init__.py:2-11](), [docs/en/Model_Details/Image-Quality-Metrics.md:56-78]()

### Reward Models and Distribution Metrics
This category includes advanced Multi-modal Large Language Model (MLLM) based metrics and dataset-level statistical evaluations.

*   **MLLM Evaluation:** `UnifiedReward2Metric` and `QwenImageBenchMetric` provide multi-dimensional scoring (e.g., text alignment, visual coherence) rather than a single scalar [docs/en/Model_Details/Image-Quality-Metrics.md:80-106]().
*   **Editing Assessment:** `UnifiedRewardEditMetric` is specialized for image editing tasks, measuring instruction following and over-editing by comparing source and edited images [docs/en/Model_Details/Image-Quality-Metrics.md:112-140]().
*   **Distribution Quality:** `FIDMetric` (Fréchet Inception Distance) compares the feature distribution of a generated set against a reference set to measure overall model performance [docs/en/Model_Details/Image-Quality-Metrics.md:156-171]().

For details on training feedback loops and distribution analysis, see [Reward Models and Distribution Metrics](#25.2).

**Sources:** [diffsynth/metrics/__init__.py:12-14](), [docs/en/Model_Details/Image-Quality-Metrics.md:80-140]()

### State Dict Conversion
The metrics module includes specialized converters in `diffsynth.utils.state_dict_converters.image_metrics` to handle weights from various sources (OpenCLIP, ImageReward, etc.), ensuring compatibility with the internal model architectures.

**Code Entity Space to Model Architecture Mapping**
```mermaid
graph LR
    subgraph "Converters"
        [ImageMetricsCLIPStateDictConverter]
        [ImageMetricsOpenCLIPStateDictConverter]
        [ImageMetricsImageRewardStateDictConverter]
        [ImageMetricsHPSv3StateDictConverter]
    end

    subgraph "Internal Models"
        [CLIPMetric]
        [PickScoreMetric]
        [ImageRewardMetric]
        [HPSv3Metric]
    end

    [ImageMetricsCLIPStateDictConverter] --> [CLIPMetric]
    [ImageMetricsOpenCLIPStateDictConverter] --> [PickScoreMetric]
    [ImageMetricsImageRewardStateDictConverter] --> [ImageRewardMetric]
    [ImageMetricsHPSv3StateDictConverter] --> [HPSv3Metric]
```
**Sources:** [diffsynth/utils/state_dict_converters/image_metrics.py:4-104]()

### Summary Table

| Metric | Input Type | Output Type | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `PickScore` | Prompt + Image | Scalar Score | General Preference |
| `ImageReward` | Prompt + Image | Scalar Score | Human Alignment |
| `Aesthetic` | Image Only | Scalar Score | Visual Appeal |
| `QwenImageBench` | Prompt + Image | Dict (Multi-level) | Detailed Diagnostics |
| `UnifiedRewardEdit` | Instruction + Source + Result | Dict (Editing/Over-edit) | Image Editing |
| `FID` | Image Directory (Ref vs Gen) | Scalar Distance | Dataset Distribution |

**Sources:** [docs/en/Model_Details/Image-Quality-Metrics.md:43-54]()

---

