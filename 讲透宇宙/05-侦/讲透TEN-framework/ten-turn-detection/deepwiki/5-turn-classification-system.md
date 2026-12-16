<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 5 Turn Classification System · fetched 2026-11-25 -->

# Turn Classification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/turn_detection.svg](images/turn_detection.svg)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document describes the three-state turn classification system that forms the core of TEN Turn Detection. It explains how the system analyzes conversational input using semantic understanding to classify utterances into `finished`, `wait`, or `unfinished` states, and details the decision logic behind each classification.

For implementation details of the inference pipeline, see [Implementation Reference](#6). For information about individual state definitions and examples, see subsections [Finished State](#5.1), [Wait State](#5.2), and [Unfinished State](#5.3). For model architecture and transformer details, see [Model Details](#4).

---

## Classification States Overview

The TEN Turn Detection system categorizes conversational input into three mutually exclusive states, each representing a distinct conversational intent and triggering specific AI behaviors.

| State | Definition | User Intent | AI Action |
|-------|-----------|-------------|-----------|
| `finished` | Complete thought expressed with natural ending signals | Expects AI response | Start speaking / Generate response |
| `wait` | Explicit pause instruction or silence request | Wants AI to remain silent | Keep listening / No output |
| `unfinished` | Incomplete utterance with intent to continue | Not ready for AI response | Keep listening / Wait for more input |

The classification system is bilingual, supporting both English and Chinese with high accuracy across all three states. Each state is detected through deep semantic analysis rather than simple pattern matching or acoustic features.

**Sources:** [README.md:80-88](), [README.md:119-129]()

---

## System Architecture

The following diagram illustrates the classification pipeline from input processing through semantic analysis to state classification, showing the key code components involved:

```mermaid
graph TB
    Input["User Input Text"]
    System["Optional System Prompt<br/>(--system argument)"]
    
    subgraph "inference.py"
        ParseArgs["parse_args()<br/>lines 14-31"]
        LoadModel["load_model()<br/>lines 33-55"]
        InferFunc["infer()<br/>lines 57-89"]
    end
    
    subgraph "Model Components"
        Tokenizer["AutoTokenizer<br/>from_pretrained"]
        Model["AutoModelForCausalLM<br/>Qwen2.5-7B<br/>torch.bfloat16"]
    end
    
    subgraph "Inference Pipeline"
        ChatTemplate["apply_chat_template()<br/>line 71-75"]
        Generate["model.generate()<br/>max_new_tokens=1<br/>lines 78-85"]
        Decode["tokenizer.decode()<br/>lines 87-89"]
    end
    
    subgraph "Classification Output"
        Finished["'finished'"]
        Wait["'wait'"]
        Unfinished["'unfinished'"]
    end
    
    Input --> ParseArgs
    System --> ParseArgs
    ParseArgs --> LoadModel
    LoadModel --> Tokenizer
    LoadModel --> Model
    Tokenizer --> InferFunc
    Model --> InferFunc
    InferFunc --> ChatTemplate
    ChatTemplate --> Generate
    Generate --> Decode
    Decode --> Finished
    Decode --> Wait
    Decode --> Unfinished
```

**Architecture Components:**

- **Argument Parser** [`inference.py:14-31`](): Processes command-line arguments `--input` (required) and `--system` (optional)
- **Model Loader** [`inference.py:33-55`](): Loads `AutoModelForCausalLM` and `AutoTokenizer` from HuggingFace Hub, moves model to GPU with `bfloat16` precision
- **Inference Function** [`inference.py:57-89`](): Orchestrates the classification pipeline
- **Chat Template** [`inference.py:71-75`](): Formats input as conversation messages using Qwen's chat template format
- **Generator** [`inference.py:78-85`](): Generates exactly one token as the classification result
- **Decoder** [`inference.py:87-89`](): Converts the generated token back to text string

**Sources:** [inference.py:1-110](), [README.md:74-91]()

---

## Semantic Analysis Process

The classification system employs a multi-layered transformer-based approach using the Qwen2.5-7B model for deep semantic understanding. Unlike simple keyword matching or acoustic-based detection, this system analyzes linguistic patterns, contextual cues, and pragmatic signals to determine conversation state.

### Message Formatting

Input text is structured as a conversation using the model's chat template:

```python
inf_messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_input}
]
```

The `system_prompt` provides optional conversational context, while `user_input` contains the utterance to classify. This structure is processed by `apply_chat_template()` [`inference.py:71-75`]() which converts the messages into the model's expected token sequence format.

### Transformer Processing

The formatted input passes through the Qwen2.5-7B transformer model, which:

1. **Tokenizes** the input text into subword units
2. **Embeds** tokens into high-dimensional semantic vectors
3. **Applies multi-head attention** across transformer layers to capture contextual relationships
4. **Analyzes linguistic patterns** including:
   - Sentence completeness indicators
   - Grammatical structure and clause boundaries
   - Semantic coherence and logical closure
   - Pragmatic signals (e.g., explicit pause requests)
   - Discourse markers and conversational cues

The model has been fine-tuned specifically on turn detection datasets to recognize these patterns in both English and Chinese.

**Sources:** [README.md:90-91](), [inference.py:44-55](), [inference.py:70-75]()

---

## Single-Token Generation Mechanism

A distinctive feature of the TEN Turn Detection system is its use of **constrained generation** to perform classification. Rather than generating multi-token text responses, the system is configured to generate exactly one token that represents the classification state.

### Generation Configuration

The generation process is configured with [`inference.py:78-85`]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_new_tokens` | `1` | Constrains output to single token (the classification) |
| `do_sample` | `True` | Enables sampling from probability distribution |
| `top_p` | `0.1` | Nucleus sampling with narrow probability mass |
| `temperature` | `0.1` | Low temperature for near-deterministic output |
| `pad_token_id` | `tokenizer.eos_token_id` | Handles padding in batch processing |

### Classification Token Mapping

The model's vocabulary contains tokens that directly correspond to the three classification states:
- Token for `"finished"` → Complete utterance state
- Token for `"wait"` → Explicit pause state  
- Token for `"unfinished"` → Incomplete utterance state

When the model generates its single output token, it is effectively selecting the most probable classification state based on its semantic analysis of the input.

### Output Extraction

```python
response = outputs[0][input_ids.shape[-1]:]  # Extract only the new token
output = tokenizer.decode(response, skip_special_tokens=True)
```

The generated token (at position after the input sequence) is extracted and decoded back into its string representation: `"finished"`, `"wait"`, or `"unfinished"`.

This approach leverages the generative model's semantic understanding while constraining its output space to perform classification, achieving both accuracy and efficiency.

**Sources:** [inference.py:77-89]()

---

## Decision Logic and Classification Criteria

The following diagram shows the semantic decision logic that determines classification state:

```mermaid
graph TB
    Input["Utterance Input<br/>+ Optional Context"]
    
    subgraph "Semantic Analysis"
        Completeness["Analyze Utterance<br/>Completeness"]
        Intent["Detect User Intent"]
        Linguistic["Evaluate Linguistic<br/>Patterns"]
    end
    
    subgraph "Classification Criteria Checks"
        Check1{"Contains explicit<br/>pause/stop<br/>instruction?"}
        Check2{"Grammatically<br/>complete with<br/>natural ending?"}
        Check3{"Expects AI<br/>response?"}
        Check4{"Mid-sentence or<br/>truncated?"}
    end
    
    subgraph "State Classification"
        StateWait["WAIT<br/>User requests silence"]
        StateFinished["FINISHED<br/>Complete thought"]
        StateUnfinished["UNFINISHED<br/>Incomplete thought"]
    end
    
    Input --> Completeness
    Input --> Intent
    Input --> Linguistic
    
    Completeness --> Check1
    Intent --> Check1
    Linguistic --> Check1
    
    Check1 -->|Yes| StateWait
    Check1 -->|No| Check2
    
    Check2 -->|Yes| Check3
    Check2 -->|No| Check4
    
    Check3 -->|Yes| StateFinished
    Check3 -->|No| Check4
    
    Check4 -->|Yes| StateUnfinished
    Check4 -->|No| StateFinished
```

### Classification Decision Factors

**For `wait` State:**
- **Primary indicator**: Explicit pause/stop commands detected
- **Linguistic markers**: Imperative verbs (shut up, stop, wait, 请停止, 别说了)
- **Pragmatic signals**: Requests for silence or conversation termination
- **Priority**: Highest - checked first to respect user's explicit control

**For `finished` State:**
- **Grammatical completeness**: Utterance forms complete sentence/clause structure
- **Semantic closure**: Thought is logically complete with no dangling references
- **Natural ending signals**: Presence of question marks, statement completion patterns
- **Discourse markers**: Phrases indicating turn completion (e.g., "can you help me")
- **Expectation**: Clear indication that user expects AI response

**For `unfinished` State:**
- **Truncation indicators**: Sentence ends mid-phrase or mid-clause
- **Missing elements**: Incomplete verb phrases, dangling prepositions (e.g., "about")
- **Continuation intent**: Linguistic patterns suggesting more input forthcoming
- **No natural boundary**: Absence of typical utterance completion markers
- **Default fallback**: Applied when neither explicit pause nor complete thought detected

### Language-Specific Patterns

The system recognizes language-specific completion patterns:

**English:**
- Question formation completeness (wh-questions, yes/no questions)
- Clause boundary detection (coordinating conjunctions, subordinate clauses)
- Prepositional phrase completeness

**Chinese:**
- Sentence-final particles (吗, 呢, 啊) indicating completion
- Topic-comment structure boundaries
- Measure word completeness in noun phrases

**Sources:** [README.md:80-88](), [README.md:92-101]()

---

## State-to-Action Mapping

The classification state directly determines the AI agent's behavioral response in the conversational system:

```mermaid
graph LR
    subgraph "Classification States"
        Finished["finished<br/>Complete utterance"]
        Wait["wait<br/>Explicit pause request"]
        Unfinished["unfinished<br/>Incomplete utterance"]
    end
    
    subgraph "AI Agent Actions"
        Respond["Start Speaking<br/>Generate Response<br/>Take Conversation Turn"]
        Silent["Stay Silent<br/>Respect User Request<br/>No Output Generated"]
        Listen["Keep Listening<br/>Buffer Input<br/>Wait for Continuation"]
    end
    
    subgraph "Conversation Flow"
        TurnTaking["Natural Turn-Taking"]
        UserControl["User-Controlled Silence"]
        SeamlessInput["Seamless Multi-Part Input"]
    end
    
    Finished --> Respond
    Wait --> Silent
    Unfinished --> Listen
    
    Respond --> TurnTaking
    Silent --> UserControl
    Listen --> SeamlessInput
```

### Action Specifications

| Classification | AI Action | Behavior Description | Use Case |
|---------------|-----------|---------------------|----------|
| `finished` | **Start Speaking** | Generate and deliver response immediately | Normal turn-taking: user asks question, makes statement, or completes request |
| `wait` | **Stay Silent** | Suppress all output, maintain listening state | User explicitly requests silence, wants to think, or commands AI to stop |
| `unfinished` | **Keep Listening** | Buffer current input, wait for additional input before responding | User pauses mid-sentence, collects thoughts, or continues complex multi-part statement |

### Integration with Conversational AI

In a full-duplex dialogue system (such as those built with the TEN Framework), this classification drives real-time decisions:

1. **VAD Integration**: Voice Activity Detection signals when speech stops acoustically, then Turn Detection classifies the semantic state
2. **Response Timing**: `finished` state triggers immediate response generation
3. **Interruption Prevention**: `unfinished` state prevents premature AI interjection
4. **User Agency**: `wait` state gives users explicit control over conversation flow

This three-way distinction enables more natural conversation dynamics than binary "speak/don't speak" systems, particularly in scenarios where users need to think, search for words, or explicitly control the interaction.

**Sources:** [README.md:80-88](), [images/turn_detection.svg:1-70]()

---

## Performance Characteristics

The system achieves high accuracy across all three classification states in both English and Chinese:

### Classification Accuracy by State

| Language | Finished | Unfinished | Wait |
|----------|----------|------------|------|
| **English** | 90.64% | **98.44%** | 91% |
| **Chinese** | **98.90%** | 92.74% | 92% |

### Performance Analysis

**Strengths:**
- **Unfinished detection in English**: 98.44% accuracy, highest performing metric
- **Finished detection in Chinese**: 98.90% accuracy, near-perfect classification
- **Consistent wait detection**: 91-92% across both languages
- **Balanced performance**: All metrics exceed 90%, indicating robust cross-state accuracy

**Language Differences:**
- Chinese shows stronger performance on `finished` state (98.90% vs 90.64%)
- English shows stronger performance on `unfinished` state (98.44% vs 92.74%)
- `wait` state performance is nearly identical across languages (91% vs 92%)

**Comparative Advantage:**

Evaluation against other open-source models demonstrates superior performance:
- **Model A**: 59.74% finished, 86.46% unfinished, no wait support (English only)
- **Model B**: 71.61% finished (EN) / 74.63% (CN), 96.88% unfinished (EN) / 88.89% (CN), no wait support
- **TEN Turn Detection**: Outperforms both competitors across all supported states and languages

The `wait` state detection is a unique capability not available in competing models, providing users explicit control over conversation flow.

**Sources:** [README.md:113-136]()

---

## Implementation Integration

To integrate the turn classification system in an application:

1. **Load the model** using `load_model()` [`inference.py:33-55`]()
2. **Prepare input** with optional system context and user utterance
3. **Call `infer()`** [`inference.py:57-89`]() to obtain classification
4. **Map classification to action** based on the state-to-action mapping described above
5. **Execute corresponding AI behavior** (respond, stay silent, or keep listening)

The classification result is returned as a simple string (`"finished"`, `"wait"`, or `"unfinished"`), making it straightforward to integrate into conditional logic:

```python
result = infer(model, tokenizer, system_prompt, user_input)

if result == "finished":
    # Generate and deliver AI response
elif result == "wait":
    # Suppress AI output, maintain listening state
elif result == "unfinished":
    # Buffer input, wait for continuation
```

For detailed usage examples and command-line interface, see [Quick Start Guide](#3.1). For evaluation datasets used to validate classification accuracy, see [Test Data and Evaluation](#7).

**Sources:** [inference.py:91-110](), [README.md:176-194]()

---

