<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-H3 · page 4 Inference and Deployment · fetched 2026-11-19 -->

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [assets/minimax-h3-header.gif](assets/minimax-h3-header.gif)

</details>



MiniMax-H3 is designed for versatile deployment across local hardware, hosted cloud environments, and third-party creative suites. The system supports high-throughput local serving via **SGLang**, production-grade generation via the **MiniMax Open Platform**, and modular integration through **Diffusers** and **ComfyUI**.

## Deployment Patterns

The inference workflow typically follows the three-stage generation pipeline:
1.  **Instruction Refinement**: Expanding user prompts via `H3-Context-IR` [README.md:90]().
2.  **Base Generation**: Producing 768p video/audio using the `H3-Base` transformer (FL2VA or Ref2VA) [README.md:91]().
3.  **Upscaling**: Enhancing the base output to 2K resolution using `H3-Regenerate-2K` [README.md:92]().

### Architecture to Code Mapping
The following diagram illustrates how inference requests flow through the system components defined in the codebase.

**Inference Request Flow**
```mermaid
graph TD
    subgraph "Client Space"
        User["User Prompt / Media"]
        API_Script["examples/api_workflow.sh"]
        SGL_Client["examples/sglang_client.py"]
    end

    subgraph "Inference Frameworks"
        SGLang["SGLang Server"]
        Diffusers["Diffusers Pipeline"]
    end

    subgraph "Code Entities"
        Pipeline["MiniMaxH3Pipeline"]
        Transformer["MiniMaxH3DiTModel"]
        VVAE["MiniMaxH3VideoVAE"]
        AVAE["MiniMaxH3AudioVAE"]
    end

    User --> API_Script
    User --> SGL_Client
    SGL_Client --> SGLang
    API_Script --> Pipeline
    SGLang --> Transformer
    Diffusers --> Pipeline
    Pipeline --> Transformer
    Pipeline --> VVAE
    Pipeline --> AVAE
```
**Sources:** [README.md:80-92](), [README.md:104-107]()

---

## Local Inference with SGLang
For users with local GPU clusters, MiniMax-H3 is optimized for **SGLang**. This framework provides a high-performance REST API compatible with the system's multimodal requirements.

*   **Server Setup**: The `sglang serve` command is used to launch the model, requiring the `--model-variant` flag to specify either `fl2va` or `ref2va`.
*   **API Interface**: Supports `/v1/videos` for asynchronous task creation and polling.
*   **Key Features**: Handles complex request schemas including `conditions` (images/video/audio) and `target` specifications.

For detailed setup instructions and example scripts, see **[Local Inference with SGLang](#4.1)**.

**Sources:** [README.md:80-85](), [README.md:104-107]()

---

## MiniMax Open Platform API
The MiniMax Open Platform provides a hosted solution for users who require 2K generation without local hardware constraints. This is the primary method for accessing the `H3-Regenerate-2K` and `H3-Context-IR` modules.

| Endpoint | Purpose |
| :--- | :--- |
| `/v2/h3_context_ir` | Refines raw text into Context Intermediate Representation [README.md:90](). |
| `/v2/video_generation` | Direct generation of high-quality video (up to 2K) [README.md:57-58](). |
| `/v2/video_regeneration` | Upscales a 768p base video to 2K resolution [README.md:92](). |

For authentication details and full 2K workflow examples, see **[MiniMax Open Platform API](#4.2)**.

**Sources:** [README.md:57-58](), [README.md:90-92]()

---

## Third-Party Framework Integrations
MiniMax-H3 is built to be compatible with the broader generative AI ecosystem, leveraging standard formats like `safetensors` and `diffusers`.

*   **Diffusers**: The model can be loaded using `ModularPipeline.from_pretrained`. The `model_index.json` in each partition facilitates automatic component mapping.
*   **Custom Modules**: Due to the specialized 3D CNN and ViT architectures in the VAEs, the `trust_remote_code=True` pattern is utilized to load the custom `AutoencoderKLMiniMaxH3` and `AutoencoderKLMiniMaxH3Audio` classes.
*   **ComfyUI**: Support for node-based workflows (T2V and R2V) is available via community templates.

For integration recipes and configuration details, see **[Third-Party Framework Integrations](#4.3)**.

**Sources:** [README.md:10-15](), [README.md:104-107]()

---

## Component Association
This diagram maps the high-level deployment modules to the specific Python classes and configuration files found in the repository.

**System to Entity Mapping**
```mermaid
classDiagram
    class DeploymentModule {
        <<Interface>>
    }
    class SGLang_Server {
        +serve()
        +v1_videos()
    }
    class Diffusers_Integration {
        +MiniMaxH3Pipeline
        +model_index.json
    }
    class Custom_VAE {
        +MiniMaxH3VideoVAE
        +MiniMaxH3AudioVAE
    }
    class Transformer_Core {
        +MiniMaxH3DiTModel
    }

    DeploymentModule <|-- SGLang_Server
    DeploymentModule <|-- Diffusers_Integration
    Diffusers_Integration --> Custom_VAE : "trust_remote_code"
    Diffusers_Integration --> Transformer_Core : "loads_shards"
    SGLang_Server --> Transformer_Core : "--model-variant"
```
**Sources:** [README.md:80-85](), [README.md:104-107]()

---

