<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 7 Downstream Tasks · fetched 2026-11-26 -->

# Downstream Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune_examples/info_extract/data_process.py](finetune_examples/info_extract/data_process.py)
- [finetune_examples/info_extract/finetune_IE_task.ipynb](finetune_examples/info_extract/finetune_IE_task.ipynb)

</details>



This document describes how to fine-tune the ChatLM-mini-Chinese model for specific downstream tasks beyond its general chat capabilities. While the model is primarily designed for Chinese dialogue, it can be adapted to perform various specialized tasks through targeted fine-tuning. For information about the core model training process, see [Model Training](#5).

## 1. Introduction to Downstream Tasks

Downstream tasks are specific applications that leverage the language understanding capabilities of pre-trained models for targeted purposes. The ChatLM-mini-Chinese model, despite being only 0.2B parameters, can be effectively fine-tuned for specialized tasks while maintaining its core dialogue abilities.

The repository demonstrates this capability through a detailed example of fine-tuning for triplet information extraction, but the approach can be extended to other tasks such as classification, summarization, or other extraction tasks.

Sources: [README.md:417-441]()

## 2. The Fine-tuning Process for Downstream Tasks

### 2.1 General Workflow

The process of fine-tuning the ChatLM-mini-Chinese model for downstream tasks follows this general workflow:

```mermaid
flowchart TD
    subgraph DataPrep["Data Preparation"]
        RawData["Raw Task Data"] -->|Preprocessing| FormattedData["Formatted Prompt-Response Pairs"]
        FormattedData --> ParquetFormat["Parquet File Format"]
    end
    
    subgraph FineTuningProcess["Fine-tuning Process"]
        PretrainedModel["Pre-trained ChatLM-mini-Chinese Model"] --> ModelConfig["Configure Fine-tuning Parameters"]
        ParquetFormat --> DatasetPrep["Prepare Dataset with encode_fn"]
        ModelConfig --> Trainer["Initialize Seq2SeqTrainer"]
        DatasetPrep --> Trainer
        Trainer --> TrainModel["Fine-tune Model"]
        TrainModel --> SaveModel["Save Fine-tuned Model"]
    end
    
    subgraph Inference["Inference"]
        SaveModel --> LoadModel["Load Fine-tuned Model"]
        LoadModel --> RunInference["Run Inference on New Data"]
        RunInference --> TaskOutput["Task-specific Output"]
    end
    
    DataPrep --> FineTuningProcess
    FineTuningProcess --> Inference
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:45-62](), [finetune_examples/info_extract/finetune_IE_task.ipynb:70-155]()

### 2.2 Fine-tuning Configuration

ChatLM-mini-Chinese uses the `SFTconfig` class to configure fine-tuning parameters. Key parameters include:

```
finetune_from_ckp_file: Path to the pre-trained model
sft_train_file: Path to the fine-tuning dataset
output_dir: Directory to save the fine-tuned model
max_seq_len: Maximum sequence length
batch_size: Training batch size
gradient_accumulation_steps: Number of steps to accumulate gradients
learning_rate: Learning rate for fine-tuning
num_train_epochs: Number of training epochs
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:164-176]()

## 3. Information Extraction Example

The repository provides a comprehensive example of fine-tuning the model for triplet information extraction, which involves identifying subject-predicate-object triplets from Chinese text.

### 3.1 Task Description

Triplet information extraction involves extracting structured information from unstructured text in the form of (subject, predicate, object) triplets. For example:

**Input text:** "《写生随笔》是冶金工业2006年出版的图书，作者是张来亮"  
**Expected output:** "[(写生随笔,作者,张来亮),(写生随笔,出版社,冶金工业)]"

The task demonstrates how the model can be fine-tuned to perform structured information extraction while maintaining its general dialogue capabilities.

Sources: [README.md:418-420](), [finetune_examples/info_extract/finetune_IE_task.ipynb:219-226]()

### 3.2 Data Format and Processing

```mermaid
flowchart TB
    subgraph RawData["Raw Information Extraction Data"]
        BaiduDataset["Baidu Triplet Extraction Dataset"]
    end
    
    subgraph DataProcessing["Data Processing"]
        RawData --> CleanData["Clean Raw Data"]
        CleanData --> FormatPrompt["Format as Prompt-Response Pairs"]
        FormatPrompt --> SplitData["Split into Train/Dev/Test"]
    end
    
    subgraph TrainingData["Training Data Format"]
        SplitData --> PromptFormat["Prompt: '请抽取出给定句子中的所有三元组。给定句子：{text}'"]
        PromptFormat --> ResponseFormat["Response: [(subject,predicate,object),...]"]
        ResponseFormat --> TrainingDataset["JSON Training Dataset"]
    end
    
    DataProcessing --> TrainingData
```

The data processing pipeline transforms the raw triplet extraction data into a format suitable for fine-tuning:

1. The raw data is processed to extract and clean triplets from text
2. Data is formatted as prompt-response pairs where:
   - The prompt is structured as: "请抽取出给定句子中的所有三元组。给定句子：{text}"
   - The response is formatted as a list of triplets: "[(subject,predicate,object),...]"
3. The processed data is split into training, development, and test sets

Sources: [finetune_examples/info_extract/data_process.py:89-146](), [finetune_examples/info_extract/finetune_IE_task.ipynb:45-62]()

### 3.3 Fine-tuning Implementation

The fine-tuning process leverages the Hugging Face `Seq2SeqTrainer` to train the model:

