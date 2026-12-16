<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 6 Interview Preparation and Question Bank · fetched 2026-11-13 -->

# Interview Preparation and Question Bank

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/asia.md](companies/asia.md)
- [question-bank/README.md](question-bank/README.md)
- [question-bank/anker_allin_embodied_ai_interview_2025.md](question-bank/anker_allin_embodied_ai_interview_2025.md)
- [question-bank/code_answers.md](question-bank/code_answers.md)
- [question-bank/code_questions.md](question-bank/code_questions.md)
- [question-bank/honor_embodied_ai_interview_2025.md](question-bank/honor_embodied_ai_interview_2025.md)
- [question-bank/leetcode_beginner_diary.md](question-bank/leetcode_beginner_diary.md)
- [question-bank/questions.md](question-bank/questions.md)
- [question-bank/sharp_robotics_round2_coding_2025.md](question-bank/sharp_robotics_round2_coding_2025.md)
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md](question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md)
- [question-bank/xinghaitu_interview_infra_llm_2026.md](question-bank/xinghaitu_interview_infra_llm_2026.md)
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md](question-bank/zhongqing_robotics_embodied_vla_interview_2025.md)

</details>



This section provides a structured technical evaluation framework for Vision-Language-Action (VLA) and Embodied AI roles. It consolidates real-world interview questions, coding challenges, and company-specific transcripts to help candidates and interviewers navigate the complex intersection of robotics and large models. The directory is organized by difficulty levels (Junior vs. Senior) and covers three core domains: theoretical foundations, coding proficiency, and industry-specific case studies.

## Directory Structure and Assessment Framework

The `question-bank/` directory contains 15 files designed to simulate the rigorous technical bars of leading robotics companies [question-bank/README.md:1-21](). The framework emphasizes **Engineering Intuition** over rote memorization, focusing on "why" specific architectural choices (e.g., Loss functions, model backbones) are made for physical hardware [question-bank/README.md:47-50]().

### Assessment Dimensions
*   **Junior Level**: Focuses on core Transformer mechanics, basic PyTorch proficiency, and fundamental spatial math [question-bank/README.md:11-14]().
*   **Senior Level**: Evaluates system design, distributed training infrastructure (DDP/ZeRO), and the ability to handle long-horizon reasoning and safety constraints [question-bank/README.md:21-24]().

## Theoretical Question Bank: Policy, Training, and Architecture

The theoretical bank contains over 460 questions categorized into three high-level pillars of VLA development [question-bank/questions.md:1-3]().

*   **Category A: Policy & Action**: Covers action representation techniques such as **Action Chunking** [question-bank/questions.md:39-42](), **Temporal Ensembling** [question-bank/questions.md:61-64](), and the mathematical advantages of **6D Rotation** over quaternions [question-bank/questions.md:103-111]().
*   **Category B: Training & Optimization**: Focuses on large-scale distributed training (DDP vs. ZeRO-1) [question-bank/xinghaitu_interview_infra_llm_2026.md:22-25](), parameter-efficient fine-tuning (LoRA) [question-bank/honor_embodied_ai_interview_2025.md:47-53](), and data strategies for co-training.
*   **Category C: Architecture & Reasoning**: Deep dives into multi-modal fusion, **Flow Matching** vs. **Diffusion Policy** [question-bank/questions.md:212-219](), and the integration of tactile feedback into VLA backbones.

