<!-- source: DeepWiki mcp.deepwiki.com · repo fra31/auto-attack · page 5 Defense Validation System · fetched 2026-11-28 -->

# Defense Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoattack/checks.py](autoattack/checks.py)
- [flags_doc.md](flags_doc.md)

</details>



The Defense Validation System is AutoAttack's built-in mechanism for detecting potentially problematic defense behaviors that could lead to unreliable robustness evaluations. The system implements automated checks to identify defenses that require special evaluation strategies or adaptive attacks beyond the standard AutoAttack protocol.

For information about specific adaptations like randomized attack variants, see [Randomized Defense Detection](#5.1). For details on dynamic defense handling, see [Dynamic Defense Detection](#5.2).

## System Architecture

The validation system operates through a collection of specialized check functions that analyze model behavior patterns before and during attack execution. Each check targets a specific category of defense mechanism that can mislead standard adversarial attacks.

```mermaid
graph TB
    subgraph "Validation Pipeline"
        INPUT["Model Input"] --> PRERUN["Pre-execution Checks"]
        INPUT --> RUNTIME["Runtime Checks"]
        INPUT --> POSTRUN["Post-execution Checks"]
    end
    
    subgraph "Pre-execution Checks"
        RAND["check_randomized()<br/>Multiple runs analysis"]
        RANGE["check_range_output()<br/>Logits vs probabilities"]
        DYNAMIC["check_dynamic()<br/>Function call tracing"]
        NCLASS["check_n_classes()<br/>Target validation"]
    end
    
    subgraph "Runtime Checks"
        ZEROGRAD["check_zero_gradients()<br/>Gradient availability"]
    end
    
    subgraph "Post-execution Checks"
        SQUARE["check_square_sr()<br/>Attack comparison"]
    end
    
    PRERUN --> RAND
    PRERUN --> RANGE
    PRERUN --> DYNAMIC
    PRERUN --> NCLASS
    
    RUNTIME --> ZEROGRAD
    
    POSTRUN --> SQUARE
    
    RAND --> WARNING1["Randomized Defense Warning"]
    RANGE --> WARNING2["Softmax Output Warning"]
    DYNAMIC --> WARNING3["Dynamic Defense Warning"]
    ZEROGRAD --> WARNING4["Zero Gradient Warning"]
    SQUARE --> WARNING5["Gradient Masking Warning"]
```

**Sources:** `autoattack/checks.py:18-143`, `flags_doc.md:7-42`

## Check Implementation Details

The validation system implements six primary check functions, each targeting specific defense patterns that can compromise evaluation reliability.

### Core Check Functions

| Function | Purpose | Detection Method | Warning Trigger |
|----------|---------|------------------|-----------------|
| `check_randomized` | Randomized defenses | Multiple inference runs | Accuracy/output variation |
| `check_range_output` | Probability outputs | Output range analysis | Values in [0,1] summing to 1 |
| `check_dynamic` | Dynamic defenses | Function call tracing | Gradient computation during inference |
| `check_zero_gradients` | Gradient masking | Gradient magnitude analysis | Zero gradient vectors |
| `check_square_sr` | Gradient masking | Attack success comparison | Black-box outperforms white-box |
| `check_n_classes` | Configuration errors | Target class validation | Insufficient classes for targets |

**Sources:** `autoattack/checks.py:18-143`

### Randomized Defense Detection

The `check_randomized` function identifies non-deterministic models by running multiple forward passes and analyzing output consistency.

```mermaid
flowchart TD
    START["Input: model, x, y"] --> MULTI["Run n=5 forward passes"]
    MULTI --> COLLECT["Collect outputs and predictions"]
    COLLECT --> NORM["Normalize outputs by L2 norm"]
    NORM --> COMPARE["Compare accuracy and output differences"]
    
    subgraph "Analysis"
        ACC_CHECK["Check prediction consistency"]
        DIFF_CHECK["Check max L2 difference > alpha"]
    end
    
    COMPARE --> ACC_CHECK
    COMPARE --> DIFF_CHECK
    
    ACC_CHECK --> DECISION{"Randomized?"}
    DIFF_CHECK --> DECISION
    
    DECISION -->|Yes| WARN["Warning: Use version='rand'"]
    DECISION -->|No| PASS["Check passed"]
```

The implementation uses a threshold `alpha=1e-4` for L2 difference detection and runs `n=5` forward passes by default. Detection occurs when either predictions vary across runs or normalized output differences exceed the threshold.

**Sources:** `autoattack/checks.py:18-42`, `flags_doc.md:13-17`

### Output Range Validation

The `check_range_output` function detects models that return probability distributions instead of logits, which can cause numerical instabilities in gradient-based attacks.

```mermaid
graph LR
    INPUT["Model output"] --> CHECK1["output.max() < 1 + alpha"]
    INPUT --> CHECK2["output.min() > -alpha"]
    INPUT --> CHECK3["sum(-1) ≈ 1"]
    
    CHECK1 --> AND["All conditions true?"]
    CHECK2 --> AND
    CHECK3 --> AND
    
    AND -->|Yes| WARN["Warning: Probability output detected"]
    AND -->|No| VALID["Logits confirmed"]
```

The function applies three conditions with `alpha=1e-5`: maximum values near 1, minimum values near 0, and row sums approximately equal to 1.

**Sources:** `autoattack/checks.py:44-57`, `flags_doc.md:19-22`

### Dynamic Defense Detection

The `check_dynamic` function uses Python's trace mechanism to detect optimization operations during inference, indicating dynamic defenses that modify inputs before classification.

```mermaid
graph TB
    SETUP["sys.settrace(tracefunc)"] --> INFERENCE["model(x)"]
    INFERENCE --> CLEANUP["sys.settrace(None)"]
    CLEANUP --> CHECK["Check function call counts"]
    
    subgraph "Monitored Functions"
        GRAD["grad"]
        BACKWARD["backward"]
        MAKEGRADS["_make_grads"]
    end
    
    CHECK --> GRAD
    CHECK --> BACKWARD
    CHECK --> MAKEGRADS
    
    GRAD --> DECISION{"Any calls > 0?"}
    BACKWARD --> DECISION
    MAKEGRADS --> DECISION
    
    DECISION -->|Yes| WARN["Warning: Dynamic defense detected"]
    DECISION -->|No| CLEAN["Clean inference"]
```

The trace function monitors specific PyTorch gradient computation functions stored in the `funcs` dictionary.

**Sources:** `autoattack/checks.py:89-115`, `flags_doc.md:38-42`

## Runtime Validation Integration

The validation system integrates with AutoAttack's execution pipeline at multiple phases to provide comprehensive defense analysis.

```mermaid
sequenceDiagram
    participant AA as "AutoAttack"
    participant CHECKS as "Validation System"
    participant MODEL as "Target Model"
    participant LOGGER as "Logger"
    
    AA->>CHECKS: check_randomized(model, x, y)
    CHECKS->>MODEL: Multiple forward passes
    MODEL-->>CHECKS: Outputs and predictions
    CHECKS->>LOGGER: Warning if randomized
    
    AA->>CHECKS: check_range_output(model, x)
    CHECKS->>MODEL: Single forward pass
    MODEL-->>CHECKS: Output tensor
    CHECKS->>LOGGER: Warning if probabilities
    
    AA->>CHECKS: check_dynamic(model, x)
    CHECKS->>MODEL: Traced inference
    MODEL-->>CHECKS: Function call counts
    CHECKS->>LOGGER: Warning if dynamic
    
    Note over AA,LOGGER: Attack execution phase
    
    AA->>CHECKS: check_zero_gradients(grad)
    CHECKS->>LOGGER: Warning if zero gradients
    
    Note over AA,LOGGER: Post-attack analysis
    
    AA->>CHECKS: check_square_sr(acc_dict)
    CHECKS->>LOGGER: Warning if Square outperforms
```

**Sources:** `autoattack/checks.py:1-143`

## Warning System and Documentation

The validation system provides detailed warnings with specific remediation suggestions. All warnings reference `flags_doc.md` for comprehensive explanations and best practices.

### Warning Message Structure

Each warning follows a consistent pattern:
1. **Detection description**: What behavior was observed
2. **Impact explanation**: Why this affects evaluation reliability  
3. **Remediation suggestion**: Specific actions to improve evaluation
4. **Documentation reference**: Link to detailed guidance

```mermaid
graph LR
    CHECK["Check Function"] --> DETECT["Behavior Detection"]
    DETECT --> MSG["Warning Message"]
    MSG --> LOG["Logger Output"]
    MSG --> WARN["Python Warning"]
    
    subgraph "Message Components"
        DESC["Detection Description"]
        IMPACT["Impact Explanation"]
        REMEDY["Remediation Suggestion"]
        DOCREF["Documentation Reference"]
    end
    
    MSG --> DESC
    MSG --> IMPACT
    MSG --> REMEDY
    MSG --> DOCREF
```

The system supports both direct warning output and logger-based reporting for integration with AutoAttack's logging infrastructure.

**Sources:** `autoattack/checks.py:36-41,50-56,64-70,77-86,106-113`, `flags_doc.md:1-42`

## Integration Points

The Defense Validation System integrates with AutoAttack's core orchestration through strategic check placement at key evaluation phases.

| Check | Integration Point | Trigger Condition |
|-------|------------------|-------------------|
| `check_randomized` | Pre-attack initialization | Always executed |
| `check_range_output` | Pre-attack initialization | Always executed |
| `check_dynamic` | Pre-attack initialization | PyTorch models only |
| `check_n_classes` | Attack configuration | Targeted attacks enabled |
| `check_zero_gradients` | During APGD execution | DLR loss computation |
| `check_square_sr` | Post-attack analysis | Multiple attacks completed |

This strategic placement ensures comprehensive coverage while minimizing computational overhead through targeted execution based on attack configuration and model framework.

**Sources:** `autoattack/checks.py:95-115,117-141`

---

