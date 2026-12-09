<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/privacy · page 4 Privacy Testing · fetched 2026-11-28 -->

# Privacy Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow_privacy/privacy/estimators/BUILD](tensorflow_privacy/privacy/estimators/BUILD)
- [tensorflow_privacy/privacy/estimators/v1/BUILD](tensorflow_privacy/privacy/estimators/v1/BUILD)
- [tensorflow_privacy/privacy/keras_models/BUILD](tensorflow_privacy/privacy/keras_models/BUILD)
- [tensorflow_privacy/privacy/membership_inference_attack/README.md](tensorflow_privacy/privacy/membership_inference_attack/README.md)
- [tensorflow_privacy/privacy/privacy_tests/BUILD](tensorflow_privacy/privacy/privacy_tests/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD)
- [tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD](tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD)
- [tutorials/walkthrough/BUILD](tutorials/walkthrough/BUILD)

</details>



## Purpose and Scope

This page provides an overview of the privacy testing tools available in TensorFlow Privacy, designed to help assess the privacy risks associated with machine learning models. These tools enable developers to evaluate whether trained models may leak information about the data they were trained on. 

The primary focus is on the privacy testing framework architecture and available test types, with an emphasis on membership inference attacks. For detailed information about membership inference attacks specifically, see [Membership Inference Attacks](#4.1).

## Privacy Testing Framework Overview

The privacy testing framework in TensorFlow Privacy provides tools to evaluate privacy risks of machine learning models. It centers around membership inference attacks (MIAs), which test whether models inadvertently leak information about their training data.

```mermaid
graph TD
    A["Privacy Testing Framework"] --> B["Privacy Tests"]
    B --> C["Membership Inference Attack"]
    B --> D["Privacy Metrics Calculation"]
    B --> E["Privacy Report Generation"]
    
    C --> F["Attack Input Processing"]
    C --> G["Dataset Slicing"]
    C --> H["Attack Models"]
    C --> I["Results Analysis"]
    
    F --> J["Training/Test Data"]
    F --> K["Model Predictions"]
    
    G --> L["By Class"]
    G --> M["By Percentile"]
    G --> N["Custom Slicing"]
    
    H --> O["Threshold-Based"]
    H --> P["Machine Learning-Based"]
    
    I --> Q["ROC Curves"]
    I --> R["Attacker Advantage"]
    I --> S["Privacy Bounds"]
    
    E --> T["Visualization"]
    E --> U["TensorBoard Integration"]
```

The framework enables systematic evaluation of model privacy through:
1. Testing various attack types
2. Analyzing different data subsets
3. Generating comprehensive privacy reports
4. Integrating with both Keras and TensorFlow Estimator workflows

Sources:
[tensorflow_privacy/privacy/privacy_tests/BUILD:1-39]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:1-80]()

## Membership Inference Attack Implementation

Membership inference attacks determine if an adversary can identify whether a specific data point was used to train a model. The implementation in TensorFlow Privacy is structured around several key components:

```mermaid
classDiagram
    class AttackInputData {
        +logits_train
        +logits_test
        +labels_train
        +labels_test
        +loss_train
        +loss_test
    }
    
    class SlicingSpec {
        +entire_dataset
        +by_class
        +by_percentiles
        +by_classification_correctness
    }
    
    class AttackType {
        +THRESHOLD_ATTACK
        +LOGISTIC_REGRESSION
        +MULTI_LAYERED_PERCEPTRON
        +RANDOM_FOREST
    }
    
    class AttackResults {
        +single_attack_results
        +get_result_with_max_attacker_advantage()
        +get_result_with_max_auc()
    }
    
    class SingleAttackResult {
        +slice_spec
        +attack_type
        +roc_curve
        +attacker_advantage
        +auc
    }
    
    class MembershipInferenceAttack {
        +run_attacks()
        +calculate_privacy_risk_scores()
    }
    
    MembershipInferenceAttack --> AttackInputData: uses
    MembershipInferenceAttack --> SlicingSpec: uses
    MembershipInferenceAttack --> AttackType: uses
    MembershipInferenceAttack --> AttackResults: produces
    AttackResults *-- SingleAttackResult: contains
```

The key entry point for running MIAs is the `run_attacks()` function, which takes:
- Model prediction data for training and test sets
- Configuration for data slicing
- Attack types to run

The function returns detailed attack results which can be used to assess privacy vulnerabilities.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:15-47]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:67-80]()

## Data Structures and Attack Types

The MIA implementation uses several specialized data structures:

| Data Structure | Purpose |
|----------------|---------|
| `AttackInputData` | Holds model outputs (logits, probabilities, losses) for both training and test sets |
| `SlicingSpec` | Specifies how to slice the dataset for fine-grained analysis |
| `AttackType` | Defines the algorithm used to perform the attack |
| `AttackResults` | Contains comprehensive results from all attack configurations |
| `SingleAttackResult` | Holds metrics for a specific attack configuration |

