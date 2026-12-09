<!-- source: DeepWiki mcp.deepwiki.com · repo rjha18/vec2vec · page 4 Evaluation System · fetched 2026-11-28 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/eval_utils.py](utils/eval_utils.py)

</details>



The evaluation system provides comprehensive assessment capabilities for embedding translation quality across multiple dimensions. This system measures both embedding-space metrics (cosine similarity, VSP) and text-generation quality (BLEU, F1) to validate translator performance.

For information about the training pipeline that uses these evaluation components, see [Core Training System](#2). For details on specific evaluation scripts and entry points, see [Evaluation Scripts](#4.1). For visualization tools and metrics details, see [Metrics and Visualization](#4.2).

## Core Evaluation Framework

The evaluation system is centered around the `eval_loop_` function which orchestrates comprehensive evaluation across multiple metric types and modalities.

```mermaid
flowchart TD
    eval_loop_["eval_loop_()"] --> process_batch["process_batch()"]
    eval_loop_ --> translator_forward["translator()"]
    translator_forward --> eval_batch["eval_batch()"]
    translator_forward --> text_batch["text_batch()"]
    translator_forward --> classification_batch["classification_batch()"]
    translator_forward --> create_heatmap["create_heatmap()"]
    
    eval_batch --> merge_dicts["merge_dicts()"]
    text_batch --> merge_dicts
    classification_batch --> merge_dicts
    create_heatmap --> merge_dicts
    
    merge_dicts --> mean_dicts["mean_dicts()"]
    mean_dicts --> results["Evaluation Results"]
    
    subgraph "Evaluation Types"
        eval_batch
        text_batch
        classification_batch
        create_heatmap
    end
    
    subgraph "Metrics Computed"
        mse["MSE Loss"]
        cos["Cosine Similarity"]
        vsp["VSP (Vector Space Preservation)"]
        bleu["BLEU Score"]
        f1["F1 Score"]
        topk["Top-k Accuracy"]
    end
    
    eval_batch --> mse
    eval_batch --> cos
    eval_batch --> vsp
    text_batch --> bleu
    text_batch --> f1
    classification_batch --> topk
```

The `eval_loop_` function [utils/eval_utils.py:336-377]() serves as the main evaluation orchestrator, processing batches of data through multiple evaluation modes based on configuration parameters.

| Configuration Parameter | Purpose | Evaluation Type Enabled |
|-------------------------|---------|------------------------|
| `top_k_batches` | Number of batches for heatmap generation | Translation accuracy visualization |
| `text_batches` | Number of batches for text evaluation | BLEU/F1 text quality metrics |
| `top_k_size` | Sample size for accuracy computation | Top-k accuracy and ranking |
| `heatmap_size` | Visualization matrix dimensions | Cosine similarity heatmaps |

Sources: [utils/eval_utils.py:336-377]()

## Embedding-Space Evaluation

The core embedding evaluation computes reconstruction and translation quality metrics in the embedding space directly.

```mermaid
flowchart LR
    subgraph "Input Processing"
        ins["Input Embeddings"]
        recons["Reconstructions"]
        translations["Translations"]
    end
    
    subgraph "eval_batch() Metrics"
        normalize["F.normalize()"]
        distance_calc["Distance Calculations"]
        mse_loss["F.mse_loss()"]
        cos_sim["F.cosine_similarity()"]
        vsp_calc["VSP Calculation"]
        variance["Variance Metrics"]
    end
    
    subgraph "Computed Metrics"
        mse["MSE"]
        cos["Cosine Similarity"]
        std["Standard Deviation"]
        vsp["VSP"]
        cos_var["Cosine Variance"]
        vsp_var["VSP Variance"]
    end
    
    ins --> normalize
    recons --> normalize
    translations --> normalize
    
    normalize --> distance_calc
    distance_calc --> mse_loss
    distance_calc --> cos_sim
    distance_calc --> vsp_calc
    distance_calc --> variance
    
    mse_loss --> mse
    cos_sim --> cos
    variance --> std
    vsp_calc --> vsp
    variance --> cos_var
    variance --> vsp_var
```

The `eval_batch` function [utils/eval_utils.py:96-125]() computes embedding-space metrics by:

1. **Normalization**: All embeddings are L2-normalized for fair comparison
2. **Distance Matrices**: Computes pairwise distances using `1 - (emb @ emb.T)`
3. **VSP Calculation**: Measures preservation of relative distances between original and translated embeddings
4. **Variance Tracking**: Computes variance in cosine similarities and VSP values to assess consistency

The VSP (Vector Space Preservation) metric [utils/eval_utils.py:109, 121]() measures how well the translator preserves the relative structure of the embedding space by comparing distance matrices.

Sources: [utils/eval_utils.py:96-125]()

## Text Generation Evaluation

When inverter models are available, the system evaluates translation quality through text generation and linguistic metrics.

```mermaid
flowchart TD
    subgraph "Text Evaluation Pipeline"
        embedding_input["Input Embeddings"]
        generate_gt["generate_text(inverter, ins)"]
        generate_rec["generate_text(inverter, recons)"]
        generate_trans["generate_text(inverter, translations)"]
    end
    
    subgraph "Text Quality Metrics"
        bleu_calc["calculate_scores('bleu')"]
        f1_calc["calculate_scores('f1')"]
        text_emb["text_to_embedding()"]
        t_cos["Text Cosine Similarity"]
    end
    
    subgraph "Evaluation Functions"
        sacrebleu["evaluate.load('sacrebleu')"]
        token_f1["_calculate_token_f1()"]
        nltk_tokenize["nltk.tokenize.word_tokenize()"]
    end
    
    embedding_input --> generate_gt
    embedding_input --> generate_rec
    embedding_input --> generate_trans
    
    generate_gt --> bleu_calc
    generate_rec --> bleu_calc
    generate_trans --> bleu_calc
    
    generate_gt --> f1_calc
    generate_rec --> f1_calc
    generate_trans --> f1_calc
    
    bleu_calc --> sacrebleu
    f1_calc --> token_f1
    token_f1 --> nltk_tokenize
    
    generate_gt --> text_emb
    generate_rec --> text_emb
    text_emb --> t_cos
```

The text evaluation process [utils/eval_utils.py:128-158]() works by:

1. **Ground Truth Generation**: Using inverters to generate text from original embeddings
2. **Translation Generation**: Generating text from translated embeddings 
3. **BLEU Scoring**: Computing BLEU scores using the SacreBLEU implementation
4. **F1 Scoring**: Token-level F1 using NLTK word tokenization
5. **Text Cosine Similarity**: Re-encoding generated text and computing cosine similarity

The `generate_text` function [utils/eval_utils.py:44-63]() uses beam search with configurable parameters for consistent text generation.

Sources: [utils/eval_utils.py:44-63](), [utils/eval_utils.py:66-93](), [utils/eval_utils.py:128-158]()

## Accuracy and Ranking Metrics

The system computes retrieval-style metrics for assessing translation accuracy through nearest neighbor search.

```mermaid
flowchart LR
    subgraph "Heatmap Evaluation"
        translator["translator.translate_embeddings()"]
        normalize["F.normalize()"]
        similarity["ins_norm @ trans_norm.T"]
        create_heatmap_func["create_heatmap()"]
    end
    
    subgraph "Accuracy Metrics"
        top1_acc["Top-1 Accuracy"]
        topk_acc["Top-k Accuracy"]
        avg_rank["Average Rank"]
        rank_var["Rank Variance"]
    end
    
    subgraph "Accuracy Functions"
        argmax["sims.argmax(axis=1)"]
        top_k_accuracy["top_k_accuracy()"]
        get_avg_rank["get_avg_rank()"]
        argsort["np.argsort(-sims)"]
    end
    
    translator --> normalize
    normalize --> similarity
    similarity --> create_heatmap_func
    
    similarity --> argmax
    similarity --> top_k_accuracy
    similarity --> get_avg_rank
    
    argmax --> top1_acc
    top_k_accuracy --> topk_acc
    get_avg_rank --> avg_rank
    get_avg_rank --> rank_var
    argsort --> get_avg_rank
```

The `create_heatmap` function [utils/eval_utils.py:213-254]() evaluates translation accuracy by:

1. **Cosine Similarity Matrix**: Computing similarities between original and translated embeddings
2. **Top-1 Accuracy**: Checking if the highest similarity corresponds to the correct pairing
3. **Top-k Accuracy**: Allowing for k possible correct matches using `top_k_accuracy` [utils/eval_utils.py:201-204]()
4. **Average Rank**: Computing the mean rank of correct matches using `get_avg_rank` [utils/eval_utils.py:207-210]()

Sources: [utils/eval_utils.py:201-204](), [utils/eval_utils.py:207-210](), [utils/eval_utils.py:213-254]()

## Classification Evaluation

For supervised learning tasks, the system evaluates performance on classification benchmarks using labeled data.

```mermaid
flowchart TD
    subgraph "Classification Pipeline"
        ins_labels["Input Embeddings + Labels"]
        normalize_labels["F.normalize(labels)"]
        similarity_matrix["embeddings @ labels.T"]
        sort_indices["torch.argsort(sims, descending=True)"]
    end
    
    subgraph "Classification Metrics"
        topk_acc["Top-k Accuracy"]
        avg_rank["Average Rank"]
        precision_k["Precision@k"]
        recall_k["Recall@k"]
    end
    
    subgraph "Classification Functions"
        compute_topk_accuracy_and_avg_rank_func["compute_topk_accuracy_and_avg_rank()"]
        top_k_p_r_func["top_k_p_r()"]
        precision_score["precision_score()"]
        recall_score["recall_score()"]
    end
    
    ins_labels --> normalize_labels
    normalize_labels --> similarity_matrix
    similarity_matrix --> sort_indices
    
    sort_indices --> compute_topk_accuracy_and_avg_rank_func
    sort_indices --> top_k_p_r_func
    
    compute_topk_accuracy_and_avg_rank_func --> topk_acc
    compute_topk_accuracy_and_avg_rank_func --> avg_rank
    
    top_k_p_r_func --> precision_score
    top_k_p_r_func --> recall_score
    precision_score --> precision_k
    recall_score --> recall_k
```

The `classification_batch` function [utils/eval_utils.py:300-333]() evaluates classifier performance by:

1. **Label Similarity**: Computing cosine similarities between embeddings and class label embeddings
2. **Multi-label Metrics**: Using `compute_topk_accuracy_and_avg_rank` [utils/eval_utils.py:257-282]() for multi-label classification
3. **Precision/Recall**: Computing precision and recall at k using `top_k_p_r` [utils/eval_utils.py:285-297]()

The function handles both original embeddings and translations, allowing comparison of classification performance before and after translation.

Sources: [utils/eval_utils.py:257-282](), [utils/eval_utils.py:285-297](), [utils/eval_utils.py:300-333]()

## Visualization Components

The evaluation system generates comprehensive visualizations to aid in understanding translation quality.

| Visualization Type | Function | Purpose |
|-------------------|----------|---------|
| Cosine Similarity Heatmap | `create_heatmap()` | Visualize translation accuracy matrix |
| Softmax Heatmap | `create_heatmap()` | Show confidence distributions |
| TSNE Plots | External tools | Dimensionality reduction visualization |

The heatmap generation [utils/eval_utils.py:234-252]() creates two types of visualizations:
- **Raw Similarity Heatmap**: Using `sns.heatmap()` with `coolwarm` colormap
- **Softmax Heatmap**: Applying `F.softmax()` with temperature scaling and `Purples` colormap

Sources: [utils/eval_utils.py:234-252]()

## Utility Functions

The evaluation system includes several utility functions for data processing and result aggregation.

```mermaid
flowchart LR
    subgraph "Data Processing Utilities"
        merge_dicts_func["merge_dicts()"]
        mean_dicts_func["mean_dicts()"]
        text_to_embedding_func["text_to_embedding()"]
    end
    
    subgraph "Early Stopping"
        EarlyStopper["EarlyStopper"]
        early_stop_method["early_stop()"]
        patience["patience"]
        min_delta["min_delta"]
    end
    
    subgraph "Result Processing"
        recursive_merge["recursive_merge()"]
        list_aggregation["List -> Mean"]
        standard_error["Standard Error"]
    end
    
    merge_dicts_func --> recursive_merge
    mean_dicts_func --> list_aggregation
    mean_dicts_func --> standard_error
    
    EarlyStopper --> early_stop_method
    early_stop_method --> patience
    early_stop_method --> min_delta
```

Key utility functions:

- **`merge_dicts`** [utils/eval_utils.py:161-173](): Recursively merges evaluation results across batches
- **`mean_dicts`** [utils/eval_utils.py:176-197](): Converts accumulated lists to means and computes standard errors
- **`text_to_embedding`** [utils/eval_utils.py:17-41](): Converts text back to embeddings for text-based evaluation
- **`EarlyStopper`** [utils/eval_utils.py:380-402](): Implements early stopping with configurable patience and delta thresholds

The `EarlyStopper` class supports both increasing and decreasing metrics, making it suitable for different optimization objectives (e.g., maximizing accuracy vs. minimizing loss).

Sources: [utils/eval_utils.py:17-41](), [utils/eval_utils.py:161-173](), [utils/eval_utils.py:176-197](), [utils/eval_utils.py:380-402]()

---

