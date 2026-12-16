<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 9 Evaluation · fetched 2026-11-26 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/.gitignore](eval/.gitignore)
- [eval/c_eavl.ipynb](eval/c_eavl.ipynb)
- [eval/cmmlu.ipynb](eval/cmmlu.ipynb)

</details>



This page documents the evaluation system used to assess the performance of the ChatLM-mini-Chinese model on standardized Chinese language benchmarks. It covers the evaluation methodology, benchmark details, implementation approaches, and interpretation of results. For information about model training and fine-tuning, see [Model Training](#5).

## 1. Evaluation Overview

The ChatLM-mini-Chinese model is evaluated using two primary Chinese language benchmarks: C-Eval and CMMLU. These benchmarks consist of multiple-choice questions across various domains, designed to assess language models' knowledge and reasoning capabilities in Chinese contexts.

The evaluation process follows a zero-shot approach, where the model is not exposed to examples of questions and answers before testing. Given the model's training approach (which wasn't specifically optimized for multiple-choice question answering), these evaluations primarily serve as baseline measurements rather than competitive benchmarks.

```mermaid
flowchart TD
    subgraph "Evaluation System"
        ModelLoad["Load ChatLM-mini Model"]
        BenchmarkData["Load Benchmark Data\n(C-Eval/CMMLU)"]
        Formatter["Format Questions as Prompts"]
        Inference["Model Inference"]
        Scorer["Score Predictions"]
        ReportGenerator["Generate Performance Report"]
    end

    ModelLoad --> Inference
    BenchmarkData --> Formatter
    Formatter --> Inference
    Inference --> Scorer
    Scorer --> ReportGenerator
```

Sources: [eval/c_eavl.ipynb:1-15](), [eval/cmmlu.ipynb:1-21](), [README.md:442-452]()

## 2. Evaluation Methodology

### 2.1 Zero-Shot Approach

The evaluation employs a zero-shot methodology, where the model is directly tested on benchmark questions without being shown examples first. This approach measures the model's inherent knowledge rather than its ability to follow examples.

For multiple-choice questions, there are two common evaluation methods:
1. **Response Generation**: The model generates a complete answer
2. **Token Probability**: The model calculates probabilities for answer tokens (A, B, C, D)

ChatLM-mini-Chinese uses the token probability approach for evaluation, measuring the likelihood of each answer option and selecting the most probable one.

```mermaid
flowchart LR
    subgraph "Zero-Shot Evaluation Process"
        Question["Question & Options"] --> Prompt["Formatted Prompt"]
        Prompt --> Model["ChatLM-mini Model"]
        Model --> TokenProbs["A/B/C/D Token Probabilities"]
        TokenProbs --> Selection["Select Highest Probability"]
        Selection --> Answer["Predicted Answer"]
    end
```

Sources: [eval/c_eavl.ipynb:85-108](), [eval/cmmlu.ipynb:60-112]()

### 2.2 Prompt Formatting

For both C-Eval and CMMLU, questions are formatted as structured prompts that include:
1. The question itself
2. Multiple choice options (A, B, C, D)
3. Instructions to answer with a letter

Example prompt format:
```
请回答单选题，回答字母A、B、C、D即可。问题：
{question}
答案选项：
A：{option_A}
B：{option_B}
C：{option_C}
D：{option_D}
```

This structured format ensures consistency across evaluation questions and provides clear instructions to the model.

Sources: [eval/c_eavl.ipynb:101-110]()

## 3. Benchmark Details

### 3.1 C-Eval Benchmark

C-Eval is a comprehensive Chinese evaluation suite designed to test language models on subjects relevant to the Chinese educational system and culture. It includes multiple-choice questions from various domains and difficulty levels.

The implementation of C-Eval evaluation in this project involves:
1. Loading the C-Eval dataset
2. Formatting questions into model-compatible prompts
3. Running inference and tracking token probabilities for answer options
4. Computing accuracy scores by category

The evaluation code processes subject-wise data and aggregates results into major categories (Humanities, STEM, Social Science, Other).

Sources: [eval/c_eavl.ipynb:1-108](), [README.md:444-451]()

### 3.2 CMMLU Benchmark

CMMLU (Chinese Massive Multitask Language Understanding) is another Chinese-focused benchmark that covers 67 subjects across various disciplines. It's specifically designed to evaluate language models' capabilities in Chinese-specific contexts.

The CMMLU evaluation follows a similar approach to C-Eval:
1. Loading subject-specific test data
2. Running zero-shot inference
3. Calculating token probabilities for answer options
4. Computing and reporting accuracy metrics

The results are organized into major categories including STEM, Humanities, Social Science, Other, and China-specific topics.

Sources: [eval/cmmlu.ipynb:1-110]()

## 4. Implementation Details

