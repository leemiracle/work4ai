<!-- source: DeepWiki mcp.deepwiki.com · repo deepchecks/deepchecks · page 4 Vision Module · fetched 2026-11-28 -->

# Vision Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepchecks/tabular/base_checks.py](deepchecks/tabular/base_checks.py)
- [deepchecks/tabular/model_base.py](deepchecks/tabular/model_base.py)
- [deepchecks/tabular/suite.py](deepchecks/tabular/suite.py)
- [deepchecks/vision/base_checks.py](deepchecks/vision/base_checks.py)
- [deepchecks/vision/context.py](deepchecks/vision/context.py)
- [deepchecks/vision/metrics_utils/detection_precision_recall.py](deepchecks/vision/metrics_utils/detection_precision_recall.py)
- [deepchecks/vision/suite.py](deepchecks/vision/suite.py)
- [deepchecks/vision/utils/vision_properties.py](deepchecks/vision/utils/vision_properties.py)
- [tests/vision/base/test_vision_data.py](tests/vision/base/test_vision_data.py)
- [tests/vision/utils_tests/metrics_test.py](tests/vision/utils_tests/metrics_test.py)

</details>



The Vision Module in Deepchecks provides a comprehensive framework for validating and testing computer vision models and datasets. This module extends the core Deepchecks functionality with specialized components tailored to handle image data, supporting classification, object detection, and semantic segmentation tasks.

## Purpose and Scope

The Vision Module is designed to help data scientists and ML engineers identify and diagnose issues in computer vision datasets and models through automated testing. It enables validation of data quality, model performance, distribution shifts, and more in visual data.

This document covers the architecture, key components, and workflows of the Vision Module. For information about tabular data validation, see [Tabular Module](#3). For text data validation, see [NLP Module](#5).

## Core Concepts

### Task Types

The Vision Module supports three primary computer vision tasks:

```mermaid
graph TD
    A["Vision Tasks"] --> B["Classification"]
    A --> C["Object Detection"]
    A --> D["Semantic Segmentation"]
    
    B --> B1["Single label per image"]
    C --> C1["Multiple bounding boxes with labels"]
    D --> D1["Pixel-level classification"]
```

Sources: [deepchecks/vision/context.py:68-70](), [tests/vision/base/test_vision_data.py:46-49]()

### Data Representation

The module uses the `VisionData` class as the primary container for vision datasets:

```mermaid
classDiagram
    class VisionData {
        batch_loader
        task_type: TaskType
        number_of_images_cached: int
        +init_cache()
        +update_cache()
        +get_observed_classes()
    }
    
    VisionData --> TaskType
    
    class TaskType {
        CLASSIFICATION
        OBJECT_DETECTION
        SEMANTIC_SEGMENTATION
    }
    
    class "Batch Loader" {
        loader
        +__iter__()
        +__next__()
    }
    
    VisionData --> "Batch Loader"
```

Sources: [tests/vision/base/test_vision_data.py:24-25](), [deepchecks/vision/context.py:68-70]()

## Architecture

The Vision Module follows a similar architecture to the core Deepchecks framework, with specialized components for vision tasks:

```mermaid
graph TD
    A["Vision Module"] --> B["VisionData"]
    A --> C["Context"]
    A --> D["Checks"]
    A --> E["Suite"]
    
    subgraph "Check Types"
        D --> F["SingleDatasetCheck"]
        D --> G["TrainTestCheck"]
        D --> H["ModelOnlyCheck"]
    end
    
    B --> I["Dataset Validation"]
    B --> J["Data Caching"]
    
    C --> K["Check Execution"]
    C --> L["Result Processing"]
    
    E --> M["Check Organization"]
    E --> N["Parallel Execution"]
```

Sources: [deepchecks/vision/base_checks.py:23-27](), [deepchecks/vision/context.py:25-35](), [deepchecks/vision/suite.py:30-33]()

### Context

The `Context` class serves as the execution environment for checks, providing access to datasets and managing check execution:

```mermaid
classDiagram
    class Context {
        train: VisionData
        test: VisionData
        task_type: TaskType
        random_state: int
        with_display: bool
        +have_test()
        +assert_task_type()
        +get_data_by_kind()
        +finalize_check_result()
    }
    
    Context --> VisionData : train
    Context --> VisionData : test
    Context --> TaskType
    
    class DatasetKind {
        TRAIN
        TEST
    }
    
    Context ..> DatasetKind : uses
```

Sources: [deepchecks/vision/context.py:11-129]()

## Check Framework

The Vision Module provides three types of checks for different validation scenarios:

### SingleDatasetCheck

Used for validating properties of a single dataset (either train or test), such as class distribution or image properties.

```python
class SingleDatasetCheck(SingleDatasetBaseCheck):
    context_type = Context
    
    def run(self, dataset: VisionData, random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context, dataset_kind: DatasetKind):
        # Optional initialization
        
    def update(self, context: Context, batch: Any, dataset_kind: DatasetKind):
        # Process batch data
        
    def compute(self, context: Context, dataset_kind: DatasetKind) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:30-73]()

### TrainTestCheck

Used for comparing properties between train and test datasets, such as distribution drift or label shifts.

```python
class TrainTestCheck(TrainTestBaseCheck):
    context_type = Context
    
    def run(self, train_dataset: VisionData, test_dataset: VisionData,
            random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context):
        # Optional initialization
        
    def update(self, context: Context, batch: Any, dataset_kind: DatasetKind):
        # Process batch data
        
    def compute(self, context: Context) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:75-132]()

### ModelOnlyCheck

Used for validating properties of a model without requiring datasets.

