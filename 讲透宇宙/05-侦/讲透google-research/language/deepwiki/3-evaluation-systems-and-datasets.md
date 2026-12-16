<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/language · page 3 Evaluation Systems and Datasets · fetched 2026-11-24 -->

# Evaluation Systems and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [language/asqa/README.md](language/asqa/README.md)
- [language/capwap/utils/io_utils.py](language/capwap/utils/io_utils.py)
- [language/compgen/csl/model/data/write_examples_beam.py](language/compgen/csl/model/data/write_examples_beam.py)
- [language/compgen/csl/targets/target_grammar.py](language/compgen/csl/targets/target_grammar.py)
- [language/compgen/nqg/README.md](language/compgen/nqg/README.md)
- [language/conpono/cpc/run_bilin_cpc.py](language/conpono/cpc/run_bilin_cpc.py)
- [language/conpono/cpc/run_cc_cpc.py](language/conpono/cpc/run_cc_cpc.py)
- [language/diffqg/annotation.py](language/diffqg/annotation.py)
- [language/diffqg/metrics.py](language/diffqg/metrics.py)
- [language/diffqg/run_metrics.py](language/diffqg/run_metrics.py)
- [language/emql/data_loader.py](language/emql/data_loader.py)
- [language/labs/drkit/hotpotqa/preprocessing/link_questions.py](language/labs/drkit/hotpotqa/preprocessing/link_questions.py)
- [language/mentionmemory/encoders/mention_memory_encoder_test.py](language/mentionmemory/encoders/mention_memory_encoder_test.py)
- [language/mentionmemory/modules/memory_attention_layer_test.py](language/mentionmemory/modules/memory_attention_layer_test.py)
- [language/mentionmemory/utils/checkpoint_utils_test.py](language/mentionmemory/utils/checkpoint_utils_test.py)
- [language/orqa/predict/orqa_demo.py](language/orqa/predict/orqa_demo.py)
- [language/realm/refresh_doc_embeds.py](language/realm/refresh_doc_embeds.py)
- [language/totto/README.md](language/totto/README.md)
- [language/totto/baseline_preprocessing/__init__.py](language/totto/baseline_preprocessing/__init__.py)
- [language/totto/create_table_to_text_html.py](language/totto/create_table_to_text_html.py)
- [language/totto/eval_pipeline_test.py](language/totto/eval_pipeline_test.py)
- [language/totto/prepare_predictions_for_eval.py](language/totto/prepare_predictions_for_eval.py)
- [language/totto/prepare_references_for_eval.py](language/totto/prepare_references_for_eval.py)
- [language/totto/table_to_text_html_utils.py](language/totto/table_to_text_html_utils.py)
- [language/totto/table_to_text_utils.py](language/totto/table_to_text_utils.py)
- [language/totto/table_to_text_utils_test.py](language/totto/table_to_text_utils_test.py)
- [language/totto/totto_eval.sh](language/totto/totto_eval.sh)
- [language/totto/totto_parent_eval.py](language/totto/totto_parent_eval.py)
- [language/wikipedia_anchors/README.md](language/wikipedia_anchors/README.md)
- [language/wino_dict/README.md](language/wino_dict/README.md)
- [language/wino_dict/create_new_words.py](language/wino_dict/create_new_words.py)
- [language/wino_dict/generate.py](language/wino_dict/generate.py)
- [language/wino_dict/utils.py](language/wino_dict/utils.py)

</details>



This page documents the evaluation systems and datasets available in the language repository for assessing model performance across various natural language processing tasks. This includes metrics implementations, evaluation frameworks, and benchmark datasets used to measure model quality in a standardized way.

