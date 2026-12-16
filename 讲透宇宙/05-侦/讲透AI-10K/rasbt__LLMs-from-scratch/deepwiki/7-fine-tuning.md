<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 7 Fine-tuning · fetched 2026-11-19 -->

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch02/README.md](ch02/README.md)
- [ch03/03_understanding-buffers/README.md](ch03/03_understanding-buffers/README.md)
- [ch03/03_understanding-buffers/understanding-buffers.ipynb](ch03/03_understanding-buffers/understanding-buffers.ipynb)
- [ch03/README.md](ch03/README.md)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch06/README.md](ch06/README.md)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)
- [ch07/README.md](ch07/README.md)

</details>





## Purpose and Scope

This page documents the fine-tuning workflows implemented in the repository, covering the process of adapting pretrained LLMs to specific tasks. Fine-tuning builds upon the pretraining foundation (see [Training Pipeline](#6)) to specialize models for classification tasks, instruction-following, and alignment with user preferences.

The repository implements four distinct fine-tuning approaches:

1. **Classification Fine-tuning** (Chapter 6): Adapting models for binary or multi-class classification tasks like spam detection or sentiment analysis
2. **Instruction Fine-tuning** (Chapter 7): Teaching models to follow instructions and engage in conversational interactions
3. **Parameter-Efficient Fine-tuning with LoRA** (Appendix E): Memory-efficient adaptation using Low-Rank Adaptation
4. **Preference Optimization with DPO** (Chapter 7): Aligning model outputs with user preferences without requiring a separate reward model

For architectural details of the models being fine-tuned, see [Model Architectures](#5). For training optimization techniques (learning rate schedules, gradient clipping), see [Training Pipeline](#6).

---

## Fine-tuning Workflow Overview

The following diagram illustrates the common workflow pattern across all fine-tuning approaches:

```mermaid
graph TB
    subgraph "1. Data Preparation"
        Raw[Raw Dataset<br/>CSV/JSON]
        Split[Train/Val/Test Split]
        Format[Task-Specific Formatting]
        Raw --> Split
        Split --> Format
    end
    
    subgraph "2. Dataset Classes"
        SpamDS[SpamDataset<br/>ch06]
        InstDS[InstructionDataset<br/>ch07]
        PrefDS[PreferenceDataset<br/>DPO]
        Format --> SpamDS
        Format --> InstDS
        Format --> PrefDS
    end
    
    subgraph "3. Model Preparation"
        LoadPre[Load Pretrained Model<br/>GPTModel]
        ModHead{Modify Architecture?}
        ClassHead[Replace out_head<br/>for Classification]
        KeepArch[Keep Architecture<br/>for Instruction/DPO]
        AddLoRA[Add LoRALayer<br/>if using LoRA]
        
        LoadPre --> ModHead
        ModHead -->|Classification| ClassHead
        ModHead -->|Instruction/DPO| KeepArch
        ClassHead --> AddLoRA
        KeepArch --> AddLoRA
    end
    
    subgraph "4. Layer Selection"
        Freeze{Freezing Strategy?}
        LastBlock[trainable: last_block]
        LastTwo[trainable: last_two_blocks]
        AllLayers[trainable: all]
        OnlyLoRA[trainable: lora only]
        
        AddLoRA --> Freeze
        Freeze --> LastBlock
        Freeze --> LastTwo
        Freeze --> AllLayers
        Freeze --> OnlyLoRA
    end
    
    subgraph "5. Training"
        Train[train_classifier_simple<br/>or train_model_simple]
        Loss{Loss Function}
        CELoss[CrossEntropyLoss<br/>Classification]
        NextToken[Next-token Prediction<br/>Instruction]
        DPOLoss[compute_dpo_loss<br/>Preference]
        
        LastBlock --> Train
        LastTwo --> Train
        AllLayers --> Train
        OnlyLoRA --> Train
        Train --> Loss
        Loss --> CELoss
        Loss --> NextToken
        Loss --> DPOLoss
    end
    
    subgraph "6. Evaluation"
        Eval[calc_accuracy_loader<br/>or ollama_generate]
        Metrics[Accuracy/Loss/Qualitative]
        Eval --> Metrics
    end
    
    SpamDS --> Train
    InstDS --> Train
    PrefDS --> Train
    
    CELoss --> Eval
    NextToken --> Eval
    DPOLoss --> Eval
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb](), [ch07/01_main-chapter-code/ch07.ipynb](), [appendix-E/01_main-chapter-code/appendix-E.ipynb](), [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

## Classification Fine-tuning

Classification fine-tuning adapts a pretrained GPT model to predict discrete class labels instead of generating text. This is implemented in Chapter 6 using spam detection and sentiment analysis as examples. For details, see [Classification Fine-tuning](#7.1).

### Dataset Preparation

The classification workflow uses the `SpamDataset` class to prepare labeled text data:

```mermaid
graph LR
    subgraph "Data Loading"
        CSV[CSV File<br/>Label,Text columns]
        Balance[create_balanced_dataset<br/>undersample majority]
        SplitData[random_split<br/>70/10/20 train/val/test]
    end
    
    subgraph "SpamDataset Processing"
        Init[__init__<br/>tokenize all texts]
        MaxLen{max_length?}
        FindMax[_longest_encoded_length<br/>find longest in dataset]
        UseMax[use provided max_length]
        Pad[Pad with pad_token_id=50256<br/>to max_length]
        
        Init --> MaxLen
        MaxLen -->|None| FindMax
        MaxLen -->|Provided| UseMax
        FindMax --> Pad
        UseMax --> Pad
    end
    
    subgraph "DataLoader"
        Batch[batch_size=8<br/>shuffle=True]
        Output[Tensors shape:<br/>batch x max_length]
    end
    
    CSV --> Balance
    Balance --> SplitData
    SplitData --> Init
    Pad --> Batch
    Batch --> Output
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:769-826](), [appendix-E/01_main-chapter-code/previous_chapters.py:314-362]()

**Key Implementation Details:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `SpamDataset` | [ch06/01_main-chapter-code/ch06.ipynb:769-826]() | Custom Dataset that pre-tokenizes and pads text to uniform length |
| `create_balanced_dataset` | [ch06/01_main-chapter-code/ch06.ipynb:499-514]() | Undersamples majority class to balance dataset |
| `random_split` | [ch06/01_main-chapter-code/ch06.ipynb:676-696]() | Splits into train/validation/test sets |
| Padding token | `<\|endoftext\|>` (ID: 50256) | Used to pad sequences to equal length |

### Model Architecture Modifications

For classification, the pretrained `GPTModel` output head is replaced:

```mermaid
graph TB
    subgraph "Original GPTModel"
        Emb1[tok_emb + pos_emb]
        Blocks1[TransformerBlocks<br/>12 layers]
        Norm1[final_norm]
        OutHead1[out_head<br/>Linear emb_dim → vocab_size<br/>50257 classes]
        
        Emb1 --> Blocks1
        Blocks1 --> Norm1
        Norm1 --> OutHead1
    end
    
    subgraph "Modified for Classification"
        Emb2[tok_emb + pos_emb]
        Blocks2[TransformerBlocks<br/>12 layers]
        Norm2[final_norm]
        OutHead2[out_head<br/>Linear emb_dim → num_classes<br/>e.g. 2 for binary]
        Select[Select token position<br/>default: last token -1]
        
        Emb2 --> Blocks2
        Blocks2 --> Norm2
        Norm2 --> Select
        Select --> OutHead2
    end
    
    Replace[model.out_head = nn.Linear<br/>emb_dim, num_classes]
    
    OutHead1 -.->|replace| Replace
    Replace -.-> OutHead2
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:991-1007]()

The modification is performed by:

```python
# Replace output layer for classification
model.out_head = torch.nn.Linear(
    in_features=BASE_CONFIG["emb_dim"], 
    out_features=num_classes
)
```

**Token Position Selection:**

The model extracts embeddings at a specific token position for classification. The default is the last token position:

| Position | Performance | Notes |
|----------|-------------|-------|
| Last token (`-1`) | 95-99% accuracy | Default; benefits from causal attention seeing all context |
| First token (`0`) | 75-80% accuracy | Lower performance due to limited context visibility |
| Last non-padding | 98-99% accuracy | Optimal for variable-length inputs |
| Pooled embeddings | 96-97% accuracy | Average all token embeddings into selected position |

Sources: [ch06/02_bonus_additional-experiments/README.md:1-77]()

### Layer Freezing Strategies

Layer freezing controls which parameters are updated during training:

```mermaid
graph TB
    subgraph "Freezing Strategies"
        All[all<br/>Train all layers]
        LastBlock[last_block<br/>Train only final TransformerBlock]
        LastTwo[last_two_blocks<br/>Train final 2 TransformerBlocks]
        LastLayer[last_layer<br/>Train only final LayerNorm + out_head]
    end
    
    subgraph "GPTModel Architecture"
        TokEmb[tok_emb<br/>FROZEN in all strategies]
        PosEmb[pos_emb<br/>FROZEN in all strategies]
        Block0[trf_blocks 0<br/>FROZEN except all]
        Block10[trf_blocks 10<br/>FROZEN except all, last_two_blocks]
        Block11[trf_blocks 11<br/>TRAINABLE in last_block, last_two_blocks, all]
        FinalNorm[final_norm<br/>TRAINABLE in last_layer and above]
        OutHead[out_head<br/>ALWAYS TRAINABLE]
    end
    
    LastLayer -.-> FinalNorm
    LastLayer -.-> OutHead
    
    LastBlock -.-> Block11
    LastBlock -.-> FinalNorm
    LastBlock -.-> OutHead
    
    LastTwo -.-> Block10
    LastTwo -.-> Block11
    LastTwo -.-> FinalNorm
    LastTwo -.-> OutHead
    
    All -.-> TokEmb
    All -.-> PosEmb
    All -.-> Block0
    All -.-> Block10
    All -.-> Block11
    All -.-> FinalNorm
    All -.-> OutHead
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1099-1205]()

**Performance Comparison (GPT-2 Small 124M on spam dataset):**

| Strategy | Trainable | Train Acc | Val Acc | Test Acc | Time |
|----------|-----------|-----------|---------|----------|------|
| `last_layer` | Final norm + out_head | 78.65% | 79.87% | 72.00% | 0.25 min |
| `last_block` | Final TransformerBlock | 96.63% | 99.33% | 95.00% | 0.28 min |
| `last_two_blocks` | Final 2 blocks | 98.85% | 98.66% | 98.33% | 0.33 min |
| `all` | All layers | 99.62% | 96.64% | 96.67% | 0.69 min |

Sources: [ch06/02_bonus_additional-experiments/README.md:12-33]()

### Training Loop

The classification training function is `train_classifier_simple`:

```mermaid
graph TB
    Start[train_classifier_simple] --> Setup[Setup optimizer, device, tracking]
    Setup --> EpochLoop{For each epoch}
    
    EpochLoop --> TrainMode[model.train]
    TrainMode --> BatchLoop{For each batch}
    
    BatchLoop --> Forward[logits = model input_batch]
    Forward --> SelectToken[logits = logits :, -1, :]
    SelectToken --> CalcLoss[loss = cross_entropy<br/>logits, target_batch]
    CalcLoss --> Backward[loss.backward]
    Backward --> OptStep[optimizer.step<br/>optimizer.zero_grad]
    OptStep --> BatchLoop
    
    BatchLoop -->|Done| EvalMode[model.eval]
    EvalMode --> CalcTrainAcc[calc_accuracy_loader<br/>train_loader]
    CalcTrainAcc --> CalcValAcc[calc_accuracy_loader<br/>val_loader]
    CalcValAcc --> TrackMetrics[Track losses, accuracies]
    TrackMetrics --> EpochLoop
    
    EpochLoop -->|Done| Return[Return train_losses,<br/>val_losses,<br/>train_accs, val_accs,<br/>examples_seen]
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1340-1423]()

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `train_classifier_simple` | [ch06/01_main-chapter-code/ch06.ipynb:1340-1423]() | Main training loop for classification |
| `calc_loss_batch` | [ch06/01_main-chapter-code/ch06.ipynb:1258-1264]() | Computes cross-entropy loss for a batch |
| `calc_accuracy_loader` | [ch06/01_main-chapter-code/ch06.ipynb:1302-1329]() | Evaluates accuracy on entire dataloader |

---

## Instruction Fine-tuning

Instruction fine-tuning teaches the model to follow instructions and generate appropriate responses. This uses the Alpaca-style prompt format and specialized data handling. For details, see [Instruction Fine-tuning](#7.2).

### Dataset Format and Preparation

Instruction datasets contain three fields per entry:

```mermaid
graph TB
    subgraph "Dataset Entry Structure"
        Entry["JSON Entry"]
        Instr["instruction:<br/>Task description"]
        Input["input:<br/>Optional context<br/>can be empty"]
        Output["output:<br/>Desired response"]
        
        Entry --> Instr
        Entry --> Input
        Entry --> Output
    end
    
    subgraph "Alpaca Format Conversion"
        Format[format_input]
        Template["Below is an instruction...<br/><br/>### Instruction:<br/>instruction<br/><br/>### Input:<br/>input if present"]
        Response["<br/><br/>### Response:<br/>output"]
        FullText[Full training text]
        
        Instr --> Format
        Input --> Format
        Format --> Template
        Output --> Response
        Template --> FullText
        Response --> FullText
    end
    
    subgraph "Tokenization"
        Tokenize[tokenizer.encode]
        TokenIDs[Token ID sequence]
        
        FullText --> Tokenize
        Tokenize --> TokenIDs
    end
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:340-438]()

