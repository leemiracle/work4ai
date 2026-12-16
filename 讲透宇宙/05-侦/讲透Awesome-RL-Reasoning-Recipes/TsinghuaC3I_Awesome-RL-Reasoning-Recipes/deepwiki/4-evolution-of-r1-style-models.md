<!-- source: DeepWiki mcp.deepwiki.com · repo TsinghuaC3I/Awesome-RL-Reasoning-Recipes · page 4 Evolution of R1-Style Models · fetched 2026-11-19 -->

# Evolution of R1-Style Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document traces the development and influence of DeepSeek-R1 and its derivatives, examining how this family of reinforcement learning approaches has evolved to enhance reasoning capabilities in language models. We explore the core architectural improvements, multimodal extensions, and agentic applications that have emerged from the original R1 paradigm. For information about specific RL algorithms used in these models, see [RL Algorithms for Reasoning](#3.1).

## Introduction to R1-Style Models

R1-style models represent a significant approach in enhancing large language models' reasoning capabilities through reinforcement learning. Unlike traditional methods that rely heavily on supervised fine-tuning (SFT) with human-annotated reasoning chains, R1 models use rule-based rewards and specialized RL algorithms to teach models to reason effectively—often without any SFT phase at all.

The R1 approach emerged with DeepSeek-R1 in early 2025, demonstrating that large-scale reinforcement learning could produce emergent "aha moments" (self-reflective reasoning) in language models. The approach proved remarkably effective while being significantly more cost-efficient than comparable models from organizations like OpenAI.

### Key Characteristics of R1-Style Models

- **Base Model Training**: Often begins with a capable base model that has some inherent reasoning abilities
- **Zero-SFT Approach**: Many variants skip supervised fine-tuning entirely, using only RL
- **Rule-Based Rewards**: Typically use objective, verifiable reward functions rather than human preferences
- **Specialized RL Algorithms**: Often use variations of GRPO (Generalized Reinforcement Policy Optimization)
- **Long-Chain Reasoning**: Encourage development of detailed step-by-step reasoning processes
- **Emerging Self-Reflection**: Models often develop the ability to catch and correct their own mistakes

Sources: [README.md:177-191]()

## Timeline and Genealogy of R1-Style Models

### Timeline Diagram

```mermaid
flowchart LR
    subgraph "January 2025"
        DeepSeekR1["DeepSeek-R1\n(Jan 22)"]
        KimiK15["Kimi k1.5\n(Jan 22)"]
        TinyZero["TinyZero\n(Jan 24)"]
        OpenR1["Open-R1\n(Jan 24)"]
        SimpleRL["SimpleRL-Reason\n(Jan 25)"]
        OpenR1MM["Open-R1-MultiModal\n(Jan 28)"]
    end

    subgraph "February 2025"
        R1V["R1-V\n(Feb 02)"]
        DeepScaleR["DeepScaleR\n(Feb 10)"]
        VLMR1["VLM-R1\n(Feb 15)"]
        OpenRZ["Open-Reasoner-Zero\n(Feb 17)"]
    end

    subgraph "March 2025"
        VisualR1Zero["VisualThinker-R1-Zero\n(Mar 10)"]
        SearchR1["Search-R1\n(Mar 12)"]
        OatZero["Oat-Zero\n(Mar 21)"]
        R1Searcher["R1-Searcher\n(Mar 18)"]
    end

    DeepSeekR1 --> OpenR1
    DeepSeekR1 --> SimpleRL
    DeepSeekR1 --> DeepScaleR
    DeepSeekR1 --> OpenRZ
    DeepSeekR1 --> OatZero
    
    DeepSeekR1 --> OpenR1MM
    OpenR1MM --> R1V
    OpenR1MM --> VLMR1
    OpenR1MM --> VisualR1Zero
    
    DeepSeekR1 --> R1Searcher
    DeepSeekR1 --> SearchR1

    class DeepSeekR1 mainNode;
    classDef mainNode stroke-width:3px;
```

Sources: [README.md:28-42](), [README.md:52-65](), [README.md:67-70]()

## Core Architecture and Evolution

DeepSeek-R1 established the foundational approach that inspired numerous variants. To understand how these models relate and evolved, let's examine the core architecture and training methodology that characterizes R1-style models.

### R1 Core Architecture Diagram

```mermaid
flowchart TB
    subgraph "R1-Style Training Pipeline"
        direction TB
        BaseModel["Base LLM\n(e.g., DeepSeek-V3-Base, Qwen2.5)"]
        RLAlgo["RL Algorithm\n(GRPO/PPO)"]
        Rollout["Rollout System\n(Generate multiple responses)"]
        Reward["Rule-based Reward Function\n(Accuracy verification)"]
        OptimizeLoss["Optimize Policy\n(w/without KL regularization)"]
        
        BaseModel --> Rollout
        Rollout --> Reward
        Reward --> RLAlgo
        RLAlgo --> OptimizeLoss
        OptimizeLoss --> BaseModel
    end

    subgraph "Model Variants"
        direction LR
        R1["DeepSeek-R1\n(Full model)"]
        R1Zero["DeepSeek-R1-Zero\n(No SFT)"]
    end

    BaseModel -.- R1Zero
    OptimizeLoss -.- R1
```

