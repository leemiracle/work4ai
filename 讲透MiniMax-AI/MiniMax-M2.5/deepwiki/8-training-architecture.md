<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 8 Training Architecture · fetched 2026-12-14 -->

# Training Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the training architecture that produced MiniMax-M2.5, focusing on the Forge RL framework, training environment design, reinforcement learning algorithms, and optimization techniques. The training system is designed specifically for agent-native reinforcement learning, enabling the model to learn from hundreds of thousands of real-world environments across diverse programming languages and task types.

This page covers the conceptual architecture and design principles of the training system. For information about the trained model's deployment, see [Local Deployment](#6). For benchmarks demonstrating the results of this training approach, see [Performance and Benchmarks](#9).

**Sources:** [README.md:1-250]()

---

## Training Pipeline Overview

The MiniMax-M2.5 training pipeline employs a reinforcement learning approach operating at unprecedented scale. The system processes over 200,000 real-world training environments spanning 10+ programming languages and multiple domains including coding, search, tool use, and office work.

```mermaid
graph TB
    subgraph "Training Data Sources"
        Envs["200k+ Real-World Environments<br/>10+ programming languages"]
        Coding["Full Development Lifecycle<br/>0-to-1, 1-to-10, 10-to-90, 90-to-100"]
        Platforms["Multi-Platform Coverage<br/>Web, Android, iOS, Windows"]
        Office["Professional Workflows<br/>Word, PowerPoint, Excel"]
    end
    
    subgraph "Forge RL Framework"
        Intermediary["Intermediary Layer<br/>Decouples engine from agent"]
        Agents["Arbitrary Agent Integration<br/>Multiple scaffolds & tools"]
        Scheduler["Asynchronous Scheduler<br/>Throughput optimization"]
    end
    
    subgraph "Training Components"
        CISPO["CISPO Algorithm<br/>MoE stability during training"]
        ProcessReward["Process Reward Mechanism<br/>Long-context credit assignment"]
        TimeEval["Task Completion Time<br/>Intelligence-speed trade-off"]
    end
    
    subgraph "Optimization Layer"
        TreeMerge["Tree-Structured Merging<br/>40x training speedup"]
        AsyncOpt["Async Scheduling<br/>Throughput vs off-policy balance"]
    end
    
    subgraph "Model Outputs"
        M25["MiniMax-M2.5<br/>220GB, 50 TPS"]
        M25L["MiniMax-M2.5-Lightning<br/>100 TPS"]
    end
    
    Envs --> Intermediary
    Coding --> Intermediary
    Platforms --> Intermediary
    Office --> Intermediary
    
    Intermediary --> Agents
    Agents --> Scheduler
    
    Scheduler --> CISPO
    Scheduler --> ProcessReward
    Scheduler --> TimeEval
    
    CISPO --> TreeMerge
    ProcessReward --> TreeMerge
    TimeEval --> TreeMerge
    
    TreeMerge --> AsyncOpt
    AsyncOpt --> M25
    AsyncOpt --> M25L
```

**Training Architecture Overview**

The pipeline begins with diverse training environments and flows through the Forge framework's intermediary layer, which decouples the training engine from specific agent implementations. Training components (CISPO, process rewards, time evaluation) operate within this framework, and optimization techniques (tree merging, async scheduling) accelerate the training process by approximately 40x.

**Sources:** [README.md:79-80](), [README.md:145-161]()

---

## Forge RL Framework Architecture

Forge is an agent-native reinforcement learning framework designed specifically for training models to operate effectively across diverse agent scaffolds and tool environments. The framework's defining characteristic is its intermediary layer architecture, which enables complete decoupling between the training-inference engine and agent implementations.

