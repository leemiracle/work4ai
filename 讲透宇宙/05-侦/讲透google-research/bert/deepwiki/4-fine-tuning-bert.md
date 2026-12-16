<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 4 Fine-tuning BERT · fetched 2026-11-24 -->

# Fine-tuning BERT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [optimization.py](optimization.py)

</details>



This document provides comprehensive guidance on fine-tuning pre-trained BERT models for specific downstream tasks. Fine-tuning is the process of taking a pre-trained BERT model and adapting it to a specific NLP task with relatively minimal additional training. For information about the pre-training process itself, see [Pre-training BERT](#6).

## Understanding BERT Fine-tuning

Fine-tuning is the second stage in BERT's two-stage framework. While pre-training is computationally expensive (taking several days on multiple TPUs), fine-tuning is relatively inexpensive, typically requiring only a few hours on a single GPU or even less on a TPU.

The key advantage of BERT is that the same pre-trained model can be fine-tuned for a wide variety of NLP tasks with minimal task-specific architectural modifications.

```mermaid
flowchart TD
    A["Pre-trained BERT Model<br>bert_model.ckpt"] --> B["Fine-tuning Process"]
    B --> C1["Classification<br>run_classifier.py"]
    B --> C2["Question Answering<br>run_squad.py"]
    B --> C3["Feature Extraction<br>extract_features.py"]
    B --> C4["TensorFlow Hub<br>run_classifier_with_tfhub.py"]
    
    C1 --> D1["Sentiment Analysis<br>Text Classification<br>etc."]
    C2 --> D2["SQuAD<br>Reading Comprehension"]
    C3 --> D3["Custom NLP<br>Applications"]
    C4 --> D4["Transfer Learning<br>Applications"]
```

Sources: [README.md:287-307](), [README.md:374-389]()

## Fine-tuning Process Overview

The fine-tuning process involves the following steps:

1. **Select a pre-trained BERT model**: Choose from available base or large models
2. **Prepare task-specific data**: Format data appropriately for the task
3. **Configure fine-tuning parameters**: Set batch sizes, learning rates, etc.
4. **Run the fine-tuning script**: Use the appropriate script for your task
5. **Evaluate the fine-tuned model**: Test on validation/test data

During fine-tuning, BERT's weights are adjusted through backpropagation based on labeled examples from your specific task. This process adapts the general language understanding capabilities of BERT to your particular domain or application.

```mermaid
flowchart LR
    A["Task-specific Data"] --> B["Data Processing"]
    B --> C["Feature Creation"]
    D["Pre-trained BERT Model<br>bert_model.ckpt"] --> E["Fine-tuning Process"]
    C --> E
    E --> F["Task-specific Model"]
    F --> G["Prediction/Inference"]
    
    subgraph "Fine-tuning Hyperparameters"
        H1["Learning Rate"]
        H2["Batch Size"]
        H3["Number of Epochs"]
        H4["Max Sequence Length"]
    end
    
    H1 --> E
    H2 --> E
    H3 --> E
    H4 --> E
```

Sources: [README.md:374-389](), [README.md:389-416]()

## Hardware Considerations

Fine-tuning resource requirements vary depending on model size and task complexity:

| Model | Sequence Length | Max Batch Size (12GB GPU) |
|-------|----------------|---------------------------|
| BERT-Base | 64 | 64 |
| BERT-Base | 128 | 32 |
| BERT-Base | 256 | 16 |
| BERT-Base | 384 | 12 |
| BERT-Base | 512 | 6 |
| BERT-Large | 64 | 12 |
| BERT-Large | 128 | 6 |
| BERT-Large | 256 | 2 |
| BERT-Large | 320 | 1 |
| BERT-Large | 384 | 0 (OOM) |
| BERT-Large | 512 | 0 (OOM) |

The examples in this document primarily target a GPU environment, but you can run fine-tuning on Cloud TPUs for faster training with larger batch sizes by adding appropriate flags.

Sources: [README.md:665-729](), [README.md:389-416]()

## Fine-tuning for Classification Tasks

BERT can be fine-tuned for various classification tasks, including sentiment analysis, textual entailment, and more. The `run_classifier.py` script handles the fine-tuning process for these tasks.

### Step-by-Step Guide for Classification Fine-tuning

1. **Download a pre-trained BERT model**:
   - Select from available models (Base/Large, Cased/Uncased)
   - Uncompress to a directory (referred to as `$BERT_BASE_DIR`)

2. **Prepare your classification dataset**:
   - Data should be in TSV format with appropriate columns
   - For most tasks, the GLUE benchmark format is followed

3. **Run the fine-tuning**:

```
python run_classifier.py \
  --task_name=TASK_NAME \
  --do_train=true \
  --do_eval=true \
  --data_dir=$DATA_DIR \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=2e-5 \
  --num_train_epochs=3.0 \
  --output_dir=/tmp/output_dir/
```

4. **Use the fine-tuned model for prediction**:
   - Add `--do_predict=true` to generate predictions for new data

```mermaid
flowchart TD
    A["Input Text"] --> B["Tokenization<br>tokenization.py"]
    B --> C["Create Features<br>InputExample/InputFeatures"]
    C --> D["BERT Model<br>modeling.py"]
    D --> E["Classification Head<br>Dense Layer"]
    E --> F["Task Prediction"]
    
    subgraph "Classification Fine-tuning Pipeline<br>run_classifier.py"
        B
        C
        D
        E
    end
    
    G["Pre-trained Weights<br>bert_model.ckpt"] --> D
    H["Task-specific Data<br>(e.g., MRPC)"] --> C
```

Sources: [README.md:423-499]()

## Fine-tuning for Question Answering

BERT achieves state-of-the-art results on question answering tasks like SQuAD. The `run_squad.py` script handles the fine-tuning process for these tasks.

### Step-by-Step Guide for SQuAD Fine-tuning

1. **Download the SQuAD dataset**:
   - train-v1.1.json or train-v2.0.json (depending on version)
   - dev-v1.1.json or dev-v2.0.json
   - evaluation script

2. **Run the fine-tuning**:

```
python run_squad.py \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --do_train=True \
  --train_file=$SQUAD_DIR/train-v1.1.json \
  --do_predict=True \
  --predict_file=$SQUAD_DIR/dev-v1.1.json \
  --train_batch_size=12 \
  --learning_rate=3e-5 \
  --num_train_epochs=2.0 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --output_dir=/tmp/squad_output/
```

3. **Evaluate the results**:
   - Use the appropriate evaluation script for SQuAD v1.1 or v2.0

```mermaid
flowchart TD
    A["Question + Context Text"] --> B["Tokenization<br>tokenization.py"]
    B --> C["Create Features<br>Special handling for QA"]
    C --> D["BERT Model<br>modeling.py"]
    D --> E["Span Prediction Heads<br>Start/End Position"]
    E --> F["Answer Extraction"]
    
    subgraph "SQuAD Fine-tuning Pipeline<br>run_squad.py"
        B
        C
        D
        E
    end
    
    G["Pre-trained Weights<br>bert_model.ckpt"] --> D
    H["SQuAD Data<br>train-v1.1.json"] --> C
    
    I["doc_stride"] --> C
    J["max_seq_length"] --> C
    K["max_query_length"] --> C
```

Sources: [README.md:500-587](), [README.md:593-664]()

## Optimization Process for Fine-tuning

BERT uses a specially designed optimizer for fine-tuning. The `optimization.py` file implements the `AdamWeightDecayOptimizer`, which provides appropriate weight decay and learning rate control.

Key components of the optimization process:

1. **Learning rate schedule**:
   - Linear warmup for the first `num_warmup_steps`
   - Linear decay afterward

2. **Weight decay**:
   - Proper L2 weight decay that doesn't interact with Adam's momentum
   - Excludes certain parameters from weight decay (LayerNorm, bias)

3. **Gradient clipping**:
   - Clips gradients by global norm to prevent exploding gradients

```mermaid
flowchart TD
    A["Loss Calculation"] --> B["compute_gradients()"]
    B --> C["clip_by_global_norm()<br>clip_norm=1.0"]
    C --> D["AdamWeightDecayOptimizer<br>apply_gradients()"]
    D --> E["Update Model Parameters"]
    
    subgraph "Learning Rate Control"
        F["init_lr"] --> G["Warmup<br>global_step/num_warmup_steps * init_lr"]
        F --> H["Decay<br>polynomial_decay()"]
        G --> I["Conditional Selection<br>is_warmup ? warmup_lr : decay_lr"]
        H --> I
    end
    
    I --> D
    
    J["Weight Decay<br>Selective Application"] --> D
```

Sources: [optimization.py:25-175]()

## Hyperparameter Recommendations

Based on the examples in the repository, here are recommended hyperparameters for different tasks:

### Classification Tasks (e.g., MRPC)
- Learning rate: 2e-5 to 5e-5
- Batch size: 16, 32
- Epochs: 2, 3, 4
- Max sequence length: 128 (adjust based on task)

### Question Answering (SQuAD)
- Learning rate: 3e-5 to 5e-5
- Batch size: 12 (GPU), 24 (TPU)
- Epochs: 2, 3
- Max sequence length: 384
- Document stride: 128

For the smaller BERT models referenced in the repository (BERT-Tiny, BERT-Mini, etc.), more extensive hyperparameter tuning is recommended:
- Batch sizes: 8, 16, 32, 64, 128
- Learning rates: 3e-4, 1e-4, 5e-5, 3e-5

Sources: [README.md:32-36](), [README.md:423-452](), [README.md:526-541]()

## Out-of-Memory Issues

If you encounter memory issues during fine-tuning, consider these approaches:

1. **Reduce max sequence length**: Using shorter sequences can significantly reduce memory usage
2. **Reduce batch size**: This directly impacts memory consumption
3. **Use BERT-Base instead of BERT-Large**: The smaller model requires less memory
4. **Gradient accumulation**: Accumulate gradients over multiple smaller batches before updating weights (not implemented in the original repo)

Memory issues are particularly problematic when using BERT-Large on GPUs with 12-16GB of RAM.

Sources: [README.md:665-729]()

## Using BERT with TensorFlow Hub

For a simpler fine-tuning approach, you can use pre-trained BERT models from TensorFlow Hub. The repository includes an example script `run_classifier_with_tfhub.py` that demonstrates this approach.

Benefits of using TensorFlow Hub:
- No need to download and manage checkpoint files
- Simpler code for incorporating BERT
- Easier integration with existing TensorFlow pipelines

See the TensorFlow Hub section in the repository and the Colab notebook example for more details on this approach.

Sources: [README.md:119-124](), [README.md:1031-1041]()

## Conclusion

Fine-tuning BERT allows you to adapt a powerful pre-trained language model to your specific task with minimal computational resources. By following the guidelines in this document, you can effectively fine-tune BERT for classification, question answering, and other NLP tasks.

For more specific details about classification tasks, refer to [Classification Tasks](#4.1), and for question answering, see [Question Answering](#4.2).

---