Sources: [README.md:177-191](), [README.md:221-240]()

## Core LLM Improvements

After DeepSeek-R1's initial release, several projects focused on replicating, scaling, or improving the core approach for text-based reasoning.

### Open-R1

Open-R1 was the first fully open-source replication of the DeepSeek-R1 reinforcement learning training pipeline, making this advanced RL technique accessible to the broader research community. It was developed by Hugging Face and released in January 2025.

**Key contributions:**
- Complete open-source implementation of R1-Zero training methodology
- Public release of training data and model weights
- Demonstrated successful replication with Qwen-7B backbone

Sources: [README.md:91-92]()

### SimpleRL-Reason

SimpleRL-Reason demonstrated that the R1 approach could work efficiently with much less data than originally thought. Developed by HKUST, this project showed that a 7B parameter model could achieve strong reasoning capabilities with only 8K training examples.

**Key contributions:**
- Proved R1-style training works with limited data (8K examples vs. hundreds of thousands)
- Demonstrated emergence of long chain-of-thought and self-reflection in smaller models
- Achieved comparable performance to much larger models on complex reasoning benchmarks

Sources: [README.md:229-241]()

### DeepScaleR

DeepScaleR pushed the boundaries of model scaling, showing that even a 1.5B parameter model could achieve remarkable reasoning capabilities when trained with scaled RL and an iterative context lengthening scheme.

**Key contributions:**
- Successfully scaled down to 1.5B parameters while maintaining strong reasoning
- Introduced iterative context lengthening for more effective training
- Outperformed much larger models including OpenAI's O1-Preview on complex math benchmarks

Sources: [README.md:264-277]()

### Open-Reasoner-Zero

Open-Reasoner-Zero (ORZ) built upon the R1-Zero approach with improved efficiency. Developed by StepFun and Tsinghua University, it achieved notable performance improvements while requiring fewer training steps than the original DeepSeek-R1-Zero.

**Key contributions:**
- Released open-source 7B and 32B parameter models
- Outperformed DeepSeek-R1-Zero-Qwen-32B on the challenging GPQA Diamond benchmark
- Demonstrated more efficient training methodology

Sources: [README.md:331-344]()

### Oat-Zero

Oat-Zero provided a critical analysis of R1-Zero-like training methods, identifying biases in the GRPO algorithm and proposing improvements. This project offered not just model improvements but deeper theoretical understanding of R1-style training.

**Key contributions:**
- Identified optimization bias in GRPO that artificially increases response length
- Introduced Dr. GRPO (Debiased GRPO) algorithm to address these issues
- Demonstrated that some reasoning capabilities ("aha moments") exist in base models before RL

Sources: [README.md:464-477]()

## Relationship Between Core LLM Variants

```mermaid
graph TD
    subgraph "Original R1 Models"
        DeepSeekR1["DeepSeek-R1"]
        DeepSeekR1Zero["DeepSeek-R1-Zero"]
    end

    subgraph "Open Source Replications"
        OpenR1["Open-R1\n(HuggingFace)"]
        OpenRZ["Open-Reasoner-Zero\n(StepFun & THU)"]
    end
    
    subgraph "Scaling Studies"
        SimpleRL["SimpleRL\n(7B, 8K examples)"]
        DeepScaleR["DeepScaleR\n(1.5B parameters)"]
        TinyZero["TinyZero\n(3B parameters)"]
    end
    
    subgraph "Theoretical Improvements"
        OatZero["Oat-Zero\n(Dr. GRPO algorithm)"]
        DAPO["DAPO\n(Dynamic sampling)"]
    end

    DeepSeekR1 --> OpenR1
    DeepSeekR1Zero --> OpenRZ
    DeepSeekR1Zero --> SimpleRL
    DeepSeekR1Zero --> DeepScaleR
    DeepSeekR1Zero --> TinyZero
    DeepSeekR1Zero --> OatZero
    DeepSeekR1 --> DAPO
```

Sources: [README.md:26-48](), [README.md:464-477](), [README.md:434-447]()

## Multimodal Extensions

The success of R1-style training for text-based reasoning quickly led to adaptations for multimodal models, extending these techniques to enhance visual reasoning capabilities.

### Open-R1-MultiModal

