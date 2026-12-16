<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [README_2.md](README_2.md)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/edit2_case.png](figs/edit2_case.png)
- [figs/edit2_overview.png](figs/edit2_overview.png)
- [figs/logo.png](figs/logo.png)
- [hparams/Steer/dataset.md](hparams/Steer/dataset.md)
- [tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb](tutorial-notebooks/EasyEdit2_Example_vLLM.ipynb)
- [tutorial-notebooks/config_r1_control_vllm.yaml](tutorial-notebooks/config_r1_control_vllm.yaml)

</details>



The EasyEdit repository contains two major frameworks for modifying large language model (LLM) behavior:

1. **EasyEdit (Knowledge Editing)**: Modifies model knowledge through permanent parameter updates. Supports 18+ editing algorithms that alter model weights to change specific facts or behaviors.

2. **EasyEdit2 (Model Steering)**: Controls model behavior during inference through activation manipulation. Uses steering vectors to influence outputs without modifying weights.

Both frameworks share common infrastructure (model loading, tokenization, device management) but operate on fundamentally different principles: permanent weight modification versus transient activation steering.

For detailed installation instructions, see [Installation and Setup](1.1). For the knowledge editing framework, see [Knowledge Editing Framework](2). For the model steering framework, see [Model Steering Framework](3).

**Two Frameworks at a Glance**

```mermaid
graph TB
    subgraph "EasyEdit Repository"
        subgraph "EasyEdit: Knowledge Editing"
            EE_Core["Editor Classes<br/>BaseEditor, MultimodalEditor,<br/>SafetyEditor, PerEditor"]
            EE_Algs["18+ Editing Algorithms<br/>ROME, MEMIT, MEND, IKE,<br/>LoRA, SERAC, GRACE"]
            EE_Data["Datasets<br/>CounterFact, ZsRE,<br/>KnowEdit, SafeEdit"]
            EE_Eval["Evaluation Metrics<br/>Edit Success, Portability,<br/>Locality, Fluency"]
        end
        
        subgraph "EasyEdit2: Model Steering"
            EE2_Gen["BaseVectorGenerator<br/>Generates steering vectors"]
            EE2_App["BaseVectorApplier<br/>Applies vectors to model"]
            EE2_Methods["Steering Methods<br/>CAA, RePS, LM-Steer,<br/>STA, SAE"]
            EE2_Eval["Steering Evaluation<br/>LLM Judge, Perplexity,<br/>Safety Classifiers"]
        end
        
        subgraph "Shared Infrastructure"
            Models["Model Loading<br/>Llama, GPT, Qwen, Mistral"]
            Config["Configuration<br/>YAML, HyperParams"]
            Utils["Utilities<br/>nethook, tokenizers"]
        end
    end
    
    EE_Core --> EE_Algs
    EE_Algs --> EE_Data
    EE_Core --> EE_Eval
    
    EE2_Gen --> EE2_Methods
    EE2_App --> EE2_Methods
    EE2_Methods --> EE2_Eval
    
    EE_Core --> Models
    EE2_Gen --> Models
    EE_Core --> Config
    EE2_Gen --> Config
    EE_Core --> Utils
    EE2_App --> Utils
```

Sources: [README.md:1-45](), [README_2.md:47-66](), [easyeditor/editors/editor.py:39-451](), [steer/vector_generators/vector_generators.py:14-56](), [steer/vector_appliers/vector_applier.py:10-268]()

## Repository Structure

The repository is organized into two main frameworks with shared infrastructure:

**EasyEdit Framework: Knowledge Editing System**

