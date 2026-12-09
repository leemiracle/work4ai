<!-- source: DeepWiki mcp.deepwiki.com · repo cleverhans-lab/cleverhans · page 4 Certification · fetched 2026-11-28 -->

# Certification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/experimental/certification/README.md](cleverhans/experimental/certification/README.md)
- [cleverhans/experimental/certification/__init__.py](cleverhans/experimental/certification/__init__.py)
- [cleverhans/experimental/certification/certify.py](cleverhans/experimental/certification/certify.py)
- [cleverhans/experimental/certification/dual_formulation.py](cleverhans/experimental/certification/dual_formulation.py)
- [cleverhans/experimental/certification/optimization.py](cleverhans/experimental/certification/optimization.py)
- [cleverhans/experimental/certification/tests/dual_formulation_test.py](cleverhans/experimental/certification/tests/dual_formulation_test.py)
- [cleverhans/experimental/certification/tests/optimization_test.py](cleverhans/experimental/certification/tests/optimization_test.py)
- [cleverhans/experimental/certification/utils.py](cleverhans/experimental/certification/utils.py)

</details>



## Purpose and Scope

The Certification module in CleverHans provides methods to mathematically verify the adversarial robustness of neural networks. Unlike empirical testing with specific attack algorithms, certification offers provable guarantees that a neural network is robust against all possible adversarial examples within a defined perturbation bound. This page documents the dual optimization-based certification approach implemented in CleverHans, which can mathematically prove that no adversarial examples exist within an ε-ball around a given input.

Sources: [cleverhans/experimental/certification/README.md:1-5](), [cleverhans/experimental/certification/dual_formulation.py:1-2](), [cleverhans/experimental/certification/optimization.py:1]()

## Overview of Certification Framework

The certification framework in CleverHans is based on a dual optimization approach that reformulates the verification problem into finding the minimum value of a particular objective function. If this minimum value is negative, the network is vulnerable to adversarial examples; otherwise, it is provably robust.

### Certification System Architecture

```mermaid
graph TD
    subgraph "Certification Framework"
        A["Certify Process"] --> B["DualFormulation"]
        A --> C["Optimization"]
        B --> D["Matrix Operations"]
        B --> E["Bounds Computation"]
        C --> F["Eigenvalue Computation"]
        C --> G["Gradient Optimization"]
        D --> H["PSD Matrix Products"]
        F --> I["Lanczos Algorithm"]
    end

    A --> J["Neural Network Parameters"]
    A --> K["Test Input"]
    A --> L["Perturbation Bound (ε)"]
    
    G --> M["Certificate of Robustness"]
```

Sources: [cleverhans/experimental/certification/certify.py:1-166](), [cleverhans/experimental/certification/dual_formulation.py:29-35](), [cleverhans/experimental/certification/optimization.py:21-23]()

## Core Components

The certification system consists of three main components:

1. **Dual Formulation**: Constructs the mathematical formulation of the certification problem
2. **Optimization**: Solves the dual optimization problem to find a certificate of robustness
3. **Utilities**: Provides helper functions for eigenvalue computation and dual variable initialization

### Component Relationships

```mermaid
graph LR
    subgraph "Client Code"
        A["certify.py"]
    end
    
    subgraph "Core Components"
        B["DualFormulation"]
        C["Optimization"]
        D["Utils"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> B
    C --> D
    
    B --> B1["dual_formulation.py"]
    C --> C1["optimization.py"]
    D --> D1["utils.py"]
```

Sources: [cleverhans/experimental/certification/certify.py:11-14](), [cleverhans/experimental/certification/optimization.py:14]()

## Dual Formulation

The `DualFormulation` class creates the dual objective function and provides access to matrix-vector products for PSD (positive semi-definite) matrices constrained in the optimization problem.

### Key Features

- Computes bounds on network activations for the input region
- Constructs the unconstrained objective function for optimization
- Provides efficient matrix-vector product operations
- Projects dual variables onto the feasible set

