<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 7 Chapter 4: The Greatest Theorem Never Told · fetched 2026-11-19 -->

# Chapter 4: The Greatest Theorem Never Told

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC2.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC2.ipynb)
- [Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC3.ipynb](Chapter4_TheGreatestTheoremNeverTold/Ch4_LawOfLargeNumbers_PyMC3.ipynb)

</details>



## Purpose and Scope

This document provides technical documentation for Chapter 4 of the "Probabilistic Programming and Bayesian Methods for Hackers" repository. The chapter focuses on the Law of Large Numbers (LLN), a fundamental statistical theorem that underpins many Bayesian computational methods. This page explains the theoretical concepts, implementation approaches across different frameworks (PyMC and TensorFlow Probability), and practical applications demonstrated in the chapter.

For information about MCMC methods, see [Chapter 3: Opening the Black Box of MCMC](#6). For applications of Bayesian decision theory that build on these concepts, see [Chapter 5: Loss Functions](#8).

## Theoretical Foundation: The Law of Large Numbers

The Law of Large Numbers (LLN) represents a cornerstone theorem in probability theory that demonstrates how the average of many independent observations of a random variable converges to its expected value as the number of observations increases.

```mermaid
flowchart TB
    subgraph "Law of Large Numbers Concept"
        A["Sample Mean (x̄ₙ)"] -->|"n → ∞"| B["Expected Value (μ)"]
        C["Variance of Estimate"] -->|"decreases with n"| D["More Precise Inference"]
    end
    
    subgraph "Applications in Bayesian Methods"
        E["Monte Carlo Integration"] 
        F["Expectation Approximation"]
        G["Posterior Sampling"]
    end
    
    B --> E
    B --> F
    B --> G
```

The chapter presents two main variants:

1. **Weak Law of Large Numbers (WLLN)**: States that the sample average converges in probability to the expected value
2. **Strong Law of Large Numbers (SLLN)**: States that the sample average converges almost surely to the expected value

These concepts are foundational for understanding Monte Carlo methods, which are computational techniques that use repeated random sampling to obtain numerical results.

## Implementation in Probabilistic Programming

Chapter 4 demonstrates how the Law of Large Numbers is implemented and leveraged in probabilistic programming frameworks. Different implementations are provided across PyMC and TensorFlow Probability (TFP).

```mermaid
flowchart LR
    subgraph "Implementation Patterns"
        A["Random Sample Generation"]
        B["Aggregation Functions"]
        C["Convergence Evaluation"]
    end
    
    subgraph "Framework Components"
        D["PyMC Sampling Methods"]
        E["TFP Distribution Objects"]
        F["NumPy/SciPy Statistical Tools"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> E
    B --> F
    C --> F
```

### PyMC Implementation

In PyMC implementations, the Law of Large Numbers is demonstrated through:

1. Generating samples from probability distributions
2. Calculating sample means and variances
3. Showing convergence as sample size increases
4. Visualizing how estimates become more precise with larger samples

The chapter uses PyMC's random variable objects and sampling methods to demonstrate these principles in action.

### TensorFlow Probability Implementation

The TFP implementation follows similar patterns but leverages TensorFlow's computational graph approach:

1. Using TFP distribution objects to generate samples
2. Utilizing TensorFlow operations for efficient aggregation
3. Demonstrating convergence in a vectorized manner
4. Taking advantage of GPU acceleration for large sample calculations

## Practical Applications

The chapter demonstrates several practical applications of the Law of Large Numbers in Bayesian inference:

### Monte Carlo Integration

```mermaid
flowchart TD
    subgraph "Monte Carlo Integration Process"
        A["Define Target Function f(x)"]
        B["Generate Random Samples"]
        C["Evaluate Function at Samples"]
        D["Calculate Sample Average"]
        E["Estimate Integral Value"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Error Analysis"
        F["Error Decreases at Rate O(1/√n)"]
        G["Confidence Intervals Shrink"]
    end
    
    D --> F
    F --> G
```

### Importance Sampling

The chapter covers importance sampling as an extension of basic Monte Carlo methods:

1. Sampling from a proposal distribution instead of the target distribution
2. Weighting samples to account for the difference between distributions
3. Demonstrating how this can be more efficient for certain problems

### Convergence Diagnostics

Chapter 4 also introduces methods to evaluate when "enough" samples have been collected:

1. Monitoring the running mean
2. Calculating effective sample size
3. Assessing Monte Carlo error

## Connection to Bayesian Inference

```mermaid
flowchart LR
    subgraph "Bayesian Workflow"
        A["Define Model"]
        B["Sample from Posterior"]
        C["Calculate Expectations"]
        D["Make Decisions"]
    end
    
    subgraph "LLN Applications"
        E["Posterior Sampling"]
        F["Expectation Estimation"]
        G["Uncertainty Quantification"]
    end
    
    A --> B
    B --> C
    C --> D
    
    B --- E
    C --- F
    D --- G
```

The chapter demonstrates how the Law of Large Numbers underpins computational Bayesian methods by:

1. Enabling posterior approximation through sampling
2. Providing theoretical guarantees for Monte Carlo methods
3. Establishing convergence rates for expectation estimates
4. Forming the foundation for more complex sampling methods like MCMC

## Technical Implementation Details

### Random Number Generation

The implementations leverage random number generators from both PyMC and TFP to create samples from various probability distributions:

1. Uniform distributions
2. Normal distributions
3. More complex distributions like Beta and Gamma

### Demonstration of Convergence

Both implementations include code to demonstrate convergence by:

1. Generating increasingly large sample sizes
2. Computing running means
3. Visualizing convergence through plots
4. Calculating error bounds based on sample variance

## Summary

Chapter 4 provides a thorough technical exploration of the Law of Large Numbers and its central role in computational Bayesian methods. It bridges theoretical statistical concepts with practical implementation approaches in multiple probabilistic programming frameworks. The chapter forms a crucial link between the MCMC methods introduced in [Chapter 3](#6) and the decision theory concepts developed in [Chapter 5](#8).

---

