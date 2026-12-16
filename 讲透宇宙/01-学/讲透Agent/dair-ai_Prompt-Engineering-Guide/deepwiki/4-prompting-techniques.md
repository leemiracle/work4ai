<!-- source: DeepWiki mcp.deepwiki.com · repo dair-ai/Prompt-Engineering-Guide · page 4 Prompting Techniques · fetched 2026-11-13 -->

# Prompting Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [components/CourseCard.tsx](components/CourseCard.tsx)
- [guides/README.md](guides/README.md)
- [guides/prompts-advanced-usage.md](guides/prompts-advanced-usage.md)
- [guides/prompts-adversarial.md](guides/prompts-adversarial.md)
- [guides/prompts-applications.md](guides/prompts-applications.md)
- [guides/prompts-basic-usage.md](guides/prompts-basic-usage.md)
- [guides/prompts-intro.md](guides/prompts-intro.md)
- [guides/prompts-reliability.md](guides/prompts-reliability.md)
- [img/active-prompt.png](img/active-prompt.png)
- [img/ape-zero-shot-cot.png](img/ape-zero-shot-cot.png)
- [img/dsp.jpeg](img/dsp.jpeg)
- [notebooks/pe-chatgpt-adversarial.ipynb](notebooks/pe-chatgpt-adversarial.ipynb)
- [notebooks/pe-pal.ipynb](notebooks/pe-pal.ipynb)
- [pages/index.en.mdx](pages/index.en.mdx)
- [pages/introduction/basics.en.mdx](pages/introduction/basics.en.mdx)
- [pages/introduction/elements.en.mdx](pages/introduction/elements.en.mdx)
- [pages/introduction/settings.en.mdx](pages/introduction/settings.en.mdx)
- [pages/introduction/tips.en.mdx](pages/introduction/tips.en.mdx)
- [pages/techniques/activeprompt.en.mdx](pages/techniques/activeprompt.en.mdx)
- [pages/techniques/ape.en.mdx](pages/techniques/ape.en.mdx)
- [pages/techniques/art.en.mdx](pages/techniques/art.en.mdx)
- [pages/techniques/consistency.en.mdx](pages/techniques/consistency.en.mdx)
- [pages/techniques/cot.en.mdx](pages/techniques/cot.en.mdx)
- [pages/techniques/dsp.en.mdx](pages/techniques/dsp.en.mdx)
- [pages/techniques/fewshot.en.mdx](pages/techniques/fewshot.en.mdx)
- [pages/techniques/prompt_chaining.en.mdx](pages/techniques/prompt_chaining.en.mdx)
- [pages/techniques/rag.en.mdx](pages/techniques/rag.en.mdx)
- [pages/techniques/react.en.mdx](pages/techniques/react.en.mdx)
- [pages/techniques/tot.en.mdx](pages/techniques/tot.en.mdx)
- [pages/techniques/zeroshot.en.mdx](pages/techniques/zeroshot.en.mdx)

</details>



This document catalogs and explains the taxonomy of prompting techniques documented in the Prompt Engineering Guide. It covers foundational approaches (zero-shot, few-shot), advanced reasoning methods (chain-of-thought, tree of thoughts), knowledge-augmented techniques (RAG, ReAct), and optimization frameworks (APE, Active-Prompt). Each technique is documented with examples, use cases, and implementation patterns.

