<!-- source: DeepWiki mcp.deepwiki.com · repo upb-lea/openmodelica-microgrid-gym · page 6 Utilities and Transformations · fetched 2026-12-07 -->

# Utilities and Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_pd_convert.py](tests/test_pd_convert.py)
- [tests/test_transforms.py](tests/test_transforms.py)

</details>



This page documents the utility functions and signal transformations provided by the OpenModelica Microgrid Gym framework. These utilities primarily handle coordinate transformations between different electrical reference frames (abc, dq0, alpha-beta) and power calculations essential for power electronics control systems.

For information about control system implementations that use these transformations, see [Controller Types](#4.1). For random process utilities used in stochastic modeling, see [Random Processes](#6.2).

## Signal Transformation Framework

The transformation utilities form a critical layer between the physical measurements from OpenModelica FMUs and the control algorithms implemented in Python. These functions handle the mathematical conversions between different coordinate systems used in power electronics.

### Coordinate System Transformations

The framework provides bidirectional transformations between the three primary coordinate systems used in electrical engineering:

```mermaid
graph TD
    ABC["abc_coords<br/>Three-phase natural frame"]
    DQ0["dq0_coords<br/>Synchronous rotating frame"]
    ALPHA_BETA["alpha_beta_coords<br/>Stationary orthogonal frame"]
    
    ABC -->|"abc_to_dq0()"| DQ0
    DQ0 -->|"dq0_to_abc()"| ABC
    ABC -->|"abc_to_alpha_beta()"| ALPHA_BETA
    
    ABC -->|"abc_to_dq0_cos_sin()"| DQ0
    DQ0 -->|"dq0_to_abc_cos_sin()"| ABC
    DQ0 -->|"dq0_to_abc_cos_sin_power_inv()"| ABC
```

**Sources:** [tests/test_transforms.py:25-47]()

### Power Calculation Functions

The utility module provides instantaneous power calculations that operate on three-phase signals:

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `inst_power()` | Instantaneous active power | Voltage and current vectors |
| `inst_reactive()` | Instantaneous reactive power | Voltage and current vectors |
| `inst_rms()` | Instantaneous RMS value | Single signal vector |

These functions support real-time power monitoring and control loop feedback calculations.

**Sources:** [tests/test_transforms.py:13-23]()

## Integration with Control Systems

The transformation utilities integrate directly with the control layer, providing the necessary signal processing for modern power electronics controllers:

```mermaid
graph LR
    subgraph "FMU_Measurements"
        V_abc["v_abc<br/>Three-phase voltages"]
        I_abc["i_abc<br/>Three-phase currents"]
    end
    
    subgraph "Transform_Layer"
        ABC_TO_DQ0["abc_to_dq0()"]
        DQ0_TO_ABC["dq0_to_abc()"]
        POWER_CALC["inst_power()<br/>inst_reactive()"]
    end
    
    subgraph "Control_Layer"
        PI_VOLTAGE["MultiPhaseDQ0PIPIController"]
        PI_CURRENT["MultiPhaseDQCurrentSourcingController"]
        PLL["Phase-Locked Loop"]
    end
    
    V_abc --> ABC_TO_DQ0
    I_abc --> ABC_TO_DQ0
    V_abc --> POWER_CALC
    I_abc --> POWER_CALC
    
    ABC_TO_DQ0 --> PI_VOLTAGE
    ABC_TO_DQ0 --> PI_CURRENT
    ABC_TO_DQ0 --> PLL
    
    PI_VOLTAGE --> DQ0_TO_ABC
    PI_CURRENT --> DQ0_TO_ABC
    
    DQ0_TO_ABC --> FMU_Control_Inputs
```

**Sources:** [tests/test_transforms.py:1-48]()

## Coordinate System Variants

The framework provides multiple variants of coordinate transformations to accommodate different control strategies and computational requirements:

### Standard Transformations
- `abc_to_dq0()`: Basic three-phase to synchronous frame conversion
- `dq0_to_abc()`: Basic synchronous frame to three-phase conversion
- `abc_to_alpha_beta()`: Clarke transformation to stationary orthogonal frame

### Trigonometric Variants
- `abc_to_dq0_cos_sin()`: Uses explicit cosine/sine inputs for phase angle
- `dq0_to_abc_cos_sin()`: Inverse transformation with explicit trigonometric inputs
- `dq0_to_abc_cos_sin_power_inv()`: Power-invariant version maintaining energy conservation

The trigonometric variants allow for more flexible phase angle management, particularly useful when integrating with Phase-Locked Loop (PLL) controllers that provide continuous angle tracking.

**Sources:** [tests/test_transforms.py:29-36](), [tests/test_transforms.py:42-44]()

## Testing and Validation

The transformation utilities include comprehensive test coverage with deterministic validation:

```mermaid
graph TB
    subgraph "Test_Framework"
        SEED["np.random.seed(1)<br/>Deterministic test data"]
        FIXTURES["pytest.fixture<br/>seed()"]
    end
    
    subgraph "Validation_Functions"
        TEST_POWER["test_inst_power()"]
        TEST_REACTIVE["test_inst_reactive()"]
        TEST_RMS["test_inst_rms()"]
        TEST_DQ0_ABC["test_dq0_to_abc()"]
        TEST_ABC_DQ0["test_abc_to_dq0()"]
        TEST_ALPHA_BETA["test_abc_to_alpha_beta()"]
    end
    
    subgraph "Expected_Values"
        APPROX["pytest.approx<br/>Numerical tolerance"]
        GOLDEN_VALUES["Pre-computed reference values"]
    end
    
    SEED --> FIXTURES
    FIXTURES --> TEST_POWER
    FIXTURES --> TEST_REACTIVE
    FIXTURES --> TEST_RMS
    FIXTURES --> TEST_DQ0_ABC
    FIXTURES --> TEST_ABC_DQ0
    FIXTURES --> TEST_ALPHA_BETA
    
    TEST_POWER --> APPROX
    TEST_REACTIVE --> APPROX
    TEST_RMS --> APPROX
    TEST_DQ0_ABC --> APPROX
    TEST_ABC_DQ0 --> APPROX
    TEST_ALPHA_BETA --> APPROX
    
    APPROX --> GOLDEN_VALUES
```

Each transformation function is validated against pre-computed reference values using deterministic random inputs, ensuring mathematical correctness and numerical stability.

**Sources:** [tests/test_transforms.py:8-11](), [tests/test_transforms.py:13-48]()

## Module Structure

The transformation utilities are organized within the main utility module:

```python
from openmodelica_microgrid_gym.util import *
```

This import pattern provides access to all transformation functions, power calculations, and related utilities. The module follows a flat namespace design for ease of use in control system implementations.

**Sources:** [tests/test_transforms.py:5]()

---