```mermaid
graph TB
    subgraph "Agent Scaffold Layer"
        Scaffold1["Agent Scaffold A<br/>e.g., Claude Code"]
        Scaffold2["Agent Scaffold B<br/>e.g., Droid"]
        Scaffold3["Agent Scaffold C<br/>e.g., OpenCode"]
        ScaffoldN["Agent Scaffold N<br/>Custom implementations"]
    end
    
    subgraph "Intermediary Layer"
        Interface["Standardized Interface<br/>Arbitrary agent integration"]
        Adapter["Agent Adapters<br/>Scaffold-specific bindings"]
        Coordinator["Task Coordinator<br/>Environment management"]
    end
    
    subgraph "Training Engine"
        Inference["Training-Inference Engine<br/>Model generation"]
        Sampling["Sample Collection<br/>Trajectory gathering"]
        RLAlgo["RL Algorithm Core<br/>CISPO implementation"]
    end
    
    subgraph "Tool & Environment Layer"
        Tools["Tool Sets<br/>Search, code execution, office"]
        Envs["Environment Instances<br/>200k+ real-world tasks"]
        Validation["Validation Systems<br/>Task completion checks"]
    end
    
    Scaffold1 --> Adapter
    Scaffold2 --> Adapter
    Scaffold3 --> Adapter
    ScaffoldN --> Adapter
    
    Adapter --> Interface
    Interface --> Coordinator
    
    Coordinator <--> Inference
    Inference --> Sampling
    Sampling --> RLAlgo
    RLAlgo --> Inference
    
    Coordinator --> Tools
    Coordinator --> Envs
    Tools --> Validation
    Envs --> Validation
    Validation --> Sampling
```

**Forge Framework: Intermediary Layer Architecture**

The intermediary layer serves as an abstraction that allows the training engine to interact with any agent implementation through a standardized interface. This design enables model generalization across different scaffolding approaches while optimizing training throughput through asynchronous scheduling.

### Key Design Principles

| Component | Purpose | Benefit |
|-----------|---------|---------|
| Intermediary Layer | Decouples engine from agent | Enables arbitrary agent integration |
| Agent Adapters | Scaffold-specific bindings | Supports diverse evaluation harnesses |
| Asynchronous Scheduler | Non-blocking sample collection | Balances throughput vs off-policyness |
| Standardized Interface | Uniform agent communication | Optimizes cross-scaffold generalization |

The framework allows training with one agent implementation while ensuring the model generalizes to other scaffolds. For example, M2.5 was trained using internal infrastructure but achieves strong performance on Droid (79.7% on SWE-Bench Verified) and OpenCode (76.1%) scaffolds without scaffold-specific fine-tuning.

**Sources:** [README.md:147-149](), [README.md:91-93]()

---

## Training Environment Architecture

The training environments span multiple dimensions of complexity, covering the full software development lifecycle and diverse professional workflows. This architectural breadth enables the model to learn general problem-solving strategies rather than task-specific heuristics.

```mermaid
graph LR
    subgraph "Programming Languages"
        direction TB
        Python["Python"]
        Java["Java"]
        JavaScript["JavaScript"]
        TypeScript["TypeScript"]
        Go["Go"]
        Rust["Rust"]
        CPP["C/C++"]
        Others["Kotlin, PHP<br/>Lua, Dart, Ruby"]
    end
    
    subgraph "Development Lifecycle Stages"
        direction TB
        Stage1["0-to-1<br/>System Design & Setup"]
        Stage2["1-to-10<br/>Core Development"]
        Stage3["10-to-90<br/>Feature Iteration"]
        Stage4["90-to-100<br/>Testing & Review"]
    end
    
    subgraph "Platform Coverage"
        direction TB
        Web["Web<br/>Frontend & Backend"]
        Android["Android<br/>Mobile apps"]
        iOS["iOS<br/>Mobile apps"]
        Windows["Windows<br/>Desktop apps"]
    end
    
    subgraph "Technical Layers"
        direction TB
        ServerAPI["Server APIs"]
        BusinessLogic["Business Logic"]
        Database["Database Systems"]
        UI["User Interface"]
    end
    
    subgraph "200k+ Environments"
        RealWorld["Real-World Tasks<br/>Company operations"]
    end
    
    Python --> RealWorld
    Java --> RealWorld
    JavaScript --> RealWorld
    TypeScript --> RealWorld
    Go --> RealWorld
    Rust --> RealWorld
    CPP --> RealWorld
    Others --> RealWorld
    
    Stage1 --> RealWorld
    Stage2 --> RealWorld
    Stage3 --> RealWorld
    Stage4 --> RealWorld
    
    Web --> RealWorld
    Android --> RealWorld
    iOS --> RealWorld
    Windows --> RealWorld
    
    ServerAPI --> RealWorld
    BusinessLogic --> RealWorld
    Database --> RealWorld
    UI --> RealWorld
```

**Training Environment Diversity Matrix**

The 200,000+ environments are not simple bug-fixing tasks but represent complete, real-world projects that require multi-step planning, system design, and execution across multiple technical layers.