### Mathematical Structure

```mermaid
graph TD
    subgraph "DualFormulation"
        A["Layer Bounds Computation"] --> B["Objective Construction"]
        B --> C1["Scalar Term (f)"]
        B --> C2["Vector Term (g)"]
        B --> C3["Matrix Term (H)"]
        C1 --> D["Unconstrained Objective"]
        C2 --> D
        C3 --> D
        D --> E["Certificate Computation"]
    end
    
    subgraph "Matrix Operations"
        F["get_psd_product"] --> G["Matrix-Vector Products"]
        H["get_full_psd_matrix"] --> I["Explicit PSD Matrix Construction"]
        J["get_h_product"] --> G
        K["get_lanczos_eig"] --> L["Minimum Eigenvalue Computation"]
    end
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:29-62](), [cleverhans/experimental/certification/dual_formulation.py:291-352](), [cleverhans/experimental/certification/dual_formulation.py:416-443]()

### Dual Variables

The dual formulation uses several sets of dual variables:

| Variable | Description | Shape |
|----------|-------------|-------|
| `lambda_pos` | Non-negative variables for ReLU linear regions | List of tensors, one per layer |
| `lambda_neg` | Variables for negative components | List of tensors, one per layer |
| `lambda_quad` | Variables for quadratic terms | List of tensors, one per layer |
| `lambda_lu` | Variables for lower/upper bound constraints | List of tensors, one per layer |
| `nu` | Scalar variable for objective scaling | Scalar |

Sources: [cleverhans/experimental/certification/dual_formulation.py:153-157](), [cleverhans/experimental/certification/utils.py:47-94]()

## Optimization Process

The `Optimization` class sets up and runs the optimization of the dual formulation to find a certificate of robustness.

### Optimization Workflow

```mermaid
flowchart TD
    A["Initialize Optimization Parameters"] --> B["Prepare Objective Function"]
    B --> C["Run Outer Loop"]
    C --> D["Initialize Eigenvector"]
    D --> E["Run Inner Loop"]
    E --> F["Compute Minimum Eigenvalue"]
    F --> G["Update Dual Variables"]
    G --> H["Project Dual Variables"]
    H --> I{Check for Certificate}
    I -- "Yes" --> J["Return Certificate"]
    I -- "No" --> K["Update Parameters"]
    K --> E
    E --> L{Inner Loop Done?}
    L -- "Yes" --> M["Update Penalty/Learning Rate"]
    M --> C
    L -- "No" --> F
    C --> N{Outer Loop Done?}
    N -- "Yes" --> O["No Certificate Found"]
    N -- "No" --> D
```

Sources: [cleverhans/experimental/certification/optimization.py:363-424](), [cleverhans/experimental/certification/optimization.py:257-361]()

### Key Optimization Functions

- `run_optimization()`: Main function that runs the optimization process
- `run_one_step()`: Performs one step of gradient descent for optimization
- `get_min_eig_vec_proxy()`: Computes the minimum eigenvalue and corresponding eigenvector
- `prepare_for_optimization()`: Sets up the TensorFlow operations for optimization

Sources: [cleverhans/experimental/certification/optimization.py:151-202](), [cleverhans/experimental/certification/optimization.py:257-361](), [cleverhans/experimental/certification/optimization.py:363-424]()

## Eigenvalue Computation

Computing minimum eigenvalues is a critical part of the certification process. CleverHans supports several methods:

### Methods for Eigenvalue Computation

| Method | Description | Implementation |
|--------|-------------|----------------|
| TF | Uses TensorFlow's built-in eigendecomposition | `tf_min_eig_vec()` and `tf_smooth_eig_vec()` |
| SCIPY | Uses SciPy's sparse eigenvalue computation | `get_scipy_eig_vec()` |
| LZS | Uses Lanczos algorithm for minimum eigenvalue | `construct_lanczos_params()` |

Sources: [cleverhans/experimental/certification/optimization.py:58-115](), [cleverhans/experimental/certification/utils.py:228-326]()

### Lanczos Algorithm Implementation

The Lanczos algorithm is implemented in `tf_lanczos_smallest_eigval` function to efficiently compute the smallest eigenvalue and corresponding eigenvector of large matrices by using only matrix-vector products.

Sources: [cleverhans/experimental/certification/utils.py:228-326]()

## Usage

The certification process is executed using the `certify.py` script, which handles:

1. Loading neural network parameters from a checkpoint
2. Configuring optimization parameters
3. Running the certification process
4. Reporting whether the network is certifiably robust

### Example Command

```
python cleverhans/experimental/certification/certify.py \
  --checkpoint "model.ckpt" \
  --model_json "model.json" \
  --test_input "image.npy" \
  --true_class 4 \
  --adv_class 5 \
  --epsilon 0.2