**Example Formatted Entry:**

```
Below is an instruction that describes a task. Write a response that appropriately completes the request.

### Instruction:
Identify the correct spelling of the following word.

### Input:
Ocassion

### Response:
The correct spelling is 'Occasion.'
```

### InstructionDataset Class

The `InstructionDataset` pre-tokenizes all entries during initialization:

```mermaid
graph TB
    subgraph "InstructionDataset"
        Init["__init__<br/>data, tokenizer"]
        Loop{For each entry}
        FormatInp[instruction_plus_input =<br/>format_input entry]
        FormatResp["response_text =<br/>'### Response:' + output"]
        Concat[full_text =<br/>instruction_plus_input +<br/>response_text]
        Encode[encoded_texts.append<br/>tokenizer.encode full_text]
        
        Init --> Loop
        Loop --> FormatInp
        FormatInp --> FormatResp
        FormatResp --> Concat
        Concat --> Encode
        Encode --> Loop
    end
    
    subgraph "Access"
        GetItem["__getitem__ index"]
        Return[Return encoded_texts index]
        
        GetItem --> Return
    end
    
    Loop -->|Done| GetItem
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:555-573]()

### Custom Collate Function for Variable-Length Batching

Unlike classification (which pads all sequences to dataset max length), instruction fine-tuning uses a custom collate function that pads each batch to its own max length:

```mermaid
graph TB
    subgraph "custom_collate_fn"
        Batch[Input: batch of<br/>variable-length sequences]
        FindMax["batch_max_length =<br/>max len item + 1<br/>for item in batch"]
        
        Loop{For each item}
        Copy[new_item = item.copy]
        AddEOT["new_item += pad_token_id<br/>|endoftext| token"]
        PadSeq["padded = new_item +<br/> pad_token_id * remaining"]
        CreateInput["inputs = padded :-1"]
        CreateTarget["targets = padded 1:"]
        MaskPrompt{allow_prompt_mask?}
        ApplyMask["mask = find_mask_positions<br/>set prompt tokens to -100"]
        
        Batch --> FindMax
        FindMax --> Loop
        Loop --> Copy
        Copy --> AddEOT
        AddEOT --> PadSeq
        PadSeq --> CreateInput
        PadSeq --> CreateTarget
        CreateInput --> MaskPrompt
        CreateTarget --> MaskPrompt
        MaskPrompt -->|Yes| ApplyMask
        MaskPrompt -->|No| Stack
        ApplyMask --> Stack
        
        Stack[Stack into tensors]
        Stack --> Loop
    end
    
    Loop -->|Done| Output["Return inputs_tensor,<br/>targets_tensor"]
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:645-733]()

