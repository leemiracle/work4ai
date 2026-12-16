<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tuning_playbook · page 4 Result Analysis and Visualization · fetched 2026-11-24 -->

# Result Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/basic_isolation_plot.png](assets/basic_isolation_plot.png)
- [assets/validation_error_vs_num_trials.png](assets/validation_error_vs_num_trials.png)

</details>



This page covers effective techniques for analyzing experimental results and creating visualizations to gain insights from deep learning tuning experiments. It provides guidance on how to evaluate experimental outcomes, detect issues with hyperparameter search spaces, and extract meaningful patterns from training data. For specific implementation details of visualization tools, see [Training Pipeline Optimization](#7).

## Types of Visualizations for Result Analysis

Result analysis in deep learning tuning relies heavily on appropriate visualizations to uncover patterns, identify issues, and make informed decisions. The following diagram shows the main types of visualizations used in the tuning playbook:

```mermaid
flowchart TD
    V["Visualization Types"] --> HP["Basic Hyperparameter\nAxis Plots"]
    V --> IP["Isolation Plots"]
    V --> TC["Training Curves"]
    V --> SS["Search Space\nVisualization"]
    
    HP --> HPU["Usage"]
    HPU --> HPUE["Evaluate hyperparameter\neffects individually"]
    HPU --> HPUB["Identify search space\nboundary issues"]
    
    IP --> IPU["Usage"]
    IPU --> IPUC["Compare scientific HP\nvalues fairly"]
    IPU --> IPUL["Isolate effect of single\nhyperparameter"]
    
    TC --> TCU["Usage"]
    TCU --> TCUO["Detect overfitting"]
    TCU --> TCUI["Identify training\ninstability"]
    TCU --> TCUC["Check convergence"]
    
    SS --> SSG["Good Search Space"]
    SS --> SSB["Bad Search Space"]
    
    subgraph legend["Legend"]
        L1["Visualization Type"]
        L2["Analysis Purpose"]
    end
```

Sources: [README.md:996-1055]()

## Basic Hyperparameter Axis Plots

Basic hyperparameter axis plots display the validation objective value (e.g., accuracy or error rate) versus a single hyperparameter. Each point on the plot represents a completed trial with a specific hyperparameter configuration.

### Identifying Bad Search Space Boundaries

When analyzing hyperparameter search results, it's crucial to determine if the search space boundaries were defined appropriately. The following diagram illustrates how to interpret hyperparameter axis plots to identify potential issues with search space boundaries:

```mermaid
flowchart LR
    subgraph BSS["Bad Search Space"]
        direction TB
        B1["Validation\nError"] --> B2["Best points\ncluster at boundary"]
        B3["Learning Rate"] --- B1
    end
    
    subgraph GSS["Good Search Space"]
        direction TB
        G1["Validation\nError"] --> G2["Best points\nin interior of space"]
        G3["Learning Rate"] --- G1
    end
    
    BSS --> D1["Decision"]
    GSS --> D1
    D1 --> D2["Expand search\nspace boundaries"] 
    D1 --> D3["Keep current\nsearch space"]
    
    B2 --> D2
    G2 --> D3
    
    style B2 fill:#f9f9f9
    style G2 fill:#f9f9f9
```

Key indicators of bad search space boundaries:
- Best performing configurations cluster at the edge of the search space
- Performance trend continues to improve toward the boundary
- Many infeasible trials in one region but best performers are near that region's edge

Sources: [README.md:844-881]()

## Isolation Plots

Isolation plots are specialized hyperparameter axis plots that enable fair comparisons between different values of scientific hyperparameters by "optimizing away" the nuisance hyperparameters.

```mermaid
flowchart TD
    subgraph IP["Isolation Plot Construction"]
        IP1["Run multiple trials varying\nscientific and nuisance HPs"]
        IP2["Group trials by scientific\nHP value"]
        IP3["For each group, select trial\nwith best validation metric"]
        IP4["Plot scientific HP value vs.\nbest validation metric"]
        
        IP1 --> IP2 --> IP3 --> IP4
    end
    
    subgraph IPI["Interpretation"]
        IPI1["Minimum/maximum indicates\noptimal value of scientific HP"]
        IPI2["Flat regions indicate\ninsensitivity to HP value"]
        IPI3["Steep slopes indicate\nhigh sensitivity to HP value"]
    end
    
    IP --> IPI
```

Sources: [README.md:996-1035]()

## Training Curves Analysis

Training curves plot training and validation metrics against training steps, providing crucial insights into model behavior during training. These visualizations help identify common issues such as overfitting, instability, and convergence problems.

```mermaid
graph TD
    TC["Training Curves\nAnalysis"] --> OD["Overfitting Detection"]
    TC --> SD["Stability Diagnosis"]
    TC --> CD["Convergence Determination"]
    TC --> RD["Resource Decision Making"]
    
    OD --> OD1["Validation error\nstarts increasing"]
    OD --> OD2["Growing gap between\ntraining and validation error"]
    
    SD --> SD1["High step-to-step\nvariance in metrics"]
    SD --> SD2["Training loss increases\nduring training"]
    
    CD --> CD1["Performance has\nplateaued"]
    CD --> CD2["Still improving at\nend of training"]
    
    RD --> RD1["Compute-bound: increase\ntraining steps"]
    RD --> RD2["Not compute-bound:\ndecrease training steps"]
    
    subgraph TA["Training Actions"]
        A1["Add regularization"]
        A2["Adjust learning rate"]
        A3["Increase batch size"]
        A4["Modify training duration"]
    end
    
    OD1 --> A1
    SD1 --> A2
    SD1 --> A3
    CD1 --> A4
    CD2 --> A4
```

### What to Look for in Training Curves

| Pattern | Diagnosis | Potential Solution |
|---------|-----------|-------------------|
| Validation error increases mid-training | Problematic overfitting | Add regularization (dropout, weight decay, label smoothing) |
| High step-to-step variance late in training | Instability due to batch variance or high learning rate | Increase batch size, use learning rate decay, or apply Polyak averaging |
| Curves still improving at end of training | Compute-bound regime, insufficient training | Increase training steps or adjust learning rate schedule |
| Performance plateaued long before final step | Not compute-bound, excessive training | Decrease number of training steps |
| Training loss increases during training | Likely bug in training pipeline | Debug implementation |

Sources: [README.md:901-994]()

## Sampling Adequacy Assessment

Determining whether you've sampled enough points from your hyperparameter search space is challenging. The following visualization demonstrates how to evaluate if your search was sufficiently thorough:

```mermaid
flowchart TD
    subgraph SA["Sampling Adequacy Assessment"]
        SA1["Plot validation error vs.\nnumber of trials"]
        SA2["Check if best validation\nerror has plateaued"]
        SA3["Evaluate density of points\nin promising regions"]
        
        SA1 --> SA2 --> SA3
    end
    
    subgraph SAI["Indicators of Insufficient Sampling"]
        SAI1["Best error continues to\nimprove with more trials"]
        SAI2["Few points in region of\nbest performance"]
        SAI3["Large gaps between\nsampled points"]
    end
    
    SA --> SAI
    
    subgraph SAA["Actions"]
        SAA1["Run more trials"]
        SAA2["Narrow search space around\npromising regions"]
        SAA3["Use more sophisticated\nsearch algorithm"]
    end
    
    SAI --> SAA
```

Sources: [README.md:882-899]()

## Decision Making Process for Result Analysis

The following diagram illustrates the systematic approach to analyzing experimental results from hyperparameter tuning:

```mermaid
flowchart TD
    start["Begin Result Analysis"] --> q1{"Is search space\nlarge enough?"}
    q1 -- No --> a1["Expand search\nspace boundaries"]
    q1 -- Yes --> q2{"Enough samples from\nsearch space?"}
    
    q2 -- No --> a2["Run more trials"]
    q2 -- Yes --> q3{"Many infeasible\ntrials?"}
    
    q3 -- Yes --> a3["Adjust search space\nto avoid infeasible\nregions"]
    q3 -- No --> q4{"Optimization\nissues present?"}
    
    q4 -- Yes --> a4["Debug and mitigate\noptimization failures"]
    q4 -- No --> q5{"Training curve\nissues?"}
    
    q5 -- Yes --> a5["Address specific\ntraining issues"]
    q5 -- No --> goal["Evaluate evidence for\noriginal experiment goal"]
    
    a1 --> rerun["Refine and rerun\nexperiments"]
    a2 --> rerun
    a3 --> rerun
    a4 --> rerun
    a5 --> rerun
    
    rerun --> start
    
    goal --> adopt{"Evidence strong\nenough to adopt\nchange?"}
    adopt -- Yes --> launch["Launch new\nconfiguration"]
    adopt -- No --> next["Plan next round\nof experiments"]
```

Sources: [README.md:801-817]()

## Automating Visualization Generation

Automating the generation of visualizations is crucial for efficient analysis. The more effort required to generate plots, the less likely they will be used to their full potential.

```mermaid
flowchart LR
    start["Experiment\nCompletion"] --> auto["Automated\nVisualization Pipeline"]
    
    subgraph auto
        a1["Generate basic HP\naxis plots"]
        a2["Generate training\ncurves"]
        a3["Create isolation\nplots"]
        a4["Produce search space\nvisualizations"]
        
        a1 --> a2 --> a3 --> a4
    end
    
    auto --> dashboard["Analysis Dashboard"]
    
    dashboard --> insights["Extract Insights"]
    insights --> decision["Make Tuning Decisions"]
```

### Minimum Required Automated Visualizations

1. Basic hyperparameter axis plots for all hyperparameters that vary in an experiment
2. Training curves for all trials
3. Easy access to training curves for the best trials of each study
4. Isolation plots for scientific hyperparameters

Sources: [README.md:1037-1055]()

## Handling Variation in Results

When determining whether to adopt a new configuration based on experimental results, it's important to consider various sources of variation:

```mermaid
flowchart TD
    sources["Sources of Variation"] --> tv["Training Procedure\nVariance"]
    sources --> sv["Hyperparameter\nSearch Variance"]
    sources --> dv["Data Collection and\nSampling Variance"]
    
    tv --> tve["Random initialization,\ndata shuffling,\ndropout masks"]
    sv --> sve["Different search seeds\nleading to different\nhyperparameter values"]
    dv --> dve["Random splits into\ntraining/validation/test"]
    
    subgraph approach["Approach to Handling Variation"]
        a1["Run best trial N times\nto characterize run-to-run\nvariance"]
        a2["Compare improvements\nagainst baseline considering\nvariance"]
        a3["Adopt changes only if\nimprovement outweighs\nadded complexity"]
    end
    
    tv --> approach
    sv --> approach
    dv --> approach
```

Sources: [README.md:1058-1110]()

## Best Practices for Result Analysis and Visualization

1. **Systematic Analysis**: Follow a checklist of questions for each set of experiments to avoid drawing incorrect conclusions.

2. **Visualization First**: Examine visualizations before drawing conclusions, as reducing each trial to a single number can hide important details.

3. **Automate Routine Plots**: Set up infrastructure to automatically produce common visualizations to reduce the effort required for analysis.

4. **Consider Multiple Sources of Variation**: Account for training procedure variance, hyperparameter search variance, and data sampling variance when evaluating results.

5. **Gradual Adoption**: Adopt changes that produce real improvements, but be cautious about adding complexity without strong evidence of benefit.

6. **Documentation**: Document insights gained from visualizations to inform future experiments and build institutional knowledge.

Sources: [README.md:801-1110]()

## Integration with Overall Tuning Strategy

Result analysis and visualization are integral components of the incremental tuning strategy. The following diagram illustrates how this system fits into the overall tuning workflow:

```mermaid
flowchart TD
    its["Incremental Tuning Strategy"] --> goal["Set Goal for\nNext Round"]
    goal --> design["Design Experiments"]
    design --> run["Run Experiments"]
    run --> analysis["Analyze Results"]
    analysis --> adopt{"Adopt Change?"}
    
    adopt -- Yes --> update["Update Configuration"]
    update --> goal
    adopt -- No --> goal
    
    subgraph rav["Result Analysis and Visualization"]
        a1["Check search space\nboundaries"]
        a2["Examine training curves"]
        a3["Create isolation plots"]
        a4["Assess sampling adequacy"]
        a5["Evaluate significance\nof improvements"]
    end
    
    analysis --- rav
```

Sources: [README.md:426-483]()

The result analysis and visualization system provides the evidence base for making informed decisions throughout the tuning process. By systematically analyzing experimental results through appropriate visualizations, you can efficiently identify issues, extract insights, and make progress toward optimizing your deep learning models.

---

