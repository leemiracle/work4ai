<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 7 SAVEBench · fetched 2026-12-09 -->

# SAVEBench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [video_salmonn/SAVEBench/README](video_salmonn/SAVEBench/README)
- [video_salmonn/SAVEBench/audiovisualmatching_combined.json](video_salmonn/SAVEBench/audiovisualmatching_combined.json)
- [video_salmonn/SAVEBench/avsd_textformat_subset.json](video_salmonn/SAVEBench/avsd_textformat_subset.json)
- [video_salmonn/SAVEBench/ego4d_qa.json](video_salmonn/SAVEBench/ego4d_qa.json)
- [video_salmonn/SAVEBench/flickr30k_captions.json](video_salmonn/SAVEBench/flickr30k_captions.json)
- [video_salmonn/SAVEBench/how2_test.json](video_salmonn/SAVEBench/how2_test.json)
- [video_salmonn/SAVEBench/nextqa_test.json](video_salmonn/SAVEBench/nextqa_test.json)
- [video_salmonn/SAVEBench/presentation_qa.json](video_salmonn/SAVEBench/presentation_qa.json)
- [video_salmonn/SAVEBench/testdata_formatted.json](video_salmonn/SAVEBench/testdata_formatted.json)
- [video_salmonn/SAVEBench/testdev_balanced_questions_with_images.json](video_salmonn/SAVEBench/testdev_balanced_questions_with_images.json)
- [video_salmonn/SAVEBench/textvqa.json](video_salmonn/SAVEBench/textvqa.json)

</details>



SAVEBench is an evaluation suite for assessing audio-visual understanding capabilities in the SALMONN (Speech Audio Language Music Open Neural Network) system. It provides a comprehensive collection of benchmark tasks designed to evaluate how well the model can understand, interpret, and respond to multimodal inputs comprising audio, video, images, and text.

## Overview

SAVEBench provides a standardized way to evaluate Video SALMONN's performance across multiple audio-visual tasks. The benchmark is structured to test a wide range of capabilities through diverse datasets covering different aspects of multimodal understanding.

```mermaid
graph TB
    subgraph "SAVEBench"
        AVM["Audio-Visual Matching"]
        AVQA["Audio-Visual Question Answering"]
        IMG["Image Understanding Tasks"]
        AUD["Audio Understanding Tasks"]
        VQA["Video Question Answering"]
    end
    
    AVM --- |"Tests correspondence<br>between audio and video"| MATCH["audiovisualmatching_combined.json"]
    AVQA --- |"Audio-visual dialogue<br>understanding"| AVSD["avsd_textformat_subset.json"]
    AVQA --- |"Real-world video QA"| EGO["ego4d_qa.json"]
    AVQA --- |"Academic presentations"| PRES["presentation_qa.json"]
    IMG --- |"Image captioning"| FLICK["flickr30k_captions.json"]
    IMG --- |"Text in images"| TVQA["textvqa.json"]
    IMG --- |"General questions<br>about images"| GQA["testdev_balanced_questions_with_images.json"]
    AUD --- |"Sound source<br>identification"| SOUND["testdata_formatted.json"]
    VQA --- |"Next-generation<br>video QA"| NEXT["nextqa_test.json"]
    VQA --- |"Transcription QA"| HOW2["how2_test.json"]
```

Sources: [video_salmonn/SAVEBench/README]()

## Benchmark Tasks

SAVEBench encompasses the following benchmark tasks, each designed to test specific aspects of audio-visual understanding:

### 1. Audio-Visual Matching (AVM)

Evaluates the model's ability to determine if audio and visual content correspond to each other. The task requires understanding both audio and visual modalities to judge if they're compatible.

**Example Format:**
```json
{
    "image": ["path/to/video.mp4", "path/to/audio.wav"],
    "question": "Is the audio compatible with the video?",
    "answer": "Yes",
    "text": "The source of this sound in this scene is people belly laughing."
}
```

Sources: [video_salmonn/SAVEBench/audiovisualmatching_combined.json]()

### 2. Audio-Visual Sound Source Detection (AVSSD)

Tests the model's ability to identify the source of sounds in a given video scene.

**Example Format:**
```json
{
    "image": ["path/to/video.mp4", "path/to/audio.wav"],
    "question": "What is the source of the sound?",
    "answer": "The source of this sound in this scene is train whistling."
}
```

Sources: [video_salmonn/SAVEBench/testdata_formatted.json]()