Attack types include:
- **Threshold attacks**: Use simple decision rules based on confidence scores or loss values
- **ML-based attacks**: Train a model (logistic regression, MLP, random forest) to distinguish between training and test examples

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:15-40]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:67-80]()

## Dataset Slicing

Dataset slicing enables fine-grained privacy analysis across different subpopulations, revealing potentially vulnerable subgroups within the data:

```mermaid
graph LR
    A["Dataset"] --> B["SlicingSpec"]
    B --> C["Entire Dataset"]
    B --> D["By Class"]
    B --> E["By Percentile"]
    B --> F["By Classification Correctness"]
    
    D --> G["Class 0"]
    D --> H["Class 1"]
    D --> I["..."]
    
    E --> J["Top 10% Loss"]
    E --> K["Top 10% Margin"]
    E --> L["..."]
    
    F --> M["Correctly Classified"]
    F --> N["Incorrectly Classified"]
```

Dataset slicing reveals which subgroups may be more vulnerable to privacy attacks, providing a more nuanced view of model privacy rather than just a single overall metric.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:35-40]()

## Privacy Reports and Metrics

The privacy testing framework provides tools to generate comprehensive privacy reports from attack results:

| Metric | Description |
|--------|-------------|
| ROC Curve | Plots true positive rate vs. false positive rate for attack performance |
| AUC | Area under the ROC curve; measures attack discrimination capability |
| Attacker Advantage | Maximum difference between TPR and FPR; intuitive measure of attack success |
| Epsilon Lower Bound | Provides a differential privacy interpretation of the attack results |

```mermaid
flowchart TD
    A["AttackResults"] --> B["Privacy Report Generation"]
    B --> C["Visualizations"]
    B --> D["Metrics"]
    
    C --> E["ROC Curves"]
    C --> F["Attack Performance Plot"]
    
    D --> G["AUC Values"]
    D --> H["Attacker Advantage"]
    D --> I["Epsilon Lower Bounds"]
    
    J["TensorBoard"] <-- "Integration" --> B
```

Privacy reports help interpret attack results and compare models in terms of their privacy vulnerabilities.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:48-64]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:82-86]()

## Integration with TensorFlow and Keras

The framework provides convenient integration with both TensorFlow Estimators and Keras:

```mermaid
graph TD
    subgraph "Keras Integration"
        A1["Keras Model"] --> B1["KerasEvaluation"]
        B1 --> C1["Run MIA Against Keras Model"]
        C1 --> D1["Generate Privacy Report"]
        D1 --> E1["TensorBoard Integration"]
    end
    
    subgraph "TF Estimator Integration"
        A2["TF Estimator"] --> B2["TFEstimatorEvaluation"]
        B2 --> C2["Run MIA Against Estimator"]
        C2 --> D2["Generate Privacy Report"]
        D2 --> E2["TensorBoard Integration"]
    end
```

Example integration classes:
- `keras_evaluation`: Simplifies MIA testing for Keras models
- `tf_estimator_evaluation`: Enables MIA testing for TensorFlow Estimators

These integrations allow seamless privacy testing during model development with minimal additional code.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:87-148]()

## Advanced MIA Techniques

TensorFlow Privacy also includes advanced membership inference attack techniques:

| Feature | Description |
|---------|-------------|
| Advanced MIA | Implements more sophisticated attack strategies |
| Sequence-to-Sequence MIA | Specialized attacks for sequence models |

These advanced techniques can uncover privacy vulnerabilities that might not be detected by basic attacks.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:150-173]()
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/BUILD:126-130]()

## Example Workflow

A typical privacy testing workflow involves:

1. Train a model
2. Generate predictions on both training and test data
3. Run membership inference attacks
4. Analyze privacy reports
5. Adjust privacy-utility tradeoff as needed

```mermaid
sequenceDiagram
    participant Developer
    participant Model
    participant MIA as "MembershipInferenceAttack"
    participant Report as "PrivacyReport"
    
    Developer->>Model: Train model
    Developer->>Model: Generate predictions
    Developer->>MIA: Create AttackInputData
    Developer->>MIA: Configure SlicingSpec
    Developer->>MIA: Select AttackTypes
    Developer->>MIA: run_attacks()
    MIA->>Report: Generate privacy report
    Report->>Developer: Visualize results
    Developer->>Model: Adjust privacy mechanisms
```

Example code patterns demonstrate how to integrate privacy testing into model development workflows, making privacy assessment a regular part of the machine learning pipeline.

Sources:
[tensorflow_privacy/privacy/privacy_tests/membership_inference_attack/codelabs/BUILD:1-12]()

## Conclusion

The privacy testing framework in TensorFlow Privacy provides comprehensive tools for evaluating model privacy risks, with a primary focus on membership inference attacks. By integrating these tools into the development workflow, developers can assess and address privacy vulnerabilities before deploying models to production.

---

