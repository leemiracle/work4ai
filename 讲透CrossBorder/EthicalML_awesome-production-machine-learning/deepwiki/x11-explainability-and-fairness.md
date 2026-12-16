<!-- source: DeepWiki mcp.deepwiki.com · repo EthicalML/awesome-production-machine-learning · extra page Explainability and Fairness · fetched 2026-11-17 -->

# Explainability and Fairness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents tools and frameworks for interpreting machine learning model predictions (explainability) and assessing/mitigating discriminatory bias (fairness) in production ML systems. These tools enable data scientists and ML engineers to understand model behavior, debug unexpected predictions, comply with regulatory requirements for transparency, and ensure equitable treatment across demographic groups.

For tools focused on model performance monitoring and drift detection, see [Evaluation and Monitoring](#2.6.1). For tools addressing privacy preservation and adversarial robustness, see [Privacy and Safety](#2.6.3).

**Sources:** [README.md:360-375]()

---

## Tool Ecosystem Overview

The explainability and fairness toolchain encompasses four primary categories: model-agnostic explainers (SHAP, LIME, Alibi), framework-specific interpreters (captum for PyTorch, InterpretML), fairness assessment platforms (AI Fairness 360, Aequitas, Fairlearn), and feature importance analyzers (LOFO Importance). These tools integrate at different stages of the ML lifecycle, from training-time interpretability to post-deployment bias auditing.

```mermaid
graph TB
    subgraph "Explainability Tools"
        SHAP["SHAP<br/>(shap/shap)"]
        Alibi["Alibi<br/>(SeldonIO/alibi)"]
        Captum["captum<br/>(pytorch/captum)"]
        InterpretML["InterpretML<br/>(interpretml/interpret)"]
        SHAPash["SHAPash<br/>(MAIF/shapash)"]
        WhatIf["WhatIf Tool<br/>(pair-code/what-if-tool)"]
    end
    
    subgraph "Fairness Assessment Tools"
        AIF360["AI Fairness 360<br/>(Trusted-AI/AIF360)"]
        Fairlearn["Fairlearn<br/>(fairlearn/fairlearn)"]
        Aequitas["Aequitas<br/>(dssg/aequitas)"]
    end
    
    subgraph "Feature Analysis Tools"
        LOFO["LOFO Importance<br/>(aerdem4/lofo-importance)"]
        Lightly["Lightly<br/>(lightly-ai/lightly)"]
    end
    
    subgraph "Integrated Solutions"
        AIX360["AI Explainability 360<br/>(Trusted-AI/AIX360)"]
        Quantus["Quantus<br/>(Quantus)"]
        mljar["mljar-supervised<br/>(mljar/mljar-supervised)"]
    end
    
    SHAP --> AIX360
    Alibi --> AIX360
    InterpretML --> AIX360
    
    AIF360 --> Fairlearn
    Aequitas --> AIF360
    
    LOFO --> InterpretML
    
    style SHAP fill:#e8f5e9
    style AIF360 fill:#e3f2fd
    style Fairlearn fill:#e3f2fd
    style InterpretML fill:#e8f5e9
```

**Diagram 1: Explainability and Fairness Tool Ecosystem**

This diagram maps the relationships between major tools in the ecosystem. SHAP, Alibi, and InterpretML provide general-purpose model explanations. AI Fairness 360 and Fairlearn offer fairness metrics and bias mitigation algorithms. Integration points exist where tools build upon each other (e.g., AI Explainability 360 incorporates multiple explanation methods).

**Sources:** [README.md:360-375]()

---

## Integration Points in the ML Lifecycle

```mermaid
graph LR
    subgraph "Training Phase"
        TrainData["Training Data"]
        Model["Model Training"]
        InterpretMLTrain["InterpretML<br/>Interpretable Models"]
    end
    
    subgraph "Evaluation Phase"
        TestData["Test Data"]
        FairnessMetrics["Fairness Metrics<br/>AIF360, Fairlearn, Aequitas"]
        BiasDetection["Bias Detection"]
    end
    
    subgraph "Deployment Phase"
        Predictions["Model Predictions"]
        Explainers["Explainers<br/>SHAP, Alibi, captum"]
        FeatureImportance["Feature Importance<br/>LOFO, SHAP"]
        Visualization["Visualization<br/>SHAPash, WhatIf Tool"]
    end
    
    subgraph "Mitigation Phase"
        BiasCorrection["Bias Mitigation<br/>AIF360, Fairlearn"]
        DataRebalancing["Data Rebalancing<br/>Lightly"]
        ModelUpdate["Model Update"]
    end
    
    TrainData --> Model
    Model --> InterpretMLTrain
    InterpretMLTrain --> TestData
    Model --> TestData
    
    TestData --> FairnessMetrics
    FairnessMetrics --> BiasDetection
    BiasDetection --> BiasCorrection
    BiasCorrection --> DataRebalancing
    DataRebalancing --> ModelUpdate
    ModelUpdate --> TrainData
    
    Model --> Predictions
    Predictions --> Explainers
    Explainers --> FeatureImportance
    FeatureImportance --> Visualization
    Visualization --> BiasDetection
```

**Diagram 2: Tool Integration Across ML Lifecycle**

This workflow shows how explainability and fairness tools integrate at different lifecycle stages. During training, InterpretML enables building inherently interpretable models. In evaluation, AI Fairness 360, Fairlearn, and Aequitas compute bias metrics. At deployment, SHAP, Alibi, and captum explain individual predictions. When bias is detected, mitigation algorithms from AIF360 and Fairlearn adjust models or data, feeding back into the training cycle.

**Sources:** [README.md:360-375]()

---

## Model Explainability Tools

Model explainability tools provide post-hoc explanations for black-box model predictions. These frameworks implement various explanation methods including Shapley values, gradient-based attribution, counterfactual explanations, and influence functions.

### Core Explainability Frameworks

| Tool | Repository | Primary Methods | Framework Support |
|------|------------|----------------|-------------------|
| **SHAP** | `shap/shap` | Shapley values, TreeExplainer, DeepExplainer, KernelExplainer | Framework-agnostic, specialized for trees and deep learning |
| **Alibi** | `SeldonIO/alibi` | Anchors, Counterfactuals, Contrastive Explanations, Integrated Gradients | TensorFlow, PyTorch (via ONNX) |
| **captum** | `pytorch/captum` | Integrated Gradients, Saliency Maps, DeepLIFT, Layer-wise Relevance Propagation | PyTorch-native |
| **InterpretML** | `interpretml/interpret` | Explainable Boosting Machines (EBM), LIME, SHAP, Morris Sensitivity | scikit-learn compatible |
| **AI Explainability 360** | `Trusted-AI/AIX360` | ProtoDash, ProfWeight, Boolean Decision Rules, Contrastive Explanations | TensorFlow, scikit-learn |

**SHAP (SHapley Additive exPlanations)** implements game-theoretic Shapley values to assign feature importance for individual predictions. The library provides specialized explainers for different model types:
- `TreeExplainer` for gradient boosting machines (XGBoost, LightGBM, CatBoost)
- `DeepExplainer` for deep neural networks using DeepLIFT
- `KernelExplainer` as a model-agnostic method based on LIME
- `LinearExplainer` for linear models with feature correlation handling

**Alibi** focuses on black-box explanations for production systems. Key components include:
- Anchor explanations that provide rule-based explanations with coverage guarantees
- Counterfactual explanations that find minimal perturbations to change predictions
- Trust score estimation for out-of-distribution detection
- Integrated Gradients for gradient-based attribution

**captum** provides PyTorch-native interpretability with tight integration into the autograd system. Core modules include:
- `attr` module: Contains attribution algorithms (Integrated Gradients, Saliency, GradientSHAP)
- `influence` module: Implements influence functions for training data attribution
- `metrics` module: Quantitative evaluation of attribution quality (infidelity, sensitivity)
- `robust` module: Robustness metrics for explanations under perturbations

**InterpretML** offers both glassbox models (inherently interpretable) and blackbox explainers:
- Explainable Boosting Machines (EBM): Generalized additive models with pairwise interactions
- `interpret.blackbox` module: Wraps SHAP and LIME for post-hoc explanations
- `interpret.perf` module: Performance analysis and model comparison
- Interactive visualizations via the `interpret.show()` API

**Sources:** [README.md:360-375]()

---

## Fairness Assessment and Mitigation

Fairness tools provide metrics to quantify discriminatory bias across demographic groups and algorithms to mitigate these biases through preprocessing, in-processing, or post-processing interventions.

### Fairness Assessment Platforms

| Tool | Repository | Key Metrics | Mitigation Methods |
|------|------------|-------------|-------------------|
| **AI Fairness 360** | `Trusted-AI/AIF360` | 70+ fairness metrics including disparate impact, equalized odds, calibration | Reweighing, adversarial debiasing, calibrated equalized odds |
| **Fairlearn** | `fairlearn/fairlearn` | Demographic parity, equalized odds, individual fairness | Grid search, exponentiated gradient, threshold optimization |
| **Aequitas** | `dssg/aequitas` | False positive rate parity, false negative rate parity, predictive parity | Audit reporting, threshold selection |

**AI Fairness 360 (AIF360)** provides a comprehensive toolkit with three intervention stages:

Pre-processing algorithms (applied before training):
- `Reweighing`: Adjusts instance weights to balance outcomes across groups
- `DisparateImpactRemover`: Edits features to improve group fairness
- `LFR` (Learning Fair Representations): Maps data to a representation that obscures protected attributes

In-processing algorithms (integrated into training):
- `AdversarialDebiasing`: Uses adversarial learning to remove bias from representations
- `PrejudiceRemover`: Adds a discrimination-aware regularization term
- `MetaFairClassifier`: Optimizes for fairness and accuracy simultaneously

Post-processing algorithms (applied after training):
- `EqOddsPostprocessing`: Adjusts predictions to satisfy equalized odds
- `CalibratedEqOddsPostprocessing`: Optimizes calibration and equalized odds
- `RejectOptionClassification`: Adjusts predictions in uncertain regions

**Fairlearn** focuses on two paradigms:

Assessment via the `fairlearn.metrics` module:
- Group fairness metrics: `demographic_parity_difference`, `demographic_parity_ratio`
- Performance disparity metrics: `equalized_odds_difference`, `true_positive_rate_difference`
- MetricFrame API for computing disaggregated metrics across sensitive features

Mitigation via reduction algorithms:
- `ExponentiatedGradient`: Reduces classification to a sequence of cost-sensitive learning problems
- `GridSearch`: Enumerates classifier thresholds to optimize fairness-accuracy tradeoffs
- `ThresholdOptimizer`: Post-processes a classifier's scores with group-specific thresholds

**Aequitas** specializes in bias audits for decision-making systems:
- Preprocessing module: `aequitas.preprocessing.preprocess_input_df()` standardizes data formats
- Bias module: `aequitas.bias.Bias()` computes fairness metrics across multiple groups simultaneously
- Fairness module: `aequitas.fairness.Fairness()` determines which disparities are statistically significant
- Group module: `aequitas.group.Group()` creates stratified data for disaggregated analysis

**Sources:** [README.md:360-375]()

---

## Feature Importance and Attribution Analysis

Feature importance tools quantify the contribution of individual features or feature sets to model predictions, enabling practitioners to understand which inputs drive model behavior.

### Feature Analysis Tools

**LOFO Importance (Leave One Feature Out)** iteratively removes features to measure their impact on model performance:

```
Core API workflow:
1. Initialize: lofo_importance = LOFOImportance(dataset, features, model)
2. Compute: importance_df = lofo_importance.get_importance()
3. Visualize: plot_importance(importance_df)
```

Key parameters:
- `scoring`: Metric function (e.g., `roc_auc_score`, `mean_squared_error`)
- `cv`: Cross-validation strategy for robust estimation
- `fit_params`: Additional arguments passed to model.fit()

The algorithm computes feature importance as: `importance(f) = score(model_full) - score(model_without_f)`

**Lightly** provides tools for dataset rebalancing to improve fairness:
- Self-supervised learning module: `lightly.models` for representation learning
- Active learning module: `lightly.active_learning.scorers` for identifying influential samples
- Embedding analysis: `lightly.embedding` for visualizing data distribution across protected groups
- Coreset selection: `lightly.data` for selecting representative subsets that balance groups

**mljar-supervised** integrates explainability into the AutoML pipeline:
- Automatic explanation generation for all trained models
- Markdown reports with feature importance plots via `AutoML.explain()`
- SHAP summary plots for ensemble models
- Decision tree visualization for glassbox models
- Automatic documentation of model behavior and fairness considerations

**Sources:** [README.md:360-375]()

---

## Visualization and Interactive Exploration

Visualization tools transform raw explanation values into intuitive interfaces that enable non-technical stakeholders to understand model behavior and identify potential fairness issues.

### Visualization Frameworks

**SHAPash** extends SHAP with production-ready visualizations:

Core visualization types:
- `SmartExplainer.plot.contribution_plot()`: Individual prediction explanations with feature contributions
- `SmartExplainer.plot.features_importance()`: Global feature importance aggregated across predictions
- `SmartExplainer.plot.compare_plot()`: Side-by-side comparison of multiple instances
- `SmartExplainer.plot.local_neighbors_plot()`: Similar instances with different predictions

Key features:
- Automatic label decoding for categorical variables
- Inverse transformation for preprocessed features
- Interactive filtering by feature values or prediction ranges
- Export to HTML for web deployment

**WhatIf Tool** provides an interactive interface for Google's TensorBoard and Jupyter notebooks:

Capabilities:
- Counterfactual analysis: Find nearest counterfactuals that change predictions
- Partial dependence plots: Visualize feature impact on predictions
- Performance slicing: Compare metrics across data subgroups
- Datapoint editor: Manually modify features to test model behavior
- Fairness metrics: Compute fairness constraints across protected attributes

Integration points:
- TensorBoard via `tensorboard_plugin_wit`
- Jupyter notebooks via `witwidget`
- TensorFlow Serving via remote inference API

**Quantus** provides quantitative evaluation metrics for explanation quality:

Evaluation categories:
- `Faithfulness`: Measures alignment between explanations and model behavior
  - `Faithfulness Correlation`: Correlation between attribution and prediction change
  - `Monotonicity`: Validates that removing important features degrades performance
- `Robustness`: Tests explanation stability under perturbations
  - `Local Lipschitz Estimate`: Measures sensitivity to input changes
  - `Max Sensitivity`: Identifies worst-case instability
- `Localisation`: Assesses whether explanations identify relevant regions
  - `Pointing Game`: Validates that top attributions fall within ground-truth regions
  - `Relevance Rank Accuracy`: Measures ranking quality of attributions

**Sources:** [README.md:360-375]()

---

## Tool Comparison Matrix

| Capability | SHAP | Alibi | captum | InterpretML | AIF360 | Fairlearn | Aequitas |
|------------|------|-------|--------|-------------|--------|-----------|----------|
| Model-agnostic explanations | ✓ | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ |
| PyTorch-native | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| TensorFlow support | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ |
| Fairness metrics | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✓ |
| Bias mitigation | ✗ | ✗ | ✗ | ✗ | ✓ | ✓ | ✗ |
| Counterfactual explanations | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |
| Inherently interpretable models | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Production deployment focus | ✓ | ✓ | ✗ | ✗ | ✓ | ✓ | ✓ |

**Sources:** [README.md:360-375]()

---

## Common Integration Patterns

### Pattern 1: SHAP + Fairlearn Pipeline

Production systems frequently combine SHAP for prediction explanations with Fairlearn for fairness assessment:

```
Workflow:
1. Train model with scikit-learn or XGBoost
2. Compute SHAP values for test set: explainer = shap.Explainer(model); shap_values = explainer(X_test)
3. Assess fairness with Fairlearn: MetricFrame(metrics={...}, y_true=y_test, y_pred=y_pred, sensitive_features=A_test)
4. If bias detected, apply ThresholdOptimizer or ExponentiatedGradient
5. Re-compute SHAP values for debiased model
6. Deploy with both explanation and fairness monitoring
```

This pattern enables debugging unfair predictions by identifying features that correlate with protected attributes.

### Pattern 2: Captum + AIF360 for Deep Learning

For neural networks, captum provides gradient-based explanations while AIF360 offers fairness metrics:

```
Workflow:
1. Train PyTorch model
2. Compute attributions: ig = IntegratedGradients(model); attributions = ig.attribute(inputs)
3. Convert predictions to AIF360 format: dataset = BinaryLabelDataset(...)
4. Compute fairness metrics: metric = BinaryLabelDatasetMetric(dataset, ...)
5. Apply adversarial debiasing if needed: adv_model = AdversarialDebiasing(...)
6. Re-run captum to verify bias sources have been removed
```

### Pattern 3: InterpretML + Aequitas for Regulated Industries

Regulated domains (healthcare, finance) often require inherently interpretable models with comprehensive audit trails:

```
Workflow:
1. Train Explainable Boosting Machine: ebm = ExplainableBoostingClassifier()
2. Extract global explanations: ebm_global = ebm.explain_global()
3. Export predictions with explanations for audit: df = pd.DataFrame({'pred': preds, 'explanation': local_explanations})
4. Run Aequitas audit: aequitas_audit = Bias().get_disparity_predefined_groups(df, ...)
5. Generate compliance report combining interpretability and fairness analysis
```

**Sources:** [README.md:360-375]()

---

## Tool Selection Decision Tree

```mermaid
graph TD
    Start["Select Explainability/Fairness Tool"]
    
    ModelType{"Model Type?"}
    Start --> ModelType
    
    TreeBased["Tree-based<br/>(XGBoost, LightGBM)"]
    DL["Deep Learning<br/>(PyTorch, TensorFlow)"]
    Linear["Linear/GLM"]
    AnyModel["Any Model Type"]
    
    ModelType --> TreeBased
    ModelType --> DL
    ModelType --> Linear
    ModelType --> AnyModel
    
    TreeBased --> SHAP_Tree["Use SHAP<br/>TreeExplainer"]
    
    DLFramework{"Framework?"}
    DL --> DLFramework
    
    PyTorch["PyTorch"]
    TF["TensorFlow"]
    DLFramework --> PyTorch
    DLFramework --> TF
    
    PyTorch --> Captum_Choice["Use captum<br/>IntegratedGradients"]
    TF --> Alibi_Choice["Use Alibi<br/>or AIX360"]
    
    Linear --> InterpretML_Choice["Use InterpretML<br/>Linear Explainer"]
    
    AnyModel --> NeedFairness{"Need Fairness<br/>Assessment?"}
    
    Yes["Yes"]
    No["No"]
    NeedFairness --> Yes
    NeedFairness --> No
    
    Yes --> FairnessTools["Use AIF360<br/>or Fairlearn"]
    No --> SHAP_General["Use SHAP<br/>KernelExplainer"]
    
    FairnessTools --> NeedMitigation{"Need Bias<br/>Mitigation?"}
    
    YesMitigate["Yes"]
    NoMitigate["No"]
    NeedMitigation --> YesMitigate
    NeedMitigation --> NoMitigate
    
    YesMitigate --> AIF360_Full["Use AIF360<br/>with mitigation algorithms"]
    NoMitigate --> Aequitas_Audit["Use Aequitas<br/>for audit"]
```

**Diagram 3: Tool Selection Decision Tree**

This decision tree guides tool selection based on model type and requirements. Tree-based models benefit from SHAP's TreeExplainer. PyTorch models should use captum for native autograd integration. TensorFlow models work well with Alibi or AIX360. When fairness is required, AIF360 provides the most comprehensive mitigation algorithms, while Aequitas excels at audit reporting.

**Sources:** [README.md:360-375]()

---

## Performance and Scalability Considerations

| Tool | Computational Complexity | Memory Requirements | Batch Processing | Distributed Support |
|------|-------------------------|---------------------|------------------|---------------------|
| SHAP TreeExplainer | O(TLD²) where T=trees, L=leaves, D=depth | Low (linear in samples) | Yes | Via Dask integration |
| SHAP KernelExplainer | O(2^F * N) where F=features, N=samples | Medium | Yes | Manual parallelization |
| captum IntegratedGradients | O(S * F) where S=steps, F=forward passes | Medium (stores gradients) | Yes | Via DataParallel |
| Alibi Counterfactuals | O(I * F) where I=iterations, F=forward passes | High (optimization state) | Limited | No |
| AIF360 metrics | O(N * G) where N=samples, G=groups | Low | Yes | Via PySpark |
| Fairlearn mitigation | O(I * N * M) where I=iterations, N=samples, M=models | Medium | No | No |

**Optimization strategies:**

1. **SHAP acceleration**: Use `TreeExplainer` for tree models (1000x faster than `KernelExplainer`), approximate with `max_evals` parameter for large feature spaces
2. **captum batching**: Set `internal_batch_size` parameter to process attributions in batches without OOM errors
3. **Fairlearn caching**: Precompute predictions once, reuse across multiple fairness metrics via `MetricFrame`
4. **AIF360 sampling**: Use stratified sampling to reduce dataset size while preserving group distributions

**Sources:** [README.md:360-375]()

---

## Regulatory Compliance Mapping

Different regulatory frameworks impose specific explainability and fairness requirements. This table maps tools to compliance needs:

| Regulation | Jurisdiction | Requirements | Recommended Tools |
|------------|--------------|--------------|------------------|
| **GDPR Article 22** | EU | Right to explanation for automated decisions | SHAP, InterpretML (human-readable explanations) |
| **ECOA/Regulation B** | US | Adverse action notices with specific reasons | InterpretML EBM, Alibi Anchors (rule-based) |
| **Fair Housing Act** | US | Disparate impact testing | AIF360, Fairlearn (disparate impact metrics) |
| **SR 11-7** | US (Banking) | Model risk management with validation | Aequitas (audit trails), SHAP (validation) |
| **EU AI Act** | EU | High-risk systems require transparency and bias testing | AIF360 (comprehensive metrics), InterpretML (glassbox) |

**Sources:** [README.md:360-375]()

---

## Repository References

All tools documented on this page are catalogued with GitHub star counts and repository links in [README.md:360-375](). The explainability and fairness category sits within the broader "Production Operations" section [README.md:297-604](), alongside evaluation/monitoring tools [README.md:297-359]() and privacy/safety tools [README.md:590-604]().

For deployment considerations of models with explainability requirements, see [Deployment and Serving](#2.5). For feature engineering that impacts fairness, see [Feature Stores](#2.2.1).

**Sources:** [README.md:360-375](), [README.md:297-604]()

---

