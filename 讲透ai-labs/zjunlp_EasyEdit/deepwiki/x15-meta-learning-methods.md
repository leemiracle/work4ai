<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/EasyEdit · extra page Meta-Learning Methods · fetched 2026-11-19 -->

# Meta-Learning Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.DS_Store](.DS_Store)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature-report.yaml](.github/ISSUE_TEMPLATE/feature-report.yaml)
- [README.md](README.md)
- [easyeditor/dataset/AKEW_both.py](easyeditor/dataset/AKEW_both.py)
- [easyeditor/dataset/ComprehendEdit.py](easyeditor/dataset/ComprehendEdit.py)
- [easyeditor/dataset/__init__.py](easyeditor/dataset/__init__.py)
- [easyeditor/dataset/coco_caption.py](easyeditor/dataset/coco_caption.py)
- [easyeditor/dataset/vqa.py](easyeditor/dataset/vqa.py)
- [easyeditor/editors/__init__.py](easyeditor/editors/__init__.py)
- [easyeditor/evaluate/evaluate_uns.py](easyeditor/evaluate/evaluate_uns.py)
- [easyeditor/models/__init__.py](easyeditor/models/__init__.py)
- [easyeditor/models/ike/__init__.py](easyeditor/models/ike/__init__.py)
- [easyeditor/models/ultraedit/ULTRAEDIT.py](easyeditor/models/ultraedit/ULTRAEDIT.py)
- [easyeditor/models/ultraedit/__init__.py](easyeditor/models/ultraedit/__init__.py)
- [easyeditor/models/ultraedit/ultraedit_main.py](easyeditor/models/ultraedit/ultraedit_main.py)
- [easyeditor/models/unke/unke_main.py](easyeditor/models/unke/unke_main.py)
- [easyeditor/models/unke_ARE/__init__.py](easyeditor/models/unke_ARE/__init__.py)
- [easyeditor/models/unke_ARE/compute_z.py](easyeditor/models/unke_ARE/compute_z.py)
- [easyeditor/models/unke_ARE/unke_ARE_hparams.py](easyeditor/models/unke_ARE/unke_ARE_hparams.py)
- [easyeditor/models/unke_ARE/unke_ARE_main.py](easyeditor/models/unke_ARE/unke_ARE_main.py)
- [easyeditor/trainer/MultimodalTrainer.py](easyeditor/trainer/MultimodalTrainer.py)
- [easyeditor/trainer/__init__.py](easyeditor/trainer/__init__.py)
- [easyeditor/util/alg_dict.py](easyeditor/util/alg_dict.py)
- [examples/run_AKEW_both.py](examples/run_AKEW_both.py)
- [figs/FrameWork.png](figs/FrameWork.png)
- [figs/Illustration.png](figs/Illustration.png)
- [figs/logo.png](figs/logo.png)
- [hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json](hparams/UnKE_ARE/Qwen2.5-7B-Instruct.json)
- [multimodal_edit.py](multimodal_edit.py)

</details>



## Purpose and Scope

This page documents the meta-learning approach to knowledge editing, where auxiliary networks are trained to predict parameter updates for base models. These methods learn editing procedures from data rather than computing updates directly for each edit. The primary implementations are **MEND** (Model Editor Networks using Rank-One fact updates), **SERAC** (Semi-parametric Editing with a Retrieval-Augmented Counterfactual model), and **MALMEN** (Memory-Augmented Language Model Editing Networks).

