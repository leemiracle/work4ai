<!-- source: DeepWiki mcp.deepwiki.com · repo decoderesearch/saelens · page 6 Neuronpedia Integration · fetched 2026-11-28 -->

# Neuronpedia Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sae_lens/analysis/neuronpedia_integration.py](sae_lens/analysis/neuronpedia_integration.py)
- [scripts/run.ipynb](scripts/run.ipynb)
- [tests/_comparison/sae_lens_old/analysis/neuronpedia_integration.py](tests/_comparison/sae_lens_old/analysis/neuronpedia_integration.py)
- [tests/analysis/test_neuronpedia_integration.py](tests/analysis/test_neuronpedia_integration.py)

</details>



This document describes SAE Lens's integration with Neuronpedia, a web-based platform for visualizing and analyzing SAE features. The integration provides functionality for opening feature dashboards, creating feature lists, and fetching feature data programmatically.

For information about SAE feature interpretation methods, see [Feature Interpretation](#5.3). For details on generating visualizations during training, see [Generating Neuronpedia Outputs](#6.2).

---

## Overview

Neuronpedia is an external platform that hosts interactive dashboards for SAE features, displaying activation patterns, maximum activating examples, and interpretability information. SAE Lens integrates with Neuronpedia through browser-based viewing, a REST API for list management, and structured data classes for feature representation.

The integration requires SAE models to have a `neuronpedia_id` in their metadata, which is typically set automatically when loading pretrained SAEs via `SAE.from_pretrained()`.

```mermaid
graph TB
    subgraph "SAE Lens"
        SAE["SAE Model<br/>(with metadata.neuronpedia_id)"]
        IntegrationFuncs["neuronpedia_integration.py<br/>Functions"]
        DataClasses["NeuronpediaFeature<br/>NeuronpediaActivation"]
    end
    
    subgraph "Neuronpedia Platform"
        Dashboard["Feature Dashboard<br/>neuronpedia.org/{id}/{index}"]
        QuickList["Quick List Viewer<br/>neuronpedia.org/quick-list/"]
        API["REST API<br/>/api/feature/<br/>/api/list/new-with-features"]
    end
    
    subgraph "User Actions"
        Browser["webbrowser.open()"]
        APIKey["API Key<br/>(for list creation)"]
    end
    
    SAE --> IntegrationFuncs
    IntegrationFuncs --> Browser
    IntegrationFuncs --> API
    API --> DataClasses
    Browser --> Dashboard
    Browser --> QuickList
    APIKey --> API
    
    style SAE fill:#f9f9f9
    style IntegrationFuncs fill:#f9f9f9
    style API fill:#f9f9f9
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:1-164]()

---

## Core Functions

### Opening Feature Dashboards

The `open_neuronpedia_feature_dashboard()` function opens a specific feature's dashboard in the default web browser.

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `open_neuronpedia_feature_dashboard` | `sae: SAE`, `index: int` | `None` | Opens browser to feature dashboard |

**Behavior:**
- Requires `sae.cfg.metadata.neuronpedia_id` to be set
- Constructs URL as `{NEURONPEDIA_DOMAIN}/{neuronpedia_id}/{index}`
- Opens URL using `webbrowser.open()`
- Logs warning if `neuronpedia_id` is `None`

```mermaid
graph LR
    SAE["SAE object"] --> CheckID["Check<br/>neuronpedia_id"]
    CheckID -->|None| Warning["Log warning<br/>Do nothing"]
    CheckID -->|Set| BuildURL["Build URL<br/>DOMAIN/id/index"]
    BuildURL --> OpenBrowser["webbrowser.open(url)"]
    OpenBrowser --> Dashboard["Neuronpedia<br/>Dashboard"]
    
    style CheckID fill:#f9f9f9
    style BuildURL fill:#f9f9f9
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:36-44](), [tests/analysis/test_neuronpedia_integration.py:63-76]()

### Creating Quick Lists

The `get_neuronpedia_quick_list()` function creates a temporary, shareable list of features that opens in the browser.

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `get_neuronpedia_quick_list` | `sae: SAE`, `features: list[int]`, `name: str` | `str` (URL) | Creates shareable quick list |

**Behavior:**
- Extracts `model_name` from `sae.cfg.metadata.model_name`
- Extracts layer from `neuronpedia_id.split("/")[1]`
- Encodes features as JSON in URL parameters
- Opens browser to quick list viewer
- Returns constructed URL

**URL Structure:**
```
https://neuronpedia.org/quick-list/?name={encoded_name}&features={encoded_json}
```

