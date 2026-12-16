<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 7 Development and Testing · fetched 2026-11-24 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diagnostics/ito_additive.py](diagnostics/ito_additive.py)
- [diagnostics/ito_diagonal.py](diagnostics/ito_diagonal.py)
- [diagnostics/ito_scalar.py](diagnostics/ito_scalar.py)
- [tests/utils.py](tests/utils.py)

</details>



This page covers the testing infrastructure, diagnostic tools, and development utilities that support the torchsde library. It provides guidance for developers contributing to the library and explains the comprehensive validation framework used to ensure correctness and performance of SDE solvers.

For information about using torchsde's features, see [User Guide](#3). For implementation details of specific components, see [Utilities and Internals](#7.3).

## Testing Infrastructure Overview

The torchsde library employs a multi-layered testing approach that combines automated gradient validation, convergence analysis, and performance diagnostics. The testing system is designed to verify both the mathematical correctness of SDE integration and the reliability of automatic differentiation through stochastic processes.

**Testing Architecture**
```mermaid
graph TB
    subgraph "Main Library"
        CORE["torchsde/_core/"]
        METHODS["torchsde/_core/methods/"]
        BROWNIAN["torchsde/_brownian/"]
    end
    
    subgraph "Test Framework"
        TEST_UTILS["tests/utils.py<br/>gradcheck()<br/>assert_allclose()"]
        TEST_PROBLEMS["tests/problems.py<br/>NeuralScalar<br/>NeuralDiagonal<br/>NeuralAdditive"]
        UNIT_TESTS["tests/*.py<br/>Unit Tests"]
    end
    
    subgraph "Diagnostic Tools"
        DIAG_SCALAR["diagnostics/ito_scalar.py<br/>Scalar noise diagnostics"]
        DIAG_DIAGONAL["diagnostics/ito_diagonal.py<br/>Diagonal noise diagnostics"] 
        DIAG_ADDITIVE["diagnostics/ito_additive.py<br/>Additive noise diagnostics"]
        INSPECTION["diagnostics/inspection.py<br/>inspect_samples()<br/>inspect_orders()"]
        DIAG_UTILS["diagnostics/utils.py<br/>Utility functions"]
    end
    
    subgraph "Validation Outputs"
        GRAD_CHECK["Gradient Validation<br/>vjp/jvp correctness"]
        CONVERGENCE["Convergence Analysis<br/>Strong/weak order plots"]
        PERFORMANCE["Performance Metrics<br/>Speed & accuracy"]
    end
    
    TEST_UTILS --> GRAD_CHECK
    TEST_PROBLEMS --> UNIT_TESTS
    TEST_PROBLEMS --> DIAG_SCALAR
    TEST_PROBLEMS --> DIAG_DIAGONAL
    TEST_PROBLEMS --> DIAG_ADDITIVE
    
    DIAG_SCALAR --> INSPECTION
    DIAG_DIAGONAL --> INSPECTION
    DIAG_ADDITIVE --> INSPECTION
    
    INSPECTION --> CONVERGENCE
    DIAG_UTILS --> PERFORMANCE
    
    CORE --> TEST_UTILS
    METHODS --> DIAG_SCALAR
    BROWNIAN --> DIAG_DIAGONAL
```

Sources: [diagnostics/ito_scalar.py:1-58](), [diagnostics/ito_diagonal.py:1-58](), [diagnostics/ito_additive.py:1-58](), [tests/utils.py:1-148]()

## Gradient Checking Framework

The gradient checking system in `tests/utils.py` provides comprehensive validation of automatic differentiation through SDE integration. This is critical because computing gradients through stochastic processes requires careful handling of the adjoint method and proper treatment of Brownian motion dependencies.

### Core Gradient Validation

The `gradcheck` function at [tests/utils.py:32-131]() performs finite-difference validation against PyTorch's automatic differentiation:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `eps` | Finite difference step size | 1e-6 |
| `atol` | Absolute tolerance | 1e-5 |
| `rtol` | Relative tolerance | 1e-3 |
| `grad_inputs` | Check input gradients | False |
| `grad_params` | Check parameter gradients | False |
| `gradgrad_inputs` | Check second-order input gradients | False |
| `gradgrad_params` | Check second-order parameter gradients | False |

