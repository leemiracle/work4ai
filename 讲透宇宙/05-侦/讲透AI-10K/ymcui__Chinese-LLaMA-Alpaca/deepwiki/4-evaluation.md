<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-LLaMA-Alpaca · page 4 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SHA256.md](SHA256.md)
- [examples/README.md](examples/README.md)
- [pics/screencast.gif](pics/screencast.gif)
- [scripts/ceval/eval.py](scripts/ceval/eval.py)
- [scripts/ceval/evaluator.py](scripts/ceval/evaluator.py)
- [scripts/ceval/llama_evaluator.py](scripts/ceval/llama_evaluator.py)
- [scripts/ceval/subject_mapping.json](scripts/ceval/subject_mapping.json)

</details>



This page describes the evaluation methodology and benchmarks used to assess the performance of Chinese-LLaMA and Chinese-Alpaca models. It covers both subjective generation quality assessments and objective benchmarks, with a focus on the C-Eval methodology for quantitative performance evaluation.

## Overview of Evaluation Methods

The Chinese-LLaMA-Alpaca project employs two complementary evaluation approaches:

1. **Subjective Generation Quality Assessment**: Evaluates the model's text generation capabilities on various tasks through manual review and comparison.
2. **Objective Benchmark Testing**: Measures performance on standardized tests with clear right/wrong answers, particularly using the C-Eval benchmark for Chinese language understanding.

```mermaid
flowchart LR
    subgraph "Evaluation Methods"
        subjective["Subjective Assessment"]
        objective["Objective Benchmarks"]
    end

    subjective --> gen_quality["Generation Quality\nComparisons"]
    subjective --> human_rating["Human Ratings"]
    
    objective --> ceval["C-Eval Benchmark"]
    objective --> nlu["Other NLU Tasks"]
    
    gen_quality --> examples["Examples Directory"]
    human_rating --> arena["LLM Arena\nComparative Evaluation"]
    
    ceval --> results["Performance Metrics\n(Accuracy %)"]
    
    classDef methods fill:#f9f9f9,stroke:#333,stroke-width:1px
    class subjective,objective,gen_quality,human_rating,ceval,nlu,examples,arena,results methods
```

Sources: [README.md:204-231](), [examples/README.md:1-27]()

## C-Eval Benchmark

C-Eval is a comprehensive Chinese evaluation suite designed to test language model capabilities across multiple domains. The benchmark consists of multiple-choice questions spanning 52 different subjects across four main categories.

### Benchmark Structure

```mermaid
flowchart TD
    ceval["C-Eval Benchmark"] --> stem["STEM"]
    ceval --> social["Social Science"]
    ceval --> humanities["Humanities"]
    ceval --> other["Other"]
    
    stem --> stem_subj["Computer Science\nMathematics\nPhysics\nChemistry\nBiology\nEngineering"]
    social --> social_subj["Economics\nPolitics\nEducation\nGeography"]
    humanities --> hum_subj["History\nLiterature\nPhilosophy\nArt\nLaw"]
    other --> other_subj["Medicine\nAccounting\nSports\nEnvironment"]
    
    subgraph "Evaluation Sets"
        dev["Development Set\n(Few-shot Examples)"]
        val["Validation Set"]
        test["Test Set"]
    end
    
    ceval --> dev
    ceval --> val
    ceval --> test
    
    classDef category fill:#f9f9f9,stroke:#333,stroke-width:1px
    class ceval,stem,social,humanities,other,stem_subj,social_subj,hum_subj,other_subj,dev,val,test category
```

Sources: [scripts/ceval/subject_mapping.json:1-262]()

### Evaluation Methodology

The C-Eval evaluation process uses the following steps:

1. **Model Loading**: Load the Chinese-LLaMA or Chinese-Alpaca model.
2. **Prompt Construction**: Create appropriate prompts for the model (zero-shot or few-shot).
3. **Inference**: Generate responses for each question.
4. **Answer Extraction**: Extract the model's predicted answer (A, B, C, or D).
5. **Scoring**: Calculate accuracy scores for each subject and overall.

