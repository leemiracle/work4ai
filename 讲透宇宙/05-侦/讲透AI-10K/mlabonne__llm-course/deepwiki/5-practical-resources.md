<!-- source: DeepWiki mcp.deepwiki.com · repo mlabonne/llm-course · page 5 Practical Resources · fetched 2026-11-19 -->

# Practical Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [img/colab.svg](img/colab.svg)
- [img/roadmap_fundamentals.png](img/roadmap_fundamentals.png)

</details>



## Overview

The LLM Course provides 23 executable Google Colab notebooks and 8 automated tools that implement the theoretical concepts from the Scientist ([#3](#3)) and Engineer ([#4](#4)) tracks. All resources execute in Google Colaboratory and integrate with the Hugging Face ecosystem for model and dataset management.

The notebooks are organized into four categories: 8 automated tools ([README.md:30-41]()), 6 fine-tuning implementations ([README.md:43-52]()), 4 quantization implementations ([README.md:54-61]()), and 5 advanced technique notebooks ([README.md:63-71]()). Each notebook includes a clickable Colab badge ([img/colab.svg:1-2]()) for direct execution.

Sources: [README.md:23-72]()
</thinking>

---

## Resource Organization

All practical resources are cataloged in the notebooks section of README.md, organized by implementation category.

| Category | Count | Line Range | Primary Purpose |
|----------|-------|------------|-----------------|
| Automated Tools | 8 | [README.md:30-41]() | One-click execution of complex workflows |
| Fine-tuning Notebooks | 6 | [README.md:43-52]() | SFT and preference alignment implementations |
| Quantization Notebooks | 4 | [README.md:54-61]() | Model compression techniques |
| Advanced Notebooks | 5 | [README.md:63-71]() | Model merging, MoE, interpretability |

Sources: [README.md:23-72]()

---

## Resource Architecture

The practical resources serve as executable implementations of concepts taught throughout the course, with each resource type targeting different use cases and skill levels.

### Overall Structure

```mermaid
graph TB
    subgraph PracticalResources["Practical Resources Hub"]
        README["README.md<br/>Notebooks Section<br/>(Lines 23-72)"]
    end
    
    subgraph AutomatedTools["Automated Tools"]
        AutoEval["LLM AutoEval<br/>github.com/mlabonne/llm-autoeval"]
        LazyMerge["LazyMergekit<br/>Model Merging"]
        LazyAxo["LazyAxolotl<br/>Cloud Fine-tuning"]
        AutoQuant["AutoQuant<br/>Multi-format Quantization"]
        FamTree["Model Family Tree<br/>Visualization"]
        ZeroSpace["ZeroSpace<br/>Gradio Deployment"]
        AutoAblit["AutoAbliteration<br/>Uncensoring"]
        AutoDedup["AutoDedup<br/>Dataset Cleaning"]
    end
    
    subgraph Notebooks["Colab Notebooks"]
        FineTuning["Fine-tuning Notebooks<br/>6 notebooks"]
        Quantization["Quantization Notebooks<br/>4 notebooks"]
        Other["Other Notebooks<br/>5 notebooks"]
    end
    
    subgraph External["External Platforms"]
        Colab["Google Colaboratory<br/>Execution Environment"]
        HuggingFace["Hugging Face<br/>Models & Datasets"]
        RunPod["RunPod<br/>GPU Instances"]
    end
    
    README --> AutomatedTools
    README --> Notebooks
    README --> External
    
    AutomatedTools --> Colab
    Notebooks --> Colab
    
    AutomatedTools --> HuggingFace
    Notebooks --> HuggingFace
    
    AutoEval --> RunPod
    
    CoLabIcon["img/colab.svg<br/>Visual Indicator"]
    CoLabIcon -.indicates.-> Colab
```

Sources: [README.md:23-72](), [img/colab.svg:1-2]()

---

### Notebook-to-Topic Mapping

```mermaid
graph TB
    subgraph CourseTopics["Course Topics"]
        SFT["3.4 Supervised Fine-Tuning"]
        Alignment["3.5 Preference Alignment"]
        Eval["3.6 Evaluation"]
        Quant["3.7 Quantization"]
        Trends["3.8 New Trends"]
        Deploy["4.7 Deployment"]
    end
    
    subgraph Tools["Automated Tools (README.md:30-41)"]
        AutoEval["llm-autoeval"]
        LazyMergekit["LazyMergekit"]
        LazyAxolotl["LazyAxolotl"]
        AutoQuant["AutoQuant"]
        FamilyTree["Model Family Tree"]
        ZeroSpace["ZeroSpace"]
        AutoAblit["AutoAbliteration"]
        AutoDedup["AutoDedup"]
    end
    
    subgraph FineTune["Fine-tuning (README.md:43-52)"]
        Llama31Unsloth["Llama 3.1 + Unsloth"]
        Llama3ORPO["Llama 3 + ORPO"]
        MistralDPO["Mistral + DPO"]
        MistralQLoRA["Mistral + QLoRA"]
        CodeLlamaAxo["CodeLlama + Axolotl"]
        Llama2QLoRA["Llama 2 + QLoRA"]
    end
    
    subgraph Quantization["Quantization (README.md:54-61)"]
        QuantIntro["8-bit LLM.int8()"]
        GPTQ["4-bit AutoGPTQ"]
        GGUF["llama.cpp GGUF"]
        ExLlama["ExLlamaV2 EXL2"]
    end
    
    subgraph Advanced["Advanced (README.md:63-71)"]
        MergeKit["mergekit SLERP/DARE"]
        MoE["mergekit FrankenMoE"]
        Abliterate["Direction ablation"]
        KnowledgeGraph["Neo4j integration"]
        Decoding["Sampling strategies"]
    end
    
    Eval --> AutoEval
    Trends --> LazyMergekit
    SFT --> LazyAxolotl
    Quant --> AutoQuant
    Trends --> FamilyTree
    Deploy --> ZeroSpace
    Trends --> AutoAblit
    SFT --> AutoDedup
    
    SFT --> Llama31Unsloth
    Alignment --> Llama3ORPO
    Alignment --> MistralDPO
    SFT --> MistralQLoRA
    SFT --> CodeLlamaAxo
    SFT --> Llama2QLoRA
    
    Quant --> QuantIntro
    Quant --> GPTQ
    Quant --> GGUF
    Quant --> ExLlama
    
    Trends --> MergeKit
    Trends --> MoE
    Trends --> Abliterate
    Trends --> KnowledgeGraph
    Trends --> Decoding
```

Sources: [README.md:30-71]()

---

## Automated Tools

Automated tools provide one-click implementations of complex workflows, eliminating the need for manual configuration. Each tool is designed for a specific task and integrates with Google Colab for accessibility.

| Tool | Purpose | Implementation | Link Reference |
|------|---------|----------------|----------------|
| **LLM AutoEval** | Automated LLM evaluation using RunPod infrastructure | External repo: `github.com/mlabonne/llm-autoeval` | [README.md:34]() |
| **LazyMergekit** | Merge models using MergeKit in one click | Colab notebook | [README.md:35]() |
| **LazyAxolotl** | Fine-tune models in the cloud using Axolotl | Colab notebook | [README.md:36]() |
| **AutoQuant** | Multi-format quantization (GGUF, GPTQ, EXL2, AWQ, HQQ) | Colab notebook | [README.md:37]() |
| **Model Family Tree** | Visualize the lineage of merged models | Colab notebook | [README.md:38]() |
| **ZeroSpace** | Create Gradio chat interface with free ZeroGPU | Colab notebook | [README.md:39]() |
| **AutoAbliteration** | Automated abliteration with custom datasets | Colab notebook | [README.md:40]() |
| **AutoDedup** | Dataset deduplication using Rensa library | Colab notebook | [README.md:41]() |

### Tool Integration Architecture

```mermaid
graph TB
    subgraph UserInterface["User Entry Points"]
        README_Tools["README.md Tools Table<br/>(Lines 32-41)"]
        CoLabLink["Colab SVG Icon<br/>img/colab.svg"]
    end
    
    subgraph ToolExecution["Tool Execution Flow"]
        CoLabNotebook["Google Colab Notebook<br/>One-click execution"]
        Dependencies["Python Dependencies<br/>MergeKit, Axolotl, etc."]
    end
    
    subgraph ExternalServices["External Services"]
        HF_Hub["Hugging Face Hub<br/>Model upload/download"]
        RunPod_Service["RunPod API<br/>GPU provisioning"]
        ZeroGPU["ZeroGPU<br/>Free GPU instances"]
    end
    
    subgraph OutputDestinations["Output Destinations"]
        HF_Models["Hugging Face Models<br/>Quantized/merged models"]
        HF_Spaces["Hugging Face Spaces<br/>Deployed demos"]
        HF_Datasets["Hugging Face Datasets<br/>Cleaned datasets"]
    end
    
    README_Tools --> CoLabNotebook
    CoLabLink -.visual indicator.-> CoLabNotebook
    
    CoLabNotebook --> Dependencies
    
    Dependencies --> HF_Hub
    Dependencies --> RunPod_Service
    Dependencies --> ZeroGPU
    
    HF_Hub --> OutputDestinations
    RunPod_Service --> HF_Models
    ZeroGPU --> HF_Spaces
```

Sources: [README.md:30-41](), [img/colab.svg:1-2]()

### Tool Categories by Function

**Evaluation Tools:**
- **LLM AutoEval** ([README.md:34]()): Leverages RunPod for automated evaluation across multiple benchmarks. See [#3.4](#3.4) for evaluation methodology.

**Model Optimization Tools:**
- **LazyMergekit** ([README.md:35]()): Implements model merging techniques discussed in [#3.5](#3.5).
- **AutoQuant** ([README.md:37]()): Supports five quantization formats (GGUF, GPTQ, EXL2, AWQ, HQQ). See [#3.4](#3.4) for quantization theory.

**Fine-tuning Tools:**
- **LazyAxolotl** ([README.md:36]()): Cloud-based fine-tuning using the Axolotl framework. Related to [#3.3](#3.3).

**Visualization Tools:**
- **Model Family Tree** ([README.md:38]()): Generates visualizations of model lineage for merged models.

**Deployment Tools:**
- **ZeroSpace** ([README.md:39]()): Creates Gradio interfaces with free ZeroGPU allocation. Related to [#4.4](#4.4).

**Dataset Tools:**
- **AutoDedup** ([README.md:41]()): Uses the Rensa library for deduplication. See [#3.2](#3.2) and [#3.3](#3.3) for data preparation.

**Interpretability Tools:**
- **AutoAbliteration** ([README.md:40]()): Automates the abliteration technique for uncensoring models. Related to [#3.5](#3.5).

Sources: [README.md:30-41]()

---

## Fine-tuning Notebooks

Fine-tuning notebooks provide step-by-step implementations of supervised fine-tuning (SFT) and preference alignment techniques using various frameworks and parameter-efficient methods.

### Fine-tuning Implementation Matrix

```mermaid
graph TB
    subgraph NotebookCollection["Fine-tuning Notebooks (README Lines 43-52)"]
        direction TB
    end
    
    subgraph Models["Base Models"]
        Llama31["Llama 3.1"]
        Llama3["Llama 3"]
        Llama2["Llama 2"]
        Mistral["Mistral-7b"]
        CodeLlama["CodeLlama"]
    end
    
    subgraph Techniques["Fine-tuning Techniques"]
        SFT["Supervised Fine-Tuning"]
        DPO["Direct Preference Optimization"]
        ORPO["Odds Ratio Preference Optimization"]
        QLoRA["QLoRA (4-bit + LoRA)"]
    end
    
    subgraph Frameworks["Frameworks"]
        Unsloth["Unsloth"]
        TRL["TRL (Transformers Reinforcement Learning)"]
        Axolotl["Axolotl"]
    end
    
    subgraph Notebooks["Notebook Implementations"]
        NB1["Fine-tune Llama 3.1 with Unsloth<br/>Ultra-efficient SFT"]
        NB2["Fine-tune Llama 3 with ORPO<br/>Single-stage alignment"]
        NB3["Fine-tune Mistral-7b with DPO<br/>Post-SFT alignment"]
        NB4["Fine-tune Mistral-7b with QLoRA<br/>Memory-efficient SFT"]
        NB5["Fine-tune CodeLlama with Axolotl<br/>State-of-the-art tool"]
        NB6["Fine-tune Llama 2 with QLoRA<br/>Step-by-step guide"]
    end
    
    Llama31 --> NB1
    Llama3 --> NB2
    Mistral --> NB3
    Mistral --> NB4
    CodeLlama --> NB5
    Llama2 --> NB6
    
    SFT --> NB1
    ORPO --> NB2
    DPO --> NB3
    QLoRA --> NB4
    QLoRA --> NB6
    
    Unsloth --> NB1
    TRL --> NB2
    TRL --> NB3
    TRL --> NB4
    Axolotl --> NB5
    TRL --> NB6
```

Sources: [README.md:43-52]()

### Notebook Details

| Notebook | Model | Technique | Framework | Article Link | Line Reference |
|----------|-------|-----------|-----------|--------------|----------------|
| Fine-tune Llama 3.1 with Unsloth | Llama 3.1 | SFT | Unsloth | mlabonne.github.io/blog/posts/2024-07-29_Finetune_Llama31.html | [README.md:47]() |
| Fine-tune Llama 3 with ORPO | Llama 3 | ORPO | TRL | mlabonne.github.io/blog/posts/2024-04-19_Fine_tune_Llama_3_with_ORPO.html | [README.md:48]() |
| Fine-tune Mistral-7b with DPO | Mistral-7b | DPO | TRL | mlabonne.github.io/blog/Fine_tune_Mistral_7b_with_DPO.html | [README.md:49]() |
| Fine-tune Mistral-7b with QLoRA | Mistral-7b | QLoRA | TRL | — | [README.md:50]() |
| Fine-tune CodeLlama with Axolotl | CodeLlama | SFT | Axolotl | mlabonne.github.io/blog/posts/A_Beginners_Guide_to_LLM_Finetuning.html | [README.md:51]() |
| Fine-tune Llama 2 with QLoRA | Llama 2 | QLoRA | TRL | mlabonne.github.io/blog/posts/Fine_Tune_Your_Own_Llama_2_Model_in_a_Colab_Notebook.html | [README.md:52]() |

**Key Techniques Implemented:**

- **QLoRA (Quantized LoRA)**: Combines 4-bit quantization with LoRA adapters for memory-efficient fine-tuning. Implemented in notebooks at [README.md:50]() and [README.md:52](). See [#3.3](#3.3) for theory.

- **DPO (Direct Preference Optimization)**: Preference alignment without reward modeling, implemented at [README.md:49](). Related to [#3.3](#3.3).

- **ORPO (Odds Ratio Preference Optimization)**: Single-stage fine-tuning combining SFT and alignment, implemented at [README.md:48](). See [#3.3](#3.3).

- **Unsloth**: Ultra-efficient fine-tuning framework demonstrated at [README.md:47]().

Sources: [README.md:43-52]()

---

## Quantization & Optimization Notebooks

Quantization notebooks demonstrate model compression techniques to reduce memory footprint and improve inference speed while maintaining performance.

### Quantization Formats and Tools

```mermaid
graph LR
    subgraph QuantNotebooks["Quantization Notebooks (README Lines 54-61)"]
        direction TB
    end
    
    subgraph Formats["Quantization Formats"]
        INT8["8-bit Integer"]
        GPTQ_Format["GPTQ<br/>4-bit grouped quantization"]
        GGUF_Format["GGUF<br/>CPU-friendly format"]
        EXL2_Format["EXL2<br/>ExLlamaV2 format"]
    end
    
    subgraph Tools["Quantization Tools"]
        LLMInt8["LLM.int8()<br/>8-bit quantization"]
        AutoGPTQ["AutoGPTQ<br/>GPTQ implementation"]
        LlamaCpp["llama.cpp<br/>GGUF converter"]
        ExLlama["ExLlamaV2<br/>Fast inference engine"]
    end
    
    subgraph Notebooks["Notebook Implementations"]
        Q1["Introduction to Quantization<br/>8-bit optimization"]
        Q2["4-bit Quantization with GPTQ<br/>Consumer hardware"]
        Q3["Quantization with GGUF and llama.cpp<br/>Upload to HF Hub"]
        Q4["ExLlamaV2<br/>Fast LLM inference"]
    end
    
    INT8 --> Q1
    GPTQ_Format --> Q2
    GGUF_Format --> Q3
    EXL2_Format --> Q4
    
    LLMInt8 --> Q1
    AutoGPTQ --> Q2
    LlamaCpp --> Q3
    ExLlama --> Q4
```

Sources: [README.md:54-61]()

### Quantization Notebook Details

| Notebook | Format | Primary Tool | Article Link | Line Reference |
|----------|--------|--------------|--------------|----------------|
| Introduction to Quantization | INT8 | LLM.int8() | mlabonne.github.io/blog/posts/Introduction_to_Weight_Quantization.html | [README.md:58]() |
| 4-bit Quantization with GPTQ | GPTQ | AutoGPTQ | mlabonne.github.io/blog/4bit_quantization/ | [README.md:59]() |
| Quantization with GGUF and llama.cpp | GGUF | llama.cpp | mlabonne.github.io/blog/posts/Quantize_Llama_2_models_using_ggml.html | [README.md:60]() |
| ExLlamaV2: The Fastest Library | EXL2 | ExLlamaV2 | mlabonne.github.io/blog/posts/ExLlamaV2_The_Fastest_Library_to_Run%C2%A0LLMs.html | [README.md:61]() |

**Quantization Workflow:**

1. **Introduction** ([README.md:58]()): Covers absmax and zero-point quantization fundamentals using 8-bit precision.
2. **GPTQ Implementation** ([README.md:59]()): Demonstrates 4-bit quantization for consumer hardware deployment.
3. **GGUF Conversion** ([README.md:60]()): Shows conversion to CPU-friendly GGUF format and Hugging Face Hub upload.
4. **Fast Inference** ([README.md:61]()): Implements ExLlamaV2 for optimized inference with EXL2 format.

All quantization notebooks relate to [#3.4](#3.4) for theoretical foundations and [#4.4](#4.4) for deployment considerations.

Sources: [README.md:54-61]()

---

## Other Notebooks

Additional notebooks cover specialized topics including model merging, mixture-of-experts creation, interpretability techniques, RAG augmentation, and text generation strategies.

### Specialized Notebook Categories

```mermaid
graph TB
    subgraph OtherNotebooks["Other Notebooks (README Lines 63-71)"]
        direction LR
    end
    
    subgraph ModelComposition["Model Composition"]
        Merge["Merge LLMs with MergeKit<br/>No GPU required"]
        MoE["Create MoEs with MergeKit<br/>FrankenMoE creation"]
    end
    
    subgraph Interpretability["Interpretability & Safety"]
        Abliterate["Uncensor with Abliteration<br/>Fine-tuning without retraining"]
    end
    
    subgraph RAGEnhancement["RAG Enhancement"]
        KG["Improve ChatGPT with Knowledge Graphs<br/>Graph augmentation"]
    end
    
    subgraph Architecture["Architecture Understanding"]
        Decoding["Decoding Strategies<br/>Beam search to nucleus sampling"]
    end
    
    subgraph Techniques["Underlying Techniques"]
        MergeKit_Lib["MergeKit Library<br/>SLERP, DARE, TIES"]
        Abliteration_Tech["Abliteration<br/>Direction modification"]
        Neo4j["Neo4j<br/>Graph database"]
        Sampling["Sampling Methods<br/>Temperature, top-k, top-p"]
    end
    
    MergeKit_Lib --> Merge
    MergeKit_Lib --> MoE
    Abliteration_Tech --> Abliterate
    Neo4j --> KG
    Sampling --> Decoding
```

Sources: [README.md:63-71]()

### Other Notebook Details

| Notebook | Category | Key Technique | Article Link | Line Reference |
|----------|----------|---------------|--------------|----------------|
| Merge LLMs with MergeKit | Model Composition | SLERP, DARE, TIES | mlabonne.github.io/blog/posts/2024-01-08_Merge_LLMs_with_mergekit%20copy.html | [README.md:67]() |
| Create MoEs with MergeKit | Model Composition | FrankenMoE | mlabonne.github.io/blog/posts/2024-03-28_Create_Mixture_of_Experts_with_MergeKit.html | [README.md:68]() |
| Uncensor with Abliteration | Interpretability | Direction ablation | mlabonne.github.io/blog/posts/2024-06-04_Uncensor_any_LLM_with_abliteration.html | [README.md:69]() |
| Improve ChatGPT with Knowledge Graphs | RAG Enhancement | Graph-based retrieval | mlabonne.github.io/blog/posts/Article_Improve_ChatGPT_with_Knowledge_Graphs.html | [README.md:70]() |
| Decoding Strategies in LLMs | Architecture | Text generation methods | mlabonne.github.io/blog/posts/2022-06-07-Decoding_strategies.html | [README.md:71]() |

**Notebook Focus Areas:**

- **Model Merging** ([README.md:67]()): Implements MergeKit techniques for combining models without training. No GPU required. Related to [#3.5](#3.5).

- **Mixture-of-Experts** ([README.md:68]()): Creates frankenMoE models by combining multiple expert models using MergeKit. See [#3.5](#3.5).

- **Abliteration** ([README.md:69]()): Demonstrates interpretability-based model modification to alter behavior without retraining. Related to [#3.5](#3.5).

- **Knowledge Graphs** ([README.md:70]()): Augments ChatGPT responses with structured knowledge from graph databases. Related to [#4.2](#4.2) for RAG concepts.

- **Decoding Strategies** ([README.md:71]()): Provides visual introduction to text generation methods from beam search to nucleus sampling. Related to [#3.1](#3.1).

Sources: [README.md:63-71]()

---

## External Resources and Execution Environment

All practical resources depend on external platforms for execution, model/dataset hosting, and deployment.

### External Platform Integration

```mermaid
graph TB
    subgraph NotebookSource["Notebook Repository"]
        README_Notebooks["README.md<br/>Lines 23-72"]
    end
    
    subgraph ExecutionPlatform["Execution Platform"]
        GoogleColab["Google Colaboratory<br/>Free GPU/TPU instances<br/>Jupyter environment"]
        ColabIcon["img/colab.svg<br/>Visual link indicator"]
    end
    
    subgraph ModelDataPlatform["Model & Data Platform"]
        HF_Models["Hugging Face Models<br/>Pre-trained model repository"]
        HF_Datasets["Hugging Face Datasets<br/>Training data repository"]
        HF_Spaces["Hugging Face Spaces<br/>Demo hosting"]
        HF_Hub["Hugging Face Hub<br/>Model versioning"]
    end
    
    subgraph ComputePlatform["Compute Platform"]
        RunPod["RunPod<br/>GPU rental service<br/>Evaluation infrastructure"]
        ZeroGPU_Service["ZeroGPU<br/>Free GPU allocation<br/>Spaces integration"]
    end
    
    subgraph Libraries["Key Libraries"]
        Transformers["transformers<br/>HF model interface"]
        TRL_Lib["trl<br/>Reinforcement learning"]
        PEFT["peft<br/>LoRA/QLoRA implementation"]
        BitsAndBytes["bitsandbytes<br/>Quantization"]
        MergeKit_Lib["mergekit<br/>Model merging"]
        Axolotl_Lib["axolotl<br/>Fine-tuning framework"]
        Unsloth_Lib["unsloth<br/>Efficient training"]
        LlamaCpp["llama.cpp<br/>CPU inference"]
    end
    
    README_Notebooks --> GoogleColab
    ColabIcon -.indicates.-> GoogleColab
    
    GoogleColab --> ModelDataPlatform
    GoogleColab --> ComputePlatform
    GoogleColab --> Libraries
    
    RunPod --> HF_Hub
    ZeroGPU_Service --> HF_Spaces
```

Sources: [README.md:1-72](), [img/colab.svg:1-2]()

### Platform Roles

**Google Colaboratory** (indicated by [img/colab.svg:1-2]()):
- Provides free GPU/TPU instances for notebook execution
- Hosts Jupyter environment for interactive development
- All notebooks in [README.md:23-72]() link to Colab instances
- Enables zero-setup execution for learners

**Hugging Face Ecosystem**:
- **Models**: Pre-trained model downloads and quantized model uploads
- **Datasets**: Training data access for fine-tuning and evaluation
- **Spaces**: Demo deployment destination (via ZeroSpace tool at [README.md:39]())
- **Hub**: Version control for model checkpoints

**RunPod**:
- GPU rental service for LLM AutoEval tool ([README.md:34]())
- Provides on-demand compute for evaluation benchmarks

**ZeroGPU**:
- Free GPU allocation service integrated with Hugging Face Spaces
- Used by ZeroSpace tool ([README.md:39]()) for demo deployment

### Library Dependencies

The notebooks depend on several key libraries, each implementing specific functionality:

| Library | Purpose | Used By |
|---------|---------|---------|
| `transformers` | HuggingFace model interface | All notebooks |
| `trl` | Reinforcement learning for LLMs | DPO, ORPO notebooks |
| `peft` | Parameter-efficient fine-tuning (LoRA/QLoRA) | Fine-tuning notebooks |
| `bitsandbytes` | 4-bit and 8-bit quantization | QLoRA, quantization notebooks |
| `mergekit` | Model merging algorithms | LazyMergekit, merge notebooks |
| `axolotl` | Fine-tuning framework | LazyAxolotl, CodeLlama notebook |
| `unsloth` | Efficient training | Llama 3.1 fine-tuning |
| `llama.cpp` | CPU inference engine | GGUF quantization notebook |

Sources: [README.md:23-72]()

---

## Usage Patterns

The practical resources support three primary usage patterns, each targeting different user needs and skill levels.

### Usage Flow Diagram

```mermaid
graph TB
    subgraph UserEntry["User Entry Point"]
        Browse["Browse README.md<br/>Section: Notebooks (Lines 23-72)"]
    end
    
    subgraph UsagePatterns["Usage Patterns"]
        QuickStart["Quick Start<br/>Use automated tools"]
        Learning["Learning<br/>Follow notebook tutorials"]
        Research["Research<br/>Modify and experiment"]
    end
    
    subgraph QuickStartFlow["Quick Start Flow"]
        ChooseTool["Select tool from table<br/>(Lines 32-41)"]
        OpenColab["Click Colab link<br/>One-click execution"]
        AutoRun["Automated workflow<br/>Minimal configuration"]
        OutputHF["Output to Hugging Face"]
    end
    
    subgraph LearningFlow["Learning Flow"]
        ChooseNotebook["Select notebook by topic<br/>(Lines 45-71)"]
        ReadArticle["Read accompanying article<br/>Theory and context"]
        ExecuteSteps["Execute cells step-by-step<br/>Understand each stage"]
        ExperimentParams["Modify parameters<br/>Observe results"]
    end
    
    subgraph ResearchFlow["Research Flow"]
        ForkNotebook["Fork notebook to Drive"]
        ModifyCode["Modify techniques<br/>Test hypotheses"]
        IntegrateNew["Integrate new models<br/>Custom datasets"]
        PublishResults["Publish to HF Hub"]
    end
    
    Browse --> UsagePatterns
    
    QuickStart --> QuickStartFlow
    Learning --> LearningFlow
    Research --> ResearchFlow
    
    QuickStartFlow --> OutputHF
    LearningFlow --> ExperimentParams
    ResearchFlow --> PublishResults
```

Sources: [README.md:23-72]()

### Pattern Details

**Quick Start Pattern** (Automated Tools):
- Target users: practitioners needing immediate results
- Resources: Tools at [README.md:30-41]()
- Workflow: Click Colab link → Run all cells → Download/upload results
- Time investment: 5-30 minutes depending on model size

**Learning Pattern** (Tutorial Notebooks):
- Target users: learners building foundational knowledge
- Resources: Notebooks at [README.md:43-71]() with accompanying articles
- Workflow: Read article → Execute cells sequentially → Experiment with parameters
- Time investment: 1-3 hours per notebook
- Related to learning tracks in [#1.1](#1.1)

**Research Pattern** (Customization):
- Target users: researchers and advanced practitioners
- Resources: Any notebook as starting point
- Workflow: Fork → Modify code → Test hypotheses → Publish
- Time investment: Variable (hours to days)
- Enables contributions back to the community

Sources: [README.md:23-72]()

---

## Resource Maintenance and Updates

The practical resources are maintained through the central README.md file, with each resource linking to external implementations that can be updated independently.

### Update Architecture

| Component | Location | Update Method | Frequency |
|-----------|----------|---------------|-----------|
| Tool list | [README.md:32-41]() | Edit table rows | As new tools added |
| Notebook links | [README.md:45-71]() | Update Colab URLs | When notebooks updated |
| Article links | [README.md:45-71]() | Update blog URLs | When articles published |
| Colab icon | [img/colab.svg:1-2]() | Replace SVG file | Rarely (visual change) |

The hub-and-spoke architecture (described in high-level diagrams) allows notebook and tool implementations to evolve independently while the README maintains stable links. This design prioritizes:

1. **Lightweight repository**: Only documentation and visual assets in repo
2. **External execution**: All code runs in Colab or external platforms
3. **Independent updates**: Tools and notebooks can be versioned separately
4. **Link stability**: URLs in README provide consistent access

Sources: [README.md:1-72](), [img/colab.svg:1-2]()

---

