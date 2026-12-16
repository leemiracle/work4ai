<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tuning_playbook · page 5 Training Duration Decisions · fetched 2026-11-24 -->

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