### Environment Coverage Details

**Programming Languages (10+):**
- Core languages: Python, Java, JavaScript, TypeScript
- Systems languages: Go, C, C++, Rust
- Additional languages: Kotlin, PHP, Lua, Dart, Ruby

**Development Lifecycle Coverage:**
1. **0-to-1 (System Design):** Architecture planning, environment setup, initial scaffolding
2. **1-to-10 (Core Development):** Implementing core functionality, establishing patterns
3. **10-to-90 (Feature Iteration):** Adding features, refactoring, performance optimization
4. **90-to-100 (Quality Assurance):** Code review, testing, system validation

**Platform and Layer Coverage:**
- **Platforms:** Web (frontend/backend), Android, iOS, Windows
- **Technical Layers:** Server APIs, business logic, databases, user interfaces

These environments extend beyond webpage demos to include full-stack, production-grade systems that reflect actual software engineering workflows.

**Sources:** [README.md:79-80](), [README.md:145]()

---

## CISPO Algorithm for MoE Stability

The MiniMax-M2.5 model employs a Mixture-of-Experts (MoE) architecture, which presents unique stability challenges during reinforcement learning training. The CISPO (Constrained Policy Optimization for Sparse Models) algorithm was specifically designed to maintain training stability for MoE models during large-scale RL.

```mermaid
graph TB
    subgraph "Policy Update Phase"
        CurrentPolicy["Current Policy π_old<br/>MoE model state"]
        Samples["Collected Samples<br/>Environment trajectories"]
        Advantages["Advantage Estimation<br/>Q-values & baselines"]
    end
    
    subgraph "CISPO Constraints"
        ExpertLoad["Expert Load Balancing<br/>Prevents expert collapse"]
        KLDivergence["KL Divergence Constraint<br/>Limits policy deviation"]
        SparsityReg["Sparsity Regularization<br/>Maintains expert specialization"]
    end
    
    subgraph "Optimization Step"
        Objective["Policy Objective<br/>Maximize expected return"]
        ConstrainedOpt["Constrained Optimization<br/>Subject to CISPO constraints"]
        UpdatedPolicy["Updated Policy π_new<br/>Improved model state"]
    end
    
    subgraph "Stability Monitoring"
        ExpertUtil["Expert Utilization<br/>Usage distribution metrics"]
        GradNorms["Gradient Norms<br/>Training stability indicators"]
        PerformanceTrack["Performance Tracking<br/>Task completion metrics"]
    end
    
    CurrentPolicy --> Samples
    Samples --> Advantages
    
    Advantages --> Objective
    
    Objective --> ConstrainedOpt
    ExpertLoad --> ConstrainedOpt
    KLDivergence --> ConstrainedOpt
    SparsityReg --> ConstrainedOpt
    
    ConstrainedOpt --> UpdatedPolicy
    
    UpdatedPolicy --> ExpertUtil
    UpdatedPolicy --> GradNorms
    UpdatedPolicy --> PerformanceTrack
    
    ExpertUtil -.->|"Feedback"| ExpertLoad
    GradNorms -.->|"Feedback"| KLDivergence
    PerformanceTrack -.->|"Feedback"| Objective
```

**CISPO Algorithm Flow for MoE Training Stability**

### Algorithm Characteristics

The CISPO algorithm addresses three primary challenges in MoE reinforcement learning:

1. **Expert Collapse Prevention:** Without careful constraint design, certain experts may become underutilized during RL training, reducing model capacity. CISPO maintains balanced expert utilization through load balancing constraints.

2. **Policy Stability:** Large policy updates can destabilize MoE models more severely than dense models. CISPO employs KL divergence constraints to limit per-update policy changes.

3. **Expert Specialization:** The algorithm preserves the sparsity properties that make MoE architectures efficient, preventing all experts from converging to similar behaviors.

### Training Stability Metrics

| Metric | Purpose | Constraint Type |
|--------|---------|-----------------|
| Expert Load Balance | Ensures uniform expert utilization | Hard constraint |
| KL Divergence | Limits policy deviation from previous iteration | Soft constraint |
| Sparsity Coefficient | Maintains expert specialization patterns | Regularization term |
| Gradient Norm | Monitors training stability | Monitoring only |

The CISPO algorithm has been in use since early 2024 and has proven effective for training large MoE models across multiple model generations (M2, M2.1, M2.5).