**Key Features:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Batch-level padding | Each batch padded to its own max length | Memory efficiency - no global padding |
| Prompt masking | Set prompt tokens to `-100` in targets | Loss computed only on response tokens |
| Input/target shift | `inputs = padded[:-1]`, `targets = padded[1:]` | Next-token prediction objective |

The `custom_collate_fn` can mask prompt tokens so the loss is only computed on the response:

```mermaid
graph LR
    subgraph "Without Prompt Masking"
        Full["Full sequence:<br/>PROMPT + RESPONSE"]
        LossFull[Loss computed on<br/>all tokens]
        Full --> LossFull
    end
    
    subgraph "With Prompt Masking"
        Prompt["Prompt tokens:<br/>masked with -100"]
        Response["Response tokens:<br/>kept as-is"]
        LossResp[Loss computed only<br/>on response tokens]
        
        Prompt --> LossResp
        Response --> LossResp
    end
```

Sources: [ch07/01_main-chapter-code/ch07.ipynb:755-836]()

### Training Process

Instruction fine-tuning uses the same `train_model_simple` function as pretraining but with instruction-formatted data:

**Differences from Classification:**

| Aspect | Classification | Instruction |
|--------|---------------|-------------|
| Output head | Replaced with `Linear(emb_dim, num_classes)` | Original `Linear(emb_dim, vocab_size)` |
| Loss calculation | Token at position `-1` only | All tokens (or response tokens if masked) |
| Target | Class label | Next token in sequence |
| Objective | Predict class | Generate coherent text |

