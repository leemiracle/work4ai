<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 10 Example Applications · fetched 2026-11-24 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brownian_motion.dx](examples/brownian_motion.dx)
- [examples/ctc.dx](examples/ctc.dx)
- [examples/latex.dx](examples/latex.dx)
- [examples/linear-maps.dx](examples/linear-maps.dx)
- [examples/mandelbrot.dx](examples/mandelbrot.dx)
- [examples/manifold-gradients.dx](examples/manifold-gradients.dx)
- [examples/mcmc.dx](examples/mcmc.dx)
- [examples/mcts.dx](examples/mcts.dx)
- [examples/md.dx](examples/md.dx)
- [examples/nn.dx](examples/nn.dx)
- [examples/ode-integrator.dx](examples/ode-integrator.dx)
- [examples/particle-swarm-optimizer.dx](examples/particle-swarm-optimizer.dx)
- [examples/pi.dx](examples/pi.dx)
- [examples/quaternions.dx](examples/quaternions.dx)
- [examples/raytrace.dx](examples/raytrace.dx)
- [examples/regression.dx](examples/regression.dx)
- [examples/rejection-sampler.dx](examples/rejection-sampler.dx)
- [examples/sierpinski.dx](examples/sierpinski.dx)
- [lib/sort.dx](lib/sort.dx)
- [lib/stats.dx](lib/stats.dx)
- [tests/serialize-tests.dx](tests/serialize-tests.dx)
- [tests/set-tests.dx](tests/set-tests.dx)
- [tests/show-tests.dx](tests/show-tests.dx)
- [tests/sort-tests.dx](tests/sort-tests.dx)
- [tests/stats-tests.dx](tests/stats-tests.dx)

</details>



This page provides an overview of the example applications available in the Dex codebase. These examples demonstrate the capabilities of Dex across various domains, from machine learning and simulation to optimization and mathematical modeling. Each example highlights different aspects of Dex's functionality, including automatic differentiation, array programming, type system features, and more.

## Overview of Example Applications

Dex includes a diverse set of example applications that showcase its strengths in numerical and scientific computing:

| Category | Applications |
| --- | --- |
| **Machine Learning** | Neural Networks, Connectionist Temporal Classification, Monte Carlo Tree Search |
| **Optimization** | Particle Swarm Optimizer, Regression |
| **Physics Simulations** | Molecular Dynamics, Ray Tracing |
| **Statistical Methods** | MCMC, Rejection Sampling, Monte Carlo Pi Estimation |
| **Visualization** | Mandelbrot Set, Sierpinski Triangle |
| **Differential Equations** | ODE Integrator |
| **Linear Algebra & Geometry** | Linear Maps, Quaternions, Manifold Gradients |

## Domain-Specific Applications Diagram

```mermaid
flowchart TB
    subgraph "Machine Learning"
        NN["Neural Networks (nn.dx)"]
        CTC["Connectionist Temporal\nClassification (ctc.dx)"]
        MCTS["Monte Carlo Tree Search\n(mcts.dx)"]
    end
    
    subgraph "Optimization"
        PSO["Particle Swarm Optimizer\n(particle-swarm-optimizer.dx)"]
        REG["Regression (regression.dx)"]
    end
    
    subgraph "Physics Simulations"
        MD["Molecular Dynamics\n(md.dx)"]
        RT["Ray Tracing\n(raytrace.dx)"]
    end
    
    subgraph "Statistical Methods"
        MCMC["Markov Chain Monte Carlo\n(mcmc.dx)"]
        RS["Rejection Sampling\n(rejection-sampler.dx)"]
        MCP["Monte Carlo Pi\n(pi.dx)"]
    end
    
    subgraph "Visualization"
        MANDEL["Mandelbrot Set\n(mandelbrot.dx)"]
        SIERP["Sierpinski Triangle\n(sierpinski.dx)"]
    end
    
    subgraph "Differential Equations"
        ODE["ODE Integrator\n(ode-integrator.dx)"]
        BM["Brownian Motion\n(brownian_motion.dx)"]
    end
    
    subgraph "Linear Algebra & Geometry"
        QUAT["Quaternions\n(quaternions.dx)"]
        MG["Manifold Gradients\n(manifold-gradients.dx)"]
        LM["Linear Maps\n(linear-maps.dx)"]
    end
```

