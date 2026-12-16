<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/P-tuning-v2 · page 5 Training and Usage · fetched 2026-11-19 -->

# Training and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arguments.py](arguments.py)

</details>



This page provides comprehensive instructions on training models with P-tuning v2 and using them for inference. We cover training setup, execution of training scripts, hyperparameter configuration, and usage of trained models. For information about the model architecture and implementation details, see [Model Architecture](#2).

## Environment Setup

Before training with P-tuning v2, you need to set up the appropriate environment with the required dependencies.

```mermaid
flowchart LR
    subgraph "Environment Setup Process"
        A["Create Conda Environment"] --> B["Install PyTorch"]
        B --> C["Install Requirements"]
    end
    A -->|"conda create -n pt2 python=3.8.5"| A1["Python 3.8.5 Environment"]
    B -->|"conda install pytorch==1.7.1"| B1["PyTorch 1.7.1"]
    C -->|"pip install -r requirements.txt"| C1["Dependencies"]
```

1. Create a conda environment:
   ```bash
   conda create -n pt2 python=3.8.5
   conda activate pt2
   ```

2. Install PyTorch:
   ```bash
   conda install -n pt2 pytorch==1.7.1 torchvision==0.8.2 torchaudio==0.7.2 cudatoolkit=11.0 -c pytorch
   ```

3. Install other dependencies:
   ```bash
   pip install -r requirements.txt
   ```

Sources: [README.md:36-54]()

## Data Preparation

P-tuning v2 supports various NLP tasks with corresponding datasets.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Dataset Selection"] --> B{"Source?"}
        B -->|"SuperGLUE, SQuAD"| C["HuggingFace Datasets API"]
        B -->|"Sequence Tagging"| D["Download Pre-packaged Data"]
        D --> E["Extract to Project Root"]
    end
```

- For SuperGLUE and SQuAD datasets: These are automatically downloaded via Huggingface Datasets API.
- For sequence tagging datasets (NER, SRL): Download the pre-packaged data from the [provided link](https://zenodo.org/record/6318701/files/P-tuning-v2_data.tar.gz?download=1) and extract it to the project root.

Sources: [README.md:56-62]()

## Training Process

The training process for P-tuning v2 involves executing training scripts with appropriate arguments to configure the model, data, and training parameters.

```mermaid
flowchart LR
    subgraph "P-tuning v2 Training Process"
        A["Training Script"] --> B["Argument Parsing"]
        B --> C["Data Loading"]
        C --> D["Model Initialization"]
        D --> E["P-tuning v2 Configuration"]
        E --> F["Training Loop"]
        F --> G["Model Evaluation"]
        G --> H["Result Saving"]
    end
    A --> |"bash run_script/run_rte_roberta.sh"| A1["Task-Specific Script"]
    B --> |"HfArgumentParser"| B1["ModelArguments, DataTrainingArguments"]
    E --> |"prefix=True, pre_seq_len"| E1["PrefixEncoder"]
```

To start training, run one of the provided scripts in the `run_script` directory. For example:

```bash
bash run_script/run_rte_roberta.sh
```

These scripts set task-specific hyperparameters and invoke the appropriate training code.

Sources: [README.md:63-68](), [arguments.py:187-193]()

## Key Training Arguments

P-tuning v2 uses several argument classes to configure the training process:

### Model Arguments

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +config_name: Optional[str]
        +tokenizer_name: Optional[str]
        +cache_dir: Optional[str]
        +prefix: bool
        +prompt: bool
        +pre_seq_len: int
        +prefix_projection: bool
        +prefix_hidden_size: int
    }
    note for ModelArguments "P-tuning v2 specific arguments:\n- prefix: Whether to use P-tuning v2\n- pre_seq_len: Length of prompt\n- prefix_projection: Use MLP head"
```

Key P-tuning v2 specific arguments:
- `prefix`: Set to `True` to enable P-tuning v2 (deep prompt tuning)
- `prompt`: Set to `True` to enable prompt tuning
- `pre_seq_len`: Length of the prompt tokens
- `prefix_projection`: Whether to use a projection MLP on prefix embeddings
- `prefix_hidden_size`: Hidden size of prefix projection MLP

### Data Training Arguments

```mermaid
classDiagram
    class DataTrainingArguments {
        +task_name: str
        +dataset_name: str
        +max_seq_length: int
        +pad_to_max_length: bool
        +max_train_samples: Optional[int]
        +max_eval_samples: Optional[int]
        +max_predict_samples: Optional[int]
        +template_id: Optional[int]
    }
    note for DataTrainingArguments "Contains arguments for\ndataset configuration"
```

Key data configuration arguments:
- `task_name`: The NLP task (e.g., "rte", "boolq", "ner")
- `dataset_name`: The dataset to use
- `max_seq_length`: Maximum sequence length for inputs
- `template_id`: Template ID for prompt construction

Sources: [arguments.py:12-91](), [arguments.py:92-161]()

## Example Training Commands

Here are examples of training commands for different tasks:

### SuperGLUE Tasks

For RTE task with RoBERTa model:

```bash
python run.py \
    --model_name_or_path roberta-large \
    --task_name rte \
    --dataset_name super_glue \
    --do_train \
    --do_eval \
    --max_seq_length 128 \
    --per_device_train_batch_size 32 \
    --learning_rate 1e-3 \
    --num_train_epochs 100 \
    --pre_seq_len 16 \
    --prefix \
    --output_dir ./saves/rte-roberta
```

### Named Entity Recognition (NER)

For CoNLL03 NER task with RoBERTa model:

```bash
python run.py \
    --model_name_or_path roberta-large \
    --task_name ner \
    --dataset_name conll03 \
    --do_train \
    --do_eval \
    --max_seq_length 128 \
    --per_device_train_batch_size 32 \
    --learning_rate 1e-3 \
    --num_train_epochs 30 \
    --pre_seq_len 32 \
    --prefix \
    --output_dir ./saves/conll03-roberta
```

Sources: [README.md:63-90]()

## Hyperparameter Selection

Optimal hyperparameter settings can vary based on your hardware environment and software versions. The project provides scripts for hyperparameter searching.

```mermaid
flowchart TD
    subgraph "Hyperparameter Search Process"
        A["Run Search Script"] --> B["Parallel Training Runs"]
        B --> C["Result Collection"]
        C --> D["Find Optimal Configuration"]
    end
    A -->|"search_script/*"| A1["Task-Specific Search"]
    C -->|"search.py"| C1["Automated Result Collection"]
```

To find optimal hyperparameters:

1. Run the hyperparameter search scripts provided in the `search_script` directory
2. Collect and analyze results using the `search.py` script
3. Choose the best hyperparameters based on validation performance

Important hyperparameters to tune:
- `pre_seq_len`: Length of prompt tokens (typically 16-128)
- `learning_rate`: Learning rate (typically 1e-2 to 1e-4)
- `prefix_hidden_size`: Size of prompt encoder hidden layer (if using projection)

Sources: [README.md:24-34]()

## Reproducing Results

The repository provides detailed information on reproducing the results reported in the P-tuning v2 paper.

```mermaid
table
    thead
        tr
            th "Model"
            th "Task"
            th "Result"
            th "Total Epochs"
            th "Best Epoch"
    tbody
        tr
            td "RoBERTa-large"
            td "BoolQ"
            td "84.0"
            td "100"
            td "86"
        tr
            td "RoBERTa-large"
            td "COPA"
            td "92.0"
            td "120"
            td "78"
        tr
            td "RoBERTa-large"
            td "RTE"
            td "86.6"
            td "100"
            td "65"
        tr
            td "RoBERTa-large"
            td "CoNLL03"
            td "91.8"
            td "30"
            td "28"
```

For each task and model, the README provides the expected performance, total training epochs, and the best epoch where the model reaches peak performance. This can help validate your training process and results.

Sources: [README.md:70-90]()

## P-tuning v2 Training Workflow

The following diagram shows the end-to-end workflow for training a model with P-tuning v2:

```mermaid
graph TD
    subgraph "P-tuning v2 Training Workflow"
        A["Input Data"] --> B["Data Preprocessing"]
        B --> C["Tokenization"]
        C --> D["Model Setup"]
        
        D --> E["Load Pre-trained Model"]
        D --> F["Initialize PrefixEncoder"]
        
        E --> G["Freeze Pre-trained Parameters"]
        F --> H["Initialize Trainable Prompt Embeddings"]
        
        G --> I["Training Loop"]
        H --> I
        
        I --> J["Forward Pass"]
        J --> K["Loss Calculation"]
        K --> L["Backward Pass"]
        L --> M["Update PrefixEncoder Only"]
        M --> I
        
        I --> N["Model Evaluation"]
        N --> O["Save Best Model"]
    end
    
    F --> |"pre_seq_len, prefix_hidden_size"| F1["Configure Prompt Size"]
    I --> |"num_train_epochs"| I1["Train for Specified Epochs"]
    N --> |"eval_metric"| N1["Track Performance Metric"]
```

This workflow highlights that:
1. The pre-trained model parameters are frozen
2. Only the parameters of the `PrefixEncoder` are updated during training
3. The continuous prompts are added to each layer of the model
4. The model is evaluated periodically to track performance

Sources: [README.md:14-15](), [arguments.py:125-154]()

## Using Trained Models for Inference

Once trained, P-tuning v2 models can be used for inference similar to standard models, but with the added prompt parameters.

```mermaid
flowchart LR
    subgraph "Inference Process"
        A["Load Saved Model"] --> B["Prepare Input"]
        B --> C["Model Forward Pass"]
        C --> D["Process Predictions"]
    end
    A --> |"from_pretrained()"| A1["Load Model + Prompt Parameters"]
    B --> |"tokenize()"| B1["Tokenized Input"]
    C --> |"get_prompt() + forward()"| C1["Generate Predictions Using Prompts"]
```

To use a trained P-tuning v2 model:

1. Load the model from the saved checkpoint
2. Set the model to evaluation mode
3. Prepare and tokenize the input
4. Run the model forward pass, which will automatically incorporate the trained prompts
5. Process the model's predictions

The key difference from standard fine-tuned models is that P-tuning v2 models contain both the original pre-trained parameters (which remain unchanged) and the trained prompt parameters (which were updated during training).

## Tips and Troubleshooting

- **Environment Sensitivity**: P-tuning v2 can be sensitive to the specific environment (hardware, package versions). If you're not achieving reported results, consider running hyperparameter search tailored to your setup.
  
- **Epoch Selection**: The best performing model often appears before the final training epoch. Always save checkpoints and select the best one based on validation performance.
  
- **Memory Usage**: For larger models, you may need to adjust batch size or use gradient accumulation steps to fit training into available GPU memory.
  
- **Performance Considerations**: P-tuning v2 achieves better performance on small/medium-sized models and sequence tagging tasks compared to standard prompt tuning approaches.

Sources: [README.md:21-34]()

## Conclusion

P-tuning v2 provides a parameter-efficient way to adapt pre-trained language models to downstream tasks. By following the training procedures outlined in this guide, you can leverage the power of deep prompt tuning across a variety of NLP tasks while updating only a small fraction of the model parameters.

For further details on the model architecture and implementation, refer to the [Model Architecture](#2) section. For task-specific adaptations, see the [Task Adaptations](#3) section.

---