**Feature JSON Format:**
```json
[
  {
    "modelId": "gpt2-small",
    "layer": "8-res-jb",
    "index": "42"
  }
]
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:47-73](), [tests/analysis/test_neuronpedia_integration.py:31-59]()

### Fetching Feature Data

The `get_neuronpedia_feature()` function retrieves feature data from the Neuronpedia API.

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `get_neuronpedia_feature` | `feature: int`, `layer: int`, `model: str`, `dataset: str` | `dict[str, Any]` | Fetches feature from API |

**API Endpoint:**
```
GET https://neuronpedia.org/api/feature/{model}/{layer}-{dataset}/{feature}
```

**Response Fields:**
- `modelId`: Model identifier
- `layer`: Layer string (e.g., "8-res-jb")
- `index`: Feature index (converted to int)
- Additional fields depend on Neuronpedia's data

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:76-83](), [tests/analysis/test_neuronpedia_integration.py:20-27]()

---

## Data Classes

### NeuronpediaActivation

Represents activation data for a specific text sample.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique identifier for the activation |
| `tokens` | `list[str]` | List of token strings |
| `act_values` | `list[float]` | Activation values per token |

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:86-92]()

### NeuronpediaFeature

Represents a complete feature with metadata and activation examples.

| Field | Type | Description |
|-------|------|-------------|
| `modelId` | `str` | Model identifier (e.g., "gpt2-small") |
| `layer` | `int` | Layer number |
| `dataset` | `str` | Dataset identifier (e.g., "res-jb") |
| `feature` | `int` | Feature index |
| `description` | `str` | Human-written description (default: "") |
| `activations` | `list[NeuronpediaActivation] \| None` | Activation examples |
| `autointerp_explanation` | `str` | Auto-generated explanation |
| `autointerp_explanation_score` | `float` | Confidence score for explanation |

**Methods:**
- `has_activating_text()`: Returns `bool` indicating if any activation has non-zero values

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:95-122]()

---

## Creating Persistent Lists

The `make_neuronpedia_list_with_features()` function creates a permanent, authenticated feature list via the Neuronpedia API.

| Function | Parameters | Purpose |
|----------|------------|---------|
| `make_neuronpedia_list_with_features` | `api_key: str`, `list_name: str`, `features: list[NeuronpediaFeature]`, `list_description: str \| None`, `open_browser: bool` | Creates authenticated list |

**API Request:**
```
POST https://neuronpedia.org/api/list/new-with-features
Headers: {"x-api-key": api_key}
Body: {
  "name": string,
  "description": string | null,
  "features": [
    {
      "modelId": string,
      "layer": "layer-dataset",
      "index": int,
      "description": string
    }
  ]
}
```

**Response Handling:**
- Success: Opens browser to list URL if `open_browser=True`, returns URL
- Failure: Raises `Exception` with error message from API

```mermaid
sequenceDiagram
    participant User
    participant Function as make_neuronpedia_list_with_features
    participant API as Neuronpedia API
    participant Browser
    
    User->>Function: api_key, list_name, features
    Function->>Function: Build request body
    Function->>API: POST /api/list/new-with-features
    API-->>Function: Response JSON
    
    alt Response contains "url" and open_browser=True
        Function->>Browser: webbrowser.open(url)
        Function-->>User: Return URL
    else Response missing "url" or open_browser=False
        Function-->>User: Raise Exception
    end
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:125-154](), [tests/analysis/test_neuronpedia_integration.py:107-179]()

---

## API Key Management

### Testing API Keys

The `test_key()` function validates a Neuronpedia API key.

| Function | Parameters | Returns | Purpose |
|----------|------------|---------|---------|
| `test_key` | `api_key: str` | `None` | Validates API key |

**API Endpoint:**
```
POST https://neuronpedia.org/api/test
Body: {"apiKey": api_key}
```

**Behavior:**
- Raises `Exception` if response status is not 200
- Returns silently on success

**Environment Setup:**
The module uses `dotenv` to load environment variables, allowing `OPENAI_API_KEY` and other credentials to be stored in `.env` files.

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:19-20](), [sae_lens/analysis/neuronpedia_integration.py:157-163]()

---

## Value Sanitization

### NanAndInfReplacer

Utility function for sanitizing numeric values before sending to Neuronpedia.

| Input Value | Replacement | Purpose |
|-------------|-------------|---------|
| `"NaN"` | `0` | Replace not-a-number |
| `"Infinity"` | `9999` | Replace positive infinity |
| `"-Infinity"` | `-9999` | Replace negative infinity |
| Other strings | `0` | Default replacement |