Open-R1-MultiModal was the first project to adapt the R1-Zero approach to vision-language models (VLMs). Developed by LLMs Lab in January 2025, it provided open-source implementation of R1-style training for multimodal reasoning.

**Key contributions:**
- First open-source implementation of R1-Zero for multimodal models
- Released trained models using Qwen2-VL backbones
- Demonstrated effectiveness of RL techniques for visual reasoning tasks

Sources: [README.md:557-569]()

### R1-V

R1-V applied reinforcement learning, specifically RLV-Instruct, to enhance complex visual reasoning and instruction-following capabilities in VLMs. This project explored different visual reasoning domains including counting, geometry, and complex visual reasoning.

**Key contributions:**
- Applied RL to three distinct visual reasoning domains
- Demonstrated especially strong improvements in complex visual reasoning tasks
- Showed significant generalization to out-of-distribution visual tasks

Sources: [README.md:573-586]()

### VLM-R1

VLM-R1 focused on creating stable and generalizable reinforcement learning training for vision-language models. The project showed particularly strong improvements on complex visual reasoning tasks and out-of-domain benchmarks.

**Key contributions:**
- Stabilized R1-style training for VLMs
- Demonstrated enhanced generalization to novel visual tasks
- Achieved state-of-the-art results on object detection and visual reasoning

Sources: [README.md:590-603]()

### VisualThinker-R1-Zero

VisualThinker-R1-Zero successfully adapted the zero-SFT approach of R1-Zero to visual reasoning, achieving strong performance without any supervised fine-tuning. The project demonstrated that complex visual reasoning capabilities could emerge directly through reinforcement learning.

**Key contributions:**
- Applied zero-SFT R1 training to visual models
- Achieved state-of-the-art visual reasoning without supervised data
- Demonstrated significant improvements on complex visual benchmarks

Sources: [README.md:639-652]()

### Comparison of Multimodal R1 Extensions

| Model | Base Architecture | Key Focus | Notable Results | Training Data Size |
|-------|------------------|-----------|-----------------|-------------------|
| Open-R1-MultiModal | Qwen2-VL 2B/7B | First open-source implementation | Mixed results across benchmarks | 7.7K examples |
| R1-V | Qwen2-VL 2B/7B | Domain-specific training | +49% on complex visual reasoning | 37.8K examples |
| VLM-R1 | Qwen2.5-VL-3B | Stability and generalization | +4.5% on object detection | 24K examples |
| VisualThinker-R1-Zero | Qwen2-VL-2B | Zero-SFT for visual reasoning | +62% on visual spatial reasoning | 218K examples |

Sources: [README.md:557-652]()

## Multimodal R1 Architecture Diagram

```mermaid
flowchart TB
    subgraph "VLM R1-Style Training"
        BaseVLM["Base Vision-Language Model\n(e.g., Qwen2-VL)"]
        ImagePrompt["Image + Text Prompt"]
        RLAlgo["RL Algorithm\n(GRPO/PPO)"]
        VisualRollout["Generate Multiple Responses"]
        VisualReward["Visual Reward Functions\n(IoU, Format, Accuracy)"]
        OptimizePolicy["Optimize VLM Policy"]
        
        BaseVLM --> ImagePrompt
        ImagePrompt --> VisualRollout
        VisualRollout --> VisualReward
        VisualReward --> RLAlgo
        RLAlgo --> OptimizePolicy
        OptimizePolicy --> BaseVLM
    end

    subgraph "Visual Reasoning Tasks"
        VC["Visual Counting"]
        GR["Geometry Reasoning"]
        OD["Object Detection"]
        VQA["Complex Visual QA"]
    end

    VisualReward --- VC
    VisualReward --- GR
    VisualReward --- OD
    VisualReward --- VQA
```

Sources: [README.md:573-603]()

## Agentic Applications

The R1 paradigm has also been extended to create more interactive agents that can leverage external tools and engage with environments.

### R1-Searcher

R1-Searcher enhanced LLM reasoning through reinforcement learning by training models to perform adaptive model-based search during generation. This approach enabled more flexible thinking depth compared to fixed-step methods like R1-Zero.

**Key contributions:**
- Integrated RAG with RL to enable models to invoke external search during reasoning
- Demonstrated generalization from in-domain to out-of-domain datasets
- Enabled seamless switching to online search for up-to-date information

Sources: [README.md:785-797]()

### Search-R1

Search-R1 introduced a novel RL framework enabling LLMs to interact with search engines in an interleaved manner with their reasoning process. The project demonstrated significant improvements over traditional RAG baselines.

**Key contributions:**
- Developed framework for interleaved reasoning and search
- Implemented token-level masking of retrieved tokens to ensure stable optimization
- Achieved 41% improvement over RAG baselines on QA tasks

Sources: [README.md:813-826]()

## Agentic R1 Architecture

