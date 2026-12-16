<!-- source: DeepWiki mcp.deepwiki.com · repo joxeankoret/pigaios · page 7 Machine Learning Enhancement · fetched 2026-11-16 -->

# Machine Learning Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/README.md](datasets/README.md)
- [datasets/dataset.csv.bz2](datasets/dataset.csv.bz2)
- [ml/pigaios_ml.py](ml/pigaios_ml.py)
- [sourceimp_core.py](sourceimp_core.py)

</details>



This page documents the machine learning (ML) system used in Pigaios to enhance the accuracy of function matching between source code and binaries. The ML component is an optional enhancement layer that improves match quality by learning patterns from known good and bad matches.

For information about the core matching algorithm without ML, see [Core Matching Algorithm](#6.1). For details on training dataset creation, see [Dataset Creation Tool](#7.3).

## Purpose and Integration

The ML enhancement layer provides probability-based scoring to supplement heuristic-based matching. When available, ML models analyze feature vectors extracted from function pairs to predict match likelihood. This reduces false positives while increasing true positive rates.

**Key Characteristics:**
- **Optional**: System functions without ML, falling back to heuristics alone
- **Non-invasive**: Enhances existing scores rather than replacing them
- **Ensemble-based**: Uses multiple classifiers for robust predictions
- **Pre-trained**: Model loaded from `clf.pkl` file, no runtime training needed

The ML system is initialized conditionally in [sourceimp_core.py:44-54]():

```python
try:
  import numpy as np
  from ml.pigaios_ml import CPigaiosClassifier, CPigaiosMultiClassifier
  has_ml = True
except ImportError as ie:
  has_ml = False
```

**Sources:** [sourceimp_core.py:44-54](), [sourceimp_core.py:280-288]()

---

## ML Feature Extraction

### Feature Vector Generation

The system extracts 33 features from each function pair for ML analysis. The `get_compare_functions_data` method in [sourceimp_core.py:190-264]() generates these features by comparing attributes from both source and binary functions.

#### Feature Categories

| Category | Features | Description |
|----------|----------|-------------|
| **Numeric Counts** | `src_calls`, `bin_calls`, `src_conditions`, `bin_conditions`, etc. | Raw counts from both functions |
| **Numeric Differences** | `calls_diff`, `conditions_diff`, `loops_diff`, etc. | Absolute differences between counts |
| **JSON Field Statistics** | `constants_json_matched`, `constants_json_non_matched`, etc. | Set intersection/difference sizes |
| **Name Matching** | `guessed_name`, `name_in_guesses`, `name_maybe_in_guesses` | Boolean name similarity flags |
| **Heuristic Context** | `heuristic` | Which heuristic discovered this pair |

The complete feature order is defined in [sourceimp_core.py:77-86]():

```python
ML_FIELDS_ORDER = ['bin_calls', 'bin_conditions', 'bin_externals',
  'bin_globals', 'bin_loops', 'bin_recursive', 'bin_switchs',
  'callees_json_bin_total', 'callees_json_matched', 'callees_json_non_matched',
  'callees_json_src_total', 'calls_diff', 'conditions_diff',
  'constants_json_bin_total', 'constants_json_matched',
  'constants_json_non_matched', 'constants_json_src_total', 'externals_diff',
  'globals_diff', 'heuristic', 'loops_diff', 'recursive_diff', 'src_calls',
  'src_conditions', 'src_externals', 'src_globals', 'src_loops',
  'src_recursive', 'src_switchs', 'switchs_diff', 'switchs_json',
  'guessed_name', 'name_in_guesses', 'name_maybe_in_guesses']
```

### Feature Extraction Process

```mermaid
graph TB
    subgraph FeatureExtraction["Feature Extraction in compare_functions"]
        CF["compare_functions(src_id, bin_id, heuristic)"]
        GCFD["get_compare_functions_data()"]
        
        CF --> GCFD
        
        GCFD --> Q1["Query bin.functions<br/>for bin_id"]
        GCFD --> Q2["Query src.functions<br/>for src_id"]
        
        Q1 --> COMP["Compare COMPARE_FIELDS"]
        Q2 --> COMP
        
        COMP --> NUM["Numeric Fields<br/>src_X, bin_X, X_diff"]
        COMP --> JSON["JSON Fields<br/>X_matched, X_non_matched"]
        COMP --> NAME["Name Fields<br/>guessed_name, name_in_guesses"]
        
        NUM --> FV["Feature Vector<br/>33 elements"]
        JSON --> FV
        NAME --> FV
        FV --> HEUR["Add heuristic ID"]
        HEUR --> ORDER["Reorder by<br/>ML_FIELDS_ORDER"]
    end
    
    ORDER --> ML["ML Model<br/>predict_proba()"]
```

**Diagram: Feature vector generation from function pairs**

**Sources:** [sourceimp_core.py:190-264](), [sourceimp_core.py:77-86]()

---

## Multi-Classifier Architecture

### CPigaiosMultiClassifier Design

The `CPigaiosMultiClassifier` class implements an ensemble approach that combines predictions from four different scikit-learn classifiers. This design reduces overfitting and improves generalization compared to single-classifier approaches.

```mermaid
graph TB
    subgraph Ensemble["CPigaiosMultiClassifier Architecture"]
        direction TB
        
        INPUT["Feature Vector<br/>(33 features)"]
        
        DT["DecisionTreeClassifier<br/>criterion='gini'"]
        BNB["BernoulliNB<br/>binarize=0.0"]
        GBC["GradientBoostingClassifier<br/>n_estimators=100"]
        RFC["RandomForestClassifier<br/>n_estimators=10"]
        
        INPUT --> DT
        INPUT --> BNB
        INPUT --> GBC
        INPUT --> RFC
        
        DT --> P1["predict_proba()[0][1]"]
        BNB --> P2["predict_proba()[0][1]"]
        GBC --> P3["predict_proba()[0][1]"]
        RFC --> P4["predict_proba()[0][1]"]
        
        P1 --> AVG["Average of<br/>4 probabilities"]
        P2 --> AVG
        P3 --> AVG
        P4 --> AVG
        
        AVG --> PROB["Final Probability<br/>(0.0 to 1.0)"]
    end
```

**Diagram: Multi-classifier ensemble prediction flow**

### Classifier Components

The ensemble defined in [datasets/README.md:19-24]() consists of:

1. **Decision Tree Classifier**: Fast, interpretable, handles non-linear relationships
2. **Bernoulli Naive Bayes**: Probabilistic, effective for binary features
3. **Gradient Boosting Classifier**: Powerful ensemble method, reduces bias
4. **Random Forest Classifier**: Ensemble of decision trees, reduces variance

### Prediction Logic

The `predict_proba` method in [ml/pigaios_ml.py:155-159]() computes the average probability across all four classifiers:

```python
def predict_proba(self, input_val):
    ret = []
    for clf in self.clfs.values():
        ret.append(clf.predict_proba(input_val)[0][1])
    return sum(ret) / len(ret)
```

This averaging strategy provides robust predictions by mitigating individual classifier weaknesses.

**Sources:** [ml/pigaios_ml.py:111-159](), [datasets/README.md:19-24]()

---

## ML Integration in Matching Pipeline

### Runtime Model Loading

The ML model is loaded lazily on first use within the `compare_functions` method. This deferred loading strategy allows Pigaios to operate without ML dependencies if the model file is unavailable.

```mermaid
graph LR
    subgraph LoadingFlow["Lazy Model Loading"]
        CHECK{"has_ml == True?"}
        LOADED{"self.ml_model<br/>!= None?"}
        CREATE["self.ml_classifier =<br/>CPigaiosClassifier()"]
        LOAD["self.ml_model =<br/>ml_classifier.load_model()"]
        EXTRACT["Extract features via<br/>get_compare_functions_data()"]
        PREDICT["ml = ml_model.predict_proba()"]
        
        CHECK -->|Yes| EXTRACT
        CHECK -->|No| SKIP["ml = 0.0<br/>Skip ML"]
        EXTRACT --> LOADED
        LOADED -->|No| CREATE
        LOADED -->|Yes| PREDICT
        CREATE --> LOAD
        LOAD --> PREDICT
    end
```

**Diagram: Lazy ML model initialization in compare_functions**

The model loading implementation in [sourceimp_core.py:280-288]():

```python
ml = 0.0
if has_ml:
    line = self.get_compare_functions_data(src_id, bin_id, 0)
    if line is not None:
        if self.ml_model is None:
            self.ml_classifier = CPigaiosClassifier()
            self.ml_model = self.ml_classifier.load_model()
        line = list(map(float, line))
        ml = self.ml_model.predict_proba(np.array(line).reshape(1, -1))
```

### Score Adjustment Strategy

ML probabilities enhance heuristic scores through a conditional adjustment mechanism in [sourceimp_core.py:471-478]():

```python
if ml > score and score < self.min_display_level:
    score += ml / ML_HEURISTICS[heuristic]
elif ml > score:
    score += 0.3
```

This adjustment follows two rules:
1. **Low-confidence matches**: Add `ml / ML_HEURISTICS[heuristic]` when score is below display threshold
2. **Medium-confidence matches**: Add fixed `0.3` boost when ML probability exceeds heuristic score

### Heuristic-Specific ML Weights

Different heuristics receive different ML weight adjustments defined in [sourceimp_core.py:108-116]():

| Heuristic | Base Weight | ML Weight | Ratio |
|-----------|-------------|-----------|-------|
| `ATTRIBUTES_MATCHING` | 1.0 | 1.0 | 1.0x |
| `SAME_RARE_CONSTANT` | 1.0 | 2.0 | 2.0x |
| `SAME_SOURCE_FILE` | 1.0 | 2.0 | 2.0x |
| `SAME_GUESSED_FUNCTION` | 1.0 | 2.0 | 2.0x |
| `NEARBY_FUNCTION` | 0.8 | 4.0 | 5.0x |
| `CALLGRAPH_MATCH` | 0.7 | 9.0 | 12.9x |
| `SPECIFIC_CALLEE_SEARCH` | 0.7 | 5.0 | 7.1x |

The higher ML weights for callgraph-based heuristics reflect that ML is particularly effective at validating structural matches.

**Sources:** [sourceimp_core.py:280-288](), [sourceimp_core.py:471-478](), [sourceimp_core.py:108-116]()

---

## Model Training Process

### Training Workflow

```mermaid
graph TB
    subgraph Training["Model Training Pipeline"]
        direction TB
        
        SRC["Source Code +<br/>Binary Exports"]
        MATCHES["Known Good/Bad Matches<br/>(from manual verification)"]
        
        SRC --> DATASET_PY["pigaios_create_dataset.py"]
        MATCHES --> DATASET_PY
        
        DATASET_PY --> CSV["dataset.csv<br/>~1M samples"]
        
        CSV --> LOAD["CPigaiosClassifier.load_data()"]
        
        LOAD --> X["X: Feature matrix<br/>(n_samples, 33)"]
        LOAD --> y["y: Labels<br/>(n_samples, 1)"]
        
        X --> FIT["CPigaiosMultiClassifier.fit(X, y)"]
        y --> FIT
        
        FIT --> T1["Thread: DecisionTreeClassifier.fit()"]
        FIT --> T2["Thread: BernoulliNB.fit()"]
        FIT --> T3["Thread: GradientBoostingClassifier.fit()"]
        FIT --> T4["Thread: RandomForestClassifier.fit()"]
        
        T1 --> SAVE["joblib.dump(clf, 'clf.pkl')"]
        T2 --> SAVE
        T3 --> SAVE
        T4 --> SAVE
    end
```

**Diagram: Complete training pipeline from source/binary pairs to saved model**

### Dataset Structure

The training dataset is a CSV file with the following structure as described in [datasets/README.md:1-15]():

- **Header row**: Field names corresponding to `ML_FIELDS_ORDER`
- **Column 1-2**: Source and binary function IDs
- **Column 3**: Label (1 = match, 0 = non-match)
- **Columns 4-36**: The 33 feature values

Sample generation query from [datasets/README.md:7-14]():

```sql
SELECT * FROM matches WHERE accurate = 1;  -- All positive matches
SELECT * FROM matches WHERE accurate = 0 
  ORDER BY random() LIMIT 1000000;  -- Random negative samples
```

### Training Execution

The multi-classifier uses parallel training via threading in [ml/pigaios_ml.py:125-134]():

```python
def fit(self, X, y):
    threads = []
    for clf in self.clfs.values():
        print("Fitting", clf)
        t = threading.Thread(target=clf.fit, args=(X, y))
        t.start()
        threads.append(t)
    for t in threads:
        t.join()
```

This parallelization significantly reduces training time for the ensemble.

**Sources:** [ml/pigaios_ml.py:125-134](), [datasets/README.md:1-15](), [datasets/README.md:39-72]()

---

## Performance Metrics

### Observed Results

The refined multi-classifier achieves the following performance on the test dataset according to [datasets/README.md:39-72]():

| Metric | Value |
|--------|-------|
| **True Positives** | 13,813 / 19,075 (72.4%) |
| **False Negatives** | 5,262 / 19,075 (27.6%) |
| **False Positives** | 832 / 1,000,000 (0.083%) |
| **Overall Accuracy** | 99.4% |

**Key Observations:**
- Very low false positive rate (0.083%) critical for avoiding incorrect symbol naming
- High overall accuracy (99.4%) enables confident automatic matching
- False negative rate acceptable because heuristics provide fallback detection

### Model Persistence

Trained models are serialized using `joblib` to `clf.pkl` in [ml/pigaios_ml.py:222-223]():

```python
dirname = os.path.dirname(os.path.realpath(__file__))
filename = os.path.join(dirname, "clf.pkl")
return joblib.load(filename)
```

The model file is stored in the `ml/` directory and loaded relative to the `pigaios_ml.py` module location.

**Sources:** [datasets/README.md:39-72](), [ml/pigaios_ml.py:220-223](), [ml/pigaios_ml.py:237-238]()

---

## CPigaiosClassifier Base Implementation

### Single Classifier Interface

The `CPigaiosClassifier` class in [ml/pigaios_ml.py:162-245]() provides the base interface for training and testing single classifiers. While production systems use the multi-classifier, this class supports:

1. **Experimentation**: Testing different classifier types via command-line flags
2. **Model Loading**: Shared `load_model()` method used by multi-classifier
3. **Evaluation**: `predict()` method computes accuracy metrics

### Command-Line Training Interface

The script supports multiple classifier types via command-line arguments:

```bash
# Train multi-classifier (production)
python ml/pigaios_ml.py --multi-classifier --train

# Test trained model
python ml/pigaios_ml.py --multi-classifier --verify

# Experiment with single classifiers
python ml/pigaios_ml.py --dt-classifier --train
python ml/pigaios_ml.py --random-forest --train
python ml/pigaios_ml.py --gaussian-naive-bayes --train
```

The full list of supported classifiers is in [ml/pigaios_ml.py:285-385]().

### Data Loading

The `load_data` method in [ml/pigaios_ml.py:170-184]() reads the CSV dataset:

```python
def load_data(self, dataset="dataset.csv"):
    x_values = []
    y_values = []
    with open(dataset, "r") as f:
        reader = csv.reader(f)
        next(reader, None)  # Skip header
        for row in reader:
            is_match = row[2]
            x_values.append(list(map(float, row[3:])))
            y_values.append([float(is_match)])
    return np.array(x_values), np.array(y_values)
```

This method caches loaded data in `self.X` and `self.y` for efficiency.

**Sources:** [ml/pigaios_ml.py:162-245](), [ml/pigaios_ml.py:170-184](), [ml/pigaios_ml.py:285-385]()

---

## Integration Example

### Complete Flow in compare_functions

The following diagram shows how ML integrates into the complete function comparison workflow:

```mermaid
graph TB
    subgraph CompareFlow["compare_functions Complete Flow"]
        START["compare_functions(src_id, bin_id, heuristic)"]
        
        CACHE{"Result in<br/>compare_ratios?"}
        CACHED["Return cached<br/>(score, reasons, ml, qr)"]
        
        ML_BRANCH{"has_ml?"}
        ML_EXTRACT["get_compare_functions_data()"]
        ML_LAZY{"ml_model<br/>loaded?"}
        ML_LOAD["Load clf.pkl"]
        ML_PREDICT["ml_model.predict_proba()"]
        ML_SKIP["ml = 0.0"]
        
        HEUR["Heuristic Comparison<br/>Loop through COMPARE_FIELDS"]
        HEUR_SCORE["Calculate base score"]
        
        ADJUST{"ml > score?"}
        ADJUST_LOW["score += ml / ML_HEURISTICS"]
        ADJUST_MED["score += 0.3"]
        NO_ADJUST["Keep score"]
        
        DECOMP["Decompile binary function<br/>qr = quick_ratio()"]
        
        FINAL["score = min(score + qr, 1.0)"]
        CACHE_STORE["Cache result"]
        RETURN["Return (score, reasons, ml, qr)"]
        
        START --> CACHE
        CACHE -->|Yes| CACHED
        CACHE -->|No| ML_BRANCH
        
        ML_BRANCH -->|Yes| ML_EXTRACT
        ML_BRANCH -->|No| ML_SKIP
        
        ML_EXTRACT --> ML_LAZY
        ML_LAZY -->|No| ML_LOAD
        ML_LAZY -->|Yes| ML_PREDICT
        ML_LOAD --> ML_PREDICT
        
        ML_PREDICT --> HEUR
        ML_SKIP --> HEUR
        
        HEUR --> HEUR_SCORE
        HEUR_SCORE --> ADJUST
        
        ADJUST -->|score < min_display| ADJUST_LOW
        ADJUST -->|score >= min_display| ADJUST_MED
        ADJUST -->|ml <= score| NO_ADJUST
        
        ADJUST_LOW --> DECOMP
        ADJUST_MED --> DECOMP
        NO_ADJUST --> DECOMP
        
        DECOMP --> FINAL
        FINAL --> CACHE_STORE
        CACHE_STORE --> RETURN
    end
```

**Diagram: Complete compare_functions workflow showing ML integration points**

This demonstrates that ML acts as an enhancement layer, providing additional signal to improve the final matching decision without replacing the core heuristic logic.

**Sources:** [sourceimp_core.py:266-484]()

---

