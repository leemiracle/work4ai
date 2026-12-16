<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 6 Choice Models · fetched 2026-11-24 -->

# Choice Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/choice_model_test.py](recsim/choice_model_test.py)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



Choice models in RecSim determine how simulated users select items from recommendation slates. They implement various probabilistic selection mechanisms including multinomial logit, proportional selection, and cascade models. Choice models are pluggable components that can be configured with different parameters to simulate diverse user behaviors.

For information about user models that integrate choice models, see [Custom Environment Development](#5.3). For details about agent development, see [Agents](#4).

## Overview

Choice models provide the probabilistic foundation for user item selection in RecSim simulations. They take user state and document features as inputs and produce selection probabilities, enabling realistic modeling of user choice behavior.

```mermaid
graph TB
    UserState["User State"] --> ChoiceModel["Choice Model"]
    DocFeatures["Document Features"] --> ChoiceModel
    ChoiceModel --> Scores["Item Scores"]
    ChoiceModel --> Selection["Item Selection"]
    
    subgraph "Choice Model Types"
        MultinomialLogit["MultinomialLogitChoiceModel"]
        MultinomialProp["MultinomialProportionalChoiceModel"]  
        ExpCascade["ExponentialCascadeChoiceModel"]
        PropCascade["ProportionalCascadeChoiceModel"]
    end
```

**Choice Model Architecture**

Sources: [recsim/choice_model_test.py:19-171](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:111-131]()

## Core Choice Model Interface

All choice models inherit from `AbstractChoiceModel` and implement two primary methods: `score_documents()` for computing selection probabilities and `choose_item()` for sampling selections.

```mermaid
graph LR
    AbstractChoiceModel["AbstractChoiceModel"]
    AbstractChoiceModel --> score_documents["score_documents(user_state, doc_obs)"]
    AbstractChoiceModel --> choose_item["choose_item()"]
    score_documents --> _scores["_scores attribute"]
    score_documents --> _score_no_click["_score_no_click attribute"]
    choose_item --> selected_index["selected item index or None"]
```

**Core Choice Model Methods**

The `score_documents()` method processes user state and document observations to compute selection scores, while `choose_item()` samples from these scores to return the selected item index.

Sources: [recsim/choice_model_test.py:51-61](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:603-610]()

## Multinomial Choice Models

### MultinomialLogitChoiceModel

The `MultinomialLogitChoiceModel` implements multinomial logit selection using softmax normalization. It computes logits as dot products between user features and document features, then applies softmax transformation.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `no_click_mass` | float | Probability mass for no-click option | 0.0 |

```python
# Example from test
mnl_model = MultinomialLogitChoiceModel(choice_features={})
mnl_model.score_documents(user_state, doc_features)
# Scores computed as softmax of dot products
```

The model subtracts the maximum logit value before computing softmax for numerical stability. With `no_click_mass > 0`, users can choose not to click any document.

Sources: [recsim/choice_model_test.py:51-74]()

### MultinomialProportionalChoiceModel

The `MultinomialProportionalChoiceModel` uses proportional selection based on document scores with optional normalization.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `min_normalizer` | float | Minimum score normalization value | - |
| `no_click_mass` | float | Probability mass for no-click option | 0.0 |

```python
# Example configuration
choice_features = dict(min_normalizer=0.5, no_click_mass=0.5)
mnp_model = MultinomialProportionalChoiceModel(choice_features)
```

Scores are computed as dot products minus the `min_normalizer` value, ensuring non-negative probabilities.

Sources: [recsim/choice_model_test.py:76-98]()

## Cascade Choice Models

Cascade models simulate sequential examination behavior where users examine items in order and may stop before reaching the end of the slate.

### ExponentialCascadeChoiceModel

The `ExponentialCascadeChoiceModel` implements exponential cascade selection with configurable attention probability and score scaling.

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `attention_prob` | float | Probability of examining each position | [0, 1] |
| `score_scaling` | float | Scaling factor for document scores | ≥ 0 |

```mermaid
graph TB
    Start["Start Examination"] --> Examine["Examine Current Item"]
    Examine --> Score["Compute Item Score"]
    Score --> Click{"Click Item?"}
    Click -->|"Yes"| Select["Select Item"]
    Click -->|"No"| Continue{"Continue?"}
    Continue -->|"attention_prob"| NextItem["Next Item"]
    Continue -->|"1-attention_prob"| NoClick["No Click"]
    NextItem --> Examine
```

**Exponential Cascade Flow**

Sources: [recsim/choice_model_test.py:117-127]()

### ProportionalCascadeChoiceModel

The `ProportionalCascadeChoiceModel` combines cascade examination with proportional selection probabilities.

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `attention_prob` | float | Probability of examining each position | [0, 1] |
| `min_normalizer` | float | Minimum score normalization | - |
| `score_scaling` | float | Scaling factor for document scores | ≥ 0 |

The model examines items sequentially, computing proportional click probabilities based on normalized document scores.

Sources: [recsim/choice_model_test.py:147-166]()

## Integration with User Models

Choice models integrate into user models through the `simulate_response()` method, where they determine which documents users select from recommendation slates.

```mermaid
graph LR
    UserModel["User Model"] --> simulate_response["simulate_response()"]
    simulate_response --> score_documents["choice_model.score_documents()"]
    score_documents --> choose_item["choice_model.choose_item()"]
    choose_item --> Response["User Response"]
    
    subgraph "Choice Model Integration"
        ChoiceModel["self.choice_model"]
        Scores["self.choice_model.scores"]
        Selected["selected_index"]
    end
```

**Choice Model Integration in User Models**

```python
# Example from tutorial
def simulate_response(self, slate_documents):
    responses = [self._response_model_ctor() for _ in slate_documents]
    self.choice_model.score_documents(
        self._user_state, [doc.create_observation() for doc in slate_documents])
    selected_index = self.choice_model.choose_item()
    # Generate response for selected document
    return responses
```

The choice model's `scores` attribute contains the computed selection probabilities, while `choose_item()` returns the index of the selected document or `None` for no selection.

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:599-610](), [recsim/choice_model_test.py:51-61]()

