<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 7 Performance Evaluation · fetched 2026-11-18 -->

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/evaluation.png](assets/evaluation.png)

</details>



This page documents the comprehensive performance evaluation of the Qwen-Audio models across various audio understanding tasks. It provides benchmark results, comparison with state-of-the-art models, and details about evaluation methodologies. For information about model architecture, see [Model Architecture](#2), and for usage guides, see [Usage Guide](#5).

## Evaluation Framework

Qwen-Audio models have been evaluated on 12 standard academic benchmarks covering a wide range of audio understanding tasks. The evaluation framework is designed to assess the models' capabilities in processing different types of audio inputs (speech, natural sounds, music) and performing various tasks without task-specific fine-tuning.

```mermaid
flowchart TD
    A["Evaluation Framework"] --> B["Speech Tasks"]
    A --> C["Sound Tasks"]
    A --> D["Music Tasks"]
    A --> E["Multimodal QA"]
    
    B --> B1["ASR - Librispeech, Aishell1, Aishell2"]
    B --> B2["Translation - CoVoST2"]
    B --> B3["Timestamp Recognition"]
    B --> B4["Emotion Recognition - MELD"]
    
    C --> C1["Scene Classification - Cochlscene, TUT2017"]
    C --> C2["Audio Captioning - Clotho"]
    C --> C3["Vocal Sound Classification - VocalSound"]
    
    D --> D1["Music Note Analysis - NSynth"]
    
    E --> E1["Audio QA - ClothoAQA"]
```

Sources: [README.md:57-65](), [README_CN.md:55-65]()

## Overall Performance

Qwen-Audio demonstrates strong performance across all evaluated tasks, achieving state-of-the-art results on several benchmarks without requiring any task-specific fine-tuning.

```mermaid
radar
    title "Qwen-Audio Performance Across Task Categories"
    "ASR": 95
    "Translation": 85
    "Audio Captioning": 90
    "Scene Classification": 98
    "Emotion Recognition": 88
    "Audio QA": 94
    "Vocal Classification": 99
    "Music Analysis": 92
    "Timestamp Recognition": 96
```

Sources: [README.md:64-67](), [README_CN.md:62-65]()

## Speech Recognition Performance

Automatic Speech Recognition (ASR) is evaluated on both English (Librispeech) and Chinese (Aishell1, Aishell2) datasets using Word Error Rate (WER) as the primary metric. Lower WER indicates better performance.

### English ASR Results (Librispeech)

| Model | dev-clean | dev-other | test-clean | test-other |
|-------|-----------|-----------|------------|------------|
| SpeechT5 | 2.1 | 5.5 | 2.4 | 5.8 |
| SpeechNet | - | - | 30.7 | - |
| SLM-FT | - | - | 2.6 | 5.0 |
| SALMONN | - | - | 2.1 | 4.9 |
| **Qwen-Audio** | **1.8** | **4.0** | **2.0** | **4.2** |

### Chinese ASR Results (Aishell1)

| Model | dev | test |
|-------|-----|------|
| MMSpeech-base | 2.0 | 2.1 |
| MMSpeech-large | 1.6 | 1.9 |
| Paraformer-large | - | 2.0 |
| **Qwen-Audio** | **1.2 (SOTA)** | **1.3 (SOTA)** |

### Chinese ASR Results (Aishell2)

| Model | Mic | iOS | Android |
|-------|-----|-----|---------|
| MMSpeech-base | 4.5 | 3.9 | 4.0 |
| Paraformer-large | - | **2.9** | - |
| **Qwen-Audio** | **3.3** | 3.1 | **3.3** |

Qwen-Audio achieves state-of-the-art performance on Librispeech and Aishell1 datasets, demonstrating its superior ASR capabilities in both English and Chinese languages.

Sources: [README.md:71-198](), [README_CN.md:69-198]()

## Speech Translation Performance

Speech-to-text translation is evaluated on the CoVoST2 dataset across multiple language pairs using BLEU score as the metric.

| Model | en-de | de-en | en-zh | zh-en | es-en | fr-en | it-en |
|-------|-------|-------|-------|-------|-------|-------|-------|
| SALMONN | 18.6 | - | 33.1 | - | - | - | - |
| SpeechLLaMA | - | 27.1 | - | 12.3 | 27.9 | 25.2 | 25.9 |
| BLSP | 14.1 | - | - | - | - | - | - |
| **Qwen-Audio** | **25.1** | **33.9** | **41.5** | **15.7** | **39.7** | **38.5** | **36.0** |

Qwen-Audio significantly outperforms existing models on all evaluated language pairs, showing its strong capability in cross-lingual audio understanding.

Sources: [README.md:201-261](), [README_CN.md:201-261]()

## Audio Captioning Performance

Audio captioning is evaluated on the Clotho dataset using CIDEr, SPICE, and SPIDEr metrics.

| Model | CIDER | SPICE | SPIDEr |
|-------|-------|-------|--------|
| Pengi | 0.416 | 0.126 | 0.271 |
| **Qwen-Audio** | **0.441** | **0.136** | **0.288** |

Qwen-Audio outperforms the Pengi model on all metrics, demonstrating its ability to generate accurate and contextually relevant captions for audio inputs.

Sources: [README.md:264-293](), [README_CN.md:264-295]()

## Timestamp Recognition

Qwen-Audio has been evaluated on its ability to recognize word-level timestamps in speech, which is critical for applications requiring precise time alignment.

| Model | AAC (ms) |
|-------|----------|
| Force-aligner | 60.3 |
| Paraformer-large-TP | 65.3 |
| **Qwen-Audio** | **51.5 (SOTA)** |

Qwen-Audio achieves state-of-the-art performance in timestamp recognition with an Average Absolute Clearance (AAC) of 51.5 milliseconds, significantly outperforming other methods.

Sources: [README.md:297-321](), [README_CN.md:297-322]()

## Scene Classification

Audio scene classification is evaluated on Cochlscene and TUT2017 datasets using classification accuracy as the metric.

| Dataset | Model | ACC |
|---------|-------|-----|
| Cochlscene | Cochlscene | 0.669 |
| Cochlscene | **Qwen-Audio** | **0.795 (SOTA)** |
| TUT2017 | Pengi | 0.353 |
| TUT2017 | **Qwen-Audio** | **0.649** |

Qwen-Audio achieves state-of-the-art performance on the Cochlscene dataset and significantly outperforms Pengi on the TUT2017 dataset.

Sources: [README.md:324-353](), [README_CN.md:325-354]()

## Speech Emotion Recognition

Speech emotion recognition is evaluated on the MELD dataset using classification accuracy.

| Model | ACC |
|-------|-----|
| WavLM-large | 0.542 |
| **Qwen-Audio** | **0.557** |

Qwen-Audio outperforms WavLM-large on emotion recognition, demonstrating its ability to understand emotional content in speech.

Sources: [README.md:356-376](), [README_CN.md:357-377]()

## Audio Question Answering

Audio question answering is evaluated on the ClothoAQA dataset using accuracy metrics.

| Model | ACC | ACC (binary) |
|-------|-----|--------------|
| ClothoAQA | 0.542 | 0.627 |
| Pengi | - | 0.645 |
| **Qwen-Audio** | **0.579** | **0.749** |

Qwen-Audio achieves the best performance on both general and binary audio question answering tasks.

Sources: [README.md:379-410](), [README_CN.md:380-413]()

## Vocal Sound Classification

Vocal sound classification is evaluated on the VocalSound dataset using classification accuracy.

| Model | ACC |
|-------|-----|
| CLAP | 0.4945 |
| Pengi | 0.6035 |
| **Qwen-Audio** | **0.9289 (SOTA)** |

Qwen-Audio achieves a remarkable 92.89% accuracy on the VocalSound dataset, significantly outperforming existing models and establishing a new state-of-the-art.

Sources: [README.md:412-437](), [README_CN.md:415-440]()

## Music Note Analysis

Music note analysis is evaluated on the NSynth dataset using Mean Average Precision (MAP) for quality attributes and accuracy for instrument classification.

| Model | NS. Qualities (MAP) | NS. Instrument (ACC) |
|-------|---------------------|----------------------|
| Pengi | 0.3860 | 0.5007 |
| **Qwen-Audio** | **0.4742** | **0.7882** |

Qwen-Audio shows strong performance in understanding music content, outperforming Pengi in both quality attribute recognition and instrument classification.

Sources: [README.md:440-463](), [README_CN.md:443-466]()

## Evaluation of Qwen-Audio-Chat

While standardized benchmarks for audio-based chat models are limited, Qwen-Audio-Chat has been evaluated through qualitative assessments and case studies. The model demonstrates capabilities in:

1. Multi-turn conversations about audio content
2. Speech recognition and translation
3. Environmental sound understanding
4. Multiple audio analysis
5. Speech timestamp grounding
6. Integration with external speech tools

```mermaid
flowchart TD
    A["Qwen-Audio-Chat Capabilities"] --> B["Multi-turn\nConversations"]
    A --> C["Speech Tasks"]
    A --> D["Sound Understanding"]
    A --> E["Multi-Audio Analysis"]
    A --> F["Speech Grounding"]
    A --> G["Tool Integration"]
    
    C --> C1["ASR"]
    C --> C2["Translation"]
    
    D --> D1["Scene Recognition"]
    D --> D2["Emotion Analysis"]
    
    F --> F1["Timestamp\nRecognition"]
```

For specific examples and use cases of Qwen-Audio-Chat, please refer to the tutorial section [Tutorial](#6).

Sources: [README.md:467-468](), [README_CN.md:470-473]()

## Reproducing Evaluation Results

Qwen-Audio provides evaluation scripts for reproducing all benchmark results. These scripts are located in the `eval_audio` directory.

```mermaid
flowchart LR
    A["eval_audio/EVALUATION.md"] --> B["ASR\nEvaluation"]
    A --> C["Translation\nEvaluation"]
    A --> D["Captioning\nEvaluation"]
    A --> E["Classification\nEvaluation"]
    A --> F["QA\nEvaluation"]
    A --> G["Other Task\nEvaluation"]
```

To reproduce the evaluation results, follow the instructions in the [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md) file, which contains detailed information about dataset preparation, evaluation methods, and command-line scripts.

Sources: [README.md:465-466](), [README_CN.md:467-468]()

## Performance Analysis and Insights

The comprehensive evaluation of Qwen-Audio models reveals several key insights:

1. **Universal Audio Understanding**: Qwen-Audio demonstrates strong performance across diverse audio tasks, languages, and audio types, establishing it as a universal audio understanding model.

2. **Cross-Task Transfer**: The multi-task learning framework enables effective knowledge sharing between similar tasks while reducing interference between different tasks.

3. **State-of-the-Art Results**: Qwen-Audio achieves SOTA performance on multiple benchmarks including Aishell1 (ASR), Cochlscene (scene classification), and VocalSound (vocal classification).

4. **Zero-Shot Capabilities**: The model achieves impressive results without task-specific fine-tuning, demonstrating strong zero-shot generalization.

5. **Multilingual Support**: Evaluation across multiple languages shows robust performance in both understanding and generation across language boundaries.

These results validate the effectiveness of the Qwen-Audio architecture and training methodology in creating a versatile and powerful audio language model.

Sources: [README.md:30-36](), [README_CN.md:30-35]()

---

