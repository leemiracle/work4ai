<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 6 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appendix-E/01_main-chapter-code/appendix-E.ipynb](appendix-E/01_main-chapter-code/appendix-E.ipynb)
- [ch02/01_main-chapter-code/README.md](ch02/01_main-chapter-code/README.md)
- [ch03/01_main-chapter-code/README.md](ch03/01_main-chapter-code/README.md)
- [ch04/01_main-chapter-code/README.md](ch04/01_main-chapter-code/README.md)
- [ch05/01_main-chapter-code/README.md](ch05/01_main-chapter-code/README.md)
- [ch05/01_main-chapter-code/ch05.ipynb](ch05/01_main-chapter-code/ch05.ipynb)
- [ch06/01_main-chapter-code/ch06.ipynb](ch06/01_main-chapter-code/ch06.ipynb)
- [ch07/01_main-chapter-code/ch07.ipynb](ch07/01_main-chapter-code/ch07.ipynb)
- [ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb](ch07/04_preference-tuning-with-dpo/dpo-from-scratch.ipynb)

</details>



This section provides an overview of the complete training pipeline for large language models, covering the flow from raw text data through tokenization, batching, model forward passes, loss calculation, and optimization. The pipeline implements unsupervised pretraining using next-token prediction on unlabeled text corpora.

