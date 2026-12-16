<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/Prompt4ReasoningPapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Prompt4ReasoningPapers repository is a curated collection of research papers focused on reasoning with language model prompting. This repository aims to provide a comprehensive resource for researchers and practitioners interested in how large language models (LLMs) can be prompted to perform various reasoning tasks. It organizes papers into a well-defined taxonomy, facilitates access to cutting-edge research, and offers systematic resources to help both newcomers and experienced researchers navigate this rapidly evolving field.

For specific guidelines on contributing to this repository, see [How to Contribute](#1.2).

Sources: [README.md:20-47](). [README.md:51-55]()

## Repository Purpose and Scope

This repository focuses specifically on reasoning abilities that emerge through prompting techniques with language models. The scope includes:

1. **Research Papers**: A comprehensive collection of papers organized by reasoning approach
2. **Methodologies**: Various prompting strategies and techniques for enhancing reasoning
3. **Analysis**: Studies examining reasoning capabilities, limitations, and emergent abilities
4. **Resources**: Benchmarks, tasks, and tools for evaluating and implementing reasoning approaches

The repository serves as both a reference for established techniques and a platform for tracking new developments in the field of reasoning with language model prompting.

Sources: [README.md:51-55](). [README.md:57-793]()

## Research Taxonomy

The repository organizes papers according to a hierarchical taxonomy of reasoning approaches. This taxonomy divides the field into distinct categories that represent the major research directions.

**Taxonomy Overview Diagram**

```mermaid
graph TD
    Root["Reasoning with Language Model Prompting"] --> Overview["Overview Papers"]
    Root --> Methods["Methods"]
    Root --> Analysis["Analysis Papers"]
    Root --> Resources["Resources"]
    
    Methods --> Strategy["Strategy Enhanced Reasoning"]
    Methods --> Knowledge["Knowledge Enhanced Reasoning"]
    Methods --> Others["Other Methods"]
    
    Strategy --> PE["Prompt Engineering"]
    Strategy --> PO["Process Optimization"]
    Strategy --> EE["External Engine"]
    
    PE --> SS["Single-Stage"]
    PE --> MS["Multi-Stage"]
    
    PO --> SelfOpt["Self-Optimization"]
    PO --> EnsembleOpt["Ensemble-Optimization"]
    PO --> IterativeOpt["Iterative-Optimization"]
    
    EE --> PS["Physical Simulator"]
    EE --> CI["Code Interpreter"]
    EE --> TL["Tool Learning"]
    
    Knowledge --> IK["Implicit Knowledge"]
    Knowledge --> EK["Explicit Knowledge"]
    
    Resources --> Benchmarks["Benchmarks and Tasks"]
    Resources --> Tools["Tools"]
```

Sources: [README.md:21-47](). [README.md:118-449]()

### Strategy Enhanced vs. Knowledge Enhanced Reasoning

The repository distinguishes between two main approaches to reasoning:

1. **Strategy Enhanced Reasoning**: Focuses on the process or methodology of reasoning, including prompt design, reasoning step optimization, and external tools integration.

2. **Knowledge Enhanced Reasoning**: Centers on enhancing reasoning through knowledge, either by leveraging implicit knowledge embedded in models or by incorporating external knowledge sources.

**Reasoning Approaches Relationship Diagram**

```mermaid
flowchart LR
    subgraph "Primary Reasoning Approaches"
        SR["Strategy Enhanced Reasoning"]
        KR["Knowledge Enhanced Reasoning"]
    end
    
    subgraph "Strategy Enhancements"
        PE["Prompt Engineering"]
        PO["Process Optimization"]
        EE["External Engine"]
    end
    
    subgraph "Knowledge Integration"
        IK["Implicit Knowledge"]
        EK["Explicit Knowledge"]
    end
    
    SR --> PE
    SR --> PO
    SR --> EE
    
    KR --> IK
    KR --> EK
    
    PE -->|"Examples"| COT["Chain of Thought"]
    PE --> |"Examples"| L2M["Least-to-Most"]
    PE --> |"Examples"| ZS["Zero-Shot Reasoning"]
    
    PO --> |"Examples"| SC["Self-Consistency"]
    PO --> |"Examples"| TOT["Tree of Thoughts"]
    PO --> |"Examples"| STAR["STaR Bootstrapping"]
    
    EE --> |"Examples"| PAL["Program-aided LMs"]
    EE --> |"Examples"| TF["Toolformer"]
    EE --> |"Examples"| ME["Mind's Eye Simulation"]
    
    IK --> |"Examples"| GKP["Generated Knowledge Prompting"]
    IK --> |"Examples"| PINTO["Prompt-Generated Rationales"]
    
    EK --> |"Examples"| MP["MemPrompt"]
    EK --> |"Examples"| LS["LogicSolver"]
    EK --> |"Examples"| IR["Interleaving Retrieval with CoT"]
```

Sources: [README.md:118-456]()

## Key Research Areas

### Strategy Enhanced Reasoning

This category encompasses methods that focus on the process of reasoning rather than factual knowledge. It's further divided into three sub-categories:

1. **Prompt Engineering**: Techniques for designing effective prompts
   - **Single-Stage**: Methods like Chain of Thought (CoT) and Zero-Shot Reasoning
   - **Multi-Stage**: Approaches such as Least-to-Most and Decomposed Prompting

2. **Process Optimization**: Methods to improve reasoning through refinement processes
   - **Self-Optimization**: Using discriminator guidance or verification
   - **Ensemble-Optimization**: Generating multiple reasoning paths (e.g., Self-Consistency)
   - **Iterative-Optimization**: Improving reasoning through repeated refinement

3. **External Engine**: Integration of external tools to enhance reasoning
   - **Physical Simulator**: Simulating physical processes to support reasoning
   - **Code Interpreter**: Using programming to solve reasoning tasks
   - **Tool Learning**: Teaching models to use external tools

Sources: [README.md:119-448]()

### Knowledge Enhanced Reasoning

This category includes methods that leverage knowledge to improve reasoning:

1. **Implicit Knowledge**: Techniques that better utilize knowledge embedded within LLMs
   - Generated knowledge prompting
   - Prompt-generated rationales
   - Knowledge introspection

2. **Explicit Knowledge**: Methods that incorporate external knowledge sources
   - Memory-assisted prompting
   - Interleaving retrieval with reasoning
   - Knowledge-based verification frameworks

Sources: [README.md:458-547]()

## Benchmarks and Evaluation

The repository categorizes reasoning benchmarks based on the type of reasoning they evaluate:

**Benchmark Ecosystem Diagram**

```mermaid
graph TB
    subgraph "Reasoning Evaluation Ecosystem"
        subgraph "Benchmarks by Reasoning Type"
            Arithmetic["Arithmetic Reasoning"]
            Commonsense["Commonsense Reasoning"]
            Symbolic["Symbolic Reasoning"]
            Logical["Logical Reasoning"]
            Multimodal["Multimodal Reasoning"]
            Others["Other Benchmarks"]
        end
        
        subgraph "Research Tools"
            TS["ThoughtSource"]
            LC["LangChain"]
            LT["LogiTorch"]
            LP["λprompt"]
            EI["EasyInstruct"]
            Others2["Other Tools"]
        end
    end
    
    Arithmetic --> |"Examples"| GSM8K["GSM8K"]
    Arithmetic --> |"Examples"| SVAMP["SVAMP"]
    Arithmetic --> |"Examples"| AQUA["AQuA-RAT"]
    
    Commonsense --> |"Examples"| CSQ["CommonsenseQA"]
    Commonsense --> |"Examples"| StrategyQA["StrategyQA"]
    Commonsense --> |"Examples"| ARC["ARC"]
    
    Symbolic --> |"Examples"| LLConcat["Last Letter Concatenation"]
    Symbolic --> |"Examples"| CoinFlip["Coin Flip"]
    
    Logical --> |"Examples"| PW["ProofWriter"]
    Logical --> |"Examples"| EB["EntailmentBank"]
    Logical --> |"Examples"| RT["RuleTaker"]
    
    Multimodal --> |"Examples"| SQA["ScienceQA"]
    
    Others --> |"Examples"| BB["BIG-bench"]
    Others --> |"Examples"| CoTHub["Chain-of-Thought Hub"]
    
    TS --> |"Purpose"| CoTData["Chain-of-Thought Data Collection"]
    LC --> |"Purpose"| AppBuilding["LLM Application Building"]
    LT --> |"Purpose"| LogicReasoning["Logical Reasoning on Natural Language"]
    LP --> |"Purpose"| PromptMachines["Building Prompt Machines"]
    EI --> |"Purpose"| InstructLLMs["Instructing LLMs in Research"]
```

Sources: [README.md:724-746]()

## Repository Structure

The repository is organized into the following main sections:

| Section | Description |
|---------|-------------|
| Overview Papers | Survey papers and reviews on reasoning with LLMs |
| Methods | Research papers organized by reasoning approach |
| Analysis | Papers examining properties and capabilities of reasoning in LLMs |
| Resources | Benchmarks, tasks, and tools for implementing and evaluating reasoning |

Within the Methods section, papers are further categorized by their reasoning approach (Strategy Enhanced, Knowledge Enhanced, or Others) and specific techniques.

Sources: [README.md:20-47](). [README.md:57-621]()

## Future Research Directions

Based on the papers collected in this repository, several promising research directions emerge:

1. **Integrative Approaches**: Combining strategy and knowledge enhancement techniques
2. **Multimodal Reasoning**: Extending reasoning capabilities to include visual and other modalities
3. **Reasoning Robustness**: Improving the reliability and consistency of reasoning
4. **Reasoning Interpretability**: Better understanding how language models perform reasoning
5. **Tool Integration**: Enhancing reasoning through more sophisticated tool use

The repository continues to be updated with new papers in these emerging areas.

Sources: [README.md:7-16](). [README.md:611-621]()

## Related Work

The repository complements other resources in the field:

- For specific implementation details and code examples of reasoning techniques, see [Tools for Reasoning Research](#6)
- For evaluation frameworks and benchmarks, see [Benchmarks and Evaluation](#5)
- For analytical studies examining reasoning capabilities, see [Analysis and Future Directions](#7)

Sources: [README.md:731-746]()

---

