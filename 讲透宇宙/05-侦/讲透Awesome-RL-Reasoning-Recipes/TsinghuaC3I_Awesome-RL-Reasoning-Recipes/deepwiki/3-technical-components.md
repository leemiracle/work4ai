<!-- source: DeepWiki mcp.deepwiki.com · repo TsinghuaC3I/Awesome-RL-Reasoning-Recipes · page 3 Technical Components · fetched 2026-11-19 -->

# Technical Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of the key technical elements that constitute reinforcement learning (RL) systems for reasoning enhancement in language and multimodal models. The document covers core building blocks, their interactions, and implementation patterns observed across various projects in the Triple R repository.

For information about specific implementations in different domains, see:
- [RL for Large Language Models](#2.1)
- [RL for Multimodal Models](#2.2)
- [RL for Agentic Applications](#2.3)

For details on how these components have evolved across different model families, see [Evolution of R1-Style Models](#4).

## Core Components of RL Reasoning Systems

A typical RL reasoning system consists of several interconnected technical components that work together to enhance a model's reasoning capabilities:

```mermaid
graph TD
    BM["Backbone Model"]
    RL["RL Algorithm"]
    TD["Training Dataset"]
    RC["Rollout Configuration"]
    RF["Reward Function"]
    PO["Policy Optimization"]
    
    BM --> TRP["Training Process"]
    RL --> TRP
    TD --> TRP
    RC --> TRP
    RF --> TRP
    PO --> TRP
    
    TRP --> ERM["Enhanced Reasoning Model"]
    
    subgraph "Training Process Details"
        RG["Response Generation"]
        RE["Reward Evaluation"]
        PA["Policy Adjustment"]
        
        RG --> RE
        RE --> PA
        PA --> RG
    end
```

**Title: Core Components in RL Reasoning Systems**

Sources: [README.md:77-81]()

Let's examine each of these components in detail.

### Backbone Models

Backbone models serve as the foundation upon which reasoning capabilities are built through RL. The choice of backbone model significantly impacts the final performance and capabilities.

| Model Family | Examples | Parameter Sizes | Common Applications |
|--------------|----------|-----------------|---------------------|
| Qwen | Qwen-2.5-7B, Qwen-2.5-32B | 1.5B-32B | Math reasoning, general reasoning |
| DeepSeek | DeepSeek-V3-Base | Various | Initial R1 models |
| Llama | Llama-3.1-8B, Llama-3.3-70B | 3B-70B | Code reasoning, general tasks |
| Qwen-VL | Qwen2-VL-2B, Qwen2.5-VL-7B | 2B-7B | Multimodal reasoning |
| InternVL | InternVL2.5-Pretrained-38B | 38B | Multimodal tasks |

Sources: [README.md:177-191](), [README.md:560-564]()

### Training Datasets

Training datasets provide the problem instances that the model learns to reason about. These typically include:

- **Mathematical reasoning**: MATH, AIME, GPQA, AMC
- **Code reasoning**: Codeforces, SWE-bench, LiveCodeBench
- **Multimodal reasoning**: CLEVR, GeoQA, COCO, RefCOCO
- **Agentic reasoning**: HotpotQA, Wikipedia, search corpora

The size and composition of training datasets vary widely across projects, from just a few thousand examples in highly curated datasets to hundreds of thousands of examples in broader collections.

Sources: [README.md:167-168](), [README.md:236-238](), [README.md:563-564](), [README.md:818-820]()

### Rollout Configurations

Rollout configurations determine how models generate responses during training:

- **Batch size**: Typically 8-512 prompts per batch
- **Samples per prompt**: Usually 4-64 responses generated for each prompt
- **Temperature**: Commonly between 0.6-1.2, controlling response diversity
- **Filtering strategies**: Online filtering, difficulty-based selection, dynamic sampling

Sources: [README.md:168-169](), [README.md:240-241](), [README.md:304-306](), [README.md:564-565]()

## RL Algorithms for Reasoning

RL algorithms form the core of the training process, determining how models learn from experience and feedback. These algorithms can be categorized into policy gradient methods, value-based methods, and hybrid approaches.

```mermaid
graph TD
    RL["RL Algorithms"]
    RL --> PG["Policy Gradient Methods"]
    RL --> VB["Value-Based Methods"]
    RL --> HM["Hybrid Methods"]
    
    PG --> PPO["PPO"]
    PG --> GRPO["GRPO"]
    PG --> REINFORCE["REINFORCE++"]
    PG --> TOPR["TOPR"]
    PG --> LCPO["LCPO"]
    
    VB --> RLOO["RLOO"]
    
    HM --> VCPPO["VC-PPO"]
    HM --> VAPO["VAPO"]
    HM --> DAPO["DAPO"]
    HM --> DrGRPO["Dr. GRPO"]
    
    PPO --> PMLS["Online Policy Mirror Decent"]
    GRPO --> NormTerm["Normalization Terms"]
    REINFORCE --> OffPolicy["Off-Policy Learning"]
    
    VCPPO --> VAI["Value Pretraining"]
    VCPPO --> DGAE["Decoupled GAE"]
    
    DAPO --> CHI["Clip-Higher"]
    DAPO --> TLPG["Token-Level Policy Gradient"]
    DAPO --> ORS["Overlong Reward Shaping"]
    DAPO --> DS["Dynamic Sampling"]
    
    DrGRPO --> UNBIAS["Removes Normalization Bias"]
```

**Title: Taxonomy of RL Algorithms for Reasoning Enhancement**

Sources: [README.md:97-107](), [README.md:401-404](), [README.md:442-447](), [README.md:472-474](), [README.md:500-507]()

### Policy Gradient Methods

1. **PPO (Proximal Policy Optimization)**:
   - A widely used algorithm that ensures stable policy updates
   - Often modified with KL regularization to maintain proximity to the original policy
   - Used in projects like PRIME-RL, SimpleRL, and Open-Reasoner-Zero

2. **GRPO (Generalized Reward-weighted Policy Optimization)**:
   - Introduced with DeepSeek-R1
   - Normalizes advantages across samples
   - May introduce length bias (as noted in Oat-Zero research)
   - Commonly used in multimodal reasoning projects

3. **REINFORCE++**:
   - An extension of the classic REINFORCE algorithm
   - Used in projects like OREAL and R1-Searcher

4. **TOPR (Tapered Off-Policy REINFORCE)**:
   - Uses asymmetric, tapered importance sampling
   - Enables stable and efficient off-policy learning
   - Allows reusing past data effectively

5. **LCPO (Length Controlled Policy Optimization)**:
   - Enables precise control over reasoning output length
   - Balances correctness and adherence to length constraints

Sources: [README.md:235-242](), [README.md:426-432](), [README.md:392-396]()

### Value-Based Methods

1. **RLOO (Reinforcement Learning with Outcome Optimization)**:
   - Focuses on optimizing for final outcomes rather than intermediate steps
   - Used in projects like PRIME-RL

Sources: [README.md:167]()

### Hybrid Methods

1. **VC-PPO (Value-Calibrated PPO)**:
   - Addresses PPO failures in long CoT tasks
   - Uses value pretraining to correct initialization bias
   - Implements decoupled GAE for actor and critic

2. **VAPO (Value-based Augmented PPO)**:
   - Integrates clip-higher, token-level loss, value-pretraining
   - Combines decoupled-GAE, self-imitation learning and group-sampling
   - First value-based RL framework to outperform value-free methods on long CoT tasks

3. **DAPO (Dynamic Advantage PPO)**:
   - Introduces clip-higher to promote diversity and prevent entropy collapse
   - Uses dynamic sampling to enhance training efficiency and stability
   - Employs token-level policy gradient loss for long-chain reasoning
   - Implements overlong reward shaping to reduce reward noise

4. **Dr. GRPO (Debiased Reward-weighted Policy Optimization)**:
   - Fixes GRPO's bias in optimization
   - Removes normalization terms from GRPO that artificially increase response length

Sources: [README.md:370-378](), [README.md:500-507](), [README.md:442-447](), [README.md:472-477]()

## Reward Functions in RL Reasoning

Reward functions provide the critical feedback signals that guide model learning. These can be categorized into rule-based, process-based, and outcome-based rewards.

```mermaid
graph LR
    RF["Reward Functions"]
    RF --> RB["Rule-based"]
    RF --> PB["Process-based"]
    RF --> OB["Outcome-based"]
    
    RB --> FMT["Format Reward"]
    RB --> LOG["Logic Verification"]
    RB --> SYN["Syntax Checking"]
    
    PB --> LEN["Length Penalty"]
    PB --> STP["Step-wise Rewards"]
    PB --> TOK["Token-level Rewards"]
    PB --> PRM["Process Reward Models"]
    
    OB --> ACC["Accuracy Reward"]
    OB --> EM["Exact Match"]
    OB --> F1["F1 Score"]
    
    subgraph "Multimodal Specific"
        IOU["IoU for Visual Tasks"]
        PHY["Physics Reward"]
        RND["Rendering-based"]
    end
    
    PB --> PHY
    PB --> RND
    OB --> IOU
```

**Title: Taxonomy of Reward Functions for RL Reasoning**

Sources: [README.md:124-139](), [README.md:709-712](), [README.md:615-616]()

### Rule-based Rewards

Rule-based rewards evaluate adherence to predefined rules and formats:

1. **Format Rewards**:
   - Verify if the model output follows a specified format
   - Commonly used in projects requiring structured outputs
   - Particularly important in multimodal and agent applications

2. **Logic Verification**:
   - Checks logical consistency and validity of reasoning steps
   - Used in projects like Logic-RL

3. **Syntax Checking**:
   - Verifies code syntax or mathematical notation correctness
   - Crucial for code reasoning tasks

Sources: [README.md:648-649](), [README.md:287-289](), [README.md:794-795]()

### Process-based Rewards

Process-based rewards evaluate the reasoning process itself:

1. **Length Penalty**:
   - Discourages excessively long or short outputs
   - Often combined with other rewards to achieve desired output length
   - Used in projects like LCPO-L1 and Kimi k1.5

2. **Step-wise Rewards**:
   - Evaluates individual reasoning steps rather than just the final answer
   - Used in projects like SWiRL

3. **Token-level Rewards**:
   - Provides fine-grained feedback at the token level
   - Used in PRIME-RL with implicit process rewards

4. **Process Reward Models (PRM)**:
   - Learned models that evaluate the quality of reasoning processes
   - Can be more flexible than hard-coded rule-based rewards

Sources: [README.md:172-173](), [README.md:252-254](), [README.md:392-393](), [README.md:852-853]()

### Outcome-based Rewards

Outcome-based rewards assess the final results:

1. **Accuracy Reward**:
   - Binary or scaled reward based on final answer correctness
   - Most common reward type, used in almost all projects

2. **Exact Match**:
   - Strictly requires the final answer to match the expected result
   - Used in factual QA and tasks with clear right/wrong answers

3. **F1 Score**:
   - Measures overlap between predicted and actual answers
   - Useful for partial credit in tasks like QA

Sources: [README.md:170-171](), [README.md:204](), [README.md:794-795](), [README.md:837-838]()

### Multimodal-Specific Rewards

Specialized rewards for visual and multimodal tasks:

1. **IoU (Intersection over Union)**:
   - Measures spatial overlap for visual detection or segmentation tasks
   - Used in projects like VLM-R1 and Visual-RFT

2. **Physics Reward**:
   - Evaluates physical plausibility in spatial reasoning tasks
   - Used in MetaSpatial

3. **Rendering-based Rewards**:
   - Compares rendered outputs for visual reasoning tasks
   - Used in MetaSpatial for 3D reasoning

Sources: [README.md:601](), [README.md:677-678](), [README.md:709-712]()

## Policy Optimization Techniques

Policy optimization techniques determine how model parameters are updated based on rewards. These techniques are critical for ensuring stable and effective learning.

```mermaid
graph TD
    PO["Policy Optimization"]
    PO --> KL["KL Regularization"]
    PO --> LP["Length Penalty"]
    PO --> TLL["Token-level Loss"]
    PO --> AM["Advantage Modifications"]
    
    KL --> FKL["Fixed Coefficient"]
    KL --> AKL["Adaptive Coefficient"]
    KL --> UKL["Unbiased KL"]
    
    LP --> CLP["Cosine Length Penalty"]
    LP --> LLP["Linear Length Penalty"]
    LP --> OLF["Overlong Filtering"]
    
    TLL --> MTL["Masked Token Loss"]
    TLL --> DTL["Dense Token Loss"]
    
    AM --> CH["Clip-Higher"]
    AM --> DGAE["Decoupled GAE"]
    AM --> LAGAE["Length-adaptive GAE"]
    AM --> AEC["Adaptive Entropy Control"]
```

**Title: Policy Optimization Techniques in RL Reasoning**

Sources: [README.md:170-172](), [README.md:204-206](), [README.md:444-445](), [README.md:534]()

### KL Regularization

KL regularization prevents the policy from deviating too far from the initial policy:

1. **Fixed Coefficient KL Regularization**:
   - Adds a constant-weighted KL divergence term to the loss function
   - Common coefficients range from 0.001 to 0.04
   - Used in many projects including SimpleRL (0.01) and VLM-R1 (0.04)

2. **Adaptive Coefficient KL Regularization**:
   - Dynamically adjusts the KL weight based on divergence magnitude
   - Provides more flexible control over policy updates

3. **Unbiased KL Regularization**:
   - Used in algorithms like REINFORCE++ with low coefficients (0.001)
   - Aims to reduce bias while maintaining stability

Sources: [README.md:240](), [README.md:601](), [README.md:293](), [README.md:777]()

### Length Penalty

Length penalties help control the verbosity of model outputs:

1. **Cosine Length Penalty**:
   - Applies a smooth, periodic penalty based on output length
   - Can be tuned to incentivize various length scaling behaviors
   - Used in projects like Demystify-long-CoT and Open RS

2. **Linear Length Penalty**:
   - Applies a linear penalty based on output length
   - Simpler but less flexible than cosine penalties

3. **Overlong Filtering**:
   - Filters out excessively long outputs during training
   - Used in DAPO to reduce noise and stabilize training

Sources: [README.md:252-254](), [README.md:392-393](), [README.md:458-459](), [README.md:444-445]()

### Token-level Loss

Token-level loss calculations provide fine-grained optimization:

1. **Masked Token Loss**:
   - Applies loss only to relevant tokens, masking others
   - Used in projects like Search-R1 for retrieval tasks

2. **Dense Token Loss**:
   - Applies fine-grained loss calculations at the token level
   - Used in PRIME-RL and VAPO

Sources: [README.md:824](), [README.md:172-173](), [README.md:505-506]()

### Advantage Modifications

Modifications to advantage calculation improve training stability:

1. **Clip-Higher**:
   - Used in DAPO and VAPO
   - Promotes diversity and prevents entropy collapse
   - Only clips the upper bound of advantages

2. **Decoupled GAE**:
   - Separates GAE calculations for actor and critic
   - Addresses reward signal decay in long sequences
   - Used in VC-PPO and VAPO

3. **Length-adaptive GAE**:
   - Adjusts GAE parameters based on sequence length
   - Helps maintain consistent learning across varying output lengths
   - Used in Seed-Thinking-v1.5

4. **Adaptive Entropy Control**:
   - Dynamically adjusts entropy regularization
   - Prevents entropy collapse while allowing exploration
   - Used in Skywork-OR1

Sources: [README.md:443-444](), [README.md:375-376](), [README.md:505-506](), [README.md:521](), [README.md:534]()

## RL Training Workflow

The typical RL training workflow in reasoning projects follows a consistent pattern with variations in specific implementations. Understanding this workflow is essential for implementing effective RL reasoning systems.

```mermaid
flowchart TD
    BM["Backbone Model Selection"]
    DS["Dataset Preparation"]
    RC["Rollout Configuration"]
    
    BM --> RL["RL Training Loop"]
    DS --> RL
    RC --> RL
    
    subgraph "RL Training Loop"
        direction TB
        RG["Response Generation\n(multiple samples per prompt)"]
        RE["Reward Evaluation\n(rule/process/outcome rewards)"]
        PO["Policy Optimization\n(with KL regularization, etc.)"]
        
        RG --> RE
        RE --> PO
        PO --> RG
    end
    
    RL --> EM["Enhanced Model Evaluation"]
    EM --> BN["Benchmark Performance\n(MATH, AIME, MMLU, etc.)"]
```

**Title: Standard RL Training Workflow for Reasoning Enhancement**

Sources: [README.md:77-107](), [README.md:156-747]()

### Training Patterns and Strategies

Common patterns observed across successful RL reasoning projects include:

1. **Multi-stage Training**:
   - Initial SFT (Supervised Fine-Tuning) followed by RL
   - Progressive increases in context length or task difficulty
   - Examples: DeepScaler (iterative context lengthening), Skywork-OR1 (multi-stage GRPO)

2. **Online Filtering**:
   - Dynamically selecting prompts based on model performance
   - Focusing on appropriately challenging examples
   - Examples: PRIME-RL (accuracy filtering), Skywork-OR1 (online filtering and rejection sampling)

3. **Curriculum Learning**:
   - Gradually increasing task difficulty during training
   - Structured progression from simple to complex reasoning
   - Examples: Curr-ReFT, FastCuRL, AdaRFT

4. **Dynamic Sampling**:
   - Adapting sampling strategies during training
   - Often used to balance exploration and exploitation
   - Examples: DAPO, Seed-Thinking-v1.5

Sources: [README.md:272-277](), [README.md:530-532](), [README.md:677-678](), [README.md:112-113](), [README.md:444](), [README.md:521]()

## Implementation Considerations

When implementing RL for reasoning enhancement, several practical considerations affect success:

1. **Computational Resources**:
   - Training resource requirements range from modest (TinyZero: <$30) to substantial (large models with many rollouts)
   - Efficient implementations can achieve strong results with limited compute (e.g., SimpleRL's 7B model with 8K examples)

2. **Stability Challenges**:
   - Length bias in algorithms like GRPO (addressed by Dr. GRPO)
   - Reward sparsity in long reasoning chains (addressed by token-level rewards)
   - Entropy collapse (addressed by clip-higher and adaptive entropy control)

3. **Effective Scaling Strategies**:
   - Iterative lengthening (DeepScaler)
   - Data quality over quantity (LIMR)
   - Targeted curriculum learning (AdaRFT, Curr-ReFT)

4. **Multimodal Considerations**:
   - Vision-specific rewards (IoU, Physics, Rendering-based)
   - Domain adaptation between text and visual reasoning
   - Balancing multimodal inputs in training

Sources: [README.md:90-91](), [README.md:239-241](), [README.md:276-277](), [README.md:472-477](), [README.md:325-327](), [README.md:534](), [README.md:458-459](), [README.md:677-678]()

## Summary

The technical components of RL reasoning systems work together to enhance the reasoning capabilities of language and multimodal models. Key insights from across the repository include:

1. Various RL algorithms (PPO, GRPO, REINFORCE++, etc.) offer different trade-offs between stability, efficiency, and performance.

2. Reward functions span rule-based, process-based, and outcome-based approaches, with specialized rewards for different domains.

3. Policy optimization techniques like KL regularization, length penalties, and advantage modifications are crucial for training stability.

4. Training strategies such as multi-stage training, online filtering, and curriculum learning significantly impact final performance.

5. Implementation considerations around computational resources, stability challenges, and effective scaling strategies determine practical success.

The field continues to evolve rapidly, with new algorithms, reward functions, and optimization techniques being developed to address specific challenges and improve performance on increasingly complex reasoning tasks.

Sources: [README.md:77-888]()

---