For information about model training and architecture, see [Core Language Models](#2).

## Overview of Evaluation Systems

The language repository provides several evaluation systems and datasets designed to test different aspects of language understanding and generation:

```mermaid
graph TD
    subgraph "Evaluation Frameworks"
        DiffQG["DiffQG<br/>Question Generation Metrics"]
        ToTToEval["ToTTo Evaluation<br/>Table-to-Text Generation"]
        PARENT["PARENT Metric<br/>Table-to-Text Evaluation"]
        BLEURT["BLEURT Integration<br/>Learned Evaluation Metric"]
    end

    subgraph "Evaluation Datasets"
        ASQA["ASQA<br/>Ambiguous Question Answering"]
        ToTTo["ToTTo<br/>Table-to-Text Generation"]
        WinoDict["WinoDict<br/>Definition Understanding"]
        WikiAnchors["Wikipedia Anchors<br/>Hyperlink Refinement"]
    end

    subgraph "Common Metrics"
        ROUGE["ROUGE<br/>Text Similarity"]
        BLEU["BLEU<br/>N-gram Overlap"]
        F1["F1 Score<br/>Precision/Recall Balance"]
        QAMetrics["QA Metrics<br/>Answer Correctness"]
    end

    DiffQG --> ROUGE
    DiffQG --> F1
    ToTToEval --> BLEU
    ToTToEval --> PARENT
    ToTToEval --> BLEURT
    ASQA --> ROUGE
    ASQA --> QAMetrics
```

Sources: [language/diffqg/metrics.py:1-449](), [language/totto/README.md:1-121](), [language/asqa/README.md:1-225](), [language/wino_dict/README.md:1-65](), [language/totto/totto_parent_eval.py:1-100]()

## Evaluation Metrics and Frameworks

### DiffQG - Differential Question Generation

DiffQG provides a suite of metrics for evaluating question generation quality and detecting changes between generated and reference questions.

```mermaid
graph TD
    subgraph "DiffQG Evaluation Components"
        ScorerClass["Scorer<br/>Main evaluation class"]
        QsimModel["QsimModel<br/>Question similarity detection"]
        ScoreClass["Score<br/>Evaluation result container"]
        ScoredPair["ScoredPair<br/>Paired annotation + scores"]
    end

    subgraph "Metrics"
        RougeL["RougeL<br/>Longest common subsequence"]
        F1["F1<br/>Token overlap"]
        BLEURT["BLEURT<br/>(Optional)"]
        QSimScore["Query Similarity<br/>(Optional)"]
        ChangeLabels["Change Labels<br/>TP/FP/TN/FN"]
    end

    ScorerClass --> RougeL
    ScorerClass --> F1
    ScorerClass --> BLEURT
    ScorerClass --> QSimScore
    ScorerClass --> ChangeLabels
    QsimModel --> QSimScore
    
    ScorerClass --> ScoreClass
    ScoreClass --> ScoredPair
    
    ScoredPair --> AggregateMetrics["Calculate Metrics<br/>Aggregate across examples"]
```

Key components:

- **Scorer**: Main class that computes similarity between questions
- **QsimModel**: Cross-encoder model for detecting question similarity  
- **Score categories**: Evaluates true/false positives and negatives for question changes
- **Metrics**: ROUGE-L, F1, BLEURT (optional), and question similarity

Example usage:

```python
# Score annotations with DiffQG
scored_annotations = list(metrics.score_annotations(
    paired_annotations,
    qsim_model_name="cross-encoder/quora-roberta-large",
    bleurt_checkpoint="/path/to/bleurt",
    batch_size=32
))

# Calculate aggregated metrics
results = metrics.calculate_metrics(scored_annotations)
```

Sources: [language/diffqg/metrics.py:16-449](), [language/diffqg/run_metrics.py:1-158](), [language/diffqg/annotation.py:1-141]()

### ToTTo Evaluation Pipeline

ToTTo (Table-to-Text Generation) provides a comprehensive evaluation pipeline that combines multiple metrics for assessing text generated from tables.

```mermaid
graph TD
    subgraph "ToTTo Evaluation Pipeline"
        InputPrediction["Model Predictions<br/>(text file)"]
        InputTarget["Gold Standard<br/>(jsonl file)"]
        PrepRefs["prepare_references_for_eval.py<br/>Extract references"]
        RunBLEU["BLEU Evaluation<br/>N-gram precision"]
        RunPARENT["PARENT Evaluation<br/>Table-aware metric"]
        RunBLEURT["BLEURT Evaluation<br/>(Optional)"]
        OutputMetrics["Evaluation Results<br/>Overall + Subsets"]
    end
    
    InputPrediction --> PrepRefs
    InputTarget --> PrepRefs
    PrepRefs --> References["Reference texts<br/>+ tables in PARENT format"]
    References --> RunBLEU
    References --> RunPARENT
    References --> RunBLEURT
    RunBLEU --> OutputMetrics
    RunPARENT --> OutputMetrics
    RunBLEURT --> OutputMetrics
    
    subgraph "Evaluation Subsets"
        OverallSet["All Examples"]
        OverlapSet["Overlap Subset<br/>Table sharing"]
        NonOverlapSet["Non-overlap Subset<br/>No table sharing"]
    end
    
    OutputMetrics --> OverallSet
    OutputMetrics --> OverlapSet
    OutputMetrics --> NonOverlapSet
```

The evaluation is performed by running the `totto_eval.sh` script that:

1. Prepares references and tables from the target data
2. Computes BLEU using Moses script
3. Computes PARENT metric for table-aware evaluation
4. Optionally computes BLEURT if a checkpoint is provided
5. Reports metrics for the overall dataset and specific subsets

Example usage:

```bash
bash language/totto/totto_eval.sh --prediction_path predictions.txt \
                                 --target_path target_data.jsonl \
                                 --output_dir ./output \
                                 --bleurt_ckpt path/to/bleurt_checkpoint
```

Sources: [language/totto/totto_eval.sh:1-200](), [language/totto/README.md:52-107](), [language/totto/prepare_references_for_eval.py:1-195](), [language/totto/totto_parent_eval.py:1-100](), [language/totto/eval_pipeline_test.py:1-142]()

### PARENT Metric

PARENT (Precision And Recall of Entailed N-grams from Tables) is specifically designed for evaluating table-to-text generation by considering both table content and reference text.

Key features:

- Measures precision and recall of n-grams entailed by the table
- Handles tables with (attribute, value) pairs or (head, relation, tail) triples
- Considers table values when calculating n-gram overlap
- Combines precision and recall into a final F-score
- Correlates better with human judgments for table-to-text tasks

Example usage within the ToTTo evaluation pipeline:

```python
precision, recall, f_score, all_f_scores = parent(
    predictions=prediction_tokens,
    references=reference_tokens,
    precision_tables=precision_tables,
    recall_tables=recall_tables,
    lambda_weight=0.5,
    smoothing=0.00001,
    max_order=4
)
```

Sources: [language/totto/totto_parent_eval.py:1-445](), [language/totto/eval_pipeline_test.py:109-136]()

## Evaluation Datasets

### ASQA - Ambiguous Questions with Long-Form Answers

ASQA is a dataset focusing on ambiguous factoid questions that require long-form answers covering multiple interpretations of the question.

```mermaid
graph TD
    subgraph "ASQA Dataset"
        AmbQuestion["Ambiguous Question<br/>Multiple interpretations"]
        DisambiguatedPairs["Disambiguated QA Pairs<br/>Short answers"]
        LongFormAnswer["Long-Form Answer<br/>Covering all interpretations"]
        SupplementalKnowledge["Supporting Knowledge<br/>From Wikipedia"]
    end
    
    subgraph "ASQA Evaluation"
        RougeL["ROUGE-L<br/>Overall text quality"]
        QAEM["QA-EM<br/>Exact match"]
        QAF1["QA-F1<br/>Answer overlap"]
        QAHit["QA-Hit<br/>Answer coverage"]
        DensityRatio["DR<br/>Overall score"]
    end
    
    AmbQuestion --> RobertaFormat["Convert to Roberta format<br/>QA evaluation"]
    DisambiguatedPairs --> RobertaFormat
    LongFormAnswer --> RougeL
    
    RobertaFormat --> RobertaQA["Run Roberta QA<br/>SQuAD 2.0 model"]
    RobertaQA --> QAEM
    RobertaQA --> QAF1
    RobertaQA --> QAHit
    
    RougeL --> DensityRatio
    QAF1 --> DensityRatio
```

Key features:

- Focus on ambiguous factoid questions
- Contains both long-form answers and extractive QA pairs
- Evaluation uses both ROUGE for text quality and QA metrics for answer correctness
- Includes a leaderboard for benchmarking systems

Evaluation process:

1. Convert predictions to Roberta input format
2. Run Roberta SQuAD 2.0 model for QA evaluation
3. Calculate ROUGE-L for text similarity
4. Compute QA metrics (EM, F1, Hit)
5. Calculate overall Density Ratio (DR) score

Sources: [language/asqa/README.md:1-225]()

### ToTTo - Table-to-Text Generation

ToTTo is an English table-to-text dataset with over 120,000 examples for controlled text generation. It requires generating a one-sentence description based on a highlighted section of a Wikipedia table.

Key features:

- Tables from English Wikipedia with highlighted cells
- Annotated descriptions that faithfully reflect highlighted content
- Iterative cleaning and correction by human annotators
- Evaluation using BLEU, PARENT, and BLEURT metrics

Dataset visualization:

```bash
python3 -m language.totto.create_table_to_text_html \
  --input_path="data.jsonl" --output_dir="./visualizations"
```

Baseline preprocessing:

```bash
python3 -m language.totto.baseline_preprocessing.preprocess_data_main \
  --input_path="data.jsonl" --output_path="./processed_data.jsonl"
```

Sources: [language/totto/README.md:1-121](), [language/totto/create_table_to_text_html.py:1-59](), [language/totto/table_to_text_utils.py:1-20]()

### WinoDict - Definition Understanding

WinoDict evaluates language models' ability to acquire new vocabulary through definitions during in-context learning, using coreference resolution as a test case.

```mermaid
graph TD
    subgraph "WinoDict Dataset Creation"
        CreateNewWords["create_new_words.py<br/>Generate novel words"]
        NGramGenerator["NGramGenerator<br/>Character-level model"]
        Morphology["Morphology Rules<br/>Word form variations"]
        Generate["generate.py<br/>Create examples"]
        WinogradSchema["Winograd Schema<br/>Coreference resolution"]
    end
    
    CreateNewWords --> NGramGenerator
    NGramGenerator --> Morphology
    Morphology --> Generate
    WinogradSchema --> Generate
    Generate --> WinoDictExamples["WinoDict Examples<br/>Context + definition + ambiguity"]
    
    subgraph "Example Structure"
        Definition["Definition of new word"]
        Sentence["Ambiguous sentence<br/>with pronoun"]
        Options["Resolution options<br/>Two interpretations"]
    end
    
    WinoDictExamples --> Definition
    WinoDictExamples --> Sentence
    WinoDictExamples --> Options
```

Example WinoDict item:
> The verb to plest means to be scared of, or want to avoid an object. The city councilmen refused the demonstrators a permit because **they** plested violence.

versus

> The verb to plest means to publicly recommend or support. The city councilmen refused the demonstrators a permit because **they** plested violence.

Generation process:

1. Create novel words with varying probabilistic properties
2. Generate word forms for different parts of speech
3. Integrate words into Winograd Schema Challenge examples
4. Create control and test conditions with different definitions

Sources: [language/wino_dict/README.md:1-65](), [language/wino_dict/create_new_words.py:1-334](), [language/wino_dict/generate.py:1-151](), [language/wino_dict/utils.py:1-250]()

### Wikipedia Anchors

Wikipedia Anchors provides datasets for evaluating anchor prediction - identifying the specific part of a linked target webpage that is most relevant to the source context.

Key features:

- **AuthorAnchors**: 27,186 training, 3,398 dev, and 3,398 test examples from naturally-occurring anchored hyperlinks
- **ReaderAnchors**: 443 examples with human judgments of the most relevant target paragraphs
- JSON format with source context, target paragraphs, and relevance annotations

Data format:
```json
{
  "src_title": "Source page title",
  "src_context": "Source page content",
  "tgt_title": "Target page title",
  "candidate_anchors": [
    {
      "text": "Target paragraph content",
      "heading": "Section heading",
      "heading_level": 1
    }
  ],
  "relevant_anchor_indices": [0, 2],
  "example_id": "unique-id"
}
```

Sources: [language/wikipedia_anchors/README.md:1-69]()

## Common Evaluation Metrics

The evaluation frameworks leverage several standard metrics:

| Metric | Description | Implementation | Used By |
|--------|-------------|----------------|---------|
| ROUGE | Recall-Oriented Understudy for Gisting Evaluation. Measures n-gram overlap, longest common subsequence, etc. | `rouge_scorer` in DiffQG | DiffQG, ASQA |
| BLEU | Bilingual Evaluation Understudy. Precision-focused n-gram overlap metric | SacreBLEU package | ToTTo |
| F1 Score | Harmonic mean of precision and recall. For text, typically token-level overlap | Custom implementation in DiffQG | DiffQG, ASQA |
| PARENT | Precision And Recall of Entailed N-grams from Table. Table-aware text evaluation | `totto_parent_eval.py` | ToTTo |
| BLEURT | BERT-based learned metric for text evaluation | External dependency | ToTTo, DiffQG |
| QA Metrics | Exact Match (EM), F1, and Hit Rate for answer correctness | Roberta SQuAD 2.0 model | ASQA |

Sources: [language/diffqg/metrics.py:230-306](), [language/totto/totto_parent_eval.py:34-270](), [language/asqa/README.md:42-125]()

## Integration and Execution

### Running DiffQG Evaluation

To evaluate question generation with DiffQG:

```bash
python -m language.diffqg.run_metrics \
  --gold_annotations path/to/gold.jsonl \
  --predicted_annotations path/to/predictions.jsonl \
  --output_scores path/to/scores.jsonl \
  --output_metrics path/to/metrics.json \
  --bleurt_checkpoint path/to/bleurt \
  --run_qsim \
  --qsim_model_name cross-encoder/quora-roberta-large \
  --batch_size 32
```

Sources: [language/diffqg/run_metrics.py:1-158]()

### Running ToTTo Evaluation

To evaluate table-to-text generation:

```bash
bash language/totto/totto_eval.sh \
  --prediction_path path/to/predictions.txt \
  --target_path path/to/targets.jsonl \
  --output_dir ./output \
  --bleurt_ckpt path/to/bleurt_checkpoint
```

Sources: [language/totto/totto_eval.sh:16-96](), [language/totto/README.md:52-107]()

### Running ASQA Evaluation

Three-step evaluation process:

1. Convert predictions to Roberta format:
```bash
python convert_to_roberta_format.py \
  --asqa ./dataset/ASQA.json \
  --predictions path/to/predictions.json \
  --split dev \
  --output_path ./output_dir
```

2. Run Roberta QA inference:
```bash
python run_qa.py \
  --model_name_or_path ./roberta/roberta-squad \
  --validation_file ./output_dir/qa.json \
  --do_eval \
  --version_2_with_negative \
  --output_dir ./output_dir
```

3. Calculate final metrics:
```bash
python scoring.py \
  --asqa ./dataset/ASQA.json \
  --predictions ./output_dir/predictions.json \
  --roberta_output ./output_dir/eval_predictions.json \
  --split dev \
  --out_dir ./output_dir
```

Sources: [language/asqa/README.md:67-125]()

## Extending Evaluation Systems

To add a new metric or dataset to the evaluation frameworks:

1. For DiffQG:
   - Add new metric computation to the `Scorer` class
   - Update the `Score` dataclass to include the new metric
   - Modify the aggregation functions to handle the new metric

2. For ToTTo:
   - Create a new reference processing script for the new dataset format
   - Modify `prepare_references_for_eval.py` to handle the new dataset
   - Update `totto_eval.sh` to include the new evaluation pipeline

3. For ASQA:
   - Add new QA metrics to the scoring script
   - Modify the data conversion process for the new model format
   - Update the final metric calculation to include new metrics

4. For WinoDict:
   - Create new word generation rules or morphology templates
   - Add new example generation strategies in `generate.py`
   - Implement new in-context learning scenarios

Sources: [language/diffqg/metrics.py:399-449](), [language/totto/totto_eval.sh:16-96](), [language/wino_dict/generate.py:85-150]()

---