Sources: [ch07/01_main-chapter-code/ch07.ipynb:1047-1257](), [ch05/01_main-chapter-code/ch05.ipynb:1317-1513]()

---

## Parameter-Efficient Fine-tuning with LoRA

Low-Rank Adaptation (LoRA) enables fine-tuning large models by training only small adapter matrices instead of all parameters. For details, see [Parameter-Efficient Fine-tuning (LoRA)](#7.3).

### LoRA Concept

LoRA approximates weight updates using low-rank decomposition:

```mermaid
graph TB
    subgraph "Full Fine-tuning"
        W1["Pretrained weight W<br/>d_in × d_out"]
        Delta1["Weight update ΔW<br/>d_in × d_out"]
        Update1["W_updated = W + ΔW"]
        
        W1 --> Update1
        Delta1 --> Update1
    end
    
    subgraph "LoRA Fine-tuning"
        W2["Pretrained weight W<br/>d_in × d_out<br/>FROZEN"]
        A["Matrix A<br/>d_in × rank<br/>TRAINABLE"]
        B["Matrix B<br/>rank × d_out<br/>TRAINABLE"]
        AB["ΔW ≈ A × B"]
        Update2["W_updated = W + α/r × AB"]
        
        A --> AB
        B --> AB
        W2 --> Update2
        AB --> Update2
    end
    
    subgraph "Forward Pass"
        X[Input x]
        PathOrig["x W<br/>original path"]
        PathLoRA["x A B<br/>LoRA path"]
        Sum["+"]
        Out["Output:<br/>x W + α/r × x A B"]
        
        X --> PathOrig
        X --> PathLoRA
        PathOrig --> Sum
        PathLoRA --> Sum
        Sum --> Out
    end
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:103-147]()

**Key Parameters:**

| Parameter | Typical Value | Purpose |
|-----------|---------------|---------|
| `rank` | 4-32 | Dimension of low-rank matrices; lower = fewer parameters |
| `alpha` | 8-32 | Scaling factor; controls magnitude of LoRA contribution |
| `alpha/rank` ratio | Often 1.0-2.0 | Effective learning rate for LoRA layers |

### Implementation Classes

```mermaid
graph TB
    subgraph "LoRALayer"
        Init1["__init__<br/>in_dim, out_dim, rank, alpha"]
        A1["self.A = Parameter<br/>shape: in_dim, rank<br/>init: kaiming_uniform"]
        B1["self.B = Parameter<br/>shape: rank, out_dim<br/>init: zeros"]
        Fwd1["forward x<br/>return alpha/rank × x @ A @ B"]
        
        Init1 --> A1
        Init1 --> B1
        A1 --> Fwd1
        B1 --> Fwd1
    end
    
    subgraph "LinearWithLoRA"
        Init2["__init__<br/>linear, rank, alpha"]
        Orig["self.linear = linear<br/>FROZEN"]
        LoRA["self.lora = LoRALayer<br/>TRAINABLE"]
        Fwd2["forward x<br/>return linear x + lora x"]
        
        Init2 --> Orig
        Init2 --> LoRA
        Orig --> Fwd2
        LoRA --> Fwd2
    end
    
    subgraph "Model Modification"
        Replace["replace_linear_with_lora<br/>model, rank, alpha"]
        Traverse[Recursively traverse model]
        Find{Find nn.Linear?}
        Wrap[Wrap in LinearWithLoRA]
        
        Replace --> Traverse
        Traverse --> Find
        Find -->|Yes| Wrap
        Find -->|No| Traverse
    end
    
    LinearWithLoRA -.uses.-> LoRALayer
    Replace -.creates.-> LinearWithLoRA
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:224-290](), [pkg/llms_from_scratch/appendix_e.py:10-44]()