**Constants:**
```python
POSITIVE_INF_REPLACEMENT = 9999
NEGATIVE_INF_REPLACEMENT = -9999
NAN_REPLACEMENT = 0
OTHER_INVALID_REPLACEMENT = -99999  # Defined but not used
```

**Function Signature:**
```python
def NanAndInfReplacer(value: str) -> float
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:13-33](), [tests/analysis/test_neuronpedia_integration.py:342-347]()

---

## Configuration Requirements

### Neuronpedia ID

SAE models must have `cfg.metadata.neuronpedia_id` set to use dashboard and quick list functions.

**Format:**
```
{model}/{layer}-{dataset}
```

**Examples:**
- `"gpt2-small/8-res-jb"`
- `"gemma-2b/12-att-kk"`

**Setting the ID:**
1. Automatically set when loading via `SAE.from_pretrained()`
2. Manually set during SAE creation:
   ```python
   sae.cfg.metadata.neuronpedia_id = "gpt2-small/8-res-jb"
   ```

**Error Handling:**
Functions log warnings when `neuronpedia_id` is `None` rather than raising exceptions, allowing graceful degradation.

```mermaid
graph TB
    LoadSAE["SAE.from_pretrained()"] --> CheckID{"neuronpedia_id<br/>in metadata?"}
    CheckID -->|Yes| UseID["Use for<br/>dashboards/lists"]
    CheckID -->|No| Warning["Functions log warning<br/>Cannot open dashboards"]
    
    ManualSet["Manual Configuration"] --> SetID["sae.cfg.metadata<br/>.neuronpedia_id = ..."]
    SetID --> UseID
    
    style CheckID fill:#f9f9f9
    style UseID fill:#f9f9f9
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:36-44](), [sae_lens/analysis/neuronpedia_integration.py:47-57](), [tests/analysis/test_neuronpedia_integration.py:80-102]()

---

## Common Usage Patterns

### Opening a Feature Dashboard

```python
from sae_lens import SAE
from sae_lens.analysis.neuronpedia_integration import open_neuronpedia_feature_dashboard

# Load SAE with neuronpedia_id
sae = SAE.from_pretrained("gpt2-small-res-jb", "blocks.8.hook_resid_pre")

# Open dashboard for feature 42
open_neuronpedia_feature_dashboard(sae, 42)
# Opens: https://neuronpedia.org/gpt2-small/8-res-jb/42
```

### Creating a Quick List

```python
from sae_lens.analysis.neuronpedia_integration import get_neuronpedia_quick_list

# Create list of interesting features
features = [10, 42, 100, 255]
url = get_neuronpedia_quick_list(
    sae, 
    features, 
    name="Interesting Features"
)
print(f"Quick list URL: {url}")
```

### Fetching Feature Data

```python
from sae_lens.analysis.neuronpedia_integration import get_neuronpedia_feature

# Fetch feature data from API
feature_data = get_neuronpedia_feature(
    feature=42,
    layer=8,
    model="gpt2-small",
    dataset="res-jb"
)

print(f"Feature {feature_data['index']}")
print(f"Layer: {feature_data['layer']}")
print(f"Model: {feature_data['modelId']}")
```

### Creating Authenticated Lists

```python
from sae_lens.analysis.neuronpedia_integration import (
    NeuronpediaFeature,
    make_neuronpedia_list_with_features,
)

# Create feature objects with descriptions
features = [
    NeuronpediaFeature(
        modelId="gpt2-small",
        layer=8,
        dataset="res-jb",
        feature=42,
        description="Detects mathematical notation"
    ),
    NeuronpediaFeature(
        modelId="gpt2-small",
        layer=8,
        dataset="res-jb",
        feature=100,
        description="Activates on code syntax"
    ),
]

# Create persistent list
url = make_neuronpedia_list_with_features(
    api_key="your_api_key_here",
    list_name="Code and Math Features",
    features=features,
    list_description="Features related to technical content",
    open_browser=True
)
```

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:36-154](), [tests/analysis/test_neuronpedia_integration.py:31-179]()

---

## Integration with Training Pipeline

During SAE training, the system can generate visualizations for upload to Neuronpedia. This is covered in detail in [Generating Neuronpedia Outputs](#6.2).

The integration relies on the `neuronpedia_id` being set correctly during model initialization or loaded from pretrained model metadata. See [Pretrained SAE Directory](#9) for information about available pretrained SAEs with Neuronpedia support.

**Sources:** [sae_lens/analysis/neuronpedia_integration.py:1-164]()

---