Sources: [examples/nn.dx](), [examples/ctc.dx](), [examples/mcts.dx](), [examples/particle-swarm-optimizer.dx](), [examples/regression.dx](), [examples/md.dx](), [examples/raytrace.dx](), [examples/mcmc.dx](), [examples/rejection-sampler.dx](), [examples/pi.dx](), [examples/mandelbrot.dx](), [examples/sierpinski.dx](), [examples/ode-integrator.dx](), [examples/brownian_motion.dx](), [examples/quaternions.dx](), [examples/manifold-gradients.dx](), [examples/linear-maps.dx]()

## Machine Learning Applications

### Neural Networks

The neural network example demonstrates implementing neural network architectures in Dex, including:

- Basic layer abstractions (`Layer` struct)
- Dense and convolutional layers
- A simple point classifier
- A LeNet architecture for image classification
- Training with minibatch SGD

The implementation leverages Dex's automatic differentiation for computing gradients during training.

```mermaid
flowchart TB
    subgraph "Neural Network Components (nn.dx)"
        Layer["struct Layer\n(Line 11-14)"]
        DenseLayer["struct DenseParams\n(Line 19-22)"]
        CNNLayer["struct CNNParams\n(Line 48-51)"]
        SimpleModel["def simple\n(Line 109-121)"]
        LeNet["def lenet\n(Line 178-199)"]
        TrainClass["def trainClass\n(Line 135-156)"]
    end
    
    Layer --> DenseLayer
    Layer --> CNNLayer
    DenseLayer --> SimpleModel
    CNNLayer --> LeNet
    SimpleModel --> TrainClass
    LeNet --> TrainClass
```

Sources: [examples/nn.dx:6-199]()

### Connectionist Temporal Classification (CTC)

The CTC implementation showcases:

- Custom index sets with `FenceAndPosts` and `AllButFirst` to handle sequence alignment
- Dynamic programming for computing sequence probabilities
- Log-space probability calculations to prevent numerical issues

CTC is used for training sequence models (like speech recognition) on unaligned data by marginalizing over all possible alignments.

Sources: [examples/ctc.dx:1-195]()

### Monte Carlo Tree Search

The MCTS implementation demonstrates:

- Tree representation and traversal for game-playing algorithms
- UCT (Upper Confidence bound for Trees) for balancing exploration and exploitation
- Application to the "Count21" game as a demonstration

This algorithm forms the basis of modern game-playing AI systems like AlphaGo.

Sources: [examples/mcts.dx:1-313]()

## Optimization Applications

### Particle Swarm Optimizer

The particle swarm optimizer provides:

- A nature-inspired optimization algorithm that simulates a swarm of particles
- Configurable hyperparameters for exploration vs. exploitation balance
- Application to the Rosenbrock function as a test case

This example shows how Dex can implement vector-based optimization algorithms concisely.

```mermaid
flowchart TB
    subgraph "Particle Swarm Optimizer Implementation"
        Optimize["def optimize\n(Line 56-97)"]
        OptStep["optimStep function\n(Line 67-86)"]
        RandInit["Random initialization\n(Line 87-94)"]
        MinByFst["def minbyfst\n(Line 32)"]
    end
    
    subgraph "Rosenbrock Test Function"
        Rosenbrock["def rosenbrock\n(Line 5-6)"]
        Rosenbrock2["def rosenbrock2\n(Line 10-13)"]
    end
    
    subgraph "Helper Functions"
        RandBounded["def randBounded\n(Line 39-40)"]
    end
    
    Rosenbrock --> Rosenbrock2
    Rosenbrock2 --> Optimize
    RandBounded --> RandInit
    MinByFst --> OptStep
    RandInit --> Optimize
    OptStep --> Optimize
```

Sources: [examples/particle-swarm-optimizer.dx:5-114]()

### Regression

The regression example demonstrates:

- Basis function regression for curve fitting
- A conjugate gradient solver for linear systems
- Synthetic data generation and model evaluation

The example shows how Dex can implement fundamental machine learning algorithms with clean, mathematical code.