### 3. Video Question Answering

Evaluates the model's ability to answer questions about video content, including understanding actions, objects, and events depicted in the videos.

**Example Format:**
```json
{
    "image": "1001/2579825280.mp4",
    "question": "why do the ladies take precaution while crossing from one end to the other",
    "answer": "walking on single plank bridge",
    "answer_candidates": [
        "trying out poses",
        "walking on single plank bridge",
        "posing for photograph",
        "protect the kids",
        "carry bikes"
    ]
}
```

Sources: [video_salmonn/SAVEBench/nextqa_test.json]()

### 4. Image Captioning and Visual Understanding

Tests the model's ability to generate textual descriptions of images and answer questions about visual content.

**Example Format:**
```json
{
    "image": "flickr30k/Images/1011572216.jpg",
    "question": "Write a short description about this image.",
    "answer": [
        "bride and groom walking side by side out of focus on pathway next to brick building",
        "A beautiful bride walking on a sidewalk with her new husband",
        "A recently married couple pose for the camera",
        "A groom and bride are standing arm in arm",
        "A couple getting married"
    ]
}
```

Sources: [video_salmonn/SAVEBench/flickr30k_captions.json]()

### 5. Audio-Visual Question Answering

Evaluates the model's ability to answer questions that require understanding both audio and visual content in videos.

#### 5.1 Ego4D-QA

Focuses on questions about first-person videos capturing everyday activities.

**Example Format:**
```json
{
    "image_name": [
        "14e96091-4011-4557-95b3-a195fb5c39d8__2.mp4",
        "14e96091-4011-4557-95b3-a195fb5c39d8__2.wav"
    ],
    "answer_candidates": [
        "A person talks to another individual.",
        "A person folds their hands together.",
        "A person operates a tablet.",
        "A person types with both hands.",
        "A person observes a man."
    ],
    "answer": "A person operates a tablet.",
    "question": "What action is performed by the same individual both before and after a conversation takes place?",
    "duration": [500.8864412879968, 519.1272512879968]
}
```

Sources: [video_salmonn/SAVEBench/ego4d_qa.json]()

#### 5.2 Presentation-QA

Focuses on questions about academic presentations, requiring understanding of both visual slides and spoken content.

**Example Format:**
```json
{
    "image_name": [
        "NIH-F1E8F/raw/NIH-F1E8F_729.86_755.04.mp4",
        "NIH-F1E8F/raw/NIH-F1E8F_729.86_755.04.wav"
    ],
    "question": "What was the outcome of the trial involving Aleglitazar in heart failure patients?",
    "answer": "The trial was stopped due to increased hospitalizations for heart failure.",
    "answer_candidates": [
        "Aleglitazar significantly reduced hospitalization for heart failure.",
        "The trial was stopped due to a lack of participants.",
        "Aleglitazar was found to be effective with no adverse events.",
        "The trial was stopped due to increased hospitalizations for heart failure.",
        "Aleglitazar was not tested on heart failure patients."
    ]
}
```

Sources: [video_salmonn/SAVEBench/presentation_qa.json]()

### 6. Speech Transcription and Understanding

Tests the model's ability to accurately transcribe spoken content from videos.

**Example Format:**
```json
{
    "image": [
        "-fZc293MpJk_3.33_3.68.mp4",
        "-fZc293MpJk_3.33_3.68.wav"
    ],
    "question": "Can you transcribe the speech into text, paying attention to the video?",
    "answer": "Hi!"
}
```

Sources: [video_salmonn/SAVEBench/how2_test.json]()

### 7. Text-in-Visual Question Answering

Evaluates the model's ability to read and answer questions about text appearing in images.

**Example Format:**
```json
{
    "dataset": "textvqa",
    "image": "003a8ae2ef43b901.jpg",
    "question": "what is the brand of this camera?",
    "answer": [
        "nous les gosses",
        "dakota",
        "clos culombu",
        "dakota digital",
        "dakota",
        "dakota",
        "dakota digital",
        "dakota digital",
        "dakota",
        "dakota"
    ]
}
```

Sources: [video_salmonn/SAVEBench/textvqa.json]()

## Integration with SALMONN System

SAVEBench is specifically designed to evaluate the Video SALMONN extension of the base SALMONN model. It serves as a comprehensive benchmarking tool to assess the model's performance across various audio-visual understanding tasks.