### Applying LoRA to Models

LoRA can be applied to either classification or instruction fine-tuning:

```python
# After loading pretrained model
model = GPTModel(BASE_CONFIG)
load_weights_into_gpt(model, params)

# Apply LoRA to all linear layers
replace_linear_with_lora(model, rank=16, alpha=16)

# Freeze all non-LoRA parameters
for param in model.parameters():
    param.requires_grad = False

# Unfreeze only LoRA parameters
for name, param in model.named_parameters():
    if 'lora' in name:
        param.requires_grad = True
```

Sources: [appendix-E/01_main-chapter-code/appendix-E.ipynb:308-384]()

**Parameter Count Reduction:**

| Configuration | Total Params | Trainable Params | Trainable % |
|---------------|--------------|------------------|-------------|
| Full fine-tuning | 124M | 124M | 100% |
| Last block only | 124M | ~10M | ~8% |
| LoRA (rank=16) | 124M | ~0.3M | ~0.2% |

**Performance Comparison (spam classification):**

| Method | Train Acc | Val Acc | Test Acc | Time |
|--------|-----------|---------|----------|------|
| Full fine-tuning | 99.62% | 96.64% | 96.67% | 0.69 min |
| LoRA (rank=16) | 100.00% | 97.32% | 96.67% | 0.75 min |

