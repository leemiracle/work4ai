<!-- source: DeepWiki mcp.deepwiki.com · repo eracle/OpenOutreach · page 5 Machine Learning System · fetched 2026-11-17 -->

# Machine Learning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [linkedin/daemon.py](linkedin/daemon.py)
- [linkedin/ml/hub.py](linkedin/ml/hub.py)
- [linkedin/ml/qualifier.py](linkedin/ml/qualifier.py)
- [tests/ml/test_qualifier.py](tests/ml/test_qualifier.py)

</details>



The Machine Learning System implements intelligent lead qualification using Bayesian active learning. It progressively learns which profiles match the user's ideal customer profile (ICP) by combining Gaussian Process Regression, profile embeddings, and LLM classification. This system minimizes LLM API costs while maintaining classification quality through a dual-gate auto-decision mechanism and balance-driven candidate selection strategy.

For information about how the ML system integrates with the broader daemon workflow, see [Daemon and Lane System](#3.2). For details on LLM-powered message generation, see [AI-Powered Content Generation](#6.2).

---

## Overview

The ML system operates in four phases:

1.  **Profile Embedding** — Converts LinkedIn profile text into 384-dimensional vectors via FastEmbed.
2.  **Active Learning** — Selects the most informative profiles to label using BALD scores or predicted probabilities.
3.  **Classification** — Auto-decides on confident profiles or queries LLM for uncertain cases.
4.  **Model Training** — Lazily refits the Gaussian Process Regressor after each new label.

**Sources:** [linkedin/ml/qualifier.py:1-11]()

---

## Architecture Diagram: ML Pipeline Components

```mermaid
graph TB
    subgraph "Data Sources"
        Lead[("Lead.description<br/>(SQLite)")]
        Campaign[("Campaign<br/>product_docs,<br/>campaign_objective")]
    end
    
    subgraph "Feature Engineering"
        ProfileText["build_profile_text()<br/>profile_text.py"]
        FastEmbed["FastEmbed model<br/>BAAI/bge-small-en-v1.5"]
        EmbedStore[("profile_embeddings<br/>(DuckDB)")]
    end
    
    subgraph "Active Learning Core"
        QualifyLane["QualifyLane<br/>lanes/qualify.py"]
        BayesianQualifier["BayesianQualifier<br/>ml/qualifier.py"]
        Balance{"Class Balance<br/>Check"}
        Exploit["predicted_probs()<br/>exploit strategy"]
        Explore["bald_scores()<br/>explore strategy"]
    end
    
    subgraph "Decision Making"
        Predict["predict()<br/>returns (prob, entropy, std)"]
        DualGate{"entropy < 0.3<br/>AND<br/>std < 0.05?"}
        AutoDecide["Auto-decision:<br/>prob >= 0.9 → accept<br/>prob < 0.9 → reject"]
        LLMQuery["qualify_with_llm()<br/>LLM classification"]
    end
    
    subgraph "Model Training"
        Update["update(embedding, label)<br/>append to training data"]
        LazyRefit["_ensure_fitted()<br/>PCA + GPR fit"]
        Pipeline["sklearn Pipeline<br/>PCA → Scaler → GPR"]
        Persist["joblib.dump()<br/>campaign_N_model.joblib"]
    end
    
    Lead --> ProfileText
    ProfileText --> FastEmbed
    FastEmbed --> EmbedStore
    
    EmbedStore --> QualifyLane
    Campaign --> QualifyLane
    QualifyLane --> Balance
    
    Balance -->|"n_neg > n_pos"| Exploit
    Balance -->|"n_neg <= n_pos"| Explore
    
    Exploit --> BayesianQualifier
    Explore --> BayesianQualifier
    
    BayesianQualifier --> Predict
    Predict --> DualGate
    
    DualGate -->|"Low uncertainty"| AutoDecide
    DualGate -->|"High uncertainty"| LLMQuery
    
    AutoDecide --> Update
    LLMQuery --> Update
    
    Update --> LazyRefit
    LazyRefit --> Pipeline
    Pipeline --> Persist
```

**Sources:** [linkedin/ml/qualifier.py:47-73](), [linkedin/ml/qualifier.py:160-205](), [linkedin/ml/qualifier.py:330-353]()

---

## Bayesian Qualification

The `BayesianQualifier` class implements a Gaussian Process Regressor (GPR) for probabilistic lead classification. It uses regression with predictions interpreted as probabilities via the survival function of the posterior distribution to incorporate uncertainty naturally.

For details, see [Bayesian Qualification](#5.1).

### Model Architecture

The qualification pipeline consists of three stages wrapped in a single `sklearn.pipeline.Pipeline`:

| Stage | Component | Purpose |
| :--- | :--- | :--- |
| 1. Dimensionality Reduction | `PCA(n_components=N)` | Reduces 384-dim embeddings to N dims. |
| 2. Normalization | `StandardScaler()` | Z-score normalization for numerical stability. |
| 3. Regression | `GaussianProcessRegressor` | Probabilistic classification with uncertainty quantification. |

The GPR uses an RBF kernel with `alpha=0.1` for observation noise and `n_restarts_optimizer=3` for robust hyperparameter optimization.

**Sources:** [linkedin/ml/qualifier.py:160-210]()

### Lazy Retraining Strategy

The model uses lazy retraining: `update(embedding, label)` appends new observations to in-memory training data and invalidates the fitted state [linkedin/ml/qualifier.py:207-219](). The pipeline is only refitted when predictions are requested via `predict()`, `compute_bald()`, or `predict_probs()` [linkedin/ml/qualifier.py:221-231]().

**Sources:** [linkedin/ml/qualifier.py:207-231]()

---

## Profile Embeddings

Profile embeddings are 384-dimensional vectors generated by the `FastEmbed` library using the `BAAI/bge-small-en-v1.5` model. These are stored in a DuckDB table alongside labels and metadata.

For details, see [Profile Embeddings](#5.2).

### Storage Operations

Embeddings are associated with a `lead_id` and `public_identifier`. The system provides utilities to load embeddings for ranking [linkedin/ml/qualifier.py:112-129]() and retrieve labeled data for model training.

**Sources:** [linkedin/ml/qualifier.py:112-129]()

---

## Active Learning Strategy

The qualification system uses a balance-driven candidate selection strategy to determine which profiles to qualify next.

For details, see [Active Learning Strategy](#5.3).

### Candidate Selection Modes

*   **Exploit Mode**: When negative labels outnumber positives (`n_neg > n_pos`), the system selects profiles with the highest predicted qualification probability [linkedin/ml/qualifier.py:195-205]().
*   **Explore Mode**: When labels are balanced or positives dominate, the system selects profiles with the highest BALD (Bayesian Active Learning by Disagreement) score [linkedin/ml/qualifier.py:242-266]().

### BALD Score Computation

BALD measures the information gain by quantifying the model's self-disagreement. It is computed via Monte Carlo sampling from the GP posterior `f ~ N(f_mean, f_std)` [linkedin/ml/qualifier.py:242-266]().

**Sources:** [linkedin/ml/qualifier.py:195-205](), [linkedin/ml/qualifier.py:242-266]()

### LLM Fallback

When the model is uncertain (high entropy or standard deviation) or lacks sufficient training data, it falls back to `qualify_with_llm()` [linkedin/ml/qualifier.py:47-73](). This function uses a structured `QualificationDecision` model to get a boolean result and a text reason from the LLM.

**Sources:** [linkedin/ml/qualifier.py:41-73]()

---

## Analytics Pipeline

The analytics layer uses dbt (data build tool) with DuckDB to transform CRM data into ML training sets and performance reports.

For details, see [Analytics Pipeline](#5.4).

### Mart Models

*   **`ml_connection_accepted`**: A mart model that produces a binary classification dataset for predicting connection acceptance based on profile features.
*   **Staging Models**: Models like `stg_leads` and `stg_deals` parse JSON data from the SQLite CRM into structured columns for analysis.

**Sources:** [linkedin/daemon.py:32-36]() (implied task flow)

---

## Campaign Kits and Freemium Support

OpenOutreach supports "Freemium" campaigns using pre-trained models and configurations downloaded from HuggingFace.

### Kit Loading

The `linkedin/ml/hub.py` module handles downloading and loading these kits:
*   `fetch_kit()`: Lazy-loads and caches the kit config and model [linkedin/ml/hub.py:93-115]().
*   `load_kit_model()`: Loads an `sklearn`-compatible estimator (usually a `joblib` file) from the kit [linkedin/ml/hub.py:71-91]().

### Kit Qualifier

The `KitQualifier` class uses these pre-trained models to rank profiles without requiring local training data [linkedin/ml/qualifier.py:387-418]().

**Sources:** [linkedin/ml/hub.py:71-115](), [linkedin/ml/qualifier.py:387-418]()

---

