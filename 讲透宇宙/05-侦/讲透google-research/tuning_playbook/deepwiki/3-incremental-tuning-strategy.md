<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tuning_playbook · page 3 Incremental Tuning Strategy · fetched 2026-11-24 -->

# Incremental Tuning Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the core scientific approach to improving model performance through an incremental tuning strategy. Rather than attempting to search the entire hyperparameter space at once, this approach focuses on making methodical, evidence-based improvements while building up insight into the problem. The incremental tuning strategy balances exploration of the search space with exploitation of known good configurations, creating a systematic process for continual model improvement.

For information about the initial configuration that should be established before applying this strategy, see [Initial Configuration](#2). For detailed guidance on analyzing results and visualization techniques, see [Result Analysis and Visualization](#4).

Sources: [README.md:425-484]()

## Overview of the Incremental Tuning Strategy

```mermaid
flowchart TD
    start([Start with Initial Configuration]) --> goal["Define Goal for Next Round"]
    
    subgraph tuning_cycle["Incremental Tuning Cycle"]
        goal --> design["Design Experiments"]
        design --> identify["Identify Scientific, Nuisance & Fixed Hyperparameters"]
        identify --> run["Run Experiments"]
        run --> analyze["Analyze Results"]
        analyze --> evidence{"Sufficient\nEvidence?"}
        evidence -- No --> refine["Refine Experiments"]
        refine --> run
        evidence -- Yes --> adopt{"Should\nAdopt Change?"}
        adopt -- Yes --> update["Update Configuration"]
        update --> goal
        adopt -- No --> goal
    end
    
    goal -. "After sufficient exploration" .-> bayesian["Apply Bayesian Optimization for Final Tuning"]
    bayesian --> deploy([Deploy Final Model])
```

*Diagram 1: The Incremental Tuning Process*

The incremental tuning strategy starts with a simple configuration and progressively makes improvements through carefully controlled experimentation. The key principles include:

1. Maximizing model performance through a systematic, step-by-step approach
2. Building up insight into the problem space through targeted experiments
3. Making changes based on strong evidence to avoid unnecessary complexity
4. Using automated search algorithms within each round of tuning
5. Continuously updating "best" configurations as discoveries are made

At a high level, the process involves repeating four steps:

1. Identify an appropriately-scoped goal for the next round of experiments
2. Design and run experiments to make progress toward this goal
3. Learn what we can from the results
4. Consider whether to launch the new best configuration

This iterative approach allows for continuous improvement while maintaining a deep understanding of how each change affects model performance.

Sources: [README.md:440-484]()

## Exploration vs. Exploitation

Though our ultimate goal is to maximize validation performance, most of the tuning process focuses on gaining insight into the problem rather than greedily optimizing metrics. This exploration-focused approach pays dividends by helping us:

- Avoid launching unnecessary changes that happened to be present in well-performing runs through historical accident
- Identify which hyperparameters the validation error is most sensitive to
- Discover which hyperparameters interact and need to be tuned together
- Suggest potential new features to try or features that can be removed
- Recognize when improvements from hyperparameter tuning have saturated
- Narrow our search spaces around optimal values to improve tuning efficiency

Only after thoroughly exploring the hyperparameter landscape do we shift to a more exploitative approach focused purely on validation error.

```mermaid
graph TD
    subgraph exploration["Exploration Phase (Primary Focus)"]
        E1["Understand Parameter Sensitivity"]
        E2["Identify Parameter Interactions"]
        E3["Discover Feature Opportunities"]
        E4["Define Search Space Boundaries"]
        E5["Test Architecture Choices"]
    end
    
    subgraph exploitation["Exploitation Phase (Final Phase)"]
        X1["Maximize Validation Performance"]
        X2["Use Bayesian Optimization"]
        X3["Fine-tune Best Configuration"]
    end
    
    exploration --> exploitation
    
    style exploration fill:#f9f9f9,stroke:#666
    style exploitation fill:#f9f9f9,stroke:#666
```

*Diagram 2: Balance between Exploration and Exploitation*

Sources: [README.md:485-516]()

## The Tuning Cycle

### Setting Experimental Goals

Each round of experiments should have a clear, focused goal that is sufficiently narrow in scope. Attempting to add multiple features or answer multiple questions simultaneously makes it difficult to disentangle their separate effects on results.

Example experimental goals include:

- Try a potential improvement to the pipeline (e.g., a new regularizer or preprocessing technique)
- Understand the impact of a particular model hyperparameter (e.g., activation function)
- Compare different optimizer configurations
- Greedily minimize validation error

Keeping goals focused allows for clear attribution of performance changes and builds a systematic understanding of the model's behavior.

Sources: [README.md:517-533]()

### Designing Experiments

#### Hyperparameter Classification

```mermaid
classDiagram
    class Hyperparameter {
        +Name
        +Range
        +Type determined by experimental goal
    }
    
    Hyperparameter <|-- ScientificHP
    Hyperparameter <|-- NuisanceHP
    Hyperparameter <|-- FixedHP
    
    class ScientificHP {
        +Under investigation
        +Primary focus of experiment
        +Examples: model architecture, activation function
    }
    
    class NuisanceHP {
        +Must be optimized for fair comparison
        +Typically interact with scientific HPs
        +Examples: learning rate, weight decay
    }
    
    class FixedHP {
        +Held constant
        +Creates caveats for conclusions
        +Examples: batch size, preprocessing
    }
    
    class ConditionalHP {
        +Only exists for certain values of other HPs
        +Examples: dropout rate when using dropout
    }
    
    Hyperparameter <-- ConditionalHP
```

*Diagram 3: Hyperparameter Classification System*

For a given experimental goal, all hyperparameters will be classified into one of three categories:

1. **Scientific hyperparameters**: Parameters whose effect on model performance we're trying to measure
2. **Nuisance hyperparameters**: Parameters that need to be optimized to fairly compare different values of the scientific hyperparameters
3. **Fixed hyperparameters**: Parameters whose values are held constant during experiments

This classification is not inherent to any parameter but depends on the experimental goal. For example, the activation function could be:
- A scientific hyperparameter when comparing ReLU vs. tanh
- A nuisance hyperparameter when comparing model depths while allowing different activations
- A fixed hyperparameter when testing batch normalization in a ReLU network

**Rules of thumb for classification:**

- **Optimizer hyperparameters** (learning rate, momentum, etc.) are typically nuisance hyperparameters as they strongly interact with other changes
- **Choice of optimizer** is typically a scientific or fixed hyperparameter
- **Regularization hyperparameters** are typically nuisance hyperparameters, but whether to include regularization at all is usually a scientific or fixed hyperparameter
- **Architectural hyperparameters** are often scientific or fixed hyperparameters since they affect training speed, memory usage, and inference costs

**Conditional hyperparameters** exist only for certain values of other hyperparameters. For example, when comparing optimizers, Adam introduces `beta1`, `beta2`, and `epsilon` parameters that don't exist when using SGD.

Sources: [README.md:542-687]()

#### Creating Experimental Studies

```mermaid
flowchart TD
    start([Design Experiment]) --> goal["Define Scientific Hyperparameters"]
    goal --> nuisance["Identify Nuisance Hyperparameters"]
    nuisance --> fixed["Convert Some Nuisance to Fixed Hyperparameters\n(Resource Constraints)"]
    fixed --> decision{"Single or Multiple\nScientific HP Values?"}
    
    decision -- "Few values" --> separate["Create Separate Study for Each\nScientific HP Configuration"]
    decision -- "Many values" --> combined["Create Single Study with\nAll HP Types in Search Space"]
    
    separate --> search1["Define Search Space for\nNuisance HPs in Each Study"]
    combined --> search2["Define Unified Search Space\nwith Scientific + Nuisance HPs"]
    
    search1 --> algo1["Choose Search Algorithm\n(Typically Quasi-Random Search)"]
    search2 --> algo2["Choose Search Algorithm\n(Typically Quasi-Random Search)"]
    
    algo1 --> run1["Run Studies"]
    algo2 --> run2["Run Study"]
    
    run1 --> compare["Compare Best Trial from Each Study"]
    run2 --> group["Group Results by Scientific HP Values"]
    group --> compare
```

*Diagram 4: Process of Creating Experimental Studies*

Once we've identified the scientific and nuisance hyperparameters, we design "studies" to make progress toward the experimental goal. A study specifies a set of hyperparameter configurations ("trials") to be evaluated.

**Creating studies involves:**

1. Deciding which hyperparameters will vary across trials
2. Defining the search space (range of values) for those hyperparameters
3. Determining the number of trials to run
4. Selecting a search algorithm to sample from the search space

The purpose of these studies is to run the pipeline with different values of the scientific hyperparameters while "optimizing away" the nuisance hyperparameters to ensure fair comparisons.

**Study design approaches:**

- **Separate studies**: Create a different study for each configuration of scientific hyperparameters, where each study optimizes over the nuisance hyperparameters
- **Combined study**: For many scientific hyperparameter values, include both scientific and nuisance hyperparameters in the same search space but ensure uniform sampling of scientific hyperparameters

During the exploration phase, quasi-random search is preferred over more sophisticated optimization algorithms because it:
- Allows changing tuning objectives in post-hoc analysis
- Provides consistent and reproducible behavior
- Makes it easier to identify issues with search space boundaries
- Handles parallel trials without statistical bias

Sources: [README.md:690-752](), [README.md:1664-1762]()

#### Balancing Information and Resources

When designing a study, we need to balance three competing factors:

1. **Comparing enough scientific hyperparameter values**: Broadens the scope of insights
2. **Using an adequate nuisance hyperparameter search space**: Ensures a "good" value exists in the space
3. **Sampling the nuisance search space densely enough**: Increases chances of finding good configurations

Improvements in any of these dimensions require either increasing the total number of trials (and therefore resource costs) or sacrificing quality in one of the other dimensions. The right balance depends on the specific problem and computational constraints.

After running a study, we evaluate whether the nuisance hyperparameters were tuned well enough to make fair comparisons between scientific hyperparameter values.

Sources: [README.md:754-797]()

### Analyzing Results

```mermaid
flowchart TD
    start([Analyze Study Results]) --> check1["Check Search Space Boundaries"]
    check1 --> q1{"Optimal Point Near\nBoundary?"}
    q1 -- Yes --> expand["Expand Search Space\nand Re-run"]
    q1 -- No --> check2["Check Search Space Sampling"]
    
    check2 --> q2{"Enough Points in\nGood Regions?"}
    q2 -- No --> more["Run More Trials"]
    q2 -- Yes --> check3["Examine Training Curves"]
    
    check3 --> q3{"Issues Detected?"}
    q3 -- Yes --> fix["Address Issues\n(e.g., Regularization)"]
    q3 -- No --> isolation["Create Isolation Plots\nfor Scientific HPs"]
    
    isolation --> evaluate["Evaluate Results for\nOriginal Experiment Goal"]
    fix --> rerun["Re-run with Fixes"]
    rerun --> start
    
    expand --> start
    more --> start
```

*Diagram 5: Result Analysis Process*

Before evaluating experiments against their original goal, we should check for issues that might lead to incorrect conclusions:

#### Search Space Evaluation

We use **basic hyperparameter axis plots** to check if the search space boundaries are appropriate. If the best point is near the boundary in any dimension, the search space should be expanded in that direction.

```mermaid
graph LR
    subgraph bd ["Bad Search Space Boundaries"]
        bad["X: Learning Rate\nY: Validation Error\n• Best points at boundary\n• Need to expand range"]
    end
    
    subgraph gd ["Good Search Space Boundaries"]
        good["X: Learning Rate\nY: Validation Error\n• Best points away from boundaries\n• Search space well-defined"]
    end
```

*Diagram 6: Comparing Good and Bad Search Space Boundaries*

We also need to ensure enough points have been sampled in "good" regions of the search space. However, determining adequate sampling is difficult and often involves qualitative judgment based on visualizing the hyperparameter space.

Sources: [README.md:844-899]()

#### Examining Training Curves

We always examine the training curves (training and validation error vs. training steps) of at least the best few trials to check for:

1. **Problematic overfitting**: Validation error starts increasing during training
2. **High step-to-step variance**: Variation in later training that could affect comparisons
3. **Continued improvement**: Trials still improving at the end of training
4. **Early saturation**: Performance plateauing long before the final step

If issues are found, especially in the best trials for different scientific hyperparameter values, we should address them before making comparisons. For example, if problematic overfitting is detected, we might add regularization techniques before proceeding.

```mermaid
graph TD
    subgraph training_curves["Common Training Curve Patterns"]
        tc1["Healthy Convergence\n• Validation error decreases\n• Plateaus appropriately\n• Low variance"]
        
        tc2["Problematic Overfitting\n• Validation error increases\n• Training error keeps decreasing\n• Add regularization"]
        
        tc3["Compute Bound\n• Still improving at end\n• Increase training steps"]
        
        tc4["Early Saturation\n• Plateaus early\n• Can reduce training steps"]
    end
```

*Diagram 7: Training Curve Analysis Patterns*

Sources: [README.md:901-996]()

#### Using Isolation Plots

An **isolation plot** is a special type of hyperparameter axis plot where each point represents the performance of the **best** trial across nuisance hyperparameters for a given value of a scientific hyperparameter.

```mermaid
graph LR
    subgraph ip ["Isolation Plot Example"]
        plot["X: Weight Decay Value (Scientific HP)\nY: Validation Error\n• Each point is best performance\n  after optimizing learning rate\n• Shows clear optimal value"]
    end
```

*Diagram 8: Isolation Plot for Comparing Scientific Hyperparameters*

This visualization makes it easier to perform fair comparisons between different values of the scientific hyperparameter by "optimizing away" the nuisance hyperparameters. For example, an isolation plot can reveal the optimal weight decay value after accounting for different learning rates.

Sources: [README.md:997-1037]()

### Adopting Changes

When deciding whether to adopt a change to our model or training procedure, we need to consider different sources of variation:

1. **Training procedure variance**: Variation between runs with the same hyperparameters but different random seeds
2. **Hyperparameter search variance**: Variation caused by the hyperparameter selection procedure
3. **Data collection variance**: Variation from data splitting or generation

Before adopting a change, we should consider running the best configuration multiple times to characterize the run-to-run variance. If a new configuration consistently performs better than the baseline (accounting for variance), we should adopt it as the new baseline—but only if the improvement outweighs any added complexity.

Sources: [README.md:1057-1110]()

## After Exploration Concludes

```mermaid
flowchart LR
    start([Complete Exploration Phase]) --> refined["Refined Search Space\naround Best Configurations"]
    refined --> identify["Identify Essential\nHyperparameters to Tune"]
    identify --> bayesian["Apply Bayesian Optimization\nwith Large Tuning Budget"]
    bayesian --> final["Select Final Configuration"]
    final --> test["Evaluate on Test Set"]
    test --> deploy([Deploy Model])
```

*Diagram 9: Final Tuning Phase After Exploration*

Eventually, our priorities shift from learning about the tuning problem to producing a single best configuration. At this point:

1. We should have a refined search space that contains the local region around the best observed trial
2. Our exploration work should have revealed the essential hyperparameters to tune
3. We should use Bayesian optimization tools (rather than quasi-random search) to find the best configuration with a large tuning budget
4. We may consider checking performance on the test set

For complex search spaces with divergent points (configurations that produce NaN or extremely poor loss values), it's important to use optimization tools that properly handle such cases.

Sources: [README.md:1111-1148]()

## Practical Implementation Considerations

When implementing the incremental tuning strategy in practice, consider the following recommendations:

1. **Automate visualization**: Set up infrastructure to automatically generate basic hyperparameter axis plots, training curves, and isolation plots
2. **Track experiments**: Keep detailed records of each study, including configurations, results, and insights gained
3. **Focus on replicability**: Test promising configurations multiple times to account for training procedure variance
4. **Balance complexity**: Only adopt changes that provide improvements that outweigh their added complexity
5. **Use appropriate tools**: During exploration, favor quasi-random search; for final tuning, use Bayesian optimization

These practical considerations help ensure that the incremental tuning strategy can be effectively implemented without becoming overly burdensome.

Sources: [README.md:1037-1055](), [README.md:1111-1140]()

---

