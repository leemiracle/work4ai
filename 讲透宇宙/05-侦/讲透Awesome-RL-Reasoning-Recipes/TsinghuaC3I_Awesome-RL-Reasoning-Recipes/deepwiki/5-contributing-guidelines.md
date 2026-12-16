<!-- source: DeepWiki mcp.deepwiki.com · repo TsinghuaC3I/Awesome-RL-Reasoning-Recipes · page 5 Contributing Guidelines · fetched 2026-11-19 -->

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document outlines the process and requirements for contributing to the Awesome RL Reasoning Recipes ("Triple R") repository. These guidelines ensure consistency, quality, and accuracy of information in this curated collection of resources related to reinforcement learning (RL) for reasoning in Language Models, Multimodal Models, and Agentic Applications.

## Purpose and Scope

The Awesome RL Reasoning Recipes repository serves as a comprehensive catalog of projects that apply reinforcement learning techniques to enhance reasoning capabilities in AI systems. Contributions should focus on:

- Adding new RL reasoning projects, papers, or resources
- Updating information about existing entries
- Improving documentation or organization

The repository specifically focuses on reinforcement learning approaches for reasoning tasks, particularly those published from 2025 onward. For information about the taxonomy and categorization of projects, see [RL Reasoning Taxonomy](#2).

Sources: [README.md:4-5](), [README.md:78-80]()

## Contribution Workflow

The general process for contributing to the repository follows the standard GitHub workflow:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Commit"]
    E --> F["Push to Fork"]
    F --> G["Create PR"]
    G --> H["Maintainer Review"]
    H --> I["Merge"]
```

As stated in the README: "If you have any updates or improvements for this document, please feel free to submit a **Pull Request**."

Sources: [README.md:857-858]()

## Project Entry Format

When adding a new project to the repository, you must follow the established template format to ensure consistency across all entries. This makes the information easily accessible and comparable for users.

### Project Template Structure

The repository organizes projects into three main categories, and each project entry follows a standardized format:

```mermaid
flowchart TD
    subgraph "Repository Structure"
        Main["RL Reasoning Repository"]
        Main --> Cat1["Large Language Models"]
        Main --> Cat2["Multimodal Models"]
        Main --> Cat3["Agentic Applications"]
    end
    
    subgraph "Project Entry Template"
        Entry["Project Entry"]
        Entry --> ID["ID and Date Format: YYYY.MMDD"]
        Entry --> Title["Project/Paper Title with Link"]
        Entry --> GitHub["GitHub Repository Link"]
        Entry --> Model["Backbone Model Specification"]
        Entry --> Algorithm["RL Algorithm Details"]
        Entry --> Dataset["Training Dataset Information"]
        Entry --> Rollout["Rollout Configuration"]
        Entry --> Reward["Reward Function Description"]
        Entry --> Policy["Policy Optimization Method"]
        Entry --> Benchmark["Benchmark Results"]
        Entry --> Insights["Core Insights (< 30 words)"]
        Entry --> Notes["Additional Notes (Optional)"]
    end
```

### Required Template Format

The specific template that must be used for all project entries is provided in the README:

```
| Project or Paper      | [Project name or Paper title]()                          |
| :-------------------- | :------------------------------------------------------- |
| GitHub                | [Username/Project]()                                     |
| Backbone Model        | (Base / Instruct / Reasoning;  HF Model)                 |
| RL Algorithm          | (PPO / GRPO / RLOO / REINFORCE++; OpenRLHF / Verl / Trl) |
| Training Dataset      | (Size / Source / HF Dataset)                             |
| Rollout Configuration | (Batch Size * N Samples ; Temperature; Dynamic Sampling) |
| Reward Function       | (Outcome; Process; Repetition & Length)                  |
| Policy Optimization   | (KL Loss; Length Penalty; Token-level loss)              |
| Benchmark             | (MATH/GPQA; R1 level; GPT-4o level)                      |
| Core Insights         | (Empirical / Theoretical / Insightful Curves)            |
| Additional Notes      | (e.g., code snippet)                                     |
```

Sources: [README.md:861-874]()

## Project Categorization

When adding a new project, you must categorize it into one of the three main sections based on its primary focus:

```mermaid
flowchart TD
    A["New Project"] --> B{"Determine Category"}
    B -->|"Text-only reasoning"| C["Large Language Models"]
    B -->|"Text + visual reasoning"| D["Multimodal Models"]
    B -->|"Interactive systems"| E["Agentic Applications"]
    
    C --> F["Add to LLM Section\nREADME.md:26-51"]
    D --> G["Add to Multimodal Section\nREADME.md:51-66"]
    E --> H["Add to Agentic Applications\nREADME.md:66-71"]
```

Sources: [README.md:17-25](), [README.md:83-146]()

## Data Requirements and Information Quality

For each project entry, you should provide comprehensive technical information to accurately represent the project. The quality and accuracy of information are critical for the repository's value as a technical resource.

### Required Information

| Field | Description | Example |
|-------|-------------|---------|
| Date | Publication date in YYYY.MMDD format | 2025.0102 |
| Project/Paper | Project name and link to paper | [Process Reinforcement through Implicit Rewards](https://arxiv.org/abs/2502.01456) |
| GitHub | Link to code repository | [PRIME-RL/PRIME](https://github.com/PRIME-RL/PRIME) |
| Backbone Model | Base model architecture | Qwen2.5-Math-7B-Base |
| RL Algorithm | Reinforcement learning algorithm used | PPO/REINFORCE++/RLOO/GRPO + Online PRM |
| Training Dataset | Dataset information with size | [PRIME-RL/Eurus-2-RL-Data](https://huggingface.co/datasets/PRIME-RL/Eurus-2-RL-Data), 150K |
| Rollout Configuration | Sampling parameters | 256 prompts * 4 responses, Temperature = 0.6 |
| Reward Function | Reward mechanism details | Rule-based Rewards + Implicit Process Rewards |
| Policy Optimization | Optimization approach | PPO loss, without KL loss |
| Benchmark | Performance metrics | GPT-4o level on AIME 2024, MATH-500, etc. |
| Core Insights | Technical contribution (<30 words) | Implicit PRM efficiently addresses reward sparsity... |

Sources: [README.md:162-174](), [README.md:179-191](), [README.md:196-206]()

## Formatting Guidelines and Technical Details

When preparing your contribution, pay careful attention to the following technical formatting details:

```mermaid
flowchart TD
    subgraph "Project Entry ID Format"
        A["Project ID Components"]
        A --> B["Year: YYYY"]
        A --> C["Month & Day: MMDD"]
        A --> D["HTML Anchor: &lt;div id='project_latest'&gt;"]
    end
    
    subgraph "Project Entry Content"
        E["Content Requirements"]
        E --> F["1. Links to papers/repos"]
        E --> G["2. Technical parameters"]
        E --> H["3. HF model/dataset links"]
        E --> I["4. Concise insights"]
        E --> J["5. Benchmark metrics"]
    end
```

### HTML Anchors for Latest Projects

For the most recent projects in each category, include specific HTML anchors:
- Large Language Models: `<div id="llm_latest">2025.0x0x</div>`
- Multimodal Models: `<div id="vlm_latest">2025.0x0x</div>`
- Agentic Applications: `<div id="agent_latest">2025.0x0x</div>`

These anchors enable quick navigation to the latest entries via links at the beginning of the document.

Sources: [README.md:118](), [README.md:142](), [README.md:154]()

## Examples of Well-Formatted Entries

Below are examples of correctly formatted entries from each category that you can reference when preparing your contribution:

### Large Language Model Example (DeepSeek-R1)

```
| Project or Paper      | [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/pdf/2501.12948) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [deepseek-ai/DeepSeek-R1](https://github.com/deepseek-ai/DeepSeek-R1) |
| Backbone Model        | DeepSeek-V3-Base                                             |
| RL Algorithm          | GRPO                                                         |
| Training Dataset      | Unclear                                                      |
| Rollout Configuration | 4~64 samples for each prompt, temperature = 0.6              |
| Reward Function       | Rule-based Rewards                                           |
| Policy Optimization   | vanilla GRPO Loss                                            |
| Benchmark             | OpenAI-o1 level on AIME 2024, Codeforces, GPQA Diamond, MATH-500, MMLU, SWE-bench Verified. |
| Core Insights         | RL can boost LLMs' reasoning. DeepSeek - R1 series models prove effective, and distilling reasoning to small models works, while highlighting challenges in other methods. |
| Additional Notes      |                                                              |
```

### Multimodal Model Example (Open-R1-MultiModal)

```
| Project or Paper      | [EvolvingLMMs-Lab/open-r1-multimodal](https://github.com/EvolvingLMMs-Lab/open-r1-multimodal) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [EvolvingLMMs-Lab/open-r1-multimodal](https://github.com/EvolvingLMMs-Lab/open-r1-multimodal) |
| Backbone Model        | Qwen2-VL 2B/7B                                               |
| RL Algorithm          | GRPO                                                         |
| Training Dataset      | [multimodal-open-r1-8k-verified](https://huggingface.co/datasets/lmms-lab/multimodal-open-r1-8k-verified), 7.69K; |
| Rollout Configuration | 1 (prompts + images) * 8 responses; Temperature=0.9;         |
| Reward Function       | Rule-based Rewards (Choice, Format)                          |
| Policy Optimization   | PPO Loss                                                     |
| Benchmark             | MMMU:  <br />2B: +4.02% vs w./ reasoning, -4.48% vs base; <br />7B: 7.5% vs w./ reasoning, -1.2% vs base;  <br />Mathvista-mini:  <br />2B: +0.8% vs w./ reasoning, -2.2% vs base; <br />7B: -0.3% vs w./ reasoning, +3.5% vs base; |
| Core Insights         |                                                              |
| Additional Notes      |                                                              |
```

### Agentic Application Example (R1-Searcher)

```
| Project or Paper      | [R1-Searcher: Incentivizing the Search Capability in LLMs via Reinforcement Learning](https://arxiv.org/pdf/2503.05592) |
| --------------------- | ------------------------------------------------------------ |
| GitHub                | [RUCAIBox/R1-Searcher](https://github.com/RUCAIBox/R1-Searcher) |
| Backbone Model        |  Qwen-2.5-7B-Base</br>Llama-3.1-8B-Instruct                                             |
| RL Algorithm          | REINFORCE++                                                         |
| Training Dataset      | [RAG-RL-Hotpotqa-with-2wiki](https://huggingface.co/datasets/XXsongLALA/RAG-RL-Hotpotqa-with-2wiki) & [HotpotQA](https://huggingface.co/datasets/BeIR/hotpotqa), 350 for Stage-1 Training, 8k for Stage-2 Training      |
| Rollout Configuration | 64 prompts * 16 responses; Temperature = 1.0;         |
| Reward Function       | Rule-based Rewards (Format Reward for Stage-1 Training and Format Reward and Anser Reward for Stage-2 Training);         |
| Policy Optimization   | REINFORCE++ without KL Penalty                            |
| Benchmark             | HotpotQA, 2WikiMultiHopQA, Musique,  Bamboogle |
| Core Insights         | The proposed R1-Searcher framework integrates RAG with RL, enabling the model to invoke an external search engine during the reasoning process. The framework demonstrates the ability to generalize from in-domain training datasets to out-of-domain test datasets, and can seamlessly switch to online search to obtain up-to-date information.   
```

Sources: [README.md:179-191](), [README.md:558-570](), [README.md:785-797]()

## Technical Component Documentation

When documenting technical components of an RL reasoning project, ensure you precisely capture the key technical elements that differentiate the approach:

| Component | Required Details | Example |
|-----------|-----------------|---------|
| RL Algorithm | Algorithm name and variants used | GRPO, PPO, REINFORCE++, RLOO |
| Backbone Model | Specific model name, size, and type | Qwen2.5-Math-7B-Base |
| Training Dataset | Dataset name, source, and size | [MATH](https://huggingface.co/datasets/EleutherAI/hendrycks_math), 8k |
| Rollout Configuration | Batch size, response count, temperature | 128 prompts * 8 responses; Temperature = 0.6 |
| Reward Function | Reward mechanism and components | Rule-based + Length Penalty + Repetition Penalty |
| Policy Optimization | Optimization method and parameters | PPO loss with 0.01 KL coefficient |

Sources: [README.md:161-174](), [README.md:229-243]()

## Submitting Your Contribution

Once you've prepared your entry following these guidelines, submit a Pull Request to the main repository. Ensure that:

1. Your entry is placed in the correct category section
2. The format strictly follows the template
3. All links are functional and correctly formatted
4. Technical details are accurate and precise
5. The core insights are concise and technically informative

Sources: [README.md:857-858]()

## Conclusion

Thank you for contributing to the Awesome RL Reasoning Recipes repository. By following these guidelines, you help maintain the quality and usefulness of this technical resource for researchers and practitioners in the field of reinforcement learning for reasoning.

Sources: [README.md:857-858]()