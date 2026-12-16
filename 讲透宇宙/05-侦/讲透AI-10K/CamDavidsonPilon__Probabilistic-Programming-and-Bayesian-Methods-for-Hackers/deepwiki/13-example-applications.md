<!-- source: DeepWiki mcp.deepwiki.com · repo CamDavidsonPilon/Probabilistic-Programming-and-Bayesian-Methods-for-Hackers · page 13 Example Applications · fetched 2026-11-19 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExamplesFromChapters/Chapter1/SMS_behaviour.py](ExamplesFromChapters/Chapter1/SMS_behaviour.py)
- [ExamplesFromChapters/Chapter2/ABtesting.py](ExamplesFromChapters/Chapter2/ABtesting.py)
- [ExamplesFromChapters/Chapter2/FreqOfCheaters.py](ExamplesFromChapters/Chapter2/FreqOfCheaters.py)
- [ExamplesFromChapters/Chapter2/ORingFailure.py](ExamplesFromChapters/Chapter2/ORingFailure.py)
- [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py](ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py)
- [sandbox/ABCtests.ipynb](sandbox/ABCtests.ipynb)
- [sandbox/CommitDataForChapter1.ipynb](sandbox/CommitDataForChapter1.ipynb)
- [sandbox/GithubUsers.ipynb](sandbox/GithubUsers.ipynb)
- [sandbox/SpaceShuttleBayesFactor.ipynb](sandbox/SpaceShuttleBayesFactor.ipynb)
- [sandbox/Sum of Gaussian Distributions + noise.ipynb](sandbox/Sum of Gaussian Distributions + noise.ipynb)

</details>



This page documents the practical example applications included in the Probabilistic-Programming-and-Bayesian-Methods-for-Hackers repository. These examples demonstrate how to apply Bayesian methods to real-world problems using probabilistic programming frameworks. Each example showcases a different application area of Bayesian statistics, serving as a reference for implementing similar solutions to your own data analysis challenges.

## Overview of Example Applications

The repository contains several example applications that demonstrate practical implementations of Bayesian methods. These range from change-point detection to A/B testing, clustering, and estimation problems. Each example illustrates a different approach to probabilistic modeling and inference.

### Example Application Types Diagram

```mermaid
flowchart TD
    subgraph "Example Applications"
        CP["Change Point Detection"]
        AB["A/B Testing"]
        EST["Parameter Estimation"]
        CLU["Clustering"]
        BF["Bayes Factor Analysis"]
    end
    
    subgraph "Implementation Frameworks"
        PYMC["PyMC"]
        TFP["TensorFlow Probability"]
    end
    
    subgraph "Real-world Problems"
        SMS["SMS Message Analysis"]
        GH["GitHub Users Estimation"]
        OR["O-Ring Failure Analysis"]
        GMM["Gaussian Mixture Modeling"]
        CHT["Cheating Detection"]
    end
    
    CP --> SMS
    EST --> GH
    EST --> CHT
    CLU --> GMM
    AB --> AB_IMPL["Conversion Rate Comparison"]
    BF --> OR
    
    SMS --> PYMC
    GH --> PYMC
    OR --> PYMC
    GMM --> PYMC
    CHT --> PYMC
    AB_IMPL --> PYMC
```

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29](), [sandbox/GithubUsers.ipynb:1-244](), [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42](), [ExamplesFromChapters/Chapter2/ABtesting.py:1-40](), [ExamplesFromChapters/Chapter2/ORingFailure.py:1-33](), [ExamplesFromChapters/Chapter2/FreqOfCheaters.py:1-18]()

## Change Point Detection

One of the fundamental applications demonstrated is change point detection in time series data. This is particularly useful for identifying when a significant shift occurs in a process.

### SMS Message Frequency Analysis

This example analyzes the frequency of text messages over time to detect when a significant change in behavior occurred. The model uses a Poisson distribution to model message counts and tries to identify the point where the rate parameter changes.

```mermaid
sequenceDiagram
    participant D as "Data Source"
    participant M as "PyMC Model"
    participant CP as "Change Point Detection"
    participant V as "Visualization"
    
    D->>M: "Text message counts"
    M->>CP: "Define Poisson model with<br/>two different lambda parameters"
    CP->>M: "Infer when rate parameter<br/>changes (tau)"
    M->>V: "Posterior distributions<br/>of lambda_1, lambda_2, tau"
    Note over V: "Plot shows most likely<br/>change point in messaging behavior"
```

The implementation uses:
- Exponential priors for the rate parameters (`lambda_1` and `lambda_2`)
- A discrete uniform prior for the change point (`tau`)
- A Poisson likelihood for the observed data

Key code components:
- The `lambda_` deterministic function pieces together the two rate parameters based on the change point
- MCMC sampling to infer the posterior distributions

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29]()

## Parameter Estimation Examples

### GitHub User Count Estimation

This example demonstrates how to estimate the total number of GitHub users based on a sample of user IDs observed from the GitHub public timeline feed. It uses the maximum observed ID and Bayesian inference to estimate the total population size.

```mermaid
flowchart TD
    A["GitHub API<br/>Timeline Feed"] --> B["Extract User IDs"]
    B --> C["Find Maximum User ID"]
    C --> D["Create Uniform Model<br/>for Population Size"]
    D --> E["MCMC Sampling"]
    E --> F["Posterior Distribution<br/>of Total User Count"]
    
    subgraph "Bayesian Model"
        D
        E
        F
    end
```

The model assumptions include:
- User IDs are assigned sequentially
- Every user is equally likely to perform an event (this is acknowledged as a simplification)
- The uniform prior distribution for the total population extends beyond the maximum observed ID

