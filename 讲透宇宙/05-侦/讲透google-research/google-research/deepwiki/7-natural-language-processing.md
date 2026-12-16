<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/google-research · page 7 Natural Language Processing · fetched 2026-11-24 -->

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evanet/README.md](evanet/README.md)
- [evanet/data/README.md](evanet/data/README.md)
- [evanet/run.sh](evanet/run.sh)
- [flax_models/t5x/README.md](flax_models/t5x/README.md)
- [goemotions/README.md](goemotions/README.md)
- [goemotions/analyze_data.py](goemotions/analyze_data.py)
- [goemotions/calculate_metrics.py](goemotions/calculate_metrics.py)
- [goemotions/data/full_dataset/README.md](goemotions/data/full_dataset/README.md)
- [goemotions/extract_words.py](goemotions/extract_words.py)
- [goemotions/goemotions_model_card.pdf](goemotions/goemotions_model_card.pdf)
- [goemotions/ppca.py](goemotions/ppca.py)
- [isl/README.md](isl/README.md)
- [isl/data_gen_real.py](isl/data_gen_real.py)
- [isl/data_gen_syn.py](isl/data_gen_syn.py)
- [isl/isl_module.py](isl/isl_module.py)
- [isl/isl_synthetic_exp.py](isl/isl_synthetic_exp.py)
- [isl/main_isl_selfsupervised.py](isl/main_isl_selfsupervised.py)
- [isl/main_isl_supervised.py](isl/main_isl_supervised.py)
- [isl/metrics.py](isl/metrics.py)
- [isl/mlp.py](isl/mlp.py)
- [isl/requirements.txt](isl/requirements.txt)
- [isl/run.sh](isl/run.sh)
- [norml/README.md](norml/README.md)
- [norml/run.sh](norml/run.sh)
- [performer/fast_attention/README.md](performer/fast_attention/README.md)
- [performer/fast_attention/jax/fast_attention.py](performer/fast_attention/jax/fast_attention.py)
- [performer/fast_attention/jax/fast_attention_test.py](performer/fast_attention/jax/fast_attention_test.py)
- [performer/fast_attention/tensorflow/README.md](performer/fast_attention/tensorflow/README.md)
- [performer/fast_attention/tensorflow/fast_attention.py](performer/fast_attention/tensorflow/fast_attention.py)
- [performer/fast_attention/tensorflow/fast_attention_test.py](performer/fast_attention/tensorflow/fast_attention_test.py)
- [performer/fast_attention/tensorflow/util.py](performer/fast_attention/tensorflow/util.py)
- [performer/models/slim_performer/README.md](performer/models/slim_performer/README.md)
- [performer/models/slim_performer/pytorch/README.md](performer/models/slim_performer/pytorch/README.md)
- [performer/models/slim_performer/pytorch/numerator_and_denominator.py](performer/models/slim_performer/pytorch/numerator_and_denominator.py)
- [performer/models/slim_performer/pytorch/slim_performer_model.py](performer/models/slim_performer/pytorch/slim_performer_model.py)
- [performer/models/slim_performer/pytorch/train.py](performer/models/slim_performer/pytorch/train.py)
- [rouge/README.md](rouge/README.md)
- [rouge/__init__.py](rouge/__init__.py)
- [rouge/io.py](rouge/io.py)
- [rouge/io_test.py](rouge/io_test.py)
- [rouge/requirements.txt](rouge/requirements.txt)
- [rouge/rouge.py](rouge/rouge.py)
- [rouge/rouge_scorer.py](rouge/rouge_scorer.py)
- [rouge/rouge_scorer_test.py](rouge/rouge_scorer_test.py)
- [rouge/run.sh](rouge/run.sh)
- [rouge/scoring.py](rouge/scoring.py)
- [rouge/scoring_test.py](rouge/scoring_test.py)
- [rouge/setup.py](rouge/setup.py)
- [rouge/tokenize.py](rouge/tokenize.py)
- [rouge/tokenize_test.py](rouge/tokenize_test.py)
- [rouge/tokenizers.py](rouge/tokenizers.py)
- [rouge/tokenizers_test.py](rouge/tokenizers_test.py)
- [routing_transformer/README.md](routing_transformer/README.md)
- [routing_transformer/routing_tf_api.py](routing_transformer/routing_tf_api.py)
- [routing_transformer/routing_transformer_test.py](routing_transformer/routing_transformer_test.py)
- [routing_transformer/sparse_image_transformer.py](routing_transformer/sparse_image_transformer.py)
- [routing_transformer/sparse_transformer.py](routing_transformer/sparse_transformer.py)
- [routing_transformer/t2t_datagen.py](routing_transformer/t2t_datagen.py)
- [routing_transformer/t2t_decoder.py](routing_transformer/t2t_decoder.py)
- [routing_transformer/t2t_eval.py](routing_transformer/t2t_eval.py)
- [routing_transformer/t2t_trainer.py](routing_transformer/t2t_trainer.py)
- [routing_transformer/utils.py](routing_transformer/utils.py)
- [screen2words/screen2words_eval.py](screen2words/screen2words_eval.py)
- [smith/input_fns.py](smith/input_fns.py)
- [smith/modeling.py](smith/modeling.py)
- [smith/modeling_test.py](smith/modeling_test.py)
- [smith/run_smith.py](smith/run_smith.py)
- [smith/utils.py](smith/utils.py)
- [soft_sort/jax/ops.py](soft_sort/jax/ops.py)
- [soft_sort/jax/ops_test.py](soft_sort/jax/ops_test.py)
- [soft_sort/jax/sinkhorn.py](soft_sort/jax/sinkhorn.py)
- [soft_sort/jax/sinkhorn_test.py](soft_sort/jax/sinkhorn_test.py)
- [soft_sort/jax/soft_quantilizer.py](soft_sort/jax/soft_quantilizer.py)
- [soft_sort/jax/soft_quantilizer_test.py](soft_sort/jax/soft_quantilizer_test.py)
- [summae/README.md](summae/README.md)
- [summae/baselines/extractive_baseline.py](summae/baselines/extractive_baseline.py)
- [summae/beam_search.py](summae/beam_search.py)
- [summae/data_util.py](summae/data_util.py)
- [summae/human_and_extractive.py](summae/human_and_extractive.py)
- [summae/model_test.py](summae/model_test.py)
- [summae/p2s_eval.py](summae/p2s_eval.py)
- [summae/process_rocstories.py](summae/process_rocstories.py)
- [summae/requirements.txt](summae/requirements.txt)
- [summae/run_locally.sh](summae/run_locally.sh)
- [summae/sample.py](summae/sample.py)
- [summae/testdata/best/README.md](summae/testdata/best/README.md)
- [summae/text_encoder.py](summae/text_encoder.py)
- [summae/text_encoder_test.py](summae/text_encoder_test.py)
- [summae/tokenizer.py](summae/tokenizer.py)
- [summae/transformer_test.py](summae/transformer_test.py)
- [summae/util.py](summae/util.py)
- [t5_closed_book_qa/t5_cbqa/metrics_test.py](t5_closed_book_qa/t5_cbqa/metrics_test.py)
- [t5_closed_book_qa/t5_cbqa/postprocessors.py](t5_closed_book_qa/t5_cbqa/postprocessors.py)
- [t5_closed_book_qa/t5_cbqa/postprocessors_test.py](t5_closed_book_qa/t5_cbqa/postprocessors_test.py)
- [t5_closed_book_qa/t5_cbqa/preprocessors.py](t5_closed_book_qa/t5_cbqa/preprocessors.py)
- [t5_closed_book_qa/t5_cbqa/preprocessors_test.py](t5_closed_book_qa/t5_cbqa/preprocessors_test.py)
- [t5_closed_book_qa/t5_cbqa/tasks.py](t5_closed_book_qa/t5_cbqa/tasks.py)
- [uq_benchmark_2019/criteo/data_lib.py](uq_benchmark_2019/criteo/data_lib.py)
- [uq_benchmark_2019/criteo/data_lib_test.py](uq_benchmark_2019/criteo/data_lib_test.py)
- [uq_benchmark_2019/criteo/hparams_lib.py](uq_benchmark_2019/criteo/hparams_lib.py)
- [uq_benchmark_2019/criteo/models_lib.py](uq_benchmark_2019/criteo/models_lib.py)
- [uq_benchmark_2019/criteo/run_predict.py](uq_benchmark_2019/criteo/run_predict.py)
- [uq_benchmark_2019/criteo/run_train.py](uq_benchmark_2019/criteo/run_train.py)
- [wt5/README.md](wt5/README.md)
- [wt5/requirements.txt](wt5/requirements.txt)
- [wt5/run.sh](wt5/run.sh)
- [wt5/wt5/gin/sequence_lengths/cos_e_v001.gin](wt5/wt5/gin/sequence_lengths/cos_e_v001.gin)
- [wt5/wt5/gin/sequence_lengths/eraser_multi_rc_v011.gin](wt5/wt5/gin/sequence_lengths/eraser_multi_rc_v011.gin)
- [wt5/wt5/gin/sequence_lengths/esnli_v002.gin](wt5/wt5/gin/sequence_lengths/esnli_v002.gin)
- [wt5/wt5/gin/sequence_lengths/movie_rationales_v010.gin](wt5/wt5/gin/sequence_lengths/movie_rationales_v010.gin)
- [wt5/wt5/metrics.py](wt5/wt5/metrics.py)
- [wt5/wt5/metrics_test.py](wt5/wt5/metrics_test.py)
- [wt5/wt5/mixtures.py](wt5/wt5/mixtures.py)
- [wt5/wt5/postprocessors.py](wt5/wt5/postprocessors.py)
- [wt5/wt5/postprocessors_test.py](wt5/wt5/postprocessors_test.py)
- [wt5/wt5/preprocessors_test.py](wt5/wt5/preprocessors_test.py)
- [wt5/wt5/tasks.py](wt5/wt5/tasks.py)
- [wt5/wt5/tasks_test.py](wt5/wt5/tasks_test.py)