```mermaid
flowchart TD
    subgraph "SALMONN System"
        BASE["SALMONN Base Model"]
        VID["Video SALMONN Extension"]
        CONF["Configuration System"]
    end
    
    subgraph "Evaluation Systems"
        SAVEB["SAVEBench"]
        QA["Quality Assessment"]
    end
    
    subgraph "SAVEBench Tasks"
        AVM["Audio-Visual Matching"]
        AVSSD["Audio-Visual Sound Source Detection"]
        VQA["Video Question Answering"]
        IC["Image Captioning"]
        AVQA["Audio-Visual Question Answering"]
        ST["Speech Transcription"]
        TVQA["Text-Visual QA"]
    end
    
    BASE --> QA
    VID --> SAVEB
    CONF --> VID
    
    SAVEB --> AVM
    SAVEB --> AVSSD
    SAVEB --> VQA
    SAVEB --> IC
    SAVEB --> AVQA
    SAVEB --> ST
    SAVEB --> TVQA
    
    RESULTS["Performance Metrics"] <-- "Evaluation Results" --- AVM
    RESULTS <-- "Evaluation Results" --- AVSSD
    RESULTS <-- "Evaluation Results" --- VQA
    RESULTS <-- "Evaluation Results" --- IC
    RESULTS <-- "Evaluation Results" --- AVQA
    RESULTS <-- "Evaluation Results" --- ST
    RESULTS <-- "Evaluation Results" --- TVQA
```

Sources: [video_salmonn/SAVEBench/README]()

## Data Organization

SAVEBench organizes its data across multiple modalities:

### Audio Datasets
- LibriSpeech test clean full set
- Audio caps test full set

### Video Datasets
- NExTQA test set

### Image Datasets
- Flickr30k (standard 1k test set)
- TextVQA
- GQA (testdev balanced questions)

### Audio-Visual Datasets
- How2 test set
- Audio-Visual Sound Source Detection (AVSSD)
- Audio Visual Matching (AVM)
- Ego4D-QA
- Presentation-QA

## Benchmark Workflow

The typical workflow for using SAVEBench to evaluate Video SALMONN involves:

1. Loading the benchmark datasets
2. Running the Video SALMONN model on each task's inputs
3. Comparing model outputs against ground truth answers
4. Calculating task-specific performance metrics
5. Aggregating results across tasks to provide an overall assessment

```mermaid
sequenceDiagram
    participant U as User
    participant S as Video SALMONN
    participant B as SAVEBench
    participant D as Benchmark Datasets
    
    U->>S: Initialize model
    U->>B: Start evaluation
    B->>D: Load benchmark tasks
    
    loop For each task
        B->>D: Load next example
        D-->>B: Return input data
        B->>S: Process input (audio/video/image)
        S-->>B: Return model prediction
        B->>B: Compare with ground truth
    end
    
    B->>B: Calculate metrics
    B-->>U: Return evaluation results
```

Sources: [video_salmonn/SAVEBench/README](), [video_salmonn/SAVEBench/audiovisualmatching_combined.json](), [video_salmonn/SAVEBench/ego4d_qa.json]()

## Task Formats

The table below summarizes the different task formats in SAVEBench:

| Task | Input | Output | Dataset Files |
|------|-------|--------|--------------|
| Audio-Visual Matching | Video + Audio | Yes/No + Explanation | audiovisualmatching_combined.json |
| Sound Source Detection | Video + Audio | Text description | testdata_formatted.json |
| Video QA | Video | Multiple-choice answer | nextqa_test.json |
| Image Captioning | Image | Text description | flickr30k_captions.json |
| Text-Visual QA | Image | Text answer about visible text | textvqa.json |
| Ego4D-QA | Video + Audio | Multiple-choice answer | ego4d_qa.json |
| Presentation-QA | Video + Audio | Multiple-choice answer | presentation_qa.json |
| Speech Transcription | Video + Audio | Text transcription | how2_test.json |
| Visual QA | Image | Text answer | testdev_balanced_questions_with_images.json |

Sources: [video_salmonn/SAVEBench/README]()

## Summary

SAVEBench provides a comprehensive evaluation framework for assessing the multimodal understanding capabilities of the Video SALMONN model. Through its diverse set of tasks spanning audio, visual, and audio-visual understanding, it enables rigorous benchmarking of the model's performance across different aspects of multimodal comprehension. This structured evaluation approach helps identify strengths and weaknesses in the model's abilities to process and understand different modalities and their combinations.

---