**Sources:** [README.md:156-157]()

---

## Process Reward Mechanism

Long-context agent trajectories present a significant credit assignment challenge in reinforcement learning. When an agent performs dozens or hundreds of steps to complete a task, determining which intermediate steps contributed to success (or failure) is non-trivial. The process reward mechanism addresses this challenge through fine-grained quality monitoring.

```mermaid
graph TB
    subgraph "Agent Trajectory"
        Step1["Step 1<br/>Initial action"]
        Step2["Step 2<br/>Intermediate action"]
        StepN["Step N<br/>Final action"]
        Outcome["Task Outcome<br/>Success/Failure"]
    end
    
    subgraph "Process Reward Evaluation"
        Monitor["Generation Quality Monitor<br/>Per-step evaluation"]
        Context["Context Utilization<br/>Relevance scoring"]
        Progress["Progress Assessment<br/>Goal advancement"]
    end
    
    subgraph "Reward Signal Computation"
        StepReward1["r_1<br/>Step 1 reward"]
        StepReward2["r_2<br/>Step 2 reward"]
        StepRewardN["r_N<br/>Step N reward"]
        OutcomeReward["r_final<br/>Task completion"]
    end
    
    subgraph "Credit Assignment"
        Advantages["Advantage Calculation<br/>GAE with process rewards"]
        PolicyGrad["Policy Gradient<br/>Step-specific updates"]
        ValueUpdate["Value Function Update<br/>Temporal difference learning"]
    end
    
    Step1 --> Monitor
    Step2 --> Monitor
    StepN --> Monitor
    
    Monitor --> Context
    Context --> Progress
    
    Progress --> StepReward1
    Progress --> StepReward2
    Progress --> StepRewardN
    Outcome --> OutcomeReward
    
    Step1 --> StepReward1
    Step2 --> StepReward2
    StepN --> StepRewardN
    
    StepReward1 --> Advantages
    StepReward2 --> Advantages
    StepRewardN --> Advantages
    OutcomeReward --> Advantages
    
    Advantages --> PolicyGrad
    Advantages --> ValueUpdate
```

**Process Reward Mechanism for Long-Context Credit Assignment**

### Reward Components

The process reward system evaluates multiple aspects of generation quality at each step:

**Generation Quality Metrics:**
- **Syntactic Correctness:** Valid code/command syntax
- **Semantic Appropriateness:** Actions aligned with task goals
- **Context Utilization:** Effective use of available information
- **Progress Indicators:** Movement toward task completion

**Temporal Structure:**
```
Total Reward = Σ(process_rewards_t) + outcome_reward
```

Where:
- `process_rewards_t` are computed at each timestep t based on generation quality
- `outcome_reward` is the final task completion signal (success/failure)

### Credit Assignment Benefits

| Challenge | Traditional RL | Process Reward Approach |
|-----------|----------------|-------------------------|
| Long trajectories | Sparse reward only at end | Dense feedback throughout |
| Failure diagnosis | Unknown which step failed | Per-step quality signals |
| Sample efficiency | Requires many completions | Learns from partial trajectories |
| Policy optimization | Coarse gradient signal | Fine-grained policy updates |

The process reward mechanism enables the model to learn from both successful and failed trajectories, extracting value from intermediate steps even when the final outcome is negative. This significantly improves sample efficiency in long-horizon agent tasks.

**Sources:** [README.md:157]()

---

## Task Completion Time Optimization

Beyond pure capability metrics, the training system explicitly optimizes for task completion time, balancing model intelligence with response speed. This optimization aligns the model's behavior with real-world user experience constraints.