```mermaid
classDiagram
    class EvaluationProcess {
        +model: AutoModelForSeq2SeqLM
        +tokenizer: AutoTokenizer
        +generation_config: GenerationConfig
        +load_benchmark_data()
        +format_prompt()
        +calculate_token_probabilities()
        +score_predictions()
        +aggregate_results()
    }

    class CEvalImplementation {
        +ceval_dir: String
        +result_save_dir: String
        +subject_files: List
        +eval_df: DataFrame
        +generate_predictions()
        +calculate_accuracy()
    }

    class CMMluImplementation {
        +data_dir: String
        +save_dir: String
        +num_few_shot: Int
        +max_length: Int
        +eval(model, tokenizer, subject, dev_df, test_df)
        +run_eval(model, tokenizer, eval_func, args)
    }

    EvaluationProcess <|-- CEvalImplementation
    EvaluationProcess <|-- CMMluImplementation
```

### 4.1 C-Eval Implementation

The C-Eval evaluation is implemented in [eval/c_eavl.ipynb](), which handles:

1. **Dataset Loading**: Downloads and processes the C-Eval dataset with subject categories.
2. **Batch Processing**: Processes evaluation questions in batches for efficiency.
3. **Token Probability Calculation**:
   ```python
   scores = torch.stack(outputs['scores'], dim=1)
   scores = torch.softmax(scores, dim=2)
   scores = scores[..., 0, choices_ids]  # Get first token probabilities for A,B,C,D
   choices_index = torch.argmax(scores, dim=1)
   ```
4. **Result Aggregation**: Summarizes performance across different subject categories.

The implementation uses the `GenerationConfig` class to configure generation parameters, setting the model to produce deterministic outputs with minimal token generation.

Sources: [eval/c_eavl.ipynb:290-356]()

### 4.2 CMMLU Implementation

The CMMLU evaluation in [eval/cmmlu.ipynb]() follows a similar structure but with the CMMLU dataset:

1. **Evaluation Function**: Implements an `eval` function that handles subject-specific evaluation.
2. **Token Selection Logic**:
   ```python
   scores = torch.stack(outputs['scores'], dim=1).to('cpu')
   scores = torch.softmax(scores, dim=2)
   scores = scores[..., 0, choices_ids]  # Get first token probabilities for A,B,C,D
   choices_index = torch.argmax(scores)
   ```
3. **Category-Based Reporting**: Aggregates and reports results by major subject categories.

The evaluation uses a zero-shot approach (`num_few_shot=0`) and processes a comprehensive range of subject areas.

Sources: [eval/cmmlu.ipynb:62-112](), [eval/cmmlu.ipynb:200-209]()

## 5. Benchmark Results

### 5.1 C-Eval Results

The ChatLM-mini-Chinese model achieves the following accuracy scores on the C-Eval benchmark:

| Category       | Correct | Question Count | Accuracy |
|----------------|---------|----------------|----------|
| Humanities     | 63      | 257            | 24.51%   |
| Other          | 89      | 384            | 23.18%   |
| STEM           | 89      | 430            | 20.70%   |
| Social Science | 72      | 275            | 26.18%   |

These results represent baseline performance without specific fine-tuning for multiple-choice question answering.

Sources: [README.md:446-451](), [eval/c_eavl.ipynb:596-621]()

### 5.2 CMMLU Results

On the CMMLU benchmark, the model achieves the following category-level scores:

| Category       | Accuracy |
|----------------|----------|
| STEM           | 25.16%   |
| Humanities     | 24.78%   |
| Social Science | 25.42%   |
| Other          | 25.15%   |
| China-specific | 25.26%   |
| **Overall**    | **25.17%** |

The CMMLU results show relatively consistent performance across categories, with slightly better performance on social science topics.

Sources: [eval/cmmlu.ipynb:191-196]()

### 5.3 Performance Analysis

The evaluation results should be interpreted with the following considerations:

1. **Training Context**: The model was not specifically trained on large datasets or fine-tuned for multiple-choice question answering.

2. **Baseline Performance**: The scores (around 20-26%) serve as baseline measurements rather than competitive benchmarks.

3. **Random Chance**: For four-option multiple-choice questions, random guessing would yield approximately 25% accuracy, indicating the model performs near random chance on these benchmarks.

4. **Evaluation Method**: The token probability approach focuses on direct selection rather than reasoning capability.

The results provide a reference point for assessing improvements in future model iterations and fine-tuning approaches.

Sources: [README.md:442-444]()

## 6. Running Evaluations

To run evaluations on your own instance of the model:

1. **C-Eval Evaluation**:
   - Download the C-Eval dataset
   - Run the notebook at [eval/c_eavl.ipynb]()
   - Results will be saved to the specified results directory

2. **CMMLU Evaluation**:
   - Clone the CMMLU repository
   - Run the notebook at [eval/cmmlu.ipynb]()
   - View aggregated results by category

Both evaluations support configuration options like batch size and model path to accommodate different testing environments.

Sources: [eval/c_eavl.ipynb:35-65](), [eval/cmmlu.ipynb:40-57]()

---

