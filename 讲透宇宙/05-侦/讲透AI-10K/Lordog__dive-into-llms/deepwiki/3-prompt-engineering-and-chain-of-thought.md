<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 3 Prompt Engineering and Chain-of-Thought · fetched 2026-11-19 -->

# Prompt Engineering and Chain-of-Thought

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter1/dive-tuning.ipynb](documents/chapter1/dive-tuning.ipynb)
- [documents/chapter2/README.md](documents/chapter2/README.md)
- [documents/chapter2/dive-prompting.ipynb](documents/chapter2/dive-prompting.ipynb)
- [documents/chapter3/dive_edit.ipynb](documents/chapter3/dive_edit.ipynb)

</details>



The purpose of this page is to provide a high-level overview of techniques used to optimize Large Language Model (LLM) outputs without modifying the underlying model weights. This includes basic prompting strategies like zero-shot and few-shot learning, as well as advanced reasoning frameworks such as Chain-of-Thought (CoT) and Program-of-Thought (PoT). These techniques are implemented primarily through API-based interactions with models like Qwen, OpenAI, and Zhipu AI [documents/chapter2/README.md:18-25]().

## Prompting Techniques

Prompt engineering involves crafting specific input strings to guide LLMs toward desired outputs. The tutorial covers two primary paradigms:
- **Zero-shot Prompting**: Providing a direct instruction without examples, such as "Translate English to French" [documents/chapter2/README.md:80-86]().
- **Few-shot Prompting**: Providing a few task examples (input-output pairs) within the prompt to establish a pattern for the model to follow [documents/chapter2/README.md:81-89]().

These methods are applied to common NLP tasks including machine translation, sentiment analysis, and aspect term extraction [documents/chapter2/dive-prompting.ipynb:114-122](). Users can interact with these models through GUI interfaces like the DashScope Playground or via programmatic API calls [documents/chapter2/README.md:31-54]().

For details, see [Prompting Techniques](#3.1).

### LLM API Interaction Flow
The following diagram illustrates the transition from natural language requirements to programmatic API execution using the `dashscope` library.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Generate a recipe using radish and potato'"]
        SystemPrompt["'You are a helpful assistant'"]
    end

    subgraph "Code Entity Space"
        API_Key["API-KEY Configuration"]
        dashscope_call["dashscope.Generation.call()"]
        resp_output["resp.output['text']"]
        
        API_Key --> dashscope_call
        UserIntent --> dashscope_call
        dashscope_call --> resp_output
    end
    
    style UserIntent stroke-dasharray: 5 5
    style SystemPrompt stroke-dasharray: 5 5
```
**Sources:** [documents/chapter2/README.md:42-54](), [documents/chapter2/dive-prompting.ipynb:67-80]()

## Chain-of-Thought Reasoning

Chain-of-Thought (CoT) reasoning encourages the model to generate intermediate steps before arriving at a final answer. This is particularly effective for complex arithmetic and symbolic reasoning tasks, such as those found in the GSM8K benchmark [documents/chapter2/README.md:93-97]().

The codebase explores two main reasoning variants:
- **Natural Language CoT**: Using phrases like "Let's think step by step" to trigger verbalized logic [documents/chapter2/README.md:101-102]().
- **Program-of-Thought (PoT)**: Directing the model to solve problems by writing and executing code, typically via a `solver()` function or Python script [documents/chapter2/dive-prompting.ipynb:136-139]().

For details, see [Chain-of-Thought Reasoning](#3.2).

### Reasoning Logic Mapping
This diagram bridges the conceptual "thought process" with the structured code prompts used to elicit reasoning in the `dive-prompting.ipynb` notebook.

```mermaid
graph LR
    subgraph "Natural Language Reasoning (CoT)"
        LogicStep["Intermediate Logic Steps"]
        FinalAns["Final Numerical Answer"]
    end

    subgraph "Code-Based Reasoning (PoT)"
        SolverDef["def solver():"]
        VarInit["Variable Definition (e.g., total_eggs = 16)"]
        LogicOps["Arithmetic Operations (ans = sold_eggs * 2)"]
        ReturnStmt["return ans"]
        
        SolverDef --> VarInit
        VarInit --> LogicOps
        LogicOps --> ReturnStmt
    end

    LogicStep -.-> LogicOps
    FinalAns -.-> ReturnStmt
```
**Sources:** [documents/chapter2/README.md:101-104](), [documents/chapter2/dive-prompting.ipynb:136-141]()

## Summary of Techniques

| Technique | Implementation Method | Primary Use Case |
| :--- | :--- | :--- |
| **Zero-shot** | Direct Instruction | Simple classification, translation |
| **Few-shot** | In-context Examples | Complex formatting, niche tasks |
| **CoT** | "Think step by step" | Math word problems, logic puzzles |
| **PoT** | Python `solver()` generation | Precise calculation, algorithmic tasks |

**Sources:** [documents/chapter2/README.md:79-104](), [documents/chapter2/dive-prompting.ipynb:110-141]()

---

