<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 5 Chapter 2: More PyMC · fetched 2026-11-19 -->

# Chapter 2: More PyMC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb](Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb)
- [Chapter2_MorePyMC/daft_plot.py](Chapter2_MorePyMC/daft_plot.py)
- [Chapter2_MorePyMC/separation_plot.py](Chapter2_MorePyMC/separation_plot.py)
- [Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb](Chapter6_Priorities/Ch6_Priors_PyMC3.ipynb)

</details>



This page introduces more advanced PyMC syntax and concepts, building on the basics covered in Chapter 1. It explains how to work with PyMC's model context, various types of variables, integrating Theano operations, including observations in models, and developing Bayesian modeling approaches. For fundamental PyMC concepts, see [Chapter 1: Introduction to Bayesian Methods](#4).

## Model Context in PyMC3

In PyMC3, variables are defined and managed within a `Model` context. This context-based approach provides a clean way to organize variables and their relationships.

```mermaid
flowchart TB
    subgraph "PyMC Model Context"
        M["with pm.Model() as model:"]
        V1["parameter = pm.Exponential(...)"]
        V2["data_generator = pm.Poisson(...)"]
        V3["observed_data = pm.Poisson(..., observed=data)"]
        
        M --> V1
        M --> V2
        M --> V3
    end
    
    subgraph "Outside Context"
        access["Access variables outside context"]
        create["Cannot create new model variables"]
    end
    
    V1 --> access
    V2 --> access
    V3 --> access
```

### Creating and Using Model Contexts

Models in PyMC3 are created using Python's context manager syntax (`with` statement). All variables created within this context are automatically assigned to the model.

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0)
    data_generator = pm.Poisson("data_generator", parameter)
```

You can continue working with the same model by using the model object in another context:

```python
with model:
    data_plus_one = data_generator + 1
```

Variables assigned to a model have their own names, which are used for reference in sampling and posterior analysis:

```python
with pm.Model() as model:
    theta = pm.Exponential("theta", 2.0)
    data_generator = pm.Poisson("data_generator", theta)
```

Variables can be examined outside the model context once they've been defined, but new variables must be created within the model context.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:22-71](), [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:106-107]()

## PyMC3 Variables

PyMC3 deals with two types of programming variables: stochastic and deterministic.

```mermaid
flowchart TB
    subgraph "PyMC3 Variable Types"
        SV["Stochastic Variables"]
        DV["Deterministic Variables"]
        
        SV --> |"Examples"| S1["pm.Poisson(...)"]
        SV --> |"Examples"| S2["pm.DiscreteUniform(...)"]
        SV --> |"Examples"| S3["pm.Exponential(...)"]
        
        DV --> |"Examples"| D1["pm.Deterministic(...)"]
        DV --> |"Examples"| D2["lambda_1 + lambda_2"]
        DV --> |"Examples"| D3["pm.math.switch(...)"]
    end
    
    SV --> |"Has randomness\neven with known\nparameters"| uncertainty["Inherent Uncertainty"]
    DV --> |"No randomness\nwhen parameters\nknown"| certainty["Deterministic Output"]
```

### Test Values

All PyMC3 variables have an initial value called a `test_value`, which is used as the starting point for sampling if no other start is specified:

```python
print("parameter.tag.test_value =", parameter.tag.test_value)
print("data_generator.tag.test_value =", data_generator.tag.test_value)
print("data_plus_one.tag.test_value =", data_plus_one.tag.test_value)
```

This initial state can be changed at variable creation by specifying a value for the `testval` parameter:

```python
with pm.Model() as model:
    parameter = pm.Exponential("poisson_param", 1.0, testval=0.5)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:169-227]()

### Stochastic Variables

Stochastic variables are variables that remain random even if you know all their parameter values. They're initialized with a `name` argument and additional parameters specific to their distribution:

```python
some_variable = pm.DiscreteUniform("discrete_uni_var", 0, 4)
```

For multivariable problems, the `shape` keyword can create arrays of independent stochastic variables:

```python
betas = pm.Uniform("betas", 0, 1, shape=N)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:235-263]()

### Deterministic Variables

Deterministic variables are completely determined by their inputs - they have no randomness if their inputs are known. They can be created explicitly or implicitly:

Explicit creation:
```python
deterministic_variable = pm.Deterministic("deterministic variable", some_function_of_variables)
```

Implicit creation (through basic operations):
```python
new_deterministic_variable = lambda_1 + lambda_2
```

An example from the text message model:
```python
lambda_ = pm.math.switch(tau >= idx, lambda_1, lambda_2)
```

This creates a deterministic variable that switches between `lambda_1` and `lambda_2` based on the value of `tau`.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:271-359]()

## Theano Integration in PyMC3

PyMC3 uses the Theano framework for computational efficiency. Unlike NumPy, which immediately executes computations, Theano builds a computational graph first and executes it later.

```mermaid
flowchart LR
    subgraph "Theano in PyMC3"
        TT["Theano Tensors"]
        CG["Compute Graph"]
        LE["Lazy Evaluation"]
        OPT["Optimization"]
        GRAD["Auto-differentiation"]
    end
    
    TT --> CG
    CG --> LE
    CG --> OPT
    CG --> GRAD
    
    subgraph "Applications"
        StackTensors["tt.stack([p1, p2])"]
        Switch["pm.math.switch(...)"]
        Operations["Math Operations"]
    end