```mermaid
graph TB
    subgraph "User Interface"
        CLI["CLI Scripts<br/>run_knowedit_llama2.py"]
        API["Python API<br/>BaseEditor.edit()"]
        Notebooks["Tutorial Notebooks<br/>.ipynb files"]
    end
    
    subgraph "Editor Layer"
        BaseEditor["BaseEditor<br/>easyeditor/editors/editor.py"]
        MultimodalEditor["MultimodalEditor<br/>easyeditor/editors/multimodal_editor.py"]
        SafetyEditor["SafetyEditor<br/>easyeditor/editors/safety_editor.py"]
    end
    
    subgraph "Algorithm Registry"
        ALG_DICT["ALG_DICT<br/>easyeditor/util/alg_dict.py<br/>Maps method names to functions"]
        Algorithms["Editing Algorithms<br/>ROME, MEMIT, MEND, IKE<br/>easyeditor/models/"]
    end
    
    subgraph "Dataset System"
        DS_DICT["DS_DICT<br/>easyeditor/dataset/<br/>Maps dataset names to loaders"]
        Datasets["CounterFact, ZsRE,<br/>KnowEdit, SafeEdit"]
    end
    
    subgraph "Evaluation"
        Evaluator["Evaluator<br/>easyeditor/evaluate/evaluate.py"]
        Metrics["Edit Success, Generalization,<br/>Locality, Portability"]
    end
    
    CLI --> BaseEditor
    API --> BaseEditor
    Notebooks --> BaseEditor
    BaseEditor --> ALG_DICT
    MultimodalEditor --> ALG_DICT
    SafetyEditor --> ALG_DICT
    ALG_DICT --> Algorithms
    BaseEditor --> DS_DICT
    DS_DICT --> Datasets
    BaseEditor --> Evaluator
    Evaluator --> Metrics
```

**EasyEdit2 Framework: Vector-Based Steering Pipeline**

```mermaid
graph LR
    subgraph "Phase 1: Vector Generation"
        TrainData["Training Data<br/>Contrastive pairs"]
        VecGen["BaseVectorGenerator<br/>steer/vector_generators/vector_generators.py"]
        GenMethods["Generation Methods<br/>CAA, RePS, LM-Steer<br/>steer/vector_generators/"]
        Vectors["Stored Vectors<br/>.pt files"]
    end
    
    subgraph "Phase 2: Vector Application"
        VecApply["BaseVectorApplier<br/>steer/vector_appliers/vector_applier.py"]
        AppMethods["Application Methods<br/>Activation injection"]
        ModelWrap["BaseModelWrapper<br/>steer/models/model_wrapper.py"]
    end
    
    subgraph "Phase 3: Generation"
        GenData["Generation Data<br/>Test prompts"]
        Output["Generated Text"]
        Eval["Evaluator<br/>steer/evaluate/evaluate.py"]
    end
    
    TrainData --> VecGen
    VecGen --> GenMethods
    GenMethods --> Vectors
    Vectors --> VecApply
    VecApply --> AppMethods
    AppMethods --> ModelWrap
    GenData --> ModelWrap
    ModelWrap --> Output
    Output --> Eval
```

Sources: [README.md:258-295](), [README_2.md:196-371](), [easyeditor/editors/editor.py:1-451](), [easyeditor/util/alg_dict.py:1-77](), [steer/vector_generators/vector_generators.py:1-56](), [steer/vector_appliers/vector_applier.py:1-268]()

## Knowledge Editing vs. Model Steering

The two frameworks operate on fundamentally different principles:

**Knowledge Editing (EasyEdit)**

| Aspect | Approach |
|--------|----------|
| **Mechanism** | Modifies model parameters (weights) |
| **Persistence** | Changes are permanent until model is reloaded |
| **Scope** | Targets specific facts or behaviors |
| **Computational Cost** | Higher (requires parameter updates) |
| **Key Classes** | `BaseEditor`, `MultimodalEditor`, `SafetyEditor` |
| **Entry Point** | [easyeditor/editors/editor.py:39-451]() |

**Model Steering (EasyEdit2)**

| Aspect | Approach |
|--------|----------|
| **Mechanism** | Manipulates activations during inference |
| **Persistence** | Changes are transient (per-generation) |
| **Scope** | Controls output style, safety, sentiment |
| **Computational Cost** | Lower (no parameter updates) |
| **Key Classes** | `BaseVectorGenerator`, `BaseVectorApplier` |
| **Entry Point** | [steer/vector_generators/vector_generators.py:14-56]() |

Sources: [README.md:170-183](), [README_2.md:47-66](), [easyeditor/editors/editor.py:1-100](), [steer/vector_generators/vector_generators.py:1-56]()

## Supported Editing Algorithms

EasyEdit supports 18+ knowledge editing algorithms organized into four categories:

**Algorithm Categories and Registry System**

