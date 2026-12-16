<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 3 Implementation Frameworks · fetched 2026-11-19 -->

# Implementation Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb](Chapter1_Introduction/Ch1_Introduction_TFP.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb)
- [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb)
- [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb](Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC_current.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_TFP.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb)
- [Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb](Chapter5_LossFunctions/Ch5_LossFunctions_TFP.ipynb)
- [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb)
- [Chapter6_Priorities/Ch6_Priors_TFP.ipynb](Chapter6_Priorities/Ch6_Priors_TFP.ipynb)
- [Prologue/Prologue.ipynb](Prologue/Prologue.ipynb)
- [README.md](README.md)

</details>



This page provides an overview of the different probabilistic programming frameworks used throughout the Bayesian Methods for Hackers repository. It explains the characteristics of each framework, their relationships, and how they are implemented across the book's chapters. For information about specific applications of these frameworks, see [Chapter Implementations](#4), [Chapter 1: Introduction to Bayesian Methods](#4), and other chapter-specific pages.

## Overview of Frameworks

The repository implements Bayesian methods and probabilistic programming using several frameworks to provide flexibility to readers with different preferences and experience levels:

1. **PyMC** - Multiple versions represented:
   - PyMC2 (legacy version)
   - PyMC3 (intermediate version)
   - Current PyMC (latest version)

2. **TensorFlow Probability (TFP)** - Google's probabilistic programming library built on TensorFlow

Each chapter in the book contains parallel implementations across these frameworks, allowing readers to choose their preferred implementation or compare approaches.

```mermaid
graph TD
    subgraph "Repository Structure"
        A["Bayesian Methods for Hackers"]
        A --> B["Implementation Frameworks"]
        
        B --> C1["PyMC2 Implementation"]
        B --> C2["PyMC3 Implementation"]
        B --> C3["Current PyMC Implementation"]
        B --> C4["TensorFlow Probability (TFP) Implementation"]
        
        C1 --> D1["Chapter Notebooks (.ipynb)"]
        C2 --> D2["Chapter Notebooks (.ipynb)"]
        C3 --> D3["Chapter Notebooks (.ipynb)"]
        C4 --> D4["Chapter Notebooks (.ipynb)"]
    end
```

Sources: [README.md:32-76](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:25-79]()

## PyMC Framework History

PyMC has evolved through different versions, each maintaining the core probabilistic programming capabilities while improving implementation, features, and performance.

```mermaid
flowchart TD
    PyMC2["PyMC2"] -->|Evolution| PyMC3["PyMC3"]
    PyMC3 -->|Evolution| CurrentPyMC["Current PyMC"]
    
    subgraph "PyMC2 (Legacy)"
        PyMC2_Model["Model definition"]
        PyMC2_MCMC["MCMC sampling"]
        PyMC2_Analysis["Posterior analysis"]
    end
    
    subgraph "PyMC3"
        PyMC3_Model["Model context manager"]
        PyMC3_Theano["Theano backend"]
        PyMC3_NUTS["NUTS sampler"]
        PyMC3_Variational["Variational inference"]
    end
    
    subgraph "Current PyMC"
        PyMC_Model["Enhanced model context"]
        PyMC_PyTensor["PyTensor backend"]
        PyMC_Samplers["Improved samplers"]
        PyMC_API["Streamlined API"]
    end
```

Sources: [README.md:13-16](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:3-20](), [Chapter6_Priorities/Ch6_Priors_PyMC_current.ipynb:3-17]()

### PyMC2 (Legacy)

PyMC2 is the original version used in early versions of the book. While considered legacy, it's still included in the repository for historical reference and completeness.

Key characteristics:
- Direct variable definitions without context managers
- Simple API focused on defining models and running MCMC
- Compatible with older Python versions
- Older sampling methods that may be less efficient

### PyMC3

PyMC3 represented a significant evolution with major architectural improvements:

- Uses Theano as backend for computation
- Introduces context manager pattern for model definition
- Improved sampling methods including No-U-Turn Sampler (NUTS)
- Support for variational inference
- More streamlined API

### Current PyMC

The latest version (sometimes referred to as "PyMC" without a version number) includes further improvements:

- Uses PyTensor as backend (successor to Theano)
- Enhanced model context manager
- More efficient sampling algorithms
- Streamlined API with more intuitive naming
- Advanced features for complex model building

Example of PyMC model definition pattern:

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:21-67](), [Chapter5_LossFunctions/Ch5_LossFunctions_PyMC_current.ipynb:17-31]()

## TensorFlow Probability (TFP)

TensorFlow Probability is Google's probabilistic programming library built on TensorFlow, providing capabilities for building probabilistic models integrated with deep learning and other TensorFlow features.

Key characteristics:
- Built on TensorFlow for GPU acceleration and integration with other TF components
- Supports both graph and eager execution modes
- Comprehensive probability distributions
- Advanced MCMC sampling methods
- Automatic differentiation for gradient-based inference

```mermaid
flowchart TD
    TFP["TensorFlow Probability (TFP)"]
    
    subgraph "Core Components"
        Distributions["tfp.distributions<br/>Probability distributions"]
        Bijectors["tfp.bijectors<br/>Transformations"]
        MCMC["tfp.mcmc<br/>Monte Carlo methods"]
        VI["tfp.vi<br/>Variational inference"]
    end
    
    TFP --> Distributions
    TFP --> Bijectors
    TFP --> MCMC
    TFP --> VI
    
    subgraph "Execution Modes"
        Graph["Graph Mode<br/>(Build then run)"]
        Eager["Eager Mode<br/>(Immediate execution)"]
    end
    
    TFP --- Graph
    TFP --- Eager
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:279-307](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:78-105]()

### Graph vs. Eager Execution

TFP can operate in two primary modes:

1. **Graph Mode**:
   - Build computational graph first, then execute
   - More efficient execution, especially for repeated operations
   - Supports compilation optimizations
   - Used with sessions: `tf.Session()`
   
2. **Eager Mode**:
   - Immediate evaluation of operations
   - More intuitive, Python-like behavior
   - Easier debugging
   - No explicit session management needed

The repository examples typically provide patterns that work in both modes using helper functions:

```python
def evaluate(tensors):
    if tf.executing_eagerly():
        return tf.contrib.framework.nest.pack_sequence_as(
            tensors,
            [t.numpy() if tf.contrib.framework.is_tensor(t) else t
             for t in tf.contrib.framework.nest.flatten(tensors)])
    return sess.run(tensors)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:308-389](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:90-107]()

## Framework Selection Guide

Each framework has strengths that make it appropriate for different use cases:

| Framework | Strengths | Best For |
|-----------|-----------|----------|
| PyMC2 | Simpler API, established literature | Learning basic concepts, following older tutorials |
| PyMC3 | Better performance than PyMC2, good documentation | Production use with established ecosystem |
| Current PyMC | Most up-to-date, best performance of PyMC versions | New projects, latest features, long-term support |
| TFP | GPU acceleration, TensorFlow integration | Large-scale models, deep learning integration, performance-critical applications |

When selecting a framework, consider:
- Your existing experience with related libraries
- Performance requirements
- Integration with other systems
- Long-term support needs
- Hardware capabilities (especially for GPU acceleration)

Sources: [README.md:115-152](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:82-114]()

## Framework Implementation Pattern Across Chapters

Each chapter of the book follows a consistent pattern in implementing examples across frameworks.

