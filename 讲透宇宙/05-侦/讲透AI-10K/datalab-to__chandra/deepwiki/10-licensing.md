<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/chandra · page 10 Licensing · fetched 2026-11-19 -->

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration.yml](.github/workflows/integration.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



## Purpose and Scope

Chandra uses a **dual licensing model** that separates the licensing terms for the software codebase from the licensing terms for the machine learning model weights. This structure allows for permissive use of the orchestration and processing logic while maintaining specific usage boundaries for the trained model.

- **Code License**: [Code License](#10.1) applies to all source code in the repository.
- **Model License**: [Model License](#10.2) applies to the trained model weights (e.g., Qwen2-VL checkpoints).

For details on third-party libraries used by the system, see [Dependencies](#9.2). For information regarding the hosted version of the model, see [Hosted API](#8.3).

---

## Dual Licensing Structure

The Chandra project maintains separate licenses to provide different rights and restrictions for different components of the system. The source code is treated as a standard open-source utility, while the model weights carry use-based restrictions.

```mermaid
graph TB
    subgraph "Chandra Repository"
        Code["Source Code<br/>chandra/*.py<br/>scripts/*.py"]
        Model["Model Weights<br/>Qwen2-VL Checkpoints<br/>HuggingFace Hub"]
    end
    
    subgraph "Apache 2.0 License"
        ApacheLic["LICENSE file"]
        ApachePerms["Permissions:<br/>- Commercial use<br/>- Modification<br/>- Distribution<br/>- Patent grant"]
        ApacheCond["Conditions:<br/>- Include license copy<br/>- State changes<br/>- Include notices"]
    end
    
    subgraph "Modified OpenRAIL-M License"
        ModelLic["MODEL_LICENSE file"]
        ModelPerms["Permissions:<br/>- Non-commercial use<br/>- Research use<br/>- Personal use"]
        ModelRestr["Restrictions:<br/>- Revenue < $2M<br/>- Funding < $2M<br/>- No competing products<br/>- Share-alike"]
    end
    
    Code --> ApacheLic
    ApacheLic --> ApachePerms
    ApacheLic --> ApacheCond
    
    Model --> ModelLic
    ModelLic --> ModelPerms
    ModelLic --> ModelRestr
```
**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:1-59]()

---

## License Application to Components

The following table shows which license applies to each component of the Chandra system:

| Component | License | File Reference | Commercial Use |
|-----------|---------|----------------|----------------|
| Python source code (`chandra/*.py`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| CLI and Scripts (`chandra/scripts/`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| Web applications (`screenshot_app.py`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| CI/CD Workflows (`.github/workflows/`) | Apache 2.0 | [LICENSE:1-201]() | ✓ Permitted |
| Model weights (Checkpoints) | Modified OpenRAIL-M | [MODEL_LICENSE:1-59]() | ✗ Restricted |
| Model outputs (Generated Content) | Modified OpenRAIL-M | [MODEL_LICENSE:22]() | ✗ Restricted |

**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:1-59](), [.github/workflows/integration.yml:1-30]()

---

## Code License: Apache 2.0

The Chandra codebase is licensed under the **Apache License 2.0**, a permissive license that allows broad commercial and non-commercial use. This applies to the `InferenceManager` logic, the `vLLM` and `HuggingFace` backends, and all utility scripts.

For details, see [Code License](#10.1).

### Key Permissions
- **Commercial Use**: You may use the code for commercial purposes without paying royalties [LICENSE:66-71]().
- **Modification**: You may modify the source code to suit your needs [LICENSE:69]().
- **Distribution**: You may redistribute the code or derivative works [LICENSE:89-92]().

**Sources**: [LICENSE:66-92]()

---

## Model License: Modified OpenRAIL-M

The trained model weights are licensed under a **Modified OpenRAIL-M License**. This license includes "RAIL" (Responsible AI License) nomenclature, meaning there are specific use-based restrictions to prevent misuse and protect the commercial interests of the developers.

For details, see [Model License](#10.2).

### Usage Restrictions
- **Revenue Threshold**: Use is restricted for entities with >$2M annual revenue [MODEL_LICENSE:56]().
- **Funding Threshold**: Use is restricted for entities with >$2M in total funding [MODEL_LICENSE:57]().
- **Non-Compete**: The model may not be used to create products that compete directly with Datalab [MODEL_LICENSE:58]().
- **Share-Alike**: Derivatives of the model must be distributed under the same license terms [MODEL_LICENSE:39]().

**Sources**: [MODEL_LICENSE:1-59]()

---

## Component-Level License Mapping

The following diagram bridges the "Natural Language Space" of licensing to the "Code Entity Space," showing how different parts of the system are governed.

```mermaid
graph TB
    subgraph "Apache 2.0 (Permissive)"
        BackendHF["chandra/model/hf.py<br/>HFModel class"]
        BackendVLLM["chandra/model/vllm.py<br/>generate_vllm function"]
        InfManager["chandra/model/__init__.py<br/>InferenceManager class"]
        Workflow["Integration Tests<br/>.github/workflows/integration.yml"]
    end
    
    subgraph "Modified OpenRAIL-M (Restricted)"
        Weights["Model Weights<br/>learnt weights, parameters"]
        Output["Model Output<br/>informational content"]
    end
    
    InfManager --> BackendHF
    InfManager --> BackendVLLM
    BackendHF -.->|Loads| Weights
    BackendVLLM -.->|Calls| Weights
    Weights -.->|Produces| Output
```

**Sources**: [chandra/model/hf.py:1-20](), [chandra/model/vllm.py:1-20](), [MODEL_LICENSE:21-22](), [.github/workflows/integration.yml:1-10]()

---

## Practical Implications

### Scenario Analysis

| Scenario | Code License | Model License | Permitted? |
|----------|--------------|---------------|------------|
| **Research/Academic Use** | Apache 2.0 ✓ | Research Exception ✓ | ✓ Yes |
| **Small Startup (<$2M Revenue)** | Apache 2.0 ✓ | Under Threshold ✓ | ✓ Yes |
| **Large Enterprise (>$2M Revenue)** | Apache 2.0 ✓ | Over Threshold ✗ | ✗ Needs License |
| **Building a Chandra Competitor** | Apache 2.0 ✓ | Non-Compete ✗ | ✗ Needs License |
| **Forking the CLI tool only** | Apache 2.0 ✓ | N/A | ✓ Yes |

### Using Alternative Models
Because the codebase is Apache 2.0, you are free to modify the `InferenceManager` [chandra/model/__init__.py]() or the `HFModel` [chandra/model/hf.py]() to load third-party weights (e.g., base Qwen models or Llama models). In such cases, the **Modified OpenRAIL-M** license would not apply to your deployment, as you are not using the restricted Chandra weights.

**Sources**: [LICENSE:1-201](), [MODEL_LICENSE:49-59](), [chandra/model/hf.py:1-50]()

---

