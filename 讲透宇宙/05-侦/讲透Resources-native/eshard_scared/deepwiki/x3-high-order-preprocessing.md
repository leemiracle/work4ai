<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page High-Order Preprocessing · fetched 2026-11-16 -->

# High-Order Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py](tests/preprocesses/test_preprocesses_absolute_difference_combination.py)
- [tests/preprocesses/test_preprocesses_centered_product.py](tests/preprocesses/test_preprocesses_centered_product.py)
- [tests/preprocesses/test_preprocesses_difference_combination.py](tests/preprocesses/test_preprocesses_difference_combination.py)
- [tests/preprocesses/test_preprocesses_product_combination.py](tests/preprocesses/test_preprocesses_product_combination.py)

</details>



## Purpose and Scope

This document covers high-order preprocessing techniques available in the `scared` framework for side-channel analysis. These techniques allow for combining multiple points or regions within trace data to reveal higher-order statistical relationships and leakages that might not be visible in first-order analysis. High-order preprocessing is particularly useful for analyzing implementations protected with countermeasures like masking, where leakage may be distributed across multiple points in time.

For information about basic preprocessing operations applied to single points, see [First-Order Preprocessing](#4.4.1).

## Overview of High-Order Preprocessing

The `scared` framework provides several high-order preprocessing techniques that can be applied to trace data to enhance side-channel analysis. These techniques operate by combining different points or regions of trace data through various mathematical operations.

```mermaid
classDiagram
    class HighOrderPreprocess {
        <<abstract>>
        +__call__(traces)
        #_combine(traces)
        #_compute(traces, frame_1, frame_2)
    }
    
    class Difference {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class AbsoluteDifference {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class Product {
        +__init__(frame_1, frame_2, mode, distance, precision)
        #_compute(traces, frame_1, frame_2)
    }
    
    class CenteredProduct {
        +__init__(frame_1, frame_2, mode, distance, precision, mean)
        #_compute(traces, frame_1, frame_2)
    }
    
    HighOrderPreprocess <|-- Difference
    HighOrderPreprocess <|-- AbsoluteDifference
    HighOrderPreprocess <|-- Product
    HighOrderPreprocess <|-- CenteredProduct
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py]()
- [tests/preprocesses/test_preprocesses_product_combination.py]()
- [tests/preprocesses/test_preprocesses_centered_product.py]()

## Available Preprocessing Techniques

The `scared` framework provides four main high-order preprocessing techniques:

| Technique | Description | Mathematical Operation |
|-----------|-------------|------------------------|
| `Difference` | Computes the difference between points or regions | `a - b` |
| `AbsoluteDifference` | Computes the absolute value of the difference | `|a - b|` |
| `Product` | Multiplies points or regions | `a * b` |
| `CenteredProduct` | Multiplies mean-centered points or regions | `(a - mean(a)) * (b - mean(b))` |

Each of these techniques can be applied in different modes of operation to combine trace points in various ways.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_product_combination.py:29-31]()
- [tests/preprocesses/test_preprocesses_centered_product.py:29-31]()

## Modes of Operation

High-order preprocessing can be applied in different modes that determine how points are combined:

```mermaid
graph TD
    subgraph "Operating Modes"
        direction TB
        F["full (default)"] --> FM["Combines all points of frame_1<br>with all points of frame_2"]
        S["same"] --> SM["Combines points at same<br>positions in frame_1 and frame_2"]
    end
    
    subgraph "Distance Mode"
        direction TB
        D["distance parameter"] --> DM["Combines points in frame_1<br>with points at distance d"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_product_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:82-93]()
- [tests/preprocesses/test_preprocesses_centered_product.py:82-93]()

### Full Mode (Default)

In full mode (default), the preprocessing functions combine all points from the specified frames. If two frames are specified, each point in the first frame is combined with each point in the second frame. If only one frame is specified, all combinations of points within that frame are computed.

### Same Mode

In same mode, points at the same position in two frames are combined. This requires both frames to have the same length. This mode is useful when analyzing signals where leakage is expected to occur at the same relative position in different parts of the trace.

### Distance-Based Combination

When using the `distance` parameter, each point in the specified frame is combined with the point that is exactly `distance` samples away from it. This is useful for analyzing time-shifted leakage.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_product_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:111-120]()
- [tests/preprocesses/test_preprocesses_centered_product.py:111-120]()

## Parameter Configuration

All high-order preprocessing techniques accept several parameters that control their behavior:

| Parameter | Description |
|-----------|-------------|
| `frame_1` | First frame of points to consider (slice, index, or iterable) |
| `frame_2` | Second frame of points to consider (optional) |
| `mode` | Mode of operation: 'full' (default) or 'same' |
| `distance` | Distance between points (for distance-based combination) |
| `precision` | Output data type precision ('float32' by default) |
| `mean` | Pre-computed mean (only for CenteredProduct) |