```

Theano allows PyMC3 to:
1. Build computational graphs instead of immediately executing operations
2. Perform mathematical optimizations on these graphs
3. Compute gradients automatically (for MCMC methods)
4. Compile to C or GPU code for speed

Example of using Theano in PyMC3:
```python
import theano.tensor as tt

with pm.Model() as theano_test:
    p1 = pm.Uniform("p", 0, 1)
    p2 = 1 - p1
    p = tt.stack([p1, p2])
    
    assignment = pm.Categorical("assignment", p)
```

Here, `tt.stack()` combines two separate Theano variables into a vector that can be used by the `Categorical` variable.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:365-406]()

## Including Observations in the Model

To incorporate data into PyMC3 models, we use the `observed` parameter when defining stochastic variables. This fixes the variable's value to the given data:

```python
data = np.array([10, 5])
with model:
    fixed_variable = pm.Poisson("fxd", 1, observed=data)
```

For the text message example from Chapter 1, we incorporate the observed data as follows:

```python
data = np.array([10, 25, 15, 20, 35])
with model:
    obs = pm.Poisson("obs", lambda_, observed=data)
```

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:457-511]()

## Bayesian Modeling Approach

A good starting approach to Bayesian modeling is to think about how your data might have been generated. This "data generation story" helps structure your model.

```mermaid
flowchart TD
    subgraph "Data Generation Story"
        direction TB
        Q1["What random variable best describes the data?"]
        Q2["What parameters does this distribution need?"]
        Q3["Do we know these parameters?"]
        Q4["What distributions describe these parameters?"]
        Q5["What are good priors for hyperparameters?"]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 -->|"No"| Q4
        Q4 --> Q5
    end
    
    subgraph "SMS Example Model"
        SMS_Count["SMS count data: Poisson"]
        Lambda["λ parameter: Changes over time"]
        Switch["Switchpoint τ: When behavior changes"]
        Lambda1["λ₁: Exponential prior"]
        Lambda2["λ₂: Exponential prior"]
        Tau["τ: DiscreteUniform prior"]
        
        SMS_Count --> Lambda
        Lambda --> Switch
        Switch --> Lambda1
        Switch --> Lambda2
        Switch --> Tau
    end
```

### Directed Acyclic Graph (DAG) Representation

The text message example can be visualized as a directed acyclic graph:

```mermaid
graph TD
    subgraph "Text Message Model DAG"
        alpha["α (rate parameter)"]
        tau["τ (switchpoint)"]
        lambda1["λ₁ (rate before switch)"]
        lambda2["λ₂ (rate after switch)"]
        lambda["λ (actual rate used)"]
        obs["Observed SMS counts"]
        
        alpha --> lambda1
        alpha --> lambda2
        tau --> lambda
        lambda1 --> lambda
        lambda2 --> lambda
        lambda --> obs
    end
```

This diagram shows that:
1. `α` is a hyperparameter that influences both `λ₁` and `λ₂`
2. The actual rate `λ` depends on both the switchpoint `τ` and the two rate parameters
3. The observed data depends on `λ`

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:517-545](), [Chapter2_MorePyMC/daft_plot.py:1-31]()

### Creating New Datasets by Retelling the Story

We can generate synthetic data by following the data generation story in reverse:

1. Sample a switchpoint from a Discrete Uniform distribution:
   ```python
   tau = np.random.randint(0, 80)
   ```

2. Draw λ₁ and λ₂ from an Exponential distribution:
   ```python
   alpha = 1./20.
   lambda_1, lambda_2 = np.random.exponential(scale=1/alpha, size=2)
   ```

3. Generate text message counts from Poisson distributions with appropriate rates:
   ```python
   data = np.r_[stats.poisson.rvs(mu=lambda_1, size=tau), 
               stats.poisson.rvs(mu=lambda_2, size=80-tau)]
   ```

This process allows us to create artificial datasets that follow our model assumptions, which can be useful for model validation and simulation studies.

Sources: [Chapter2_MorePyMC/Ch2_MorePyMC_PyMC3.ipynb:551-631]()

## Visualizing Model Results

PyMC3 provides various visualization tools for assessing model fit and exploring posterior distributions.

### Separation Plots

Separation plots are useful for visualizing the fit of binary classification models:

```python
from separation_plot import separation_plot
separation_plot(predictions, actual_outcomes)
```

This visualization sorts predictions from lowest to highest and shows the actual outcomes, helping to assess model calibration.

Sources: [Chapter2_MorePyMC/separation_plot.py:1-53]()

## Summary

Chapter 2 builds on the PyMC foundations by:
1. Explaining model contexts and variable management
2. Distinguishing between stochastic and deterministic variables
3. Introducing Theano integration for computational efficiency
4. Showing how to incorporate observations into models
5. Presenting a framework for developing Bayesian models as data generation stories
6. Demonstrating how to visualize and assess model results

This knowledge enables more complex and expressive probabilistic programming with PyMC3.

---

