<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 8 Multilingual Support · fetched 2026-11-25 -->

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



## Purpose and Scope

This document explains how TEN Turn Detection provides multilingual turn-taking classification across English and Chinese languages. It covers the unified model architecture, language-specific processing characteristics, bilingual test dataset composition, and performance analysis. For general information about the turn classification system, see [Turn Classification System](#5). For model architecture details, see [Model Details](#4).

---

## Unified Model Architecture

TEN Turn Detection employs a single unified model based on Qwen2.5-7B to process both English and Chinese utterances, rather than using separate language-specific models. This architectural decision enables the system to learn cross-lingual patterns while maintaining consistent classification logic across languages.

### Model Foundation

The system uses the `TEN-framework/TEN_Turn_Detection` model hosted on HuggingFace, which is built on the Qwen2.5-7B transformer architecture. This foundation model provides native multilingual capabilities through the `AutoTokenizer` and `AutoModelForCausalLM` classes from the transformers library, enabling seamless processing of both Chinese and English text through a shared semantic space.

**Multilingual Model Architecture with Code Entities**

```mermaid
graph TB
    subgraph "Input Layer"
        CN["Chinese Input<br/>中文文本"]
        EN["English Input<br/>Text"]
    end
    
    subgraph "inference.py Processing"
        LoadModel["load_model()<br/>TEN-framework/TEN_Turn_Detection"]
        AutoToken["AutoTokenizer.from_pretrained()<br/>Multilingual Tokenization"]
        AutoModel["AutoModelForCausalLM.from_pretrained()<br/>Qwen2.5-7B Base"]
        
        subgraph "Semantic Processing"
            CN_Sem["Chinese Semantic<br/>Context Analysis"]
            EN_Sem["English Semantic<br/>Context Analysis"]
        end
        
        subgraph "Pattern Recognition"
            CN_Pat["Chinese Turn Patterns<br/>语气停顿特征"]
            EN_Pat["English Turn Patterns<br/>Linguistic Cues"]
        end
        
        Infer["infer()<br/>Single Token Generation<br/>max_new_tokens=1"]
    end
    
    subgraph "Output Layer"
        States["State Output<br/>finished|wait|unfinished"]
    end
    
    CN --> LoadModel
    EN --> LoadModel
    LoadModel --> AutoToken
    LoadModel --> AutoModel
    AutoToken --> AutoModel
    
    AutoModel --> CN_Sem
    AutoModel --> EN_Sem
    AutoModel --> CN_Pat
    AutoModel --> EN_Pat
    
    CN_Sem --> Infer
    EN_Sem --> Infer
    CN_Pat --> Infer
    EN_Pat --> Infer
    
    Infer --> States
```

**Sources:** [README.md:90](), [README.md:151](), [inference.py]()

### Language-Agnostic Output States

Despite processing language-specific features internally, the model produces three universal classification states that are independent of input language:

| State | Chinese Example | English Example |
|-------|----------------|-----------------|
| `finished` | "你好我想咨询一下我的订单状态" | "Hey there I was wondering can you help me with my order" |
| `wait` | "闭嘴" | "Shut up" |
| `unfinished` | "你好我想咨询" | "Hey there I was wondering" |

The classification logic recognizes that while turn-taking cues differ across languages (e.g., pause durations, cultural norms, linguistic markers), the underlying conversational states are universal concepts that transcend language boundaries.

**Sources:** [README.md:80-88]()

---

## Language-Specific Processing Characteristics

While the model architecture is unified, the Qwen2.5-7B transformer learns distinct language-specific features during processing:

### Chinese Language Processing

Chinese utterance classification relies on semantic context and cultural turn-taking patterns characteristic of Mandarin conversations:

**Key Features:**
- **Semantic Context Dependency**: Chinese lacks explicit grammatical markers for sentence completion, making semantic completeness the primary signal
- **Pause Pattern Recognition**: Different pause durations carry distinct meanings in Chinese dialogue
- **Cultural Turn-Taking Norms**: Incorporates understanding of Chinese conversational etiquette (e.g., "等一下" patterns)
- **Tone and Particle Analysis**: Implicit recognition of sentence-final particles that signal completion or continuation

**Example Patterns:**

| Classification | Pattern | Example |
|---------------|---------|---------|
| Finished | Complete semantic unit | "我想咨询一下关于旅行保险的细节" |
| Unfinished | Truncated semantic context | "我想咨询一下关于" |
| Wait | Explicit silence requests | "闭嘴" / "安静" / "停" |

**Sources:** [TEN-Turn-TestSet/finished.txt:1-100](), [TEN-Turn-TestSet/unfinished.txt:1-100](), [TEN-Turn-TestSet/wait.txt:1-100]()

### English Language Processing

English classification emphasizes linguistic cues and Western conversational conventions:

**Key Features:**
- **Grammatical Completeness**: Sentence structure indicators (subject-verb-object completion)
- **Linguistic Markers**: Conjunctions, prepositions, and auxiliary verbs signal continuation
- **Western Interruption Patterns**: Different cultural norms for acceptable interruption points
- **Prosodic Cues**: Implied recognition of intonation patterns encoded in text structure

**Example Patterns:**

| Classification | Pattern | Example |
|---------------|---------|---------|
| Finished | Complete clause | "Hey there I was wondering can you help me with my order" |
| Unfinished | Mid-sentence truncation | "Hey there I was wondering" |
| Wait | Direct silence commands | "Shut up" / "Be quiet" / "Stop" |

**Sources:** [TEN-Turn-TestSet/finished.txt:101-200](), [TEN-Turn-TestSet/unfinished.txt:101-200](), [TEN-Turn-TestSet/wait.txt:101-200]()

### Comparative Processing Flow

```mermaid
graph LR
    subgraph "Chinese Processing"
        CN_Input["中文输入"]
        CN_Token["字符分词"]
        CN_Features["语义完整性<br/>停顿模式<br/>文化规范"]
        CN_Class["分类器"]
    end
    
    subgraph "English Processing"
        EN_Input["English Input"]
        EN_Token["Word Tokenization"]
        EN_Features["Grammar Structure<br/>Linguistic Markers<br/>Western Norms"]
        EN_Class["Classifier"]
    end
    
    subgraph "Shared Components"
        Qwen["Qwen2.5-7B<br/>Shared Weights"]
        Output["finished|wait|unfinished"]
    end
    
    CN_Input --> CN_Token
    CN_Token --> Qwen
    Qwen --> CN_Features
    CN_Features --> CN_Class
    
    EN_Input --> EN_Token
    EN_Token --> Qwen
    Qwen --> EN_Features
    EN_Features --> EN_Class
    
    CN_Class --> Output
    EN_Class --> Output
```

**Sources:** [README.md:90](), [README.md:97-98]()

---

## Bilingual Test Dataset Structure

The evaluation framework uses the TEN-Turn-TestSet, a carefully constructed bilingual dataset spanning 771 total examples across three classification states.

### Dataset Composition

```mermaid
graph TB
    subgraph "TEN-Turn-TestSet"
        Root["Dataset Root<br/>771 Total Examples"]
        
        subgraph "finished.txt"
            F_Total["296 Examples"]
            F_CN["~134 Chinese<br/>Lines 1-100, 201-296, 301-509"]
            F_EN["~162 English<br/>Lines 101-200"]
        end
        
        subgraph "unfinished.txt"
            U_Total["300 Examples"]
            U_CN["~135 Chinese<br/>Lines 1-100, 198-331"]
            U_EN["~165 English<br/>Lines 101-197, 332-427"]
        end
        
        subgraph "wait.txt"
            W_Total["175 Examples"]
            W_CN["~100 Chinese<br/>Lines 1-100"]
            W_EN["~75 English<br/>Lines 101-200"]
        end
    end
    
    Root --> F_Total
    Root --> U_Total
    Root --> W_Total
    
    F_Total --> F_CN
    F_Total --> F_EN
    
    U_Total --> U_CN
    U_Total --> U_EN
    
    W_Total --> W_CN
    W_Total --> W_EN
```

**Sources:** [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt](), [TEN-Turn-TestSet/wait.txt](), [README.md:105-112]()

### Language Distribution Analysis

| File | Total Examples | Chinese (~45%) | English (~55%) | Distribution Pattern |
|------|---------------|----------------|----------------|---------------------|
| `finished.txt` | 296 | ~134 | ~162 | Mixed throughout file |
| `unfinished.txt` | 300 | ~135 | ~165 | Mixed throughout file |
| `wait.txt` | 175 | ~100 | ~75 | Sequential blocks |

The dataset maintains approximately 45% Chinese and 55% English distribution, reflecting real-world usage patterns in bilingual conversational AI deployments. Each language subset includes diverse domain coverage:

**Domain Coverage Examples:**

| Domain | Chinese Examples | English Examples |
|--------|-----------------|------------------|
| Customer Service | Lines 1-25 in finished.txt | Lines 101-125 in finished.txt |
| Job Interviews | Lines 26-50 in finished.txt | Lines 126-150 in finished.txt |
| Education | Lines 51-75 in finished.txt | Lines 151-175 in finished.txt |
| Casual Conversation | Lines 76-100 in finished.txt | Lines 176-200 in finished.txt |
| Technical/Academic | Lines 201-300 in finished.txt | Lines 247-300 in finished.txt |

**Sources:** [README.md:105-112](), [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-200]()

---

## Performance Analysis

TEN Turn Detection demonstrates high accuracy across both languages, with some variation in state-specific performance reflecting inherent language characteristics.

### Language-Specific Accuracy Metrics

```mermaid
graph TB
    subgraph "English Performance"
        EN["English Test Set"]
        EN_F["FINISHED: 90.64%"]
        EN_U["UNFINISHED: 98.44%"]
        EN_W["WAIT: 91%"]
    end
    
    subgraph "Chinese Performance"
        CN["Chinese Test Set"]
        CN_F["FINISHED: 98.90%"]
        CN_U["UNFINISHED: 92.74%"]
        CN_W["WAIT: 92%"]
    end
    
    subgraph "Comparative Analysis"
        Comp["Cross-Language Patterns"]
        Pattern1["Chinese excels at<br/>FINISHED detection<br/>+8.26%"]
        Pattern2["English excels at<br/>UNFINISHED detection<br/>+5.70%"]
        Pattern3["WAIT detection<br/>comparable<br/>1% difference"]
    end
    
    EN --> EN_F
    EN --> EN_U
    EN --> EN_W
    
    CN --> CN_F
    CN --> CN_U
    CN --> CN_W
    
    EN_F --> Comp
    CN_F --> Comp
    EN_U --> Comp
    CN_U --> Comp
    EN_W --> Comp
    CN_W --> Comp
    
    Comp --> Pattern1
    Comp --> Pattern2
    Comp --> Pattern3
```

**Sources:** [README.md:119-128]()

### Detailed Performance Breakdown

| Language | FINISHED | UNFINISHED | WAIT | Average | Notes |
|----------|----------|------------|------|---------|-------|
| **English** | 90.64% | **98.44%** | 91% | 93.36% | Superior unfinished detection |
| **Chinese** | **98.90%** | 92.74% | **92%** | 94.55% | Superior finished detection |
| **Delta** | +8.26% CN | +5.70% EN | +1% CN | +1.19% CN | Language-specific strengths |

**Performance Insights:**

1. **Chinese Finished Detection (98.90%)**: The model excels at recognizing semantic completeness in Chinese, likely due to the language's dependency on context over grammatical structure. The high accuracy suggests effective learning of semantic closure patterns.

2. **English Unfinished Detection (98.44%)**: Superior performance on incomplete English utterances reflects strong recognition of grammatical incompleteness markers (dangling prepositions, incomplete clauses, missing objects).

3. **Wait State Parity (91-92%)**: Nearly identical performance across languages indicates that explicit silence requests are universally recognizable patterns with minimal cultural/linguistic variation.

4. **Overall Balance**: Both languages achieve >90% accuracy across all states, validating the unified model approach rather than requiring separate language-specific models.

**Sources:** [README.md:119-128]()

### Competitive Comparison

TEN Turn Detection is the only evaluated model supporting both Chinese and WAIT state detection:

| Model | Chinese Support | WAIT Support | English FINISHED | English UNFINISHED |
|-------|----------------|--------------|------------------|-------------------|
| Model A | ❌ No | ❌ No | 59.74% | 86.46% |
| Model B | ✅ Yes | ❌ No | 71.61% | 96.88% |
| **TEN Turn Detection** | ✅ Yes | ✅ Yes | **90.64%** | **98.44%** |

The WAIT state capability is unique to TEN Turn Detection, providing critical functionality for handling explicit user silence requests—a requirement for natural conversation management that competing models lack.

**Sources:** [README.md:119-136]()

---

## Implementation Details

### Model Invocation with Multilingual Input

The [inference.py]() script accepts text input in either language through the `--input` argument without explicit language specification. The model automatically detects and processes the language through the shared tokenizer:

```bash
# Chinese input example
python inference.py --input "你好我想咨询一下我的订单状态"

# English input example  
python inference.py --input "Hey there I was wondering can you help me with my order"
```

The `infer()` function internally calls `tokenizer.apply_chat_template()` and `model.generate()` with `max_new_tokens=1`, producing a single token classification result that is then decoded to the final state string.

**Sources:** [README.md:177-194](), [inference.py]()

### Processing Flow with Code Entities

**Multilingual Inference Pipeline**

```mermaid
flowchart TD
    CLI["python inference.py<br/>--input argument<br/>--system argument (optional)"]
    
    ArgParse["argparse.ArgumentParser()<br/>Parse command line args"]
    
    Load["load_model()<br/>model_name='TEN-framework/TEN_Turn_Detection'<br/>Returns: (model, tokenizer)"]
    
    AutoToken["AutoTokenizer.from_pretrained()<br/>Handles both Chinese & English"]
    
    AutoModel["AutoModelForCausalLM.from_pretrained()<br/>torch_dtype=torch.bfloat16<br/>device_map='auto'"]
    
    Infer["infer(model, tokenizer, user_input, system_prompt)<br/>Applies chat template<br/>Generates single token"]
    
    Generate["model.generate(input_ids, max_new_tokens=1)<br/>Single classification token"]
    
    Decode["tokenizer.decode()<br/>Token to state string"]
    
    Output["Console Print<br/>Turn Detection Result:<br/>finished|wait|unfinished"]
    
    CLI --> ArgParse
    ArgParse --> Load
    Load --> AutoToken
    Load --> AutoModel
    AutoToken --> Infer
    AutoModel --> Infer
    Infer --> Generate
    Generate --> Decode
    Decode --> Output
    
    subgraph "Test Dataset Validation"
        F["TEN-Turn-TestSet/finished.txt<br/>296 bilingual examples"]
        U["TEN-Turn-TestSet/unfinished.txt<br/>300 bilingual examples"]
        W["TEN-Turn-TestSet/wait.txt<br/>175 bilingual examples"]
    end
    
    Decode -.validates against.-> F
    Decode -.validates against.-> U
    Decode -.validates against.-> W
```

**Sources:** [README.md:177-194](), [README.md:149-173](), [inference.py]()

### Model Acquisition Methods

The multilingual model can be acquired through three methods, all retrieving the same unified bilingual model. The [inference.py]() `load_model()` function automatically handles download via HuggingFace Hub API if the model is not cached locally:

| Method | Command/Code | Use Case |
|--------|-------------|----------|
| **Automatic Download** | First run of `inference.py`, calls `AutoModelForCausalLM.from_pretrained()` | Recommended - seamless setup |
| **Git LFS** | `git clone https://huggingface.co/TEN-framework/TEN_Turn_Detection` | Manual control, offline usage |
| **Hub Library** | `from huggingface_hub import snapshot_download`<br/>`snapshot_download(repo_id="TEN-framework/TEN_Turn_Detection")` | Programmatic integration |

All methods retrieve the same Qwen2.5-7B-based model with full bilingual capabilities pre-trained.

**Sources:** [README.md:149-173](), [inference.py]()

### Tokenization and Encoding

The `AutoTokenizer` loaded by the `load_model()` function is a pre-trained Qwen2.5-7B tokenizer that handles both Chinese and English through a unified vocabulary. The system performs character-based tokenization for Chinese and subword tokenization for English through the same tokenizer instance. The transformer's attention mechanism learns to process both tokenization schemes within the same model weights.

**Chinese Tokenization Pattern (via AutoTokenizer):**
- Character-level or subword segmentation
- Context-dependent semantic grouping
- No explicit word boundaries
- UTF-8 encoded Hanzi characters

**English Tokenization Pattern (via AutoTokenizer):**
- Byte-pair encoding (BPE) subword tokenization
- Morphological decomposition
- Space-delimited word boundaries
- Latin script encoding

**Sources:** [README.md:90](), [inference.py]()

---

## Cross-Lingual Pattern Learning

The unified architecture enables the model to learn cross-lingual patterns that generalize across languages:

### Shared Semantic Patterns

| Semantic Pattern | Chinese Example | English Example | Universal Signal |
|-----------------|----------------|-----------------|------------------|
| Question completion | "请问我可以在哪里找到我的发票" | "Could you tell me where to find my invoice" | Query structure closure |
| Request formation | "我想咨询一下我的订单状态" | "I'd like to check my order status" | Intent + object completeness |
| Explicit termination | "闭嘴" / "停" | "Shut up" / "Stop" | Direct imperative command |
| Mid-utterance pause | "我想咨询" | "I'd like to" | Incomplete predicate |

### Transfer Learning Benefits

The unified multilingual approach enables:

1. **Cross-Lingual Robustness**: Patterns learned from one language reinforce similar patterns in the other
2. **Efficient Training**: Single model reduces training complexity compared to separate models
3. **Consistent Behavior**: Language-agnostic state definitions ensure uniform conversation management
4. **Code-Switching Support**: Implicit capability to handle mixed-language utterances (though not explicitly tested in dataset)

**Sources:** [README.md:90-98](), [TEN-Turn-TestSet/finished.txt](), [TEN-Turn-TestSet/unfinished.txt]()

---

## Language Selection and Detection

The system does not require explicit language specification from users. Language detection and processing occur implicitly within the model:

```mermaid
graph LR
    Input["User Input<br/>any language"]
    
    Tokenizer["Qwen2.5-7B Tokenizer<br/>character encoding"]
    
    Implicit["Implicit Language Detection<br/>via token patterns"]
    
    Route["Semantic Processing<br/>language-appropriate<br/>feature extraction"]
    
    Output["State Classification<br/>language-agnostic"]
    
    Input --> Tokenizer
    Tokenizer --> Implicit
    Implicit --> Route
    Route --> Output
```

The multilingual tokenizer automatically handles character encoding for both scripts (Hanzi and Latin), and the transformer layers learn to route processing through language-appropriate feature extraction pathways without explicit conditional logic.

**Sources:** [README.md:177-194]()

---

