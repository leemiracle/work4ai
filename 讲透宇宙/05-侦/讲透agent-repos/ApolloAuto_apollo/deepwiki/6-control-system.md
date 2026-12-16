<!-- source: DeepWiki mcp.deepwiki.com · repo ApolloAuto/apollo · page 6 Control System · fetched 2026-11-19 -->

# Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/build/installers/install_osqp.sh](docker/build/installers/install_osqp.sh)
- [modules/common/math/BUILD](modules/common/math/BUILD)
- [modules/common/math/hermite_spline.h](modules/common/math/hermite_spline.h)
- [modules/common/math/mpc_osqp.cc](modules/common/math/mpc_osqp.cc)
- [modules/common/math/mpc_osqp.h](modules/common/math/mpc_osqp.h)
- [modules/common/math/mpc_osqp_test.cc](modules/common/math/mpc_osqp_test.cc)

</details>



## Purpose and Scope

The Control System module implements vehicle control algorithms for autonomous driving, focusing on converting planned trajectories into actionable vehicle commands. This system bridges the gap between high-level path planning and low-level vehicle actuation through Model Predictive Control (MPC) optimization techniques.

The system primarily handles lateral control (steering) and longitudinal control (acceleration/braking) using mathematical optimization to ensure smooth, safe vehicle operation while following planned trajectories. For information about trajectory generation, see [Planning System](#5). For information about the runtime framework that orchestrates control execution, see [Core Runtime Framework (Cyber RT)](#3).

## System Architecture

The Control System operates as a real-time optimization engine that takes planned trajectories as input and produces vehicle control commands as output.

```mermaid
graph TB
    subgraph "Planning System Interface"
        TRAJ_IN["Planned Trajectory Input"]
        REF_STATE["Reference State Vector"]
    end
    
    subgraph "Control System Core"
        MPC_CONTROLLER["MpcOsqp Controller<br/>modules/common/math/mpc_osqp.h"]
        STATE_ESTIMATOR["Vehicle State Estimation"]
        CONSTRAINT_MGR["Constraint Management"]
    end
    
    subgraph "Mathematical Optimization"
        OSQP_SOLVER["OSQP Quadratic Program Solver<br/>External Library"]
        MATRIX_OPS["Matrix Operations<br/>modules/common/math/matrix_operations.h"]
        KERNEL_CALC["Kernel Calculation<br/>CalculateKernel()"]
        CONSTRAINT_CALC["Constraint Calculation<br/>CalculateEqualityConstraint()"]
    end
    
    subgraph "Trajectory Processing"
        HERMITE_SPLINE["HermiteSpline<br/>modules/common/math/hermite_spline.h"]
        INTERPOLATION["Linear Interpolation<br/>modules/common/math/linear_interpolation.h"]
    end
    
    subgraph "Vehicle Interface"
        CONTROL_CMD["Control Commands Vector"]
        LATERAL_CMD["Lateral Control (Steering)"]
        LONGITUDINAL_CMD["Longitudinal Control (Throttle/Brake)"]
    end
    
    TRAJ_IN --> MPC_CONTROLLER
    REF_STATE --> MPC_CONTROLLER
    STATE_ESTIMATOR --> MPC_CONTROLLER
    
    MPC_CONTROLLER --> KERNEL_CALC
    MPC_CONTROLLER --> CONSTRAINT_CALC
    MPC_CONTROLLER --> CONSTRAINT_MGR
    
    KERNEL_CALC --> OSQP_SOLVER
    CONSTRAINT_CALC --> OSQP_SOLVER
    CONSTRAINT_MGR --> OSQP_SOLVER
    
    OSQP_SOLVER --> MATRIX_OPS
    MATRIX_OPS --> MPC_CONTROLLER
    
    HERMITE_SPLINE --> MPC_CONTROLLER
    INTERPOLATION --> MPC_CONTROLLER
    
    MPC_CONTROLLER --> CONTROL_CMD
    CONTROL_CMD --> LATERAL_CMD
    CONTROL_CMD --> LONGITUDINAL_CMD
```

**Sources:** [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/hermite_spline.h:34-52](), [modules/common/math/BUILD:4-60]()

## Model Predictive Control Implementation

The core of the Control System is implemented through the `MpcOsqp` class, which provides a discrete-time model predictive control solution using quadratic programming optimization.

### MpcOsqp Class Structure

```mermaid
classDiagram
    class MpcOsqp {
        -Eigen::MatrixXd matrix_a_
        -Eigen::MatrixXd matrix_b_
        -Eigen::MatrixXd matrix_q_
        -Eigen::MatrixXd matrix_r_
        -Eigen::MatrixXd matrix_initial_x_
        -Eigen::MatrixXd matrix_u_lower_
        -Eigen::MatrixXd matrix_u_upper_
        -Eigen::MatrixXd matrix_x_lower_
        -Eigen::MatrixXd matrix_x_upper_
        -int max_iteration_
        -size_t horizon_
        -double eps_abs_
        +MpcOsqp(matrix_a, matrix_b, matrix_q, matrix_r, ...)
        +bool Solve(control_cmd)
        -void CalculateKernel(P_data, P_indices, P_indptr)
        -void CalculateEqualityConstraint(A_data, A_indices, A_indptr)
        -void CalculateGradient()
        -void CalculateConstraintVectors()
        -OSQPSettings* Settings()
        -OSQPData* Data()
    }
    
    class OSQPWorkspace {
        +OSQPInfo* info
        +OSQPSolution* solution
    }
    
    class OSQPData {
        +c_int n
        +c_int m
        +csc* P
        +c_float* q
        +csc* A
        +c_float* l
        +c_float* u
    }
    
    MpcOsqp --> OSQPWorkspace : "uses"
    MpcOsqp --> OSQPData : "configures"
```

**Sources:** [modules/common/math/mpc_osqp.h:33-99](), [modules/common/math/mpc_osqp.cc:22-51]()

### Control Problem Formulation

The MPC controller solves the following optimization problem at each time step:

| Matrix | Description | Usage in Code |
|--------|-------------|---------------|
| `matrix_a_` | System dynamics matrix | State transition model |
| `matrix_b_` | Control input matrix | Control influence on states |
| `matrix_q_` | State cost matrix | Penalizes deviation from reference |
| `matrix_r_` | Control cost matrix | Penalizes control effort |
| `matrix_x_ref_` | Reference state trajectory | Target states to track |

The controller constructs and solves a quadratic program over a prediction horizon to find optimal control inputs while respecting system constraints.

**Sources:** [modules/common/math/mpc_osqp.cc:22-51](), [modules/common/math/mpc_osqp.cc:95-105]()

## OSQP Solver Integration

The system integrates the OSQP (Operator Splitting Quadratic Program) solver for efficient optimization. OSQP is specifically chosen for its robustness in real-time applications and ability to handle large-scale quadratic programs.

### Optimization Pipeline

```mermaid
graph LR
    subgraph "Problem Setup"
        MATRICES["System Matrices<br/>A, B, Q, R"]
        CONSTRAINTS["Constraint Bounds<br/>u_lower, u_upper, x_lower, x_upper"]
        INITIAL["Initial State<br/>matrix_initial_x_"]
    end
    
    subgraph "OSQP Problem Construction"
        KERNEL["CalculateKernel()<br/>Builds P matrix"]
        GRADIENT["CalculateGradient()<br/>Builds q vector"]
        EQUALITY["CalculateEqualityConstraint()<br/>Builds A matrix"]
        BOUNDS["CalculateConstraintVectors()<br/>Builds l, u vectors"]
    end
    
    subgraph "OSQP Execution"
        OSQP_SETUP["osqp_setup()"]
        OSQP_SOLVE["osqp_solve()"]
        SOLUTION["Extract control_cmd"]
    end
    
    MATRICES --> KERNEL
    MATRICES --> GRADIENT
    MATRICES --> EQUALITY
    CONSTRAINTS --> BOUNDS
    INITIAL --> EQUALITY
    
    KERNEL --> OSQP_SETUP
    GRADIENT --> OSQP_SETUP
    EQUALITY --> OSQP_SETUP
    BOUNDS --> OSQP_SETUP
    
    OSQP_SETUP --> OSQP_SOLVE
    OSQP_SOLVE --> SOLUTION
```

**Sources:** [modules/common/math/mpc_osqp.cc:281-340](), [modules/common/math/mpc_osqp.cc:53-92](), [modules/common/math/mpc_osqp.cc:107-178]()

### Solver Configuration

The OSQP solver is configured through the `Settings()` method with parameters optimized for real-time control:

- `max_iteration_`: Maximum solver iterations
- `eps_abs_`: Absolute tolerance for convergence
- `polish`: Enables solution polishing for accuracy
- `scaled_termination`: Uses scaled termination criteria

**Sources:** [modules/common/math/mpc_osqp.cc:219-234](), [docker/build/installers/install_osqp.sh:25-60]()

## Mathematical Foundation

### System Dynamics Model

The control system operates on a discrete-time state-space model:

```
x(k+1) = A * x(k) + B * u(k)
```

Where:
- `x(k)` represents the vehicle state vector at time step k
- `u(k)` represents the control input vector
- `A` and `B` are the system dynamics matrices

This formulation is implemented in the `CalculateEqualityConstraint()` method, which builds the constraint matrix for the optimization problem.

**Sources:** [modules/common/math/mpc_osqp.cc:107-178]()

### Cost Function

The quadratic cost function minimizes tracking error and control effort:

```
J = Σ(||x(k) - x_ref(k)||²_Q + ||u(k)||²_R)
```

This is constructed in the `CalculateKernel()` and `CalculateGradient()` methods, which build the Hessian matrix P and gradient vector q for the OSQP solver.

**Sources:** [modules/common/math/mpc_osqp.cc:53-92](), [modules/common/math/mpc_osqp.cc:95-105]()

## Supporting Utilities

### Hermite Spline Interpolation

The `HermiteSpline` template class provides smooth trajectory interpolation for both 1D and 2D spaces, supporting cubic (N=3) and quintic (N=5) splines.

```mermaid
graph TB
    subgraph "HermiteSpline Template"
        SPLINE_3["HermiteSpline<T,3><br/>Cubic Spline"]
        SPLINE_5["HermiteSpline<T,5><br/>Quintic Spline"]
    end
    
    subgraph "Evaluation Orders"
        ORDER_0["Position (order=0)"]
        ORDER_1["Velocity (order=1)"]
        ORDER_2["Acceleration (order=2)"]
        ORDER_3["Jerk (order=3)"]
    end
    
    subgraph "Data Types"
        DOUBLE["double values"]
        EIGEN_VEC["Eigen::Vector2d"]
    end
    
    SPLINE_3 --> ORDER_0
    SPLINE_3 --> ORDER_1
    SPLINE_3 --> ORDER_2
    SPLINE_3 --> ORDER_3
    
    SPLINE_5 --> ORDER_0
    SPLINE_5 --> ORDER_1
    SPLINE_5 --> ORDER_2
    SPLINE_5 --> ORDER_3
    
    DOUBLE --> SPLINE_3
    DOUBLE --> SPLINE_5
    EIGEN_VEC --> SPLINE_3
    EIGEN_VEC --> SPLINE_5
```

The splines are used for smooth trajectory generation and interpolation between control points, ensuring continuous derivatives up to the desired order.

**Sources:** [modules/common/math/hermite_spline.h:34-201]()

### Build Configuration

The Control System dependencies are managed through Bazel build configuration, including critical external libraries:

| Dependency | Purpose | Version |
|------------|---------|---------|
| `@osqp` | Quadratic programming solver | 0.5.0 |
| `@eigen` | Linear algebra operations | Latest |
| `//modules/common/math/qp_solver` | Additional QP utilities | Internal |

**Sources:** [modules/common/math/BUILD:50-60](), [docker/build/installers/install_osqp.sh:25-31]()

---