```mermaid
graph TB
    subgraph "Task Execution Trajectory"
        Start["Task Start"]
        Decision1["Decision Point 1<br/>Action selection"]
        Decision2["Decision Point 2<br/>Action selection"]
        DecisionN["Decision Point N<br/>Action selection"]
        Complete["Task Completion"]
    end
    
    subgraph "Time Evaluation Metrics"
        TotalTokens["Total Token Usage<br/>Σ(input + output tokens)"]
        NumRounds["Number of Rounds<br/>Tool calls & iterations"]
        WallClock["Wall Clock Time<br/>End-to-end duration"]
    end
    
    subgraph "Efficiency Signals"
        TokenEff["Token Efficiency Score<br/>Tokens per success"]
        RoundEff["Round Efficiency Score<br/>Rounds per success"]
        TimeReward["Time Penalty<br/>Excessive duration"]
    end
    
    subgraph "Training Objectives"
        Intelligence["Capability Objective<br/>Task success rate"]
        Speed["Speed Objective<br/>Minimize completion time"]
        Combined["Combined Objective<br/>Intelligence × Speed"]
    end
    
    Start --> Decision1
    Decision1 --> Decision2
    Decision2 --> DecisionN
    DecisionN --> Complete
    
    Complete --> TotalTokens
    Complete --> NumRounds
    Complete --> WallClock
    
    TotalTokens --> TokenEff
    NumRounds --> RoundEff
    WallClock --> TimeReward
    
    TokenEff --> Speed
    RoundEff --> Speed
    TimeReward --> Speed
    
    Speed --> Combined
    Intelligence --> Combined
```

**Task Completion Time Optimization Framework**

### Performance Metrics

The training system tracks three complementary time metrics:

1. **Token Usage:** Total input and output tokens consumed during task execution
2. **Interaction Rounds:** Number of tool calls or agent iterations required
3. **Wall Clock Time:** Actual elapsed time from start to completion

### Optimization Trade-offs

The model learns to balance multiple competing objectives:

| Objective | Measurement | Training Incentive |
|-----------|-------------|-------------------|
| Task Success | Binary completion | Primary reward signal |
| Token Efficiency | Tokens per task | Minimize unnecessary generation |
| Round Efficiency | Iterations per task | Direct action selection |
| Response Speed | Inference time | Concise reasoning paths |

### Real-World Performance Impact

The time optimization in training translates to measurable user-facing improvements:

**SWE-Bench Verified Results:**
- **M2.5 Token Usage:** 3.52M tokens per task (average)
- **M2.1 Token Usage:** 3.72M tokens per task (average)
- **Token Reduction:** 5.4% fewer tokens
- **M2.5 Runtime:** 22.8 minutes per task (average)
- **M2.1 Runtime:** 31.3 minutes per task (average)
- **Speed Improvement:** 37% faster task completion

**Multi-Task Search Efficiency:**
- Across BrowseComp, Wide Search, and RISE benchmarks
- M2.5 uses approximately 20% fewer rounds than M2.1
- Achieves better results with more direct reasoning paths

This optimization ensures the model not only solves problems correctly but does so with efficient decomposition and minimal unnecessary exploration.

**Sources:** [README.md:157](), [README.md:109](), [README.md:127-128]()

---

## Tree-Structured Merging Optimization

The tree-structured merging strategy is a key training optimization that achieves approximately 40x speedup in RL training. This technique addresses the computational bottleneck of processing large numbers of similar agent trajectories.

```mermaid
graph TB
    subgraph "Naive Sequential Processing"
        Traj1["Trajectory 1<br/>Full sequence"]
        Traj2["Trajectory 2<br/>Full sequence"]
        Traj3["Trajectory 3<br/>Full sequence"]
        Sequential["Sequential Processing<br/>O(N × L) complexity"]
    end
    
    subgraph "Tree-Structured Approach"
        CommonPrefix["Common Prefix<br/>Shared trajectory start"]
        Branch1["Branch 1<br/>Divergence point 1"]
        Branch2["Branch 2<br/>Divergence point 2"]
        Branch3["Branch 3<br/>Divergence point 3"]
    end
    
    subgraph "Merging Strategy"
        Identify["Identify Common Prefixes<br/>Trajectory alignment"]
        TreeStruct["Build Tree Structure<br/>Prefix → branches"]
        BatchProcess["Batch Processing<br/>Process common paths once"]
    end
    
    subgraph "Speedup Analysis"
        BeforeOpt["Before: O(N × L)<br/>N trajectories, L length"]
        AfterOpt["After: O(T × B)<br/>T tree nodes, B branches"]
        Speedup["Achieved: ~40x speedup<br/>Production training"]
    end
    
    Traj1 --> Sequential
    Traj2 --> Sequential
    Traj3 --> Sequential
    
    Traj1 -.->|"Extract common"| CommonPrefix
    Traj2 -.->|"Extract common"| CommonPrefix
    Traj3 -.->|"Extract common"| CommonPrefix
    
    CommonPrefix --> Branch1
    CommonPrefix --> Branch2
    CommonPrefix --> Branch3
    
    CommonPrefix --> Identify
    Identify --> TreeStruct
    TreeStruct --> BatchProcess
    
    Sequential --> BeforeOpt
    BatchProcess --> AfterOpt
    AfterOpt --> Speedup
```

