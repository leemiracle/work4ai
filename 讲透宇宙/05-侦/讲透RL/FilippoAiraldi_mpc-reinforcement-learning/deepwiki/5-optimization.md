<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 5 Optimization · fetched 2026-12-07 -->

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/module-reference.rst](docs/module-reference.rst)
- [src/mpcrl/optim/__init__.py](src/mpcrl/optim/__init__.py)
- [src/mpcrl/optim/base_optimizer.py](src/mpcrl/optim/base_optimizer.py)
- [src/mpcrl/optim/gradient_based_optimizer.py](src/mpcrl/optim/gradient_based_optimizer.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



The optimization system in `mpcrl` provides algorithms for updating learnable parameters of MPC controllers during reinforcement learning. These optimizers handle both unconstrained and constrained parameter updates, supporting first-order and second-order gradient-based methods with learning rate scheduling and constraint enforcement via quadratic programming.

For information about learnable parameters that these optimizers update, see [Learnable Parameters](#2.1). For details about how agents use these optimizers, see [Agents](#3).

## Optimizer Architecture

The optimization system follows a hierarchical class structure with specialized optimizers for different algorithmic approaches:

```mermaid
classDiagram
    class BaseOptimizer {
        +max_percentage_update: float
        +learnable_parameters: LearnableParametersDict
        +set_learnable_parameters(pars)
        +_get_update_bounds(theta)
        +_init_update_solver()
    }
    
    class GradientBasedOptimizer {
        +lr_scheduler: Scheduler
        +hook: str
        +bound_consistency: bool
        +_order: int
        +_hessian_sparsity: str
        +update(gradient, hessian)
        +step()
        +_first_order_update(gradient)
        +_second_order_update(gradient, hessian)
    }
    
    class GradientFreeOptimizer {
        +ask()
        +tell(solutions, fitnesses)
    }
    
    class GradientDescent {
        +weight_decay: float
        +momentum: float
        +dampening: float
        +nesterov: bool
        +_first_order_update(gradient)
    }
    
    class NewtonMethod {
        +weight_decay: float
        +cho_before_update: bool
        +_second_order_update(gradient, hessian)
    }
    
    class Adam {
        +betas: tuple
        +eps: float
        +weight_decay: float
        +decoupled_weight_decay: bool
        +amsgrad: bool
        +_first_order_update(gradient)
    }
    
    class RMSprop {
        +alpha: float
        +eps: float
        +weight_decay: float
        +momentum: float
        +centered: bool
        +_first_order_update(gradient)
    }
    
    BaseOptimizer <|-- GradientBasedOptimizer
    BaseOptimizer <|-- GradientFreeOptimizer
    GradientBasedOptimizer <|-- GradientDescent
    GradientBasedOptimizer <|-- NewtonMethod
    GradientBasedOptimizer <|-- Adam
    GradientBasedOptimizer <|-- RMSprop
```

**Sources:** [src/mpcrl/optim/base_optimizer.py:8-65](), [src/mpcrl/optim/gradient_based_optimizer.py:13-179](), [docs/module-reference.rst:251-259]()

## Base Optimizer Classes

### BaseOptimizer

The `BaseOptimizer` class provides common functionality for all optimization algorithms, including parameter bound management and solver initialization:

| Feature | Description |
|---------|-------------|
| Parameter Management | Stores reference to `LearnableParametersDict` |
| Bound Computation | Calculates update bounds based on parameter constraints |
| Percentage Limiting | Limits parameter updates to specified percentage of current values |
| Solver Initialization | Abstract method for initializing constraint solvers |

The base class handles constraint bound computation in `_get_update_bounds()`, combining parameter bounds with percentage update limits:

```python
# From BaseOptimizer._get_update_bounds()
lb = self.learnable_parameters.lb - theta
ub = self.learnable_parameters.ub - theta
if perc != float("+inf"):
    max_update_delta = np.maximum(np.abs(perc * theta), eps)
    lb = np.maximum(lb, -max_update_delta)
    ub = np.minimum(ub, +max_update_delta)
```

**Sources:** [src/mpcrl/optim/base_optimizer.py:8-65]()

### GradientBasedOptimizer

The `GradientBasedOptimizer` extends `BaseOptimizer` for gradient-based methods, adding learning rate scheduling, constraint handling via QP solvers, and order-specific update dispatch:

| Component | Purpose |
|-----------|---------|
| `lr_scheduler` | Manages learning rate decay/scheduling |
| `hook` | Specifies when to step the learning rate scheduler |
| `_order` | Distinguishes first-order (1) from second-order (2) methods |
| `_hessian_sparsity` | Defines Hessian structure ("dense" or "diag") |
| `_update_solver` | OSQP-based QP solver for constrained updates |

The class automatically initializes a QP solver when constraints are present:

```python
# From GradientBasedOptimizer._init_update_solver()
if (self.max_percentage_update == float("+inf")
    and np.isneginf(self.learnable_parameters.lb).all()
    and np.isposinf(self.learnable_parameters.ub).all()):
    return None  # Unconstrained case
    
qp = {"h": getattr(cs.Sparsity, self._hessian_sparsity)(n_params, n_params)}
return cs.conic(f"qpsol_{id(self)}", "osqp", qp, opts)
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:13-179]()

## Optimization Update Flow

The parameter update process follows a structured flow that handles both constrained and unconstrained cases:

```mermaid
flowchart TD
    A["Agent computes gradient/hessian"] --> B["optimizer.update(gradient, hessian)"]
    B --> C{"First or Second Order?"}
    C -->|"_order == 1"| D["_first_order_update(gradient)"]
    C -->|"_order == 2"| E["_second_order_update(gradient, hessian)"]
    
    D --> F{"Constraints present?"}
    E --> F
    
    F -->|No| G["Direct parameter update<br/>theta_new = theta - lr * direction"]
    F -->|Yes| H["Solve QP with OSQP<br/>min 0.5*x'*H*x + g'*x<br/>s.t. lb <= x <= ub"]
    
    G --> I{"bound_consistency?"}
    H --> I
    
    I -->|True| J["np.clip(theta_new, lb, ub)"]
    I -->|False| K["learnable_parameters.update_values(theta_new)"]
    J --> K
    
    K --> L["Return solver status"]
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:122-154](), [src/mpcrl/optim/gradient_based_optimizer.py:95-121]()

## Specific Optimizer Implementations

### GradientDescent

First-order optimizer with momentum support and Nesterov acceleration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | Required | Learning rate or scheduler |
| `weight_decay` | 0.0 | L2 regularization coefficient |
| `momentum` | 0.0 | Momentum coefficient |
| `dampening` | 0.0 | Dampening for momentum |
| `nesterov` | False | Enable Nesterov acceleration |

**Sources:** [src/mpcrl/optim/gradient_descent.py](), [tests/test_optim.py:111-172]()

### Adam

Adaptive moment estimation optimizer with optional weight decoupling and AMSGrad:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `betas` | (0.9, 0.999) | Coefficients for computing running averages |
| `eps` | 1e-8 | Term for numerical stability |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `decoupled_weight_decay` | False | Use decoupled weight decay (AdamW) |
| `amsgrad` | False | Use AMSGrad variant |

The implementation maintains compatibility with PyTorch's Adam optimizer, as verified by extensive cross-validation tests.

**Sources:** [src/mpcrl/optim/adam.py](), [tests/test_optim.py:244-350]()

### RMSprop

Root Mean Square Propagation optimizer with optional momentum and centering:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `alpha` | 0.99 | Smoothing constant |
| `eps` | 1e-8 | Term for numerical stability |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `momentum` | 0.0 | Momentum factor |
| `centered` | False | Compute centered RMSprop |

**Sources:** [src/mpcrl/optim/rmsprop.py](), [tests/test_optim.py:352-458]()

### NewtonMethod

Second-order optimizer using Hessian information with optional Cholesky regularization:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `weight_decay` | 0.0 | L2 regularization coefficient |
| `cho_before_update` | False | Apply Cholesky regularization before update |

The method computes Newton steps: `theta_new = theta - lr * H^(-1) * g`

**Sources:** [src/mpcrl/optim/newton_method.py](), [tests/test_optim.py:174-242]()

## Learning Rate Scheduling

All gradient-based optimizers support learning rate scheduling through the `Scheduler` interface. The scheduler is stepped based on the `hook` parameter:

| Hook | When Stepped |
|------|--------------|
| `"on_update"` | After each parameter update |
| `"on_episode_end"` | After each episode ends |
| `"on_timestep_end"` | After each environment timestep |

```python
# Example scheduler usage
from mpcrl.core.schedulers import ExponentialScheduler
scheduler = ExponentialScheduler(initial_value=0.01, decay_factor=0.99)
optimizer = Adam(learning_rate=scheduler, hook="on_episode_end")
```

For detailed information about available schedulers, see [Schedulers](#5.3).

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:64-73](), [src/mpcrl/optim/gradient_based_optimizer.py:77-94]()

## Integration with MPC-RL Agents

The optimization system integrates with RL agents through a standardized interface for parameter updates:

```mermaid
sequenceDiagram
    participant Agent as "RlLearningAgent"
    participant OptimModule as "GradientBasedOptimizer"
    participant LP as "LearnableParametersDict"
    participant Sched as "Scheduler"
    participant QP as "OSQP Solver"
    
    Note over Agent,QP: Parameter Update Cycle
    
    Agent->>OptimModule: "set_learnable_parameters(params)"
    OptimModule->>LP: "Store reference"
    OptimModule->>QP: "Initialize QP solver if constrained"
    
    loop Training Updates
        Agent->>Agent: "Compute gradient (and hessian)"
        Agent->>OptimModule: "update(gradient, hessian?)"
        
        alt Unconstrained Update
            OptimModule->>OptimModule: "Direct parameter update"
        else Constrained Update
            OptimModule->>QP: "Solve QP for update direction"
            QP-->>OptimModule: "Optimal update direction"
        end
        
        OptimModule->>LP: "update_values(new_parameters)"
        OptimModule-->>Agent: "Return solver status"
        
        Note over Agent,Sched: Scheduler Step (based on hook)
        Agent->>OptimModule: "step() [if hook triggered]"
        OptimModule->>Sched: "step()"
    end
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:122-154](), [src/mpcrl/optim/base_optimizer.py:27-37]()

---