```mermaid
flowchart TD
    subgraph ModelLoading["Model and Tokenizer Loading"]
        LoadTokenizer["Load PreTrainedTokenizerFast"] --> LoadModel["Load Pre-trained TextToTextModel"]
    end
    
    subgraph DatasetPreparation["Dataset Preparation"]
        ProcessDataset["Process Dataset with encode_fn"] --> DataCollator["Initialize DataCollatorForSeq2Seq"]
    end
    
    subgraph TrainingSetup["Training Setup"]
        GenConfig["Configure GenerationConfig"] --> TrainArgs["Set Seq2SeqTrainingArguments"]
        TrainArgs --> InitTrainer["Initialize Seq2SeqTrainer"]
    end
    
    subgraph TrainingProcess["Training Process"]
        StartTraining["Start Training"] --> SaveCheckpoints["Save Checkpoints"]
        SaveCheckpoints --> LogLoss["Log Training Loss"]
        LogLoss --> SaveFinalModel["Save Final Model"]
    end
    
    ModelLoading --> DatasetPreparation
    DatasetPreparation --> TrainingSetup
    TrainingSetup --> TrainingProcess
```

Key implementation details:
- The model is loaded from a pre-trained checkpoint
- The dataset is processed with the tokenizer's `encode_plus` function
- Training uses `Seq2SeqTrainer` with `DataCollatorForSeq2Seq` for efficient batch processing
- Custom generation configuration is used to control model output behavior

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:70-155]()

### 3.4 Evaluation and Results

The fine-tuned model is evaluated on a test set from the Baidu triplet extraction dataset. Results are reported using standard metrics:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-Chinese-0.2B fine-tuned | 0.74 | 0.75 | 0.73 |
| ChatLM-Chinese-0.2B without pre-training | 0.51 | 0.53 | 0.49 |
| Traditional deep learning method | 0.80 | 0.79 | 80.1 |

The evaluation demonstrates that the fine-tuned model achieves good performance on the extraction task. Importantly, the fine-tuned model maintains its general dialogue capabilities even after specialization.

Sources: [README.md:432-441](), [finetune_examples/info_extract/finetune_IE_task.ipynb:395-416]()

### 3.5 Post-Processing Output

The model outputs triplets in a structured text format that requires parsing. The repository provides utility functions for this purpose:

```python
def text_to_spo_list(sentence: str) -> str:
    '''
    Convert output text to SPO list, time complexity: O(n)
    '''
    # Implementation processes the text format [(s,p,o),(s,p,o),...] 
    # into a list of tuples [(s,p,o),...]
```

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:240-266]()

## 4. Maintaining Dialogue Capabilities

One key advantage of the ChatLM-mini-Chinese model is that it retains its general dialogue capabilities even after fine-tuning for specific tasks. This allows the model to handle both specialized tasks and general conversations with a single model.

The repository demonstrates this by showing examples of the fine-tuned information extraction model responding to general chat queries:

```
User: "你好"
Model: "你好，有什么我可以帮你的吗？"

User: "请抽取出给定句子中的所有三元组。给定句子：江苏省赣榆海洋经济开发区位于赣榆区青口镇临海而建，2003年1月28日，经江苏省人民政府《关于同意设立赣榆海洋经济开发区的批复》（苏政复〔2003〕14号）文件批准为全省首家省级海洋经济开发区，"
Model: "[(江苏省赣榆海洋经济开发区,成立日期,2003年1月28日)]"

User: "如何看待最近南方天气突然变冷？"
Model: "南方地区气候干燥，气候寒冷，冬季寒冷，夏季炎热，冬季寒冷的原因很多，可能是由于全球气候变暖导致的。..."
```

This multi-task capability makes the model more versatile and efficient, as it can handle both specialized tasks and general conversations without the need for multiple models.

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:420-439](), [README.md:428-429]()

## 5. Best Practices for Fine-tuning

Based on the repository's implementation, here are best practices for fine-tuning the ChatLM-mini-Chinese model for downstream tasks:

1. **Data Formatting**: Format your task as a Text-to-Text problem with structured prompts
2. **Learning Rate**: Use a relatively low learning rate (1e-5 to 5e-5) for fine-tuning
3. **Add EOS Token**: Always add the `[EOS]` token to both prompts and responses during fine-tuning
4. **Sequence Length**: Keep sequence lengths reasonable (512 tokens or less) to optimize training efficiency
5. **Model Integration**: Configure the ChatBot class to load your fine-tuned model for inference
6. **Task Preservation**: Remember that fine-tuning for a specific task will not eliminate the model's general dialogue capabilities

Sources: [finetune_examples/info_extract/finetune_IE_task.ipynb:164-176](), [README.md:194-196]()

## 6. Other Potential Downstream Tasks

While the repository specifically demonstrates triplet information extraction, the same fine-tuning approach can be applied to other downstream tasks such as:

1. **Text Classification**: Sentiment analysis, topic classification, intent recognition
2. **Named Entity Recognition**: Identifying entities like organizations, people, and locations
3. **Text Summarization**: Generating concise summaries of longer texts
4. **Question Answering**: Extracting answers from context paragraphs
5. **Text Generation**: Creating structured content like poems, code, or formatted text

The implementation would follow a similar pattern to the information extraction example, with task-specific data preparation and evaluation methods.

Sources: [README.md:417-441]()

## 7. Conclusion

Fine-tuning the ChatLM-mini-Chinese model for downstream tasks demonstrates its versatility despite its compact size (0.2B parameters). The repository provides a detailed example for triplet information extraction that can serve as a template for other tasks.

The key advantage of this approach is that it allows the model to perform specialized tasks while maintaining its general dialogue capabilities, making it more efficient and versatile for a range of applications.

Sources: [README.md:32-33](), [README.md:417-441]()

---

