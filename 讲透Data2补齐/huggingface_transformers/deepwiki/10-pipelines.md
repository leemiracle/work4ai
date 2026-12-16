<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 10 Pipelines · fetched 2026-11-22 -->

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and scope

The `pipeline()` API provides task-oriented entry points to model inference. The `Pipeline` base class and task registry connect pipeline implementations with supported tasks and model classes. This page summarizes that routing and the relationship between pipeline families; implementation details are covered in the child pages. [src/transformers/pipelines/base.py:26-40](), [src/transformers/pipelines/__init__.py:49-63](), [src/transformers/pipelines/__init__.py:134-172]()

- For details on text generation, conversational inputs, chat templating, tool-call parsing, and streaming, see [Text & Conversational Pipelines](#10.1).
- For details on vision, audio, and multimodal tasks, see [Vision, Audio & Multimodal Pipelines](#10.2).

Sources: [src/transformers/pipelines/base.py:26-40](), [src/transformers/pipelines/__init__.py:49-63](), [src/transformers/pipelines/__init__.py:134-172]()

---

### Core architecture and task routing

`Pipeline` is the shared base class for task-specific pipeline implementations. The pipelines package exposes the base class, the registry, and helpers such as `load_model`; it also imports the concrete pipeline classes that implement supported tasks. [src/transformers/pipelines/base.py:26-40](), [src/transformers/pipelines/__init__.py:49-63](), [src/transformers/pipelines/__init__.py:64-90]()

The `SUPPORTED_TASKS` registry associates task names with an implementation class, supported PyTorch model classes, and, for the entries shown below, a default model and task type. `TASK_ALIASES` maps alternate names such as `sentiment-analysis` and `ner` to canonical task names. [src/transformers/pipelines/__init__.py:134-172]()

**Diagram: Task registry connects task names to pipeline implementations**

```mermaid
graph LR
    task["Task name"] --> registry["SUPPORTED_TASKS"]
    registry --> impl["impl"]
    registry --> models["pt model classes"]
    registry --> default["default model"]
    alias["TASK_ALIASES"] --> canonical["Canonical task"]
    canonical --> registry
    impl -.-> cls["TextClassificationPipeline"]
    models -.-> auto["AutoModelForSequenceClassification"]
```

Sources: [src/transformers/pipelines/__init__.py:134-172]()

### Pipeline execution and inputs

Pipeline implementations share a common base while specializing the task-specific handling of inputs and outputs. The base module imports model, tokenizer, processor, image-processor, and video-processor abstractions, and includes utilities for batching and padding inputs. [src/transformers/pipelines/base.py:32-57](), [src/transformers/pipelines/base.py:75-123](), [src/transformers/pipelines/base.py:126-180]()

For example, `TextGenerationPipeline` accepts text prompts and conversational message lists, while `AutomaticSpeechRecognitionPipeline` handles audio input. These are separate task implementations under the shared pipeline interface. [src/transformers/pipelines/text_generation.py:23-28](), [src/transformers/pipelines/automatic_speech_recognition.py:146-168]()

**Diagram: User-facing tasks mapped to code entities**

```mermaid
graph TD
    textTask["text-generation"] --> textClass["TextGenerationPipeline"]
    textClass --> textFile["pipelines/text_generation.py"]
    audioTask["automatic-speech-recognition"] --> asrClass["AutomaticSpeechRecognitionPipeline"]
    asrClass --> asrFile["pipelines/automatic_speech_recognition.py"]
    audioGenTask["text-to-audio"] --> audioGenClass["TextToAudioPipeline"]
    audioGenClass --> audioGenFile["pipelines/text_to_audio.py"]
    registry["SUPPORTED_TASKS"] --> textClass
    registry --> asrClass
    registry --> audioGenClass
```

Sources: [src/transformers/pipelines/__init__.py:49-63](), [src/transformers/pipelines/__init__.py:134-172](), [src/transformers/pipelines/text_generation.py:22-28](), [src/transformers/pipelines/automatic_speech_recognition.py:146-168](), [src/transformers/pipelines/text_to_audio.py:46-49]()

---

### Pipeline families

#### Text and conversational pipelines

Text-focused implementations include text generation, classification, and token classification. `TextGenerationPipeline` supports both text prompts and chat-form message lists; `pipeline()` routing connects task names to their implementations through the task registry. For details, see [Text & Conversational Pipelines](#10.1). [src/transformers/pipelines/text_generation.py:22-28](), [src/transformers/pipelines/__init__.py:77-85](), [src/transformers/pipelines/__init__.py:134-172]()

Sources: [src/transformers/pipelines/text_generation.py:22-28](), [src/transformers/pipelines/__init__.py:77-85](), [src/transformers/pipelines/__init__.py:134-172]()

#### Vision, audio, and multimodal pipelines

The package also provides implementations for audio, vision, video, and multimodal tasks. Examples include `AutomaticSpeechRecognitionPipeline`, `TextToAudioPipeline`, `ImageTextToTextPipeline`, and `AnyToAnyPipeline`. For details, see [Vision, Audio & Multimodal Pipelines](#10.2). [src/transformers/pipelines/__init__.py:49-51](), [src/transformers/pipelines/__init__.py:64-90](), [src/transformers/pipelines/automatic_speech_recognition.py:146-168](), [src/transformers/pipelines/text_to_audio.py:46-49]()

Sources: [src/transformers/pipelines/__init__.py:49-51](), [src/transformers/pipelines/__init__.py:64-90](), [src/transformers/pipelines/automatic_speech_recognition.py:146-168](), [src/transformers/pipelines/text_to_audio.py:46-49]()

---

### Representative pipelines

| Pipeline family | Representative implementation | Example task name | Child page |
|---|---|---|---|
| Text generation and conversation | `TextGenerationPipeline` | `text-generation` | [Text & Conversational Pipelines](#10.1) |
| Speech recognition | `AutomaticSpeechRecognitionPipeline` | `automatic-speech-recognition` | [Vision, Audio & Multimodal Pipelines](#10.2) |
| Text-to-audio generation | `TextToAudioPipeline` | `text-to-audio` | [Vision, Audio & Multimodal Pipelines](#10.2) |
| Image-text and general multimodal | `ImageTextToTextPipeline`, `AnyToAnyPipeline` | Registered by task | [Vision, Audio & Multimodal Pipelines](#10.2) |

Sources: [src/transformers/pipelines/__init__.py:49-90](), [src/transformers/pipelines/__init__.py:134-172](), [src/transformers/pipelines/text_generation.py:22-28](), [src/transformers/pipelines/automatic_speech_recognition.py:146-168](), [src/transformers/pipelines/text_to_audio.py:46-49]()

---

### Summary

The pipeline system groups model inference behind a shared `Pipeline` base and task-specific implementations. The task registry connects task identifiers to those implementations and their supported model classes. Consult the child pages for modality-specific behavior and implementation detail. [src/transformers/pipelines/base.py:26-40](), [src/transformers/pipelines/__init__.py:134-172]()

Sources: [src/transformers/pipelines/base.py:26-40](), [src/transformers/pipelines/__init__.py:134-172]()

---