```mermaid
sequenceDiagram
    participant Data as "C-Eval Dataset"
    participant Evaluator as "Llama_Evaluator"
    participant Model as "Chinese-LLaMA/Alpaca"
    participant Results as "Results Processor"
    
    Data->>Evaluator: Load test questions
    
    alt Few-Shot Evaluation
        Data->>Evaluator: Load development examples
        Evaluator->>Evaluator: Generate few-shot prompt
    end
    
    loop For each question
        Evaluator->>Evaluator: Format question
        Evaluator->>Model: Send formatted prompt
        Model->>Evaluator: Generate response
        
        alt Constrained Decoding
            Evaluator->>Evaluator: Extract answer from logits
        else Regular Decoding
            Evaluator->>Evaluator: Extract answer from text
        end
        
        Evaluator->>Results: Record prediction
    end
    
    Results->>Results: Calculate accuracy by subject
    Results->>Results: Calculate grouped metrics
    Results->>Results: Save results to file
```

Sources: [scripts/ceval/eval.py:13-78](), [scripts/ceval/llama_evaluator.py:12-68]()

## Evaluation Settings

The evaluation system supports multiple testing configurations:

### Decoding Methods

1. **Zero-shot**: Model is provided with just the question and no examples.
2. **Few-shot (k=5)**: Model is given 5 example Q&A pairs before the test question.
3. **Chain-of-Thought (CoT)**: Encourages the model to "think step by step" when answering.

### Technical Parameters

- **Temperature**: Controls randomness in generation (default: 0.2).
- **Constrained Decoding**: Forces the model to output only valid choices (A, B, C, D).
- **Alpaca Prompt Format**: Option to use the instruction prompt format for Alpaca models.

```mermaid
flowchart TD
    subgraph "Evaluator Configuration"
        model["Load Model\nllama_evaluator.py"]
        decode["Decoding Method"]
        params["Generation Parameters"]
    end
    
    decode --> zeroshot["Zero-Shot\n(No Examples)"]
    decode --> fewshot["Few-Shot\n(k=5 Examples)"]
    decode --> cot["Chain-of-Thought\n(Step by Step Reasoning)"]
    
    params --> temp["Temperature\n(Default: 0.2)"]
    params --> constrained["Constrained Decoding\n(Force A,B,C,D Output)"]
    params --> prompt["Alpaca Prompt Format\n(with_prompt=True)"]
    
    model --> eval["Evaluation Loop\neval.py"]
    decode --> eval
    params --> eval
    
    eval --> logit_score["Score via Logits\n(Constrained Mode)"]
    eval --> text_score["Score via Text Extraction\n(Regular Mode)"]
    
    logit_score --> results["Results Calculation"]
    text_score --> results
    
    classDef config fill:#f9f9f9,stroke:#333,stroke-width:1px
    class model,decode,params,zeroshot,fewshot,cot,temp,constrained,prompt,eval,logit_score,text_score,results config
```

Sources: [scripts/ceval/eval.py:80-115](), [scripts/ceval/llama_evaluator.py:45-129]()

## Running Evaluations

To evaluate a model using the C-Eval benchmark, use the `eval.py` script with the following parameters:

```
python scripts/ceval/eval.py \
    --model_path /path/to/model \
    --few_shot True \
    --cot False \
    --ntrain 5 \
    --with_prompt False \
    --constrained_decoding True \
    --temperature 0.2 \
    --output_dir ./ceval_results \
    --do_test False
```

Key parameters:
- `--model_path`: Path to the model to evaluate
- `--few_shot`: Whether to use few-shot examples (True/False)
- `--cot`: Whether to use chain-of-thought reasoning (True/False)
- `--ntrain`: Number of few-shot examples to use
- `--with_prompt`: Whether to use the Alpaca instruction prompt format
- `--constrained_decoding`: Whether to force outputs to be valid choices
- `--do_test`: Whether to evaluate on the test set (vs. validation set)

