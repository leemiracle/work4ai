<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/One-RL-to-See-Them-All · page 4 Reward System · fetched 2026-12-14 -->

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.reward_server](docker/Dockerfile.reward_server)
- [reward_server/reward_serving_fastapi.py](reward_server/reward_serving_fastapi.py)
- [reward_server/verify.py](reward_server/verify.py)

</details>



The Reward System provides a centralized FastAPI-based service for computing rewards during reinforcement learning training. It implements a pluggable verification architecture that supports different task types including mathematical reasoning and object detection. The system evaluates model responses against ground truth solutions and returns structured reward scores that guide the PPO training process.

For information about the training pipeline that consumes these rewards, see [Training Configuration and Execution](#6.1). For details about the specific verifier implementations, see [Verification System](#4.2).

## System Architecture

The reward system operates as a microservice that receives model responses and computes multi-component rewards through specialized verifiers.

### Overall Architecture

```mermaid
graph TB
    subgraph "Training Environment"
        PPO["PPO Trainer<br/>verl.trainer.main_ppo"]
        ACTORS["Actor Models<br/>Generate Responses"]
    end
    
    subgraph "Reward Service Container"
        FASTAPI["FastAPI Server<br/>reward_serving_fastapi.py"]
        PAYLOAD["Payload<br/>Request Structure"]
        ROUTER["Judge Endpoint<br/>/judge"]
    end
    
    subgraph "Verification Engine"
        REGISTRY["Verifier Registry<br/>Verifier.get()"]
        MATHVERIFY["MathVerifyVerifier<br/>mathverify"]
        DETECTION["DetectionVerifier<br/>detection"]
        BASECLASS["BaseVerifier<br/>Abstract Interface"]
    end
    
    subgraph "Reward Components"
        FORMAT["Format Reward<br/>verify_format()"]
        ACCURACY["Accuracy Reward<br/>verify_accuracy()"]
        FINAL["Final Reward<br/>Weighted Combination"]
    end
    
    PPO --> ACTORS
    ACTORS --> FASTAPI
    FASTAPI --> PAYLOAD
    PAYLOAD --> ROUTER
    ROUTER --> REGISTRY
    
    REGISTRY --> MATHVERIFY
    REGISTRY --> DETECTION
    MATHVERIFY --> BASECLASS
    DETECTION --> BASECLASS
    
    MATHVERIFY --> FORMAT
    MATHVERIFY --> ACCURACY
    DETECTION --> FORMAT
    DETECTION --> ACCURACY
    
    FORMAT --> FINAL
    ACCURACY --> FINAL
    
    FINAL --> FASTAPI
    FASTAPI --> PPO
```

Sources: [reward_server/reward_serving_fastapi.py:1-154](), [reward_server/verify.py:25-49]()

### Request-Response Flow

```mermaid
sequenceDiagram
    participant Training as "PPO Training Process"
    participant FastAPI as "FastAPI Server<br/>reward_serving_fastapi.py"
    participant Registry as "Verifier Registry<br/>Verifier.get()"
    participant Verifier as "BaseVerifier Instance<br/>mathverify/detection"
    participant Utils as "Utility Functions<br/>math_verify/det_helper"
    
    Training->>FastAPI: "POST /judge"
    FastAPI->>FastAPI: "check_payload()"
    FastAPI->>Registry: "Verifier.get(reward_verifier)"
    Registry-->>FastAPI: "verifier_cls"
    FastAPI->>Verifier: "verifier_cls(**verifier_parm)"
    
    FastAPI->>Verifier: "verify_format(response)"
    Verifier->>Utils: "Task-specific validation"
    Utils-->>Verifier: "format_score"
    Verifier-->>FastAPI: "format_score"
    
    FastAPI->>Verifier: "verify_accuracy(response, solution)"
    Verifier->>Utils: "Content verification"
    Utils-->>Verifier: "accuracy_score"
    Verifier-->>FastAPI: "accuracy_score"
    
    FastAPI->>FastAPI: "Compute final_reward<br/>weighted combination"
    FastAPI-->>Training: "JSON response with rewards"
```

Sources: [reward_server/reward_serving_fastapi.py:57-143](), [reward_server/verify.py:74-99]()

## Core Components

### Payload Structure

The `Payload` class defines the request format sent to the reward server:

| Field | Type | Description |
|-------|------|-------------|
| `response` | str | Model-generated response to evaluate |
| `prompt` | str | Original prompt given to model |
| `answer` | str | Ground truth answer (unformatted) |
| `solution` | str | Ground truth solution (formatted) |
| `data_source` | str | Source dataset identifier |
| `reward_verifier` | str | Verifier type to use |
| `reward_verifier_parm` | str | JSON parameters for verifier |
| `format_ratio` | float | Weight for format reward (optional) |
| `accuracy_ratio` | float | Weight for accuracy reward (optional) |

Sources: [reward_server/reward_serving_fastapi.py:17-28]()

### Verifier Registry System

The `Verifier` class implements a registry pattern for managing different verification strategies:

```mermaid
classDiagram
    class Verifier {
        +_verifiers: Dict[str, Type[BaseVerifier]]
        +register(name: str) Callable
        +get(name: str) Type[BaseVerifier]
        +list_verifiers() List[str]
    }
    
    class BaseVerifier {
        +is_training: bool
        +step: int
        +total_steps: int
        +image_path: List[str]
        +image_grid_thw: List[Tuple]
        +verify_format(predict_str)* VerifyResult
        +verify_accuracy(predict_str, solution)* VerifyResult
    }
    
    class MathVerifyVerifier {
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) float
    }
    
    class DetectionVerifier {
        +iou_threshold: float | str
        +det_reward_ratio: Dict[str, float]
        +verify_format(predict_str: str) float
        +verify_accuracy(predict_str: str, solution: str) Dict[str, float]
        +pack_for_map_score(predict_bbox, answer_bbox)
        +calculate_iou_score(predict_bbox, answer_bbox, strategy, threshold, completeness_weight, iou_weight)
    }
    
    Verifier --> BaseVerifier : manages
    BaseVerifier <|-- MathVerifyVerifier
    BaseVerifier <|-- DetectionVerifier
```

Sources: [reward_server/verify.py:25-49](), [reward_server/verify.py:51-100]()

### Reward Computation Pipeline

The reward computation follows a standardized pipeline across all verifiers:

```mermaid
flowchart TD
    START["Receive Payload"] --> VALIDATE["check_payload()"]
    VALIDATE --> GETVERIFIER["Verifier.get(reward_verifier)"]
    GETVERIFIER --> INSTANCE["verifier_cls(**verifier_parm)"]
    
    INSTANCE --> FORMAT["verify_format(response)"]
    INSTANCE --> ACCURACY["verify_accuracy(response, solution)"]
    
    FORMAT --> FORMATVAL["format_score: float"]
    ACCURACY --> ACCURACYVAL["accuracy_score: float | dict"]
    
    FORMATVAL --> WEIGHT["Apply format_ratio and accuracy_ratio"]
    ACCURACYVAL --> WEIGHT
    
    WEIGHT --> FINAL["final_reward = accuracy_score * (accuracy_ratio / normalized_score) + format_score * (format_ratio / normalized_score)"]
    
    FINAL --> RESPONSE["Return structured JSON response"]
```

Sources: [reward_server/reward_serving_fastapi.py:72-118]()

## FastAPI Server Implementation

The server runs on port 8000 with 32 workers for load balancing and implements CORS middleware for cross-origin requests.

### Key Endpoints

| Endpoint | Method | Purpose |
|----------|---------|---------|
| `/` | GET | Health check returning server status |
| `/judge` | POST | Main reward computation endpoint |

### Error Handling

The server implements robust error handling that returns valid reward structures even when verification fails:

- Invalid verifier names return HTTP 404 with error details
- Missing payload fields return HTTP 400 with field specifications  
- Verification exceptions are logged but return zero rewards to maintain training stability

Sources: [reward_server/reward_serving_fastapi.py:136-143](), [reward_server/reward_serving_fastapi.py:30-38]()

## Integration Points

### Docker Deployment

The reward server runs in a dedicated container built from the NVIDIA PyTorch base image:

```dockerfile
FROM nvcr.io/nvidia/pytorch:25.02-py3
RUN pip install --no-cache-dir -U uvicorn fastapi sympy pylatexenc math-verify openai pydantic
```

Sources: [docker/Dockerfile.reward_server:1-7]()

### Training Pipeline Integration

The reward server integrates with the distributed training system through HTTP requests. The PPO trainer sends batches of model responses and receives structured reward feedback that guides policy updates.

The server supports configurable reward weighting through `format_ratio` and `accuracy_ratio` parameters, allowing different emphasis on structural correctness versus content accuracy based on training phase requirements.

Sources: [reward_server/reward_serving_fastapi.py:101-118]()

---

