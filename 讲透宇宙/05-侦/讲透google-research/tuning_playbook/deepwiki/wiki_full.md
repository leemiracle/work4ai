# Page: Deep Learning Tuning Playbook

# Deep Learning Tuning Playbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.bib](CITATION.bib)
- [README.md](README.md)

</details>



## Purpose and Scope

The Deep Learning Tuning Playbook is a comprehensive guide for engineers and researchers interested in maximizing the performance of deep learning models. It focuses primarily on the process of hyperparameter tuning while also touching on related aspects of deep learning training, such as pipeline implementation and optimization.

This document is designed for practitioners with basic knowledge of machine learning and deep learning concepts. It provides systematic methodologies, practical guidelines, and scientific approaches to improve model performance through careful experimentation and tuning.

The playbook covers supervised learning problems or similar problem structures (e.g., self-supervised learning). Some recommendations may also apply to other types of machine learning problems, but the primary focus is on deep neural network training and tuning.

For detailed guidance on specific components like initial configuration, see [Initial Configuration](#2), incremental tuning approaches, see [Incremental Tuning Strategy](#3), or training duration decisions, see [Training Duration Decisions](#5).

Sources: [README.md:45-57]()

## Why a Tuning Playbook?

Deep learning practitioners face a significant challenge: the actual recipes used to achieve good results are rarely documented comprehensively. Papers often gloss over the process that led to their results, and engineers working on commercial problems rarely have time to generalize their approaches.

This playbook addresses the gap between theory and practice by documenting effective techniques, workflows, and best practices for tuning deep learning models. It represents the collective experience of researchers and engineers who have applied deep learning across various domains for many years.

The recommendations in this document are not absolute truths but reflect the authors' current understanding and experience. The playbook is intended to be a living document that evolves as the field advances and new insights emerge.

Sources: [README.md:59-111]()

## High-Level System Overview

```mermaid
graph TD
    A["Deep Learning Tuning Playbook"] --> B["Initial Configuration"]
    A --> C["Incremental Tuning Strategy"]
    A --> D["Training Duration Decisions"]
    A --> E["Training Pipeline Optimization"]
    A --> F["Visualization & Analysis"]
    
    B --> B1["Model Architecture Selection"]
    B --> B2["Optimizer Selection"]
    B --> B3["Batch Size Configuration"]
    
    C --> C1["Goal Definition"]
    C --> C2["Experiment Design"]
    C --> C3["Result Analysis"]
    C --> C4["Configuration Adoption"]
    
    D --> D1["Compute-Bound Approach"]
    D --> D2["Non-Compute-Bound Approach"]
    
    E --> E1["Input Pipeline Optimization"]
    E --> E2["Evaluation Strategy"]
    E --> E3["Checkpoint Management"]
    E --> E4["Batch Normalization Implementation"]
    
    F --> F1["Training Curves"]
    F --> F2["Isolation Plots"]
    F --> F3["Validation Error Analysis"]
    F --> F4["Search Space Visualization"]
```

Sources: [README.md:12-43]()

## Incremental Tuning Strategy Process

The core methodology of the playbook is an incremental, scientific approach to tuning deep learning models. Rather than attempting to optimize all aspects simultaneously, the playbook advocates for methodical experimentation with clearly defined goals.

```mermaid
flowchart TD
    start([Start Tuning]) --> initial["Set Initial Configuration"]
    initial --> cycle["Begin Tuning Cycle"]
    
    subgraph tuning_cycle["Incremental Tuning Cycle"]
        goal["Define Goal for Next Round"] --> design["Design Experiments"]
        design --> params["Identify Scientific, Nuisance & Fixed HPs"]
        params --> run["Run Experiments"]
        run --> analyze["Analyze Results"]
        analyze --> issues{"Issues Found?"}
        issues -- Yes --> refine["Refine Experiments"]
        refine --> run
        issues -- No --> adopt{"Adopt Change?"}
        adopt -- Yes --> update["Update Configuration"]
        update --> goal
        adopt -- No --> goal
    end
    
    cycle --> final["Use Bayesian Optimization for Final Tuning"]
    final --> deploy([Deploy Model])
```

This iterative approach involves repeating the following four steps:

1. Identify an appropriately-scoped goal for the next round of experiments
2. Design and run a set of experiments that makes progress towards this goal
3. Learn what we can from the results
4. Consider whether to launch the new best configuration

Sources: [README.md:426-483](), [README.md:484-486]()

## Hyperparameter Classification System

A key concept in the playbook is the classification of hyperparameters into different categories based on their role in the experimental process:

```mermaid
graph TD
    A["Hyperparameters"] --> B["Scientific HPs"]
    A --> C["Nuisance HPs"]
    A --> D["Fixed HPs"]
    
    B -->|"Parameters under investigation"| B1["Learning Rate"]
    B -->|"Parameters under investigation"| B2["Model Architecture"]
    B -->|"Parameters under investigation"| B3["Regularization Method"]
    
    C -->|"Must be optimized for fair comparison"| C1["Learning Rate Schedule"]
    C -->|"Must be optimized for fair comparison"| C2["Weight Decay"]
    C -->|"Must be optimized for fair comparison"| C3["Optimizer Parameters"]
    
    D -->|"Held constant during experiments"| D1["Batch Size"]
    D -->|"Held constant during experiments"| D2["Number of Layers"]
    D -->|"Held constant during experiments"| D3["Input Processing"]
    
    E["Conditional HPs"] --- B
    E --- C
    E --- D
    E -->|"Only exist for certain values of other HPs"| E1["Dropout Rate when using Dropout"]
    E -->|"Only exist for certain values of other HPs"| E2["ε when using Adam"]
```

- **Scientific Hyperparameters**: Parameters whose effect on model performance we're trying to measure
- **Nuisance Hyperparameters**: Parameters that need to be optimized over for fair comparison of scientific hyperparameters
- **Fixed Hyperparameters**: Parameters whose values remain constant during experiments
- **Conditional Hyperparameters**: Parameters that only exist for certain values of other hyperparameters

Sources: [README.md:542-686]()

## Training Duration Decision System

The playbook distinguishes between two types of training scenarios that require different approaches:

```mermaid
flowchart LR
    start["Determine Training Duration"] --> bound{"Is Training Compute-Bound?"}
    
    bound -->|Yes| compBound["Compute-Bound Strategy"]
    bound -->|No| notBound["Not Compute-Bound Strategy"]
    
    compBound --> rounds["Multiple Tuning Rounds"]
    rounds --> shortRun["Round 1: Short Runs to Find Good HPs"]
    shortRun --> longRun["Round 2: Long Runs with Best HPs"]
    longRun --> adjust["Adjust Learning Rate Schedule Between Rounds"]
    
    notBound --> perfect["Find Steps to Perfectly Fit Training Set"]
    perfect --> constant["Run Constant Learning Rate Sweep"]
    constant --> find["Identify Fastest Trial to Reach Perfect Training"]
    find --> set["Set as max_train_steps"]
    
    subgraph evaluation["Evaluation System"]
        eval1["Periodic Evaluations"]
        eval2["Retrospective Checkpoint Selection"]
        eval3["Online vs. Offline Evaluation"]
    end
    
    set --> evaluation
    adjust --> evaluation
```

- **Compute-Bound**: Training is limited by how long we're willing to wait, not by data availability
- **Not Compute-Bound**: Training can continue as long as needed but may reach diminishing returns

Sources: [README.md:1149-1185](), [README.md:1186-1227](), [README.md:1256-1366]()

## Key Recommendations

### Initial Configuration

When starting a new project:

1. **Model Architecture**: Choose a well-established, commonly used architecture first
2. **Optimizer**: Start with the most popular optimizer for the problem type (e.g., SGD with momentum, Adam)
3. **Batch Size**: Select based on hardware constraints and training throughput, not as a tunable hyperparameter for validation performance

Sources: [README.md:113-387]()

### Exploration vs. Exploitation

Most tuning time should be spent on gaining insight into the problem (exploration) rather than greedily optimizing validation error (exploitation). Understanding the problem structure is critical for maximum final performance and helps:

- Avoid launching unnecessary changes
- Identify sensitive hyperparameters and interactions
- Suggest potential new features to try
- Recognize when improvements have saturated

Sources: [README.md:485-516]()

### Experiment Design

For effective experiment design:

1. Each round of experiments should have a clear, narrow goal
2. Identify which hyperparameters are scientific, nuisance, and fixed for the experiment
3. Create studies that optimize over nuisance hyperparameters while testing different values of scientific hyperparameters
4. Balance between search space coverage, sampling density, and resource constraints

Sources: [README.md:517-798]()

### Result Analysis

When analyzing experimental results:

1. Check if search space boundaries are appropriate
2. Ensure enough points were sampled from the search space
3. Examine training curves for issues like overfitting, instability, or convergence problems
4. Use isolation plots to detect whether changes are useful

Sources: [README.md:799-1055]()

## Visualization and Analysis System

```mermaid
graph TD
    A["Data Collection"] --> B["Experiment Tracking"]
    B --> C["Results Analysis"]
    
    C --> D["Visualization Types"]
    D --> D1["Training Curves"]
    D --> D2["Isolation Plots"]
    D --> D3["Search Space Visualization"]
    D --> D4["Validation Error Analysis"]
    
    D1 --> E1["Detect Overfitting"]
    D1 --> E2["Identify Instability"]
    D1 --> E3["Check Convergence"]
    
    D2 --> F1["Compare Scientific HP Performance"]
    D2 --> F2["Evaluate Isolation Properties"]
    
    D3 --> G1["Good Search Space"]
    D3 --> G2["Bad Search Space"]
    
    D4 --> H1["Trials vs Error"]
    D4 --> H2["Hyperparameter Effect"]
    
    C --> I["Decision Support"]
    I --> I1["Configuration Adoption"]
    I --> I2["Training Duration"]
    I --> I3["Model Architecture Refinement"]
```

Visualization plays a critical role in the tuning process. The playbook recommends automatically generating:

1. Basic hyperparameter axis plots for all varied hyperparameters
2. Training curves for all trials
3. Isolation plots to compare scientific hyperparameter values

These visualizations help diagnose issues, extract insights, and guide decision-making throughout the tuning process.

Sources: [README.md:908-950](), [README.md:996-1037](), [README.md:1036-1055]()

## Additional Pipeline Considerations

### Evaluations

- Run evaluations at regular step intervals, not time intervals
- Use larger batch sizes for evaluation than training
- Save sufficient information per evaluation to support offline analysis

Sources: [README.md:1401-1471]()

### Checkpointing

- Run training for a fixed number of steps and retrospectively choose the best checkpoint
- Set up the pipeline to track N best checkpoints during training

Sources: [README.md:1508-1528]()

### Experiment Tracking

Track at minimum:
- Study name and configuration link
- Notes or description
- Number of trials
- Performance metrics
- Reproduction commands

Sources: [README.md:1530-1547]()

### Multi-Host Considerations

- Ensure logging and checkpointing happen only on one host
- Synchronize batch norm statistics across hosts
- Manage RNG seeds carefully across hosts
- Consider data sharding for improved performance

Sources: [README.md:1573-1586]()

## Citation and License

The Deep Learning Tuning Playbook is not an officially supported Google product. For academic use, it should be cited appropriately.

Sources: [README.md:3-10](), [CITATION.bib:1-7]()

---

# Page: How to Use This Playbook

# How to Use This Playbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to effectively navigate and apply the Deep Learning Tuning Playbook to systematically improve your deep learning models. The playbook provides a structured methodology for hyperparameter tuning and training pipeline optimization for supervised learning problems (or similar tasks). If you're looking for information about specific tuning techniques, see the relevant sections referenced throughout this document.

## Purpose and Prerequisites

Before using this playbook, ensure you have:

1. A well-defined machine learning problem with appropriate metrics
2. A functional training pipeline that can execute training and evaluation jobs
3. Access to sufficient computational resources for experimentation

The playbook assumes basic knowledge of machine learning and deep learning concepts but focuses on the practical process of tuning rather than theoretical foundations.

Sources: [README.md:45-57](https://github.com/google-research/tuning_playbook/README.md:45-57), [README.md:117-129](https://github.com/google-research/tuning_playbook/README.md:117-129)

## Navigating the Playbook Structure

The playbook is organized to follow the natural workflow of deep learning model development:

```mermaid
flowchart TD
    A["Deep Learning Tuning Playbook"] --> B["Initial Configuration"]
    A --> C["Incremental Tuning Strategy"]
    A --> D["Training Duration Decisions"]
    A --> E["Training Pipeline Optimization"]
    A --> F["FAQs and References"]

    B --> B1["Model Architecture Selection"]
    B --> B2["Optimizer Selection"]
    B --> B3["Batch Size Configuration"]
    B --> B4["Initial Configuration Selection"]

    C --> C1["Incremental Strategy Framework"]
    C --> C2["Exploration vs Exploitation"]
    C --> C3["Experiment Design"]
    C --> C4["Result Analysis"]
    C --> C5["Configuration Adoption"]
    C --> C6["Final Tuning"]

    D --> D1["Compute-Bound Approach"]
    D --> D2["Non-Compute-Bound Approach"]

    E --> E1["Input Pipeline Optimization"]
    E --> E2["Evaluation Strategy"]
    E --> E3["Checkpointing"]
    E --> E4["Batch Normalization Implementation"]
    E --> E5["Multi-Host Considerations"]
```

Sources: [README.md:12-43](https://github.com/google-research/tuning_playbook/README.md:12-43)

## Recommended Reading Paths

Depending on your specific needs, follow these recommended paths through the playbook:

```mermaid
flowchart TD
    Start["Start Here"] --> NeedID{"What do you need?"}
    
    NeedID -- "Starting a new project" --> Path1["Initial Configuration (Section 2)"]
    NeedID -- "Improving existing model" --> Path2["Incremental Tuning (Section 3)"]
    NeedID -- "Making training faster" --> Path3["Training Pipeline (Section 7)"]
    NeedID -- "Determining training length" --> Path4["Training Duration (Section 5)"]
    NeedID -- "Fixing instability" --> Path5["Training Stability (Section 6)"]
    NeedID -- "Specific question" --> Path6["FAQs (Section 8)"]
    
    Path1 --> Next1["→ Then: Incremental Tuning (Section 3)"]
    Path2 --> Next2["→ Then: Result Analysis (Section 3.4)"]
    Path3 --> Next3["→ Then: Multi-Host Considerations (Section 7.6)"]
    Path4 --> Next4["→ Consider your compute constraints"]
    Path5 --> Next5["→ Then: Warmup & Gradient Clipping (Sections 6.1-6.2)"]
```

Sources: [README.md:12-43](https://github.com/google-research/tuning_playbook/README.md:12-43), [README.md:425-441](https://github.com/google-research/tuning_playbook/README.md:425-441)

## The Incremental Tuning Process

The heart of the playbook is the incremental tuning strategy. This systematic approach helps you make evidence-based improvements while building insight into your problem:

```mermaid
flowchart TB
    start["Start Tuning"] --> initial["Set Initial Configuration (Section 2)"]
    initial --> cycle["Begin Tuning Cycle"]
    
    subgraph tuning_cycle["Incremental Tuning Cycle (Section 3)"]
        goal["Define Goal for Next Round"] --> design["Design Experiments"]
        design --> params["Identify Scientific, Nuisance & Fixed HPs"]
        params --> run["Run Experiments"]
        run --> analyze["Analyze Results"]
        analyze --> issues{"Issues Found?"}
        issues -- "Yes" --> refine["Refine Experiments"]
        refine --> run
        issues -- "No" --> adopt{"Adopt Change?"}
        adopt -- "Yes" --> update["Update Configuration"]
        update --> goal
        adopt -- "No" --> goal
    end
    
    cycle --> final["Use Bayesian Optimization for Final Tuning"]
    final --> deploy["Deploy Model"]
```

Sources: [README.md:441-484](https://github.com/google-research/tuning_playbook/README.md:441-484), [README.md:1111-1148](https://github.com/google-research/tuning_playbook/README.md:1111-1148)

## Hyperparameter Classification System

A key concept is classifying hyperparameters for each experiment. This system helps design effective experiments and make fair comparisons:

```mermaid
graph TD
    A["Hyperparameters"] --> B["Scientific HPs"]
    A --> C["Nuisance HPs"]
    A --> D["Fixed HPs"]
    
    B -->|"Parameters under investigation"| B1["Learning Rate"]
    B -->|"Parameters under investigation"| B2["Model Architecture"]
    B -->|"Parameters under investigation"| B3["Regularization Method"]
    
    C -->|"Must be optimized for fair comparison"| C1["Learning Rate Schedule"]
    C -->|"Must be optimized for fair comparison"| C2["Weight Decay"]
    C -->|"Must be optimized for fair comparison"| C3["Optimizer Parameters"]
    
    D -->|"Held constant during experiments"| D1["Batch Size"]
    D -->|"Held constant during experiments"| D2["Number of Layers"]
    D -->|"Held constant during experiments"| D3["Input Processing"]
    
    E["Conditional HPs"] --- B
    E --- C
    E --- D
    E -->|"Only exist for certain values of other HPs"| E1["Dropout Rate when using Dropout"]
    E -->|"Only exist for certain values of other HPs"| E2["ε when using Adam"]
```

Sources: [README.md:541-687](https://github.com/google-research/tuning_playbook/README.md:541-687)

## Practical Application Steps

### 1. Initial Configuration

Start with a simple configuration that trains relatively quickly and gives reasonable results:

- Choose a well-established model architecture
- Select a popular optimizer for your problem type
- Determine an appropriate batch size
- Use sensible defaults for other hyperparameters

Sources: [README.md:131-173](https://github.com/google-research/tuning_playbook/README.md:131-173), [README.md:391-424](https://github.com/google-research/tuning_playbook/README.md:391-424)

### 2. Apply the Incremental Tuning Strategy

Follow the incremental tuning cycle:

1. Define a focused goal for each round of experiments
2. Design experiments by properly classifying hyperparameters
3. Run experiments with appropriately sized studies
4. Analyze results thoroughly using visualizations
5. Make evidence-based decisions about adopting changes
6. Repeat with new goals until performance satisfies requirements

Sources: [README.md:441-472](https://github.com/google-research/tuning_playbook/README.md:441-472), [README.md:517-531](https://github.com/google-research/tuning_playbook/README.md:517-531)

### 3. Result Analysis and Visualization

Use these visualization techniques to analyze results effectively:

| Visualization Type | Purpose | When to Use |
|----------------|---------|------------|
| Training Curves | Detect overfitting, instability, or convergence issues | For all studies, especially best trials |
| Isolation Plots | Compare performance across scientific hyperparameters | When evaluating the impact of a specific hyperparameter |
| Search Space Visualization | Identify poor search space boundaries | When optimal values are near boundaries |
| Hyperparameter Axis Plots | Visualize sensitivity to individual hyperparameters | To understand hyperparameter relationships |

Sources: [README.md:801-856](https://github.com/google-research/tuning_playbook/README.md:801-856), [README.md:901-954](https://github.com/google-research/tuning_playbook/README.md:901-954), [README.md:996-1033](https://github.com/google-research/tuning_playbook/README.md:996-1033)

### 4. Determine Training Duration

Base your approach on whether training is compute-bound:

- **Compute-bound**: Use multiple tuning rounds with increasing training length
  - Round 1: Short runs to find good hyperparameters
  - Round 2: Long runs with best hyperparameters

- **Not compute-bound**: Find the number of steps needed to perfectly fit the training set
  - Run constant learning rate sweep
  - Use the number of steps from the fastest trial that achieves perfect training

Sources: [README.md:1149-1189](https://github.com/google-research/tuning_playbook/README.md:1149-1189), [README.md:1290-1367](https://github.com/google-research/tuning_playbook/README.md:1290-1367)

### 5. Address Training Stability

If you encounter training instability:

1. Do a learning rate sweep to identify the point of instability
2. Apply techniques like learning rate warmup and gradient clipping
3. Fix stability issues before continuing with performance optimization

Sources: [README.md:1801-1984](https://github.com/google-research/tuning_playbook/README.md:1801-1984)

### 6. Optimize the Training Pipeline

Once the model is performing well, optimize the complete training pipeline:

- Ensure the input pipeline isn't a bottleneck
- Implement proper evaluation strategy and checkpointing
- Address batch normalization and multi-host considerations

Sources: [README.md:1370-1587](https://github.com/google-research/tuning_playbook/README.md:1370-1587)

### 7. Final Tuning with Bayesian Optimization

After exploration concludes:

1. Define a refined search space around the best observed configuration
2. Use Bayesian optimization for final tuning
3. Select the best checkpoint for deployment

Sources: [README.md:1111-1148](https://github.com/google-research/tuning_playbook/README.md:1111-1148)

## Best Practices

1. **Start simple and add complexity incrementally**
   - Begin with established models before building custom ones
   - Add features only with evidence of benefit

2. **Make one change at a time**
   - Isolate the effect of each change
   - Build knowledge incrementally

3. **Prioritize insight over short-term gains**
   - Focus on understanding why changes help or hurt
   - Avoid unnecessary complexity

4. **Use proper visualization**
   - Always examine training curves
   - Check search space boundaries

5. **Document experiments systematically**
   - Track configurations, results, and insights
   - Set up automated experiment tracking

6. **Fix instabilities before optimization**
   - Address training instabilities as they arise
   - Use techniques like warmup and gradient clipping

7. **Consider your compute constraints**
   - Adapt strategies to your resource limitations
   - Balance experimentation with final training

Sources: [README.md:485-516](https://github.com/google-research/tuning_playbook/README.md:485-516), [README.md:1058-1110](https://github.com/google-research/tuning_playbook/README.md:1058-1110), [README.md:1801-1984](https://github.com/google-research/tuning_playbook/README.md:1801-1984)

## Common Pitfalls to Avoid

1. Changing multiple things simultaneously
2. Ignoring search space boundaries
3. Insufficient sampling of the search space
4. Overlooking training curve dynamics
5. Neglecting experimental variance
6. Adding complex features before establishing baselines
7. Applying recommendations without adaptation to your specific problem

Sources: [README.md:801-843](https://github.com/google-research/tuning_playbook/README.md:801-843), [README.md:1058-1110](https://github.com/google-research/tuning_playbook/README.md:1058-1110)

By following these guidelines and applying the structured approach provided in the playbook, you'll be able to systematically improve your deep learning models while building deeper insights into your specific problem domain.

---

# Page: Citation and License

# Citation and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.bib](CITATION.bib)
- [LICENSE](LICENSE)

</details>



This page provides information on how to properly cite the Deep Learning Tuning Playbook in research work and details the license terms under which the playbook is published. For information on contributing to the playbook, see [Contributing](#1.3).

## How to Cite the Playbook

When referencing the Deep Learning Tuning Playbook in academic or research publications, please use the citation format provided in the repository's CITATION.bib file.

### BibTeX Citation Format

```
@misc{tuningplaybookgithub,
  author = {Varun Godbole and George E. Dahl and Justin Gilmer and Christopher J. Shallue and Zachary Nado},
  title = {Deep Learning Tuning Playbook},
  url = {https://github.com/google-research/tuning_playbook},
  year = {2023},
  note = "Version 1"
}
```

Sources: [CITATION.bib:1-7]()

### Plain Text Citation Format

Varun Godbole, George E. Dahl, Justin Gilmer, Christopher J. Shallue, Zachary Nado. Deep Learning Tuning Playbook. https://github.com/google-research/tuning_playbook, 2023. Version 1.

Sources: [CITATION.bib:1-7]()

## Citation File in Repository Structure

The diagram below shows where the citation information is located in the repository structure.

```mermaid
graph TD
    repo["Repository Root"] --> files["Key Files"]
    files --> citation["CITATION.bib"]
    files --> license["LICENSE"]
    files --> other["Other Repository Files"]
    
    citation --> content["BibTeX Entry: tuningplaybookgithub"]
    content --> fields["Citation Fields"]
    
    fields --> author["author: Godbole, Dahl, Gilmer, Shallue, Nado"]
    fields --> title["title: Deep Learning Tuning Playbook"]
    fields --> url["url: github.com/google-research/tuning_playbook"]
    fields --> year["year: 2023"]
    fields --> note["note: Version 1"]
```

Sources: [CITATION.bib:1-7]()

## License Information

The Deep Learning Tuning Playbook is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0).

### License Type and Terms

The CC BY 4.0 license allows users to:
- **Share** — Copy and redistribute the material in any medium or format
- **Adapt** — Remix, transform, and build upon the material for any purpose, even commercially

The primary requirement is proper attribution to the original authors.

Sources: [LICENSE:1-15](), [LICENSE:79-91]()

### License Structure and Components

The diagram below illustrates the structure of the LICENSE file and key components of the CC BY 4.0 license.

```mermaid
flowchart TD
    license["LICENSE File"] --> sections["License Sections"]
    
    sections --> definitions["Section 1: Definitions"]
    sections --> scope["Section 2: Scope"]
    sections --> conditions["Section 3: License Conditions"]
    sections --> database["Section 4: Database Rights"]
    sections --> disclaimer["Section 5: Disclaimers"]
    sections --> term["Section 6: Term and Termination"]
    sections --> other["Section 7: Other Terms"]
    sections --> interpretation["Section 8: Interpretation"]
    
    conditions --> attribution["Attribution Requirements"]
    
    attribution --> retain["Retain Identification of Creators"]
    attribution --> notice["Include Copyright Notice"]
    attribution --> link["Include License Link"]
    attribution --> modify["Indicate Modifications"]
```

Sources: [LICENSE:13-316]()

## Attribution Requirements

When sharing or adapting the Deep Learning Tuning Playbook, you must follow these attribution requirements as specified in Section 3 of the license:

| Requirement | Description |
|-------------|-------------|
| Creator Identification | Include the names of the creators (Godbole, Dahl, Gilmer, Shallue, Nado) |
| Copyright Notice | Include a copyright notice if one is provided |
| License Reference | Include a reference to the CC BY 4.0 license |
| Modification Indication | Indicate if you have modified the original material |
| Link to Material | Include a link to the original material (repository URL) |

These requirements ensure proper credit is given to the original authors while allowing widespread use and adaptation of the playbook.

Sources: [LICENSE:159-203]()

## Attribution Process Flow

The diagram below illustrates the process of properly attributing the playbook when used in your work.

```mermaid
flowchart LR
    usage["Playbook Usage"] --> sharing["Sharing/Publication"]
    sharing --> attribution["Attribution Process"]
    
    attribution --> citation_file["Use CITATION.bib"]
    attribution --> license_terms["Follow LICENSE Terms"]
    
    citation_file --> bibtex["Include BibTeX Citation"]
    license_terms --> section3["Comply with Section 3a"]
    
    section3 --> creators["Identify Creators"]
    section3 --> copyright["Include Copyright"]
    section3 --> license_ref["Reference License"]
    section3 --> modifications["Note Modifications"]
```

Sources: [CITATION.bib:1-7](), [LICENSE:159-203]()

## Full License Text

The complete text of the Creative Commons Attribution 4.0 International License is available in the LICENSE file in the repository. This comprehensive legal document covers all aspects of using, modifying, and sharing the playbook's content.

Key sections of the license include:
- Definitions of terms used in the license
- Scope of permissions granted
- Attribution requirements
- Limitations of liability and disclaimers
- Term and termination conditions

Sources: [LICENSE:1-339]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page outlines how you can contribute to the Deep Learning Tuning Playbook project. As a living document, the playbook benefits from community feedback, corrections, and improvements. This section covers the different ways to contribute, the process to follow, and the guidelines that ensure quality contributions.

## Ways to Contribute

The Deep Learning Tuning Playbook welcomes various forms of contribution:

1. **Feedback and Testimonials** - Let us know if you find the playbook useful
2. **Issue Reporting** - Report inaccuracies, unclear explanations, or outdated content
3. **Discussions** - Ask questions or initiate discussions on topics related to the playbook
4. **Code Contributions** - Submit improvements or corrections to the playbook content

Each contribution type has its own channel and process as outlined below.

```mermaid
flowchart LR
    A["User"] --> B["Provide Feedback"]
    A --> C["Report Issues"]
    A --> D["Start Discussions"]
    A --> E["Submit Changes"]
    
    B --> B1["Star Repository"]
    B --> B2["Email Team"]
    
    C --> C1["GitHub Issues"]
    
    D --> D1["GitHub Discussions"]
    
    E --> E1["Create Issue"]
    E1 --> E2["Coordinate with Authors"]
    E2 --> E3["Submit Pull Request"]
    E3 --> E4["Code Review"]
    E4 --> E5["Changes Merged"]
```

Sources: [CONTRIBUTING.md:5-12]()

## Contribution Process

Before submitting a code contribution, please follow this process to ensure smooth collaboration:

1. **Identify the Area for Contribution** - Determine which aspect of the playbook you want to improve
2. **Open an Issue** - Create a GitHub issue describing your proposed changes
3. **Coordinate with Authors** - Discuss your proposal with the playbook authors via the issue
4. **Create a Pull Request** - After agreement on the approach, submit your changes
5. **Address Review Feedback** - Respond to review comments and update your submission as needed

> **Important**: Please don't file a pull request without first coordinating with the authors via the issue tracking system.

```mermaid
sequenceDiagram
    participant Contributor
    participant IssueTracker as "GitHub Issues"
    participant Authors
    participant PullRequest as "Pull Request"
    participant Repository
    
    Contributor->>IssueTracker: 1. Create issue describing proposed changes
    IssueTracker->>Authors: Notify of new issue
    Authors->>IssueTracker: Review proposal
    IssueTracker->>Contributor: Feedback on proposal
    
    Note over Contributor, Authors: Coordination Phase
    
    Contributor->>PullRequest: 2. Submit changes after coordination
    PullRequest->>Authors: Request review
    Authors->>PullRequest: Provide feedback
    Contributor->>PullRequest: Address feedback
    
    Note over PullRequest, Repository: Review Phase
    
    Authors->>PullRequest: Approve changes
    PullRequest->>Repository: Merge contribution
    Repository->>Contributor: Acknowledge contribution
```

Sources: [CONTRIBUTING.md:18-19](), [CONTRIBUTING.md:35-40]()

## Legal Requirements

Contributions to the Deep Learning Tuning Playbook must be accompanied by a Contributor License Agreement (CLA).

### Contributor License Agreement (CLA)

The CLA is a legal document that:
- Allows you (or your employer) to retain copyright to your contribution
- Gives the project permission to use and redistribute your contributions
- Only needs to be submitted once for all Google open source projects

To sign a CLA:
1. Visit https://cla.developers.google.com/
2. Sign in with your Google account
3. Review and sign the appropriate CLA (individual or corporate)

If you've already submitted a CLA for another Google project, you typically don't need to do it again.

Sources: [CONTRIBUTING.md:22-33]()

## Code Review Process

All submissions to the Deep Learning Tuning Playbook require code review, including those from project members. The project uses GitHub pull requests for this purpose.

```mermaid
graph TD
    A["Create Branch"] --> B["Make Changes"]
    B --> C["Submit Pull Request"]
    C --> D["Code Review"]
    D --> E{"Changes Approved?"}
    E -->|"No"| F["Address Feedback"]
    F --> D
    E -->|"Yes"| G["Merge Changes"]
    G --> H["Delete Branch"]
```

Sources: [CONTRIBUTING.md:35-40]()

## Notifications and Updates

The Deep Learning Tuning Playbook is continuously improved with periodic updates. To stay informed:

1. **Watch the Repository** - Follow GitHub's repository watching feature to receive notifications
2. **Star the Repository** - Show your support and stay loosely connected to project updates
3. **Check Issues and Discussions** - Review ongoing conversations about the playbook

Sources: [CONTRIBUTING.md:14-16]()

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which promote an inclusive and respectful environment for collaboration. Key principles include:

- Treating everyone with respect and consideration
- Communicating constructively and professionally
- Focusing on what is best for the community
- Acknowledging different perspectives and experiences

Sources: [CONTRIBUTING.md:42-45]()

## Project Status

It's important to note that the Deep Learning Tuning Playbook is not an officially supported Google product. It's a research project and community resource designed to share best practices in deep learning model tuning.

Sources: [CONTRIBUTING.md:3]()

---

# Page: Initial Configuration

# Initial Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page details how to establish a solid starting point for hyperparameter tuning in deep learning models. It covers selecting the initial model architecture, optimizer, batch size, and training duration before you begin the systematic tuning process. For the incremental approach to improving this initial configuration, see [Incremental Tuning Strategy](#3).

## Purpose and Scope

The initial configuration serves as the foundation for all subsequent tuning efforts. Without a sensible starting point, you may waste significant time exploring suboptimal regions of the hyperparameter space or encounter training instabilities. This page guides you through selecting a reasonable initial configuration that:

1. Provides adequate model performance to validate your approach
2. Trains efficiently enough to support rapid iteration
3. Establishes a clean, simple baseline that can be incrementally improved

Sources: [README.md:390-424](). [README.md:113-130]().

## Initial Configuration in the Tuning Process

```mermaid
flowchart TD
    Start([Begin Project]) --> ProblemFormulation["Problem Formulation & Data Preparation"]
    ProblemFormulation --> InitialConfig["Initial Configuration"]
    
    subgraph initialConfigProcess["Initial Configuration Process"]
        ModelArch["Select Model Architecture"] --> OptimizerChoice["Choose Optimizer"]
        OptimizerChoice --> BatchSize["Determine Batch Size"]
        BatchSize --> TrainSteps["Set Training Steps"]
    end
    
    InitialConfig --> InitialRun["Run Initial Training"]
    InitialRun --> ReasonableResults{"Reasonable\nResults?"}
    ReasonableResults -- "No" --> Revise["Revise Configuration"]
    Revise --> InitialRun
    ReasonableResults -- "Yes" --> BeginTuning["Begin Incremental Tuning"]
    
    BeginTuning --> TuningCycle["Systematic Tuning Cycles"]
    TuningCycle --> FinalModel([Final Tuned Model])
```

Sources: [README.md:113-130](), [README.md:390-424](), [README.md:425-483]().

## Key Components of Initial Configuration

### Model Architecture Selection

The first decision is selecting an appropriate model architecture for your problem. The initial architecture should be well-established and well-understood rather than novel or custom.

```mermaid
flowchart TD
    start([Start Architecture Selection]) --> research["Research Similar Problems"]
    research --> established{"Established\nArchitecture\nExists?"}
    established -- "Yes" --> adopt["Adopt Established Architecture"]
    established -- "No" --> simple["Select Simple Standard Architecture"]
    adopt --> parameterize["Identify Architecture Hyperparameters"]
    simple --> parameterize
    parameterize --> defaultValues["Use Default/Common Values"]
    defaultValues --> modelInitialized([Initial Architecture Selected])
```

Key principles:
- Choose a well-established, commonly used architecture first
- Focus on getting a basic version working before customization
- Look for papers tackling similar problems as starting points
- Identify which architecture hyperparameters (number of layers, layer width, etc.) exist in your chosen model

Sources: [README.md:131-149]().

### Optimizer Selection

The optimizer controls how model weights are updated during training. Start with the most commonly used optimizer for your problem type.

```mermaid
flowchart TD
    start([Start Optimizer Selection]) --> research["Research Domain-Standard Optimizers"]
    research --> popular["Identify Most Popular For Problem Type"]
    popular --> complexity{"Complex\nOptimizer?"}
    complexity -- "Yes (e.g. Adam)" --> simpler["Consider Simpler Alternative\nFor Initial Phase"]
    complexity -- "No (e.g. SGD+Momentum)" --> select["Select Optimizer"]
    simpler --> select
    select --> defaults["Use Default Hyperparameter Values"]
    defaults --> done([Initial Optimizer Selected])
```

Recommended starting points:
- **SGD with momentum** (Nesterov variant): Simpler, fewer hyperparameters
- **Adam/NAdam**: More general but has 4 tunable hyperparameters

Sources: [README.md:152-186]().

### Batch Size Configuration

The batch size significantly impacts training speed and resource consumption. For the initial configuration, choose a batch size based on hardware constraints and training efficiency.

```mermaid
flowchart TD
    start([Start Batch Size Selection]) --> hardware["Determine Hardware Constraints"]
    hardware --> estimate["Estimate Maximum Feasible Batch Size"]
    estimate --> test["Test Training Throughput"]
    test --> bottleneck{"Bottlenecks\nIdentified?"}
    bottleneck -- "Yes" --> fix["Fix Bottlenecks"]
    fix --> test
    bottleneck -- "No" --> select["Select Largest Batch Size\nWith Good Throughput"]
    select --> done([Initial Batch Size Selected])
```

Key considerations:
- Batch size primarily affects training speed and resource usage
- Generally use the largest batch size that hardware supports efficiently
- Don't use batch size to directly tune validation performance
- Changing batch size later requires re-tuning most other hyperparameters

Sources: [README.md:187-388]().

### Training Duration Configuration

Determine how many steps to train initially, balancing the need for good performance against the desire for quick iteration.

```mermaid
flowchart TD
    start([Start Training Duration Selection]) --> compute{"Is Training\nCompute-bound?"}
    compute -- "Yes" --> short["Start with Shorter Training"]
    compute -- "No" --> fit["Run Simple Model to 'Perfectly Fit' Training Set"]
    short --> stepLimit["Set Initial Step Limit"]
    fit --> findFastest["Find Fastest Trial to Reach Perfect Training"]
    findFastest --> setSteps["Set as max_train_steps"]
    setSteps --> done([Initial Training Duration Selected])
    stepLimit --> done
```

For non-compute-bound scenarios:
- Run a constant learning rate sweep without regularization or augmentation
- Find the fastest configuration that reaches "perfect" training performance
- Use this step count as initial `max_train_steps`

For compute-bound scenarios:
- Start with shorter runs (e.g., 10% of production length)
- Increase duration in subsequent tuning rounds

Sources: [README.md:415-424](), [README.md:1150-1367]().

## Guiding Principles for Initial Configuration

When establishing the initial configuration, follow these core principles:

### 1. Simplicity

Keep the initial configuration as simple as possible:
- Avoid "bells and whistles" - they can be added later if proven necessary
- Start with basic components before adding complexity
- Use constant learning rates before fancy decay schedules
- Avoid custom or novel components that might introduce unknown issues

### 2. Efficiency

Choose configurations that train quickly and use minimal resources:
- Start with smaller models when possible
- Select batch sizes that maximize hardware utilization
- Set a reasonable training step budget
- Prioritize configurations that allow rapid iteration

### 3. "Reasonable" Performance

The initial configuration should achieve better-than-random performance:
- It should validate that your approach has merit
- Performance can be relatively poor compared to final targets
- Focus on stability and reproducibility over maximum performance
- Ensure the model is learning something meaningful

Sources: [README.md:399-413]().

## Configuration Selection Process

```mermaid
flowchart TD
    Start([Begin Selection Process]) --> Research["Research Similar Problems & Solutions"]
    Research --> ModelStart["Start With Simple Model Architecture"]
    ModelStart --> OptimizerStart["Choose Common Optimizer"]
    OptimizerStart --> BatchSizeTest["Test Different Batch Sizes"]
    BatchSizeTest --> MaxBatch["Select Maximum Efficient Batch Size"]
    MaxBatch --> Manual["Run Manual Training Tests"]
    Manual --> StepsCount["Determine Number of Training Steps"]
    StepsCount --> TrialRun["Run Complete Initial Configuration"]
    TrialRun --> Reasonable{"Results\nReasonable?"}
    Reasonable -- "No" --> Adjust["Adjust Problem Components"]
    Adjust --> Manual
    Reasonable -- "Yes" --> BeginTuning([Begin Systematic Tuning])
```

Sources: [README.md:390-424]().

## Practical Implementation Guidelines

When implementing the initial configuration:

1. **For model architecture**:
   - Research architectures used for similar problems
   - Prefer established architectures with good documentation
   - Start with a smaller model when possible
   - Use default hyperparameters from published papers

2. **For optimizer**:
   - If unsure, start with SGD+momentum (Nesterov) for vision tasks or Adam for language tasks
   - Use default hyperparameter values (e.g., β₁=0.9, β₂=0.999 for Adam)
   - Plan to tune learning rate first, then other optimizer parameters as resources allow

3. **For batch size**:
   - Run tests to find largest batch size that fits in memory
   - Verify that training throughput increases proportionally with batch size
   - Fix any pipeline bottlenecks before finalizing batch size choice

4. **For training duration**:
   - For initial tests, err toward shorter training runs to enable rapid iteration
   - Log validation metrics frequently to understand convergence patterns
   - Set a fixed number of steps rather than using early stopping for initial configuration

5. **Testing the initial configuration**:
   - Run the complete configuration end-to-end
   - Verify that loss decreases and performance improves consistently
   - Check that there are no instabilities or divergence issues
   - Ensure training and evaluation pipelines work correctly

Sources: [README.md:131-424]().

## Relationship to Subsequent Tuning

The initial configuration serves as the foundation for the incremental tuning process that follows. A good initial configuration:

- Establishes a valid baseline for performance comparisons
- Provides insight into model behavior and potential areas for improvement
- Creates a starting point where all components work together correctly
- Enables efficient experimentation through reasonable training times

Once the initial configuration is established, proceed to the systematic [Incremental Tuning Strategy](#3) to methodically improve performance.

Sources: [README.md:425-483]().

---

# Page: Model Architecture Selection

# Model Architecture Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidance on selecting an appropriate model architecture for your deep learning project. It focuses on initial architecture selection decisions and considerations that should be addressed before beginning hyperparameter tuning. For information about tuning specific model architecture hyperparameters once you've chosen a base architecture, see [Hyperparameter Classification](#3.2).

Sources: [README.md:131-150]()

## Selecting a Starting Architecture

### Best Practices

When starting a new deep learning project, it's vital to choose an appropriate base architecture. Follow these best practices:

1. **Reuse established models**: Start with well-established, commonly used architectures rather than building custom models from scratch.
2. **Find similar examples**: Look for papers that tackle problems similar to yours and reproduce their model architecture as a starting point.
3. **Consider domain-specific architectures**: For specific domains like vision, NLP, or time series, prefer architectures designed for those applications.
4. **Start simple**: Begin with simpler architectures before attempting more complex ones.

This approach allows you to build on proven foundations while minimizing the initial complexity of your experimental setup.

```mermaid
flowchart TD
    start["Start Architecture Selection"] --> question1{"Domain-Specific Problem?"}
    question1 -->|"Yes"| domain["Choose Domain-Specific Architecture"]
    question1 -->|"No"| general["Choose General Architecture"]
    
    domain --> vision["Vision: CNN-based models<br>ResNet, EfficientNet"]
    domain --> nlp["NLP: Transformer-based models<br>BERT, T5"]
    domain --> audio["Audio: Conv/RNN hybrids<br>Wav2Vec, Conformer"]
    domain --> tabular["Tabular: Tree or MLP models<br>TabNet, DCN"]
    
    general --> mlp["MLP: Simple, versatile<br>Good for simple tasks"]
    general --> hybrid["Hybrid: Combine architectures<br>For complex tasks"]
    
    vision --> evaluate["Evaluate Architecture"]
    nlp --> evaluate
    audio --> evaluate
    tabular --> evaluate
    mlp --> evaluate
    hybrid --> evaluate
    
    evaluate --> question2{"Performance Acceptable?"}
    question2 -->|"Yes"| adopt["Adopt Architecture"]
    question2 -->|"No"| refine["Refine Architecture Choice"]
    refine --> evaluate
```

Sources: [README.md:131-150](), [README.md:462-473]()

## Understanding Architecture Hyperparameters

When selecting a model architecture, understand that you're choosing a family of models defined by various hyperparameters. 

### Types of Architecture Hyperparameters

Architecture hyperparameters can be categorized into:

| Category | Description | Examples | Typical Impact |
|----------|-------------|----------|----------------|
| **Structure Parameters** | Define the overall structure of the model | Number of layers, layer width, connectivity pattern | Directly affects model capacity and computational requirements |
| **Activation Parameters** | Define non-linearities in the model | Activation function type (ReLU, GELU, Swish) | Affects training dynamics and representational capacity |
| **Normalization Parameters** | Control normalization techniques | Type of normalization (BatchNorm, LayerNorm), positioning | Affects training stability and generalization |
| **Special Components** | Additional architectural elements | Attention mechanisms, residual connections, pooling types | Provides specialized capabilities for specific problem domains |

```mermaid
graph TD
    A["Model Architecture"] --> B["Structure Parameters"]
    A --> C["Activation Parameters"]
    A --> D["Normalization Parameters"]
    A --> E["Special Components"]
    
    B --> B1["num_layers: Number of layers"]
    B --> B2["hidden_dim: Hidden dimension size"]
    B --> B3["layer_type: Type of layer used"]
    
    C --> C1["activation_fn: Activation function<br>ReLU, GELU, Swish, etc."]
    
    D --> D1["norm_type: Type of normalization<br>BatchNorm, LayerNorm, etc."]
    D --> D2["norm_position: Where normalization is applied"]
    
    E --> E1["attention_mechanism: Type of attention"]
    E --> E2["residual_connections: How residuals are added"]
    E --> E3["pooling_strategy: How features are pooled"]
    
    subgraph "Hyperparameter Classification"
        F["scientific_hyper: Under direct investigation"]
        G["nuisance_hyper: Need optimization for fair comparison"]
        H["fixed_hyper: Held constant during experiments"]
    end
    
    B1 -.-> H
    B2 -.-> F
    activation_method -.-> F
    norm_type -.-> G
```

Sources: [README.md:138-143](), [README.md:664-668]()

## Implications for Tuning Process

Model architecture hyperparameters have special considerations in the tuning process:

### Scientific vs. Fixed Hyperparameters

Architectural hyperparameters often function as either scientific or fixed hyperparameters in experiments, rather than nuisance parameters. This is because:

1. Architecture changes directly affect serving and training costs
2. Architecture changes impact memory requirements and latency
3. They represent discrete design choices rather than continuous parameters

For example, the number of layers is typically a scientific hyperparameter when you're explicitly investigating its impact, or a fixed hyperparameter when you're tuning other aspects of your system.

```mermaid
flowchart TD
    hyperparameters["Hyperparameters"] --> scientific["Scientific Hyperparameters"]
    hyperparameters --> nuisance["Nuisance Hyperparameters"]
    hyperparameters --> fixed["Fixed Hyperparameters"]
    
    scientific --> scientific_examples["Examples:<br>- Model depth when testing depth impact<br>- Attention vs non-attention when comparing"]
    
    nuisance --> nuisance_examples["Examples:<br>- Learning rate<br>- Weight decay strength<br>- Optimizer beta values"]
    
    fixed --> fixed_examples["Examples:<br>- Model depth when testing other aspects<br>- Activation functions when testing regularization"]
    
    subgraph arch_params ["Architectural Hyperparameters"]
        model_width["model_width"]
        num_layers["num_layers"]
        activation["activation_function"]
        norm_type["normalization_type"]
    end
    
    model_width -.-> scientific
    model_width -.-> fixed
    num_layers -.-> scientific
    num_layers -.-> fixed
    activation -.-> scientific
    activation -.-> fixed
    norm_type -.-> scientific
    norm_type -.-> fixed
```

Sources: [README.md:542-670]()

## Computational Considerations

When selecting model architectures, balance performance with computational constraints:

### Resource Requirements Assessment

| Architecture Aspect | Impact on Resources | Considerations |
|---------------------|---------------------|----------------|
| Model Depth | Memory usage, training time | Deeper models require more memory and take longer to train |
| Width (hidden dimensions) | Memory usage, compute | Wider models use more memory and more compute per forward/backward pass |
| Attention Mechanisms | Quadratic memory complexity | Attention over long sequences can dramatically increase memory requirements |
| Activation Functions | Memory usage, compute | Some activations require more compute or memory than others |
| Batch Size Compatibility | Training efficiency | Some architectures may limit the maximum feasible batch size |

Assess how these factors affect your training pipeline and deployment environment when making architecture decisions.

Sources: [README.md:164-389]()

## Incremental Architecture Refinement

Rather than trying to find the perfect architecture immediately, adopt an incremental refinement approach:

1. Start with a simple, well-established architecture
2. Establish a baseline performance
3. Make incremental changes to address specific performance bottlenecks
4. Validate each change with proper experimental controls

```mermaid
graph LR
    A["1. Initial Simple<br>Architecture"] --> B["2. Establish<br>Baseline"]
    B --> C["3. Identify<br>Bottlenecks"]
    C --> D["4. Make Targeted<br>Architecture Change"]
    D --> E["5. Validate<br>Change"]
    E -->|"Improved"| F["6. Adopt<br>Change"]
    E -->|"Not Improved"| C
    F --> C
```

This process aligns with the overall incremental tuning strategy of the playbook, and helps avoid unnecessary complexity.

Sources: [README.md:462-473]()

## Common Pitfalls to Avoid

When selecting model architectures, be aware of these common pitfalls:

1. **Starting too complex**: Beginning with an overly complex architecture makes debugging and tuning difficult
2. **Ignoring stability**: Some architectures may require special stabilization techniques like gradient clipping or learning rate warmup
3. **Overlooking domain-specific best practices**: Different domains (vision, NLP, etc.) have different architectural best practices
4. **Chasing state-of-the-art without necessity**: Newest architectures might not be necessary for your specific problem
5. **Not considering deployment constraints**: Production environments may have different constraints than research settings

Addressing these considerations early in your model development process can save significant time and resources.

Sources: [README.md:395-413](), [README.md:1809-1902]()

## Practical Implementation Tips

When implementing your selected architecture, consider these practical tips:

### Structural Best Practices

- **Add residual connections** for deeper networks to improve gradient flow
- **Use appropriate normalization** (BatchNorm, LayerNorm) positioned correctly in your architecture
- For residual connections, place normalization **inside** the residual (e.g., `x + f(Norm(x))`)
- Consider zero-initializing residual branches (e.g., ReZero initialization)
- For complex architectures that might face training instability, implement learning rate warmup

```mermaid
graph TD
    subgraph "Better Residual Implementation"
        A1["Input x"] --> B1["Normalization"]
        B1 --> C1["Layer Operations f()"]
        C1 --> D1["+ Addition"]
        A1 --> D1
    end
    
    subgraph "Problematic Residual Implementation"
        A2["Input x"] --> B2["Layer Operations f()"]
        B2 --> C2["+ Addition"]
        A2 --> C2
        C2 --> D2["Normalization"]
    end
    
    subgraph "ReZero Initialization"
        A3["Input x"] --> B3["Layer Operations f()"]
        B3 --> C3["Alpha × f(x)<br>Initialize Alpha=0"]
        C3 --> D3["+ Addition"]
        A3 --> D3
    end
```

Sources: [README.md:1861-1868]()

## Conclusion

Model architecture selection is a critical first step in your deep learning project. By starting with established architectures and incrementally refining based on experimental evidence, you can build effective models while avoiding unnecessary complexity. Remember that architecture selection is highly problem-dependent, and what works well for one application may not be optimal for another.

When in doubt, start simple, establish a baseline, and make evidence-based improvements through careful experimentation.

---

# Page: Optimizer Selection

# Optimizer Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidance on selecting and configuring optimizers for deep learning models. It covers principles for making informed optimizer choices, descriptions of common optimization algorithms, and strategies for tuning optimizer hyperparameters. This guidance is particularly relevant for engineers and researchers starting new deep learning projects or looking to improve existing ones.

## General Principles for Optimizer Selection

When selecting an optimizer for deep learning models, follow these key principles:

1. **No universal best optimizer** - No optimizer consistently outperforms others across all types of machine learning problems and model architectures.
2. **Start with popular choices** - Choose well-established, commonly used optimizers for your problem type.
3. **Consider tuning effort** - Optimizers with more hyperparameters may require more extensive tuning to find optimal configurations.
4. **Be prepared to tune all hyperparameters** - All optimizer hyperparameters can impact performance and may need attention.

Sources: [README.md:157-172](README.md:157-172)

## Common Optimizers and Their Characteristics

### Optimizer Hyperparameter Relationship

The following diagram shows the relationship between common optimizers and their hyperparameters:

```mermaid
flowchart LR
    subgraph "Optimizers and Their Hyperparameters"
        sgd["SGD"] --> sgdParams["Learning Rate"]
        
        sgdm["SGD+Momentum"] --> sgdmParams["Learning Rate\nMomentum"]
        
        nesterov["Nesterov Momentum"] --> nesterovParams["Learning Rate\nMomentum"]
        
        adam["Adam"] --> adamParams["Learning Rate\nβ₁, β₂, ε"]
        
        nadam["NAdam"] --> nadamParams["Learning Rate\nβ₁, β₂, ε"]
    end
```

Sources: [README.md:177-186](README.md:177-186)

### Update Rules

The mathematical update rules for each optimizer are summarized in the following table:

| Optimizer | Update Rule |
|-----------|-------------|
| SGD | θₜ₊₁ = θₜ - η∇L(θₜ) |
| SGD with Momentum | vₜ₊₁ = γvₜ + ∇L(θₜ)<br>θₜ₊₁ = θₜ - ηvₜ₊₁ |
| Nesterov | vₜ₊₁ = γvₜ + ∇L(θₜ)<br>θₜ₊₁ = θₜ - η(γvₜ₊₁ + ∇L(θₜ)) |
| Adam | mₜ₊₁ = β₁mₜ + (1-β₁)∇L(θₜ)<br>vₜ₊₁ = β₂vₜ + (1-β₂)(∇L(θₜ))²<br>θₜ₊₁ = θₜ - α·mₜ₊₁/(√vₜ₊₁+ε) |
| NAdam | Similar to Adam but incorporates Nesterov momentum |

Sources: [README.md:2028-2087](README.md:2028-2087)

### SGD with Momentum

Stochastic Gradient Descent (SGD) with momentum is a popular optimizer, particularly for computer vision tasks:

- **Key features**: Simple with relatively few hyperparameters
- **Variants**: The Nesterov variant often performs better in practice
- **Hyperparameters**: Learning rate, momentum coefficient (typically 0.9)
- **Use cases**: Often preferred for computer vision tasks and when tuning resources are limited

Sources: [README.md:177-180](README.md:177-180)

### Adam and NAdam

Adam (Adaptive Moment Estimation) and its Nesterov-accelerated variant NAdam are more general optimizers with adaptive learning rates:

- **Key features**: Adapts learning rates per-parameter, handles sparse gradients well
- **Advantages**: Can be more robust to poor initialization, often converges faster early in training
- **Disadvantages**: May require more tuning effort due to additional hyperparameters
- **Hyperparameters**: Learning rate, β₁ (first moment, typically 0.9), β₂ (second moment, typically 0.999), ε (numerical stability, typically 10⁻⁸)

Sources: [README.md:180-186](README.md:180-186)

## Optimizer Selection Process

The following diagram illustrates the recommended process for selecting an optimizer when starting a new project:

```mermaid
flowchart TD
    start["Starting a New Project"] --> litReview["Review Literature\nfor Similar Problems"]
    litReview --> popular["Identify Common Optimizers\nfor Your Problem Type"]
    popular --> constraints["Consider Project Constraints"]
    
    constraints -->|"Early exploration phase"| simpler["Choose Simpler Optimizer:\n- SGD with fixed momentum\n- Adam with fixed β₁, β₂, ε"]
    constraints -->|"Later refinement phase"| complex["Can Use More Complex Optimizer:\n- Fully tuned Adam/NAdam\n- Custom optimization scheme"]
    
    simpler --> tune1["Focus on tuning:\n- Learning rate"]
    complex --> tune2["Extend tuning to:\n- All optimizer hyperparameters"]
    
    tune1 --> monitor["Monitor training & adjust"]
    tune2 --> monitor
```

Sources: [README.md:160-177](README.md:160-177)

### Initial Project Recommendations

For a new project:

1. **Start with convention**: Choose the most popular optimizer used for similar problems in the literature.
2. **Consider simpler options first**: In early stages, simpler optimizers may be preferable to reduce tuning effort.
3. **Progressive complexity**: Start with a simpler optimizer during initial exploration and switch to a more general optimizer later if needed.

For example:
- Start with SGD with fixed momentum or Adam with fixed hyperparameters during initial model development
- Switch to fully-tuned Adam or NAdam once the basic model architecture and training pipeline are established

Sources: [README.md:163-177](README.md:163-177)

## Optimizer as Hyperparameter in Experimental Design

In the context of experimental design, the optimizer selection can be classified differently based on the goal:

```mermaid
flowchart TD
    tuning["Hyperparameter Classification"]
    
    tuning --> scientific["Scientific Hyperparameters\n(Under Investigation)"]
    tuning --> nuisance["Nuisance Hyperparameters\n(Must be Optimized)"]
    tuning --> fixed["Fixed Hyperparameters\n(Held Constant)"]
    
    scientific -->|"When comparing optimizers"| optChoice["Optimizer Choice"]
    
    nuisance -->|"Always tune for fair comparison"| optHyper["Optimizer Hyperparameters:\n- Learning Rate\n- Momentum/Beta values\n- etc."]
    
    fixed -->|"When focusing on other aspects"| optFixed["Optimizer Choice\n(Fixed for experiment)"]
```

- **Scientific hyperparameter**: When directly comparing performance between optimizers
- **Fixed hyperparameter**: When focusing on other aspects (e.g., architecture, regularization)
- **Optimizer-specific hyperparameters**: Almost always treated as nuisance hyperparameters that must be tuned for fair comparisons

Sources: [README.md:638-653](README.md:638-653)

## Tuning Optimizer Hyperparameters

### Adam Hyperparameter Tuning Priority

When tuning Adam optimizer, prioritize hyperparameters based on available resources:

```mermaid
flowchart TD
    start["Adam Hyperparameter\nTuning Priority"] --> always["Always Tune:\nLearning Rate"]
    always --> medium["If >10 Trials:\nTune β₁"]
    medium --> high["If >25 Trials:\nTune ε"]
    high --> full["If Many Trials:\nTune β₂"]
```

Sources: [README.md:1646-1661](README.md:1646-1661)

### Resource-Based Tuning Strategy

The recommended tuning strategy depends on how many experimental trials you can afford:

| Available Trials | Hyperparameters to Tune |
|------------------|-------------------------|
| < 10 trials      | Learning rate only      |
| 10-25 trials     | Learning rate and β₁    |
| 25+ trials       | Learning rate, β₁, and ε |
| Substantially more | All parameters (including β₂) |

Sources: [README.md:1649-1660](README.md:1649-1660)

## Additional Considerations

### Training Stability

Some optimizers handle training instabilities better than others:
- Adam can sometimes handle instabilities that Momentum-based methods cannot
- If experiencing optimization difficulties, consider switching optimizers before adjusting other aspects
- Gradient clipping can be combined with optimizer choice to address instability issues

Sources: [README.md:1857-1859](README.md:1857-1859)

### Computational Requirements

Consider the computational impact of different optimizers:
- Adam requires more memory than SGD due to storing additional moment statistics
- On memory-constrained hardware, simpler optimizers may be preferred
- The memory usage increases with the number of parameters in the model

### Switching Optimizers

You may need to switch optimizers during project development:
- Start with a simpler optimizer for initial exploration
- Switch to a more sophisticated optimizer for final tuning
- When switching optimizers, expect to completely retune all hyperparameters

Sources: [README.md:173-177](README.md:173-177)

## Conditional Hyperparameters

Be aware that optimizers introduce conditional hyperparameters - parameters that only exist for certain values of other hyperparameters:

- When using SGD with momentum, the momentum coefficient is a conditional hyperparameter
- When using Adam, β₁, β₂, and ε are conditional hyperparameters

When comparing optimizers, don't assume hyperparameters with the same name are the same - for example, the learning rate range for SGD is typically very different from the learning rate range for Adam.

Sources: [README.md:674-686](README.md:674-686)

---

# Page: Batch Size Configuration

# Batch Size Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to configure batch size for deep learning models to optimize training efficiency. Unlike many hyperparameters that directly affect model performance, batch size primarily impacts training speed and resource consumption. This guide covers how to determine appropriate batch sizes, understand their impact on training dynamics, and implement practical batch size strategies for your projects.

For related topics on configuring your initial model setup, see [Model Architecture Selection](#2.1) and [Optimizer Selection](#2.2).

Sources: [README.md:187-196]()

## Batch Size Fundamentals

The batch size determines how many training examples are processed together in a single forward/backward pass during model training. While it's often discussed as a hyperparameter, its role is distinct from parameters that directly tune validation performance.

Key impacts of batch size:
- Training speed and throughput
- Memory usage and hardware requirements
- Training stability
- Interaction with other hyperparameters

### Batch Size in Training Pipeline

```mermaid
flowchart LR
    data["Training Dataset"] --> |"Batching Process"| batches["Batched Examples (Size=N)"]
    batches --> |"Forward Pass"| loss["Loss Computation"]
    loss --> |"Backward Pass"| grads["Gradient Computation"]
    grads --> |"Update Step"| params["Parameter Update"]
    
    subgraph effects["Batch Size Effects"]
        direction TB
        throughput["Training Throughput"]
        memory["Memory Requirements"]
        steps["Total Steps Required"]
        stability["Optimization Stability"]
    end
    
    batches -.-> effects
```

Sources: [README.md:194-204]()

## Determining Feasible Batch Sizes

### Hardware Limitations

For any model and optimizer combination, hardware constraints (primarily accelerator memory) will limit the maximum possible batch size. Instead of trying to calculate this theoretically, it's more practical to test empirically.

### Finding Maximum Feasible Batch Size

```mermaid
flowchart TD
    start["Start: Batch Size Selection"] --> test["Test Batch Sizes
    (Powers of 2: 64, 128, 256, etc.)"]
    test --> measure["Measure Training Throughput
    = Examples processed per second"]
    measure --> bottleneck{"Throughput Scaling
    as Expected?"}
    
    bottleneck -->|"No"| diagnose["Diagnose Pipeline Bottlenecks
    (I/O, Synchronization, etc.)"]
    diagnose --> fix["Fix Bottlenecks"] --> test
    
    bottleneck -->|"Yes"| memory{"Hits Memory
    Limits?"}
    memory -->|"No"| increase["Increase Batch Size"] --> test
    memory -->|"Yes"| finalize["Use Largest Feasible Batch Size"]
```

For each batch size, calculate:
* Training throughput = Number of examples processed per second
* Time per step = Batch size / Training throughput

When accelerators are properly utilized, doubling the batch size should approximately double the training throughput. If this relationship breaks down, it indicates bottlenecks in your training pipeline.

Sources: [README.md:217-256]()

## Batch Size and Training Efficiency

### Perfect Scaling and Critical Batch Size

```mermaid
graph TD
    batchSize["Batch Size"] --> perfectRegion["Perfect Scaling Region"]
    batchSize --> diminishingRegion["Diminishing Returns Region"]
    
    perfectRegion --> perfectEffect["2× Batch Size = ½ Steps Required"]
    diminishingRegion --> diminishingEffect["2× Batch Size > ½ Steps Required"]
    
    subgraph boundary["Transition Point"]
        criticalSize["Critical Batch Size"]
    end
    
    perfectRegion --- boundary
    boundary --- diminishingRegion
    
    perfectEffect --> trainingTime["Training Time"]
    diminishingEffect --> trainingTime
```

When all hyperparameters are properly tuned, increasing the batch size typically allows you to reach the same performance in fewer steps:

* In the **perfect scaling region**: Doubling batch size reduces required steps by half
* At the **critical batch size**: The ideal trade-off point for training efficiency
* In the **diminishing returns region**: Larger batches provide progressively smaller benefits

The batch size that minimizes training time is typically the largest batch size that still provides meaningful reduction in training steps needed.

Sources: [README.md:260-307]()

## Resource Consumption Analysis

When evaluating total resource usage with different batch sizes:

```
Resource consumption = (Resource consumption per step) × (Total number of steps)
```

Increasing batch size affects both terms in this equation:
* Larger batches typically increase resources per step
* But they may decrease total steps needed

Depending on your specific hardware configuration, increasing batch size could:
* **Decrease** resource consumption (if per-step increase is outweighed by step reduction)
* **Not change** resource consumption (if effects balance out)
* **Increase** resource consumption (if per-step resource usage grows significantly)

This analysis should consider both upfront costs (hardware, pipeline changes) and ongoing usage costs (compute billing, electricity).

Sources: [README.md:311-355]()

## Hyperparameter Interactions

### Re-tuning Requirements

```mermaid
flowchart TD
    batchChange["Change Batch Size"] --> retune["Re-tune Hyperparameters"]
    
    retune --> optimizer["Optimizer Hyperparameters"]
    retune --> regularization["Regularization Hyperparameters"]
    retune --> schedule["Learning Rate Schedule"]
    
    optimizer --> learningRate["Learning Rate"]
    optimizer --> momentum["Momentum"]
    optimizer --> beta["Adam β Parameters"]
    
    regularization --> weightDecay["Weight Decay"]
    regularization --> dropout["Dropout Rate"]
    
    schedule --> steps["Total Training Steps"]
    schedule --> warmup["Warmup Period"]
```

The optimal values of most hyperparameters are sensitive to the batch size. When changing batch size, you typically need to re-tune:

1. **Optimizer hyperparameters**: Especially learning rate, which often scales with batch size
2. **Regularization hyperparameters**: Smaller batches introduce more noise that has a regularizing effect
3. **Training duration**: Number of steps and learning rate schedules

This interdependence is critical - a fair comparison between different batch sizes requires re-tuning these parameters for each configuration.

Sources: [README.md:360-373]()

## Batch Normalization Considerations

Batch normalization requires special attention when changing batch size:

* In multi-device settings, batch norm statistics differ on each device unless synchronized
* Research suggests calculating normalization statistics using ~64 examples works well in practice (Ghost Batch Norm)
* Consider decoupling the batch size used for gradient computation from the batch size for batch norm statistics

The implementation of batch normalization becomes particularly important in distributed training environments, where synchronization of statistics is necessary for stable training.

Sources: [README.md:377-387]()

## Practical Implementation Strategy

### Decision Process

When selecting a batch size for your project:

1. **Determine hardware constraints**: Find the maximum batch size supported by your hardware
2. **Evaluate training throughput**: Ensure batch size increases translate to improved throughput
3. **Assess scaling behavior**: Determine if you're in the perfect scaling region or diminishing returns
4. **Consider development cycle**: Larger batch sizes can reduce iteration time for hyperparameter tuning
5. **Re-tune all related hyperparameters**: After selecting a batch size, tune other parameters appropriately

### Common Pitfalls

* **Gradient accumulation**: While it simulates a larger batch size, it doesn't provide throughput benefits
* **Fixed hyperparameters**: Failing to re-tune when changing batch size leads to unfair comparisons
* **Ignoring batch norm**: Not properly handling batch normalization in distributed settings
* **Premature optimization**: Spending too much time optimizing batch size before model architecture is stable

Sources: [README.md:187-389]()

## Why Not Tune Batch Size for Performance?

The batch size should not be treated as a tunable hyperparameter for validation set performance because:

1. With proper hyperparameter tuning, similar final performance should be attainable with any batch size
2. Smaller batch sizes introduce noise that can have a regularizing effect, but explicit regularization techniques are more controllable
3. The primary consideration for batch size should be training efficiency (speed and resource usage)

When all hyperparameters are well-tuned for each batch size configuration, batch size itself has minimal direct impact on the final model quality.

Sources: [README.md:204-213]()

---

# Page: Incremental Tuning Strategy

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

# Page: Exploration vs. Exploitation

# Exploration vs. Exploitation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the balance between exploration (gaining insights about the problem space) and exploitation (maximizing performance) in deep learning hyperparameter tuning. We cover why prioritizing exploration is critical, when to transition to exploitation, and how to effectively implement both approaches. For guidance on implementing these principles in specific experiments, see [Hyperparameter Classification](#3.2) and [Experiment Design](#3.3).

## Understanding the Balance

In hyperparameter tuning, there's a fundamental tension between two objectives:

1. **Exploration**: Understanding the problem space, learning about hyperparameter relationships
2. **Exploitation**: Directly optimizing for the best validation set performance

Despite what intuition might suggest, effective tuning involves spending most time on exploration (gaining insights) and relatively little on exploitation (maximizing metrics).

```mermaid
flowchart TD
    start([Begin Tuning Process]) --> initial["Set Initial Configuration"]
    initial --> explore["Exploration Phase"]
    
    subgraph exploration[Exploration Phase]
        insight["Gain Problem Insights"] --> classify["Classify Hyperparameters\n(Scientific/Nuisance/Fixed)"]
        classify --> design["Design Experiments"]
        design --> run["Run Trials"]
        run --> analyze["Analyze Results"]
        analyze --> refine["Refine Search Space"]
        refine --> insights["Extract Key Insights"]
        insights --> next["Next Round"]
        next --> classify
    end
    
    explore --> decision{Sufficient\nUnderstanding?}
    decision -- No --> explore
    decision -- Yes --> exploit["Exploitation Phase"]
    
    subgraph exploitation[Exploitation Phase]
        bayesian["Bayesian Optimization"] --> final["Final Tuning"]
        final --> select["Select Best Model"]
    end
    
    exploit --> deploy([Deploy Model])
```

Sources: [README.md:485-495]()

## Why Prioritize Exploration

Prioritizing insight over short-term performance gains helps:

1. **Avoid unnecessary complexity**: Prevent launching changes that happened to be in well-performing runs by historical accident
2. **Identify critical hyperparameters**: Determine which parameters most affect validation error
3. **Understand interactions**: Identify which hyperparameters interact strongly and need to be tuned together
4. **Develop intuition**: Recognize when hyperparameters can be fixed in future experiments
5. **Guide feature selection**: Suggest new features to try based on observed behavior
6. **Eliminate unhelpful features**: Identify features that don't help and can be removed
7. **Recognize diminishing returns**: Know when improvements from tuning have likely saturated
8. **Optimize efficiency**: Narrow search spaces around optimal values for more efficient tuning

```mermaid
graph TD
    E["Exploration Benefits"] --> A["Avoid Unnecessary\nChanges"]
    E --> B["Identify Key\nHyperparameters"]
    E --> C["Understand\nParameter Interactions"]
    E --> D["Guide Feature\nSelection"]
    E --> F["Remove Unhelpful\nFeatures"]
    E --> G["Detect Diminishing\nReturns"]
    E --> H["Narrow Search\nSpace"]
    
    A --> Z["Better Final Model"]
    B --> Z
    C --> Z
    D --> Z
    F --> Z
    G --> Z
    H --> Z
```

Sources: [README.md:496-515]()

## Exploration Techniques

Effective exploration involves several key techniques:

### 1. Hyperparameter Classification

During exploration, hyperparameters are classified into three categories:

- **Scientific hyperparameters**: Parameters being investigated in the current experiment
- **Nuisance hyperparameters**: Parameters that need optimization to fairly compare scientific hyperparameters
- **Fixed hyperparameters**: Parameters held constant during the experiment

This classification helps focus experiments and interpret results correctly.

### 2. Visualization Tools

Key tools for effective exploration include:

#### Hyperparameter Axis Plots

These plots show validation performance against a single hyperparameter value, revealing:
- Whether search space boundaries need adjustment
- Sensitivity to specific parameters
- Regions of instability

#### Isolation Plots

These specialized plots show performance after "optimizing away" nuisance hyperparameters, allowing fair comparison between different values of scientific hyperparameters.

#### Training Curves Analysis

Examining training and validation error over time helps identify:
- Overfitting issues
- Training instabilities
- Whether models have converged
- High step-to-step variance

```mermaid
graph TD
    vis["Visualization\nTechniques"] --> axis["Hyperparameter\nAxis Plots"]
    vis --> iso["Isolation\nPlots"]
    vis --> train["Training\nCurves"]
    
    axis --> detect1["Detect Bad\nSearch Boundaries"]
    axis --> detect2["Identify Parameter\nSensitivity"]
    
    iso --> compare["Fair Scientific HP\nComparisons"]
    
    train --> find1["Find Overfitting"]
    train --> find2["Detect Instability"]
    train --> find3["Check Convergence"]
    
    subgraph decisions[Key Decisions]
        d1["Expand Search Space?"]
        d2["Change Regularization?"]
        d3["Increase Training Time?"]
        d4["Fix Training Issues?"]
    end
    
    detect1 --> d1
    detect2 --> d2
    find1 --> d2
    find2 --> d4
    find3 --> d3
```

Sources: [README.md:845-868](), [README.md:996-1008](), [README.md:902-918]()

### 3. Search Algorithm Selection

During exploration, quasi-random search is preferred over Bayesian optimization because it:

- Allows changing the tuning objective in post-hoc analysis
- Provides consistent, reproducible behavior
- Enables uniform exploration of the search space
- Works well with parallel trial execution
- Makes identifying search space boundary issues easier

Sources: [README.md:1663-1734]()

## Transitioning to Exploitation

After sufficient exploration, the focus shifts to exploitation - maximizing performance based on accumulated insights.

### When to Transition

It's time to transition when:

1. You have a refined search space containing the region around the best observed trial
2. The search space has been adequately sampled
3. You've identified the essential hyperparameters
4. Your priority shifts from learning about the problem to producing the best possible model

### The Exploitation Phase

During exploitation:

1. **Use Bayesian optimization**: Advanced algorithms efficiently find optimal configurations
2. **Focus on refined search space**: Target promising regions identified during exploration
3. **Handle divergent points**: Use tools that properly handle trials that diverge or produce NaNs
4. **Consider final evaluation**: This may be the time to check performance on the test set

```mermaid
flowchart LR
    subgraph "Exploration Phase"
        e1["Quasi-Random Search"]
        e2["Wide Search Space"]
        e3["Multiple Goals"]
        e4["Focus on Insights"]
    end
    
    subgraph "Exploitation Phase"
        x1["Bayesian Optimization"]
        x2["Refined Search Space"]
        x3["Single Goal"]
        x4["Focus on Performance"]
    end
    
    Exploration --> trans["Transition Criteria:\n- Refined Search Space\n- Adequate Sampling\n- Essential HPs Identified\n- Priority Shift to Performance"]
    
    trans --> Exploitation
```

Sources: [README.md:1111-1147]()

## Practical Implementation

When implementing the exploration-exploitation approach:

1. **Start with exploration**:
   - Run diverse experiments with wide search spaces
   - Focus on understanding hyperparameter relationships
   - Use quasi-random search for uniform coverage
   - Analyze results thoroughly beyond validation metrics

2. **Extract insights systematically**:
   - Document findings about hyperparameter relationships
   - Identify which parameters can be fixed vs. which need tuning
   - Refine search spaces based on observations
   - Correct issues before comparing scientific hyperparameters

3. **Transition to exploitation strategically**:
   - Move to Bayesian optimization once search space is refined
   - Focus resources on the most promising regions
   - Run longer, more resource-intensive trials
   - Prioritize validation performance over gaining additional insights

4. **Finalize with the best configuration**:
   - Select the best model from exploitation phase
   - Consider final evaluation on test data
   - Document the entire process for reproducibility

Sources: [README.md:485-516](), [README.md:1111-1147]()

## Summary

Effective hyperparameter tuning requires balancing exploration (gaining insights) and exploitation (maximizing performance). By spending the majority of time on exploration before transitioning to exploitation, you can achieve better final results while avoiding unnecessary complexity in your model. This approach leads to better generalization, more efficient tuning, and a deeper understanding of your model's behavior.

Sources: [README.md:485-516](), [README.md:1111-1147]()

---

# Page: Hyperparameter Classification

# Hyperparameter Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the framework for classifying hyperparameters in deep learning tuning experiments. Understanding how to categorize hyperparameters is critical for designing effective experiments that yield meaningful insights while managing computational resources efficiently. For information about the overall tuning strategy, see [Incremental Tuning Strategy](#3).

## Purpose of Hyperparameter Classification

When designing machine learning experiments, we need a systematic way to determine which hyperparameters to vary, which to optimize, and which to keep fixed. The hyperparameter classification system provides this framework by dividing hyperparameters into three distinct categories based on the experimental goal. This classification enables:

1. Clear definition of experimental scope
2. Fair comparison between different model configurations
3. Efficient use of computational resources
4. More interpretable experimental results

Sources: [README.md:543-566](README.md:543-566)

## Types of Hyperparameters

The tuning playbook defines three primary categories of hyperparameters:

### Diagram: Hyperparameter Classification System

```mermaid
graph TD
    A["Hyperparameters"] --> B["Scientific Hyperparameters"]
    A --> C["Nuisance Hyperparameters"]
    A --> D["Fixed Hyperparameters"]
    
    B -->|"Parameters under investigation"| B1["Example: Model Architecture"]
    B -->|"Parameters under investigation"| B2["Example: Optimizer Choice"]
    B -->|"Parameters under investigation"| B3["Example: Regularization Method"]
    
    C -->|"Must be optimized for fair comparison"| C1["Example: Learning Rate"]
    C -->|"Must be optimized for fair comparison"| C2["Example: Weight Decay"]
    C -->|"Must be optimized for fair comparison"| C3["Example: β1, β2 in Adam"]
    
    D -->|"Held constant during experiments"| D1["Example: Batch Size"]
    D -->|"Held constant during experiments"| D2["Example: Input Preprocessing"]
    D -->|"Held constant during experiments"| D3["Example: Random Seed"]
```

Sources: [README.md:548-560](README.md:548-560)

### Scientific Hyperparameters

Scientific hyperparameters are those whose effects on the model's performance we're specifically trying to measure or understand in a given experiment.

- **Definition**: The parameters under investigation in the current experiment
- **Role**: The primary focus of the experimental analysis
- **Example**: When comparing different model architectures, the "number of layers" would be a scientific hyperparameter

Sources: [README.md:548-549](README.md:548-549), [README.md:567-579](README.md:567-579)

### Nuisance Hyperparameters

Nuisance hyperparameters need to be optimized for each value of the scientific hyperparameters to ensure fair comparisons.

- **Definition**: Parameters that must be tuned to fairly compare different values of scientific hyperparameters
- **Role**: Without properly tuning these, we can't make valid comparisons between different settings of scientific hyperparameters
- **Example**: The learning rate is often a nuisance hyperparameter since different architectures may require different learning rates to perform optimally

Sources: [README.md:550-551](README.md:550-551), [README.md:570-572](README.md:570-572)

### Fixed Hyperparameters

Fixed hyperparameters are kept constant throughout the experiment, regardless of the values of scientific or nuisance hyperparameters.

- **Definition**: Parameters whose values are fixed during the current round of experiments
- **Role**: Simplify experiments by reducing the search space
- **Example**: Batch size is often fixed for a set of experiments
- **Trade-off**: Fixing a hyperparameter creates caveats for any conclusions drawn from the experiment

Sources: [README.md:552-565](README.md:552-565)

### Conditional Hyperparameters

A special category that crosses the three main types:

- **Definition**: Hyperparameters that only exist for certain values of other hyperparameters
- **Example**: Dropout rate only exists when using dropout; β1 and β2 only exist when using Adam optimizer
- **Consideration**: Two conditional hyperparameters with the same name (e.g., learning rate for different optimizers) should be treated as different hyperparameters, as their optimal values may differ significantly

Sources: [README.md:669-686](README.md:669-686)

## Classification Principles

### Hyperparameter Classification is Goal-Dependent

The key principle of hyperparameter classification is that a hyperparameter's category is not inherent to the parameter itself but depends on the experimental goal.

### Diagram: Goal-Dependent Classification

```mermaid
flowchart LR
    A["Activation Function"] --> B["Goal 1: Compare Activations"]
    A --> C["Goal 2: Compare Model Depths"]
    A --> D["Goal 3: Test BatchNorm"]
    
    B --> B1["Scientific Hyperparameter"]
    C --> C1["Nuisance Hyperparameter"]
    D --> D1["Fixed Hyperparameter"]
    
    subgraph Example1["Example: ReLU vs. Tanh"]
        B1
    end
    
    subgraph Example2["Example: Optimized for each depth"]
        C1
    end
    
    subgraph Example3["Example: Fixed to ReLU for all tests"]
        D1
    end
```

Sources: [README.md:580-588](README.md:580-588)

For example, the activation function could be:
- A **scientific hyperparameter** when investigating which activation function works best
- A **nuisance hyperparameter** when comparing different model depths and the activation function needs optimization for each depth
- A **fixed hyperparameter** when evaluating the effect of adding batch normalization with a standardized activation function

Sources: [README.md:580-588](README.md:580-588)

## Classification Process

The process of classifying hyperparameters follows a systematic approach:

### Diagram: Hyperparameter Classification Process

```mermaid
flowchart TD
    A["1. Start: Define Experimental Goal"] --> B["2. Identify Scientific Hyperparameters"]
    B --> C["3. Consider All Other Parameters as Nuisance Initially"]
    C --> D{"4. For Each Nuisance Parameter\nAsk: Should it be Fixed?"}
    D -->|"Low interaction with scientific parameters"| E["Convert to Fixed"]
    D -->|"High computational cost to tune"| E
    D -->|"Strong prior knowledge about optimal value"| E
    D -->|"Otherwise"| F["Keep as Nuisance"]
    E --> G["5. Final Classification"]
    F --> G
    G --> H["Scientific Parameters"]
    G --> I["Nuisance Parameters"]
    G --> J["Fixed Parameters"]
```

Sources: [README.md:589-617](README.md:589-617)

### Steps in Detail

1. **Identify scientific hyperparameters** based on the experimental goal
2. **Initially consider all other hyperparameters as nuisance hyperparameters**
3. **Convert some nuisance hyperparameters to fixed hyperparameters** based on:
   - How strongly they interact with scientific hyperparameters
   - Resource constraints and computational costs
   - Prior knowledge about their optimal values
   - The impact of caveats introduced by fixing them

Sources: [README.md:589-617](README.md:589-617)

## Common Classification Guidelines

While classification depends on the experimental goal, certain hyperparameters tend to fall into specific categories:

### Optimizer Hyperparameters

- **Learning rate, momentum, Adam's β1, β2, ε**: Usually nuisance hyperparameters
  - Reasoning: These parameters strongly interact with other changes and need to be tuned separately for fair comparisons
  - Exception: May be fixed when there's strong evidence they don't interact with scientific parameters

Sources: [README.md:624-639](README.md:624-639)

### Choice of Optimizer

- Usually a scientific or fixed hyperparameter
  - Scientific when: Comparing different optimizers is the goal
  - Fixed when: Prior experiments show the best optimizer isn't sensitive to current scientific hyperparameters

Sources: [README.md:640-652](README.md:640-652)

### Regularization Hyperparameters

- **Regularization technique** (e.g., dropout vs. no dropout): Scientific or fixed
- **Regularization strength** (e.g., dropout rate, weight decay coefficient): Usually nuisance

Sources: [README.md:653-661](README.md:653-661)

### Architectural Hyperparameters

- Often scientific or fixed hyperparameters
- Reasoning: Architecture changes affect serving and training costs, latency, and memory requirements

Sources: [README.md:662-667](README.md:662-667)

### Diagram: Typical Hyperparameter Classifications

```mermaid
graph TB
    subgraph scientific["Scientific Hyperparameters"]
        s1["Model Architecture Type"]
        s2["Activation Function Choice"]
        s3["Optimizer Selection"]
        s4["Regularization Technique"]
    end
    
    subgraph nuisance["Nuisance Hyperparameters"]
        n1["Learning Rate"]
        n2["Momentum"]
        n3["Adam Parameters (β1, β2, ε)"]
        n4["Weight Decay Strength"]
        n5["Dropout Rate"]
    end
    
    subgraph fixed["Fixed Hyperparameters"]
        f1["Batch Size"]
        f2["Input Preprocessing"]
        f3["Random Seed"]
        f4["Data Augmentation"]
    end
    
    classDef box fill:none,stroke:#333,stroke-width:1px;
    class scientific,nuisance,fixed box;
```

Sources: [README.md:618-667](README.md:618-667)

## Application in Experiment Design

Once hyperparameters are classified, this classification guides how experiments are designed:

### Diagram: Using Classification in Experiment Design

```mermaid
flowchart TD
    A["Hyperparameter Classification"] --> B["Scientific HPs: Define experiment variants"]
    A --> C["Nuisance HPs: Optimize for each scientific HP value"]
    A --> D["Fixed HPs: Keep constant across all experiments"]
    
    B --> E["Create separate studies or\nuniform sampling of scientific HPs"]
    C --> F["Use optimization algorithm\n(e.g., quasi-random search)\nto tune nuisance HPs"]
    D --> G["Set fixed values based on\nprior knowledge or simplicity"]
    
    E --> H["Compare best results\nafter optimizing nuisance HPs"]
    F --> H
    G --> H
```

Sources: [README.md:690-729](README.md:690-729)

### Creating Studies

1. **For each configuration of scientific hyperparameters**:
   - Create a separate study that tunes over the nuisance hyperparameters
   - Or include scientific parameters in the same search space with uniform sampling

2. **For nuisance hyperparameters**:
   - Use optimization algorithms (preferably quasi-random search during exploration)
   - Ensure search space is large enough but not too large

3. **Balance three key factors**:
   - Comparing enough values of scientific hyperparameters
   - Tuning nuisance hyperparameters over a large enough search space
   - Sampling the search space of nuisance hyperparameters densely enough

Sources: [README.md:690-797](README.md:690-797)

## Example Application

### Comparing Different Optimizers

If your goal is to determine which optimizer (Adam vs. Nesterov Momentum) produces the lowest validation error:

- **Scientific Hyperparameter**: optimizer (Adam or Nesterov Momentum)
- **Nuisance Hyperparameters**: 
  - For Adam: learning_rate, beta1, beta2, epsilon
  - For Nesterov: learning_rate, momentum
- **Fixed Hyperparameters**: batch size, model architecture, etc.

**Experiment Design**:
1. Create two studies, one for each optimizer
2. In each study, optimize the respective nuisance parameters
3. Compare the best result from each study

Sources: [README.md:716-722](README.md:716-722)

## Conclusion

Proper classification of hyperparameters is a foundational step in designing effective machine learning experiments. By carefully identifying which hyperparameters are scientific, nuisance, and fixed, you can:

1. Focus your experimentation on the right questions
2. Make valid comparisons between different model configurations
3. Use computational resources efficiently
4. Draw reliable conclusions with appropriate caveats

Remember that classification is not fixed but depends on your experimental goals and may change as your understanding of the problem evolves.

Sources: [README.md:543-686](README.md:543-686)

---

# Page: Experiment Design

# Experiment Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides guidance on how to effectively design experiments for tuning deep learning models. It focuses on systematically organizing hyperparameter tuning experiments to maximize scientific insight while efficiently using computational resources. For information on analyzing experimental results, see [Result Analysis and Visualization](#4).

## Purpose of Experiment Design

Experiment design is a critical component of the incremental tuning strategy, bridging the gap between setting goals for model improvement and analyzing the results. Well-designed experiments allow us to:

1. Make fair comparisons between different model configurations
2. Efficiently explore the hyperparameter space
3. Draw valid scientific conclusions about what changes are beneficial
4. Avoid wasting computational resources on uninformative experiments

The following diagram illustrates where experiment design fits in the overall tuning process:

```mermaid
flowchart TB
    subgraph "Incremental Tuning Strategy"
        A["Define Goal for Next Round"] --> B["Design Experiments"]
        B --> C["Run Experiments"]
        C --> D["Analyze Results"]
        D --> E["Adopt Changes?"]
        E -->|"Yes"| F["Update Configuration"]
        E -->|"No"| A
        F --> A
    end
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:474-483]()

## Hyperparameter Classification

Before designing experiments, we must classify all hyperparameters into one of three categories based on their role in the current experiment:

```mermaid
classDiagram
    class "Hyperparameter" {
        +name
        +value range
        +interactions
    }
    
    "Hyperparameter" <|-- "Scientific HP"
    "Hyperparameter" <|-- "Nuisance HP" 
    "Hyperparameter" <|-- "Fixed HP"
    
    class "Scientific HP" {
        +Under investigation
        +Primary focus of experiment
    }
    
    class "Nuisance HP" {
        +Must be optimized for fair comparison
        +Different optimal values for each scientific HP
    }
    
    class "Fixed HP" {
        +Held constant during experiment
        +Introduces caveats to conclusions
    }
    
    "Scientific HP" -- "Nuisance HP" : interacts with
```

### Scientific Hyperparameters

Scientific hyperparameters are those whose effect on model performance we're investigating in the current experiment. They are the primary focus of our experimentation.

**Examples:**
- Number of model layers when investigating model depth
- Activation function when comparing ReLU vs tanh
- Weight decay when determining if it helps performance

### Nuisance Hyperparameters

Nuisance hyperparameters need to be optimized separately for each value of the scientific hyperparameters to make fair comparisons. They often interact strongly with the scientific hyperparameters.

**Examples:**
- Learning rate (almost always a nuisance parameter)
- Optimizer hyperparameters (momentum, Adam's β₁, β₂)
- Regularization strengths

### Fixed Hyperparameters

Fixed hyperparameters have their values held constant during the experiment. By fixing a hyperparameter, we accept that our conclusions might only be valid for that specific value.

**Examples:**
- Batch size (often fixed due to hardware constraints)
- Input preprocessing methods
- Number of training steps

Sources: [README.md:542-622]()

## Conditional Hyperparameters

Some hyperparameters only exist for specific values of other hyperparameters. These are called conditional hyperparameters.

```mermaid
flowchart TD
    optimizer["optimizer"]
    adam["optimizer = Adam"]
    sgd["optimizer = SGD+Momentum"]
    
    optimizer --> adam
    optimizer --> sgd
    
    adam --> adam_lr["learning_rate"]
    adam --> beta1["beta1"]
    adam --> beta2["beta2"]
    adam --> epsilon["epsilon"]
    
    sgd --> sgd_lr["learning_rate"]
    sgd --> momentum["momentum"]

    classDef hp stroke:#333,stroke-width:1px;
    class optimizer,adam,sgd,adam_lr,beta1,beta2,epsilon,sgd_lr,momentum hp;
```

**Important note:** The same parameter name (like "learning_rate") may represent completely different hyperparameters across conditional branches. For example, the optimal learning rate for Adam is typically orders of magnitude different from the optimal learning rate for SGD with momentum.

Sources: [README.md:669-686]()

## Creating Experimental Studies

To run experiments, we need to create one or more "studies" that define which hyperparameter configurations to run. A study specifies:

1. The hyperparameters to vary
2. The search space (possible values) for each hyperparameter
3. The number of trials to run
4. The search algorithm to use

### Single Scientific Value Studies

The most straightforward approach is to create separate studies for each value of the scientific hyperparameters:

```mermaid
flowchart LR
    subgraph "Scientific HP = Value 1"
        study1["Study 1"]
        study1 --> tune1["Tune nuisance HPs"]
        tune1 --> best1["Best trial"]
    end
    
    subgraph "Scientific HP = Value 2"
        study2["Study 2"]
        study2 --> tune2["Tune nuisance HPs"]
        tune2 --> best2["Best trial"]
    end
    
    compare{{"Compare best trials"}}
    best1 --> compare
    best2 --> compare
    compare --> conclusion["Scientific conclusion"]
```

For example, if investigating whether Adam or SGD+Momentum is better:
1. Create Study 1 with optimizer=Adam, tuning {learning_rate, beta1, beta2, epsilon}
2. Create Study 2 with optimizer=SGD+Momentum, tuning {learning_rate, momentum}
3. Compare the best trial from each study

### Multiple Scientific Values Study

When exploring many values of a scientific hyperparameter, it might be impractical to create separate studies. In this case, we can include both scientific and nuisance hyperparameters in a single study:

```mermaid
flowchart TB
    study["Single Study"]
    study --> search["Search over scientific AND nuisance HPs"]
    search --> trials["Many trials"]
    trials --> group["Group by scientific HP values"]
    group --> best["Find best trial for each value"]
    best --> compare["Compare best trials"]
```

This approach works best with quasi-random search to ensure uniform exploration of the scientific hyperparameters.

Sources: [README.md:690-750]()

## Balancing Resources and Insight

When designing experiments, we need to balance three competing factors with our limited computational budget:

```mermaid
flowchart TD
    budget(("Computational Budget"))
    budget --> scientific["1. Compare enough scientific HP values"]
    budget --> space["2. Search space large enough"]
    budget --> density["3. Sample search space densely enough"]
    
    scientific --> insight["Scientific Insight"]
    space --> fairness["Fair Comparison"]
    density --> confidence["Confidence in Results"]
    
    insight --> quality["Experiment Quality"]
    fairness --> quality
    confidence --> quality
```

### 1. Scientific Hyperparameter Coverage

Comparing more values of the scientific hyperparameters provides broader insights, but requires more studies or a larger single study.

### 2. Search Space Size

The search space for nuisance hyperparameters should be large enough to include the optimal values for each scientific hyperparameter configuration. Too narrow a search space leads to unfair comparisons.

### 3. Sampling Density

The search space must be sampled densely enough to have confidence that good hyperparameter values will be found. Insufficient sampling can lead to misleading conclusions if some configurations get "luckier" with the sampling.

Sources: [README.md:754-798]()

## Practical Experiment Design Process

Here's a step-by-step approach to designing an experiment:

1. **Define the experimental goal**
   - What specific question are you trying to answer?
   - What would success look like?

2. **Identify hyperparameter types**
   - Scientific: What you're investigating
   - Nuisance: Parameters that interact with scientific parameters and need optimization
   - Fixed: Parameters to keep constant

3. **Choose study structure**
   - Separate studies for each scientific value, or
   - Single study with both scientific and nuisance parameters

4. **Define search spaces**
   - For scientific HPs: Values to compare
   - For nuisance HPs: Ranges wide enough to find optimal values

5. **Determine computational budget**
   - Allocate trials between scientific HP values
   - Ensure sufficient sampling of nuisance parameters

6. **Select search algorithm**
   - Quasi-random search is recommended during exploration
   - Bayesian optimization for final fine-tuning

7. **Execute and monitor**
   - Check for problems like boundary issues or excessive failed trials
   - Adjust the design if necessary

```mermaid
stateDiagram-v2
    [*] --> DefineGoal: "Define Experimental Goal"
    DefineGoal --> ClassifyHPs: "Classify Hyperparameters"
    ClassifyHPs --> ChooseStructure: "Choose Study Structure"
    ChooseStructure --> DefineSearchSpace: "Define Search Spaces"
    DefineSearchSpace --> AllocateBudget: "Allocate Computational Budget"
    AllocateBudget --> SelectAlgorithm: "Select Search Algorithm"
    SelectAlgorithm --> ExecuteMonitor: "Execute and Monitor"
    ExecuteMonitor --> AnalyzeResults: "Analyze Results"
    AnalyzeResults --> [*]
    
    ExecuteMonitor --> AdjustDesign: "Adjust Experiment Design"
    AdjustDesign --> ExecuteMonitor
```

Sources: [README.md:534-798]()

## Search Algorithm Selection

During the exploration phase, quasi-random search is recommended over more sophisticated algorithms like Bayesian optimization for several reasons:

1. **Post-hoc analysis flexibility**: Non-adaptive sampling allows changing the evaluation metric after experiments are complete
2. **Reproducibility**: Consistent, statistically reproducible behavior
3. **Easier interpretation**: Uniform exploration makes it easier to identify search space issues
4. **Parallelism**: Works equally well whether trials run in parallel or sequentially
5. **Robustness**: Handles infeasible points more reliably than some advanced algorithms

For the final tuning phase after exploration concludes, Bayesian optimization is recommended to efficiently find the best configuration within the refined search space.

Sources: [README.md:1665-1749]()

## Example Experiment Design

Here's an example of designing an experiment to determine whether adding dropout helps model performance:

```mermaid
flowchart TB
    goal["Goal: Determine if dropout improves validation error"]
    
    subgraph "Step 1: Classify Hyperparameters"
        scientific["Scientific HP: dropout_enabled (True/False)"]
        nuisance["Nuisance HPs:
        - learning_rate
        - weight_decay
        - dropout_rate (when dropout_enabled=True)"]
        fixed["Fixed HPs:
        - batch_size
        - model_architecture
        - training_steps"]
    end
    
    subgraph "Step 2: Create Studies"
        study1["Study 1:
        dropout_enabled = False
        Tune: learning_rate, weight_decay"]
        
        study2["Study 2:
        dropout_enabled = True
        Tune: learning_rate, weight_decay, dropout_rate"]
    end
    
    subgraph "Step 3: Compare Results"
        compare["Compare best validation error from each study"]
    end
    
    goal --> scientific
    scientific --> study1
    scientific --> study2
    study1 --> compare
    study2 --> compare
```

Sources: [README.md:652-661]()

## Common Pitfalls in Experiment Design

### 1. Insufficient Search Space

When the best trial is at the boundary of your search space, it suggests the search space is too narrow and should be expanded.

```mermaid
flowchart LR
    subgraph "Bad Search Space"
        bad["
        learning_rate search space: [0.0001, 0.01]
        best trial has learning_rate = 0.01"]
    end
    
    subgraph "Good Search Space"
        good["
        learning_rate search space: [0.0001, 0.1]
        best trial has learning_rate = 0.03"]
    end
```

### 2. Too Few Trials

Insufficient sampling of the search space can lead to misleading conclusions. The necessary number of trials depends on:
- Number of nuisance hyperparameters
- Size of the search space
- Complexity of the objective function landscape

### 3. Unbalanced Resource Allocation

Spending too many resources on one aspect of experiment design (e.g., comparing many scientific HP values) at the expense of others (e.g., adequate nuisance HP tuning) can lead to invalid conclusions.

### 4. Forgetting Conditional Hyperparameters

When comparing options that introduce different sets of hyperparameters, ensure each set is properly tuned.

Sources: [README.md:843-898]()

## Conclusion

Effective experiment design is crucial for efficiently extracting scientific insights during the hyperparameter tuning process. By carefully classifying hyperparameters and structuring studies appropriately, you can make valid comparisons between different model configurations while efficiently using computational resources.

When in doubt, prioritize making fair comparisons through adequate tuning of nuisance hyperparameters over exploring more scientific hyperparameter values or using fewer computational resources.

Remember that experiment design is an iterative process—your first design might reveal issues that require adjustments to the search space or allocation of additional trials to certain configurations.

---

# Page: Result Analysis and Visualization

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

# Page: Isolation Plots

# Isolation Plots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/basic_isolation_plot.png](assets/basic_isolation_plot.png)
- [assets/validation_error_vs_num_trials.png](assets/validation_error_vs_num_trials.png)

</details>



Isolation plots are a specialized visualization technique used in the deep learning tuning process to evaluate the impact of specific hyperparameters on model performance. They serve as a critical tool for making fair comparisons between different values of scientific hyperparameters by "optimizing away" (or "optimizing over") the nuisance hyperparameters.

This document explains how to create, interpret, and use isolation plots to make evidence-based decisions about hyperparameter configurations and model changes. For information about other visualization techniques like training curves or search space visualization, see [Training Curves Analysis](#4.3) and [Search Space Visualization](#4.2).

## What Are Isolation Plots

An isolation plot is a specialized type of hyperparameter axis plot that shows model performance (typically validation error) as a function of a scientific hyperparameter while optimizing away the nuisance hyperparameters.

```mermaid
flowchart LR
    subgraph "Basic Hyperparameter Plot"
        A["Raw Trials"] --> B["Plot All Points"]
    end
    
    subgraph "Isolation Plot"
        C["Raw Trials"] --> D["Group by Scientific HP Value"]
        D --> E["Select Best Trial in Each Group"]
        E --> F["Plot Best Points Only"]
    end
```

Sources: [README.md:996-1036]()

The key difference between a basic hyperparameter plot and an isolation plot:
- A basic hyperparameter plot shows all trials
- An isolation plot shows only the best trial for each value of the scientific hyperparameter

This "optimization" of nuisance hyperparameters allows for fair, apples-to-apples comparisons between different values of the scientific hyperparameter under investigation.

## Creating Isolation Plots

Isolation plots are typically created after running a set of experiments that explore different combinations of a scientific hyperparameter and various nuisance hyperparameters.

```mermaid
flowchart TD
    A["Run Experiments with:
    - Scientific HP values
    - Nuisance HP values"] --> B["Collect Results"]
    
    B --> C["Group Trials by 
    Scientific HP Value"]
    
    C --> D["For Each Group, Select
    Trial with Best Performance"]
    
    D --> E["Plot:
    X-axis: Scientific HP Value
    Y-axis: Best Performance"]
    
    subgraph implementation["Practical Implementation"]
        F["For Continuous Scientific HPs:"]
        F --> G["1. Bucket X-axis Values"]
        G --> H["2. Find Best Trial in Each Bucket"]
        H --> I["3. Plot Best Trials Across Buckets"]
    end
```

Sources: [README.md:996-1036]()

### Process for Creating Isolation Plots

1. **Run experiments**: Conduct multiple trials with different values of the scientific hyperparameter and nuisance hyperparameters
2. **Group trials**: Organize trials by their scientific hyperparameter value
3. **Select best trials**: For each value of the scientific hyperparameter, identify the trial with the best performance
4. **Plot results**: Create a plot with the scientific hyperparameter on the x-axis and the performance metric on the y-axis

For continuous hyperparameters where exact values may not repeat, bucketing is used to group similar values together before selecting the best trial in each bucket.

## Interpreting Isolation Plots

Isolation plots help identify the optimal value of a scientific hyperparameter and determine whether a specific change to the model or training process is beneficial.

```mermaid
flowchart TD
    A["Isolation Plot"] --> B{"Is there a clear minimum/maximum?"}
    
    B -->|"Yes"| C["Identify Optimal Value"]
    B -->|"No"| D["Parameter May Have Minimal Impact"]
    
    A --> E{"Compare to Baseline"}
    E -->|"Better than baseline"| F["Consider Adopting Change"]
    E -->|"Not better than baseline"| G["Reject Change"]
    
    F --> H{"Is improvement significant\ncompared to trial variance?"}
    H -->|"Yes"| I["Adopt Change"]
    H -->|"No"| J["Consider Additional\nExperiments"]
```

Sources: [README.md:996-1036](), [README.md:1057-1111]()

When interpreting isolation plots:

1. **Identify optimal values**: Look for clear minima or maxima in the plot that indicate the best value for the scientific hyperparameter
2. **Compare to baseline**: Determine if the best value provides improvement over the baseline configuration
3. **Consider variance**: Assess whether the observed improvement exceeds the expected trial-to-trial variance

The ideal isolation plot shows a clear trend with an identifiable optimal value that performs significantly better than other values, including the baseline.

## Case Study: Weight Decay Optimization

One common application of isolation plots is determining the optimal value for regularization hyperparameters such as weight decay.

```mermaid
flowchart LR
    subgraph "Weight Decay Isolation Plot"
        A["Weight Decay = 0"] --> B["Weight Decay = 0.0001"]
        B --> C["Weight Decay = 0.001"] 
        C --> D["Weight Decay = 0.01"]
        D --> E["Weight Decay = 0.1"]
        
        A --- V1["Error: 23.8%"]
        B --- V2["Error: 23.4%"]
        C --- V3["Error: 23.1%"]
        D --- V4["Error: 23.5%"]
        E --- V5["Error: 24.2%"]
    end
    
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style V3 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:1003-1008]()

In this example:
- The isolation plot reveals that a weight decay value of 0.001 produces the best validation performance
- To determine whether weight decay should be used at all, we would compare the best point (0.001) against the baseline of no weight decay (0)
- If the improvement is significant compared to the trial variance, we would adopt weight decay with the optimal value

## Isolation Plots in the Tuning Workflow

Isolation plots play a specific role in the incremental tuning strategy, particularly during the analysis phase of each tuning cycle.

```mermaid
flowchart TD
    A["Define Goal for\nNext Round"] --> B["Design Experiments"]
    B --> C["Run Experiments"]
    C --> D["Analyze Results"]
    
    subgraph "Analysis Tools"
        E["Training Curves"] 
        F["Isolation Plots"]
        G["Search Space Visualization"]
    end
    
    D --- E
    D --- F
    D --- G
    
    D --> H{"Adopt Change?"}
    H -->|"Yes"| I["Update Configuration"]
    I --> A
    H -->|"No"| A
```

Sources: [README.md:474-483](), [README.md:996-1036]()

In the analysis phase, isolation plots help:

1. **Detect whether a change is useful**: By comparing the performance of different values of the scientific hyperparameter
2. **Make fair comparisons**: By eliminating confounding effects from nuisance hyperparameters
3. **Support evidence-based decisions**: By clearly visualizing the relationship between hyperparameter values and model performance

## Best Practices for Using Isolation Plots

To maximize the utility of isolation plots in your tuning process:

1. **Ensure adequate sampling**: Make sure you have enough trials for each value of the scientific hyperparameter to properly optimize the nuisance hyperparameters
2. **Check search space boundaries**: Verify that the optimal value is not at the boundary of your search space
3. **Consider trial variance**: When comparing two values, account for the expected trial-to-trial variance
4. **Bucket appropriately**: For continuous hyperparameters, choose bucket sizes that balance resolution with having enough trials per bucket
5. **Automate generation**: Set up your experiment tracking infrastructure to automatically generate isolation plots for each scientific hyperparameter

Sources: [README.md:996-1036](), [README.md:1037-1056]()

## Comparison with Other Visualization Techniques

Isolation plots are part of a broader set of visualization techniques used in the tuning process. Each technique serves a different purpose:

| Visualization Type | Primary Purpose | When to Use |
|---|---|---|
| Isolation Plots | Compare different values of a scientific hyperparameter | When determining if a change is beneficial |
| Basic Hyperparameter Axis Plots | Visualize distribution of trials across hyperparameter values | When checking search space boundaries |
| Training Curves | Detect overfitting, instability, or convergence issues | When examining training dynamics |
| Search Space Visualization | Understand high-dimensional search spaces | When optimizing multiple hyperparameters |

Sources: [README.md:996-1036](), [README.md:840-843]()

## Conclusion

Isolation plots are a powerful tool for making fair comparisons between different values of scientific hyperparameters. By optimizing away the nuisance hyperparameters, they help isolate the effect of the scientific hyperparameter being investigated, enabling evidence-based decisions about model modifications and hyperparameter configurations.

When properly created and interpreted, isolation plots can significantly enhance the efficiency and effectiveness of the incremental tuning strategy, leading to better performing models with less unnecessary complexity.

---

# Page: Search Space Visualization

# Search Space Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/bad_search_space.png](assets/bad_search_space.png)
- [assets/good_search_space.png](assets/good_search_space.png)

</details>



## Purpose and Scope

This document explains how to visualize and interpret hyperparameter search spaces during deep learning model tuning. Search space visualization helps identify whether hyperparameter search boundaries are appropriate, if enough points have been sampled, and how hyperparameter values relate to model performance. This page focuses specifically on techniques for visualizing search spaces; for information about visualizing the effects of specific hyperparameters once the search space is established, see [Isolation Plots](#4.1). For analyzing training dynamics over time, see [Training Curves Analysis](#4.3).

Sources: [README.md:843-880]()

## Search Space Visualization Overview

Search space visualization refers to techniques for plotting and analyzing the distribution of hyperparameter trials within their defined boundaries. These visualizations help answer critical questions during the tuning process:

1. Are search space boundaries adequate or too restrictive?
2. Has the search space been sampled sufficiently?
3. Which regions of the search space yield promising results?

The most common form of search space visualization is the **basic hyperparameter axis plot**, which shows the validation objective value versus one hyperparameter dimension.

```mermaid
flowchart TD
    A["Hyperparameter Trials"] --> B["Search Space Visualization"]
    B --> C["Basic Hyperparameter Axis Plots"]
    B --> D["Multi-dimensional Visualizations"]
    C --> E["Search Space Boundary Analysis"]
    C --> F["Performance Distribution Analysis"]
    D --> G["Hyperparameter Interaction Analysis"]
    E --> H["Decision: Expand/Contract Search Space"]
    F --> I["Decision: Run More Trials"]
    G --> J["Decision: Refine Search Strategy"]
```

Sources: [README.md:843-880](), [README.md:881-898]()

## Basic Hyperparameter Axis Plots

The most fundamental and widely used search space visualization is the **basic hyperparameter axis plot**. This visualization plots the validation objective value (y-axis) against a single hyperparameter (x-axis), with each point representing one trial.

```mermaid
graph LR
    subgraph "Basic Hyperparameter Axis Plot"
        A["X-axis: Hyperparameter Value"] --- B["Y-axis: Validation Objective"]
        C["Trial Points"] --- D["Infeasible Trials"]
        E["Search Space Boundaries"] --- F["Optimal Region"]
    end
    
    subgraph "Analysis Elements"
        G["Edge Clustering"] --- H["Performance Patterns"]
        I["Infeasible Region Detection"] --- J["Optimal Value Identification"]
    end
    
    A --> G
    B --> H
    C --> J
    D --> I
    E --> G
    F --> J
```

These plots provide immediate visual feedback about:

1. **Boundary adequacy**: When best-performing trials cluster at the edge of a boundary, it suggests the search space should be expanded in that direction.
2. **Infeasible regions**: Areas where trials fail or produce extremely poor results (marked as "infeasible").
3. **Performance patterns**: How validation performance varies with changes in the hyperparameter value.

Sources: [README.md:843-880]()

## Identifying Bad Search Space Boundaries

A critical use of search space visualization is identifying whether your current search space boundaries are appropriate. The following characteristics indicate problematic search space boundaries:

1. **Edge clustering**: The best-performing trials cluster at or near the boundary of the search space.
2. **Monotonic improvement**: Performance continues to improve as values approach a boundary.
3. **Truncated patterns**: Performance patterns appear truncated at boundaries.

```mermaid
graph TB
    subgraph "Bad Search Space Example"
        A1["Learning Rate"] --> B1["Error Rate"]
        C1["Best trials at boundary"] --> D1["Expand search space"]
    end
    
    subgraph "Good Search Space Example"
        A2["Learning Rate"] --> B2["Error Rate"]
        C2["Best trials away from boundary"] --> D2["Search space adequate"]
    end
    
    subgraph "Infeasible Region Example"
        A3["Learning Rate"] --> B3["Error Rate"]
        C3["Region with failed trials"] --> D3["Stability issue possible"]
    end
```

When the best points cluster towards the edge of a search space (in any dimension), the search space boundaries should be expanded until the best observed point is no longer close to the boundary. This ensures you don't miss potentially better configurations outside your current search range.

Sources: [README.md:843-880]()

## Search Space Sampling Density

Another important aspect to assess through search space visualization is whether you've sampled enough points to confidently identify optimal regions.

```mermaid
flowchart TD
    A["Analyze Sampling Density"] --> B{"Enough points in promising regions?"}
    B -- "No" --> C["Run more trials"]
    B -- "Yes" --> D["Proceed with analysis"]
    C --> E["Update visualization with new trials"]
    E --> B
    D --> F["Make tuning decisions"]
    
    subgraph "Sampling Density Indicators"
        G["Few isolated good points"]
        H["Dense coverage in promising regions"]
        I["Clear performance patterns"]
    end
    
    G --> B
    H --> B
    I --> B
```

Determining adequate sampling density is challenging and often requires judgment based on:

1. The complexity of the objective function landscape
2. The dimensionality of the search space
3. Resource constraints for running additional trials

While there's no universal rule for how many trials are sufficient, visualizing the current distribution helps develop intuition about whether more sampling is needed.

Sources: [README.md:881-898]()

## Detecting Infeasible Regions

Search space visualizations also help identify **infeasible regions** - areas where trials diverge, produce extremely poor results, or fail to run due to implementation constraints.

```mermaid
graph TD
    subgraph "Infeasible Region Detection"
        A["Plot failed/diverged trials"] --> B["Identify patterns in failures"]
        B --> C["Potential causes"]
        C --> D["Numerical instability"]
        C --> E["Memory limitations"]
        C --> F["Implementation constraints"]
        C --> G["Optimization issues"]
    end
    
    subgraph "Actions"
        H["Exclude infeasible regions"]
        I["Fix implementation issues"]
        J["Address stability problems"]
        K["Reparameterize search space"]
    end
    
    D --> J
    E --> I
    F --> H
    G --> J
    H --> K
```

When many trials in a particular region of the search space fail or produce extremely poor results:

1. This may indicate optimization issues such as training instability at higher learning rates
2. It could signal implementation constraints (like memory limitations)
3. It might suggest the need to reparameterize the search space to avoid sampling such points

Visualizing infeasible regions helps refine future search strategies and can highlight underlying problems in the training pipeline.

Sources: [README.md:843-880](), [README.md:825-831]()

## Multi-dimensional Visualizations

While basic hyperparameter axis plots visualize one dimension at a time, more advanced techniques can help visualize multi-dimensional relationships:

```mermaid
flowchart TD
    A["Multi-dimensional Visualization Techniques"] --> B["Pairwise Plots"]
    A --> C["Contour Plots"]
    A --> D["Parallel Coordinates"]
    A --> E["Dimensionality Reduction"]
    
    B --> F["Visualize 2D interactions"]
    C --> G["Show performance landscapes"]
    D --> H["Compare many dimensions"]
    E --> I["Project high-dimensions to 2D/3D"]
    
    subgraph "Example: Learning Rate vs Weight Decay"
        J["Learning Rate"] --- K["Weight Decay"]
        L["Performance Contours"] --- M["Optimal Region"]
    end
```

These advanced visualizations help identify:

1. **Hyperparameter interactions**: How different hyperparameters influence each other
2. **Complex patterns**: Non-linear relationships that aren't visible in single-dimension plots
3. **Parameter importance**: Which hyperparameters have the most significant impact on performance

Multi-dimensional visualizations are particularly valuable when tuning multiple interacting hyperparameters simultaneously.

Sources: [README.md:1036-1055]()

## Integration With Tuning Workflow

Search space visualization integrates into the incremental tuning workflow as a critical analysis and decision-making tool:

```mermaid
flowchart LR
    A["Run Experiments"] --> B["Collect Results"]
    B --> C["Create Search Space Visualizations"]
    C --> D["Analysis"]
    D --> E["Expand/Contract Search Space?"]
    D --> F["Run More Trials?"]
    D --> G["Change Sampling Strategy?"]
    E --> H["Design New Experiments"]
    F --> H
    G --> H
    H --> A
```

During the tuning process, search space visualization is used to:

1. **Check boundaries** after initial studies to ensure the search space is appropriate
2. **Assess sampling density** to determine if more trials are needed
3. **Identify promising regions** to focus future sampling efforts
4. **Detect issues** like optimization failures or implementation constraints
5. **Guide decision-making** about next steps in the tuning process

When integrated with the incremental tuning strategy described in [Incremental Tuning Strategy](#3), search space visualization becomes a powerful tool for gaining insight into the hyperparameter landscape.

Sources: [README.md:426-484](), [README.md:801-840]()

## Best Practices

Follow these best practices to make the most of search space visualization:

1. **Automate visualization generation**: Automatically create basic hyperparameter axis plots for all varied hyperparameters after each study.

2. **Examine multiple dimensions**: Don't focus solely on one hyperparameter - examine plots for all dimensions to identify boundary issues.

3. **Mark infeasible trials**: Clearly distinguish between successful trials and those that failed or produced extremely poor results.

4. **Use consistent scales**: Use consistent scales when comparing different studies to avoid misleading visual comparisons.

5. **Generate visualizations early**: Create visualizations after a small number of initial trials to catch boundary issues early.

6. **Combine with other visualizations**: Use search space visualizations in conjunction with training curves and isolation plots for comprehensive analysis.

Sources: [README.md:1036-1055]()

## Relationship to Other Tuning Components

Search space visualization connects to several other components in the tuning process:

```mermaid
graph TD
    A["Search Space Visualization"] --- B["Isolation Plots"]
    A --- C["Training Curves Analysis"]
    A --- D["Hyperparameter Classification"]
    A --- E["Experiment Design"]
    
    subgraph "Information Flow"
        F["Search space boundaries inform experiment design"]
        G["Isolation plots build on search space visualization"]
        H["Training curves provide complementary insights"]
        I["Hyperparameter classification guides visualization focus"]
    end
    
    B --- G
    C --- H
    D --- I
    E --- F
```

- **Isolation Plots** ([#4.1](#4.1)): While search space visualization examines the entire hyperparameter landscape, isolation plots focus on comparing specific values of scientific hyperparameters.

- **Training Curves Analysis** ([#4.3](#4.3)): Search space visualization shows the relationship between hyperparameters and final performance, while training curves show the dynamics over time.

- **Hyperparameter Classification** ([#3.2](#3.2)): Understanding which parameters are scientific, nuisance, or fixed influences how search space visualizations should be interpreted.

- **Experiment Design** ([#3.3](#3.3)): Insights from search space visualization directly inform the design of future experiments and search strategies.

Sources: [README.md:534-687](), [README.md:688-750]()

---

# Page: Training Curves Analysis

# Training Curves Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to analyze and interpret training curves in deep learning models. Training curves provide critical insights into model behavior during training and help diagnose issues, identify optimization problems, and guide hyperparameter adjustments. We focus on practical techniques for extracting meaningful information from these visualizations to improve model performance.

For related topics, see [Search Space Visualization](#4.2) for understanding hyperparameter landscapes and [Training Stability](#6) for in-depth coverage of handling optimization instabilities.

## What Are Training Curves?

Training curves plot performance metrics (typically loss and accuracy) against training steps or epochs. Instead of relying solely on final validation metrics, examining the full trajectory of these metrics throughout training reveals model behavior patterns that inform debugging and tuning decisions.

Key aspects to monitor in training curves:
- Training loss trajectory
- Validation loss trajectory
- Gap between training and validation performance
- Rate of improvement over time
- Presence of instability or fluctuations
- Convergence behavior near the end of training

Training Curve Components Diagram:

```mermaid
flowchart LR
    subgraph "TrainingCurveSystem"
        dataset[("Dataset")]
        training["TrainingLoop"]
        evaluation["PeriodicEvaluation"]
        metrics["MetricsCollection"]
        plots["TrainingCurvePlots"]
        analysis["CurveAnalysis"]
    end
    
    dataset --> |"training_data"| training
    dataset --> |"validation_data"| evaluation
    training --> |"model_checkpoint"| evaluation
    training --> |"training_metrics"| metrics
    evaluation --> |"validation_metrics"| metrics
    metrics --> |"metrics_history"| plots
    plots --> |"visualization"| analysis
    analysis --> |"insights"| training
```

Sources: [README.md:900-993]()

## Common Training Curve Patterns

### Pattern Recognition Guide

```mermaid
flowchart TD
    root["TrainingCurvePatterns"] 
    
    root --> healthy["HealthyConvergence"]
    root --> overfit["Overfitting"]
    root --> instability["Instability"]
    root --> lr["LearningRateIssues"]
    root --> compute["ComputeBoundStatus"]
    
    healthy --> h_desc["Both training and validation\nloss decrease smoothly\nand eventually plateau"]
    
    overfit --> o_desc["Validation loss increases\nwhile training loss\ncontinues to decrease"]
    
    instability --> i_desc["Sudden spikes or oscillations\nin loss curves"]
    
    lr --> lr_high["LRTooHigh"]
    lr --> lr_low["LRTooLow"]
    
    lr_high --> lrh_desc["Oscillations or divergence in loss"]
    lr_low --> lrl_desc["Extremely slow convergence"]
    
    compute --> cb["ComputeBound"] 
    compute --> ncb["NotComputeBound"]
    
    cb --> cb_desc["Still improving at\nend of training"]
    ncb --> ncb_desc["Performance plateaued\nlong before training ended"]
```

Sources: [README.md:909-936](), [README.md:1149-1170]()

### Common Patterns and Interpretations

| Pattern | Training Loss | Validation Loss | Likely Causes | Recommended Actions |
|---------|--------------|-----------------|---------------|---------------------|
| Healthy Convergence | Smoothly decreases to plateau | Smoothly decreases to plateau (slightly higher than training) | Good optimization | Continue with current settings |
| Overfitting | Continues to decrease | Initially decreases, then increases | Insufficient regularization | Add regularization (dropout, weight decay) |
| Instability | Sudden spikes or oscillations | Sudden spikes or oscillations | Learning rate too high | Add warmup, apply gradient clipping, reduce LR |
| Slow Convergence | Very slow decrease | Very slow decrease | Learning rate too low | Increase learning rate |
| Still Improving | Steady decrease at end | Steady decrease at end | Training duration too short | Increase training steps |
| Early Plateau | Plateaus quickly | Plateaus quickly | Training duration too long | Decrease training steps |
| High Variance | Noisy with fluctuations | Noisy with fluctuations | Small batch size, high learning rate | Increase batch size, use LR decay, apply averaging |

Sources: [README.md:924-992](), [README.md:1149-1185]()

## Detecting Overfitting in Training Curves

Overfitting occurs when the model performs well on training data but fails to generalize to unseen data. In training curves, this is evident when the validation error starts increasing while the training error continues to decrease.

```mermaid
graph TD
    start["MonitorTrainingCurves"] --> detect{"ValidationLoss\nIncreasing?"}
    detect -->|"Yes"| problem["ProblematicOverfitting"]
    detect -->|"No"| healthy["HealthyTraining"]
    
    problem --> regularize["ApplyRegularization"]
    regularize --> techniques["RegularizationOptions"]
    
    techniques --> dropout["Dropout"]
    techniques --> weightDecay["WeightDecay"]
    techniques --> labelSmoothing["LabelSmoothing"]
    techniques --> earlyStop["EarlyStoppingViaCheckpoints"]
    
    dropout & weightDecay & labelSmoothing & earlyStop --> rerun["RerunExperiment"]
    healthy --> continue["ContinueTraining"]
```

**When to address overfitting:**
- When the best trial for a scientific hyperparameter configuration shows overfitting
- When many trials exhibit problematic overfitting, suggesting a systematic issue
- Before comparing different model configurations, to ensure fair comparison

Sources: [README.md:923-963]()

## Analyzing Training Stability

Instability in training curves manifests as sudden spikes in the loss or high step-to-step variance. It often indicates underlying optimization problems that need to be addressed.

```mermaid
flowchart TD
    start["AnalyzeTrainingStability"] --> check{"DetectInstability"}
    
    check -->|"Early Training\nInstability"| early["EarlyTrainingIssues"]
    check -->|"Mid-Training\nInstability"| mid["MidTrainingIssues"]
    check -->|"High Step Variance"| variance["HighVarianceIssues"]
    check -->|"No Issues"| stable["StableTraining"]
    
    early --> warmup["ApplyLearningRateWarmup"]
    early --> clip1["ApplyGradientClipping"]
    early --> lower1["LowerLearningRate"]
    
    mid --> clip2["ApplyGradientClipping"]
    mid --> decay["UseLearningRateDecay"]
    mid --> lower2["LowerLearningRate"]
    
    variance --> batch["IncreaseBatchSize"]
    variance --> polyak["ApplyPolyakAveraging"]
    variance --> smoother["SmoothLearningRateSchedule"]
    
    warmup & clip1 & lower1 & clip2 & decay & lower2 & batch & polyak & smoother --> remediated["RemediatedTraining"]
    stable --> continue["ContinueTraining"]
```

**Key instability indicators:**
- Loss value suddenly increases during training
- High oscillation amplitude in loss values
- Gradient norms show unusually large spikes
- Training diverges completely (NaN values)

Sources: [README.md:965-977](), [README.md:1801-1984]()

## Determining Compute-Boundedness

Analyzing training curves helps determine whether your training is compute-bound or not, which affects decisions about training duration and resource allocation.

### Compute-Bound vs. Not Compute-Bound

| Characteristic | Compute-Bound | Not Compute-Bound |
|----------------|---------------|-------------------|
| End of training behavior | Still improving significantly | Plateaued long before end |
| Training loss | Does not reach minimal values | Can reach very low values |
| Validation loss | Still decreasing at end of training | Plateaued or increasing |
| Next steps | Increase training time, tune schedule | Decrease training time, focus on regularization |
| Tuning strategy | Multi-round approach (short→long) | Find steps to "perfectly" fit training |
| LR schedule between rounds | Extend high-LR period in longer runs | Not applicable |

Sources: [README.md:978-988](), [README.md:1149-1170](), [README.md:1186-1365]()

## Analysis Workflow and Decision Making

The following process helps systematically analyze training curves to extract actionable insights:

```mermaid
flowchart LR
    subgraph "TrainingCurveAnalysisSystem"
        start([TrainingCompletesOrInProgress])
        collect["CollectPeriodicEvaluations"]
        plot["GenerateTrainingCurves"]
        examine["ExamineBestTrials"]
        diagnose["DiagnoseIssues"]
        decide["MakeDecisions"]
        next["PlanNextExperiments"]
    end
    
    start --> collect
    collect --> plot
    plot --> examine
    examine --> diagnose
    diagnose --> decide
    decide --> next
    
    subgraph "DiagnosisCategories"
        d1["Overfitting"]
        d2["OptimizationIssues"]
        d3["ComputeBoundedness"]
        d4["VarianceProblems"]
    end
    
    subgraph "ActionRecommendations"
        a1["AdjustRegularization"]
        a2["ModifyOptimizationStrategy"]
        a3["AdjustTrainingDuration"]
        a4["ChangeBatchSizeOrLearningRate"]
    end
    
    diagnose --> DiagnosisCategories
    decide --> ActionRecommendations
```

Sources: [README.md:806-843](), [README.md:1149-1205]()

### Decision Guide Based on Training Curves

| Observation | Diagnosis | Primary Action | Secondary Action | Tertiary Action |
|-------------|-----------|----------------|------------------|-----------------|
| Validation loss increases while training loss decreases | Overfitting | Add/increase weight decay | Add dropout | Reduce model complexity |
| Loss shows sudden spikes | Instability | Apply learning rate warmup | Implement gradient clipping | Reduce learning rate |
| Loss still decreasing at end of training | Compute-bound | Increase training steps | Adjust learning rate schedule | Consider larger model |
| Loss plateaus early in training | Not compute-bound | Decrease training steps | Optimize learning rate schedule | Try different optimizer |
| High variance between steps | Noisy gradients | Increase batch size | Apply Polyak averaging | Use learning rate decay |

Sources: [README.md:923-992]()

## Best Practices for Training Curves Analysis

### Evaluation Strategy

- Run evaluations at regular **step intervals**, not time intervals
- Consider more frequent evaluations early in training to catch initialization issues
- Use a large enough batch size for evaluation (at least as large as training batch)
- Ensure validation dataset is large enough to provide reliable metrics

Sources: [README.md:1400-1507]()

### Retrospective Checkpoint Selection

Training curves enable "retrospective optimal checkpoint selection" - choosing the best checkpoint from an entire training run rather than using only the final one:

1. Run training for the full predetermined number of steps
2. Save checkpoints at regular intervals throughout training
3. Track validation performance at each checkpoint
4. Select the checkpoint with the best validation performance
5. Use this checkpoint for final evaluation or deployment

This approach is more robust than early stopping as it identifies the optimal checkpoint without prematurely terminating training.

Sources: [README.md:1508-1527]()

### Automated Analysis

For effective training curves analysis at scale:

- Automate the generation of basic hyperparameter axis plots
- Automatically produce training curves for all trials
- Make it easy to find and examine the best trials in each study
- Save raw metrics data to enable different visualization approaches
- Consider logging gradient norms for stability analysis

Sources: [README.md:1036-1054]()

## Conclusion

Training curves analysis provides invaluable insights into deep learning model behavior that cannot be obtained from summary metrics alone. By systematically examining these curves, practitioners can diagnose issues, make informed decisions about hyperparameter adjustments, and ultimately develop more effective models.

The techniques described in this document should be applied consistently throughout the model development process, not just when problems arise. Regular analysis of training curves can help catch potential issues early and provide a deeper understanding of how different hyperparameter choices affect model learning dynamics.

Sources: [README.md:900-993](), [README.md:1508-1527]()

---

# Page: Training Duration Decisions

# Training Duration Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides guidelines for determining the optimal number of training steps for deep learning models. It covers strategies for both compute-bound and non-compute-bound training scenarios, outlining systematic approaches to deciding how long to train models for best performance. For information about model evaluation during training, see [Evaluating Model Performance](#7.2).

Properly determining training duration affects both model performance and resource efficiency. Training for too few steps can lead to underfit models, while excessive training wastes computational resources and may cause overfitting. This document helps you make these critical decisions in a principled manner.

Sources: [README.md:1149-1159](README.md:1149-1159)

## Identifying Training Regimes

Deep learning training scenarios fall into two distinct regimes that require different approaches to determine training duration:

1. **Compute-bound training**: When training is limited primarily by computational resources or time constraints rather than data availability. In these scenarios, more training typically leads to better performance.

2. **Non-compute-bound training**: When training resources are sufficient and the limiting factor might be data quality, model capacity, or other factors. In these cases, training beyond a certain point provides diminishing returns.

### How to Identify Your Training Regime

```mermaid
flowchart TD
    A["Training Regime Identification"] --> B{"Do validation metrics\ncontinue improving with\nlonger training?"}
    B -->|"Yes"| C["Compute-Bound Regime"]
    B -->|"No"| D["Non-Compute-Bound Regime"]

    C --> C1["Signs:\n- Training and validation losses\ncontinuously improve\n- Performance limited by patience\nand computational resources"]
    D --> D1["Signs:\n- Training loss reaches very low values\n- Validation metrics plateau\n- Possible overfitting with longer training"]

    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D1 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1150-1185](README.md:1150-1185)

## Non-Compute-Bound Training Duration Decisions

When training is not compute-bound, the goal is to train long enough to reach optimal performance without wasting resources. In these scenarios, you can often afford to train as long as needed, but extending training beyond a certain point provides minimal benefit.

### Core Principles

1. When in doubt, err on the side of training longer
2. Use retrospective checkpoint selection to prevent performance degradation
3. Never tune `max_train_steps` as a hyperparameter in experiments
4. Monitor best checkpoint selection to refine future training durations

Sources: [README.md:1186-1204](README.md:1186-1204)

### Algorithm for Determining Initial max_train_steps

```mermaid
flowchart TD
    start["Start: Determine Training Duration\nfor Non-Compute-Bound Case"] --> step1["Run initial training to verify\nmodel can fit training set"]
    step1 --> step2["Conduct learning rate sweep with\nconstant learning rates\n(disable regularization and data augmentation)"]
    step2 --> step3["Identify fastest trial to reach\n'perfect' training performance"]
    step3 --> step4["Use that trial's steps as initial\ncandidate for max_train_steps"]
    step4 --> step5["Adjust if adding data augmentation\nor regularization"]
    step5 --> step6["Monitor best checkpoint selection\nin actual training runs"]
    step6 --> decision{"Are best checkpoints\nconsistently in last\n25% of training?"}
    decision -->|"Yes"| longer["Increase max_train_steps\nand re-tune decay schedule"]
    decision -->|"No"| check2{"Are best checkpoints\nalways in first 10%\nof training?"}
    check2 -->|"Yes"| shorter["Decrease max_train_steps"]
    check2 -->|"No"| keep["Keep current max_train_steps"]
    
    style start fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step4 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step5 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style step6 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style decision fill:#f9f9f9,stroke:#333,stroke-width:1px
    style check2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style longer fill:#f9f9f9,stroke:#333,stroke-width:1px
    style shorter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style keep fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1230-1252](README.md:1230-1252)

### Implementation Notes

1. Verify your search space isn't misleading you:
   - Ensure the optimal learning rate is not at the boundary of your search space
   - Too-small learning rates might incorrectly suggest longer training is needed

2. This approach assumes the training set can be fit using a constant learning rate schedule. This is a useful assumption for determining initial training duration.

3. The ideal number of training steps may change when:
   - The model architecture changes
   - Data augmentation is added (typically increases needed steps)
   - More regularization is applied (typically increases needed steps)

Sources: [README.md:1186-1227](README.md:1186-1227)

## Compute-Bound Training Duration Decisions

In compute-bound scenarios, training loss keeps improving indefinitely, and the training duration is limited by computational resources or time constraints. This requires a different approach focused on efficiently allocating limited compute resources.

### Multi-Round Training Strategy

```mermaid
flowchart LR
    subgraph "Multi-Round Training for Compute-Bound Scenarios"
        direction TB
        A["Initial Configuration"] --> B["Round 1: Short Runs"]
        B --> C["Round 2: Long Runs"]
        
        subgraph "Round1"
            direction TB
            B1["Multiple shorter runs\nto find good hyperparameters"]
            B2["Focus on:\n- Model architecture\n- Optimizer selection\n- Early training stability"]
            B3["Identify promising configurations"]
        end
        
        subgraph "Round2"
            direction TB
            C1["Few long runs with\nbest hyperparameters"]
            C2["Extend training with\nadjusted learning rate schedule"]
            C3["Focus on final performance"]
        end
        
        B --> B1
        B1 --> B2
        B2 --> B3
        
        C --> C1
        C1 --> C2
        C2 --> C3
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C3 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1256-1285](README.md:1256-1285)

### Round 1: Shorter Runs for Hyperparameter Discovery

The first round uses shorter training runs to efficiently explore the hyperparameter space and identify promising configurations.

#### Hyperparameter Transfer Likelihood

| Hyperparameter Type | Transfer Likelihood | Example |
|---------------------|---------------------|---------|
| Early training stability | Very Likely | Warmup length, Initialization |
| Model architecture | Likely | Network depth, width, activation functions |
| Optimization algorithm | Might Transfer | Optimizer choice, optimizer hyperparameters |
| Data augmentation | Might Transfer | Augmentation types and strengths |
| Regularization | Might Transfer | Weight decay, dropout rates |
| Learning rate schedule | Unlikely | Decay type, rate, steps |

The most critical decision when moving from Round 1 to Round 2 is how to adjust the learning rate schedules as training duration increases.

Sources: [README.md:1291-1336](README.md:1291-1336)

### Round 2: Long Runs with Best Configurations

The second round takes the best configurations from Round 1 and extends them to longer training durations.

#### Learning Rate Schedule Extension

```mermaid
graph TD
    A["Round 1 Schedule"] --> B["Round 2 Schedule Extension"]
    B --> C1["Linear Schedule Extension:\nExtend constant LR period\nkeep decay length fixed"]
    B --> C2["Cosine Schedule Extension:\nKeep base LR\nextend max_train_steps"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C2 fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Key Pitfall to Avoid**: When extending training duration, a common mistake is using all the extra steps with too small of a learning rate. Instead, extend the period of training at a high learning rate.

Sources: [README.md:1338-1365](README.md:1338-1365)

### Additional Rounds

More rounds might make sense for teams with:
- Very mature modeling and tuning pipelines
- Extremely long and expensive production training runs

In such cases, consider exponentially increasing the length of training runs over several rounds, systematically validating choices at each stage.

Sources: [README.md:1353-1365](README.md:1353-1365)

## Relationship to Other Hyperparameters

Training duration decisions are closely related to and affected by several other hyperparameters:

```mermaid
graph TD
    A["Training Duration"] --> B["Learning Rate Schedule"]
    A --> C["Batch Size"]
    A --> D["Regularization"]
    A --> E["Data Augmentation"]
    
    B -->|"affects"| A
    B1["Schedule type\n(linear, cosine, etc.)"] --> B
    B2["Decay rate"] --> B
    B3["Warmup steps"] --> B
    
    C -->|"affects"| A
    C1["Smaller batch size:\nHigher gradient variance,\nlonger training needed"] --> C
    
    D -->|"affects"| A
    D1["Dropout: Increases\ngradient variance"] --> D
    D2["Weight decay: May\nrequire longer training"] --> D
    
    E -->|"affects"| A
    E1["Increases gradient\nvariance across batches"] --> E
    E2["Usually requires\nlonger training"] --> E
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:1178-1185](README.md:1178-1185)

## Monitoring and Refinement

Training duration decisions should not be static - they require monitoring and refinement based on observed results.

### Key Monitoring Signals

| Signal | Interpretation | Action |
|--------|----------------|--------|
| Best checkpoint consistently in last 25% of training | Training duration may be too short | Increase max_train_steps and re-tune decay schedule |
| Best checkpoint consistently in first 10% of training | Training duration may be too long | Decrease max_train_steps |
| Validation performance still improving at end of training | Training duration too short | Increase max_train_steps |
| Training and validation performance plateau long before end | Training duration may be too long | Consider decreasing max_train_steps |
| High step-to-step variance in validation error late in training | Training might benefit from learning rate decay | Adjust learning rate schedule |

Sources: [README.md:1196-1204](README.md:1196-1204), [README.md:977-988](README.md:977-988)

## Best Practices Summary

1. **For non-compute-bound scenarios**:
   - Find the minimal training duration needed to perfectly fit the training set
   - Use retrospective checkpoint selection to pick the best model
   - Never tune max_train_steps as a hyperparameter

2. **For compute-bound scenarios**:
   - Use a multi-round approach (typically 2 rounds)
   - In Round 1, run shorter experiments to find good hyperparameters
   - In Round 2, extend training with the best configurations
   - When extending training, primarily extend the high learning rate period

3. **General recommendations**:
   - When in doubt, err on the side of training longer
   - Adjust training duration when adding regularization or data augmentation
   - Set evaluation frequency appropriately to monitor training progress

Sources: [README.md:1150-1365](README.md:1150-1365)

---

# Page: Compute-Bound Scenarios

# Compute-Bound Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the approach for hyperparameter tuning when your training is compute-bound - that is, when your model's performance could continue improving with more training time but is limited by computational resources. For scenarios where compute is not the limiting factor, see [Non-Compute-Bound Scenarios](#5.2).

## Understanding Compute-Bound Training

A training scenario is considered compute-bound when:

- Training loss continues to improve indefinitely
- Your patience and computational resources become the limiting factors
- The validation loss would continue to improve with longer training
- The "optimal" training time is effectively "as long as we can afford"

In compute-bound scenarios, speeding up training is equivalent to improving training, but that doesn't mean training longer is always the most efficient way to improve results.

Sources: [README.md:1255-1266](https://github.com/google-research/tuning_playbook)

## Multi-Round Tuning Strategy

When training is compute-bound, we recommend a multi-round tuning approach with increasing training durations:

```mermaid
flowchart TD
    A["Compute-Bound Model"] --> B["Round 1: Short Runs"]
    B --> C["Find good model & optimizer hyperparameters"]
    C --> D["Round 2: Long Runs"]
    D --> E["Train with best configurations from Round 1"]
    E --> F["Adapt learning rate schedule"]
    F --> G["Final Model"]
```

This approach allows you to:
1. Gain understanding of the problem using trials with quick turnaround time
2. Trade off tuning thoroughness with relevance to the final, longer runs
3. Increase training time and continue tuning based on insights from shorter runs

While you can use as many rounds as needed, typically 1-3 rounds are most practical. The basic approach is:
- **Round 1**: Short runs to find good model and optimizer hyperparameters
- **Round 2**: Very few long runs with the best hyperparameter configurations 

Sources: [README.md:1267-1285](https://github.com/google-research/tuning_playbook)

## Round 1: Short Runs for Hyperparameter Discovery

### Approach

In Round 1, run shorter training sessions (e.g., 10-20% of your final training budget) to identify promising hyperparameter configurations. Focus on exploring the hyperparameter space broadly rather than exhaustively training any single configuration.

### Hyperparameter Transferability

Not all hyperparameters found in shorter runs will transfer well to longer runs. Here's the likelihood of different hyperparameters transferring effectively:

```mermaid
graph TD
    subgraph "Hyperparameter Transferability"
        A["Hyperparameters from\nShort to Long Runs"]
        
        A --> B["Very Likely to Transfer"]
        A --> C["Likely to Transfer"]
        A --> D["Might Transfer"]
        A --> E["Unlikely to Transfer"]
        
        B --> B1["Warmup Length"]
        B --> B2["Initialization"]
        
        C --> C1["Model Architecture"]
        
        D --> D1["Optimizer Algorithm/Parameters"]
        D --> D2["Data Augmentation"]
        D --> D3["Regularization"]
        
        E --> E1["Learning Rate Schedule"]
    end
```

| Transferability | Hyperparameters | Notes |
|-----------------|-----------------|-------|
| Very Likely | Warmup length, Initialization | Early training instability can be resolved in shorter runs |
| Likely | Model architecture | A dramatic win in architecture usually transfers |
| Might Transfer | Optimizer algorithm/parameters, Data augmentation, Regularization | These transfer "loosely" and may need adjustment |
| Unlikely | Learning rate schedule | Requires significant adjustment for longer runs |

Sources: [README.md:1290-1336](https://github.com/google-research/tuning_playbook)

## Round 2: Long Runs for Final Model

In Round 2, take the best hyperparameter configuration(s) from Round 1 and run them for a longer duration to get your final model.

### Learning Rate Schedule Adjustment

The most critical adjustment between rounds is modifying the learning rate schedule appropriately. A common pitfall is using all the extra training steps with too small of a learning rate.

```mermaid
flowchart LR
    subgraph "Learning Rate Schedule Adaptation"
        A["Round 1 Schedule"] --> B["Round 2 Schedule"]
        
        B --> C["Linear Schedule"]
        B --> D["Cosine Decay"]
        
        C --> C1["Keep decay length fixed"]
        C --> C2["Extend constant LR period"]
        
        D --> D1["Keep base LR from Round 1"]
        D --> D2["Extend max_train_steps"]
    end
```

For effective schedule adjustment:

- **Linear schedule**: Keep the decay length fixed from Round 1 and extend the period of constant learning rate at the beginning
- **Cosine decay**: Keep the base learning rate from Round 1 and extend the `max_train_steps`

This approach ensures you make the most of the additional training steps by maintaining an appropriate learning rate throughout the extended training period.

Sources: [README.md:1339-1366](https://github.com/google-research/tuning_playbook)

## Advanced Multi-Round Approaches

For teams with mature modeling pipelines and very long/expensive production training runs, more than two rounds might be beneficial:

- **Progressive Derisking**: Exponentially increase the length of training runs across multiple rounds
- **Systematic Verification**: At each round, ensure your hyperparameter choices continue to hold up as training duration increases
- **Incremental Validation**: New ideas progressively go through longer experiments from round to round

This approach is typically only necessary for extremely large and expensive models where the cost of a single full-length training run is prohibitive.

```mermaid
flowchart TB
    subgraph "Multi-Round Progression"
        A["Initial Configuration"] 
        B["Round 1 (Short)"]
        C["Round 2 (Medium)"]
        D["Round 3 (Long)"]
        E["Production Length"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        
        B1["Quick Experiments\nMany Configurations"] --- B
        C1["Validate Findings\nFewer Configurations"] --- C
        D1["Confirm Scaling\nSelect Configurations"] --- D
        E1["Final Model\nBest Configuration"] --- E
    end
```

Sources: [README.md:1353-1365](https://github.com/google-research/tuning_playbook)

## Balancing Exploration and Exploitation

When compute-bound, it's tempting to allocate all resources to a single long run. However, a more effective approach often involves:

1. **Efficient Exploration**: Use shorter runs to explore the hyperparameter space
2. **Targeted Exploitation**: Use the insights gained to guide longer runs with promising configurations
3. **Compute Distribution**: Balance between exploring many configurations and exploiting the best ones

Remember that the ultimate goal is to find the best model given your compute constraints, not necessarily to train any single model for as long as possible.

Sources: [README.md:1267-1276](https://github.com/google-research/tuning_playbook)

## Practical Tips

1. **Monitor Training Progress**: Even in short runs, examine training curves to identify promising configurations and potential issues
2. **Document Round Transitions**: When moving from Round 1 to Round 2, document exactly which hyperparameters you're keeping fixed and which you're adjusting
3. **Reserve Resources**: Keep some compute resources in reserve for final, long runs rather than spending everything on exploration
4. **Prioritize Hyperparameters**: Focus first on hyperparameters that are most likely to transfer well between short and long runs
5. **Verify Transferability**: Consider running a subset of configurations at intermediate lengths to verify your assumptions about what transfers well

Sources: [README.md:1290-1336](https://github.com/google-research/tuning_playbook), [README.md:1339-1366](https://github.com/google-research/tuning_playbook)

---

# Page: Non-Compute-Bound Scenarios

# Non-Compute-Bound Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how to determine the optimal training duration when your training workload is not limited by computational resources. In non-compute-bound scenarios, the model can achieve near-optimal performance without requiring the maximum affordable training time. This approach is complementary to the strategy for compute-bound scenarios covered in [Compute-Bound Scenarios](#5.1).

## Understanding Non-Compute-Bound Training

A training workload is considered "not compute-bound" when you can afford to train for as long as would be beneficial, and eventually training longer doesn't improve validation performance. In these scenarios, your goal is efficiency: using the minimum number of training steps necessary to reach optimal performance.

```mermaid
flowchart LR
    A["Training is not compute-bound"] --> B["Training longer doesn't help"]
    A --> C["Can afford to train to very low training loss"]
    A --> D["Model can perfectly fit training data"]
    A --> E["Need to determine efficient max_train_steps"]
```

Sources: [README.md:1150-1174]()

### Key Characteristics of Non-Compute-Bound Scenarios

Non-compute-bound scenarios typically exhibit these patterns:

1. Training loss decreases to very low values
2. Validation loss plateaus before reaching the maximum training steps
3. Model can achieve near-perfect performance on the training set
4. Adding more training steps doesn't meaningfully improve validation performance

The primary goal is to find an efficient `max_train_steps` value that allows the model to reach its best performance without wasting computational resources.

```mermaid
graph TD
    subgraph "Non-Compute-Bound Training Loss Curve"
        A["Beginning of training"] --> B["Training loss rapidly decreases"]
        B --> C["Training loss reaches very low value"]
        C --> D["Validation loss plateaus"]
        D --> E["Training could end here without performance loss"]
    end
```

Sources: [README.md:1186-1193]()

## Setting the Training Step Budget

When training is not compute-bound, follow these principles for setting the training step budget:

1. **Use a fixed step count across trials**: Never tune `max_train_steps` within a hyperparameter study. Set one value and use it for all trials.

2. **Err on the side of training longer**: When in doubt, choose a longer training duration. With proper retrospective checkpoint selection, longer training shouldn't degrade performance.

3. **Analyze checkpoint selection patterns**: After running trials, examine at which step the best checkpoint was selected:
   - If consistently in the first 10% of training, your step budget is too high
   - If consistently in the last 25% of training, consider increasing your step budget

4. **Adjust when architecture or data changes**: The ideal number of training steps may change when modifying the model architecture or adding techniques like data augmentation.

```mermaid
flowchart TD
    A["Training Step Budget Analysis"] --> B{"Where is best checkpoint?"}
    B -->|"First 10% of steps"| C["Budget too high: Reduce max_train_steps"]
    B -->|"Middle 65% of steps"| D["Budget appropriate"]
    B -->|"Last 25% of steps"| E["Budget too low: Increase max_train_steps"]
```

Sources: [README.md:1193-1204]()

## Algorithm for Finding Optimal Training Steps

The following algorithm provides a systematic approach to determine an initial value for `max_train_steps` based on how quickly the model can "perfectly fit" the training set:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as Training Pipeline
    participant Sweep as Learning Rate Sweep
    
    User->>Pipeline: 1. Find any configuration that can "perfectly fit" training set
    User->>Pipeline: 2. Use this as initial N steps
    Pipeline->>Sweep: 3. Run constant learning rate sweep for N steps
    Note over Sweep: Without data augmentation or regularization
    Sweep->>Pipeline: 4. Identify fastest trial to reach perfect fit
    Pipeline->>User: 5. Use this step count as max_train_steps
```

This approach assumes it's possible to perfectly fit the training set using a constant learning rate. The term "perfectly fit" is used informally to indicate a very low training loss, such as when the model reaches zero misclassification error on the training set.

### Implementation Details

1. Run a constant learning rate sweep (grid search over learning rates)
2. Train each configuration for a generous N steps without data augmentation or regularization
3. Identify the trial that reaches perfect training performance fastest
4. Use this step count as your initial `max_train_steps`

**Important**: Verify that the optimal learning rate isn't at the boundary of your search space, which could indicate a bad search space definition.

Sources: [README.md:1228-1252]()

## Adjusting the Training Step Budget

After determining an initial step budget, you may need to adjust it based on changes to the training procedure:

### When to Increase Steps

- Adding data augmentation (increases gradient noise)
- Adding regularization like dropout (increases gradient noise)
- Decreasing batch size (increases batch-to-batch variance)
- Adding architectural complexity

### When to Decrease Steps

- Better tuned optimizer parameters
- Improved learning rate schedule
- Any change that makes training more efficient

```mermaid
graph TD
    subgraph "Factors Affecting Training Step Budget"
        A["Initial max_train_steps"]
        
        B["Increase Steps"] --> B1["Data augmentation"]
        B --> B2["Regularization (e.g., dropout)"]
        B --> B3["Smaller batch size"]
        B --> B4["Architecture changes"]
        
        C["Decrease Steps"] --> C1["Better tuned optimizer"]
        C --> C2["Better learning rate schedule"]
        C --> C3["General training improvements"]
        
        A --- B
        A --- C
    end
```

Sources: [README.md:1219-1227]()

## Connection to Evaluation and Checkpoint Systems

The effective use of non-compute-bound training relies on proper implementation of two supporting systems:

1. **Periodic evaluation**: Regular evaluation during training allows you to monitor when performance plateaus
2. **Retrospective checkpoint selection**: Saving multiple checkpoints and selecting the best one based on validation performance

```mermaid
flowchart LR
    subgraph "Non-Compute-Bound Training Infrastructure"
        A["Training Loop"] --> B["max_train_steps Parameter"]
        A --> C["Periodic Evaluation"]
        A --> D["Checkpoint System"]
        
        C --> E["Performance Monitoring"]
        D --> F["Retrospective Checkpoint Selection"]
        
        E --> G["Step Budget Analysis"]
        F --> G
    end
```

When using retrospective checkpoint selection, the training duration can be slightly overestimated without harming performance, as the system will select the checkpoint from the optimal training point.

Sources: [README.md:1191-1193](), [README.md:1509-1527]()

## Best Practices and Common Pitfalls

### Best Practices

- Always evaluate at regular step intervals rather than time intervals
- Save the N best checkpoints seen during training
- Use consistent `max_train_steps` across trials in a study
- Choose a generous initial step budget when in doubt

### Common Pitfalls

- Using too small a step budget, requiring perfect tuning of learning rate schedules
- Changing the step budget without re-tuning the learning rate schedule
- Forgetting to increase step budget when adding regularization or data augmentation
- Tuning the step count as a hyperparameter within a study

### Warning Signs of Improper Step Budget

- Best checkpoint consistently occurs at the very beginning or very end of training
- Significant difference between training and validation performance
- Training loss hasn't plateaued by the end of training

Sources: [README.md:1193-1204](), [README.md:1514-1527]()

## Relationship with Other Tuning Components

The training step budget interacts with several other components of the tuning system:

```mermaid
graph TD
    A["Non-Compute-Bound Training"] --> B["Learning Rate Schedule"]
    A --> C["Regularization Strategy"]
    A --> D["Batch Size Selection"]
    A --> E["Validation Error Analysis"]
    
    B --> F["Must be compatible with step budget"]
    C --> G["May increase necessary steps"]
    D --> H["Impacts training speed and gradient noise"]
    E --> I["Informs step budget adjustment"]
```

Understanding these interactions is crucial for effective model tuning in non-compute-bound scenarios.

Sources: [README.md:1169-1174](), [README.md:1219-1227]()

---

# Page: Training Stability

# Training Stability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/axis_model_with_instability.png](assets/axis_model_with_instability.png)

</details>



This document provides guidance on identifying and resolving issues related to training stability in deep learning models. Training instability refers to problems that prevent models from properly converging or cause erratic behavior during the optimization process. Effectively addressing these issues is crucial for developing robust deep learning models and making reliable comparisons between different approaches.

For information about learning rate warmup specifically, see [Learning Rate Warmup](#6.1). For information about gradient clipping, see [Gradient Clipping](#6.2).

Sources: [README.md:100-111](), [README.md:879-880]()

## Understanding Training Instability

Training instability occurs when optimization behaves unexpectedly or undesirably during model training. Common manifestations include:

1. **Divergence**: Loss values explode to NaN/infinity or very high values
2. **Erratic training curves**: Large oscillations in loss values
3. **Plateau followed by sudden jumps**: Loss stays flat then suddenly changes drastically
4. **Irrecoverable loss increases**: Training loss increases and never recovers

These problems typically result from issues with the optimization process rather than the model architecture, though the two can interact. Effectively diagnosing and correcting instability requires understanding when and how it occurs.

```mermaid
flowchart TD
    subgraph "Training Instability Types"
        A["Early Training Instability"] --> |"Causes"| A1["Too high initial learning rate"]
        A --> |"Causes"| A2["Poor initialization"]
        A --> |"Causes"| A3["Extreme gradient values"]
        A --> |"Symptoms"| A4["Model diverges early"]
        A --> |"Symptoms"| A5["NaN values in first epoch"]
        
        B["Mid-Training Instability"] --> |"Causes"| B1["Learning rate too high for current loss landscape"]
        B --> |"Causes"| B2["Weight updates too aggressive"]
        B --> |"Symptoms"| B3["Sudden loss spikes after good progress"]
        B --> |"Symptoms"| B4["Oscillating validation metrics"]
        
        C["Persistent Instability"] --> |"Causes"| C1["Fundamental architectural issues"]
        C --> |"Causes"| C2["Data quality problems"]
        C --> |"Symptoms"| C3["Unable to converge despite interventions"]
        C --> |"Symptoms"| C4["Consistently poor performance"]
    end
```

Sources: [README.md:832-839](), [README.md:965-976]()

## Diagnosing Training Instability

### Examining Training Curves

The most direct way to identify training instability is through careful examination of training curves. When reviewing training curves, watch for:

1. Sudden large increases in loss
2. Loss values of NaN or Infinity
3. High step-to-step variance late in training
4. Oscillating pattern rather than smooth convergence

The diagram below shows a characteristic pattern of training instability:

![Example of Training Instability](assets/axis_model_with_instability.png)

### Using Learning Rate Sweeps

Learning rate sweeps are a powerful diagnostic tool for identifying stability issues:

1. Run multiple training jobs with different learning rates
2. Plot the validation metric against learning rate
3. Look for a pattern where good performance suddenly becomes very poor or divergent at a threshold learning rate

```mermaid
flowchart TD
    start["Diagnose Instability"] --> sweep["Perform Learning Rate Sweep"]
    sweep --> plot["Plot Validation Metric vs Learning Rate"]
    plot --> analyze["Analyze Pattern"]
    
    analyze --> stable["No Sharp Transition: Likely Stable"]
    analyze --> unstable["Sharp Cliff: Instability Threshold"]
    
    unstable --> early["Early Divergence?"]
    early -->|"Yes"| suggest1["Consider Learning Rate Warmup"]
    early -->|"No"| suggest2["Consider Gradient Clipping"]
    
    unstable --> pattern["Check Where Instability Occurs"]
    pattern -->|"During warmup"| check_warmup["Review/Adjust Warmup Strategy"]
    pattern -->|"After loss plateaus"| decay["Consider Learning Rate Decay"]
    pattern -->|"Random spikes"| clip["Try Gradient Clipping"]
```

Sources: [README.md:879-884](), [README.md:904-922]()

## Solutions for Training Instability

### Learning Rate Adjustments

The most direct solution to training instability is often to adjust the learning rate:

1. **Reduce the base learning rate**: A smaller step size can prevent the model from overshooting minima
2. **Implement learning rate warmup**: Gradually increase the learning rate from a small value at the beginning of training
3. **Use learning rate decay**: Gradually decrease the learning rate later in training when the model approaches convergence

### Gradient Clipping

Gradient clipping prevents extreme weight updates by limiting the norm of gradients:

1. Calculate the gradient norm (L2 norm of all gradients)
2. If the norm exceeds a threshold, scale the gradients to match the threshold
3. Apply the clipped gradients during the weight update

This helps prevent exploding gradients while still allowing the model to learn.

```mermaid
flowchart LR
    subgraph "Gradient Clipping Process"
        grad["Calculate Gradients"] --> norm["Compute Gradient Norm"]
        norm --> check{"Norm > Threshold?"}
        check -->|"Yes"| clip["Scale Gradients to Threshold"]
        check -->|"No"| keep["Keep Original Gradients"]
        clip --> update["Update Weights"]
        keep --> update
    end
```

Sources: [README.md:832-884]()

## Decision Framework for Addressing Instability

The most effective intervention depends on when and how instability manifests:

| Instability Pattern | Primary Intervention | Secondary Intervention |
|---------------------|----------------------|------------------------|
| Early training divergence | Learning rate warmup | Reduce base learning rate |
| Mid-training spikes | Gradient clipping | Learning rate decay |
| Step-to-step variance | Increase batch size | Use learning rate decay |
| Persistent instability | Review model architecture | Revisit initialization |

### Workflow for Resolving Training Instability

```mermaid
flowchart TD
    start["Identify Training Instability"] --> diagnose{"When Does It Occur?"}
    
    diagnose -->|"Early in Training"| early["Early Training Solutions"]
    diagnose -->|"Mid-Training"| mid["Mid-Training Solutions"]
    diagnose -->|"Throughout Training"| persistent["Review Fundamental Setup"]
    
    early --> e1["Apply Learning Rate Warmup"]
    early --> e2["Reduce Initial Learning Rate"]
    early --> e3["Check Initialization"]
    
    mid --> m1["Apply Gradient Clipping"]
    mid --> m2["Use Learning Rate Decay"]
    mid --> m3["Reduce Learning Rate"]
    
    persistent --> p1["Review Architecture"]
    persistent --> p2["Check for Data Issues"]
    persistent --> p3["Consider Different Optimizer"]
    
    e1 --> evaluate["Evaluate Results with Training Curves"]
    e2 --> evaluate
    e3 --> evaluate
    m1 --> evaluate
    m2 --> evaluate
    m3 --> evaluate
    p1 --> evaluate
    p2 --> evaluate
    p3 --> evaluate
    
    evaluate --> check{"Problem Resolved?"}
    check -->|"No"| diagnose
    check -->|"Yes"| done["Continue Training"]
```

Sources: [README.md:832-884](), [README.md:904-976]()

## Implementation Considerations

### Learning Rate Warmup Implementation

Learning rate warmup can be implemented in various ways:

1. **Linear warmup**: Learning rate increases linearly from 0 (or a small value) to the base learning rate
2. **Exponential warmup**: Learning rate increases exponentially to the base rate
3. **Constant warmup**: Use a small constant learning rate for a few epochs, then jump to the base rate

The optimal length of warmup depends on the problem, but typically ranges from a few hundred to a few thousand steps for deep networks.

### Gradient Clipping Implementation

When implementing gradient clipping, consider:

1. **Clipping threshold**: This is a hyperparameter that needs tuning; typical values range from 0.1 to 10.0
2. **Clipping method**: You can clip by global norm (most common) or clip each parameter's gradients individually
3. **Monitoring**: Keep track of how often gradients are clipped to gauge if the threshold is appropriate

## Combining with Other Tuning Techniques

Training stability interventions should be considered as part of the broader hyperparameter tuning process:

1. Early training instability interventions (warmup, initialization) should be addressed first, as they enable more reliable exploration of other hyperparameters
2. Once basic stability is achieved, you can more reliably tune other aspects like architecture, regularization, etc.
3. Gradient clipping parameters may need to be retuned when changing optimizer hyperparameters

```mermaid
flowchart TD
    subgraph "Training Stability in Tuning Process"
        start["Start Tuning"] --> stability["Address Basic Stability Issues"]
        stability --> explore["Explore Scientific Hyperparameters"]
        explore --> fine["Fine-tune Learning Dynamics"]
        
        stability --> s1["Learning Rate Warmup"]
        stability --> s2["Initialization"]
        stability --> s3["Gradient Clipping"]
        
        explore --> e1["Architecture Hyperparameters"]
        explore --> e2["Regularization Hyperparameters"]
        
        fine --> f1["Learning Rate Schedule"]
        fine --> f2["Optimizer-specific Parameters"]
        
        s1 --> valid["Validate with Isolation Plots"]
        s2 --> valid
        s3 --> valid
        e1 --> valid
        e2 --> valid
        f1 --> valid
        f2 --> valid
    end
```

Sources: [README.md:426-445](), [README.md:832-884]()

## Monitoring and Evaluation

### Training Curve Analysis

When evaluating whether stability interventions are working, look for:

1. Smooth decrease in training loss
2. Reduced variance in validation metrics
3. No sudden jumps or spikes in loss
4. No NaN or infinity values

### Comparative Analysis

To determine the effectiveness of stability interventions:

1. Run experiments with and without the intervention
2. Use isolation plots to compare performance with various hyperparameter settings
3. Check whether the intervention allows the use of higher learning rates that would otherwise cause instability

Sources: [README.md:904-922](), [README.md:965-976](), [README.md:1003-1035]()

## Summary

Training stability is a fundamental prerequisite for effective deep learning model tuning. By systematically identifying stability issues and applying appropriate interventions like learning rate warmup and gradient clipping, you can:

1. Enable reliable comparison between different model architectures and hyperparameters
2. Access higher learning rates that may improve model performance
3. Reduce training time by avoiding failed runs due to divergence
4. Achieve more consistent performance across different random seeds

Making training stability a priority early in your model development process creates a stronger foundation for all subsequent tuning efforts.

Sources: [README.md:100-111](), [README.md:832-884]()

---

# Page: Learning Rate Warmup

# Learning Rate Warmup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/beneficial_effect_warmup.png](assets/beneficial_effect_warmup.png)
- [assets/instability_during_warmup.png](assets/instability_during_warmup.png)

</details>



Learning rate warmup is a technique used to stabilize the early phases of neural network training by gradually increasing the learning rate from a small initial value to the desired learning rate. This page covers the purpose, implementation, and best practices for using learning rate warmup to prevent early training instability. For information about other training stability techniques like gradient clipping, see [Gradient Clipping](#6.2).

## Purpose and Mechanism

Learning rate warmup helps prevent early training instability by reducing the magnitude of parameter updates during the initial phase of training when gradients may be large and inconsistent. By starting with a very small learning rate and gradually increasing it, the model can settle into smoother regions of the loss landscape before taking larger optimization steps.

```mermaid
flowchart LR
    start["Start Training"] --> instability{"Early Training Instability?"}
    instability -->|"Yes"| warmup["Apply Learning Rate Warmup"]
    instability -->|"No"| normal["Use Normal Learning Rate Schedule"]
    warmup --> stable["Stabilized Training"]
    
    subgraph detection["Instability Detection"]
        check1["Large Gradient Magnitudes"]
        check2["Exploding Loss Values"]
        check3["NaN Values During Training"]
    end
    
    instability -.-> detection
```

Sources: README.md

## Common Warmup Strategies

Different warmup schedules can be used depending on the specific training scenario. The most common approaches are linear warmup, exponential warmup, and constant warmup followed by a transition to the main learning rate schedule.

```mermaid
graph TD
    subgraph "LearningRateSchedules"
        A["Linear Warmup"] -->|"After warmup period"| D["Main Learning Rate Schedule"]
        B["Exponential Warmup"] -->|"After warmup period"| D
        C["Constant Warmup"] -->|"After warmup period"| D
    end
    
    subgraph "WarmupParameters"
        P1["warmup_steps: Duration of warmup"]
        P2["init_lr: Initial learning rate"]
        P3["target_lr: Target learning rate"]
    end
```

Sources: README.md

## When to Use Learning Rate Warmup

Learning rate warmup is particularly useful in the following scenarios:

1. **Training Very Deep Networks**: Deeper networks often have more complex loss landscapes that benefit from careful initialization of optimization.
2. **Using Large Learning Rates**: When using large learning rates for better convergence, warmup can ease the transition to these higher values.
3. **When Experiencing Early Training Instability**: If you observe exploding gradients or NaN values in early training steps.
4. **Training with Large Batch Sizes**: Large batch training often requires higher learning rates, making the early training stage more unstable.

| Training Symptom | Without Warmup | With Warmup |
|------------------|----------------|-------------|
| Early loss spikes | Common | Reduced |
| Training divergence | More likely | Less likely |
| Early gradient magnitudes | Can be very large | Controlled growth |
| Final model performance | May be worse if training was unstable | Often better due to stabilized training |

Sources: README.md

## Diagnosing Early Training Instability

To determine if you need learning rate warmup, examine the loss curves and gradient statistics during the early phases of training.

```mermaid
flowchart TD
    start["Start Training Diagnostic"] --> sweep["Perform Learning Rate Sweep"]
    sweep --> metrics["Monitor Early Training Metrics"]
    metrics --> analyze["Analyze Training Behavior"]
    
    analyze -->|"Unstable"| decide["Need for Warmup?"]
    analyze -->|"Stable"| noWarmup["No Warmup Needed"]
    
    decide -->|"Yes"| apply["Apply Learning Rate Warmup"]
    decide -->|"No"| other["Consider Other Stability Techniques"]
    
    subgraph "EarlyTrainingSymptoms"
        s1["Loss Spikes or NaN"]
        s2["Exploding Gradients"]
        s3["Highly Erratic Validation Metrics"]
    end
    
    analyze -.-> EarlyTrainingSymptoms
```

Sources: README.md

## Learning Rate Warmup in the Training Pipeline

Learning rate warmup is typically implemented as part of the learning rate schedule in the optimization process. It interfaces with the optimizer and training loop to adjust the learning rate according to the current training step.

```mermaid
flowchart LR
    training["TrainingLoop"] --> optimizer["Optimizer"]
    optimizer --> lrSchedule["LearningRateSchedule"]
    
    subgraph "LearningRateSchedule"
        warmup["LearningRateWarmup"] --> mainSchedule["MainLearningRateSchedule"]
    end
    
    lrSchedule -->|"Current learning rate"| optimizer
    training -->|"Current step"| lrSchedule
```

Sources: README.md

## Implementation Considerations

When implementing learning rate warmup, consider the following parameters:

1. **Warmup Duration**: Typically a small fraction of the total training steps (e.g., 5-10%)
2. **Initial Learning Rate**: Usually orders of magnitude smaller than the target learning rate
3. **Warmup Schedule Shape**: Linear is most common, but exponential can sometimes perform better

This example shows a typical parameter configuration for learning rate warmup:

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Initial learning rate | 1e-6 to 1e-4 | Depends on optimizer, often 1/100 of target rate |
| Target learning rate | Problem-dependent | The learning rate you would use without warmup |
| Warmup steps | 100-5000 | Depends on batch size and dataset size |
| Schedule type | Linear | Linear increases are most commonly used |

Sources: README.md

## Monitoring Warmup Effectiveness

To ensure that warmup is working effectively, monitor the following metrics during the early phases of training:

1. **Loss Values**: Should decrease smoothly without spikes
2. **Gradient Norms**: Should remain within reasonable bounds
3. **Parameter Update Magnitude**: Should gradually increase during warmup

```mermaid
graph TD
    subgraph "WarmupMonitoring"
        M1["Loss Value Monitoring"]
        M2["Gradient Norm Tracking"]
        M3["Parameter Update Magnitude"]
        M4["Learning Rate Value"]
    end
    
    WarmupMonitoring -->|"Analysis"| D["Decision"]
    D -->|"Unstable"| A1["Extend Warmup Period"]
    D -->|"Too Slow"| A2["Shorten Warmup Period"]
    D -->|"Good"| A3["Keep Current Settings"]
```

Sources: README.md

## Learning Rate Warmup in Relation to Other Techniques

Learning rate warmup is often used in conjunction with other techniques to stabilize training:

```mermaid
flowchart TD
    start["Diagnose Training Instability"] --> type{"Instability Type?"}
    
    type -->|"Early Training"| early["Early Training Solutions"]
    type -->|"Mid-Training"| mid["Mid-Training Solutions"]
    type -->|"None"| stable["No Intervention"]
    
    early --> warmup["Learning Rate Warmup"]
    early --> clip1["Gradient Clipping"]
    early --> lower1["Lower Initial Learning Rate"]
    
    mid --> clip2["Gradient Clipping"]
    mid --> decay["Learning Rate Decay"]
    mid --> lower2["Lower Learning Rate"]
    
    warmup -->|"Still unstable?"| clip1
    clip1 -->|"Still unstable?"| lower1
```

Sources: README.md

## Best Practices for Learning Rate Warmup

1. **Start Simple**: Begin with linear warmup over a modest number of steps (5-10% of total training)
2. **Monitor Early Training**: Watch the loss curve closely during the warmup phase
3. **Combine with Proper Initialization**: Use appropriate weight initialization techniques alongside warmup
4. **Adapt to Batch Size**: For larger batch sizes, consider longer warmup periods
5. **Don't Over-Warmup**: Excessive warmup can slow down training unnecessarily

Sources: README.md

## Conclusion

Learning rate warmup is a simple yet effective technique for stabilizing early neural network training. When properly implemented, it can prevent training divergence and potentially improve final model performance. Like other hyperparameters, the optimal warmup settings may require tuning for your specific problem domain and model architecture. For additional training stability techniques, see [Gradient Clipping](#6.2).

Sources: README.md

---

# Page: Gradient Clipping

# Gradient Clipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/gradient_clipping.png](assets/gradient_clipping.png)

</details>



## Purpose and Scope

This document explains gradient clipping as a technique for stabilizing neural network training by preventing exploding gradients. We cover when to use gradient clipping, how to implement it, and best practices for tuning gradient clipping parameters. For information about other training stability techniques such as learning rate warmup, see [Learning Rate Warmup](#6.1).

## What is Gradient Clipping?

Gradient clipping is a technique that constrains the magnitude of gradients during backpropagation to prevent them from becoming excessively large. When gradients explode (grow to very large values), they can cause instability in the training process, resulting in divergent loss, NaN values, or poor model performance.

Gradient clipping works by scaling down gradient values when they exceed a predefined threshold, while preserving the direction of the gradients.

```mermaid
flowchart LR
    G["Compute Gradients"] --> N["Calculate Norm"]
    N --> D{"Norm > \nThreshold?"}
    D -->|Yes| C["Scale Down\nGradients"]
    D -->|No| P["Keep Original\nGradients"]
    C --> U["Update Parameters"]
    P --> U
```

Sources: README.md:915-922, README.md:865-879

## Types of Gradient Clipping

There are two main approaches to gradient clipping:

### 1. Global Norm Clipping

Global norm clipping (also called "clip by global norm") scales gradients based on their collective norm across all model parameters.

```mermaid
flowchart TD
    A["Calculate Gradient Vector g"] --> B["Compute Global Norm |g|"]
    B --> C{"Is |g| > threshold?"}
    C -->|Yes| D["Scale: g = g * (threshold / |g|)"]
    C -->|No| E["Keep Original g"]
    D --> F["Apply Gradient"]
    E --> F
```

### 2. Value Clipping

Value clipping (also called "clip by value") simply truncates individual gradient values that exceed the threshold, without considering their relationship to other gradients.

```mermaid
flowchart LR
    A["Calculate Gradients"] --> B["For Each Gradient Value"]
    B --> C{"Value > threshold?"}
    C -->|Yes| D["Set to +threshold"]
    C -->|No| E{"Value < -threshold?"}
    E -->|Yes| F["Set to -threshold"]
    E -->|No| G["Keep Original Value"]
    D --> H["Apply Modified Gradients"]
    F --> H
    G --> H
```

Sources: README.md:874-879

## When to Use Gradient Clipping

Gradient clipping is particularly useful in the following scenarios:

1. **Early Training Instability**: When models exhibit instability at the beginning of training.
2. **Deep Networks**: Very deep neural networks are more prone to exploding gradients.
3. **Recurrent Neural Networks (RNNs)**: Due to the repeated application of the same weights across time steps.
4. **High Learning Rates**: When using higher learning rates that might amplify gradient explosions.

### Diagnosing Gradient Instability

You can identify the need for gradient clipping by observing these symptoms:

- Training loss suddenly becomes NaN or extremely large
- Loss oscillates wildly between iterations
- Learning consistently fails at higher learning rates
- Early spikes in the training loss curve

```mermaid
flowchart TD
    start[Start] --> check1{"Training Loss\nBecomes NaN?"}
    check1 -->|Yes| clip["Apply Gradient Clipping"]
    check1 -->|No| check2{"Wild Loss\nOscillations?"}
    check2 -->|Yes| clip
    check2 -->|No| check3{"Unable to Use\nHigher Learning\nRates?"}
    check3 -->|Yes| clip
    check3 -->|No| check4{"Loss Spikes in\nEarly Training?"}
    check4 -->|Yes| clip
    check4 -->|No| noClip["Gradient Clipping\nMay Not Be Needed"]
```

Sources: README.md:865-879, README.md:915-922

## Implementing Gradient Clipping

Gradient clipping is typically applied after computing gradients but before updating model parameters. Most deep learning frameworks provide built-in functions for gradient clipping.

### Implementation in Training Pipeline

```mermaid
flowchart LR
    F["Forward Pass"] --> L["Compute Loss"]
    L --> B["Backward Pass\n(Calculate Gradients)"]
    B --> C["Apply Gradient Clipping"]
    C --> O["Optimizer Step\n(Update Parameters)"]
```

## Tuning Gradient Clipping Parameters

The main hyperparameter for gradient clipping is the clipping threshold. Setting this value requires balancing:

1. **Too small**: Severely restricts learning, slowing down training
2. **Too large**: Fails to prevent gradient explosions effectively

### Recommended Approach for Tuning

1. Start with a conservative threshold (e.g., 1.0 for global norm clipping)
2. Monitor the frequency of clipping during training
3. If clipping occurs too frequently, increase the threshold
4. If instability persists, decrease the threshold

### Interaction with Other Hyperparameters

Gradient clipping interacts significantly with other training hyperparameters:

```mermaid
graph TD
    GC["Gradient Clipping"] --- LR["Learning Rate"]
    GC --- OPT["Optimizer Choice"]
    GC --- WU["Learning Rate Warmup"]
    GC --- BS["Batch Size"]
    
    LR -->|"Higher rates may\nrequire more clipping"| INT1["Stronger interaction"]
    WU -->|"Both address early\ntraining instability"| INT2["May be redundant\nwhen used together"]
    OPT -->|"Adaptive optimizers\nmay need less clipping"| INT3["Moderate interaction"]
    BS -->|"Smaller batches have\nnoisier gradients"| INT4["Moderate interaction"]
```

Sources: README.md:621-639, README.md:863-879

## Common Patterns of Stability Issues

The effectiveness of gradient clipping depends on the type of instability your model is experiencing:

### Early Training Instability

Gradient clipping is especially effective for addressing instability at the beginning of training. The following table compares when to use gradient clipping versus other stability techniques:

| Problem | Gradient Clipping | Learning Rate Warmup | Lower Learning Rate |
|---------|-------------------|----------------------|---------------------|
| Early training instability | ✓ | ✓ | ✓ |
| Mid-training instability | ✓ | ✗ | ✓ |
| Exploding gradients | ✓ | ✗ | ✓ |
| Vanishing gradients | ✗ | ✗ | ✗ |

Sources: README.md:863-879, README.md:915-922

## Visualizing the Effect of Gradient Clipping

To assess whether gradient clipping is helping, monitor these metrics:

1. **Gradient norm distribution** over time
2. **Training loss** stability with and without clipping
3. **Number of clipping events** per epoch

When gradient clipping is properly tuned, you should observe:
- More stable training loss curves
- Fewer loss spikes early in training
- Ability to use higher learning rates

```mermaid
flowchart TD
    MC["Monitor Gradient Clipping Effects"] --> GN["Track Gradient Norms"]
    MC --> LC["Count Clipping Events"]
    MC --> TL["Observe Training Loss Stability"]
    
    GN --> D1["If norms consistently hit threshold,\nadjust clipping value"]
    LC --> D2["If too many clipping events,\nconsider architectural changes"]
    TL --> D3["If loss still unstable,\ncombine with other techniques"]
```

Sources: README.md:875-879, README.md:915-922, README.md:663-665

## Best Practices

1. **Always consider gradient clipping for:**
   - Very deep networks
   - RNNs and LSTMs
   - Models prone to stability issues

2. **Combine with other stability techniques:**
   - Learning rate warmup for early training stability
   - Proper weight initialization
   - Learning rate scheduling

3. **Monitor effectiveness:**
   - Track the gradient norm distribution
   - Observe training loss for unusual spikes
   - Count the frequency of clipping events

4. **Remember that gradient clipping is a nuisance hyperparameter:**
   - It should be tuned separately for each configuration of scientific hyperparameters
   - Its optimal value may change when model architecture or optimizer changes

Sources: README.md:621-639, README.md:863-879, README.md:915-922

## Summary

Gradient clipping is an effective technique for addressing training instability, particularly in the early phases of training. By constraining gradient magnitudes, it prevents the detrimental effects of exploding gradients while preserving gradient directions. Proper implementation and tuning of gradient clipping can enable the use of higher learning rates and more aggressive optimization strategies, ultimately leading to better model performance.

---

# Page: Training Pipeline Optimization

# Training Pipeline Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers optimizations for your deep learning training pipeline beyond hyperparameter tuning and model architecture selection. We focus on practical techniques to improve efficiency, reliability, and performance of the training process itself. For information about hyperparameter tuning strategies, see [Incremental Tuning Strategy](#3), and for training duration decisions, see [Training Duration Decisions](#5).

## Overview of Pipeline Optimization Areas

Training pipeline optimization ensures your experiments run efficiently and produce reliable results. While hyperparameters heavily influence model performance, the training infrastructure itself can become a bottleneck if not properly optimized.

```mermaid
flowchart TB
    subgraph "Training Pipeline Optimization"
        input["Input Pipeline Optimization"]
        eval["Evaluation Strategy"]
        checkpoint["Checkpoint Management"]
        multihost["Multi-Host Considerations"]
        batchnorm["Batch Normalization Implementation"]
    end

    input --> |"Feeds data to"| train["Training Loop"]
    eval --> |"Monitors"| train
    train --> |"Produces"| checkpoint
    multihost --> |"Affects"| input
    multihost --> |"Affects"| train
    multihost --> |"Affects"| eval
    multihost --> |"Affects"| checkpoint
    batchnorm --> |"Affects"| train
    batchnorm --> |"Affects"| multihost
```

Sources: [README.md:1368-1586](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Input Pipeline Optimization

The input pipeline is often a hidden bottleneck in training performance. An optimized input pipeline ensures your accelerators (GPUs/TPUs) are consistently supplied with data, preventing idle time.

```mermaid
flowchart LR
    subgraph "Input Pipeline"
        direction LR
        load["Data Loading"] --> preprocess["Preprocessing"]
        preprocess --> prefetch["Prefetching"]
        prefetch --> batch["Batching"]
    end

    subgraph "Common Bottlenecks"
        direction TB
        network["Network I/O Latency"]
        online["Expensive Online Preprocessing"]
        sync["Synchronization Barriers"]
    end

    subgraph "Solutions"
        direction TB
        colocation["Data Colocation"]
        offline["Offline Preprocessing"]
        remove["Remove Unused Features Early"]
        replicate["Increase Pipeline Replication"]
    end

    network -.-> load
    online -.-> preprocess
    sync -.-> batch
    
    colocation --> network
    offline --> online
    remove --> preprocess
    replicate --> load
```

### Diagnosing Input Pipeline Bottlenecks

Use an appropriate profiler to identify bottlenecks:
- For JAX: Perfetto
- For TensorFlow: TensorFlow profiler

### Common Bottlenecks and Solutions

| Bottleneck | Description | Solution |
|------------|-------------|----------|
| Data not colocated | Reading training data over a network | Store data on same machine or use local caching |
| Expensive preprocessing | Heavy transformation of examples during training | Preprocess data offline and save results |
| Synchronization barriers | Operations that block pipeline prefetching | Remove unnecessary synchronization points |

### Optimization Techniques

1. **Prefetching**: Implement prefetching to prepare the next batch while the current batch is being processed
   ```python
   # Example in TensorFlow
   dataset = dataset.prefetch(buffer_size)
   ```

2. **Feature Pruning**: Remove unused features as early as possible in the pipeline

3. **Parallelized Data Generation**: Increase the number of jobs generating examples
   ```python
   # Example with TensorFlow Data Service
   dataset = dataset.apply(tf.data.experimental.service.distribute())
   ```

Sources: [README.md:1370-1398](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Evaluation Strategy

A proper evaluation strategy is crucial for monitoring training progress and selecting the best model. It's important to distinguish between different evaluation settings and implement periodic evaluations efficiently.

```mermaid
flowchart TD
    subgraph "Evaluation Types"
        online["Online Evaluation\n(Production Environment)"]
        offline["Offline Evaluation\n(Representative Datasets)"]
        periodic["Periodic Evaluations\n(During Training)"]
    end

    subgraph "Periodic Evaluation Implementation"
        freq["Regular Step Intervals"]
        batch["Larger Batch Sizes"]
        partial["Handle Partial Batches"]
        metrics["Save Metrics & Predictions"]
    end

    subgraph "Sample Selection"
        size["Adequate Sample Size"]
        balance["Handle Class Imbalance"]
        represent["Representative of Test Set"]
    end

    periodic --> freq
    periodic --> batch
    periodic --> partial
    periodic --> metrics
    
    periodic --> sample["Evaluation Sample"]
    sample --> size
    sample --> balance
    sample --> represent

    online -->|"Gold standard\nbut impractical\nduring development"| impl["Implementation Decision"]
    offline -->|"Comprehensive\nbut expensive"| impl
    periodic -->|"Practical proxy\nduring training"| impl
```

### Evaluation Settings

1. **Online Evaluation**: Metrics collected when the model serves predictions in production
2. **Offline Evaluation**: Metrics collected on representative datasets offline
3. **Periodic Evaluations**: Metrics collected during training as a proxy for offline evaluation

### Setting Up Periodic Evaluations

- **Batch Size**: Use at least as large a batch size as training (model activations don't need to be maintained)
- **Evaluation Frequency**: Run at regular step intervals, not time intervals
- **Partial Batches**: Ensure proper weighting of padded examples to prevent biased loss calculations
- **Artifacts**: Save sufficient information for offline analysis, including individual predictions for debugging

### Choosing an Evaluation Sample

When the full evaluation set is too large:

- Ensure the sampled dataset performance matches that of the full dataset
- Sample size should be large enough for statistical significance but small enough for rapid evaluation
- For imbalanced datasets, consider logging the actual number of examples predicted correctly per class

Sources: [README.md:1401-1507](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Checkpoint Management

Proper checkpoint management ensures you can recover from training interruptions and select the best model version from a training run.

```mermaid
flowchart TB
    subgraph "Checkpoint Management"
        save["Periodic Checkpoint Saving"]
        track["Track N-Best Checkpoints"]
        select["Retrospective Selection"]
    end

    subgraph "Benefits"
        interrupt["Recovery from Interruptions"]
        fluctuate["Handle Performance Fluctuations"]
        optimal["Optimal Model Selection"]
    end

    train["Training Loop"] --> |"Produces"| save
    save --> track
    track --> |"After Training\nCompletes"| select
    select --> final["Final Model"]
    
    save --> interrupt
    track --> fluctuate
    select --> optimal
```

### Best Practices for Checkpoint Management

1. **Fixed Training Duration**: Run training for a predetermined number of steps
2. **Track Best Checkpoints**: Maintain a record of the N best checkpoints based on validation performance
3. **Retrospective Selection**: After training completes, select the best checkpoint rather than using early stopping
4. **Checkpoint Frequency**: Balance between frequent checkpointing and storage/computation costs

Retrospective optimal checkpoint selection is preferred over prospective early stopping because:
- It provides a more reliable selection mechanism
- It doesn't introduce the complexity of stopping criteria
- It allows for full utilization of the allocated training budget

Sources: [README.md:1509-1527](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Multi-Host Considerations

When scaling training across multiple machines, additional considerations are needed to maintain correctness and efficiency.

```mermaid
flowchart TB
    subgraph "Multi-Host Training"
        host1["Host 1\n(Primary)"]
        host2["Host 2"]
        host3["Host 3"]
    end

    subgraph "Critical Considerations"
        logging["Single-Host Logging"]
        bn["Batch Norm Synchronization"]
        rng["RNG Seed Management"]
        data["Data Sharding"]
    end

    host1 <-->|"Parameter\nSynchronization"| host2
    host1 <-->|"Parameter\nSynchronization"| host3
    host2 <-->|"Parameter\nSynchronization"| host3
    
    host1 -->|"Handles"| logging
    host1 -->|"Manages"| checkpoint["Checkpointing"]
    
    bn -->|"Affects"| host1
    bn -->|"Affects"| host2
    bn -->|"Affects"| host3
    
    rng -->|"Same seeds for\ninitialization"| init["Model Initialization"]
    rng -->|"Different seeds\nfor data ops"| data
    
    data -->|"Shard 1"| host1
    data -->|"Shard 2"| host2
    data -->|"Shard 3"| host3
```

### Key Multi-Host Best Practices

1. **Centralized Logging and Checkpointing**: 
   - Ensure only one host (typically host 0) handles logging and checkpoint writing
   - Prevents duplication and potential file corruption

2. **Batch Normalization Synchronization**:
   - Synchronize batch norm statistics across hosts before evaluation or checkpointing
   - Ensures consistent behavior in both training and inference

3. **RNG Seed Management**:
   - Use identical seeds across hosts for model initialization
   - Use different seeds across hosts for data operations (shuffling, augmentation)
   - Clearly distinguish between these two types of randomness in your code

4. **Data Sharding**:
   - Distribute data files across hosts for improved I/O performance
   - Ensure no duplication or skipping of examples across hosts

Sources: [README.md:1574-1585](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Batch Normalization Implementation Details

Batch normalization requires special consideration, especially in multi-device settings.

```mermaid
flowchart TB
    subgraph "Batch Norm Considerations"
        stats["Statistics Calculation"]
        ghost["Ghost Batch Norm"]
        ema["Exponential Moving Average"]
    end

    subgraph "Batch Size Impact"
        virtual["Virtual Batch Size\n(for statistics)"]
        total["Total Batch Size\n(for gradient)"]
    end
    
    stats -->|"Per-device\nor synchronized"| implementation["Implementation Decision"]
    ghost -->|"Use ~64 examples\nfor statistics"| implementation
    ema -->|"Synchronize before\ncheckpointing"| implementation
    
    implementation --> virtual
    implementation --> total
    
    virtual -->|"Decoupled from"| total
```

### Implementation Considerations

1. **Statistics Calculation**: 
   - In multi-device settings, batch statistics differ on each device unless synchronized
   - Some implementations calculate statistics using only a subset of examples (~64) which can improve performance

2. **Ghost Batch Normalization**:
   - Decouples the batch size used for gradient computation from the one used for normalization statistics
   - Particularly useful for batch size comparisons
   - Implementation should correctly handle the case where per-device batch size > virtual batch size

3. **Exponential Moving Averages (EMA)**:
   - Used in test/inference mode
   - Should be synchronized before saving in checkpoints
   - Some implementations only save the EMA from the first device, which can lead to inconsistencies

Sources: [README.md:1550-1572](https://github.com/google-research/tuning_playbook/blob/main/README.md)

## Experiment Tracking

Proper tracking of experiments helps maintain visibility into your optimization progress and ensures reproducibility.

```mermaid
flowchart LR
    subgraph "Experiment Tracking"
        name["Study Name"]
        config["Configuration Link"]
        notes["Study Description"]
        trials["Number of Trials"]
        perf["Best Checkpoint Performance"]
        repro["Reproduction Commands"]
    end

    name --> tracker["Tracking System"]
    config --> tracker
    notes --> tracker
    trials --> tracker
    perf --> tracker
    repro --> tracker
    
    tracker --> analysis["Analysis & Comparison"]
    tracker --> decision["Optimization Decisions"]
    tracker --> reproduce["Reproducibility"]
```

### Essential Tracking Information

| Information | Purpose |
|-------------|---------|
| Study name | Uniquely identify the experiment |
| Configuration link | Reference to the configuration used |
| Study description | Brief explanation of the experiment's purpose |
| Number of trials | Track the scope of the experiment |
| Best performance | Record the validation performance of the best checkpoint |
| Reproduction commands | Allow exact reproduction of the experiment |

Remember: Untracked experiments might as well not exist. Find a tracking system that captures at least the information listed above and is convenient for the team.

Sources: [README.md:1529-1547](https://github.com/google-research/tuning_playbook/blob/main/README.md)

---

# Page: Input Pipeline Optimization

# Input Pipeline Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical overview of diagnosing and resolving input pipeline bottlenecks in deep learning training systems. An optimized input pipeline ensures that your model training isn't limited by data loading, allowing your accelerators (GPUs/TPUs) to operate at maximum efficiency. For information about evaluation strategies during training, see [Evaluation Strategy](#7.2).

## Diagnosing Input Pipeline Bottlenecks

To determine if your pipeline is input-bound (meaning the training process is waiting for data), use an appropriate profiler for your framework:

- For JAX: [Perfetto](https://jax.readthedocs.io/en/latest/profiling.html)
- For TensorFlow: [TensorFlow Profiler](https://www.tensorflow.org/guide/profiler)

When examining profiler output, look for metrics indicating that accelerators are idle while waiting for data.

### Input Pipeline in Training System Architecture

```mermaid
graph LR
    DataStorage["Data Storage"] --> InputPipeline["Input Pipeline"]
    InputPipeline --> TrainingLoop["Training Loop"]
    TrainingLoop --> ModelUpdate["Model Update"]
    ModelUpdate --> TrainingLoop
    
    subgraph InputBound["Input Bound Region"]
        InputPipeline
    end
    
    subgraph ComputeBound["Compute Bound Region"]
        TrainingLoop
        ModelUpdate
    end
```

Sources: [README.md:1370-1376]()

## Common Causes of Input Pipeline Bottlenecks

Input pipeline bottlenecks can significantly impact training throughput. The most common causes include:

### 1. Data Location Issues
When data are not colocated with the training process, I/O latency can become a major bottleneck. This typically happens when reading training data over a network rather than from local storage.

### 2. Processing Overhead
Expensive online data preprocessing operations can create bottlenecks. When possible, consider performing these operations offline and saving the results.

### 3. Synchronization Barriers
Unintentional synchronization points can interfere with data pipeline prefetching. For example, synchronizing metrics between device and host in CommonLoopUtils creates a barrier.

```mermaid
graph TD
    SlowDataLoading["Data Location Issues"] --> ColocateData["Solution: Colocate Data with Training"]
    SlowDataLoading --> EfficientFormats["Solution: Use Efficient Data Formats"]
    
    ProcessingOverhead["Processing Overhead"] --> OfflinePreprocessing["Solution: Offline Preprocessing"]
    ProcessingOverhead --> ParallelizeProcessing["Solution: Parallelize Processing"]
    
    SyncBarriers["Synchronization Barriers"] --> AvoidSync["Solution: Remove Unnecessary Sync"]
    SyncBarriers --> AsyncOps["Solution: Use Asynchronous Operations"]
```

Sources: [README.md:1380-1390]()

## Optimized Input Pipeline Architecture

An optimized input pipeline consists of several key components, carefully designed to minimize bottlenecks:

```mermaid
graph LR
    DataStorage["Data Storage"] --> DataLoading["Data Loading"]
    DataLoading --> DataFiltering["Feature Filtering"]
    DataFiltering --> Preprocessing["Preprocessing"]
    Preprocessing --> Batching["Batching"]
    Batching --> Prefetching["Prefetching"]
    Prefetching --> TrainingLoop["Training Loop"]
    
    subgraph Parallelized["Parallelized Components"]
        DataLoading
        DataFiltering
        Preprocessing
    end
    
    subgraph OptimizedTransfer["Data Transfer Optimization"]
        Batching
        Prefetching
    end
```

Sources: [README.md:1391-1399]()

## Best Practices for Input Pipeline Optimization

### Prefetching Data

Prefetching is a critical technique that overlaps data loading and preprocessing with model computation. Implement prefetching in your input pipeline to ensure data is ready when the model needs it.

For TensorFlow, use `tf.data.Dataset.prefetch` to instruct the pipeline to prepare the next batch while the current batch is being processed:

```python
dataset = dataset.prefetch(buffer_size=tf.data.AUTOTUNE)
```

Sources: [README.md:1392-1393]()

### Remove Unused Features Early

Filtering out unnecessary features and metadata as early as possible in the pipeline reduces memory usage and processing overhead. This is particularly important when working with large datasets containing many features that aren't needed for training.

Sources: [README.md:1394-1395]()

### Distribute Data Processing

Increase the replication of jobs generating examples for the input pipeline. For TensorFlow, consider using the `tf.data.experimental.service` to distribute data processing across multiple workers:

```python
dataset = dataset.apply(tf.data.experimental.service.distribute(
    processing_mode="distributed_epoch", service="grpc://tf-data-service:5000"))
```

Sources: [README.md:1396-1399]()

## Framework-Specific Considerations

### TensorFlow Optimization

TensorFlow provides several specific mechanisms for optimizing input pipelines:

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| tf.data service | Distribute data processing | Use `tf.data.experimental.service` |
| Caching | Avoid redundant computation | Use `dataset.cache()` |
| Snapshot | Save preprocessed data | Use `dataset.snapshot()` |
| Vectorized mapping | Accelerate transformations | Use `dataset.map(..., num_parallel_calls=AUTOTUNE)` |

### JAX Optimization

When working with JAX, consider these optimization strategies:

1. Overlap data loading and computation with threaded data loaders
2. Use NumPy for initial data processing before transferring to JAX
3. Leverage `jax.device_put_replicated` for efficient data distribution in multi-device settings

Sources: [README.md:1376-1378]()

## Balancing Optimization Tradeoffs

Input pipeline optimization often involves tradeoffs between:

- CPU utilization vs. memory consumption
- Preprocessing speed vs. storage requirements
- Code complexity vs. performance gains

The optimal strategy depends on your specific hardware configuration, model architecture, and dataset characteristics. Use profiling tools to guide your optimization efforts and focus on resolving the most significant bottlenecks first.

## Monitoring and Progressive Optimization

Adopt an incremental approach to input pipeline optimization:

1. Establish a baseline with profiling
2. Identify the most significant bottleneck
3. Apply a single optimization
4. Measure the impact
5. Repeat until the input pipeline is no longer the limiting factor

This systematic approach prevents premature optimization and ensures that engineering effort is directed where it will have the most impact.

Sources: [README.md:1379-1380]()

---

# Page: Evaluation Strategy

# Evaluation Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/basic_isolation_plot.png](assets/basic_isolation_plot.png)
- [assets/validation_error_vs_num_trials.png](assets/validation_error_vs_num_trials.png)

</details>



This section provides best practices for model evaluation during the training of deep learning models. Proper evaluation is essential for tracking training progress, detecting issues early, and selecting optimal model checkpoints. For information about managing checkpoints once they've been saved, see [Checkpoint Management](#7.3).

## Evaluation Timeline

Model evaluation must be conducted thoughtfully throughout training to balance computational overhead against the need for insights about model performance.

```mermaid
flowchart TD
    A["Training Loop"] -->|"Periodic Evaluation"| B["Evaluation Phase"]
    B -->|"Metrics Collection"| C["Evaluation Metrics"]
    C -->|"Analysis & Decision"| D{"Continue or Stop?"}
    D -->|"Continue Training"| A
    D -->|"Early Stopping"| E["Final Model Selection"]
    
    subgraph evaluation_schedule ["When to Evaluate"]
        F1["Fixed Step Intervals"]
        F2["Exponentially Increasing Intervals"]
        F3["Epoch-Based Evaluation"]
    end
    
    B --- evaluation_schedule
```

**Evaluation frequency recommendations:**

| Training Context | Recommended Evaluation Frequency |
|------------------|----------------------------------|
| Initial exploration | Frequent (every 100-1000 steps) |
| Short training runs | Every 5-10% of total steps |
| Long training runs | Exponentially increasing intervals |
| Training near completion | More frequent to catch final improvements |

Sources: [README.md:902-996]()

## Online vs. Offline Evaluation

Two complementary evaluation approaches should be considered for comprehensive model assessment.

```mermaid
flowchart LR
    A["Training Process"] -->|"Save"| B["Checkpoints"]
    A -->|"Immediate Feedback"| C["Online Evaluation"]
    B -->|"Post-Training Analysis"| D["Offline Evaluation"]
    
    subgraph online ["Online Evaluation"]
        O1["Lightweight"]
        O2["Limited Metrics"]
        O3["Quick Feedback"]
        O4["Guides Training"]
    end
    
    subgraph offline ["Offline Evaluation"]
        F1["Comprehensive"]
        F2["Full Validation Set"]
        F3["Multiple Metrics"]
        F4["Best Checkpoint Selection"]
    end
    
    C --- online
    D --- offline
```

### Online Evaluation

Online evaluation occurs during training and provides immediate feedback on model performance:

- **Purpose**: Detection of training issues (instability, overfitting)
- **Scope**: Typically uses a subset of validation data or key metrics
- **Frequency**: Regular intervals throughout training
- **Influence**: May trigger early stopping or hyperparameter adjustments

### Offline Evaluation 

Offline evaluation is performed after training completes:

- **Purpose**: Final model selection and comprehensive assessment
- **Scope**: Complete validation set with full metrics suite
- **Resource usage**: Can be computationally intensive but doesn't interrupt training
- **Application**: Retrospective checkpoint selection

Sources: [README.md:831-840]()

## Detecting Training Issues Through Evaluation

Regular evaluation helps identify common training problems that require intervention.

```mermaid
flowchart TD
    A["Regular Evaluation"] --> B["Training Curve Analysis"]
    B --> C{"Issue Detection"}
    
    C -->|"Increasing Validation Error"| D["Overfitting"]
    C -->|"High Variance Between Steps"| E["Training Instability"]
    C -->|"Plateaued Performance"| F["Convergence"]
    C -->|"Still Improving at End"| G["Insufficient Training"]
    
    D -->|"Add Regularization"| H["Solutions"]
    E -->|"Learning Rate Adjustments"| H
    F -->|"Stop Training or Change Strategy"| H
    G -->|"Extend Training Duration"| H
```

### Key Patterns to Monitor

- **Problematic overfitting**: Validation error increases while training error continues to decrease
- **Step-to-step variance**: High variance in metrics between evaluation points may indicate instability
- **Improvement trajectory**: Whether metrics are still improving at the end of training helps determine if more training steps are needed
- **Convergence timing**: Performance saturation long before the final step suggests potential for shorter training runs

Sources: [README.md:921-992]()

## Retrospective Checkpoint Selection

After completing training, choose the best checkpoint using a well-defined selection strategy.

```mermaid
flowchart LR
    A["Training Process"] -->|"Generate"| B["Multiple Checkpoints"]
    B -->|"Evaluate"| C["Checkpoint Evaluation"]
    C -->|"Select Based on Criteria"| D["Final Model Selection"]
    
    subgraph selection_strategies ["Selection Strategies"]
        S1["Best Validation Performance"]
        S2["Best Recent Checkpoint"]
        S3["Ensemble of Checkpoints"]
    end
    
    C --- selection_strategies
```

### Selection Criteria Options

| Selection Method | Description | Best Used When |
|------------------|-------------|---------------|
| Best overall | Checkpoint with highest validation performance | Training is stable |
| Best of last N | Best performing checkpoint from the final N steps | Late training improvements are important |
| Moving average | Use parameter averaging (e.g., Polyak) across checkpoints | Step-to-step variance is high |
| Ensemble | Combine predictions from multiple checkpoints | Resources allow for multiple model serving |

Sources: [README.md:958-976]()

## Implementation Considerations

When implementing an evaluation strategy, consider these technical factors:

### Validation Data Management

- **Consistency**: Use the same validation dataset throughout training for comparable metrics
- **Representative sampling**: Ensure validation data reflects real-world distribution
- **Size considerations**: Balance between statistical significance and evaluation speed

### Performance Optimization

- **Parallel evaluation**: Run evaluation in a separate thread or process while training continues
- **Caching**: Cache preprocessed validation data to avoid redundant computation
- **Resource allocation**: Dedicate specific hardware resources for evaluation to minimize impact on training

### Metrics Collection System

```mermaid
flowchart TD
    A["Raw Model Outputs"] -->|"Compute"| B["Primary Metrics"]
    B -->|"Derive"| C["Secondary Metrics"]
    C -->|"Log"| D["Metrics Storage"]
    D -->|"Visualize"| E["Training Curves"]
    D -->|"Analyze"| F["Model Comparison Tools"]
    
    subgraph metrics ["Common Metrics"]
        M1["Loss Values"]
        M2["Accuracy Metrics"]
        M3["Problem-Specific Metrics"]
    end
    
    B --- metrics
```

### Multi-Host Considerations

For distributed training across multiple hosts:

- **Consistent evaluation**: Ensure all hosts use the same validation data split and evaluation code
- **Synchronized timing**: Coordinate when evaluations occur to avoid resource contention
- **Aggregation strategy**: Decide how to combine results when evaluation is distributed

Sources: [README.md:835-854](), [README.md:954-976]()

## Common Pitfalls to Avoid

| Pitfall | Consequence | Solution |
|---------|-------------|----------|
| Insufficient evaluation frequency | Missed training issues | Schedule regular evaluations, especially in key training phases |
| Evaluation on training data only | Overestimation of model performance | Always include separate validation data |
| Small validation sets | High variance in evaluation metrics | Use adequately sized validation sets |
| Computationally expensive evaluation | Training slowdown | Optimize evaluation code and consider parallel execution |
| Inconsistent evaluation protocol | Non-comparable results | Standardize evaluation across experiments |

By thoughtfully implementing these evaluation strategy recommendations, you can gain deeper insights into your model's behavior, catch training issues early, and select optimal models for deployment.

Sources: [README.md:902-996](), [README.md:835-840]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the checkpoint management component of the deep learning tuning pipeline. Checkpoint management involves periodically saving model states during training and implementing strategies to select the best checkpoint for evaluation or deployment. Effective checkpoint management ensures training resilience against failures and optimizes model selection for best performance.

For information about evaluating models during the training process, see [Evaluation Strategy](#7.2). For details on training duration considerations, see [Training Duration Decisions](#5).

Sources: [README.md:1508-1528]()

## Key Concepts

### Periodic Checkpointing

Checkpoint management begins with saving the state of a model at regular intervals during training. This provides:

1. **Training resilience**: Protection against unexpected interruptions (hardware failures, preemptions)
2. **Performance tracking**: The ability to evaluate model states across the training timeline
3. **Optimization analysis**: Insights into training dynamics and convergence patterns

### Retrospective Optimal Checkpoint Selection

This is the recommended approach for checkpoint management in the tuning playbook:

```mermaid
flowchart TD
    A["Training Process"] -->|"Regular intervals"| B["Save Checkpoints"]
    B --> C["Evaluate Checkpoints"]
    C --> D["Track N Best Checkpoints"]
    E["Training Complete"] --> F["Retrospective Selection"]
    F -->|"Choose best from all checkpoints"| G["Final Model"]
```

Unlike early stopping, which terminates training when performance plateaus, retrospective selection:

1. Runs training for a predetermined, fixed number of steps
2. Tracks the best N checkpoints based on validation metrics
3. Selects the optimal checkpoint after training completes

Sources: [README.md:1508-1528](), [README.md:1190-1194]()

## Implementation Details

### Saving Checkpoints

Most deep learning frameworks provide built-in functionality for checkpoint management. The key implementation components include:

- Setting checkpoint frequency (regular step intervals, not time intervals)
- Defining storage location and structure
- Configuring retention policies (how many checkpoints to keep)

During training, checkpoints should be saved at regular step intervals to make analysis more consistent. This also helps detect potential issues like test data leakage, which can show up as periodicity in validation metrics.

```mermaid
sequenceDiagram
    participant T as "Training Loop"
    participant C as "Checkpoint Manager"
    participant D as "Disk Storage"
    participant E as "Evaluator"
    
    loop Every checkpoint_frequency steps
        T->>C: "Request checkpoint save"
        C->>D: "Save model state"
        C->>E: "Trigger evaluation"
        E->>C: "Return validation metrics"
        C->>C: "Update best checkpoints list"
    end
    
    Note over T,C: Training complete
    T->>C: "Request best checkpoint"
    C->>D: "Retrieve best checkpoint"
    C->>T: "Return best model"
```

Sources: [README.md:1508-1528](), [README.md:1456-1457]()

### Best Checkpoint Tracking

To implement retrospective optimal checkpoint selection:

1. **Track performance**: Record validation metrics for each checkpoint
2. **Maintain ranked list**: Keep a sorted list of the N best checkpoints based on validation performance
3. **Update dynamically**: Update this list as new checkpoints are evaluated

The best checkpoint is often not the final one, particularly when validation performance fluctuates around a stable value later in training.

Sources: [README.md:1519-1522]()

## Best Practices

### Checkpoint Frequency and Storage

| Consideration | Recommendation |
|---------------|----------------|
| Frequency | Save at regular step intervals, not time intervals |
| Storage strategy | Keep only the N best checkpoints to manage storage usage |
| Evaluation timing | Align checkpoint saving with evaluation cycles |
| Compression | Consider compression techniques for large models |

Sources: [README.md:1515-1528]()

### Fixed Training Duration

Run training for a predetermined number of steps rather than using early stopping:

- Pre-specify the trial budget (max_train_steps)
- Preserve the N best checkpoints throughout training
- Select the best checkpoint retrospectively

This approach is superior to early stopping because:
- It provides a complete view of training dynamics
- It avoids premature termination before temporary plateaus
- It enables fair comparison between different models and hyperparameters

Sources: [README.md:1522-1528]()

### Multi-Host Considerations

When implementing checkpoint management in distributed training environments:

- Only save checkpoints from the primary host to avoid conflicts
- Ensure batch normalization statistics are synchronized across hosts before checkpointing
- Implement proper locking mechanisms to prevent corruption during checkpoint writing

```mermaid
flowchart TD
    subgraph "Distributed Training System"
        A["Training Coordinator"] -->|"Checkpoint signal"| B["Host 1 (Primary)"]
        A -->|"Wait for checkpoint"| C["Host 2"]
        A -->|"Wait for checkpoint"| D["Host 3"]
        
        B -->|"1. Sync batch norm"| E["Batch Norm Synchronization"]
        E -->|"2. Save checkpoint"| F["Checkpoint Storage"]
        F -->|"3. Signal completion"| A
        
        A -->|"Resume training"| B
        A -->|"Resume training"| C
        A -->|"Resume training"| D
    end
```

Sources: [README.md:1574-1586]()

## Relationship to Other Components

Checkpoint management is tightly integrated with several other components of the tuning playbook:

1. **Evaluation Strategy**: Checkpoint evaluation provides the metrics needed for ranking and selection
2. **Training Duration Decisions**: Determines how many steps to train before selecting the best checkpoint
3. **Input Pipeline Optimization**: Affects how quickly checkpoints can be saved and loaded
4. **Multi-Host Training**: Requires special considerations for synchronization

| Component | Interaction with Checkpoint Management |
|-----------|----------------------------------------|
| Evaluation Strategy | Provides metrics for ranking checkpoints |
| Training Duration | Influences total number of checkpoints |
| Batch Normalization | Statistics must be synchronized before checkpointing in multi-host settings |
| Experiment Tracking | Best checkpoint information should be logged for reproducibility |

Sources: [README.md:1442-1444](), [README.md:1575-1581]()

## Common Pitfalls to Avoid

1. **Insufficient checkpointing**: Not saving checkpoints frequently enough, missing potential best models
2. **Early stopping bias**: Prematurely terminating training based on validation plateaus
3. **Last checkpoint fallacy**: Assuming the final checkpoint is the best one
4. **Improper multi-host synchronization**: Not properly coordinating checkpoint saving across hosts
5. **Storage exhaustion**: Not implementing proper retention policies for checkpoints

Sources: [README.md:1519-1522](), [README.md:1575-1586]()

## Implementation Example: Checkpoint Management Flow

```mermaid
stateDiagram-v2
    [*] --> Training
    
    state Training {
        [*] --> Step
        Step --> Evaluation: Every eval_frequency steps
        Evaluation --> UpdateBestList: Track performance
        UpdateBestList --> Step: Continue training
        Step --> Step: Next step
        Step --> [*]: Reach max_train_steps
    }
    
    Training --> SelectBest: Training complete
    SelectBest --> LoadBest: Identify best checkpoint
    LoadBest --> [*]: Deploy model
    
    state SelectBest {
        [*] --> RankCheckpoints
        RankCheckpoints --> FindBest
        FindBest --> [*]
    }
```

Sources: [README.md:1508-1528]()

## Conclusion

Effective checkpoint management is crucial for both practical and scientific aspects of deep learning tuning. By implementing retrospective optimal checkpoint selection and following the best practices outlined in this document, you can ensure your training pipeline is resilient to failures and consistently selects the best-performing models.

Remember that running for a fixed number of steps and retrospectively selecting the best checkpoint is preferred over early stopping, as it provides a more comprehensive view of model performance throughout training.

Sources: [README.md:1522-1528]()

---

# Page: Multi-Host Considerations

# Multi-Host Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides technical guidance for implementing and managing distributed training across multiple host machines. For information about single-host optimizations, see [Input Pipeline Optimization](#7.1). For batch normalization implementation details, which become especially important in a multi-host setting, see [Batch Normalization Implementation Details](#7.3).

## Overview

Distributing deep learning workloads across multiple hosts can significantly improve training speed and enable larger models, but introduces additional complexity. This document outlines the key technical considerations and potential pitfalls when implementing multi-host training.

```mermaid
flowchart LR
    subgraph "Multi-Host Training System"
        direction TB
        A["Training Coordination"] --> B["Data Management"]
        A --> C["Host Synchronization"]
        A --> D["Checkpoint Management"]
        
        B --> B1["Data Sharding"]
        B --> B2["RNG Management"]
        
        C --> C1["Batch Norm Sync"]
        C --> C2["Gradient Sync"]
        
        D --> D1["Single-Host Logging"]
        D --> D2["Checkpoint Saving"]
    end
```

Sources: [README.md:1576-1585]()

## Training Coordination Mechanisms

Multi-host training requires coordination between multiple machines to ensure correct model updates and consistent behavior.

```mermaid
flowchart TD
    subgraph "Host Coordination Architecture"
        direction LR
        
        subgraph "Host1"
            H1_Model["Model Replica"]
            H1_Data["Data Shard"]
            H1_RNG["Initialization RNG"]
            H1_DataRNG["Data Shuffle RNG"]
        end
        
        subgraph "Host2"
            H2_Model["Model Replica"]
            H2_Data["Data Shard"]
            H2_RNG["Initialization RNG"] 
            H2_DataRNG["Data Shuffle RNG"]
        end
        
        subgraph "Host3"
            H3_Model["Model Replica"]
            H3_Data["Data Shard"]
            H3_RNG["Initialization RNG"]
            H3_DataRNG["Data Shuffle RNG"]
        end
        
        Coordinator["Coordinator"]
        
        Coordinator <--> H1_Model
        Coordinator <--> H2_Model
        Coordinator <--> H3_Model
        
        H1_RNG --- |"Same Seed"| H2_RNG
        H2_RNG --- |"Same Seed"| H3_RNG
        
        H1_DataRNG --- |"Different Seeds"| H2_DataRNG
        H2_DataRNG --- |"Different Seeds"| H3_DataRNG
    end
```

Sources: [README.md:1576-1585]()

### Key Coordination Requirements

1. **Single-host logging and checkpointing**: To avoid duplicate logs and coordination issues, designate only one host for logging operations and checkpoint writing.

2. **Batch normalization synchronization**: Synchronize batch norm statistics across hosts before evaluation or checkpointing to ensure consistent model behavior.

3. **RNG seed management**: 
   - Use identical seeds across hosts for model initialization to ensure all hosts start with the same model
   - Use different seeds across hosts for data shuffling/preprocessing to ensure data diversity

4. **Data sharding**: Distribute data files across hosts for improved data loading performance.

Sources: [README.md:1576-1585]()

## Logging and Checkpointing

In multi-host training, it's critical to manage logging and checkpointing carefully to avoid duplication and ensure consistency.

```mermaid
sequenceDiagram
    participant Host1 as "Host 1 (Primary)"
    participant Host2 as "Host 2"
    participant Host3 as "Host 3"
    participant Storage as "Checkpoint Storage"
    
    Note over Host1,Host3: Training Loop
    
    Host1->>Host1: Process data batch
    Host2->>Host2: Process data batch
    Host3->>Host3: Process data batch
    
    par Gradient Synchronization
        Host1-->>Host2: Sync gradients
        Host1-->>Host3: Sync gradients
        Host2-->>Host3: Sync gradients
    end
    
    Host1->>Host1: Update model
    Host2->>Host2: Update model
    Host3->>Host3: Update model
    
    alt Checkpoint Step
        Host1->>Host2: Request batch norm stats
        Host1->>Host3: Request batch norm stats
        Host2-->>Host1: Send batch norm stats
        Host3-->>Host1: Send batch norm stats
        Host1->>Host1: Synchronize batch norm stats
        Host1->>Storage: Save checkpoint
        Host1->>Host1: Log training metrics
    end
    
    Note over Host1,Host3: Continue Training
```

Sources: [README.md:1576-1585](), [README.md:1550-1572]()

### Implementation Guidelines

1. **Single-host logging**: Configure your training framework to only log metrics and progress information from a designated primary host.

2. **Pre-checkpoint synchronization**: Before saving a checkpoint, synchronize batch normalization statistics across all hosts to ensure the checkpoint represents a consistent model state.

3. **Checkpoint coordination**: Checkpoints should only be written by one host to avoid file corruption or inconsistencies.

4. **Log deduplication**: Ensure that evaluation metrics are only computed and logged once, typically by the primary host.

Sources: [README.md:1576-1585]()

## Random Number Generation Management

RNG management is critical in multi-host training to ensure correct model behavior while maintaining statistical diversity in data processing.

### RNG Requirements Table

| Purpose | Seed Type | Reason |
|---------|-----------|--------|
| Model initialization | Same across hosts | Ensures all hosts start with identical model weights |
| Parameter initialization | Same across hosts | Maintains model consistency across hosts |
| Data shuffling | Different across hosts | Prevents redundant data processing, increases diversity |
| Data augmentation | Different across hosts | Increases diversity of training examples |
| Dropout masks | Implementation-dependent | May require coordination for reproducibility |

```mermaid
flowchart TD
    subgraph "RNG Management System"
        Init["Initialization Phase"]
        Training["Training Phase"]
        
        Init --> GlobalSeed["Global Seed"]
        GlobalSeed --> ModelSeeds["Model Initialization Seeds"]
        GlobalSeed --> DataSeeds["Data Processing Seeds"]
        
        ModelSeeds --> |"Same across hosts"| Host1Model["Host1 Model Init"]
        ModelSeeds --> |"Same across hosts"| Host2Model["Host2 Model Init"]
        ModelSeeds --> |"Same across hosts"| Host3Model["Host3 Model Init"]
        
        DataSeeds --> |"Host ID + Global Seed"| Host1Data["Host1 Data RNG"]
        DataSeeds --> |"Host ID + Global Seed"| Host2Data["Host2 Data RNG"]
        DataSeeds --> |"Host ID + Global Seed"| Host3Data["Host3 Data RNG"]
        
        Host1Model --> Training
        Host2Model --> Training
        Host3Model --> Training
        Host1Data --> Training
        Host2Data --> Training
        Host3Data --> Training
    end
```

Sources: [README.md:1576-1585]()

## Data Sharding Strategies

Distributing data efficiently across hosts is essential for maximizing performance in multi-host training.

```mermaid
flowchart LR
    subgraph "Data Sharding Architecture"
        FS["File System/Storage"]
        
        subgraph "Host1"
            H1_Reader["Data Reader"]
            H1_Preprocessor["Preprocessor"]
            H1_Prefetch["Prefetch Queue"]
            H1_Trainer["Training Loop"]
        end
        
        subgraph "Host2"
            H2_Reader["Data Reader"]
            H2_Preprocessor["Preprocessor"]
            H2_Prefetch["Prefetch Queue"]
            H2_Trainer["Training Loop"]
        end
        
        subgraph "Host3"
            H3_Reader["Data Reader"]
            H3_Preprocessor["Preprocessor"]
            H3_Prefetch["Prefetch Queue"]
            H3_Trainer["Training Loop"]
        end
        
        FS -- "Shard 1" --> H1_Reader
        FS -- "Shard 2" --> H2_Reader
        FS -- "Shard 3" --> H3_Reader
        
        H1_Reader --> H1_Preprocessor --> H1_Prefetch --> H1_Trainer
        H2_Reader --> H2_Preprocessor --> H2_Prefetch --> H2_Trainer
        H3_Reader --> H3_Preprocessor --> H3_Prefetch --> H3_Trainer
    end
```

Sources: [README.md:1576-1585]()

### Sharding Techniques

1. **File-level sharding**: Each host processes a distinct subset of data files
   - Pro: Simple implementation
   - Pro: Minimizes disk contention
   - Con: Potential load imbalance if files vary in size or processing complexity

2. **Record-level sharding**: Records are assigned to hosts based on a sharding function
   - Pro: Better load balancing
   - Pro: More even distribution of data characteristics
   - Con: May require additional coordination

3. **Dynamic sharding**: Hosts request chunks of work as they complete previous chunks
   - Pro: Automatic load balancing
   - Con: More complex implementation
   - Con: Additional coordination overhead

Sources: [README.md:1576-1585]()

## Batch Normalization in Multi-Host Settings

Batch normalization requires special attention in multi-host training to ensure proper calculation of statistics.

```mermaid
sequenceDiagram
    participant Host1
    participant Host2
    participant Host3
    
    Note over Host1,Host3: Forward Pass with Batch Norm
    
    par Calculate Local Statistics
        Host1->>Host1: Compute local mean/var
        Host2->>Host2: Compute local mean/var
        Host3->>Host3: Compute local mean/var
    end
    
    par Synchronize Statistics
        Host1-->>Host2: Share mean/var
        Host1-->>Host3: Share mean/var
        Host2-->>Host1: Share mean/var
        Host2-->>Host3: Share mean/var
        Host3-->>Host1: Share mean/var
        Host3-->>Host2: Share mean/var
    end
    
    par Apply Global Statistics
        Host1->>Host1: Normalize using global stats
        Host2->>Host2: Normalize using global stats
        Host3->>Host3: Normalize using global stats
    end
    
    Note over Host1,Host3: Continue Forward Pass
```

Sources: [README.md:1550-1572]()

### Implementation Guidelines

1. **Cross-host synchronization**: Ensure that batch norm statistics (means and variances) are synchronized across hosts during training.

2. **EMA synchronization**: Exponential moving averages used in test-mode batch norm are linear combinations of training statistics and should be synchronized before saving checkpoints.

3. **Virtual batch size**: If using Ghost Batch Norm (where statistics are calculated over a smaller virtual batch), ensure the implementation correctly handles cases where the per-device batch size exceeds the virtual batch size.

4. **Batch norm and example counts**: Be aware that batch normalization implementation needs to correctly account for the total number of examples across all hosts.

Sources: [README.md:1550-1572]()

## Common Pitfalls and Solutions

When implementing multi-host training, several common issues can arise:

### Log Duplication

**Problem**: Multiple hosts writing to the same log, resulting in duplicate entries.
**Solution**: Configure logging to only occur on a designated primary host.

### Inconsistent Checkpoints

**Problem**: Checkpoint files are corrupted or inconsistent when multiple hosts try to write them.
**Solution**: Designate a single host for checkpoint writing, and ensure all hosts are synchronized before writing.

### RNG Seed Mistakes

**Problem**: Using the same RNG seeds for data shuffling across hosts, resulting in all hosts processing the same examples.
**Solution**: Explicitly set different seeds for data operations on each host, typically by combining a global seed with the host ID.

### Batch Norm Inconsistency

**Problem**: Batch normalization statistics are not synchronized properly, leading to model drift between hosts.
**Solution**: Implement explicit synchronization of batch norm statistics across hosts, especially before evaluation or checkpointing.

### Data Shard Imbalance

**Problem**: Some hosts process more data than others, leading to inefficient resource utilization.
**Solution**: Implement balanced data sharding strategies, potentially with dynamic work assignment.

Sources: [README.md:1576-1585](), [README.md:1550-1572](), [README.md:327-332]()

## When to Implement Multi-Host Training

While multi-host training offers significant performance benefits, it introduces additional complexity and potential for bugs. Consider these factors when deciding whether to implement multi-host training:

1. **Project maturity**: It might be better to defer multi-host implementation until the project has matured and the cost-benefit tradeoff is clearer.

2. **Training speed requirements**: Multi-host training is particularly beneficial early in the development process when many tuning experiments are needed.

3. **Resource availability**: Ensure sufficient hardware resources are available to make multi-host training worthwhile.

4. **Debug complexity**: Be prepared for more complex debugging processes when issues arise in multi-host settings.

Sources: [README.md:327-332]()

## Best Practices Summary

1. **Single-host logging and checkpointing**: Designate one host for logging and saving checkpoints to avoid duplication and inconsistencies.

2. **Batch norm synchronization**: Always synchronize batch normalization statistics across hosts before evaluation or checkpointing.

3. **RNG management**: Use the same seeds across hosts for model initialization, but different seeds for data operations.

4. **Data sharding**: Implement efficient data sharding to improve I/O performance and distribute workload evenly.

5. **Testing**: Test multi-host implementations thoroughly against single-host baselines to ensure correctness.

6. **Reproducibility**: Design your multi-host implementation to maintain reproducibility of results where possible.

Sources: [README.md:1576-1585](), [README.md:327-332]()