**Tree-Structured Merging Strategy for RL Training Acceleration**

### Optimization Mechanism

Many agent trajectories share common prefixes, especially in the early stages of task execution. Instead of processing each trajectory independently, the tree-structured approach:

1. **Identifies Common Prefixes:** Analyzes trajectory sets to find shared subsequences
2. **Builds Tree Structure:** Organizes trajectories into a tree where common paths are shared nodes
3. **Batch Processes Shared Paths:** Computes gradients for common prefixes only once
4. **Branches at Divergence:** Processes unique trajectory segments independently

### Complexity Reduction

**Traditional Approach:**
- Process N trajectories of average length L
- Computational complexity: O(N × L)
- Each trajectory processed independently

**Tree-Structured Approach:**
- Build tree with T nodes covering N trajectories
- Process each unique path segment once
- Computational complexity: O(T × B), where B is average branching factor
- Typically T × B << N × L

### Implementation Considerations

| Aspect | Design Choice | Rationale |
|--------|---------------|-----------|
| Prefix Detection | Dynamic programming alignment | Efficient common substring finding |
| Tree Construction | Online incremental building | Supports streaming trajectories |
| Memory Management | Shared tensor storage | Reduces memory overhead |
| Gradient Propagation | Tree-based backpropagation | Maintains gradient correctness |

The 40x speedup is achieved in production training environments where many agent attempts explore similar initial strategies before diverging based on environment feedback or tool outputs.

**Sources:** [README.md:149]()

---

## Asynchronous Scheduling Architecture

The Forge framework employs sophisticated asynchronous scheduling to maximize training throughput while managing the trade-off between system efficiency and sample off-policyness.

```mermaid
graph TB
    subgraph "Training Engine Pool"
        Engine1["Inference Engine 1<br/>GPU cluster A"]
        Engine2["Inference Engine 2<br/>GPU cluster B"]
        EngineN["Inference Engine N<br/>GPU cluster N"]
    end
    
    subgraph "Async Scheduler"
        Queue["Task Queue<br/>Environment instances"]
        Dispatcher["Dispatcher<br/>Load balancing"]
        ResultCollector["Result Collector<br/>Trajectory aggregation"]
    end
    
    subgraph "Environment Pool"
        Env1["Environment 1<br/>Task A"]
        Env2["Environment 2<br/>Task B"]
        EnvM["Environment M<br/>Task M"]
    end
    
    subgraph "Policy Synchronization"
        PolicyVersion["Policy Version<br/>Current model θ_t"]
        SyncCheck["Sync Check<br/>Off-policy detection"]
        VersionControl["Version Control<br/>Policy updates"]
    end
    
    subgraph "Optimization Control"
        Throughput["Throughput Target<br/>Samples per second"]
        OffPolicyBound["Off-Policy Bound<br/>Max version gap"]
        Rebalance["Dynamic Rebalancing<br/>Scheduler adjustment"]
    end
    
    Env1 --> Queue
    Env2 --> Queue
    EnvM --> Queue
    
    Queue --> Dispatcher
    
    Dispatcher --> Engine1
    Dispatcher --> Engine2
    Dispatcher --> EngineN
    
    Engine1 --> ResultCollector
    Engine2 --> ResultCollector
    EngineN --> ResultCollector
    
    PolicyVersion --> Engine1
    PolicyVersion --> Engine2
    PolicyVersion --> EngineN
    
    ResultCollector --> SyncCheck
    SyncCheck --> VersionControl
    VersionControl --> PolicyVersion
    
    ResultCollector --> Throughput
    SyncCheck --> OffPolicyBound
    
    Throughput --> Rebalance
    OffPolicyBound --> Rebalance
    Rebalance --> Dispatcher
```

**Asynchronous Scheduling Architecture for Throughput Optimization**

### Scheduling Strategy

The asynchronous scheduler balances two competing objectives:

1. **Maximize Throughput:** Process as many environment samples as possible per unit time
2. **Minimize Off-Policyness:** Ensure collected samples remain relevant to current policy

### Off-Policy Management

**Policy Version Tracking:**
- Each sample is tagged with the policy version (θ_t) used to generate it
- Policy updates occur asynchronously with sample collection
- Scheduler monitors the version gap between collecting engines and current policy