```mermaid
flowchart TB
    subgraph "Agent R1 Training Pipeline"
        BaseModel["Base Language Model"]
        AgentPrompt["User Query"]
        Reasoning["Model Reasoning"]
        ToolUse["Tool Use Decision"]
        Search["Search API Call"]
        SearchResults["Process Search Results"]
        ContinueReasoning["Continue Reasoning"]
        FinalAnswer["Generate Final Answer"]
        
        BaseModel --> AgentPrompt
        AgentPrompt --> Reasoning
        Reasoning --> ToolUse
        ToolUse -->|"Yes"| Search
        ToolUse -->|"No"| ContinueReasoning
        Search --> SearchResults
        SearchResults --> ContinueReasoning
        ContinueReasoning --> FinalAnswer
    end
    
    subgraph "Agent RL Components"
        RewardFunction["Reward Function\n(Accuracy + Format)"]
        TokenMasking["Retrieved Token Masking"]
        RLOptimization["GRPO/REINFORCE++ Optimization"]
    end
    
    FinalAnswer --> RewardFunction
    TokenMasking --- RLOptimization
    RewardFunction --> RLOptimization
    RLOptimization --> BaseModel
```

Sources: [README.md:785-826]()

## Key Technical Trends Across R1-Style Models

Several important technical trends have emerged across the evolution of R1-style models:

### 1. Algorithm Refinements

The original GRPO algorithm has been refined and improved:
- **Dr. GRPO** (Oat-Zero): Removed biases that artificially increased response length
- **DAPO** (ByteDance/THU): Added dynamic sampling, token-level loss, and overlong shaping
- **VC-PPO** (ByteDance): Addressed value function inaccuracies with value pretraining

Sources: [README.md:464-477](), [README.md:434-447](), [README.md:365-378]()

### 2. Model Scaling

R1-style training has been proven effective across different model scales:
- **DeepSeek-R1**: 32B+ parameters
- **SimpleRL/Open-R1**: 7B parameters
- **DeepScaleR/TinyZero**: 1.5B-3B parameters

This demonstrates the flexibility of the approach and its applicability to both large and small models.

Sources: [README.md:229-241](), [README.md:264-277](), [README.md:85-95]()

### 3. Training Efficiency

Improved training efficiency has been a consistent focus:
- **SimpleRL**: 8K examples vs. hundreds of thousands
- **LIMR**: Selected 1.4K high-quality examples to outperform larger datasets
- **Iterative Context Lengthening** (DeepScaleR): More effective length scaling

Sources: [README.md:229-241](), [README.md:315-327](), [README.md:264-277]()

### 4. Domain Extension

The R1 approach has been extended far beyond its original mathematical reasoning focus:
- **Multimodal Reasoning**: Visual counting, geometry, object detection
- **Agent Capabilities**: Search integration, tool use
- **Domain-Specific Applications**: Code reasoning, logical puzzles, physical reasoning

Sources: [README.md:573-652](), [README.md:785-826](), [README.md:52-70]()

## Comparative Analysis of R1-Style Models

### Performance Comparison Table

| Model | Size | Training Data | MATH-500 | AIME 2024 | GPQA | Key Innovation |
|-------|------|---------------|----------|-----------|------|----------------|
| DeepSeek-R1 | 32B+ | Not disclosed | SoTA | SoTA | SoTA | Original R1 framework |
| SimpleRL | 7B | 8K examples | GPT-4o level | GPT-4o level | - | Minimal data requirements |
| DeepScaleR | 1.5B | Combined datasets | Competitive | Competitive | - | Small model scaling |
| Open-Reasoner-Zero | 32B | 57K examples | GPT-4o level | GPT-4o level | SoTA | Efficient training |
| Oat-Zero | 7B/1.5B | MATH dataset | Competitive | Competitive | - | Algorithm improvements |

Sources: [README.md:177-191](), [README.md:229-241](), [README.md:264-277](), [README.md:331-344](), [README.md:464-477]()

## Future Directions

Based on the evolution of R1-style models, several promising future directions are emerging:

1. **Continued Algorithm Refinement**: More stable, efficient RL algorithms specifically designed for reasoning tasks
2. **Multi-Modal Integration**: Deeper integration of reasoning across modalities (text, vision, audio)
3. **Agent Capabilities**: Enhanced tool use, planning, and interactive reasoning
4. **Theoretical Understanding**: Better understanding of why and how RL produces reasoning capabilities
5. **Industry Applications**: Domain-specific applications in areas like science, medicine, and finance

The R1 approach has demonstrated that reinforcement learning can be a powerful technique for enhancing reasoning in language models, often without requiring the extensive supervised fine-tuning previously considered necessary. This paradigm continues to expand and evolve across different model sizes, modalities, and application domains.

Sources: [README.md:1-893]()

---

