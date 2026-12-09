<!-- source: DeepWiki mcp.deepwiki.com · repo cleverhans-lab/cleverhans · page 3 Analysis and Visualization · fetched 2026-11-28 -->

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/plot/image.py](cleverhans/plot/image.py)
- [cleverhans/plot/success_fail.py](cleverhans/plot/success_fail.py)

</details>



This page documents the tools and utilities provided by CleverHans for analyzing and visualizing the results of adversarial attacks. This includes components for generating success-failure curves and tools for image visualization. For information about specific attack implementations, see [Attack Implementations](#2).

## Component Overview

The analysis and visualization components in CleverHans provide essential tools for evaluating and understanding the performance of adversarial attacks and defenses.

```mermaid
graph TD
    A["Analysis & Visualization"]
    A --> B["Success-Failure Curves"]
    A --> C["Image Visualization"]
    
    B --> B1["plot_report_from_path()"]
    B --> B2["plot_report()"]
    B --> B3["make_curve()"]
    
    C --> C1["show()"]
    C --> C2["save()"]
    C --> C3["as_pil()"]
    C --> C4["make_grid()"]
    
    B1 -- "uses" --> B2
    B2 -- "uses" --> B3
```

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317](), [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

## Success-Failure Curves

Success-failure curves are a key visualization technique for evaluating adversarial robustness. They show the trade-off between a model's performance on clean examples (success rate) and its vulnerability to adversarial examples (failure rate) across different confidence thresholds.

### Concept and Purpose

Success-failure curves help answer the question: "How does setting a confidence threshold affect both legitimate user experience and security against adversarial attacks?"

```mermaid
graph LR
    A["Confidence Report"] --> B["make_curve()"]
    B --> C["Curve Data"]
    C --> D["plot_report()"]
    D --> E["Success-Failure Curve Visualization"]
    
    subgraph "Curve Components"
        F["success_optimal"]
        G["fail_optimal"]
        H["success_bounded"]
        I["fail_lower_bound"]
        J["fail_upper_bound"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
```

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Key Functions

1. **`plot_report_from_path`**: Loads a confidence report from disk and plots a success-failure curve.
   - Parameters:
     - `path`: File path to the stored confidence report
     - `success_name`: Key in the report for measuring success rate (default: "clean")
     - `fail_names`: Keys for measuring failure rate (default: ("mc", "bundled"))
     - `is_max_confidence`: Whether to treat the data as the output of a maximum confidence attack

2. **`plot_report`**: Plots a success-failure curve from an already loaded confidence report.

3. **`make_curve`**: Creates the data points for a success-failure curve from a confidence report.
   - Returns five arrays:
     - `fail_optimal`: Failure rates for thresholds ≥ 0.5
     - `success_optimal`: Success rates for thresholds ≥ 0.5
     - `fail_lower_bound`: Lower bound on failure rates for thresholds < 0.5
     - `fail_upper_bound`: Upper bound on failure rates for thresholds < 0.5
     - `success_bounded`: Success rates for thresholds < 0.5

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Understanding the Curve

```mermaid
graph TD
    A["Success-Failure Curve"] --> B["Optimal Region (t ≥ 0.5)"]
    A --> C["Bounded Region (t < 0.5)"]
    
    B --> D["Solid Line"]
    C --> E["Dashed Lines (Upper/Lower Bounds)"]
    
    F["X-Axis: Failure Rate on Adversarial Examples"]
    G["Y-Axis: Success Rate on Clean Examples"]
    
    H["High Confidence Threshold"] --> I["High Success Rate"]
    H --> J["High Failure Rate"]
    
    K["Low Confidence Threshold"] --> L["Low Success Rate"]
    K --> M["Low Failure Rate"]
```

Sources: [cleverhans/plot/success_fail.py:100-118]()

The success-failure curve is divided into two regions:
- **Optimal Region (t ≥ 0.5)**: For thresholds greater than or equal to 0.5, the curve represents the optimal trade-off between success and failure rates (drawn with solid lines).
- **Bounded Region (t < 0.5)**: For thresholds less than 0.5, the curve represents upper and lower bounds on the failure rate (drawn with dashed lines).

The x-axis shows the failure rate on adversarial examples, while the y-axis shows the success rate on clean examples. Each point on the curve corresponds to a different confidence threshold value.

## Image Visualization

CleverHans provides tools for visualizing images, which is particularly useful for examining adversarial examples and comparing them with their clean counterparts.

```mermaid
graph TD
    A["NumPy ndarray"] --> B["as_pil()"]
    B --> C["PIL Image"]
    C --> D["save()"] 
    C --> E["show()"]
    
    F["Image Batch"] --> G["make_grid()"]
    G --> H["Grid Image"]
    H --> D
    H --> E
    
    subgraph "Image Processing"
        I["Normalize"]
        J["Convert to uint8"]
    end
    
    B --> I
    I --> J
    J --> C
```

Sources: [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

### Key Functions

1. **`show`**: Displays an image from a numpy ndarray.
   - Parameters:
     - `ndarray`: The image as a numpy array
     - `min_val`/`max_val`: Optional, minimum/maximum pixel values to properly normalize the image

2. **`save`**: Saves an image to the filesystem.
   - Parameters:
     - `path`: File path to save the image
     - `ndarray`: The image as a numpy array
     - `min_val`/`max_val`: Optional normalization parameters

3. **`as_pil`**: Converts a numpy ndarray to a PIL Image object.
   - Handles different pixel value ranges: [0, 1], [-1, 1], [0, 255]
   - Supports both grayscale and RGB images

4. **`make_grid`**: Arranges a batch of images into a grid.
   - Useful for visualizing multiple examples at once
   - Takes a 4D array (batch_size, rows, cols, channels) and returns a single 2D grid image

Sources: [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

## Integration with Attack Evaluation

The analysis and visualization tools integrate with the attack implementations to provide a comprehensive framework for evaluating adversarial robustness.

```mermaid
graph TD
    A["Model Training"] --> B["Attack Implementation"]
    B --> C["Generate Adversarial Examples"]
    C --> D["Confidence Report Generation"]
    D --> E["Analysis & Visualization"]
    
    E --> F["Success-Failure Curves"]
    E --> G["Image Visualization"]
    
    F --> H["Evaluate Robustness"]
    G --> I["Inspect Adversarial Examples"]
    
    H --> J["Model Improvement"]
    I --> J
    J --> A
```

Sources: [cleverhans/plot/success_fail.py](), [cleverhans/plot/image.py]()

### Workflow Example

A typical workflow for analyzing adversarial robustness might involve:

1. Training a model on clean data
2. Generating adversarial examples using attack implementations
3. Creating a confidence report that evaluates model performance on both clean and adversarial examples
4. Using `plot_report_from_path` to visualize the success-failure curve
5. Using image visualization tools to examine specific adversarial examples
6. Analyzing results to improve model robustness
7. Repeating the process with improved defenses

## Confidence Reports

The success-failure curve visualization relies on confidence reports, which contain information about model predictions on both clean and adversarial examples.

| Key Component | Description |
|---------------|-------------|
| `success_name` | Key in the report for clean examples (default: "clean") |
| `fail_names` | Keys for adversarial examples (default: ("mc", "bundled")) |
| `confidence` | Model confidence scores for each example |
| `correctness` | Boolean values indicating whether predictions were correct |

Sources: [cleverhans/plot/success_fail.py:128-172](), [cleverhans/plot/success_fail.py:195-213]()

The confidence report structure has evolved over time, with the current version using class-based reports rather than dictionary-based reports. The visualization tools support both formats for backward compatibility.

## Summary

The analysis and visualization tools in CleverHans provide essential capabilities for evaluating and understanding adversarial attacks and defenses. The success-failure curves offer a comprehensive view of model robustness across different confidence thresholds, while the image visualization tools allow for detailed inspection of adversarial examples. Together, these components enable researchers and practitioners to thoroughly analyze the vulnerability of machine learning systems to adversarial examples.

---