```mermaid
graph TB
    subgraph "Algorithm Registry System"
        ALG_DICT["ALG_DICT<br/>easyeditor/util/alg_dict.py"]
        ALG_MULTIMODAL["ALG_MULTIMODAL_DICT<br/>Multimodal methods"]
        PER_ALG["PER_ALG_DICT<br/>Personality methods"]
    end
    
    subgraph "Locate-then-Edit"
        ROME["ROME<br/>easyeditor/models/rome/"]
        MEMIT["MEMIT<br/>easyeditor/models/memit/"]
        DINM["DINM<br/>easyeditor/models/dinm/"]
    end
    
    subgraph "Meta-Learning"
        MEND["MEND<br/>easyeditor/models/mend/"]
        SERAC["SERAC<br/>easyeditor/models/serac/"]
    end
    
    subgraph "Memory-Based"
        IKE["IKE<br/>easyeditor/models/ike/"]
        GRACE["GRACE<br/>easyeditor/models/grace/"]
        WISE["WISE<br/>easyeditor/models/wise/"]
    end
    
    subgraph "Adapter-Based"
        LoRA["LoRA<br/>easyeditor/models/lora/"]
        FT["FT<br/>easyeditor/models/ft/"]
    end
    
    ALG_DICT --> ROME
    ALG_DICT --> MEMIT
    ALG_DICT --> DINM
    ALG_DICT --> MEND
    ALG_DICT --> SERAC
    ALG_DICT --> IKE
    ALG_DICT --> GRACE
    ALG_DICT --> WISE
    ALG_DICT --> LoRA
    ALG_DICT --> FT
```

The algorithm registry in [easyeditor/util/alg_dict.py:26-77]() maps string identifiers to implementation functions, enabling flexible algorithm selection:

- **Locate-then-Edit**: Identify critical parameters and modify them directly (ROME, MEMIT, DINM, PMET, EMMET)
- **Meta-Learning**: Train auxiliary networks to predict parameter updates (MEND, SERAC, MALMEN)
- **Memory-Based**: Store edits externally without parameter changes (IKE, GRACE, MELO, WISE)
- **Adapter-Based**: Add trainable modules (LoRA, AdaLoRA, FT)

Sources: [README.md:279-307](), [easyeditor/util/alg_dict.py:26-77](), [easyeditor/models/rome/rome_main.py:1-50](), [easyeditor/models/mend/mend_main.py:1-50]()

### Evaluation Metrics

To assess the quality of knowledge edits, EasyEdit uses several standardized metrics:

- **Reliability**: Success rate of modifying target behavior
- **Generalization**: Effectiveness of edits on related inputs
- **Locality**: Preservation of model behavior on unrelated inputs
- **Portability**: Transfer of edits to different contexts (reasoning, applications)
- **Efficiency**: Computational resources required for editing

Sources: [README.md:252-257]().

## Usage Workflows

**Knowledge Editing Workflow**

```mermaid
sequenceDiagram
    participant User
    participant BaseEditor["BaseEditor<br/>editor.py"]
    participant ALG_DICT["ALG_DICT<br/>alg_dict.py"]
    participant Algorithm["ROME/MEMIT/MEND<br/>models/"]
    participant Evaluator["Evaluator<br/>evaluate.py"]
    
    User->>BaseEditor: Initialize(hparams, model)
    User->>BaseEditor: edit(prompts, targets)
    BaseEditor->>ALG_DICT: Lookup algorithm by name
    ALG_DICT->>Algorithm: Return algorithm function
    BaseEditor->>Algorithm: apply_algo_to_model()
    Algorithm->>Algorithm: Modify model parameters
    Algorithm-->>BaseEditor: Return edited model
    BaseEditor->>Evaluator: evaluate_edits()
    Evaluator-->>BaseEditor: Return metrics
    BaseEditor-->>User: Return (model, metrics)
```

**Model Steering Workflow**

```mermaid
sequenceDiagram
    participant User
    participant VecGen["BaseVectorGenerator<br/>vector_generators.py"]
    participant VecApp["BaseVectorApplier<br/>vector_applier.py"]
    participant Wrapper["BlockOutputWrapper<br/>model_wrapper.py"]
    participant Model["LLM"]
    
    User->>VecGen: Initialize(config, data)
    User->>VecGen: generate_vectors()
    VecGen->>VecGen: Compute activation diffs
    VecGen-->>User: Save vectors to .pt files
    
    User->>VecApp: Initialize(config, vectors)
    User->>VecApp: apply_vectors()
    VecApp->>Wrapper: Inject steering vectors
    User->>VecApp: generate(prompts)
    VecApp->>Model: Forward pass with steering
    Model-->>User: Return steered output
```

