<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2-Audio · page 5 Model Evaluation · fetched 2026-11-18 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the evaluation framework for Qwen2-Audio models. It outlines the evaluation tasks, datasets, metrics, and processes used to assess model performance across various audio understanding and generation capabilities. For detailed information about specific evaluation tasks, please refer to the following subpages:

- [ASR Evaluation](#5.1) - Automatic Speech Recognition evaluation details
- [Emotion Recognition Evaluation](#5.2) - Speech Emotion Recognition evaluation details
- [Audio Chat Evaluation](#5.3) - Audio chat capabilities evaluation using AIR-Bench

Sources: [README.md:39-66](), [README_CN.md:41-68](), [eval_audio/EVALUATION.md:1-21]()

## Evaluation Tasks Overview

Qwen2-Audio models are evaluated on a diverse set of standard benchmarks covering different aspects of audio understanding and generation:

| Task | Description | Datasets | Metric |
|------|-------------|----------|--------|
| ASR | Automatic Speech Recognition | LibriSpeech, Common Voice, Fleurs, Aishell2 | WER (Word Error Rate) |
| S2TT | Speech-to-Text Translation | CoVoST2 | BLEU Score |
| SER | Speech Emotion Recognition | MELD | Accuracy (ACC) |
| VSC | Vocal Sound Classification | VocalSound | Accuracy (ACC) |
| AIR-Bench | Audio Intelligence & Reasoning Benchmark | Fisher, SpokenWOZ, IEMOCAP, Common Voice, Clotho, MusicCaps, AudioCaps | GPT-4 Evaluation |

The combination of these tasks provides a comprehensive assessment of the models' capabilities across different audio modalities, languages, and application scenarios.

Sources: [README.md:39-44](), [README_CN.md:41-46]()

## Evaluation Framework Architecture

The evaluation system follows a structured approach to assess model performance across different tasks:

```mermaid
flowchart TD
    subgraph "Datasets"
        ASRds["ASR Datasets
        (LibriSpeech, Common Voice, 
        Fleurs, Aishell2)"]
        S2TTds["S2TT Datasets
        (CoVoST2)"]
        SERds["SER Datasets
        (MELD)"]
        VSCds["VSC Datasets
        (VocalSound)"]
        Chatds["AIR-Bench Datasets
        (Fisher, SpokenWOZ, etc.)"]
    end
    
    subgraph "Evaluation Scripts"
        ASRscript["evaluate_asr.py"]
        STscript["evaluate_st.py"]
        Emotionscript["evaluate_emotion.py"]
        AQAscript["evaluate_aqa.py"]
        Chatscript["evaluate_chat.py"]
    end
    
    subgraph "Models"
        Base["Qwen2-Audio-7B"]
        Instruct["Qwen2-Audio-7B-Instruct"]
    end
    
    subgraph "Metrics"
        WER["Word Error Rate (WER)"]
        BLEU["BLEU Score"]
        ACC["Accuracy (ACC)"]
        GPT4["GPT-4 Evaluation"]
    end
    
    ASRds --> ASRscript
    S2TTds --> STscript
    SERds --> Emotionscript
    VSCds --> AQAscript
    Chatds --> Chatscript
    
    Base -->|Evaluate| ASRscript
    Base -->|Evaluate| STscript
    Base -->|Evaluate| Emotionscript
    Base -->|Evaluate| AQAscript
    
    Instruct -->|Evaluate| ASRscript
    Instruct -->|Evaluate| STscript
    Instruct -->|Evaluate| Emotionscript
    Instruct -->|Evaluate| AQAscript
    Instruct -->|Evaluate| Chatscript
    
    ASRscript --> WER
    STscript --> BLEU
    Emotionscript --> ACC
    AQAscript --> ACC
    Chatscript --> GPT4
    
    WER --> Results["Evaluation Results"]
    BLEU --> Results
    ACC --> Results
    GPT4 --> Results
```

The framework uses distributed evaluation scripts that load datasets, process them through the models, and compute appropriate metrics for each task. Results are collected and compared with other state-of-the-art models.

Sources: [eval_audio/EVALUATION.md:19-172](), [README.md:45-66](), [README_CN.md:47-68]()

## Evaluation Process Flow

The following diagram illustrates the typical flow of the evaluation process:

```mermaid
sequenceDiagram
    participant User
    participant DistLauncher as "torch.distributed.launch"
    participant EvalScript as "Evaluation Script"
    participant Model as "Qwen2-Audio Model"
    participant DataLoader
    participant MetricCalculator
    
    User->>DistLauncher: Launch with nproc_per_node
    DistLauncher->>EvalScript: Run with distributed setup
    EvalScript->>DataLoader: Load dataset samples
    EvalScript->>Model: Load model checkpoint
    
    loop For each batch
        DataLoader->>EvalScript: Provide batch
        EvalScript->>Model: Forward pass
        Model->>EvalScript: Model outputs
        EvalScript->>MetricCalculator: Compute metrics
    end
    
    MetricCalculator->>EvalScript: Aggregate metrics
    EvalScript->>User: Return evaluation results
```

This process is designed to efficiently evaluate models on large datasets using distributed processing, which significantly reduces evaluation time.

Sources: [eval_audio/EVALUATION.md:46-58](), [eval_audio/EVALUATION.md:76-85](), [eval_audio/EVALUATION.md:108-116](), [eval_audio/EVALUATION.md:138-146](), [eval_audio/EVALUATION.md:164-172]()

## Evaluation Tasks and Datasets

### Automatic Speech Recognition (ASR)

ASR evaluation measures the model's ability to transcribe spoken language into text accurately. The evaluation is performed on multiple datasets covering different languages, accents, and recording conditions:

- **LibriSpeech**: English audiobook recordings (dev-clean, dev-other, test-clean, test-other splits)
- **Common Voice 15**: Multilingual dataset (en, zh, yue, fr)
- **Fleurs**: Multilingual dataset (zh)
- **Aishell2**: Mandarin Chinese dataset (Mic, iOS, Android)

Performance is measured using Word Error Rate (WER), where lower values indicate better performance.

Sources: [README.md:54-62](), [README_CN.md:56-64](), [eval_audio/EVALUATION.md:19-58]()

### Speech-to-Text Translation (S2TT)

S2TT evaluation assesses the model's ability to translate spoken content from one language to another. The evaluation uses:

- **CoVoST2**: A multilingual speech-to-text translation dataset covering various language pairs (en-de, de-en, en-zh, zh-en, es-en, fr-en, it-en)

Performance is measured using BLEU scores, where higher values indicate better translation quality.

Sources: [README.md:55-63](), [README_CN.md:57-65](), [eval_audio/EVALUATION.md:59-85]()

### Speech Emotion Recognition (SER)

SER evaluation tests the model's ability to recognize emotions from speech:

- **MELD**: Multimodal EmotionLines Dataset containing emotion labels for dialogues

Performance is measured using accuracy (ACC), with higher values indicating better emotion recognition capabilities.

Sources: [README.md:63](), [README_CN.md:65](), [eval_audio/EVALUATION.md:87-116]()

### Vocal Sound Classification (VSC)

VSC evaluation focuses on the model's ability to classify non-verbal vocal sounds:

- **VocalSound**: A dataset containing various non-verbal human vocal sounds

Performance is measured using accuracy (ACC), with higher values indicating better classification performance.

Sources: [README.md:63](), [README_CN.md:65](), [eval_audio/EVALUATION.md:119-146]()

### Audio Intelligence & Reasoning (AIR-Bench)

AIR-Bench evaluates the model's comprehensive audio understanding and reasoning capabilities across various scenarios:

- **Chat-Benchmark-Speech**: Evaluates speech understanding using Fisher, SpokenWOZ, IEMOCAP, and Common Voice datasets
- **Chat-Benchmark-Sound**: Evaluates environmental sound understanding using Clotho dataset
- **Chat-Benchmark-Music**: Evaluates music understanding using MusicCaps dataset
- **Chat-Benchmark-Mixed-Audio**: Evaluates mixed audio understanding using Common Voice, AudioCaps, and MusicCaps

Performance is measured through GPT-4 evaluation, which assesses the quality, relevance, and accuracy of the model's responses.

Sources: [README.md:64](), [README_CN.md:66](), [eval_audio/EVALUATION.md:148-172]()

## Evaluation Results

Qwen2-Audio models have demonstrated strong performance across all evaluation tasks. The radar chart below shows the comparative performance of Qwen2-Audio against other audio-language models:

```mermaid
%%{init: {"flowchart": {"curve": "linear", "defaultRenderer": "classic"}} }%%
graph TD
    subgraph "Radar Chart Representation"
        Performance["<strong>Performance Comparison</strong>
        - ASR (Qwen2-Audio: Strong)
        - S2TT (Qwen2-Audio: Strong)
        - SER (Qwen2-Audio: Competitive)
        - VSC (Qwen2-Audio: Best)
        - AIR-Bench (Qwen2-Audio: Best)"]
    end
```

Key results include:
- **ASR**: WER of 1.7 (dev-clean), 3.6 (dev-other), 1.7 (test-clean), 4.0 (test-other) on LibriSpeech
- **S2TT**: BLEU scores of 29.6 (en-de), 33.6 (de-en), 45.6 (en-zh), 24.0 (zh-en) on CoVoST2
- **SER**: 53.5% accuracy on MELD
- **VSC**: 93.95% accuracy on VocalSound
- **AIR-Bench**: GPT-4 evaluation scores of 7.24 (Speech), 6.83 (Sound), 6.73 (Music), 6.42 (Mixed-Audio)

Full evaluation results are available in the README, showing Qwen2-Audio's performance compared to other models like SpeechT5, SALMONN, Whisper, and Gemini-1.5-pro.

Sources: [README.md:45-66](), [README_CN.md:47-68]()

## Running Evaluations

To reproduce the evaluation results, you'll need to:

1. Install the required dependencies:
```bash
pip install evaluate sacrebleu==1.5.1 edit_distance editdistance jiwer scikit-image textdistance sed_eval more_itertools zhconv
```

2. Download and prepare the evaluation datasets

3. Run the appropriate evaluation script for each task using distributed processing:

```bash
python -m torch.distributed.launch --use_env \
    --nproc_per_node 8 --nnodes 1 \
    evaluate_asr.py \
    --checkpoint [model_checkpoint] \
    --dataset [dataset_name] \
    --batch-size 20 \
    --num-workers 2
```

The repository provides specific instructions for setting up and running evaluations for each task in the [eval_audio/EVALUATION.md]() file.

Sources: [eval_audio/EVALUATION.md:1-172]()

## Evaluation Framework Components

The evaluation framework consists of several key components:

```mermaid
classDiagram
    class EvaluationScript {
        +parse_args()
        +setup_distributed()
        +load_model(checkpoint)
        +load_dataset(dataset_name)
        +run_evaluation()
        +compute_metrics()
        +report_results()
    }
    
    class DatasetLoader {
        +load_dataset(dataset_name)
        +tokenize_references()
        +preprocess_audio()
    }
    
    class ModelWrapper {
        +load_model(checkpoint)
        +forward_pass(inputs)
        +tokenize_outputs()
        +batch_inference()
    }
    
    class MetricsCalculator {
        +compute_wer()
        +compute_bleu()
        +compute_accuracy()
        +compute_gpt4_score()
    }
    
    EvaluationScript --> DatasetLoader: uses
    EvaluationScript --> ModelWrapper: uses
    EvaluationScript --> MetricsCalculator: uses
    
    DatasetLoader --> ModelWrapper: provides data to
    ModelWrapper --> MetricsCalculator: provides outputs to
```

These components work together to facilitate a standardized and efficient evaluation process across different tasks and datasets.

Sources: [eval_audio/EVALUATION.md:46-58](), [eval_audio/EVALUATION.md:76-85](), [eval_audio/EVALUATION.md:108-116](), [eval_audio/EVALUATION.md:138-146](), [eval_audio/EVALUATION.md:164-172]()

## Conclusion

The Qwen2-Audio evaluation system provides a comprehensive framework for assessing model performance across a wide range of audio understanding and generation tasks. The results demonstrate that Qwen2-Audio models achieve state-of-the-art performance on many benchmarks, particularly in ASR, S2TT, VSC, and AIR-Bench tasks.

The evaluation framework is designed to be extensible and reproducible, allowing for consistent assessment of model improvements and comparisons with other approaches. By covering diverse tasks and datasets, the evaluation system ensures that Qwen2-Audio models are robust and versatile across different applications and use cases.

Sources: [README.md:39-66](), [README_CN.md:41-68](), [eval_audio/EVALUATION.md:1-172]()

---