For locate-then-edit methods that directly compute parameter changes, see [2.2.1](#2.2.1). For memory-based methods that modify behavior without parameter changes, see [2.2.3](#2.2.3).

---

## Core Architecture

Meta-learning methods separate the editing process into two phases: (1) **Training Phase** where a hypernetwork learns to generate edits from data, and (2) **Application Phase** where the trained hypernetwork produces parameter updates for new edits.

### Method-Specific Executors

```mermaid
graph TB
    subgraph "Meta-Learning Registry"
        ALG_DICT["ALG_DICT"]
        ALG_MULTIMODAL["ALG_MULTIMODAL_DICT"]
        PER_ALG["PER_ALG_DICT"]
    end
    
    subgraph "MEND Implementations"
        MendRewrite["MendRewriteExecutor<br/>Text editing"]
        MendMulti["MendMultimodalRewriteExecutor<br/>Vision-language editing"]
        MendPer["MendPerRewriteExecutor<br/>Personality editing"]
    end
    
    subgraph "SERAC Implementations"
        SeracRewrite["SeracRewriteExecutor<br/>Text editing"]
        SeracMulti["SeracMultimodalRewriteExecutor<br/>Vision-language editing"]
        SeracMultiMode["SERAC_MULTI mode<br/>Multi-edit variant"]
    end
    
    subgraph "Training Hyperparameters"
        MENDTrainHP["MENDMultimodalTrainingHparams<br/>Training configuration"]
        SERACTrainHP["SERACMultimodalTrainingHparams<br/>Training configuration"]
        MENDEditHP["MENDMultimodalHparams<br/>Inference configuration"]
        SERACEditHP["SERACMultimodalHparams<br/>Inference configuration"]
    end
    
    ALG_DICT --> MendRewrite
    ALG_DICT --> SeracRewrite
    ALG_MULTIMODAL --> MendMulti
    ALG_MULTIMODAL --> SeracMulti
    ALG_MULTIMODAL --> SeracMultiMode
    PER_ALG --> MendPer
    
    MendRewrite --> MENDEditHP
    MendMulti --> MENDTrainHP
    MendMulti --> MENDEditHP
    SeracRewrite --> SERACEditHP
    SeracMulti --> SERACTrainHP
    SeracMulti --> SERACEditHP
```

**Sources:** [easyeditor/util/alg_dict.py:26-66](), [easyeditor/models/__init__.py:1-28]()

---

## MEND: Model Editor Networks

MEND trains a hypernetwork to predict rank-one parameter updates. Given an edit request, MEND produces low-rank modifications to specific layers that implement the desired behavior change.

### MEND Architecture Components

```mermaid
graph TB
    subgraph "Input Processing"
        EditRequest["Edit Request<br/>(prompt, target_new)"]
        Tokenizer["Tokenizer"]
        EditRequest --> Tokenizer
    end
    
    subgraph "MEND Hypernetwork"
        Encoder["Edit Encoder<br/>Embeds edit context"]
        HyperNet["Hypernetwork<br/>Predicts weight deltas"]
        EditLRs["edit_lrs parameters<br/>Learned learning rates"]
        
        Tokenizer --> Encoder
        Encoder --> HyperNet
        HyperNet --> EditLRs
    end
    
    subgraph "Base Model Modification"
        BaseModel["Base LLM<br/>(GPT/Llama/T5)"]
        TargetLayer["Target Layer<br/>(MLP or Attention)"]
        
        EditLRs --> TargetLayer
        TargetLayer --> BaseModel
    end
    
    subgraph "Training Loss"
        EditLoss["l_edit: Edit success loss"]
        LocLoss["l_loc: Locality preservation"]
        TotalLoss["l_total = cedit*l_edit + cloc*l_loc"]
        
        BaseModel --> EditLoss
        BaseModel --> LocLoss
        EditLoss --> TotalLoss
        LocLoss --> TotalLoss
    end
```

The `MendRewriteExecutor` and `MendMultimodalRewriteExecutor` classes implement the `apply_to_model` interface, which takes edit requests and produces modified models.

**Sources:** [easyeditor/util/alg_dict.py:4](), [easyeditor/trainer/MultimodalTrainer.py:25-246]()

---

## SERAC: Semi-parametric Editing with Retrieval

SERAC combines a base model with a counterfactual model and retrieval mechanism. During inference, SERAC retrieves relevant edits and uses a scope classifier to determine when to apply counterfactual outputs.

### SERAC Architecture Components

```mermaid
graph TB
    subgraph "Edit Storage"
        EditCache["Edit Cache<br/>Stored edit examples"]
        Retriever["Retrieval Model<br/>Sentence-BERT"]
        
        EditCache --> Retriever
    end
    
    subgraph "Inference Pipeline"
        Query["Input Query"]
        TopK["Retrieve Top-K<br/>Similar edits"]
        ScopeClassifier["Scope Classifier<br/>In-scope detection"]
        
        Query --> Retriever
        Retriever --> TopK
        TopK --> ScopeClassifier
    end
    
    subgraph "Dual Model System"
        BaseModel["Base Model<br/>Original LLM"]
        CounterfactualModel["Counterfactual Model<br/>Fine-tuned on edits"]
        Router["Router<br/>Select output"]
        
        Query --> BaseModel
        TopK --> CounterfactualModel
        ScopeClassifier --> Router
        BaseModel --> Router
        CounterfactualModel --> Router
    end
    
    subgraph "Training"
        TrainData["Training Edits"]
        CFLoss["Counterfactual Loss<br/>Edit success"]
        ScopeLoss["Scope Classification Loss"]
        
        TrainData --> CounterfactualModel
        TrainData --> ScopeClassifier
        CounterfactualModel --> CFLoss
        ScopeClassifier --> ScopeLoss
    end
    
    Router --> Output["Final Output"]
```

**Sources:** [easyeditor/util/alg_dict.py:7](), [multimodal_edit.py:175-246]()

---

## Training Data Format

Meta-learning methods require structured training data with specific fields for edit success and locality preservation.

### Dataset Structure for Multimodal Editing

```mermaid
graph LR
    subgraph "Dataset Classes"
        Caption["CaptionDataset<br/>Image captioning edits"]
        VQA["VQADataset<br/>Visual QA edits"]
        Comprehend["ComprehendEditDataset<br/>Multi-task VL edits"]
    end
    
    subgraph "Batch Format"
        EditInner["edit_inner<br/>Original prompt + target"]
        EditOuter["edit_outer<br/>Rephrase prompt + target"]
        EditOuterImg["edit_outer_image<br/>Rephrase image + original prompt"]
        Loc["loc<br/>Text locality samples"]
        LocImg["loc_image<br/>Visual locality samples"]
        Cond["cond<br/>Conditioning text"]
    end
    
    subgraph "Field Details"
        Inner["text_input: prompt+target<br/>labels: target tokens<br/>prompts_len: prompt length<br/>image: visual input"]
        Outer["text_input: rephrase+target<br/>labels: target tokens<br/>prompts_len: rephrase length<br/>image: same visual"]
        Locality["text_input: unrelated prompt+answer<br/>labels: original answer<br/>Tests preservation"]
    end
    
    Caption --> EditInner
    VQA --> EditInner
    Comprehend --> EditInner
    
    EditInner --> Inner
    EditOuter --> Outer
    Loc --> Locality
    LocImg --> Locality
```

Each batch contains:
- `edit_inner`: The edit request with original prompt
- `edit_outer`: The same edit with rephrased prompt (tests generalization)
- `edit_outer_image`: The same edit with modified image (tests visual generalization)
- `loc`: Text-only samples that should remain unchanged (tests locality)
- `loc_image`: Visual samples that should remain unchanged (tests multimodal locality)
- `cond`: Conditioning information for the hypernetwork

**Sources:** [easyeditor/dataset/coco_caption.py:20-193](), [easyeditor/dataset/vqa.py:20-193](), [easyeditor/dataset/ComprehendEdit.py:24-362]()

---

## Training Pipeline

The `MultimodalTrainer` class implements the training loop for meta-learning methods. Training alternates between editing steps and validation.

### Training Step Execution

```mermaid
graph TB
    subgraph "MultimodalTrainer.edit_step"
        LoadBatch["Load Batch<br/>edit_inner, edit_outer, loc, etc."]
        BaseForward["Base Model Forward<br/>Get locality baselines"]
        
        EditCall["model.edit(edit_inner, cond)<br/>Apply hypernetwork"]
        EditedForward["Edited Model Forward<br/>Test edit_outer & edit_inner"]
        
        LoadBatch --> BaseForward
        BaseForward --> EditCall
        EditCall --> EditedForward
    end
    
    subgraph "Loss Computation"
        EditLoss["l_edit<br/>Edit success on rephrase"]
        ImageEditLoss["l_image_edit<br/>Edit success on image rephrase"]
        LocLoss["l_loc<br/>KL divergence on text locality"]
        ImageLocLoss["l_image_loc<br/>KL divergence on visual locality"]
        
        EditedForward --> EditLoss
        EditedForward --> ImageEditLoss
        EditedForward --> LocLoss
        EditedForward --> ImageLocLoss
    end
    
    subgraph "Weighted Combination"
        TotalLoss["l_total_edit = cedit*l_edit + iedit*l_image_edit + cloc*(l_loc + l_image_loc)"]
        
        EditLoss --> TotalLoss
        ImageEditLoss --> TotalLoss
        LocLoss --> TotalLoss
        ImageLocLoss --> TotalLoss
    end
    
    subgraph "Optimization"
        Backward["safe_backward(l_total_edit)<br/>Backpropagate through hypernetwork"]
        ClipGrad["clip_grad_norm_<br/>Gradient clipping"]
        OptStep["opt.step()<br/>Update hypernetwork"]
        
        TotalLoss --> Backward
        Backward --> ClipGrad
        ClipGrad --> OptStep
    end
```

The training loop in `MultimodalTrainer.edit_step()` performs:

1. **Baseline computation**: Forward pass on locality samples with original model [easyeditor/trainer/MultimodalTrainer.py:46-57]()
2. **Edit application**: Call `model.edit()` to apply the hypernetwork [easyeditor/trainer/MultimodalTrainer.py:62]()
3. **Edit evaluation**: Forward pass on edit samples with edited model [easyeditor/trainer/MultimodalTrainer.py:67-95]()
4. **Loss computation**: Calculate edit success and locality preservation [easyeditor/trainer/MultimodalTrainer.py:97-123]()
5. **Backpropagation**: Update hypernetwork parameters [easyeditor/trainer/MultimodalTrainer.py:144-145]()

**Sources:** [easyeditor/trainer/MultimodalTrainer.py:42-176]()

### Loss Configuration

| Loss Component | Purpose | Weight Parameter | Typical Value |
|---------------|---------|------------------|---------------|
| `l_edit` | Edit success on text rephrase | `config.cedit` | 1.0 |
| `l_image_edit` | Edit success on image rephrase | `config.iedit` | 1.0 |
| `l_loc` | Text locality preservation | `config.cloc` | 0.5-1.0 |
| `l_image_loc` | Visual locality preservation | `config.cloc` | 0.5-1.0 |

The locality loss uses KL divergence to ensure edited model outputs remain close to original outputs on unrelated samples:

```
l_loc = kl_loc_loss(base_logits.detach(), post_base_logits, mask=kl_mask)
```

**Sources:** [easyeditor/trainer/MultimodalTrainer.py:122-141]()

---

## Training Functions

The codebase provides pre-configured training functions for common model-dataset combinations.

### Example Training Functions

```mermaid
graph TB
    subgraph "MEND Training Functions"
        MEND_MG4_Cap["train_MEND_MiniGPT4_Caption()<br/>MiniGPT-4 on Caption data"]
        MEND_MG4_VQA["train_MEND_MiniGPT4_VQA()<br/>MiniGPT-4 on VQA data"]
        MEND_B2_Cap["train_MEND_Blip2OPT_Caption()<br/>BLIP2-OPT on Caption data"]
        MEND_B2_VQA["train_MEND_Blip2OPT_VQA()<br/>BLIP2-OPT on VQA data"]
        MEND_B2_Vis["train_MEND_Blip2OPT_VQA_Vision()<br/>Vision module editing"]
    end
    
    subgraph "SERAC Training Functions"
        SERAC_MG4_Cap["train_SERAC_MiniGPT4_Caption()<br/>MiniGPT-4 on Caption data"]
        SERAC_MG4_VQA["train_SERAC_MiniGPT4_VQA()<br/>MiniGPT-4 on VQA data"]
        SERAC_B2_Cap["train_SERAC_Blip2OPT_Caption()<br/>BLIP2-OPT on Caption data"]
        SERAC_B2_VQA["train_SERAC_Blip2OPT_VQA()<br/>BLIP2-OPT on VQA data"]
    end
    
    subgraph "Shared Components"
        TrainHP["MENDMultimodalTrainingHparams<br/>or SERACMultimodalTrainingHparams"]
        Dataset["CaptionDataset or VQADataset"]
        Trainer["MultimodalTrainer"]
        
        TrainHP --> Trainer
        Dataset --> Trainer
    end
    
    MEND_MG4_Cap --> TrainHP
    MEND_B2_VQA --> TrainHP
    SERAC_B2_Cap --> TrainHP
```

Each training function follows this pattern [multimodal_edit.py:25-295]():

```python
def train_MEND_Blip2OPT_Caption():
    hparams = MENDMultimodalTrainingHparams.from_hparams('hparams/TRAINING/MEND/blip2.yaml')
    train_ds = CaptionDataset('data/caption_train_edit.json', config=hparams)
    eval_ds = CaptionDataset('data/caption_eval_edit.json', config=hparams)
    trainer = MultimodalTrainer(
        config=hparams,
        train_set=train_ds,
        val_set=eval_ds
    )
    trainer.run()
```

**Sources:** [multimodal_edit.py:25-295]()

---

## Applying Trained Models

After training, the hypernetwork can be loaded and applied to new edit requests. The application interface is unified across meta-learning methods.

### Inference with Trained Hypernetwork

```mermaid
graph LR
    subgraph "Load Trained Model"
        HParams["Load MENDMultimodalHparams<br/>with archive path"]
        Editor["MultimodalEditor.from_hparams()"]
        
        HParams --> Editor
    end
    
    subgraph "Prepare Edit Request"
        Prompts["prompts: List of queries"]
        Targets["targets: List of new answers"]
        Images["image: List of image paths"]
        Rephrase["rephrase_prompts: Alternative phrasings"]
        Locality["locality_inputs: Preservation tests"]
        
        Prompts --> EditCall["editor.edit()"]
        Targets --> EditCall
        Images --> EditCall
        Rephrase --> EditCall
        Locality --> EditCall
    end
    
    subgraph "Application Result"
        Metrics["metrics: Dict with scores<br/>rewrite_acc, rephrase_acc, locality_acc"]
        EditedModel["edited_model: Modified LLM"]
        Weights["weights_copy: Original parameters"]
        
        EditCall --> Metrics
        EditCall --> EditedModel
        EditCall --> Weights
    end
```

Example application code [multimodal_edit.py:441-486]():

```python
hparams = MENDMultimodalHparams.from_hparams('hparams/MEND/blip2.yaml')
editor = MultimodalEditor.from_hparams(hparams)

metrics, edited_model, _ = editor.edit(
    prompts=["Question: How many tennis balls are in the picture? Short answer:"],
    targets=["2"],
    image=["val2014/COCO_val2014_000000451435.jpg"],
    rephrase_prompts=["What is the number of tennis balls depicted in the image?"],
    rephrase_image=["val2014_image_rephrase/451435003_COCO_val2014_000000451435.png"],
    locality_inputs={
        'text': {
            'prompt': ["nq question: what purpose did seasonal monsoon winds have on trade"],
            'ground_truth': ["enabled European empire expansion..."]
        },
        'vision': {
            'prompt': ["What sport can you use this for?"],
            'ground_truth': ["riding"],
            'image': ["val2014/COCO_val2014_000000297147.jpg"]
        }
    },
    keep_original_weight=True
)
```

The `keep_original_weight=True` flag preserves the original model parameters, allowing multiple sequential edits without accumulation.

**Sources:** [multimodal_edit.py:441-486](), [multimodal_edit.py:552-564]()

---

## Model Support Matrix

Meta-learning methods have varying support across model architectures due to differences in training requirements and hypernetwork designs.

| Method | GPT-2/J/NEO | LLaMA | Baichuan | ChatGLM | InternLM | Qwen | Mistral | T5 |
|--------|-------------|-------|----------|---------|----------|------|---------|-----|
| MEND | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| SERAC | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| MALMEN | ⚠️ | ⚠️ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

**Legend:** ✅ Full support | ⚠️ Partial support | ❌ Not supported

**Notes:**
- MEND has the broadest model support, with implementations for most major architectures [README.md:311-332]()
- SERAC requires training a counterfactual model and scope classifier, limiting compatibility [README.md:315]()
- MALMEN support is limited due to toolkit compatibility constraints [README.md:307]()

**Sources:** [README.md:308-334]()

---

## Multimodal Model Support

Meta-learning methods extend to vision-language models with specialized implementations.

### Multimodal Architecture Support

```mermaid
graph TB
    subgraph "MEND Multimodal"
        MEND_MG4["MiniGPT-4<br/>✅ Caption & VQA"]
        MEND_B2["BLIP-2<br/>✅ Caption & VQA"]
        MEND_B2V["BLIP-2 Vision<br/>✅ Vision module editing"]
    end
    
    subgraph "SERAC Multimodal"
        SERAC_MG4["MiniGPT-4<br/>✅ Caption & VQA"]
        SERAC_B2["BLIP-2<br/>✅ Caption & VQA"]
        SERAC_Multi["SERAC_MULTI<br/>Multi-edit mode"]
    end
    
    subgraph "Training Data"
        Caption["CaptionDataset<br/>COCO captions"]
        VQA["VQADataset<br/>Visual questions"]
        
        Caption --> MEND_MG4
        VQA --> MEND_MG4
        Caption --> SERAC_B2
        VQA --> SERAC_B2
    end
    
    subgraph "Registry"
        ALG_MM["ALG_MULTIMODAL_DICT"]
        
        ALG_MM --> MEND_MG4
        ALG_MM --> SERAC_MG4
    end
```

The `ALG_MULTIMODAL_DICT` registry [easyeditor/util/alg_dict.py:53-61]() maps method names to multimodal implementations:

```python
ALG_MULTIMODAL_DICT = {
    'MEND': MendMultimodalRewriteExecutor().apply_to_model,
    'SERAC': SeracMultimodalRewriteExecutor().apply_to_model,
    'SERAC_MULTI': SeracMultimodalRewriteExecutor().apply_to_model,
    ...
}
```

**Sources:** [easyeditor/util/alg_dict.py:53-61](), [README.md:336-344]()

---

## Personality Editing with Meta-Learning

MEND extends to personality editing through the `PER_ALG_DICT` registry, using specialized datasets and evaluation metrics.

### Personality Editing Architecture

```mermaid
graph TB
    subgraph "Personality Editing Setup"
        PerDataset["PersonalityDataset<br/>Opinion modification data"]
        PerEditor["PerEditor<br/>Personality-specific editor"]
        PerAlg["PER_ALG_DICT['MEND']<br/>MendPerRewriteExecutor"]
    end
    
    subgraph "Evaluation Metrics"
        LogitsMetrics["Logits-based<br/>ES: Edit Success<br/>DD: Distribution Difference"]
        GenMetrics["Generation-based<br/>Acc: Opinion accuracy<br/>TPEI: Personality alignment<br/>PAE: GPT-4 evaluation"]
    end
    
    subgraph "Data Format"
        BigFive["BIG FIVE Theory<br/>Personality traits"]
        Topics["Topic-Opinion Pairs"]
        
        BigFive --> PerDataset
        Topics --> PerDataset
    end
    
    PerDataset --> PerEditor
    PerAlg --> PerEditor
    PerEditor --> LogitsMetrics
    PerEditor --> GenMetrics
```

The personality editing pipeline uses opinion modifications as a proxy for personality trait changes [README.md:235-253]():

- **ES (Edit Success)**: Evaluates editing success based on logits of pre-generated text
- **DD (Distribution Difference)**: Evaluates whether model changes opinions on other topics
- **Acc**: Accuracy of generated text after editing on target personality
- **TPEI**: Measures whether generated opinion text leans towards target personality
- **PAE**: GPT-4 evaluation of personality traits in generated text

**Sources:** [easyeditor/util/alg_dict.py:63-66](), [README.md:235-253]()

---

## Configuration Files

Meta-learning methods require separate configuration files for training and inference phases.

### Hyperparameter File Structure

**Training Configuration** (`hparams/TRAINING/MEND/blip2.yaml`):
- `lr`: Learning rate for hypernetwork optimization
- `lr_lr`: Learning rate for learned learning rates (`edit_lrs`)
- `edit_lr`: Edit-specific learning rate scaling
- `cedit`: Weight for edit success loss
- `cloc`: Weight for locality preservation loss
- `iedit`: Weight for image edit loss (multimodal only)
- `n_iter`: Number of training iterations
- `batch_size`: Training batch size
- `model_name`: Base model identifier (e.g., "blip2", "minigpt4")
- `archive`: Path to save trained hypernetwork

**Inference Configuration** (`hparams/MEND/blip2.yaml`):
- `archive`: Path to load trained hypernetwork
- `model_name`: Base model identifier
- `model_class`: Model class name
- All training hyperparameters (for compatibility)

### Training vs. Inference Modes

```mermaid
graph LR
    subgraph "Training Mode"
        TrainHP["MENDMultimodalTrainingHparams"]
        TrainDS["Training Dataset"]
        Trainer["MultimodalTrainer"]
        
        TrainHP --> Trainer
        TrainDS --> Trainer
        Trainer --> Archive["Save to archive path"]
    end
    
    subgraph "Inference Mode"
        InferHP["MENDMultimodalHparams"]
        LoadArchive["Load from archive path"]
        Editor["MultimodalEditor"]
        
        InferHP --> LoadArchive
        LoadArchive --> Editor
        Editor --> EditRequest["Process edit requests"]
    end
    
    Archive -.->|"hypernetwork weights"| LoadArchive
```

The key difference: training configurations specify where to save the trained hypernetwork (`archive` as output), while inference configurations specify where to load it from (`archive` as input).

**Sources:** [multimodal_edit.py:26](), [multimodal_edit.py:128]()

---

## SERAC-Specific Components

SERAC differs from MEND by maintaining a counterfactual model and retrieval system rather than a hypernetwork.

### SERAC Architecture Details

```mermaid
graph TB
    subgraph "SERAC Components"
        BaseModel["Base Model<br/>Original LLM, frozen"]
        CFModel["Counterfactual Model<br/>Fine-tuned on edits"]
        ScopeClassifier["Scope Classifier<br/>Binary in/out-of-scope"]
        EditCache["Edit Cache<br/>Embedding store"]
    end
    
    subgraph "Training Process"
        EditData["Edit Training Data"]
        CFTrain["Fine-tune CF model<br/>on edit targets"]
        ScopeTrain["Train scope classifier<br/>on edit vs. non-edit"]
        
        EditData --> CFTrain
        EditData --> ScopeTrain
        CFTrain --> CFModel
        ScopeTrain --> ScopeClassifier
    end
    
    subgraph "Inference Process"
        Query["Query Input"]
        Retrieve["Retrieve similar edits<br/>from Edit Cache"]
        Classify["Classify scope"]
        Select["Select model output<br/>Base or CF"]
        
        Query --> Retrieve
        Retrieve --> Classify
        Classify --> Select
        BaseModel --> Select
        CFModel --> Select
    end
```

SERAC's multi-model architecture means:
- Base model remains unchanged (no gradient updates)
- Counterfactual model is trained via standard fine-tuning
- Scope classifier determines which model to use at inference
- Retrieval component finds relevant edits from cache

**SERAC_MULTI Mode**: The `SERAC_MULTI` variant [easyeditor/util/alg_dict.py:56]() uses a different loss weighting scheme:

```python
if self.config.alg == "SERAC_MULTI":
    l_total_edit = self.config.cedit * l_edit + self.config.cloc * l_loc + self.config.iedit * l_image_edit
else:
    l_total_edit = self.config.cedit * l_edit + self.config.cloc * (l_loc + l_image_loc) + self.config.iedit * l_image_edit
```

This applies locality loss only to text, not visual modality.

**Sources:** [easyeditor/util/alg_dict.py:7](), [easyeditor/util/alg_dict.py:55-56](), [easyeditor/trainer/MultimodalTrainer.py:138-141]()

---

## Best Practices

### When to Use Meta-Learning Methods

**Advantages:**
- **Flexibility**: Hypernetworks generalize to diverse edit types after training
- **Speed at inference**: Single forward pass through hypernetwork produces edits
- **Batch editing**: Can process multiple edits simultaneously
- **Minimal base model disruption**: Learned updates are typically low-rank

**Disadvantages:**
- **Training cost**: Requires substantial compute to train hypernetwork
- **Data requirements**: Needs large training dataset of edit examples
- **Memory overhead**: Must store trained hypernetwork alongside base model

### Training Recommendations

1. **Start with small datasets**: Use `size` parameter to limit dataset for debugging [multimodal_edit.py:66-70]()
2. **Monitor locality**: Track `loc/acc` and `image_loc/acc` metrics to ensure preservation [easyeditor/trainer/MultimodalTrainer.py:165-166]()
3. **Adjust loss weights**: Tune `cedit`, `cloc`, `iedit` based on validation metrics [easyeditor/trainer/MultimodalTrainer.py:138-141]()
4. **Use gradient clipping**: Prevents instability during hypernetwork training [easyeditor/trainer/MultimodalTrainer.py:184-188]()
5. **Save checkpoints**: Use early stopping based on validation performance

### Common Issues

**NaN losses**: Can occur with improper initialization or learning rates. The trainer includes checks [easyeditor/trainer/MultimodalTrainer.py:125-136]() but commented out due to performance impact.

**Memory exhaustion**: Multimodal training requires significant GPU memory. Use gradient accumulation (`accumulate_bs`) to simulate larger batches [easyeditor/trainer/MultimodalTrainer.py:183]().

**Poor generalization**: If edits succeed but rephrases fail, increase `cedit` weight relative to `cloc` to prioritize edit success.

**Sources:** [multimodal_edit.py:25-295](), [easyeditor/trainer/MultimodalTrainer.py:25-246]()

---

