<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page Homework and Solutions · fetched 2026-12-07 -->

# Homework and Solutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chapter3_obs/chapter3_homework.pdf](chapter3_obs/chapter3_homework.pdf)
- [chapter3_obs/chapter3_supp_ppg.pdf](chapter3_obs/chapter3_supp_ppg.pdf)
- [chapter3_obs/chapter3_supp_representation.pdf](chapter3_obs/chapter3_supp_representation.pdf)
- [chapter5_time/chapter5_hw_solution.pdf](chapter5_time/chapter5_hw_solution.pdf)
- [chapter6_marl/chapter6_homework.pdf](chapter6_marl/chapter6_homework.pdf)
- [chapter7_tricks/chapter7_hw_solution.pdf](chapter7_tricks/chapter7_hw_solution.pdf)
- [common/notation.pdf](common/notation.pdf)

</details>



This page provides an organized overview of the homework assignments and their solutions across the PPOxFamily course. These materials serve as practice exercises that reinforce theoretical concepts and practical implementations covered in each chapter, helping learners solidify their understanding of PPO and related reinforcement learning algorithms.

## Purpose and Structure

The homework assignments in PPOxFamily are designed to complement the lecture content with focused exercises that test comprehension and application of key concepts. Each chapter includes:

1. A structured homework PDF with theoretical questions and practical implementation tasks
2. A corresponding solution PDF that provides detailed explanations and answers

```mermaid
graph TD
    subgraph "Course Structure"
        Lecture["Lecture Materials"] --> |Reinforces| Concepts["Key Concepts"]
        Concepts --> |Tested in| Homework["Homework Assignments"]
        Homework --> |Verified with| Solutions["Solution Materials"] 
        Concepts --> |Implemented in| CodeExamples["Code Examples"]
        Homework --> |Applies| CodeExamples
    end

    subgraph "Knowledge Cycle"
        Learn["Learn Concepts"] --> Practice["Practice via Homework"]
        Practice --> Verify["Verify with Solutions"]
        Verify --> Apply["Apply to New Problems"]
        Apply --> Learn
    end

    style Lecture stroke-width:2px
    style Homework stroke-width:2px
    style Solutions stroke-width:2px
```

Sources: README.md

## Homework by Chapter

The PPOxFamily course includes homework assignments for each chapter, focusing on different aspects of reinforcement learning and PPO:

| Chapter | Focus Area | Key Homework Topics |
|---------|------------|---------------------|
| Chapter 1 | PPO Overview | Policy Gradient, A2C, PPO implementation basics |
| Chapter 2 | Action Spaces | Discrete, continuous, and hybrid action implementations |
| Chapter 3 | Observation Processing | Encoding methods, gradient calculation, environment wrappers |
| Chapter 4 | Reward Shaping | Value normalization, intrinsic motivation, sparse rewards |
| Chapter 5 | Time Series Modeling | LSTM, GTrXL implementation, sequential decision making |
| Chapter 6 | Multi-Agent RL | Independent PG, MAPPO, multi-agent environments |
| Chapter 7 | Optimization Tricks | GAE, clipping techniques, gradient manipulation |
| Chapter 8 | Large Models | Language model environments, PPO for LLMs |

Sources: README.md

## Homework-Code Integration

The homework assignments are directly tied to code implementations in the repository, creating a bridge between theoretical concepts and practical applications:

```mermaid
graph TD
    subgraph "Natural Language Space"
        H1["Homework Problems"]
        C1["Theoretical Concepts"]
        E1["Explanations"]
    end
    
    subgraph "Code Entity Space"
        CE1["PPO Implementation<br>chapter1_overview/ppo_zh.py"]
        CE2["Action Space Handling<br>chapter2_action/*.py"]
        CE3["Observation Processing<br>chapter3_obs/*.py"]
        CE4["Reward Mechanisms<br>chapter4_reward/*.py"]
        CE5["Time Series Models<br>chapter5_time/*.py"]
        CE6["Multi-Agent Algorithms<br>chapter6_marl/*.py"]
        CE7["Optimization Methods<br>chapter7_tricks/*.py"]
    end
    
    H1 -->|"References"| CE1
    H1 -->|"References"| CE2
    H1 -->|"References"| CE3
    H1 -->|"References"| CE4
    H1 -->|"References"| CE5
    H1 -->|"References"| CE6
    H1 -->|"References"| CE7
    
    C1 -->|"Implemented in"| CE1
    C1 -->|"Implemented in"| CE2
    C1 -->|"Implemented in"| CE3
    C1 -->|"Implemented in"| CE4
    C1 -->|"Implemented in"| CE5
    C1 -->|"Implemented in"| CE6
    C1 -->|"Implemented in"| CE7
    
    E1 -->|"Clarifies"| CE1
    E1 -->|"Clarifies"| CE2
    E1 -->|"Clarifies"| CE3
    E1 -->|"Clarifies"| CE4
    E1 -->|"Clarifies"| CE5
    E1 -->|"Clarifies"| CE6
    E1 -->|"Clarifies"| CE7
```

Sources: README.md, chapter3_obs/chapter3_homework.pdf, chapter7_tricks/chapter7_hw_solution.pdf

## Homework File Organization

Each chapter's homework materials are stored in their respective chapter folders following a consistent pattern:

```mermaid
flowchart TD
    ChapterFolder["Chapter Folder (e.g., chapter1_overview)"] --> HomeworkFile["chapter{N}_homework.pdf<br>Contains problems and exercises"]
    ChapterFolder --> SolutionFile["chapter{N}_hw_solution.pdf<br>Contains detailed answers"]
    ChapterFolder --> CodeExamples["Code examples referenced<br>in homework"]
    
    subgraph "Homework Components"
        Theory["Theoretical Questions"]
        Implementation["Implementation Tasks"]
        Analysis["Analysis Problems"]
    end
    
    HomeworkFile --> Theory
    HomeworkFile --> Implementation
    HomeworkFile --> Analysis
    
    Implementation -.->|"References"| CodeExamples
```

Sources: README.md, chapter3_obs/chapter3_homework.pdf, chapter7_tricks/chapter7_hw_solution.pdf

## Typical Homework Structure

Each homework assignment follows a consistent structure designed to reinforce learning:

### Theoretical Questions

These questions test understanding of fundamental concepts, mathematical foundations, and algorithm principles.

Examples:
- Explaining the differences between algorithms (e.g., PG vs A2C vs PPO)
- Deriving policy gradient formulations
- Analyzing advantages and limitations of techniques

### Implementation Tasks

These tasks require writing or modifying code to implement concepts:

Examples:
- Implementing specific parts of algorithms
- Adapting code for different action/observation spaces
- Debugging provided code snippets

### Analysis Problems

These problems focus on interpreting and analyzing results:

Examples:
- Interpreting learning curves
- Comparing algorithm performance
- Identifying optimization opportunities

Sources: chapter3_obs/chapter3_homework.pdf, chapter7_tricks/chapter7_hw_solution.pdf

## PPO Components in Homework

The homework assignments cover various components of the PPO algorithm implementation, with each chapter focusing on different aspects:

```mermaid
graph TD
    subgraph "PPO Algorithm Components in Homework"
        PPO["PPO Algorithm"] --> PolicyNetwork["Policy Network"]
        PPO --> ValueNetwork["Value Network"]
        PPO --> AdvantageEstimation["Advantage Estimation"]
        PPO --> ClippingMechanisms["Clipping Mechanisms"]
        PPO --> OptimizationTechniques["Optimization Techniques"]
        
        PolicyNetwork --> DiscretePolicy["Discrete Policy<br>chapter2_action/discrete_tutorial_zh.py"]
        PolicyNetwork --> ContinuousPolicy["Continuous Policy<br>chapter2_action/continuous_tutorial_zh.py"]
        PolicyNetwork --> HybridPolicy["Hybrid Policy<br>chapter2_action/hybrid_tutorial_zh.py"]
        
        ObsProcessing["Observation Processing"] --> Encoding["Encoding Methods<br>chapter3_obs/encoding.py"]
        ObsProcessing --> Gradients["Gradient Calculation<br>chapter3_obs/gradient.py"]
        ObsProcessing --> Wrappers["Environment Wrappers<br>chapter3_obs/mario_wrapper.py"]
        
        RewardShaping["Reward Shaping"] --> Curiosity["Curiosity Mechanisms<br>chapter4_reward/curiosity_icm.py"]
        RewardShaping --> ValueNorm["Value Normalization<br>chapter4_reward/popart.py"]
        RewardShaping --> ValueRescale["Value Rescaling<br>chapter4_reward/value_rescale.py"]
        
        AdvantageEstimation --> GAE["GAE<br>chapter7_tricks/gae.py"]
        
        ClippingMechanisms --> PolicyClip["Policy Clipping"]
        ClippingMechanisms --> ValueClip["Value Clipping<br>chapter7_tricks/value_clip.py"]
        ClippingMechanisms --> DualClip["Dual Clipping<br>chapter7_tricks/dual_clip.py"]
        
        OptimizationTechniques --> GradientClip["Gradient Clipping<br>chapter7_tricks/grad_clip_norm.py"]
        OptimizationTechniques --> Initialization["Initialization<br>chapter7_tricks/orthogonal_init.py"]
        OptimizationTechniques --> Recompute["Recomputation<br>chapter7_tricks/recompute.py"]
    end
```

Sources: README.md, chapter3_obs/chapter3_homework.pdf, chapter7_tricks/chapter7_hw_solution.pdf

## Common Notation in Homework

The course uses consistent notation across homework assignments, as defined in the common notation document:

| Symbol | Meaning |
|--------|---------|
| π(a\|s) | Policy (probability of action a given state s) |
| V(s) | Value function |
| Q(s,a) | Action-value function |
| A(s,a) | Advantage function |
| γ | Discount factor |
| ε | Clipping parameter in PPO |
| η | Learning rate |
| τ | GAE parameter |

For a comprehensive list of notation, see the [common/notation.pdf]() reference document.

Sources: common/notation.pdf

## Recommended Workflow

For optimal learning outcomes, consider following this approach when working with the homework materials:

1. **Preparation**: Review lecture slides and notes before attempting the homework
2. **First Attempt**: Try to solve problems independently without referring to solutions
3. **Code Implementation**: For coding tasks, implement your solution and test against examples
4. **Review**: Check solutions only after making a sincere attempt at the problems
5. **Reflection**: Compare your approach with the provided solutions and identify areas for improvement
6. **Application**: Apply concepts to new problems or extend the examples with your own variations

## Conclusion

The homework and solutions in PPOxFamily are designed to bridge theoretical understanding with practical implementation skills. By working through these materials systematically, learners can develop a comprehensive understanding of PPO and its applications across different domains of reinforcement learning.

For questions related to the course content or homework, refer to the [Q&A Documents](#10.1) wiki page.

Sources: README.md