```python
class ModelOnlyCheck(ModelOnlyBaseCheck):
    context_type = Context
    
    def run(self, model, random_state: int = 42, with_display: bool = True) -> CheckResult:
        # Implementation...
        
    def initialize_run(self, context: Context):
        # Optional initialization
        
    def compute(self, context: Context) -> CheckResult:
        # Compute final result
```

Sources: [deepchecks/vision/base_checks.py:135-166]()

## Vision Suites

The `Suite` class organizes multiple checks into a coherent test suite, handling their execution and result aggregation:

```mermaid
classDiagram
    class Suite {
        checks: Dict
        name: str
        +run(train_dataset, test_dataset, random_state, with_display, max_samples, run_single_dataset)
        +supported_checks()
        -_update_loop()
    }
    
    Suite --> "many" Check : contains
    Suite --> Context : creates
    Suite --> SuiteResult : produces
    
    class SuiteResult {
        results: List[CheckResult]
        +show()
        +save_as_html()
    }
```

Sources: [deepchecks/vision/suite.py:33-176]()

The execution flow for a suite involves:

1. Creating a Context with the provided datasets
2. Initializing all checks
3. Processing batches of data for both train and test datasets
4. Computing final results for each check
5. Aggregating results into a SuiteResult

## Metrics and Evaluation

The Vision Module provides specialized metrics for different computer vision tasks:

### Object Detection Metrics

For object detection tasks, metrics include:

```mermaid
graph TD
    A["Object Detection Metrics"] --> B["Average Precision (AP)"]
    A --> C["Average Recall (AR)"]
    
    B --> D["AP@0.5 (Pascal VOC style)"]
    B --> E["AP@0.5:0.95 (COCO style)"]
    
    C --> F["AR@1 (top prediction)"]
    C --> G["AR@10 (top 10 predictions)"]
    C --> H["AR@100 (top 100 predictions)"]
    
    B --> I["Area-based metrics"]
    I --> J["AP small"]
    I --> K["AP medium"]
    I --> L["AP large"]
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:39-391]()

The `ObjectDetectionAveragePrecision` class calculates metrics following the COCO evaluation protocol:

```python
class ObjectDetectionAveragePrecision(AveragePrecisionRecall, ObjectDetectionMetricMixin):
    """Calculate average precision and recall for object detection.
    
    Parameters:
    - max_dets: Maximum number of detections per class
    - area_range: Slices for small/medium/large buckets
    - return_option: 'ap' for precision, 'ar' for recall, None for all
    """
```

Sources: [deepchecks/vision/metrics_utils/detection_precision_recall.py:380-391](), [tests/vision/utils_tests/metrics_test.py:48-106]()

### Semantic Segmentation Metrics

For semantic segmentation, the module includes:

- Mean Dice coefficient
- Mean IoU (Intersection over Union)
- Per-sample metrics

Sources: [tests/vision/utils_tests/metrics_test.py:108-136]()

## Data Processing and Validation

The `VisionData` class performs extensive validation to ensure images and labels are in the correct format for each task type:

- For classification: Validates image dimensions and label formats
- For object detection: Validates bounding box formats
- For semantic segmentation: Validates segmentation masks

The module automatically handles different input formats and performs appropriate transformations.

Sources: [tests/vision/base/test_vision_data.py:52-251]()

## Vision Properties System

The Vision Module includes a properties system for extracting features from images:

```mermaid
graph TD
    A["Vision Properties"] --> B["Images Properties"]
    A --> C["Labels Properties"]
    A --> D["Predictions Properties"]
    
    B --> E["Image attributes"]
    E --> E1["Brightness"]
    E --> E2["Contrast"]
    E --> E3["Sharpness"]
    
    C --> F["Label distributions"]
    D --> G["Prediction distributions"]
```

Sources: [deepchecks/vision/utils/vision_properties.py:11-108]()

## Integration and Workflow

The typical workflow for using the Vision Module:

```mermaid
sequenceDiagram
    participant User
    participant VisionData
    participant Suite
    participant Context
    participant Checks
    
    User->>VisionData: Create train_dataset
    User->>VisionData: Create test_dataset
    User->>Suite: Create suite with checks
    User->>Suite: Run suite
    
    Suite->>Context: Create context
    Context->>VisionData: Initialize caches
    
    loop For each batch in datasets
        Context->>VisionData: Process batch
        VisionData->>Checks: Update with batch data
    end
    
    Checks->>Suite: Compute results
    Suite->>User: Return SuiteResult
    User->>Suite: Display or save results
```

Sources: [deepchecks/vision/suite.py:42-134](), [deepchecks/vision/base_checks.py:36-59]()

## Comparison with Other Modules

While the Vision Module follows a similar architecture to the Tabular Module, there are some key differences:

| Feature | Vision Module | Tabular Module |
|---------|---------------|----------------|
| Data Container | `VisionData` wrapping batch loaders | `Dataset` wrapping DataFrames |
| Task Types | Classification, Object Detection, Semantic Segmentation | Classification, Regression |
| Batch Processing | Processes data in batches | Processes entire dataset at once |
| Metrics | Specialized vision metrics (AP, AR, IoU) | Statistical and ML metrics |
| Properties | Image-based properties | Feature-based properties |

Sources: [deepchecks/vision/base_checks.py:11-167](), [deepchecks/tabular/base_checks.py:11-169]()

## Conclusion

The Vision Module provides a comprehensive framework for validating computer vision datasets and models. By extending the core Deepchecks functionality with vision-specific components, it enables thorough testing and validation of image data and models across various computer vision tasks.

---