This example illustrates how to make inferences about population sizes from limited observations, a common challenge in many domains.

Sources: [sandbox/GithubUsers.ipynb:1-244]()

### Cheating Detection

This example estimates the prevalence of cheating in a population using a clever survey technique called the "unmatched count technique." This method provides respondents with anonymity to encourage honest reporting of sensitive behaviors.

The implementation:
- Uses a binomial model with a skewed probability function
- Accounts for the survey design where only some respondents are asked about the sensitive behavior
- Demonstrates how to extract hidden information from aggregate statistics

Sources: [ExamplesFromChapters/Chapter2/FreqOfCheaters.py:1-18]()

## A/B Testing and Hypothesis Evaluation

### Bayesian A/B Testing

This example demonstrates how to perform A/B testing using Bayesian methods, which offers advantages over traditional frequentist approaches, especially with unequal sample sizes.

The implementation:
- Sets up two conversion rate parameters (`p_A` and `p_B`)
- Creates a deterministic variable `delta` to track the difference between the rates
- Uses a Bernoulli likelihood model for the observed conversion events
- Samples from the posterior to assess the probability that one version outperforms the other

```mermaid
flowchart LR
    A["Observation Data<br/>Group A"] --> C["Bernoulli Model<br/>Parameter p_A"]
    B["Observation Data<br/>Group B"] --> D["Bernoulli Model<br/>Parameter p_B"]
    C --> E["Delta = p_A - p_B"]
    D --> E
    E --> F["Posterior Probability<br/>that A > B"]
```

This approach provides not just a binary answer but a full distribution showing the probability and magnitude of the difference between variants.

Sources: [ExamplesFromChapters/Chapter2/ABtesting.py:1-40]()

### Space Shuttle O-Ring Failure Analysis

This example analyzes the relationship between temperature and O-ring failures in space shuttle launches, famous for its connection to the Challenger disaster.

The model:
- Uses a logistic regression to relate temperature to failure probability
- Implements Bayes factors to compare competing hypotheses about the temperature-failure relationship
- Demonstrates prediction under uncertainty for future launches

The analysis shows how to quantify the relationship between temperature and failure risk, highlighting the value of Bayesian methods for risk assessment.

Sources: [ExamplesFromChapters/Chapter2/ORingFailure.py:1-33](), [sandbox/SpaceShuttleBayesFactor.ipynb:1-266]()

## Clustering with Mixture Models

### Gaussian Mixture Modeling

This example demonstrates using Bayesian methods to perform clustering with Gaussian mixture models. The implementation allows the model to automatically discover the underlying clusters in the data.

```mermaid
flowchart TB
    A["Input Data"] --> B["Define Mixture Model"]
    B --> C["Categorical Assignment Variable"]
    B --> D["Normal Distributions<br/>with Unknown Parameters"]
    C --> E["Assign Data Points<br/>to Components"]
    D --> E
    E --> F["Infer Component<br/>Parameters"]
    F --> G["Clustering Result"]
    
    subgraph "PyMC Implementation"
        B
        C
        D
        E
        F
    end
```

The implementation:
- Uses a categorical variable to assign data points to clusters
- Defines normal distributions with unknown means and standard deviations
- Uses deterministic functions to map assignments to parameters
- Performs MCMC sampling to infer the posterior distributions of all parameters

This approach shows the flexibility of Bayesian methods for unsupervised learning tasks.

Sources: [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42]()

## Application Data Flow Pattern

Most examples in the repository follow a similar pattern for data processing and analysis, as illustrated below:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Prior Specification"]
    C --> D["Likelihood Definition"]
    D --> E["Posterior Sampling"]
    E --> F["Posterior Analysis<br/>and Visualization"]
    
    subgraph "PyMC Framework"
        C
        D
        E
    end
```

This pattern demonstrates the typical workflow in Bayesian analysis:
1. Prepare and understand your data
2. Define an appropriate probabilistic model
3. Specify prior distributions based on domain knowledge
4. Define the likelihood function connecting data to the model
5. Sample from the posterior distribution using MCMC methods
6. Analyze the posterior samples to answer research questions

Sources: [ExamplesFromChapters/Chapter1/SMS_behaviour.py:1-29](), [ExamplesFromChapters/Chapter2/ABtesting.py:1-40](), [ExamplesFromChapters/Chapter3/ClusteringWithGaussians.py:1-42]()

## Summary Table of Example Applications

| Example | Problem Type | Implementation | Key Features |
|---------|--------------|----------------|--------------|
| SMS Message Analysis | Change Point Detection | PyMC | Detects behavior change in time series data |
| GitHub User Estimation | Parameter Estimation | PyMC | Uses maximum observed value to estimate population size |
| Cheating Detection | Parameter Estimation | PyMC | Estimates hidden variables from aggregated data |
| A/B Testing | Hypothesis Testing | PyMC | Compares conversion rates between variants |
| O-Ring Failure Analysis | Risk Assessment | PyMC | Models failure probability as a function of temperature |
| Gaussian Mixture Modeling | Clustering | PyMC | Performs unsupervised learning to identify clusters |

## Adapting These Examples

These examples serve as templates that can be adapted to similar problems in various domains. When adapting an example to your specific problem:

1. **Identify the closest matching example** from the repository
2. **Modify the data input** to match your dataset structure
3. **Adjust the model parameters** to fit your domain knowledge
4. **Update the priors** based on what you know about your problem
5. **Customize the visualizations** to answer your specific questions

The flexibility of Bayesian methods and probabilistic programming allows these examples to be extended to a wide range of applications beyond those explicitly demonstrated in the repository.

Sources: All example files