Sources: [ch06/02_bonus_additional-experiments/README.md:72-73]()

---

## Preference Optimization with DPO

Direct Preference Optimization (DPO) aligns model outputs with user preferences without requiring a separate reward model, offering a simpler alternative to RLHF. For details, see [Preference Optimization (DPO)](#7.4).

### DPO vs RLHF

```mermaid
graph TB
    subgraph "RLHF Pipeline"
        SFT1[Supervised Fine-tuning<br/>Instruction dataset]
        RM[Train Reward Model<br/>Preference dataset]
        PPO[PPO Optimization<br/>Policy model]
        
        SFT1 --> RM
        RM --> PPO
    end
    
    subgraph "DPO Pipeline"
        SFT2[Supervised Fine-tuning<br/>Instruction dataset]
        DPOTrain[DPO Training<br/>Preference dataset<br/>No reward model needed]
        
        SFT2 --> DPOTrain
    end
    
    subgraph "Key Difference"
        RLHF_Need[RLHF needs:<br/>- Separate reward model<br/>- Complex RL algorithm PPO<br/>- Two model copies]
        DPO_Need[DPO needs:<br/>- Only policy model<br/>- Reference model frozen<br/>- Simple loss function]
    end
    
    PPO -.-> RLHF_Need
    DPOTrain -.-> DPO_Need
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:107-164]()

### Preference Dataset Format

DPO requires datasets with chosen and rejected responses:

```mermaid
graph LR
    subgraph "Preference Dataset Entry"
        Inst[instruction:<br/>Task description]
        Inp[input:<br/>Optional context]
        Chosen[chosen:<br/>Preferred response]
        Rejected[rejected:<br/>Less preferred response]
    end
    
    subgraph "Example"
        Ex1["instruction:<br/>'What is an antonym?'"]
        Ex2["chosen:<br/>'A suitable antonym for...'<br/>polite, formal"]
        Ex3["rejected:<br/>'An antonym is simple.'<br/>curt, informal"]
    end
    
    Inst --> Ex1
    Chosen --> Ex2
    Rejected --> Ex3
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:283-323]()