Sources: [scripts/ceval/eval.py:79-115]()

## Answer Extraction Methods

When evaluating responses, the system extracts answers using two primary methods:

1. **Constrained Decoding**: Directly uses the model's output logits to select between A, B, C, or D.
2. **Text Extraction**: Uses regular expressions to extract the answer from the generated text.

For text extraction, the system uses a series of patterns to find the answer, including:
- Explicit markers like "答案是A" (the answer is A)
- Context clues from the explanation
- Fallback to selecting any A/B/C/D character in the response

Sources: [scripts/ceval/llama_evaluator.py:167-204]()

## Performance Results

The repository provides extensive evaluation results for different model variants on the C-Eval benchmark. Below is a summary of performance on the validation and test sets:

| Model | Valid (zero-shot) | Valid (5-shot) | Test (zero-shot) | Test (5-shot) |
|------------------------|:---------------:|:------------:|:--------------:|:-----------:|
| Chinese-Alpaca-Plus-33B | 46.5 | 46.3 | 44.9 | 43.5 |
| Chinese-Alpaca-33B | 43.3 | 42.6 | 41.6 | 40.4 |
| Chinese-Alpaca-Plus-13B | 43.3 | 42.4 | 41.5 | 39.9 |
| Chinese-Alpaca-Plus-7B | 36.7 | 32.9 | 36.4 | 32.3 |
| Chinese-LLaMA-Plus-33B | 37.4 | 40.0 | 35.7 | 38.3 |
| Chinese-LLaMA-33B | 34.9 | 38.4 | 34.6 | 39.5 |
| Chinese-LLaMA-Plus-13B | 27.3 | 34.0 | 27.8 | 33.3 |
| Chinese-LLaMA-Plus-7B | 27.3 | 28.3 | 26.9 | 28.4 |

Key observations:
- Larger models generally perform better
- Instruction-tuned Alpaca models outperform base LLaMA models
- Plus versions (trained on more data) typically outperform base versions
- Performance on zero-shot and few-shot settings is comparable, with varying results by model

Sources: [README.md:214-227]()

## Subjective Evaluation

In addition to objective benchmarks, the repository also includes subjective evaluation results comparing model quality across different model sizes and variants:

### Generation Quality Comparisons

Various comparison sets in the `examples` directory evaluate model generations across different tasks:

| Comparison Set | Models Compared | Avg. Score |
|----------------|----------------|------------|
| q4_7b-13b | Alpaca-7B vs Alpaca-13B | 7B: 49, 13B: 71 |
| q8_7b-13b-p7b | Alpaca-7B vs Alpaca-13B vs Alpaca-Plus-7B | 7B: 65.3, 13B: 70.9, Plus-7B: 75.3 |
| q8_13b-p7b-p13b | Alpaca-13B vs Alpaca-Plus-7B vs Alpaca-Plus-13B | 13B: 74.3, Plus-7B: 78.2, Plus-13B: 80.8 |
| f16_p7b-p13b-33b | Alpaca-Plus-7B vs Alpaca-Plus-13B vs Alpaca-33B | Plus-7B: 75.3, Plus-13B: 79.4, 33B: 82.0 |

The repository also provides an online model comparison arena where users can interactively compare model outputs and vote on their preferences:
- 📊 Alpaca models online arena: http://llm-arena.ymcui.com/

Sources: [README.md:209-212](), [examples/README.md:1-27]()

## Evaluation Limitations

The README notes some important limitations regarding the evaluation methodology:

1. Comprehensive assessment of large language models remains an ongoing research challenge
2. Different evaluation metrics may yield different results
3. Users are encouraged to evaluate models on their specific tasks of interest
4. No single evaluation method can fully capture model capabilities

Evaluations should be considered in the context of specific use cases, and results should be interpreted cautiously rather than as absolute measures of model quality.

Sources: [README.md:229-231]()

---