For information about basic prompt structure and elements, see [Prompt Engineering Basics](#3). For practical applications of these techniques, see [Applications and Use Cases](#5).

## Technique Taxonomy and Organization

The prompting techniques in this repository are organized into a hierarchical taxonomy based on their primary function and complexity. The documentation follows a progression from simple to complex, enabling learners to build understanding incrementally.

```mermaid
graph TB
    Root["Prompting Techniques<br/>pages/techniques/"]
    
    subgraph Basic["Foundational Techniques"]
        ZeroShot["Zero-Shot<br/>zeroshot.en.mdx"]
        FewShot["Few-Shot<br/>fewshot.en.mdx"]
    end
    
    subgraph Reasoning["Reasoning Enhancement"]
        CoT["Chain-of-Thought<br/>cot.en.mdx"]
        ZeroCoT["Zero-Shot CoT<br/>(within cot.en.mdx)"]
        AutoCoT["Auto-CoT<br/>(within cot.en.mdx)"]
        SelfCon["Self-Consistency<br/>consistency.en.mdx"]
    end
    
    subgraph MultiPath["Multi-Path Exploration"]
        ToT["Tree of Thoughts<br/>tot.en.mdx"]
        GoT["Graph of Thoughts<br/>(referenced in guides)"]
    end
    
    subgraph Knowledge["Knowledge Augmentation"]
        RAG["RAG<br/>rag.en.mdx"]
        ReAct["ReAct<br/>react.en.mdx"]
        ART["ART<br/>art.en.mdx"]
        GenKnow["Generated Knowledge<br/>(in guides)"]
    end
    
    subgraph Optimization["Optimization Methods"]
        APE["Automatic Prompt Engineer<br/>ape.en.mdx"]
        ActivePrompt["Active-Prompt<br/>activeprompt.en.mdx"]
        DSP["Directional Stimulus<br/>dsp.en.mdx"]
    end
    
    subgraph Specialized["Specialized Techniques"]
        PAL["Program-Aided Language<br/>(in guides)"]
        PromptChain["Prompt Chaining<br/>prompt_chaining.en.mdx"]
        MultimodalCoT["Multimodal CoT<br/>(referenced)"]
    end
    
    Root --> Basic
    Root --> Reasoning
    Root --> MultiPath
    Root --> Knowledge
    Root --> Optimization
    Root --> Specialized
    
    FewShot --> CoT
    ZeroShot --> ZeroCoT
    CoT --> AutoCoT
    CoT --> SelfCon
    CoT --> ToT
    ToT --> GoT
    CoT --> GenKnow
    GenKnow --> RAG
    CoT --> ReAct
    ReAct --> ART
    CoT --> APE
    CoT --> ActivePrompt
    CoT --> DSP
    CoT --> PAL
    FewShot --> PromptChain
```

**Sources:** [README.md:52-68](), [guides/prompts-advanced-usage.md:6-15](), [pages/techniques/tot.en.mdx:1-76](), [pages/techniques/cot.en.mdx:1-143]()

## Content Organization Structure

The techniques documentation is organized across multiple file locations with different levels of detail and maturity:

| Location | Purpose | Language Support |
|----------|---------|------------------|
| `pages/techniques/*.en.mdx` | Primary technique documentation with interactive examples | 11 languages |
| `guides/prompts-advanced-usage.md` | Legacy comprehensive guide covering multiple techniques | English only |
| `guides/prompts-applications.md` | Application-focused examples (PAL, data generation) | English only |
| `notebooks/*.ipynb` | Executable code demonstrations | English only |

The MDX files in `pages/techniques/` represent the current authoritative documentation and are integrated with the Nextra-based web platform, while the markdown guides in `guides/` contain additional examples and historical context.

**Sources:** [README.md:43-114](), [guides/README.md:1-12]()

## Foundational Techniques

### Zero-Shot and Few-Shot Prompting

Zero-shot and few-shot prompting form the foundation of all prompting techniques. These approaches differ in whether demonstrations are provided to the model.

```mermaid
graph LR
    Input["User Input<br/>Task Specification"]
    
    subgraph ZeroShot["Zero-Shot Pattern"]
        ZInst["Instruction Only"]
        ZModel["LLM Inference"]
        ZOutput["Direct Output"]
        ZInst --> ZModel --> ZOutput
    end
    
    subgraph FewShot["Few-Shot Pattern"]
        FExamples["Examples + Instruction"]
        FModel["LLM with In-Context Learning"]
        FOutput["Contextual Output"]
        FExamples --> FModel --> FOutput
    end
    
    Input --> ZInst
    Input --> FExamples
```

**Zero-Shot Prompting** directly instructs the model without examples. Modern LLMs like GPT-3.5 Turbo and GPT-4 are trained to follow instructions and can perform many tasks zero-shot due to instruction tuning and RLHF alignment.

Example pattern from [pages/techniques/zeroshot.en.mdx:16-27]():
```
Classify the text into neutral, negative or positive.

Text: I think the vacation is okay.
Sentiment:
```

**Few-Shot Prompting** provides demonstrations to enable in-context learning. The demonstrations serve as conditioning for the model to understand the task format and expected output style.

Example pattern from [pages/techniques/fewshot.en.mdx:17-28]():
```
A "whatpu" is a small, furry animal native to Tanzania. An example of a sentence that uses the word whatpu is:
We were traveling in Africa and we saw these very cute whatpus.

To do a "farduddle" means to jump up and down really fast. An example of a sentence that uses the word farduddle is:
```

Key findings from [Min et al. (2022)](https://arxiv.org/abs/2202.12837) documented in [pages/techniques/fewshot.en.mdx:32-36]():
- Label space and input text distribution are important regardless of label correctness
- Format consistency matters more than correct labels
- Random labels from true distribution outperform uniform distribution

**Limitations:** Both techniques struggle with complex reasoning tasks requiring multiple intermediate steps, as demonstrated in [pages/techniques/fewshot.en.mdx:71-116](). This motivates the need for chain-of-thought approaches.

**Sources:** [pages/techniques/zeroshot.en.mdx:1-63](), [pages/techniques/fewshot.en.mdx:1-146](), [guides/prompts-advanced-usage.md:17-143](), [pages/introduction/basics.en.mdx:82-146]()

## Reasoning Enhancement Techniques

### Chain-of-Thought (CoT) Prompting

Chain-of-Thought prompting enables complex reasoning by eliciting intermediate reasoning steps. Introduced by [Wei et al. (2022)](https://arxiv.org/abs/2201.11903), CoT combines few-shot prompting with explicit reasoning chains.

```mermaid
graph TB
    Problem["Complex Problem"]
    
    subgraph StandardPrompt["Standard Few-Shot"]
        SEx["Examples with<br/>Direct Answers"]
        SModel["LLM"]
        SOutput["Direct Answer<br/>(Often Incorrect)"]
        SEx --> SModel --> SOutput
    end
    
    subgraph CoTPrompt["Chain-of-Thought"]
        CEx["Examples with<br/>Reasoning Steps"]
        CModel["LLM"]
        CReason["Generated<br/>Reasoning Chain"]
        CFinal["Final Answer<br/>(More Accurate)"]
        CEx --> CModel --> CReason --> CFinal
    end
    
    Problem --> SEx
    Problem --> CEx
```

CoT exemplar pattern from [pages/techniques/cot.en.mdx:18-39]():
```
The odd numbers in this group add up to an even number: 4, 8, 9, 15, 12, 2, 1.
A: Adding all the odd numbers (9, 15, 1) gives 25. The answer is False.

The odd numbers in this group add up to an even number: 17, 10, 19, 4, 8, 12, 24.
A: Adding all the odd numbers (17, 19) gives 36. The answer is True.
```

**Zero-Shot CoT:** Discovered by [Kojima et al. (2022)](https://arxiv.org/abs/2205.11916), adding "Let's think step by step" to prompts elicits reasoning without examples, as shown in [pages/techniques/cot.en.mdx:59-94]().

**Automatic CoT (Auto-CoT):** Proposed by [Zhang et al. (2022)](https://arxiv.org/abs/2210.03493) to eliminate manual demonstration crafting. The process involves:

1. **Question clustering** - partition dataset questions into clusters
2. **Demonstration sampling** - select representative questions and generate reasoning chains using Zero-Shot-CoT with heuristics (e.g., 60 tokens length, 5 reasoning steps)

Implementation documented in [pages/techniques/cot.en.mdx:96-113]().

**Sources:** [pages/techniques/cot.en.mdx:1-143](), [guides/prompts-advanced-usage.md:146-225]()

### Self-Consistency

Self-consistency, proposed by [Wang et al. (2022)](https://arxiv.org/abs/2203.11171), improves CoT by sampling multiple reasoning paths and selecting the most consistent answer via majority voting.

```mermaid
graph TB
    Query["Input Query"]
    
    subgraph Sampling["Multiple Reasoning Paths"]
        CoT1["CoT Sample 1<br/>Temperature > 0"]
        CoT2["CoT Sample 2<br/>Temperature > 0"]
        CoT3["CoT Sample 3<br/>Temperature > 0"]
        CoTN["CoT Sample N<br/>Temperature > 0"]
    end
    
    subgraph Aggregation["Consistency Check"]
        Answers["Extract Final Answers"]
        Vote["Majority Voting"]
        Final["Most Consistent Answer"]
        Answers --> Vote --> Final
    end
    
    Query --> CoT1
    Query --> CoT2
    Query --> CoT3
    Query --> CoTN
    
    CoT1 --> Answers
    CoT2 --> Answers
    CoT3 --> Answers
    CoTN --> Answers
```

Process documented in [pages/techniques/consistency.en.mdx:1-79]():
1. Sample multiple diverse reasoning paths using few-shot CoT
2. Execute each path to generate candidate answers
3. Marginalize out reasoning paths and aggregate answers
4. Select answer with highest consistency score

The technique replaces greedy decoding and significantly boosts performance on arithmetic and commonsense reasoning tasks.

**Sources:** [pages/techniques/consistency.en.mdx:1-108](), [guides/prompts-advanced-usage.md:228-305]()

## Multi-Path Exploration

### Tree of Thoughts (ToT)

Tree of Thoughts, proposed by [Yao et al. (2023)](https://arxiv.org/abs/2305.10601), generalizes CoT by maintaining a tree of intermediate thoughts with systematic exploration using search algorithms.

```mermaid
graph TB
    Input["Problem Input"]
    
    subgraph ThoughtGeneration["Thought Generation"]
        T1["Thought 1"]
        T2["Thought 2"]
        T3["Thought 3"]
        T4["Thought 4"]
    end
    
    subgraph Evaluation["Self-Evaluation"]
        E1["sure/maybe/impossible"]
        E2["sure/maybe/impossible"]
        E3["sure/maybe/impossible"]
        E4["sure/maybe/impossible"]
    end
    
    subgraph SearchStrategy["Search Algorithm"]
        BFS["Breadth-First Search"]
        DFS["Depth-First Search"]
        Beam["Beam Search"]
    end
    
    subgraph Selection["Best Path Selection"]
        Keep["Keep Best b Candidates"]
        Backtrack["Backtrack if Needed"]
        Final["Final Solution"]
        Keep --> Backtrack --> Final
    end
    
    Input --> T1
    Input --> T2
    Input --> T3
    Input --> T4
    
    T1 --> E1
    T2 --> E2
    T3 --> E3
    T4 --> E4
    
    E1 --> BFS
    E2 --> BFS
    E3 --> BFS
    E4 --> BFS
    
    BFS --> Keep
    DFS --> Keep
    Beam --> Keep
```

**Key Components:**

1. **Thought Decomposition** - Define number of candidates and steps per task (e.g., Game of 24 uses 3 steps, b=5 candidates)
2. **Thought Evaluation** - LM evaluates thoughts as "sure/maybe/impossible" based on likelihood of reaching solution
3. **Search Strategy** - BFS, DFS, or beam search for systematic exploration with lookahead and backtracking

Implementation example from [pages/techniques/tot.en.mdx:19-29]():
- For Game of 24: decompose into 3 steps with intermediate equations
- At each step: keep best 5 candidates
- Sample evaluations 3 times per thought for robustness

**Comparison with CoT:**
- CoT uses linear chain of thoughts
- ToT maintains tree structure enabling exploration and backtracking
- ToT requires more computation but achieves substantially better performance

Code available at: `github.com/princeton-nlp/tree-of-thought-llm` and `github.com/jieyilong/tree-of-thought-puzzle-solver`

**Alternative: Tree-of-Thought Prompting** by [Hulbert (2023)](https://github.com/dave1010/tree-of-thought-prompting) applies ToT concept as simple prompting technique without explicit tree structure, documented in [pages/techniques/tot.en.mdx:35-44]().

**Sources:** [pages/techniques/tot.en.mdx:1-76](), [guides/prompts-advanced-usage.md:1-420]()

## Knowledge Augmentation Techniques

### Retrieval Augmented Generation (RAG)

RAG combines information retrieval with text generation to address knowledge-intensive tasks and reduce hallucination. Introduced by [Meta AI researchers](https://ai.facebook.com/blog/retrieval-augmented-generation-streamlining-the-creation-of-intelligent-natural-language-processing-models/), RAG enables LLMs to access external knowledge without retraining.

```mermaid
graph LR
    Query["User Query"]
    
    subgraph Retrieval["Retrieval Component"]
        Encoder["Dense Vector Encoder"]
        Index["Vector Index<br/>(e.g., Wikipedia)"]
        Search["Similarity Search"]
        Docs["Top-k Documents"]
        
        Encoder --> Index
        Index --> Search
        Search --> Docs
    end
    
    subgraph Generation["Generation Component"]
        Context["Query + Retrieved Context"]
        LLM["Text Generator Model<br/>(e.g., seq2seq)"]
        Output["Final Output"]
        
        Context --> LLM --> Output
    end
    
    Query --> Encoder
    Query --> Context
    Docs --> Context
```

**Architecture Components** documented in [pages/techniques/rag.en.mdx:14-20]():

1. **Non-parametric Memory** - Dense vector index (e.g., Wikipedia) accessed via neural retriever
2. **Parametric Memory** - Pre-trained seq2seq model serving as generator
3. **Retrieval-Generation Flow**:
   - Input query triggers retrieval of relevant documents
   - Documents concatenated as context with original prompt
   - Generator produces output conditioned on retrieved context

**Advantages:**
- Adaptive to evolving facts without retraining
- Improves factual consistency and reduces hallucination
- Enables access to latest information
- Better performance on Natural Questions, WebQuestions, FEVER fact verification

**Implementation Example:** Notebook demonstrating RAG for generating ML paper titles available at `notebooks/pe-rag.ipynb` (referenced in [pages/techniques/rag.en.mdx:31-39]()).

**Recent Evolution:** RAG systems now commonly integrate with modern LLMs like ChatGPT to enhance capabilities and factual consistency, as noted in [pages/techniques/rag.en.mdx:27]().

**Sources:** [pages/techniques/rag.en.mdx:1-75](), [guides/prompts-advanced-usage.md:307-393]()

### ReAct Framework

ReAct (Reasoning + Acting), introduced by [Yao et al. (2022)](https://arxiv.org/abs/2210.03629), interleaves reasoning traces with task-specific actions to enable LLMs to interact with external tools and environments.

```mermaid
graph TB
    Question["Input Question"]
    
    subgraph ReActLoop["ReAct Thought-Action-Observation Loop"]
        Thought1["Thought 1:<br/>Reasoning about next step"]
        Action1["Action 1:<br/>Search or API call"]
        Obs1["Observation 1:<br/>Retrieved information"]
        
        Thought2["Thought 2:<br/>Process observation"]
        Action2["Action 2:<br/>Lookup or compute"]
        Obs2["Observation 2:<br/>Additional context"]
        
        ThoughtN["Thought N:<br/>Synthesize solution"]
        ActionN["Action N:<br/>Finish with answer"]
        
        Thought1 --> Action1 --> Obs1
        Obs1 --> Thought2 --> Action2 --> Obs2
        Obs2 --> ThoughtN --> ActionN
    end
    
    subgraph ExternalTools["External Tools"]
        Search["Search Engine<br/>(e.g., Wikipedia)"]
        Calculator["Python Interpreter"]
        APIs["External APIs"]
    end
    
    Question --> Thought1
    Action1 -.interact.-> Search
    Action2 -.interact.-> Calculator
    ActionN --> Answer["Final Answer"]
```

**Trajectory Format** from [pages/techniques/react.en.mdx:44-70]():
```
Question: What is the elevation range for the area that the eastern sector of the Colorado orogeny extends into?
Thought 1: I need to search Colorado orogeny, find the area that the eastern sector extends into, then find the elevation range.
Action 1: Search[Colorado orogeny]
Observation 1: The Colorado orogeny was an episode of mountain building in Colorado and surrounding areas.
Thought 2: It does not mention the eastern sector. So I need to look up eastern sector.
Action 2: Lookup[eastern sector]
Observation 2: The eastern sector extends into the High Plains...
```

**Key Advantages over CoT:**
- Access to external information reduces hallucination
- Dynamic reasoning can adjust plans based on observations
- Tool integration enables computation and verification
- Better performance on knowledge-intensive tasks (HotpotQA, Fever)

**Performance Comparison** documented in [pages/techniques/react.en.mdx:84-99]():
- ReAct outperforms Act-only (no reasoning) on HotpotQA and Fever
- Combining ReAct with CoT+Self-Consistency yields best results
- ReAct depends heavily on retrieval quality

**LangChain Integration** - Full implementation example using OpenAI and LangChain available in [pages/techniques/react.en.mdx:114-188](). Key components:
```python
from langchain.llms import OpenAI
from langchain.agents import load_tools, initialize_agent

llm = OpenAI(model_name="text-davinci-003", temperature=0)
tools = load_tools(["google-serper", "llm-math"], llm=llm)
agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)
```

**Sources:** [pages/techniques/react.en.mdx:1-218](), [guides/prompts-advanced-usage.md:1-420]()

### Automatic Reasoning and Tool-use (ART)

ART, proposed by [Paranjape et al. (2023)](https://arxiv.org/abs/2303.09014), uses a frozen LLM to automatically generate intermediate reasoning steps as programs with automatic tool selection.

```mermaid
graph TB
    NewTask["New Task Input"]
    
    subgraph TaskLibrary["Task Library"]
        MultiStepDemos["Multi-step Reasoning<br/>Demonstrations"]
        ToolUseDemos["Tool Use Examples"]
    end
    
    subgraph AutomaticSelection["Automatic Demo Selection"]
        Select["Select Relevant Demos<br/>for New Task"]
        Program["Generate Program<br/>with Tool Calls"]
    end
    
    subgraph Execution["Program Execution"]
        Generate["Generate Code"]
        Pause["Pause at Tool Call"]
        Tool["Execute External Tool"]
        Integrate["Integrate Tool Output"]
        Resume["Resume Generation"]
        Generate --> Pause --> Tool --> Integrate --> Resume
    end
    
    subgraph HumanFeedback["Human-in-the-Loop"]
        Fix["Fix Reasoning Steps"]
        AddTools["Add New Tools"]
        UpdateLib["Update Libraries"]
        Fix --> UpdateLib
        AddTools --> UpdateLib
    end
    
    NewTask --> Select
    TaskLibrary --> Select
    Select --> Program
    Program --> Generate
    Resume --> Output["Final Output"]
    
    UpdateLib --> TaskLibrary
```

**Core Mechanisms:**
1. **Automatic Demo Selection** - Retrieves relevant multi-step reasoning and tool use demonstrations from library
2. **Program Generation** - LLM generates reasoning as executable program
3. **Tool Integration** - Pauses generation at tool calls, executes tools, integrates outputs
4. **Extensibility** - Humans can fix mistakes or add tools by updating libraries

**Performance:** ART substantially improves over few-shot prompting and Auto-CoT on BigBench and MMLU benchmarks, exceeding hand-crafted CoT when human feedback is incorporated (results shown in [pages/techniques/art.en.mdx:23-26]()).

**Sources:** [pages/techniques/art.en.mdx:1-56](), [guides/prompts-advanced-usage.md:1-420]()

## Optimization Methods

### Automatic Prompt Engineer (APE)

APE, introduced by [Zhou et al. (2022)](https://arxiv.org/abs/2211.01910), frames instruction generation as black-box optimization using LLMs to automatically generate and select optimal prompts.

```mermaid
graph TB
    Task["Task with Output<br/>Demonstrations"]
    
    subgraph Generation["Instruction Generation"]
        InferenceModel["Large Language Model<br/>(Inference Model)"]
        Candidates["Generate Instruction<br/>Candidates"]
        InferenceModel --> Candidates
    end
    
    subgraph Execution["Instruction Execution"]
        TargetModel["Target Model"]
        Execute["Execute Each Candidate<br/>on Task"]
        TargetModel --> Execute
    end
    
    subgraph Selection["Instruction Selection"]
        Scores["Compute Evaluation<br/>Scores"]
        Best["Select Best<br/>Instruction"]
        Scores --> Best
    end
    
    Task --> InferenceModel
    Candidates --> Execute
    Execute --> Scores
    Best --> OptimalPrompt["Optimal Prompt"]
```

**Discovery:** APE found better zero-shot CoT prompt than human-engineered "Let's think step by step". The discovered prompt "Let's work this out in a step by step way to be sure we have the right answer" improves performance on MultiArith and GSM8K benchmarks, as documented in [pages/techniques/ape.en.mdx:16-21]().

**Related Optimization Approaches** listed in [pages/techniques/ape.en.mdx:23-30]():
- **Prompt-OIRL** - Uses offline inverse reinforcement learning for query-dependent prompts
- **OPRO** - Uses LLMs to optimize prompts; "Take a deep breath" improves math performance
- **AutoPrompt** - Gradient-guided search for diverse tasks
- **Prefix Tuning** - Trainable continuous prefix for NLG tasks
- **Prompt Tuning** - Soft prompts learned through backpropagation

**Sources:** [pages/techniques/ape.en.mdx:1-59](), [guides/prompts-advanced-usage.md:396-415]()

### Active-Prompt

Active-Prompt, proposed by [Diao et al. (2023)](https://arxiv.org/abs/2302.12246.pdf), adapts LLMs to task-specific examples by automatically selecting the most uncertain questions for human annotation.

```mermaid
graph TB
    TrainingSet["Training Question Set"]
    
    subgraph UncertaintyEstimation["Uncertainty Estimation"]
        Query["Query LLM with/without<br/>Few CoT Examples"]
        Generate["Generate k Answers<br/>per Question"]
        Metric["Calculate Uncertainty<br/>(Disagreement)"]
        Query --> Generate --> Metric
    end
    
    subgraph Selection["Annotation Selection"]
        Rank["Rank Questions by<br/>Uncertainty"]
        TopN["Select Most Uncertain"]
        Rank --> TopN
    end
    
    subgraph Annotation["Human Annotation"]
        Human["Human Annotates<br/>with CoT Reasoning"]
        NewExemplars["New Annotated<br/>Exemplars"]
        Human --> NewExemplars
    end
    
    subgraph Inference["Final Inference"]
        UseExemplars["Use New Exemplars<br/>in Prompt"]
        Answer["Generate Answer<br/>for Each Question"]
        UseExemplars --> Answer
    end
    
    TrainingSet --> Query
    Metric --> Rank
    TopN --> Human
    NewExemplars --> UseExemplars
```

**Process:**
1. Generate k possible answers for each training question
2. Calculate uncertainty metric based on disagreement among answers
3. Select most uncertain questions for human annotation
4. Use human-annotated CoT exemplars for inference

This reduces manual effort compared to hand-crafting demonstrations while improving performance by focusing annotation on difficult cases.

**Sources:** [pages/techniques/activeprompt.en.mdx:1-43]()

### Directional Stimulus Prompting (DSP)

DSP, proposed by [Li et al. (2023)](https://arxiv.org/abs/2302.11520), uses a trainable policy LM to generate hints/stimuli that guide a frozen black-box LLM toward desired outputs.

```mermaid
graph LR
    Task["Summarization Task"]
    
    subgraph PolicyLM["Small Tuneable Policy LM"]
        Train["Trained via RL"]
        Generate["Generate Stimulus/Hint"]
        Train --> Generate
    end
    
    subgraph BlackBoxLLM["Frozen Black-Box LLM"]
        Receive["Receive Task + Stimulus"]
        Process["Generate Summary"]
        Receive --> Process
    end
    
    Task --> Generate
    Generate --> Receive
    Process --> Output["Guided Output"]
```

**Key Innovation:** Rather than optimizing prompts directly, DSP trains a small policy model to generate directional stimuli that steer the larger frozen LLM. This approach combines the benefits of model optimization with the flexibility of prompting.

**Sources:** [pages/techniques/dsp.en.mdx:1-47]()

## Specialized Techniques

### Program-Aided Language Models (PAL)

PAL, introduced by [Gao et al. (2022)](https://arxiv.org/abs/2211.10435), offloads reasoning steps to a programmatic runtime (e.g., Python interpreter) instead of using free-form text.

```mermaid
graph TB
    Question["Natural Language<br/>Question"]
    
    subgraph LLMGeneration["LLM Code Generation"]
        Parse["Parse Question"]
        Generate["Generate Python Code<br/>with Comments"]
        Code["Python Program"]
        Parse --> Generate --> Code
    end
    
    subgraph Execution["Python Runtime"]
        Interpreter["Python Interpreter"]
        Compute["Execute Computation"]
        Result["Numeric Result"]
        Interpreter --> Compute --> Result
    end
    
    Question --> Parse
    Code --> Interpreter
    Result --> Answer["Final Answer"]
```

**Example Pattern** from [guides/prompts-applications.md:152-194]():
```python
# Question about dates
question = "Today is 27 February 2023. I was born exactly 25 years ago. What is the date I was born in MM/DD/YYYY?"

# LLM generates Python code with reasoning
"""
# If today is 27 February 2023 and I was born exactly 25 years ago
today = datetime(2023, 2, 27)
# 25 years ago
birth_date = today - relativedelta(years=25)
# The answer formatted with %m/%d/%Y is
birth_date.strftime('%m/%d/%Y')
"""

# Python executes: 02/27/1998
```

**Advantages over CoT:**
- Offloads arithmetic/logical computation to interpreter (more reliable)
- Separates reasoning (comments) from computation (code)
- Particularly effective for mathematical and date understanding tasks

**Implementation:** Full date understanding example with LangChain available in [guides/prompts-applications.md:108-209](). Notebook at `notebooks/pe-pal.ipynb`.

**Sources:** [guides/prompts-applications.md:108-215](), [pages/techniques/pal.en.mdx:1-56]()

### Prompt Chaining

Prompt chaining breaks complex tasks into subtasks, where each subtask's output becomes input to the next prompt. This improves reliability, transparency, and controllability.

```mermaid
graph LR
    Task["Complex Task"]
    
    subgraph Chain["Prompt Chain"]
        P1["Prompt 1:<br/>Extract Quotes"]
        R1["Response 1:<br/>Relevant Quotes"]
        P2["Prompt 2:<br/>Generate Answer<br/>from Quotes"]
        R2["Response 2:<br/>Final Answer"]
        
        P1 --> R1 --> P2 --> R2
    end
    
    Task --> P1
    R2 --> FinalOutput["Final Output"]
```

**Document QA Example** from [pages/techniques/prompt_chaining.en.mdx:29-109]():

**Prompt 1 - Quote Extraction:**
```
You are a helpful assistant. Your task is to help answer a question given in a document. The first step is to extract quotes relevant to the question from the document, delimited by ####. Please output the list of quotes using <quotes></quotes>.

####
{{document}}
####
```

**Prompt 2 - Answer Generation:**
```
Given a set of relevant quotes (delimited by <quotes></quotes>) extracted from a document and the original document (delimited by ####), please compose an answer to the question. Ensure that the answer is accurate, has a friendly tone, and sounds helpful.

####
{{document}}
####

<quotes>
[extracted quotes from Prompt 1]
</quotes>
```

**Benefits:**
- Simpler individual prompts are easier to debug
- Intermediate outputs can be inspected and validated
- Failed stages can be re-run without starting over
- Better for complex multi-step transformations

**Use Cases:** Documented in [pages/techniques/prompt_chaining.en.mdx:15-21]():
- Complex reasoning requiring multiple transformations
- Tasks needing different types of processing
- Conversational assistants with multi-stage responses
- Applications requiring transparency and auditability

**Sources:** [pages/techniques/prompt_chaining.en.mdx:1-142](), [guides/prompts-advanced-usage.md:1-420]()

### Generated Knowledge Prompting

Generated Knowledge prompting uses the LLM to generate relevant knowledge before making predictions, improving performance on knowledge-intensive tasks.

```mermaid
graph TB
    Question["Question"]
    
    subgraph KnowledgeGen["Knowledge Generation"]
        GenPrompt["Prompt: Generate<br/>relevant knowledge"]
        K1["Knowledge 1"]
        K2["Knowledge 2"]
        KN["Knowledge N"]
        GenPrompt --> K1
        GenPrompt --> K2
        GenPrompt --> KN
    end
    
    subgraph Prediction["Prediction with Knowledge"]
        Combine1["Question + K1"]
        Combine2["Question + K2"]
        CombineN["Question + KN"]
        P1["Prediction 1"]
        P2["Prediction 2"]
        PN["Prediction N"]
        
        Combine1 --> P1
        Combine2 --> P2
        CombineN --> PN
    end
    
    subgraph Selection["Answer Selection"]
        Select["Select Best<br/>Prediction"]
        Final["Final Answer"]
        Select --> Final
    end
    
    Question --> GenPrompt
    K1 --> Combine1
    K2 --> Combine2
    KN --> CombineN
    
    P1 --> Select
    P2 --> Select
    PN --> Select
```

**Example from [guides/prompts-advanced-usage.md:329-360]():**

Step 1 - Generate knowledge:
```
Input: Part of golf is trying to get a higher point total than others.
Knowledge:
```

Generated: "The objective of golf is to play a set of holes in the least number of strokes... Each stroke is counted as one point..."

Step 2 - Use knowledge for prediction:
```
Question: Part of golf is trying to get a higher point total than others. Yes or No?

Knowledge: [generated knowledge]

Explain and Answer:
```

Result: More accurate response that correctly identifies the statement as false.

**Sources:** [guides/prompts-advanced-usage.md:307-393]()

## Implementation References and Code Examples

The following table maps techniques to their implementation locations:

| Technique | MDX Documentation | Legacy Guide | Notebook | Example Code |
|-----------|------------------|--------------|----------|--------------|
| Zero-Shot | [pages/techniques/zeroshot.en.mdx]() | [guides/prompts-advanced-usage.md:17-33]() | - | ✓ |
| Few-Shot | [pages/techniques/fewshot.en.mdx]() | [guides/prompts-advanced-usage.md:36-142]() | - | ✓ |
| CoT | [pages/techniques/cot.en.mdx]() | [guides/prompts-advanced-usage.md:146-190]() | - | ✓ |
| Zero-Shot CoT | [pages/techniques/cot.en.mdx:59-94]() | [guides/prompts-advanced-usage.md:193-225]() | - | ✓ |
| Self-Consistency | [pages/techniques/consistency.en.mdx]() | [guides/prompts-advanced-usage.md:228-305]() | - | ✓ |
| ToT | [pages/techniques/tot.en.mdx]() | - | - | External repos |
| RAG | [pages/techniques/rag.en.mdx]() | - | `notebooks/pe-rag.ipynb` | ✓ |
| ReAct | [pages/techniques/react.en.mdx]() | - | `notebooks/react.ipynb` | ✓ |
| ART | [pages/techniques/art.en.mdx]() | - | - | - |
| PAL | - | [guides/prompts-applications.md:108-209]() | `notebooks/pe-pal.ipynb` | ✓ |
| Prompt Chaining | [pages/techniques/prompt_chaining.en.mdx]() | - | - | ✓ |
| APE | [pages/techniques/ape.en.mdx]() | [guides/prompts-advanced-usage.md:396-415]() | - | - |
| Active-Prompt | [pages/techniques/activeprompt.en.mdx]() | - | - | - |
| DSP | [pages/techniques/dsp.en.mdx]() | - | - | - |
| Generated Knowledge | - | [guides/prompts-advanced-usage.md:307-393]() | - | ✓ |

**Interactive Examples:** The MDX files in `pages/techniques/` include embedded videos and interactive components via `CourseCard` and `CoursePromo` components defined in [components/CourseCard.tsx](), promoting related courses from `dair-ai.thinkific.com`.

**Code Demonstrations:** Jupyter notebooks in `notebooks/` directory provide executable examples:
- `pe-lecture.ipynb` - Comprehensive lecture covering multiple techniques
- `pe-chatgpt-intro.ipynb` - ChatGPT-specific examples
- `pe-function-calling.ipynb` - Function calling applications
- `pe-rag.ipynb` - RAG implementation
- `pe-pal.ipynb` - PAL date understanding
- `react.ipynb` - ReAct with LangChain

**Sources:** [README.md:119-123](), [guides/README.md:1-12](), [pages/techniques/]()

## Technique Selection Guidelines

```mermaid
graph TD
    Start["Task Analysis"]
    
    Start --> Simple{"Simple<br/>Instruction-Following?"}
    Simple -->|Yes| ZeroShot["Zero-Shot Prompting"]
    Simple -->|No| Complex{"Requires<br/>Examples?"}
    
    Complex -->|Yes| FewShot["Few-Shot Prompting"]
    Complex -->|No| Reasoning{"Complex<br/>Reasoning?"}
    
    Reasoning -->|Yes| CoT["Chain-of-Thought"]
    Reasoning -->|No| Knowledge{"Needs External<br/>Knowledge?"}
    
    CoT --> MultiPath{"Need<br/>Exploration?"}
    MultiPath -->|Yes| ToT["Tree of Thoughts"]
    MultiPath -->|No| Consistency{"Need<br/>Reliability?"}
    
    Consistency -->|Yes| SC["Self-Consistency"]
    Consistency -->|No| CoTDone["Use Standard CoT"]
    
    Knowledge -->|Yes| KnowledgeType{"Knowledge<br/>Type?"}
    KnowledgeType -->|Retrieval| RAG["RAG"]
    KnowledgeType -->|Tools/Actions| ReAct["ReAct Framework"]
    KnowledgeType -->|Generation| GenKnow["Generated Knowledge"]
    
    FewShot --> FailCheck{"Works<br/>Well?"}
    FailCheck -->|No| CoT
    FailCheck -->|Yes| Done["Done"]
    
    ZeroShot --> ZeroCheck{"Works<br/>Well?"}
    ZeroCheck -->|No| FewShot
    ZeroCheck -->|Yes| Done
```

**General Principles:**
1. Start simple (zero-shot) and add complexity only when needed
2. Use few-shot for format specification and task demonstration
3. Apply CoT when task requires multi-step reasoning
4. Add retrieval (RAG) or tools (ReAct) for knowledge-intensive tasks
5. Use self-consistency or ToT for critical accuracy requirements
6. Consider optimization methods (APE, Active-Prompt) when deploying at scale

**Sources:** [pages/introduction/tips.en.mdx:12-146](), [guides/prompts-intro.md:156-263]()

---