### DPO Loss Function

The DPO loss implementation:

```mermaid
graph TB
    subgraph "Inputs"
        PolicyModel["Policy model π_θ<br/>being optimized"]
        RefModel["Reference model π_ref<br/>frozen copy"]
        ChosenSeq[Chosen sequence]
        RejectedSeq[Rejected sequence]
        Beta["β hyperparameter<br/>controls divergence"]
    end
    
    subgraph "Log Probability Computation"
        LogPChosen["log_prob chosen, policy =<br/>calc_log_probs π_θ, chosen"]
        LogPRejected["log_prob rejected, policy =<br/>calc_log_probs π_θ, rejected"]
        LogPChosenRef["log_prob chosen, ref =<br/>calc_log_probs π_θ, chosen"]
        LogPRejectedRef["log_prob rejected, ref =<br/>calc_log_probs π_ref, rejected"]
    end
    
    subgraph "Loss Calculation"
        LogRatioChosen["log_ratio_chosen =<br/>log_prob chosen, policy -<br/>log_prob chosen, ref"]
        LogRatioRejected["log_ratio_rejected =<br/>log_prob rejected, policy -<br/>log_prob rejected, ref"]
        Diff["diff = β ×<br/>log_ratio_chosen - log_ratio_rejected"]
        Loss["loss = -log sigmoid diff"]
    end
    
    PolicyModel --> LogPChosen
    PolicyModel --> LogPRejected
    RefModel --> LogPChosenRef
    RefModel --> LogPRejectedRef
    ChosenSeq --> LogPChosen
    ChosenSeq --> LogPChosenRef
    RejectedSeq --> LogPRejected
    RejectedSeq --> LogPRejectedRef
    
    LogPChosen --> LogRatioChosen
    LogPChosenRef --> LogRatioChosen
    LogPRejected --> LogRatioRejected
    LogPRejectedRef --> LogRatioRejected
    
    LogRatioChosen --> Diff
    LogRatioRejected --> Diff
    Beta --> Diff
    Diff --> Loss
```

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:592-729]()

**DPO Loss Formula:**

$$\mathcal{L}_{\text{DPO}} = -\mathbb{E} \left[ \log \sigma \left( \beta \left( \log \frac{\pi_\theta(y_w | x)}{\pi_{\text{ref}}(y_w | x)} - \log \frac{\pi_\theta(y_l | x)}{\pi_{\text{ref}}(y_l | x)} \right) \right) \right]$$

Where:
- $\pi_\theta$ = policy model being trained
- $\pi_{\text{ref}}$ = frozen reference model
- $y_w$ = chosen (preferred) response
- $y_l$ = rejected (less preferred) response
- $\beta$ = hyperparameter controlling KL divergence
- $\sigma$ = logistic sigmoid function

### Key Implementation Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `calc_log_probs` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:564-590]() | Computes log probabilities for a sequence |
| `compute_dpo_loss` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:592-729]() | Calculates DPO loss from chosen/rejected pairs |
| `PreferenceDataset` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:395-489]() | Custom dataset for preference pairs |
| `custom_collate_dpo` | [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb:493-562]() | Batches variable-length preference pairs |