```

Sources: [cleverhans/experimental/certification/README.md:15-36](), [cleverhans/experimental/certification/certify.py:18-77]()

### Configuration Parameters

The certification process has numerous configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `init_nu` | Initialization of nu variable | 300.0 |
| `init_penalty` | Initial penalty value | 100.0 |
| `small_eig_num_steps` | Number of eigenvalue steps in intermediate iterations | 500 |
| `large_eig_num_steps` | Number of eigenvalue steps in outer iterations | 5000 |
| `inner_num_steps` | Number of steps in inner loop | 600 |
| `outer_num_steps` | Number of steps in outer loop | 10 |
| `beta` | Multiplicative factor to increase penalty | 2 |
| `eig_learning_rate` | Learning rate for eigenvalue computation | 0.001 |
| `optimizer` | Optimizer type (adam, adagrad, momentum, gd) | "adam" |
| `init_learning_rate` | Initial learning rate | 0.1 |

Sources: [cleverhans/experimental/certification/certify.py:18-77](), [cleverhans/experimental/certification/optimization.py:31-41]()

## Mathematical Background

The certification approach is based on a dual optimization formulation where:

1. The goal is to prove that no adversarial example exists within a bounded perturbation region
2. This is formulated as an optimization problem where we seek to minimize an objective function
3. If the minimum value is negative, an adversarial example exists; otherwise, the network is robust
4. The optimization requires computing minimum eigenvalues of PSD matrices to ensure feasibility

### Dual Variables and Constraints

The dual variables (`lambda_pos`, `lambda_neg`, `lambda_quad`, `lambda_lu`, and `nu`) are subject to various constraints:

- `lambda_pos` is non-negative for switch indices, unconstrained for positive indices, and zero for negative indices
- `lambda_neg` has similar constraints based on activation patterns
- `lambda_quad` is only non-zero and positive for switch indices
- `lambda_lu` is always non-negative

Sources: [cleverhans/experimental/certification/optimization.py:204-247]()

## Implementation Details

### PSD Matrix Product Implementation

The PSD matrix product is implemented efficiently using vector operations rather than explicit matrix construction:

```mermaid
graph LR
    A["Input Vector"] --> B["Split into Alpha and Beta"]
    B --> C["Compute H-Beta Product"]
    C --> D["Combine with Alpha and Vector g"]
    D --> E["Output Vector"]
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:416-443]()

### Certificate Computation

The certificate computation involves:

1. Making the matrix M positive semi-definite (PSD) through a binary search on `nu`
2. Computing the unconstrained objective value
3. Verifying the minimum eigenvalue of matrix M is positive
4. If all conditions are met, a certificate of robustness is found

Sources: [cleverhans/experimental/certification/dual_formulation.py:561-607]()

## Limitations and Considerations

- The certification approach is computationally intensive, especially for large networks
- Numerical stability can be an issue, requiring careful parameter tuning
- Currently supports feedforward networks with ReLU activations
- Convergence of the optimization is not guaranteed and depends on initialization and parameter settings

Sources: [cleverhans/experimental/certification/dual_formulation.py:576-582](), [cleverhans/experimental/certification/optimization.py:407-417]()

---