Sources: [README.md:53-65](), [README_2.md:196-371](), [easyeditor/editors/editor.py:39-100](), [steer/vector_generators/vector_generators.py:14-56](), [steer/vector_appliers/vector_applier.py:10-100]()

## Model Architecture Support

EasyEdit supports multiple model families with varying algorithm compatibility:

**Knowledge Editing Model Support Matrix**

| Method | T5 | GPT series | LlaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral |
|--------|-----|------------|-------|----------|---------|----------|------|---------|
| FT | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| AdaLoRA | | | ✅ | | ✅ | | | |
| SERAC | ✅ | ✅ | ✅ | | | | | |
| IKE | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| MEND | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| KN | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| ROME | | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| MEMIT | | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | |
| GRACE | | ✅ | ✅ | | | | | |
| WISE | | ✅ | ✅ | ✅ | | | ✅ | |

**Model Steering Support**

EasyEdit2 supports the following model families:
- **LLaMA series**: Llama-7B, Llama-13B, Llama-65B
- **Gemma series**: Gemma-2-9b
- **Qwen series**: Qwen2-0.5B, Qwen2.5-7B
- **GPT series**: GPT-2, GPT-J, GPT-NEO

Model-specific wrappers are implemented in [steer/models/model_wrapper.py:1-850]() with architecture-specific tokenization and layer access patterns.

Sources: [README.md:291-331](), [README_2.md:222-256](), [steer/models/model_wrapper.py:1-100]()

## Steering Methods (EasyEdit2)

EasyEdit2 implements vector-based steering through a two-phase pipeline:

**Steering Vector Pipeline**

```mermaid
graph LR
    subgraph "Training Phase"
        Data["Contrastive Pairs<br/>or Labeled Data"]
        Gen["BaseVectorGenerator<br/>steer/vector_generators/"]
        CAA["CAA Method<br/>caa/caa.py"]
        RePS["RePS Method<br/>reps/reps_generator.py"]
        STA["STA Method<br/>sta/sta_generator.py"]
        Vec["Steering Vectors<br/>.pt files per layer"]
    end
    
    subgraph "Application Phase"
        Apply["BaseVectorApplier<br/>steer/vector_appliers/"]
        Wrap["BlockOutputWrapper<br/>model_wrapper.py"]
        Model["Steered LLM"]
        Out["Controlled Output"]
    end
    
    Data --> Gen
    Gen --> CAA
    Gen --> RePS
    Gen --> STA
    CAA --> Vec
    RePS --> Vec
    STA --> Vec
    Vec --> Apply
    Apply --> Wrap
    Wrap --> Model
    Model --> Out
```

**Available Steering Methods**

1. **Activation-Based Methods**
   - CAA (Contrastive Activation Addition): [steer/vector_generators/caa/caa.py:1-100]()
   - LM-Steer: [steer/vector_generators/lm_steer/]()
   - STA (Steering Target Atoms): [steer/vector_generators/sta/]()
   - RePS (Reference-free Preference Steering): [steer/vector_generators/reps/]()
   - SAE Feature Steering: [steer/vector_generators/sae_feature/]()

2. **Prompt-Based Methods**
   - Vector Prompt: [steer/vector_generators/vector_prompt/]()
   - Manual Prompts: [steer/vector_appliers/prompt/]()

All methods generate layer-wise steering vectors stored as PyTorch tensors, which are loaded and applied during inference through the `BlockOutputWrapper` system in [steer/models/model_wrapper.py:1-850]().

Sources: [README_2.md:68-99](), [steer/vector_generators/vector_generators.py:14-56](), [steer/vector_appliers/vector_applier.py:10-268](), [steer/models/model_wrapper.py:1-100]()

## Dataset Support

Both frameworks support extensive datasets for training and evaluation:

**Knowledge Editing Datasets**

| Dataset | Category | Size (test) | Description |
|---------|----------|-------------|-------------|
| CounterFact | Factual | 21,919 | Counterfactual facts |
| ZsRE | Q&A | 1,301 | Zero-shot relation extraction |
| WikiRecent | Factual | 1,266 | Recent knowledge (post-2022) |
| WikiBio | Factual | 1,392 | Biographical data |
| KnowEdit | Unified | 6 tasks | Comprehensive benchmark |
| SafeEdit | Safety | 80 | Detoxification data |
| AKEW | Unified | Various | Structured + unstructured |