For details, see [Theoretical Question Bank: Policy, Training, and Architecture](#6.1).

## Coding Challenges and 6D Pose Estimation

The coding section provides a curriculum of 50+ problems ranging from Python basics to specialized robotics algorithms [question-bank/README.md:15-17]().

### Coding Domains
| Domain | Key Topics |
| :--- | :--- |
| **Numerical Computing** | Matrix multiplication optimization, cache-friendly loops [question-bank/sharp_robotics_round2_coding_2025.md:10-23]() |
| **PyTorch Training** | Custom Datasets, AMP (Automatic Mixed Precision), DDP minimal examples [question-bank/code_questions.md:42-54]() |
| **SLAM & Control** | PnP位姿估计, RANSAC, PID (Anti-windup), Pure Pursuit [question-bank/code_questions.md:83-114]() |
| **Data Formats** | HDF5/RLDS conversion, time-series resampling, and sensor alignment [question-bank/code_questions.md:171-198]() |

This section also includes a dedicated playbook for **6D Pose Estimation**, covering workflows from initial detection (PnP) to refinement (ICP) and multi-view fusion [question-bank/README.md:25-28]().

For details, see [Coding Challenges and 6D Pose Estimation](#6.2).

## Company-Specific Interview Transcripts

The handbook archives real-world interview transcripts from 2025 and 2026, providing a "interviewer's perspective" on current industry trends.

### Key Transcripts
*   **Tencent Robotics X (Surgery)**: High-difficulty questions on VLM×Diffusion decoupling and Mamba for long-term memory in surgical contexts [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-12]().
*   **Zhongqing Robotics**: Deep dive into Transformer normalization (BN vs. LN) and attention formulas [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:1-6]().
*   **Anker (All-in Embodied)**: Focuses on Reinforcement Learning (Policy Gradient derivations) and MPC solvers (qpOASES/OSQP) [question-bank/anker_allin_embodied_ai_interview_2025.md:1-14]().
*   **Xinghaitu**: Evaluation of training infrastructure, CPU offloading, and resume data continuity [question-bank/xinghaitu_interview_infra_llm_2026.md:1-5]().

For details, see [Company-Specific Interview Transcripts](#6.3).

## Relationship Between Interview Components

The following diagram illustrates how the theoretical concepts map to specific coding entities and company evaluation frameworks within the handbook.

### Knowledge-to-Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Theoretical Concepts)"
        A["Action Chunking"]
        B["Flow Matching"]
        C["Distributed Training"]
    end

    subgraph "Code Entity Space (Implementation)"
        A_CODE["act.md: Temporal Ensemble"]
        B_CODE["pi0_flow_matching.md: ODE Solver"]
        C_CODE["DDP(model, device_ids=[rank])"]
    end

    subgraph "Evaluation (Company Transcripts)"
        TENCENT["Tencent: Chunk closed-loop"]
        XINGHAITU["Xinghaitu: ZeRO-1 Memory Savings"]
    end

    A --> A_CODE
    B --> B_CODE
    C --> C_CODE
    A_CODE -.-> TENCENT
    C_CODE -.-> XINGHAITU
```
Sources: [question-bank/questions.md:39-57](), [question-bank/questions.md:212-229](), [question-bank/code_questions.md:53-54](), [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:36-44](), [question-bank/xinghaitu_interview_infra_llm_2026.md:22-47]()

### Interview Pipeline Flow
```mermaid
sequenceDiagram
    participant Candidate
    participant "question-bank/code_questions.md" as Coding
    participant "question-bank/questions.md" as Theory
    participant "Company Transcripts" as RealWorld

    Candidate->>Coding: Practice Python/PyTorch (Q1-Q12)
    Candidate->>Theory: Study Policy & Action (Category A)
    Theory->>RealWorld: Map to Tencent/Anker Questions
    RealWorld->>Candidate: Engineering Intuition & Fallback Strategies
```
Sources: [question-bank/README.md:1-40](), [question-bank/code_questions.md:10-15](), [question-bank/questions.md:14-16]()

## Sources
- [question-bank/README.md:1-50]()
- [question-bank/questions.md:1-275]()
- [question-bank/code_questions.md:1-221]()
- [question-bank/tencent_roboticsx_embodied_surgery_interview_2026.md:1-226]()
- [question-bank/xinghaitu_interview_infra_llm_2026.md:1-192]()
- [question-bank/anker_allin_embodied_ai_interview_2025.md:1-171]()
- [question-bank/honor_embodied_ai_interview_2025.md:1-142]()
- [question-bank/sharp_robotics_round2_coding_2025.md:1-235]()
- [question-bank/zhongqing_robotics_embodied_vla_interview_2025.md:1-147]()

---

