<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tuning_playbook · page 2 Initial Configuration · fetched 2026-11-24 -->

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

