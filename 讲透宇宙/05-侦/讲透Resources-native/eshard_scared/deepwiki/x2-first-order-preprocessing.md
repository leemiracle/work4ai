<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · extra page First-Order Preprocessing · fetched 2026-11-16 -->

# First-Order Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scared/preprocesses/__init__.py](scared/preprocesses/__init__.py)
- [scared/preprocesses/first_order.py](scared/preprocesses/first_order.py)
- [scared/preprocesses/high_order/__init__.py](scared/preprocesses/high_order/__init__.py)
- [tests/preprocesses/__init__.py](tests/preprocesses/__init__.py)
- [tests/preprocesses/test_preprocesses_simple.py](tests/preprocesses/test_preprocesses_simple.py)

</details>



## Purpose and Overview

First-order preprocessing functions in the `scared` framework provide essential transformations for side-channel analysis traces. These functions operate on individual sample points within traces, manipulating them without considering relationships between different points or traces. For preprocessing that combines multiple points or traces, see [High-Order Preprocessing](#4.4.2).

First-order preprocesses serve several critical purposes in side-channel analysis:
- Signal enhancement
- Noise reduction
- Feature extraction
- Normalization for statistical analysis

Sources: [scared/preprocesses/first_order.py:1-149]()

## Architecture

First-order preprocesses are implemented either as standalone functions decorated with `@preprocess` or as classes inheriting from the `Preprocess` base class. Both approaches provide callable objects that transform trace data.

```mermaid
classDiagram
    class Preprocess {
        <<abstract>>
        +__call__(traces) numpy.ndarray
    }
    
    class FunctionPreprocess {
        <<decorator: @preprocess>>
        +__call__(traces) numpy.ndarray
    }
    
    class ParameterizedPreprocess {
        -parameters
        +__init__(parameters)
        +__call__(traces) numpy.ndarray
    }
    
    Preprocess <|-- FunctionPreprocess
    Preprocess <|-- ParameterizedPreprocess
    
    FunctionPreprocess --> "square()"
    FunctionPreprocess --> "center()"
    FunctionPreprocess --> "standardize()"
    FunctionPreprocess --> "fft_modulus()"
    FunctionPreprocess --> "serialize_bit()"
    
    ParameterizedPreprocess --> "CenterOn"
    ParameterizedPreprocess --> "StandardizeOn"
    ParameterizedPreprocess --> "ToPower"
```

**First-Order Preprocess Architecture**

Sources: [scared/preprocesses/first_order.py:1-149](), [scared/preprocesses/__init__.py:1-4]()

## Available First-Order Preprocesses

The framework provides both basic transformation functions and parameterized classes for more flexible preprocessing:

### Basic Functions

| Preprocess | Description | Input Requirements | Output Characteristics |
|------------|-------------|-------------------|------------------------|
| `square` | Squares each value in the trace | 2D numpy array | Returns float32 or higher precision array |
| `center` | Centers traces around the mean | 2D numpy array | Returns float32 or higher precision array |
| `standardize` | Centers and normalizes by standard deviation | 2D numpy array | Returns float32 or higher precision array |
| `fft_modulus` | Computes modulus of FFT (returns first half only) | 2D numpy array | Returns complex values |
| `serialize_bit` | Serializes bit values from byte traces | 2D numpy array (cast to uint8) | Returns unpacked bits |

Sources: [scared/preprocesses/first_order.py:14-85]()

### Parameterized Classes

| Preprocess Class | Description | Parameters | Usage Scenario |
|-----------------|-------------|------------|----------------|
| `CenterOn` | Centers traces around provided mean | `mean`, `precision` | When mean from reference traces should be applied to test traces |
| `StandardizeOn` | Centers and normalizes with provided mean/std | `mean`, `std`, `precision` | When statistics from reference traces should be applied to test traces |
| `ToPower` | Raises trace values to a specified power | `power`, `precision` | For targeted leakage transformations |

Sources: [scared/preprocesses/first_order.py:88-148]()

## Workflow

```mermaid
flowchart TD
    TraceData["Raw Trace Data"] --> PreprocessFlow
    
    subgraph PreprocessFlow["Preprocess Application Workflow"]
        direction LR
        Init["Initialize Container"] --> Apply["Apply Preprocesses"]
        Apply --> Analyze["Analyze Processed Traces"]
    end
    
    subgraph Available["Available First-Order Preprocesses"]
        direction TB
        Basic["Basic Functions:
        - square()
        - center()
        - standardize()
        - fft_modulus()
        - serialize_bit()"]
        
        Parameterized["Parameterized Classes:
        - CenterOn
        - StandardizeOn
        - ToPower"]
    end
    
    Available --> Apply
```

**First-Order Preprocessing Workflow**

Sources: [scared/preprocesses/first_order.py:1-149]()

## Implementation Details

### Square

Squares each value in the trace data. Useful for emphasizing larger signals or transforming the data to match expected leakage models.

```python
@preprocess
def square(traces):
    return _np.square(traces, dtype=max(traces.dtype, 'float32'))
```

Ensures output is at least float32 precision to avoid overflow issues.

Sources: [scared/preprocesses/first_order.py:14-25]()

### Center

Centers traces by subtracting the mean value of each sample point across all traces.

```python
@preprocess
def center(traces):
    return _center(traces, _np.nanmean(traces, axis=0, dtype=max(traces.dtype, 'float32')))
```

Automatically handles NaN values with `nanmean` and preserves or upgrades numerical precision.

Sources: [scared/preprocesses/first_order.py:60-71]()

### Standardize

Centers traces and normalizes by the standard deviation, resulting in a distribution with zero mean and unit variance.

```python
@preprocess
def standardize(traces):
    return center(traces) / _np.nanstd(traces, axis=0, dtype=max(traces.dtype, 'float32'))
```

Leverages the `center` function and adds division by standard deviation.

Sources: [scared/preprocesses/first_order.py:74-85]()

### FFT Modulus

Computes the Fast Fourier Transform (FFT) of the traces and returns the modulus.

```python
@preprocess
def fft_modulus(traces):
    length = _np.ceil(traces.shape[1] / 2).astype('uint32')
    return _np.abs(_np.fft.fft(traces))[:, :length]
```

Due to symmetry of FFT modulus, only returns the first half of the computed modulus.

Sources: [scared/preprocesses/first_order.py:43-57]()

### Serialize Bit

Unpacks bytes (uint8) into individual bits, expanding the trace along the time axis.

```python
@preprocess
def serialize_bit(traces):
    return _np.unpackbits(traces.astype('uint8'), axis=1)
```

Forces uint8 casting before serializing bits.

Sources: [scared/preprocesses/first_order.py:28-40]()

### Class-Based Preprocesses

Parameterized preprocess classes provide more flexibility:

```mermaid
classDiagram
    class CenterOn {
        -mean
        -precision
        +__init__(mean, precision)
        +__call__(traces)
    }
    
    class StandardizeOn {
        -mean
        -std
        -precision
        +__init__(mean, std, precision)
        +__call__(traces)
    }
    
    class ToPower {
        -power
        -precision
        +__init__(power, precision)
        +__call__(traces)
    }
    
    Preprocess <|-- CenterOn
    Preprocess <|-- StandardizeOn
    Preprocess <|-- ToPower
```

**Parameterized Preprocess Classes**

Sources: [scared/preprocesses/first_order.py:88-148]()

#### CenterOn

Centers traces around a provided mean value, useful when applying statistics from reference traces to test traces.

```python
class CenterOn(Preprocess):
    def __init__(self, mean=None, precision='float32'):
        self.mean = mean
        self.precision = _np.dtype(precision)

    def __call__(self, traces):
        return _center(traces.astype(max(traces.dtype, self.precision)), self.mean)
```

If `mean` is None, behaves like the standard `center()` function.

Sources: [scared/preprocesses/first_order.py:119-137]()

#### StandardizeOn

Centers and normalizes traces using provided mean and standard deviation values.

```python
class StandardizeOn(Preprocess):
    def __init__(self, mean=None, std=None, precision='float32'):
        self.mean = mean
        self.std = std
        self.precision = _np.dtype(precision)
```

If either `mean` or `std` is None, calculates the missing statistic from the input traces.

Sources: [scared/preprocesses/first_order.py:88-116]()

#### ToPower

Raises each trace value to the specified power.

```python
class ToPower(Preprocess):
    def __init__(self, power: int = 1, precision='float32'):
        if not isinstance(power, (int, float)):
            raise ValueError(f'power must be an integer, not {type(power)}.')
        self.power = power
        self.precision = _np.dtype(precision)

    def __call__(self, traces):
        return _np.power(traces, self.power, dtype=max(traces.dtype, self.precision))
```

Default power of 1 leaves traces unchanged. Useful for exploring different leakage models.

Sources: [scared/preprocesses/first_order.py:140-148]()

## Usage Examples

### Applying a Single Preprocess

```python
# Load traces into a container
container = scared.Container(traces=trace_data)

# Apply square preprocess
container.apply_preprocess(scared.preprocesses.square)

# Access processed traces via samples()
preprocessed_traces = container.samples()
```

### Chaining Multiple Preprocesses

```python
# Apply multiple preprocesses in sequence
container = scared.Container(traces=trace_data)
container.apply_preprocess([
    scared.preprocesses.center,
    scared.preprocesses.square
])
```

### Using Parameterized Preprocesses

```python
# Create a reference StandardizeOn preprocess with statistics from calibration traces
reference_mean = np.mean(calibration_traces, axis=0)
reference_std = np.std(calibration_traces, axis=0)
standardize_on_ref = scared.preprocesses.StandardizeOn(mean=reference_mean, std=reference_std)

# Apply to test traces
container = scared.Container(traces=test_traces)
container.apply_preprocess(standardize_on_ref)
```

### Controlling Numerical Precision

```python
# Ensure high precision for numerical stability
to_power_preprocess = scared.preprocesses.ToPower(power=3, precision='float64')
center_preprocess = scared.preprocesses.CenterOn(precision='float64')

container = scared.Container(traces=trace_data)
container.apply_preprocess([to_power_preprocess, center_preprocess])
```

Sources: [scared/preprocesses/first_order.py:1-149](), [tests/preprocesses/test_preprocesses_simple.py:1-180]()

---