**Off-Policy Bounds:**
```
max_version_gap = current_policy_version - sample_policy_version
```

When `max_version_gap` exceeds a threshold, the scheduler either:
- Discards outdated samples
- Applies importance sampling corrections
- Pauses sample collection to sync policies

### Dynamic Load Balancing

| Component | Function | Optimization Target |
|-----------|----------|-------------------|
| Task Queue | Environment buffering | Smooth workload distribution |
| Dispatcher | Engine assignment | Minimize idle time |
| Result Collector | Trajectory aggregation | Efficient batch formation |
| Sync Check | Version monitoring | Off-policy detection |
| Rebalancer | Dynamic adjustment | Throughput-quality trade-off |

The scheduler dynamically adjusts the rate of policy updates and sample collection to maintain optimal training efficiency. Faster environment rollouts increase throughput but may introduce off-policyness; slower rollouts ensure fresh samples but reduce training speed.

**Sources:** [README.md:149]()

---

## Training Scale and Results

The RL scaling approach implemented through the Forge framework delivers measurable improvements in model capability, as evidenced by performance progression across model generations.

### Capability Progression

**SWE-Bench Verified Performance:**
| Model | Release Date | Score | Improvement |
|-------|-------------|-------|-------------|
| M2 | Late October 2024 | ~70% | Baseline |
| M2.1 | December 2024 | ~75% | +5 percentage points |
| M2.5 | February 2025 | 80.2% | +5.2 percentage points |

The 3.5-month development cycle from M2 to M2.5 demonstrates rapid capability scaling through RL training across the expanding environment set.

### Training Environment Growth

The training system continuously expands its environment coverage:
- **Current Scale:** 200,000+ real-world environments
- **Language Coverage:** 10+ programming languages
- **Domain Coverage:** Coding, search, tool use, office work
- **Lifecycle Coverage:** Full development cycle (0-to-1 through 90-to-100)

**Company Integration:**
- 30% of overall company tasks autonomously completed by M2.5
- Functions covered: R&D, product, sales, HR, finance
- 80% of newly committed code generated by M2.5 in coding scenarios

### Efficiency Metrics

**Training Optimizations Impact:**
- **Tree-Structured Merging:** 40x training speedup
- **Asynchronous Scheduling:** Maximized sample throughput
- **CISPO Algorithm:** Stable large-scale MoE training
- **Process Rewards:** Improved sample efficiency in long-horizon tasks

**Model Output Efficiency:**
- Token efficiency: 3.52M tokens per SWE-Bench task (M2.5) vs 3.72M (M2.1)
- Round efficiency: ~20% fewer rounds in search tasks
- Time efficiency: 37% faster task completion

The training architecture has proven capable of rapid iteration and consistent capability improvements, positioning the system for continued scaling.

**Sources:** [README.md:137-141](), [README.md:177-178](), [README.md:127-128](), [README.md:109]()

---

## Summary

The MiniMax-M2.5 training architecture represents a comprehensive system for agent-native reinforcement learning at scale. Key architectural components include:

1. **Forge RL Framework:** Intermediary layer architecture that decouples training engines from agent implementations, enabling generalization across diverse scaffolds and tools.

2. **Training Environment Diversity:** 200,000+ real-world environments spanning 10+ programming languages, multiple platforms, and complete development lifecycles.

3. **CISPO Algorithm:** Specialized reinforcement learning algorithm ensuring MoE model stability during large-scale training.

4. **Process Reward Mechanism:** Fine-grained quality monitoring for effective credit assignment in long-context agent trajectories.

5. **Task Completion Time Optimization:** Explicit training objective balancing model intelligence with response speed.

6. **Tree-Structured Merging:** Optimization technique achieving 40x training speedup by efficiently processing similar trajectories.

7. **Asynchronous Scheduling:** Dynamic workload management balancing throughput maximization with off-policy control.

This architecture has enabled rapid model iteration (M2 → M2.1 → M2.5 over 3.5 months) while achieving state-of-the-art performance on benchmarks including SWE-Bench Verified (80.2%), Multi-SWE-Bench (51.3%), and BrowseComp (76.3%).

For detailed information on specific training components, see:
- [Forge RL Framework](#8.1)
- [RL Algorithms and Rewards](#8.2)
- [Training Optimizations](#8.3)

**Sources:** [README.md:145-161]()

---