**Gradient Checking Process**
```mermaid
graph TD
    INPUT_FUNC["Function f(inputs, modules)"]
    SCALAR_CONVERT["_make_scalar_valued_func()<br/>Convert to scalar output"]
    
    subgraph "Finite Difference"
        FD_PLUS["f(x + eps)"]
        FD_MINUS["f(x - eps)"] 
        FD_GRAD["(f(x+eps) - f(x-eps)) / (2*eps)"]
    end
    
    subgraph "Automatic Differentiation"
        AD_BACKWARD["torch.autograd.grad()"]
        AD_GRAD["Computed gradients"]
    end
    
    subgraph "Validation"
        TOLERANCE_CHECK["torch.testing.assert_allclose()<br/>rtol=1e-3, atol=1e-2"]
        RESULT["Pass/Fail"]
    end
    
    INPUT_FUNC --> SCALAR_CONVERT
    SCALAR_CONVERT --> FD_PLUS
    SCALAR_CONVERT --> FD_MINUS
    FD_PLUS --> FD_GRAD
    FD_MINUS --> FD_GRAD
    
    SCALAR_CONVERT --> AD_BACKWARD
    AD_BACKWARD --> AD_GRAD
    
    FD_GRAD --> TOLERANCE_CHECK
    AD_GRAD --> TOLERANCE_CHECK
    TOLERANCE_CHECK --> RESULT
```

Sources: [tests/utils.py:32-131](), [tests/utils.py:133-147]()

### Tolerance Configuration

The testing framework uses relaxed tolerances compared to standard numerical tests due to the stochastic nature of SDE integration. The `assert_allclose` function at [tests/utils.py:25-29]() sets default tolerances of `rtol=1e-3` and `atol=1e-2`, which account for:

- Monte Carlo sampling variance in SDE solutions
- Numerical discretization errors in SDE solvers  
- Accumulated floating-point errors in adjoint computations

## Diagnostic Tools

The diagnostic system provides comprehensive analysis of solver performance, convergence properties, and numerical accuracy. Located in the `diagnostics/` directory, these tools evaluate different aspects of SDE integration across various noise structures.

### SDE-Specific Diagnostics

The library includes specialized diagnostic scripts for different SDE noise types:

| Script | SDE Type | Noise Structure | Test Problems |
|--------|----------|-----------------|---------------|
| [diagnostics/ito_scalar.py]() | Ito scalar | 1D noise | `NeuralScalar` |
| [diagnostics/ito_diagonal.py]() | Ito diagonal | Diagonal noise | `NeuralDiagonal` |
| [diagnostics/ito_additive.py]() | Ito additive | Multi-dimensional additive | `NeuralAdditive` |

Each diagnostic script follows a common pattern:

1. **Setup**: Configure device, batch sizes, and time discretization
2. **SDE Definition**: Instantiate appropriate neural SDE test problem  
3. **Brownian Motion**: Create `BrownianInterval` with proper noise dimensions
4. **Method Comparison**: Test multiple solvers (Euler, Milstein, SRK)
5. **Analysis**: Generate sample trajectories and convergence plots