```mermaid
graph LR
    subgraph "Parameter Types"
        direction TB
        F1["frame_1/frame_2"] --> |"Options"| FO["1. slice (e.g., slice(0,50))<br>2. single point (e.g., 50)<br>3. iterable (e.g., range(60))"]
        M["mode"] --> |"Options"| MO["1. 'full' (default)<br>2. 'same'"]
        D["distance"] --> |"Requirements"| DR["1. Positive integer<br>2. Not used with frame_2<br>3. Not used with mode='same'"]
        P["precision"] --> |"Options"| PO["1. 'float32' (default)<br>2. 'float64'"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_product_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:33-68]()
- [tests/preprocesses/test_preprocesses_centered_product.py:33-68]()

## Operation Modes Illustrated

The operation of high-order preprocessing techniques varies depending on the configuration:

```mermaid
graph TD
    subgraph "Two Frames Mode (frame_1 and frame_2)"
        direction TB
        TF["Traces"] --> FA["frame_1 (e.g., slice(0,50))"]
        TF --> FB["frame_2 (e.g., slice(50,100))"]
        FA --> OP1["Operation (e.g., Difference)"]
        FB --> OP1
        OP1 --> R1["Result: Combination of all<br>points or point-to-point"]
    end
    
    subgraph "Single Frame Mode (frame_1 only)"
        direction TB
        TF2["Traces"] --> FC["frame_1 (e.g., slice(0,50))"]
        FC --> OP2["Operation (e.g., Product)"]
        OP2 --> R2["Result: All combinations<br>of points within frame"]
    end
    
    subgraph "Distance Mode (frame_1 with distance)"
        direction TB
        TF3["Traces"] --> FD["frame_1 (e.g., slice(0,50))"]
        FD --> OP3["Operation with distance (e.g., 5)"]
        OP3 --> R3["Result: Each point combined with<br>point at distance d"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_product_combination.py:33-120]()
- [tests/preprocesses/test_preprocesses_centered_product.py:33-120]()

## Usage in Side-Channel Analysis Pipeline

High-order preprocessing techniques fit into the overall side-channel analysis workflow as follows:

```mermaid
graph LR
    subgraph "Side-Channel Analysis Workflow"
        direction LR
        T["Traces"] --> C["Container"]
        C --> P["Preprocessing"]
        subgraph "High-Order Preprocessing"
            direction TB
            P --> HOP["High-Order Preprocessors"]
            HOP --> DF["Difference"]
            HOP --> AD["AbsoluteDifference"]
            HOP --> PD["Product"]
            HOP --> CP["CenteredProduct"]
        end
        HOP --> PC["Processed Container"]
        PC --> A["Attack"]
        A --> D["Distinguisher"]
        D --> R["Results"]
    end
```

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_product_combination.py:123-126]()
- [tests/preprocesses/test_preprocesses_centered_product.py:123-126]()

## Implementation Details

### Data Type Handling

All high-order preprocessing techniques automatically determine the appropriate output data type based on the input traces. The output type will be at least `float32` to ensure sufficient precision for the computed values. You can explicitly specify a higher precision using the `precision` parameter.

For integer input types, the output will be promoted to floating-point to properly handle the mathematical operations that might result in non-integer values or to prevent overflow.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:134-148]()
- [tests/preprocesses/test_preprocesses_product_combination.py:134-148]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:134-151]()
- [tests/preprocesses/test_preprocesses_centered_product.py:143-157]()

### Special Case: CenteredProduct

The `CenteredProduct` preprocessor has an additional `mean` parameter that allows providing a pre-computed mean. This can be useful for ensuring consistent centering across multiple analyses or when working with large datasets where computing the mean multiple times would be inefficient.

Sources:
- [tests/preprocesses/test_preprocesses_centered_product.py:129-135]()

## Error Handling

The high-order preprocessing functions include extensive error checking to ensure valid parameter combinations:

1. When using mode='same', both frames must have the same length
2. The distance parameter cannot be used with frame_2 or mode='same'
3. Distance must be a positive integer
4. Mode must be either 'full' or 'same'

Invalid parameter combinations will raise appropriate exceptions with descriptive error messages.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_product_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:71-108]()
- [tests/preprocesses/test_preprocesses_centered_product.py:71-108]()

## Performance Considerations

When working with large trace sets, high-order preprocessing can significantly increase the dimensionality of the data, as it creates combinations of points. For example, combining two frames of 50 points each in full mode produces 2,500 output points per trace. It's important to consider memory requirements and processing time when applying these techniques to large datasets.

The precision parameter allows balancing between numerical precision and memory usage/computational efficiency.

Sources:
- [tests/preprocesses/test_preprocesses_difference_combination.py:151-168]()
- [tests/preprocesses/test_preprocesses_product_combination.py:151-168]()
- [tests/preprocesses/test_preprocesses_absolute_difference_combination.py:154-171]()
- [tests/preprocesses/test_preprocesses_centered_product.py:160-177]()

---