## Configuration Parameters

Choice models are configured through `choice_features` dictionaries passed to their constructors. These parameters control selection behavior and can be tuned to simulate different user types.

```mermaid
graph TB
    ChoiceFeatures["choice_features dict"] --> MultinomialLogit["MultinomialLogitChoiceModel"]
    ChoiceFeatures --> MultinomialProp["MultinomialProportionalChoiceModel"]
    ChoiceFeatures --> ExpCascade["ExponentialCascadeChoiceModel"]
    ChoiceFeatures --> PropCascade["ProportionalCascadeChoiceModel"]
    
    MultinomialLogit --> NoClickMass1["no_click_mass"]
    MultinomialProp --> NoClickMass2["no_click_mass"]
    MultinomialProp --> MinNorm1["min_normalizer"]
    ExpCascade --> AttentionProb1["attention_prob"]
    ExpCascade --> ScoreScaling1["score_scaling"]
    PropCascade --> AttentionProb2["attention_prob"]
    PropCascade --> MinNorm2["min_normalizer"]
    PropCascade --> ScoreScaling2["score_scaling"]
```

**Choice Model Configuration Parameters**

### Common Patterns

- **No-click behavior**: Use `no_click_mass > 0` to allow users to not select any document
- **Score normalization**: Use `min_normalizer` to ensure non-negative selection probabilities  
- **Attention modeling**: Use `attention_prob < 1` in cascade models to simulate limited user attention
- **Score sensitivity**: Use `score_scaling` to control how strongly scores influence selection

Sources: [recsim/choice_model_test.py:62-166](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:576-577]()

---