**Diagnostic Evaluation Process**
```mermaid
graph TD
    CONFIG["Configuration<br/>device, batch_size, time_grid"]
    SDE_PROBLEM["Test SDE Problem<br/>NeuralScalar/Diagonal/Additive"]
    BM_SETUP["BrownianInterval Setup<br/>levy_area_approximation"]
    
    subgraph "Method Testing"
        EULER_TEST["Euler Method<br/>options=None"]
        MILSTEIN_TEST["Milstein Method<br/>options=None"]
        GRAD_FREE_TEST["Gradient-Free Milstein<br/>options=dict(grad_free=True)"]
        SRK_TEST["SRK Method<br/>options=None"]
    end
    
    subgraph "Analysis Functions"
        INSPECT_SAMPLES["inspection.inspect_samples()<br/>Sample path visualization"]
        INSPECT_ORDERS["inspection.inspect_orders()<br/>Convergence rate analysis"]
    end
    
    subgraph "Outputs"
        SAMPLE_PLOTS["Sample Trajectory Plots<br/>diagnostics/plots/*/samples/"]
        CONVERGENCE_PLOTS["Strong Order Plots<br/>diagnostics/plots/*/convergence/"]
        PERFORMANCE_DATA["Performance Metrics<br/>Runtime & accuracy"]
    end
    
    CONFIG --> SDE_PROBLEM
    CONFIG --> BM_SETUP
    SDE_PROBLEM --> EULER_TEST
    SDE_PROBLEM --> MILSTEIN_TEST
    SDE_PROBLEM --> GRAD_FREE_TEST
    SDE_PROBLEM --> SRK_TEST
    BM_SETUP --> EULER_TEST
    BM_SETUP --> MILSTEIN_TEST
    BM_SETUP --> GRAD_FREE_TEST
    BM_SETUP --> SRK_TEST
    
    EULER_TEST --> INSPECT_SAMPLES
    MILSTEIN_TEST --> INSPECT_SAMPLES
    GRAD_FREE_TEST --> INSPECT_SAMPLES
    SRK_TEST --> INSPECT_SAMPLES
    
    EULER_TEST --> INSPECT_ORDERS
    MILSTEIN_TEST --> INSPECT_ORDERS
    GRAD_FREE_TEST --> INSPECT_ORDERS
    SRK_TEST --> INSPECT_ORDERS
    
    INSPECT_SAMPLES --> SAMPLE_PLOTS
    INSPECT_ORDERS --> CONVERGENCE_PLOTS
    INSPECT_ORDERS --> PERFORMANCE_DATA
```

Sources: [diagnostics/ito_scalar.py:26-57](), [diagnostics/ito_diagonal.py:26-57](), [diagnostics/ito_additive.py:26-57]()

### Convergence Analysis Configuration

The diagnostic scripts use systematic parameter configurations to ensure reliable convergence analysis:

- **Small batch size**: 16 trajectories for detailed sample visualization
- **Large batch size**: 16,384 trajectories for statistical convergence analysis  
- **Time discretization**: `dts = tuple(2 ** -i for i in range(1, 7))` providing step sizes from 0.5 to 1/64
- **Levy area approximation**: `LEVY_AREA_APPROXIMATIONS.space_time` for higher-order methods
- **Precision**: `torch.float64` for numerical accuracy in convergence studies

## Development Workflow

### Running Gradient Checks

The gradient checking utilities are integrated throughout the test suite. To validate gradients for a custom SDE:

```python
from tests.utils import gradcheck

def test_custom_sde_gradients():
    # Define your SDE and initial conditions
    sde = CustomSDE()
    y0 = torch.randn(batch_size, state_dim, requires_grad=True)
    ts = torch.linspace(0., 1., steps=10)
    
    # Define integration function
    def integrate_func(inputs, modules):
        y0, = inputs
        return torchsde.sdeint(modules[0], y0, ts)
    
    # Run gradient check
    gradcheck(
        integrate_func, 
        inputs=(y0,), 
        modules=(sde,),
        grad_inputs=True,
        grad_params=True
    )
```

### Running Diagnostic Analysis

Execute diagnostic scripts directly to generate convergence plots and performance analysis:

```bash
python -m diagnostics.ito_scalar     # Scalar noise diagnostics
python -m diagnostics.ito_diagonal   # Diagonal noise diagnostics  
python -m diagnostics.ito_additive   # Additive noise diagnostics
```

Each script generates plots in `diagnostics/plots/` subdirectories, organized by SDE type and analysis method.

### Integration with Test Problems

The diagnostic system relies on standardized test problems defined in `tests/problems.py`. These neural network-based SDE problems provide:

- **Consistent parameterization**: All problems use similar network architectures
- **Known mathematical properties**: Enable theoretical convergence rate validation
- **Gradient testability**: Support both forward and adjoint sensitivity analysis
- **Scalable complexity**: Configurable state and noise dimensions

Sources: [diagnostics/ito_scalar.py:19](), [diagnostics/ito_diagonal.py:19](), [diagnostics/ito_additive.py:19](), [tests/utils.py:32-131]()

---

