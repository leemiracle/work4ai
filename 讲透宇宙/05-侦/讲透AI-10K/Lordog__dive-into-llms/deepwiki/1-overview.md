<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documents/chapter4/README.md](documents/chapter4/README.md)
- [pics/icon/cover.png](pics/icon/cover.png)
- [pics/icon/title.jpg](pics/icon/title.jpg)

</details>



This document provides a comprehensive overview of the "Dive Into LLMs" tutorial series, an educational resource designed to introduce users to Large Language Models (LLMs) through practical programming exercises and implementations.

## Purpose and Scope

The `dive-into-llms` repository is an educational tutorial series focused on providing hands-on experience with Large Language Model technologies. Developed from lecture materials for courses at Shanghai Jiao Tong University (NIS8021 and NIS3353), this series aims to help students and researchers quickly grasp LLM concepts through simplified implementations and practical examples [README.md:42-45]().

The series covers a structured progression of LLM topics—from foundational concepts like fine-tuning and deployment to advanced applications including mathematical reasoning, GUI agents, and model security. Each chapter includes theoretical content (slides), practical implementations (Jupyter notebooks), and instructional guides [README.md:46-60]().

Sources: [README.md:42-45](), [README.md:46-60]()

## Project Structure

The repository is organized into 11 distinct chapters, reflecting the evolution of LLM research and application.

```mermaid
flowchart TD
    subgraph "dive-into-llms Tutorial Series"
        C1["1. Fine-tuning & Deployment"] --> C2["2. Prompting & CoT"]
        C2 --> C3["3. Knowledge Editing"]
        C3 --> C4["4. Mathematical Reasoning"]
        C4 --> C5["5. Model Watermarking"]
        C5 --> C6["6. Jailbreak Attacks"]
        C6 --> C7["7. LLM Steganography"]
        C7 --> C8["8. Multi-modal LLMs"]
        C8 --> C9["9. GUI Agents"]
        C9 --> C10["10. Agent Security"]
        C10 --> C11["11. RLHF Alignment"]
    end
```

For details on the repository layout and hardware requirements (such as the 40GB VRAM needed for math reasoning), see [Project Structure](#1.1).

Sources: [README.md:46-60](), [documents/chapter4/README.md:11-18]()

## Tutorial Content Progression

The tutorials follow a logical progression that builds technical knowledge cumulatively, starting with foundational concepts and advancing to specialized domains:

### Progression Logic
1.  **Foundations**: Learning how to adapt pre-trained models via SFT and prompt engineering [README.md:50-51]().
2.  **Model Control**: Modifying internal knowledge and embedding hidden identifiers (Watermarking/Steganography) [README.md:52-56]().
3.  **Advanced Capabilities**: Distilling reasoning logic for math and enabling multi-modal/GUI interaction [README.md:53-58]().
4.  **Security & Alignment**: Understanding attacks (Jailbreaking) and safety guardrails (RLHF, R-Judge) [README.md:55-60]().

For a detailed mapping of learning objectives to specific notebook entrypoints, see [Tutorial Content Progression](#1.2).

Sources: [README.md:50-60]()

## Key Systems and Frameworks

The repository bridges high-level LLM concepts with concrete code entities across several specialized frameworks.

### 1. Mathematical Reasoning (Mini-R1 Distillation)
This module uses SFT to train `Qwen2.5-Math-1.5B` on the `DeepMath-103K` dataset, teaching models to perform reflection and verification [documents/chapter4/README.md:2-3]().

### 2. Knowledge Editing (EasyEdit)
Uses the `BaseEditor` class and algorithms like `ROME` and `MEMIT` to modify model weights for specific facts.

### 3. Multi-modal Any-to-Any (NExT-GPT)
An architecture combining `ImageBind` (Encoder), `Vicuna` (LLM), and various `Diffusion` models (Decoders) to handle text, image, video, and audio [README.md:57]().

### 4. GUI Automation (OS-Kairos)
Fine-tunes `Qwen2-VL-7B` using `LLaMA-Factory` to convert visual inputs into executable actions like `CLICK` or `SCROLL` [README.md:58]().

### 5. Watermarking & Steganography
Associates generation logic with hidden bitstreams or logit-biasing algorithms.

**System-to-Code Mapping: Watermarking Pipeline**
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Input["User Prompt"]
        Output["Watermarked Text"]
    end

    subgraph "Code Entity Space"
        Model["Baichuan-7B (Model)"]
        Gen["gen.py (Logit Biasing)"]
        Detect["detect.py (Z-Score)"]
        Eval["eval_detection.py (AUC/F1)"]
    end

    Input --> Gen
    Model --> Gen
    Gen --> Output
    Output --> Detect
    Detect --> Eval
```

Sources: [README.md:54](), [README.md:56](), [documents/chapter4/README.md:2-3]()

## Educational Purpose and Audience

This tutorial series is designed for:
*   **Students**: Seeking practical understanding of NLP and AI Security.
*   **Researchers**: Needing baseline implementations for knowledge editing or jailbreak testing.
*   **Developers**: Transitioning to LLM application development, including agentic workflows.

The repository emphasizes "Learning by Doing" by providing complete environments and scripts for every stage of the LLM lifecycle.

Sources: [README.md:42-45](), [README.md:64-68]()

---