Dataset loaders are registered in [easyeditor/dataset/]() and accessed via `DS_DICT` in dataset configuration files.

**Steering Datasets**

| Dataset | Purpose | Description |
|---------|---------|-------------|
| SST2 | Sentiment | Stanford Sentiment Treebank |
| Toxicity | Safety | Toxic/safe comment pairs |
| AxBench | Concepts | 500 concept pairs for steering |
| GSM | Math | Grade school math problems |
| MMLU | General | 57 subject areas |

Dataset configurations are defined in [hparams/Steer/dataset.md:1-72]() with flexible field mapping for custom datasets.

Sources: [README.md:343-430](), [README_2.md:380-436](), [hparams/Steer/dataset.md:1-72](), [easyeditor/dataset/]()

## Evaluation Systems

**Knowledge Editing Evaluation**

The evaluation system in [easyeditor/evaluate/evaluate.py:19-444]() computes four core metrics:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| **Reliability (Edit Success)** | Success rate of target modification | Exact match or generation-based scoring |
| **Generalization** | Success on rephrased inputs | Tested on paraphrases of edit prompt |
| **Locality** | Preservation of unrelated knowledge | Tested on unrelated inputs |
| **Portability** | Transfer to reasoning tasks | One-hop reasoning, subject replacement |

**Model Steering Evaluation**

The steering evaluation system in [steer/evaluate/evaluate.py:1-100]() uses three approaches:

1. **LLM-based**: GPT-4 judges concept relevance, instruction following, fluency
2. **Rule-based**: Perplexity (PPL), distinctness, n-gram entropy
3. **Classifier-based**: RoBERTa for sentiment/safety, Perspective API for toxicity

Evaluation is invoked via `evaluate.py --eval_methods ppl sentiment safety`.

Sources: [README.md:252-257](), [README_2.md:471-527](), [easyeditor/evaluate/evaluate.py:19-100](), [steer/evaluate/evaluate.py:1-100]()

## Specialized Capabilities

**Continuous Knowledge Editing**

EasyEdit supports two editing modes configured via `sequential_edit` parameter:

- **Single Editing**: Apply edits individually, reload weights between edits (`sequential_edit=False`)
- **Continuous Editing**: Apply sequential edits preserving previous changes (`sequential_edit=True`)

The WISE method ([easyeditor/models/wise/]()) is specifically designed for lifelong editing with:
- Dual parametric memory (main + side memory)
- Knowledge sharding (distinct parameter subspaces per edit)
- Memory routing (directs queries to appropriate memory)

**Multimodal Editing**

EasyEdit supports editing vision-language models through `MultimodalEditor` ([easyeditor/editors/multimodal_editor.py:1-100]()):

- Supported models: BLIP-2, MiniGPT-4, LLaVA, Qwen2-VL
- Editing methods: MEND, SERAC, IKE, LoRA, GRACE, WISE
- Tasks: Visual Question Answering (VQA), Image Captioning

**Safety Editing**

The `SafetyEditor` ([easyeditor/editors/safety_editor.py:1-100]()) detoxifies models using:

- DINM method: Locates toxic layers and neutralizes them
- SafeEdit dataset: Toxic/safe prompt pairs
- Evaluation: Defense rate against adversarial prompts

Sources: [README.md:167-217](), [README.md:115-138](), [easyeditor/editors/multimodal_editor.py:1-50](), [easyeditor/editors/safety_editor.py:1-50](), [easyeditor/models/wise/]()

## Framework Evolution

EasyEdit has evolved from focusing on knowledge editing (modifying model parameters) to supporting model steering through EasyEdit2 (controlling model behavior during inference).

```mermaid
graph LR
    subgraph EasyEdit ["EasyEdit (Knowledge Editing)"]
        KE1["Parameter Modification"]
        KE2["Memory-based Methods"]
        KE3["Locate-then-edit Methods"]
        KE4["Fine-tuning Methods"]
    end
    
    subgraph EasyEdit2 ["EasyEdit2 (Model Steering)"]
        E21["Real-time Inference Control"]
        E22["Activation-based Steering"]
        E23["Prompt-based Steering"]
        E24["Vector Application"]
    end
    
    EasyEdit --> EasyEdit2
```

This evolution represents a shift from permanent model editing to dynamic behavior control, offering more flexibility for different applications.

Sources: [README.md:30-32](). [README_2.md:47-52]().

---