The training pipeline serves as the foundation for both pretraining (covered in [Pretraining Process](#6.1)) and subsequent fine-tuning tasks (Chapters 6-7). Advanced training optimizations including learning rate warmup, cosine decay, and gradient clipping are detailed in Appendix D.

## Complete Training Pipeline Architecture

The training pipeline orchestrates the complete flow from raw text to trained model weights, implementing the standard supervised learning loop adapted for autoregressive language modeling.

**High-Level Training Pipeline Flow**

```mermaid
graph TD
    RawText["Raw Text Data<br/>(Project Gutenberg, etc.)"] --> Split["Train/Validation Split"]
    Split --> TrainText["Training Text<br/>(90%)"]
    Split --> ValText["Validation Text<br/>(10%)"]
    
    TrainText --> TrainTokenize["tiktoken.encode()"]
    ValText --> ValTokenize["tiktoken.encode()"]
    
    TrainTokenize --> TrainDataset["GPTDatasetV1<br/>Sliding window chunking"]
    ValTokenize --> ValDataset["GPTDatasetV1"]
    
    TrainDataset --> TrainLoader["train_loader<br/>DataLoader(shuffle=True)"]
    ValDataset --> ValLoader["val_loader<br/>DataLoader(shuffle=False)"]
    
    TrainLoader --> TrainLoop["Training Loop<br/>train_model_simple()"]
    
    subgraph "Training Iteration"
        TrainLoop --> Forward["model(input_batch)"]
        Forward --> Logits["logits<br/>[batch, seq_len, vocab_size]"]
        Logits --> Loss["calc_loss_batch()<br/>CrossEntropyLoss"]
        Loss --> Backward["loss.backward()"]
        Backward --> OptStep["optimizer.step()<br/>AdamW"]
        OptStep --> TrainLoop
    end
    
    TrainLoop --> EvalCheck{"Evaluation<br/>Step?"}
    EvalCheck -->|Yes| Evaluate["evaluate_model()<br/>calc_loss_loader()"]
    Evaluate --> TrainLoss["Train Loss"]
    Evaluate --> ValLoss["Validation Loss"]
    ValLoss --> TrainLoop
    TrainLoss --> TrainLoop
    EvalCheck -->|No| TrainLoop
    
    TrainLoop --> SaveModel["torch.save()<br/>model.state_dict()"]
```

The pipeline implements three parallel workflows:
1. **Training Loop**: Forward pass → loss calculation → backpropagation → weight update
2. **Evaluation Loop**: Periodic assessment on train and validation sets
3. **Generation Loop**: Optional text generation to monitor model quality

Sources: [ch05/01_main-chapter-code/ch05.ipynb:1-1200](), [ch05/01_main-chapter-code/gpt_train.py:1-242](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]()

## Data Loading and Preparation

The training pipeline begins with data preparation, converting raw text into batched token sequences suitable for model training. For details, see [Pretraining Process](#6.1).

**Data Loading Components**

```mermaid
graph LR
    TextFile["the-verdict.txt<br/>or Gutenberg corpus"] --> ReadFile["read_text_file()"]
    ReadFile --> TextData["text_data string"]
    TextData --> SplitData["Train/Val Split<br/>train_ratio=0.90"]
    
    SplitData --> CreateLoader["create_dataloader_v1()"]
    CreateLoader --> Tokenize["tiktoken.get_encoding('gpt2')"]
    Tokenize --> Dataset["GPTDatasetV1<br/>Sliding window"]
    Dataset --> Batching["DataLoader<br/>batch_size, shuffle"]
    
    Batching --> InputBatch["input_batch<br/>[batch_size, context_length]"]
    Batching --> TargetBatch["target_batch<br/>[batch_size, context_length]<br/>(inputs shifted by 1)"]
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `GPTDatasetV1` | [ch05/01_main-chapter-code/previous_chapters.py:21-40]() | Tokenizes text and creates input-target pairs using sliding window |
| `create_dataloader_v1()` | [ch05/01_main-chapter-code/previous_chapters.py:43-55]() | Creates PyTorch DataLoader with batching and shuffling |
| `train_ratio` | Typically 0.90 | Splits data into 90% training, 10% validation |
| `stride` | Equal to `context_length` | Non-overlapping sequences for efficiency |

The dataset uses a sliding window approach where each input sequence is paired with a target sequence shifted by one token, enabling next-token prediction training.

Sources: [ch05/01_main-chapter-code/ch05.ipynb:790-1063](), [ch05/01_main-chapter-code/previous_chapters.py:21-55](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:28-54]()

## Pretraining with Next-Token Prediction

Pretraining uses unsupervised learning on large text corpora, training the model to predict the next token in a sequence. This objective enables the model to learn language patterns, grammar, and factual knowledge from unlabeled text. For details, see [Pretraining Process](#6.1).

**Next-Token Prediction Objective**

```mermaid
graph TD
    Input["Input: 'Every effort moves'<br/>Token IDs: [16833, 3626, 6100]"]
    Target["Target: 'effort moves you'<br/>Token IDs: [3626, 6100, 345]"]
    
    Input --> Model["GPTModel.forward()"]
    Model --> Logits["logits<br/>[batch_size=2, seq_len=3, vocab_size=50257]"]
    
    Logits --> Softmax["torch.softmax(logits, dim=-1)"]
    Softmax --> Probs["Token Probabilities"]
    
    Probs --> LogProb["torch.log(probas)"]
    Target --> Index["Target indices"]
    LogProb --> Gather["Select probabilities<br/>at target indices"]
    Index --> Gather
    
    Gather --> AvgNegLogProb["Average negative<br/>log probability"]
    AvgNegLogProb --> CrossEntropy["Cross-Entropy Loss"]
```

The training objective minimizes the negative log-likelihood of the correct next token, equivalent to cross-entropy loss:

$$\text{Loss} = -\frac{1}{N} \sum_{i=1}^{N} \log P(\text{token}_i | \text{context}_i)$$

Sources: [ch05/01_main-chapter-code/ch05.ipynb:270-760](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:1-13]()

## Training Loop Implementation

The core training loop `train_model_simple()` orchestrates the iterative training process across epochs and batches. For details, see [Training Loop and Optimization](#6.2).

**Training Loop Structure**

```mermaid
graph TD
    Init["Initialize<br/>train_losses = []<br/>val_losses = []<br/>tokens_seen = 0<br/>global_step = -1"]
    
    Init --> EpochLoop["for epoch in range(num_epochs)"]
    EpochLoop --> BatchLoop["for input_batch, target_batch<br/>in train_loader"]
    
    BatchLoop --> ZeroGrad["optimizer.zero_grad()"]
    ZeroGrad --> Forward["logits = model(input_batch)"]
    Forward --> CalcLoss["loss = calc_loss_batch()<br/>CrossEntropyLoss"]
    CalcLoss --> Backward["loss.backward()"]
    Backward --> OptStep["optimizer.step()"]
    OptStep --> UpdateCounters["tokens_seen += input_batch.numel()<br/>global_step += 1"]
    
    UpdateCounters --> CheckEval{"global_step %<br/>eval_freq == 0?"}
    CheckEval -->|Yes| Eval["train_loss, val_loss =<br/>evaluate_model()"]
    Eval --> Record["train_losses.append(train_loss)<br/>val_losses.append(val_loss)<br/>track_tokens_seen.append(tokens_seen)"]
    Record --> Print["Print losses and step"]
    Print --> CheckGen
    
    CheckEval -->|No| CheckGen{"global_step %<br/>print_sample_iter == 0?"}
    CheckGen -->|Yes| Generate["generate_and_print_sample()"]
    Generate --> BatchLoop
    CheckGen -->|No| BatchLoop
    
    BatchLoop --> EpochLoop
    EpochLoop --> Return["return train_losses,<br/>val_losses,<br/>tokens_seen"]
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `train_model_simple()` | [ch05/01_main-chapter-code/gpt_train.py:75-109]() | Main training loop coordinating all steps |
| `calc_loss_batch()` | [ch05/01_main-chapter-code/gpt_train.py:28-32]() | Computes cross-entropy loss for a batch |
| `evaluate_model()` | [ch05/01_main-chapter-code/gpt_train.py:54-61]() | Evaluates model on train/val sets |
| `generate_and_print_sample()` | [ch05/01_main-chapter-code/gpt_train.py:64-73]() | Generates text sample to monitor quality |

For file-by-file training on larger corpora (e.g., Project Gutenberg), see the extended implementation at [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]().

Sources: [ch05/01_main-chapter-code/gpt_train.py:75-109](), [ch05/01_main-chapter-code/ch05.ipynb:1201-1400](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:80-147]()

## Loss Calculation and Optimization

The training pipeline uses cross-entropy loss with the AdamW optimizer to update model weights. For details, see [Training Loop and Optimization](#6.2).

**Loss Calculation Pipeline**

```mermaid
graph LR
    InputBatch["input_batch<br/>[batch_size, seq_len]"] --> ToDevice["input_batch.to(device)"]
    TargetBatch["target_batch<br/>[batch_size, seq_len]"] --> ToDevice2["target_batch.to(device)"]
    
    ToDevice --> Model["model(input_batch)"]
    Model --> Logits["logits<br/>[batch_size, seq_len, vocab_size]"]
    
    Logits --> FlattenLogits["logits.flatten(0, 1)<br/>[batch_size * seq_len, vocab_size]"]
    ToDevice2 --> FlattenTargets["target_batch.flatten()<br/>[batch_size * seq_len]"]
    
    FlattenLogits --> CrossEntropy["torch.nn.functional.cross_entropy()"]
    FlattenTargets --> CrossEntropy
    
    CrossEntropy --> Loss["scalar loss value"]
```

**Optimizer Configuration**

```python
# AdamW optimizer with weight decay
optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=0.0004,           # Learning rate (5e-4 typical for GPT-2)
    weight_decay=0.1     # L2 regularization
)
```

| Hyperparameter | Typical Value | Purpose |
|----------------|---------------|---------|
| Learning rate | 5e-4 to 1e-3 | Controls update step size |
| Weight decay | 0.1 | L2 regularization to prevent overfitting |
| Batch size | 2-16 (small dataset) or higher | Memory/compute tradeoff |
| `eval_freq` | 5-100 steps | How often to evaluate model |

Sources: [ch05/01_main-chapter-code/gpt_train.py:28-32](), [ch05/01_main-chapter-code/ch05.ipynb:1096-1131](), [ch05/05_bonus_hparam_tuning/hparam_search.py:66-110]()

## Model Evaluation During Training

The training pipeline includes periodic evaluation to monitor overfitting and training progress. For details, see [Pretraining Process](#6.1).

**Evaluation Function Flow**

```mermaid
graph TD
    EvalCall["evaluate_model(model, train_loader,<br/>val_loader, device, eval_iter)"]
    
    EvalCall --> SetEval["model.eval()<br/>Disable dropout"]
    SetEval --> NoGrad["with torch.no_grad():"]
    
    NoGrad --> TrainEval["calc_loss_loader(<br/>train_loader,<br/>num_batches=eval_iter)"]
    NoGrad --> ValEval["calc_loss_loader(<br/>val_loader,<br/>num_batches=eval_iter)"]
    
    TrainEval --> TrainLoss["train_loss"]
    ValEval --> ValLoss["val_loss"]
    
    TrainLoss --> SetTrain["model.train()<br/>Re-enable dropout"]
    ValLoss --> SetTrain
    
    SetTrain --> Return["return train_loss, val_loss"]
```

The `calc_loss_loader()` function averages loss over multiple batches:

```python
def calc_loss_loader(data_loader, model, device, num_batches=None):
    total_loss = 0.
    if num_batches is None:
        num_batches = len(data_loader)
    
    for i, (input_batch, target_batch) in enumerate(data_loader):
        if i < num_batches:
            loss = calc_loss_batch(input_batch, target_batch, model, device)
            total_loss += loss.item()
        else:
            break
    
    return total_loss / num_batches
```

**Tracking Metrics**

- `train_losses`: List of training losses at evaluation steps
- `val_losses`: List of validation losses at evaluation steps  
- `track_tokens_seen`: Total tokens processed at each evaluation
- Helps identify overfitting when validation loss diverges from training loss

Sources: [ch05/01_main-chapter-code/gpt_train.py:35-61](), [ch05/01_main-chapter-code/ch05.ipynb:1128-1200](), [ch05/05_bonus_hparam_tuning/hparam_search.py:31-63]()

## Training Configuration and Model Persistence

The training pipeline uses configuration dictionaries to specify model architecture and training hyperparameters.

**Model Configuration**

```python
GPT_CONFIG_124M = {
    "vocab_size": 50257,      # GPT-2 tokenizer vocabulary
    "context_length": 256,    # Reduced from 1024 for efficiency
    "emb_dim": 768,           # Embedding dimension
    "n_heads": 12,            # Number of attention heads
    "n_layers": 12,           # Number of transformer blocks
    "drop_rate": 0.1,         # Dropout rate (or 0.0 to disable)
    "qkv_bias": False         # No bias in attention projections
}
```

**Saving and Loading Checkpoints**

```mermaid
graph LR
    TrainedModel["Trained GPTModel"] --> SaveState["torch.save(<br/>model.state_dict(),<br/>'model.pth')"]
    SaveState --> Checkpoint["model.pth<br/>State dict file"]
    
    Checkpoint --> LoadState["model.load_state_dict(<br/>torch.load('model.pth'))"]
    Config["GPT_CONFIG_124M"] --> InitModel["GPTModel(GPT_CONFIG_124M)"]
    InitModel --> LoadState
    LoadState --> RestoredModel["Restored model<br/>for inference"]
```

The state dictionary contains only trainable parameters (weights and biases), not the model architecture. The same configuration must be used when reloading.

For loading pretrained GPT-2 weights from OpenAI, see [ch05/01_main-chapter-code/gpt_generate.py:32-216]().

Sources: [ch05/01_main-chapter-code/gpt_train.py:207-242](), [ch05/01_main-chapter-code/ch05.ipynb:156-182](), [ch05/03_bonus_pretraining_on_gutenberg/pretraining_simple.py:149-195]()

## Advanced Training Techniques

For production-quality training, additional optimizations improve convergence and stability. These techniques are detailed in [Training Loop and Optimization](#6.2).

| Technique | Purpose | Implementation |
|-----------|---------|----------------|
| **Learning Rate Warmup** | Gradually increase LR from low initial value to peak | [appendix-D/01_main-chapter-code/appendix-D.ipynb:214-307]() |
| **Cosine Annealing** | Decay LR following cosine schedule after warmup | [appendix-D/01_main-chapter-code/appendix-D.ipynb:308-427]() |
| **Gradient Clipping** | Prevent gradient explosion by clipping to max norm | [appendix-D/01_main-chapter-code/appendix-D.ipynb:428-559]() |

**Learning Rate Schedule Example**

```mermaid
graph LR
    Step0["Step 0<br/>initial_lr = 0.0001"] --> Warmup["Warmup Phase<br/>Linear increase<br/>20% of steps"]
    Warmup --> Peak["Peak LR<br/>peak_lr = 0.01"]
    Peak --> Cosine["Cosine Decay<br/>80% of steps"]
    Cosine --> Min["Min LR<br/>min_lr = 0.0001"]
```

These optimizations are integrated into the `train_model()` function at [appendix-D/01_main-chapter-code/appendix-D.ipynb:560-700]().

Sources: [appendix-D/01_main-chapter-code/appendix-D.ipynb:1-700](), [ch05/05_bonus_hparam_tuning/hparam_search.py:66-110]()

## Model Persistence

The training implementation includes utilities for saving and loading trained models.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Save model | `torch.save(model.state_dict(), "model.pth")` | Persist trained weights |
| Load model | `model.load_state_dict(torch.load("model.pth"))` | Restore model from checkpoint |
| Evaluate saved model | Reload with same `GPT_CONFIG_124M` | Verify model functionality |

Sources: [ch05/01_main-chapter-code/gpt_train.py:240-242]()

---

