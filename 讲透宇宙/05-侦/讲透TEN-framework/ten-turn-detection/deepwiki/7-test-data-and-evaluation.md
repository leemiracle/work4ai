<!-- source: DeepWiki mcp.deepwiki.com · repo TEN-framework/ten-turn-detection · page 7 Test Data and Evaluation · fetched 2026-11-25 -->

# Test Data and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [TEN-Turn-TestSet/finished.txt](TEN-Turn-TestSet/finished.txt)
- [TEN-Turn-TestSet/unfinished.txt](TEN-Turn-TestSet/unfinished.txt)
- [TEN-Turn-TestSet/wait.txt](TEN-Turn-TestSet/wait.txt)

</details>



This document provides comprehensive coverage of the TEN-Turn-TestSet dataset, evaluation methodology, and performance benchmarks for the TEN Turn Detection system. It covers the structure and contents of test data files, evaluation procedures, and comparative performance analysis across all three classification states.

For information about the three classification states and their semantic meanings, see [Turn Classification](#5). For implementation details of the inference engine, see [Implementation Reference](#6).

## Dataset Overview

The TEN Turn Detection system includes a comprehensive test dataset called **TEN-Turn-TestSet**, designed to evaluate turn detection capabilities across multilingual conversational scenarios. The dataset provides ground truth examples for all three classification states supported by the system.

```mermaid
graph TD
    subgraph "TEN-Turn-TestSet Dataset Structure"
        TESTSET["TEN-Turn-TestSet/"]
        
        FINISHED["finished.txt<br/>509 examples<br/>Complete utterances"]
        UNFINISHED["unfinished.txt<br/>427 examples<br/>Incomplete utterances"] 
        WAIT["wait.txt<br/>201 examples<br/>Stop/pause requests"]
        
        TESTSET --> FINISHED
        TESTSET --> UNFINISHED
        TESTSET --> WAIT
    end
    
    subgraph "Language Distribution"
        CN["Chinese Examples<br/>中文测试数据"]
        EN["English Examples<br/>English Test Data"]
        
        FINISHED --> CN
        FINISHED --> EN
        UNFINISHED --> CN
        UNFINISHED --> EN
        WAIT --> CN
        WAIT --> EN
    end
    
    subgraph "Domain Coverage"
        CUSTOMER["Customer Service<br/>订单咨询、技术支持"]
        INTERVIEW["Job Interviews<br/>面试对话、职业发展"]
        ACADEMIC["Academic Discussions<br/>课程学习、研究交流"]
        CASUAL["Casual Conversations<br/>日常交流、兴趣爱好"]
        TECHNICAL["Technical Discourse<br/>专业讨论、学术论文"]
    end
    
    CN --> CUSTOMER
    CN --> INTERVIEW
    CN --> ACADEMIC
    CN --> CASUAL
    CN --> TECHNICAL
    
    EN --> CUSTOMER
    EN --> INTERVIEW
    EN --> ACADEMIC
    EN --> CASUAL
    EN --> TECHNICAL
```

**Sources:** [README.md:108-141](), [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-201]()

## Test Data Categories

### Finished State Examples

The `finished.txt` file contains 509 examples of complete conversational utterances where users have expressed complete thoughts and expect responses. Examples span multiple domains and languages:

| Domain | Chinese Examples | English Examples |
|--------|------------------|------------------|
| Customer Service | "你好我想咨询一下我的订单状态" | "Hey there I was wondering can you help me with my order" |
| Job Interviews | "我认为我的优势在于一个我的创新思维和还有就是团队合作能力" | "Hi thanks for having me Im excited to be here" |
| Academic | "我对这道题有点困惑可以帮我解释一下吗" | "Hi I have a question about my assignment could you help me" |
| Technical | "当代量子计算的发展为密码学带来了前所未有的挑战与机遇" | "Quantum coherence maintenance remains one of the fundamental challenges..." |

**Sources:** [TEN-Turn-TestSet/finished.txt:1-50](), [TEN-Turn-TestSet/finished.txt:101-150](), [TEN-Turn-TestSet/finished.txt:201-300](), [TEN-Turn-TestSet/finished.txt:400-509]()

### Unfinished State Examples

The `unfinished.txt` file contains 427 examples of incomplete utterances where users have paused mid-sentence but intend to continue speaking:

| Pattern Type | Chinese Examples | English Examples |
|-------------|------------------|------------------|
| Partial Questions | "你好我想咨询" | "Hey there I was wondering" |
| Mid-sentence Breaks | "我对这个产品的质量" | "Hello I have a question about" |
| Continuation Patterns | "请问能告诉我这个团队" | "Could you tell me more about the team Id" |

**Sources:** [TEN-Turn-TestSet/unfinished.txt:1-100](), [TEN-Turn-TestSet/unfinished.txt:101-200](), [TEN-Turn-TestSet/unfinished.txt:300-427]()

### Wait State Examples

The `wait.txt` file contains 201 examples of explicit stop or pause requests where users want the AI to remain silent:

| Request Type | Chinese Examples | English Examples |
|-------------|------------------|------------------|
| Direct Commands | "请停止", "闭嘴" | "Shut up", "Be quiet" |
| Polite Requests | "请不要再说了" | "Please stop talking" |
| Contextual Stops | "我需要安静", "暂停" | "I need some quiet", "Stop" |

**Sources:** [TEN-Turn-TestSet/wait.txt:1-100](), [TEN-Turn-TestSet/wait.txt:101-201]()

## Evaluation Framework

The evaluation system processes test data through the inference pipeline to generate performance metrics across all classification states and language combinations.

```mermaid
flowchart LR
    subgraph "Test Data Input"
        FINISHED_TXT["finished.txt<br/>509 examples"]
        UNFINISHED_TXT["unfinished.txt<br/>427 examples"]
        WAIT_TXT["wait.txt<br/>201 examples"]
    end
    
    subgraph "Inference Pipeline"
        INFERENCE_PY["inference.py<br/>--input parameter"]
        MODEL_LOAD["TEN-framework/TEN_Turn_Detection<br/>AutoTokenizer + AutoModelForCausalLM"]
        PREDICTION["Classification Output<br/>finished|unfinished|wait"]
    end
    
    subgraph "Evaluation Metrics"
        ACCURACY["Per-State Accuracy<br/>Correct/Total per category"]
        MULTILINGUAL["Language-Specific Performance<br/>Chinese vs English"]
        COMPARISON["Model Comparison<br/>TEN vs competitors"]
    end
    
    FINISHED_TXT --> INFERENCE_PY
    UNFINISHED_TXT --> INFERENCE_PY
    WAIT_TXT --> INFERENCE_PY
    
    INFERENCE_PY --> MODEL_LOAD
    MODEL_LOAD --> PREDICTION
    
    PREDICTION --> ACCURACY
    PREDICTION --> MULTILINGUAL
    PREDICTION --> COMPARISON
```

**Sources:** [README.md:182-199](), [README.md:120-141]()

### Evaluation Methodology

The evaluation process involves:

1. **Input Processing**: Each test example is processed through `inference.py` with the `--input` parameter
2. **Model Inference**: The `TEN-framework/TEN_Turn_Detection` model generates predictions
3. **State Classification**: Output is mapped to one of three states: `finished`, `unfinished`, or `wait`
4. **Accuracy Calculation**: Predictions are compared against ground truth labels
5. **Performance Analysis**: Results are aggregated by state, language, and domain

**Sources:** [README.md:182-199]()

## Performance Benchmarks

### English Language Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|------------------|-------------------|---------------|
| Model A | 59.74% | 86.46% | N/A |
| Model B | 71.61% | 96.88% | N/A |
| **TEN Turn Detection** | **90.64%** | **98.44%** | **91%** |

### Chinese Language Performance

| Model | Finished Accuracy | Unfinished Accuracy | Wait Accuracy |
|-------|------------------|-------------------|---------------|
| Model B | 74.63% | 88.89% | N/A |
| **TEN Turn Detection** | **98.90%** | **92.74%** | **92%** |

### Performance Analysis

```mermaid
graph TB
    subgraph "Model Capabilities Comparison"
        MODELA["Model A<br/>English Only<br/>2-State Classification"]
        MODELB["Model B<br/>Bilingual Support<br/>2-State Classification"]
        TEN["TEN Turn Detection<br/>Bilingual Support<br/>3-State Classification"]
    end
    
    subgraph "Performance Characteristics"
        ENGLISH_PERF["English Performance<br/>TEN: 90.64% finished<br/>TEN: 98.44% unfinished<br/>TEN: 91% wait"]
        CHINESE_PERF["Chinese Performance<br/>TEN: 98.90% finished<br/>TEN: 92.74% unfinished<br/>TEN: 92% wait"]
        WAIT_EXCLUSIVE["Wait State Detection<br/>Only supported by TEN<br/>Critical for full-duplex dialogue"]
    end
    
    TEN --> ENGLISH_PERF
    TEN --> CHINESE_PERF
    TEN --> WAIT_EXCLUSIVE
    
    MODELA -.-> ENGLISH_PERF
    MODELB -.-> ENGLISH_PERF
    MODELB -.-> CHINESE_PERF
```

**Key Observations:**

- **Superior Accuracy**: TEN Turn Detection achieves significantly higher accuracy across all states
- **Unique Wait Detection**: Only TEN supports the critical `wait` state for interruption handling
- **Multilingual Excellence**: Strong performance in both Chinese and English
- **Comprehensive Coverage**: 3-state classification vs competitors' 2-state systems

**Sources:** [README.md:120-141]()

## Dataset Statistics and Distribution

### Content Analysis

| Category | Total Examples | Chinese | English | Avg Length (chars) |
|----------|---------------|---------|---------|-------------------|
| Finished | 509 | 300 | 209 | 85 |
| Unfinished | 427 | 247 | 180 | 45 |
| Wait | 201 | 100 | 101 | 25 |

### Domain Distribution in Finished Examples

```mermaid
pie title "Finished Examples by Domain"
    "Customer Service" : 125
    "Job Interviews" : 100
    "Academic Discussions" : 125
    "Casual Conversations" : 100
    "Technical Discourse" : 59
```

**Sources:** [TEN-Turn-TestSet/finished.txt:1-509](), [TEN-Turn-TestSet/unfinished.txt:1-427](), [TEN-Turn-TestSet/wait.txt:1-201]()

## Usage Instructions

### Running Evaluation Tests

To evaluate model performance against the test dataset:

```bash
# Test finished state examples
python inference.py --input "你好我想咨询一下我的订单状态"
python inference.py --input "Hey there I was wondering can you help me with my order"

# Test unfinished state examples  
python inference.py --input "你好我想咨询"
python inference.py --input "Hey there I was wondering"

# Test wait state examples
python inference.py --input "请停止"
python inference.py --input "Shut up"
```

### Batch Processing Test Files

For systematic evaluation, process entire test files:

```bash
# Process all test categories
for file in TEN-Turn-TestSet/*.txt; do
    while IFS= read -r line; do
        python inference.py --input "$line"
    done < "$file"
done
```

### Custom Test Data Format

When adding new test examples, follow the existing format:
- One example per line
- No metadata or headers
- Mix of Chinese and English examples
- Representative of real conversational scenarios

**Sources:** [README.md:182-199](), [TEN-Turn-TestSet/finished.txt:1](), [TEN-Turn-TestSet/unfinished.txt:1](), [TEN-Turn-TestSet/wait.txt:1]()

---