Sources: [examples/regression.dx:1-86]()

## Physics Simulations

### Molecular Dynamics

The molecular dynamics simulation showcases:

- Physical spaces (free, periodic boundary conditions)
- Energy functions for particle interactions
- FIRE (Fast Inertial Relaxation Engine) descent for energy minimization
- Neighbor list optimization for efficient computation
- Visualization of 2D particle systems

```mermaid
flowchart TB
    subgraph "Molecular Dynamics Concepts vs. Code Entities"
        ForceField["Force Field"] ---|"implemented as"| SoftSphere["def soft_sphere\n(Line 67-70)"]
        Energy["Potential Energy"] ---|"implemented as"| PairEnergy["def pair_energy\n(Line 80-86)"]
        Minimization["Energy Minimization"] ---|"implemented as"| FireDescent["struct FireDescentState\n(Line 92-98)"]
        Minimization ---|"implemented as"| FireInit["def fire_descent_init\n(Line 100-111)"]
        Minimization ---|"implemented as"| FireStep["def fire_descent_step\n(Line 112-161)"]
        Neighbors["Neighbor Lists"] ---|"implemented as"| CellTable["def cell_table\n(Line 331-338)"]
        Neighbors ---|"implemented as"| NeighborList["def neighbor_list\n(Line 422-432)"]
        Periodic["Periodic Boundaries"] ---|"implemented as"| PeriodicDisp["def periodic_displacement\n(Line 55-56)"]
        Simulation["Simulation"] ---|"implemented as"| SimulateFunc["def simulate\n(Line 545-571)"]
    end
```

Sources: [examples/md.dx:9-685]()

### Ray Tracing

The ray tracer implements:

- A physically-based rendering system for 3D scenes
- Ray-object intersection calculations
- Material and light modeling with reflections
- Monte Carlo sampling for global illumination
- Scene description with various object types

```mermaid
flowchart TB
    subgraph "Ray Tracing Components"
        Ray["struct Ray\n(Line 113-116)"]
        Objects["enum ObjectGeom\n(Line 95-98)"]
        Surface["enum Surface\n(Line 100-102)"]
        Scene["struct Scene\n(Line 125-126)"]
        Camera["struct Camera\n(Line 256-261)"]
    end
    
    subgraph "Core Algorithms"
        RayMarch["def raymarch\n(Line 172-204)"]
        Trace["def trace\n(Line 236-253)"]
        TakePicture["def takePicture\n(Line 275-286)"]
    end
    
    Ray --> RayMarch
    Objects --> RayMarch
    Surface --> Trace
    RayMarch --> Trace
    Scene --> TakePicture
    Camera --> TakePicture
    Trace --> TakePicture
```

Sources: [examples/raytrace.dx:1-332]()

## Statistical Methods

### Markov Chain Monte Carlo (MCMC)

The MCMC implementation provides:

- A general framework for MCMC sampling
- Metropolis-Hastings algorithm
- Hamiltonian Monte Carlo (HMC)
- Application to multivariate normal distributions

This example highlights Dex's capabilities for statistical algorithms and gradient-based sampling methods.

Sources: [examples/mcmc.dx:1-123]()

### Rejection Sampling

The rejection sampler shows:

- Implementation of the rejection sampling algorithm
- Application to sampling from a Binomial distribution
- Comparison with alternative sampling methods (inversion sampling)

This example demonstrates probabilistic sampling techniques in Dex.

Sources: [examples/rejection-sampler.dx:1-87]()

### Monte Carlo Pi Estimation

This example demonstrates:

- Area-based Monte Carlo estimation of π
- Average value estimation approach
- Analysis of estimation variance

The implementation shows how simple Monte Carlo methods can be expressed in Dex.

Sources: [examples/pi.dx:1-36]()

## Visualization Applications

### Mandelbrot Set

The Mandelbrot set visualization shows:

- Complex number operations in Dex
- The escape time algorithm for determining if a point is in the set
- Grid-based evaluation for visualization

This example demonstrates how mathematical visualizations can be implemented concisely.

Sources: [examples/mandelbrot.dx:1-30]()

### Sierpinski Triangle

The Sierpinski triangle example:

- Implements the "Chaos Game" algorithm for generating the fractal
- Demonstrates iterative function systems
- Shows how to create visualizations of mathematical objects

Sources: [examples/sierpinski.dx:1-25]()

## Dex Features Utilized Across Examples

The following diagram shows how different Dex language features are utilized across the example applications:

```mermaid
flowchart TB
    subgraph "Dex Features"
        AD["Automatic\nDifferentiation"]
        AP["Array\nProgramming"]
        TS["Type System"]
        LA["Linear Algebra"]
        ST["State Monad"]
        PC["Parallel\nCapabilities"]
        VIS["Visualization"]
    end
    
    NN["Neural Networks\n(nn.dx)"] --> AD
    NN --> AP
    NN --> TS
    
    MCMC["MCMC\n(mcmc.dx)"] --> AD
    MCMC --> ST
    
    MD["Molecular Dynamics\n(md.dx)"] --> PC
    MD --> ST
    MD --> AP
    
    RT["Ray Tracing\n(raytrace.dx)"] --> PC
    RT --> AP
    RT --> VIS
    
    ODE["ODE Integrator\n(ode-integrator.dx)"] --> AD
    ODE --> AP
    
    PSO["Particle Swarm\n(particle-swarm-optimizer.dx)"] --> AP
    PSO --> PC
    
    LM["Linear Maps\n(linear-maps.dx)"] --> TS
    LM --> LA
    
    QUAT["Quaternions\n(quaternions.dx)"] --> LA
    QUAT --> VIS
    
    MG["Manifold Gradients\n(manifold-gradients.dx)"] --> AD
    MG --> LA
```

Sources: [examples/nn.dx](), [examples/mcmc.dx](), [examples/md.dx](), [examples/raytrace.dx](), [examples/ode-integrator.dx](), [examples/particle-swarm-optimizer.dx](), [examples/linear-maps.dx](), [examples/quaternions.dx](), [examples/manifold-gradients.dx]()

## Differential Equations

### ODE Integrator

The ODE integrator provides:

- Implementation of the Dormand-Prince method with adaptive step size
- Runge-Kutta integration step
- Error estimation and step size adjustment
- Application to linear dynamics as an example

This implementation demonstrates how Dex can express numerical algorithms for differential equations concisely.

Sources: [examples/ode-integrator.dx:1-193]()

### Brownian Motion

The Brownian motion example demonstrates:

- Stateless, constant-memory sampling of Brownian paths
- Extension to multidimensional Brownian sheets
- Use of type classes to generalize across output dimensions
- Visualization of sample paths

This example showcases advanced type-level programming in Dex for stochastic processes.

Sources: [examples/brownian_motion.dx:1-182]()

## Linear Algebra and Geometry

### Linear Maps

The linear maps example demonstrates:

- Polymorphic operations on different types of linear maps
- Implementations for scalar, diagonal, triangular, and skew-symmetric maps
- Type classes for linear map operations
- Applications to Gaussian distributions and SDEs

This example shows how Dex's type system can be used to create generic algorithms over different mathematical structures.

Sources: [examples/linear-maps.dx:1-380]()

### Quaternions

The quaternions example provides:

- Implementation of quaternion algebra for 3D rotations
- Conversion between Euler angles and quaternions
- Visualization of 3D rotations using three.js integration
- Operations such as multiplication, conjugation, and inversion

Sources: [examples/quaternions.dx:1-288]()

### Manifold Gradients

This example shows:

- Generalization of Dex's differentiation to manifolds
- Definition of tangent spaces and exponential/logarithm maps
- Examples on the circle (S¹) and sphere (S²)
- Comparison with standard differentiation on Euclidean spaces

Sources: [examples/manifold-gradients.dx:1-302]()

## Conclusion

These example applications showcase the breadth and depth of what can be implemented in Dex. The language's combination of automatic differentiation, array programming, and expressive type system make it well-suited for scientific computing, machine learning, and mathematical modeling.

Each example demonstrates different aspects of Dex's capabilities, from its ability to represent complex mathematical structures to its support for high-performance numerical algorithms. These examples serve as both a learning resource for Dex programmers and a demonstration of the language's potential for real-world applications.

---