</details>



The `google-research` repository contains a diverse collection of tools, models, and benchmarks for Natural Language Processing (NLP). This research spans from fundamental architecture improvements like efficient Transformers to specialized evaluation metrics for summarization and fine-grained emotion classification.

### Text Evaluation Metrics
The repository provides a native Python implementation of **ROUGE** (Recall-Oriented Understudy for Gisting Evaluation), a standard metric for text summarization. This implementation is designed to replicate the results of the original Perl-based ROUGE package while offering modern Pythonic integration [rouge/README.md:5-23]().

The `RougeScorer` class supports several variants:
*   **ROUGE-N**: N-gram based scoring (e.g., ROUGE-1, ROUGE-2) [rouge/rouge_scorer.py:155-162]().
*   **ROUGE-L**: Longest Common Subsequence (LCS) at the sentence level [rouge/rouge_scorer.py:134-136]().
*   **ROUGE-Lsum**: Summary-level LCS where newlines are interpreted as sentence boundaries [rouge/rouge_scorer.py:137-154]().

For details, see [Text Evaluation Metrics](#7.1).

**Sources:** [rouge/rouge_scorer.py:50-88](), [rouge/README.md:23-56]()

---

### Efficient Transformer Architectures
To address the quadratic complexity of standard attention mechanisms, several efficient Transformer variants are implemented:
*   **Routing Transformer**: Uses content-based sparse attention by clustering queries and keys to reduce complexity [routing_transformer/README.md:1-10](). It defines a `SparseTransformer` class that manages local and routing attention heads [routing_transformer/sparse_transformer.py:31-60]().
*   **Performer**: Implements the **FAVOR+** (Fast Attention Via Positive Orthogonal Random Features) algorithm to provide a linear-complexity approximation of softmax attention [performer/fast_attention/README.md:1-10]().
*   **SLiM-Performer**: A variant focused on sub-linear memory consumption for long-sequence modeling [performer/models/slim_performer/README.md:1-5]().

For details, see [Efficient Transformer Architectures](#7.2).

**Sources:** [routing_transformer/sparse_transformer.py:31-80](), [routing_transformer/README.md:75-85](), [performer/models/slim_performer/README.md:1-18]()

---

### NLP Tasks and Benchmarks
The repository hosts several high-impact datasets and task frameworks:
*   **WT5 (Why T5?)**: A framework for explainable NLP where models are trained to produce both a prediction and a natural language explanation [wt5/wt5/tasks.py:16-40]().
*   **T5 Closed-Book QA**: Implements tasks for Question Answering without external context, utilizing datasets like **Natural Questions** and **Web Questions** [t5_closed_book_qa/t5_cbqa/tasks.py:47-60]().
*   **GoEmotions**: A large-scale dataset of 58k Reddit comments labeled with 27 fine-grained emotion categories [goemotions/README.md:1-19]().

For details, see [NLP Tasks and Benchmarks](#7.3).

**Sources:** [wt5/wt5/tasks.py:53-100](), [t5_closed_book_qa/t5_cbqa/tasks.py:60-125](), [goemotions/README.md:1-32]()

---

### Multilingual and Script Processing
Research into multilingual NLP includes specialized processing for non-Latin scripts and cross-lingual transfer. This includes tools for **Perso-Arabic script normalization** and investigating how neural language models handle varying spelling conventions across different regions and languages.

For details, see [Multilingual and Script Processing](#7.4).

---

### System-to-Code Entity Mapping

The following diagrams illustrate the relationship between high-level NLP systems and their corresponding implementations in the codebase.

#### Text Evaluation and Summarization Flow
This diagram shows how the `RougeScorer` interacts with tokenizers and scoring logic to evaluate generated text.

```mermaid
graph TD
    subgraph "Evaluation Logic"
        A["RougeScorer"] --> B["DefaultTokenizer"]
        A --> C["scoring.BaseScorer"]
    end

    subgraph "Metric Calculations"
        A --> D["_score_ngrams (ROUGE-N)"]
        A --> E["_score_lcs (ROUGE-L)"]
        A --> F["_summary_level_lcs (ROUGE-Lsum)"]
    end

    subgraph "File Operations"
        G["rouge.rouge (CLI)"] --> A
        G --> H["io.read_text_file"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [rouge/rouge_scorer.py:50-165](), [rouge/rouge.py:65-72](), [rouge/tokenizers.py:25-40]()

#### Sparse Attention and Transformer Components
This diagram maps the components of the Routing Transformer architecture to the classes and functions defined in the `routing_transformer` module.

```mermaid
graph TD
    subgraph "Model Architecture"
        ST["SparseTransformer"] --> TE["transformer_encoder_layers"]
        ST --> TD["transformer_decoder_layers"]
    end

    subgraph "Attention Mechanisms"
        TE --> MHA["multihead_attention_nd"]
        TD --> MHA
        MHA --> RA["routing_attention"]
        MHA --> LA["local_attention"]
    end

    subgraph "Data Utilities"
        ST --> EB["get_embeddings"]
        ST --> RS["right_shift_blockwise_nd"]
    end

    style ST stroke-width:2px
    style MHA stroke-width:2px
```
**Sources:** [routing_transformer/sparse_transformer.py:31-130](), [routing_transformer/utils.py:164-184](), [routing_transformer/utils.py:135-161]()

---

### Summary of Key NLP Entities

| Category | Key Entities | Role |
| :--- | :--- | :--- |
| **Metrics** | `RougeScorer` | Native Python implementation for ROUGE-N/L evaluation. |
| **Efficient Attention** | `SparseTransformer` | Implements content-based routing for sparse attention. |
| **Task Frameworks** | `TaskRegistry` | SeqIO-based registry for WT5 and CBQA tasks. |
| **Data Handling** | `preprocessors.cos_e` | Prepares CoS-E (Common Sense Explanations) data for T5. |
| **Embeddings** | `get_channel_embeddings` | Handles multi-dimensional positional and channel embeddings. |

**Sources:** [rouge/rouge_scorer.py:50-51](), [routing_transformer/sparse_transformer.py:31-32](), [wt5/wt5/tasks.py:31-55](), [routing_transformer/utils.py:47-52]()

---