```mermaid
flowchart LR
    chapter["Chapter Content"] --> concept["Core Concept<br/>Mathematical Explanation"]
    concept --> ProbModel["Probabilistic Model<br/>Definition"]
    
    ProbModel --> PyMC2Impl["PyMC2 Implementation"]
    ProbModel --> PyMC3Impl["PyMC3 Implementation"]
    ProbModel --> PyMCImpl["Current PyMC Implementation"]
    ProbModel --> TFPImpl["TFP Implementation"]
    
    PyMC2Impl & PyMC3Impl & PyMCImpl & TFPImpl --> Results["Visualization<br/>and Analysis"]
```

The repository follows these implementation principles:

1. Each framework implementation of a chapter can be found in a notebook with a naming pattern:
   - `Ch{N}_{Title}_{Framework}.ipynb`
   - Example: `Ch2_MorePyMC_TFP.ipynb`

2. In TFP implementations, code typically follows this pattern:
   - Build model graph/distributions
   - Define sampling or inference step
   - Execute graph (with helper function) to sample from posterior
   - Plot and analyze results

3. In PyMC implementations, code follows this pattern:
   - Define model using context manager
   - Set up MCMC sampling
   - Run sampler
   - Analyze and visualize traces

Sources: [README.md:30-110](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:25-79](), [Chapter3_MCMC/Ch3_IntroMCMC_PyMC_current.ipynb:1-20]()

## Key Technical Differences

While conceptually similar, the frameworks differ in implementation details:

### Model Definition

**PyMC**:
```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

**TFP**:
```python
parameter = tfd.Exponential(rate=1., name="poisson_param").sample()
rv_data_generator = tfd.Poisson(parameter, name="data_generator")
data_generator = rv_data_generator.sample()
```

### Sampling Execution

**PyMC**:
```python
with model:
    trace = pm.sample(1000, tune=1000)
```

**TFP**:
```python
# Define the joint log probability function
def joint_log_prob(observed_data, parameter):
    rv_parameter = tfd.Exponential(1.)
    rv_observed = tfd.Poisson(parameter)
    return (rv_parameter.log_prob(parameter) + 
            rv_observed.log_prob(observed_data))

# Initial state and step size
initial_state = tf.cast([1.0], dtype=tf.float32)
num_results = 5000
num_burnin_steps = 1000

# Define the kernel
kernel = tfp.mcmc.HamiltonianMonteCarlo(
    target_log_prob_fn=lambda p: joint_log_prob(observed_data, p),
    step_size=0.1,
    num_leapfrog_steps=3)

# Execute sampling
samples, _ = tfp.mcmc.sample_chain(
    num_results=num_results,
    current_state=initial_state,
    kernel=kernel,
    num_burnin_steps=num_burnin_steps)

# Evaluate
samples_ = evaluate(samples)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC_current.ipynb:30-67](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:400-500]()

## Dependencies and Prerequisites

The frameworks have different dependency requirements:

**PyMC Dependencies**:
- NumPy
- SciPy
- Matplotlib
- PyTensor (for current PyMC)
- Theano (for PyMC3)

**TFP Dependencies**:
- TensorFlow
- NumPy
- SciPy
- Matplotlib

For TFP implementations, the repository notebooks often use Google Colab, which comes with TensorFlow and TFP pre-installed.

Sources: [README.md:139-147](), [Chapter1_Introduction/Ch1_Introduction_TFP.ipynb:75-105](), [Chapter3_MCMC/Ch3_IntroMCMC_TFP.ipynb:90-107]()

## Framework Versioning and Compatibility

The repository provides implementations for specific versions of each framework:

- PyMC2: Last major version before PyMC3
- PyMC3: Version 3.x series
- Current PyMC: Post-PyMC3, now simply called "PyMC"
- TFP: Versions compatible with TensorFlow 2.x

When using the repository, it's important to match the framework versions to ensure compatibility with the examples.

The repository's approach of maintaining parallel implementations across frameworks and versions ensures longevity and wide applicability of the educational content, regardless of changes in the underlying libraries.

Sources: [README.md:136-152](), [Chapter2_MorePyMC/Ch2_MorePyMC_TFP.ipynb:82-114]()

---