Sources: [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

## Model Evaluation

### Evaluation Approaches

Three primary evaluation methods are used depending on the task. For details, see [Model Evaluation](#7.5).

```mermaid
graph TB
    subgraph "Classification Evaluation"
        Loader1[calc_accuracy_loader]
        Forward1[Forward pass on dataset]
        Argmax1[argmax over logits]
        Compare1[Compare predictions to labels]
        Acc1[Return accuracy percentage]
        
        Loader1 --> Forward1
        Forward1 --> Argmax1
        Argmax1 --> Compare1
        Compare1 --> Acc1
    end
    
    subgraph "Instruction Evaluation: Ollama"
        Query2[query_model via Ollama]
        Instruct2[Send formatted instruction]
        Generate2[Model generates response]
        Collect2[Collect responses]
        Judge2[LLM-as-judge scoring]
        
        Query2 --> Instruct2
        Instruct2 --> Generate2
        Generate2 --> Collect2
        Collect2 --> Judge2
    end
    
    subgraph "Instruction Evaluation: OpenAI API"
        Query3[generate_text_simple<br/>or API call]
        Instruct3[Send formatted instruction]
        Generate3[Model generates response]
        Collect3[Collect responses]
        Judge3[LLM-as-judge scoring]
        
        Query3 --> Instruct3
        Instruct3 --> Generate3
        Generate3 --> Collect3
        Collect3 --> Judge3
    end
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1302-1329](), [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

### Classification Metrics

For classification tasks, the `calc_accuracy_loader` function computes accuracy:

```python
def calc_accuracy_loader(data_loader, model, device, num_batches=None):
    model.eval()
    correct_predictions, num_examples = 0, 0
    
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if num_batches and i >= num_batches:
            break
        
        input_batch, target_batch = input_batch.to(device), target_batch.to(device)
        
        with torch.no_grad():
            logits = model(input_batch)[:, -1, :]  # Last token
        
        predicted_labels = torch.argmax(logits, dim=-1)
        num_examples += predicted_labels.shape[0]
        correct_predictions += (predicted_labels == target_batch).sum().item()
    
    return correct_predictions / num_examples
```

Sources: [ch06/01_main-chapter-code/ch06.ipynb:1302-1329]()

### Instruction Following Evaluation

For instruction-finetuned models, qualitative evaluation is performed:

**Ollama-based Evaluation:**

```mermaid
graph LR
    subgraph "Setup"
        Start[Start Ollama server]
        Create[Create model with Modelfile]
        Test[Test with sample prompt]
    end
    
    subgraph "Evaluation Loop"
        Dataset[Load eval dataset]
        Loop{For each entry}
        Query[query_model instruction]
        Store[Store response]
        
        Dataset --> Loop
        Loop --> Query
        Query --> Store
        Store --> Loop
    end
    
    subgraph "Scoring"
        Format[Format for judge LLM]
        Judge[Score with judge_responses]
        Aggregate[Calculate average score]
        
        Store --> Format
        Format --> Judge
        Judge --> Aggregate
    end
    
    Start --> Create
    Create --> Test
    Test --> Dataset
```

Sources: [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

**LLM-as-Judge Pattern:**

The evaluation uses a second LLM to score responses based on criteria:

| Criterion | Score Range | Description |
|-----------|-------------|-------------|
| Helpfulness | 0-100 | How well the response addresses the instruction |
| Correctness | 0-100 | Factual accuracy of the response |
| Coherence | 0-100 | Logical flow and readability |

Example judge prompt:
```
Given the instruction: [INSTRUCTION]
And the response: [RESPONSE]

Rate the response on:
1. Helpfulness (0-100)
2. Correctness (0-100) 
3. Coherence (0-100)

Provide scores in JSON format.
```

Sources: [ch07/03_model-evaluation/llm-instruction-eval-ollama.ipynb]()

---

## Training Configuration Comparison

The following table summarizes key configuration differences across fine-tuning approaches:

| Aspect | Classification | Instruction | LoRA | DPO |
|--------|---------------|-------------|------|-----|
| Dataset class | `SpamDataset` | `InstructionDataset` | Same as base task | `PreferenceDataset` |
| Collate function | Default | `custom_collate_fn` | Same as base task | `custom_collate_dpo` |
| Output head | Replace with `Linear(emb_dim, num_classes)` | Keep original | Keep original | Keep original |
| Loss function | `cross_entropy` on last token | `cross_entropy` on all tokens | Same as base task | `compute_dpo_loss` |
| Trainable params | Selected layers/blocks | Selected layers/blocks | Only LoRA matrices (~0.2%) | Policy model |
| Training function | `train_classifier_simple` | `train_model_simple` | Same as base task | Custom DPO trainer |
| Evaluation | `calc_accuracy_loader` | Qualitative + LLM-as-judge | Same as base task | Qualitative |

Sources: [ch06/01_main-chapter-code/ch06.ipynb](), [ch07/01_main-chapter-code/ch07.ipynb](), [appendix-E/01_main-chapter-code/appendix-E.ipynb](), [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb]()

---

