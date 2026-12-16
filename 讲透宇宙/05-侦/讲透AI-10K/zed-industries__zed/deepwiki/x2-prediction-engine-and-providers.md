<!-- source: DeepWiki mcp.deepwiki.com · repo zed-industries/zed · extra page Prediction Engine and Providers · fetched 2026-11-19 -->

# Prediction Engine and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/benchmarks/Cargo.toml](crates/benchmarks/Cargo.toml)
- [crates/benchmarks/benches/editor_render.rs](crates/benchmarks/benches/editor_render.rs)
- [crates/benchmarks/src/benchmarks.rs](crates/benchmarks/src/benchmarks.rs)
- [crates/call_hierarchy/src/call_hierarchy.rs](crates/call_hierarchy/src/call_hierarchy.rs)
- [crates/cloud_llm_client/src/predict_edits_v3.rs](crates/cloud_llm_client/src/predict_edits_v3.rs)
- [crates/codestral/src/codestral.rs](crates/codestral/src/codestral.rs)
- [crates/copilot/src/copilot_edit_prediction_delegate.rs](crates/copilot/src/copilot_edit_prediction_delegate.rs)
- [crates/edit_prediction/src/edit_prediction.rs](crates/edit_prediction/src/edit_prediction.rs)
- [crates/edit_prediction/src/edit_prediction_tests.rs](crates/edit_prediction/src/edit_prediction_tests.rs)
- [crates/edit_prediction/src/fim.rs](crates/edit_prediction/src/fim.rs)
- [crates/edit_prediction/src/mercury.rs](crates/edit_prediction/src/mercury.rs)
- [crates/edit_prediction/src/prediction.rs](crates/edit_prediction/src/prediction.rs)
- [crates/edit_prediction/src/zed_edit_prediction_delegate.rs](crates/edit_prediction/src/zed_edit_prediction_delegate.rs)
- [crates/edit_prediction/src/zeta.rs](crates/edit_prediction/src/zeta.rs)
- [crates/edit_prediction_cli/src/parse_output.rs](crates/edit_prediction_cli/src/parse_output.rs)
- [crates/edit_prediction_context/Cargo.toml](crates/edit_prediction_context/Cargo.toml)
- [crates/edit_prediction_context/src/assemble_excerpts.rs](crates/edit_prediction_context/src/assemble_excerpts.rs)
- [crates/edit_prediction_context/src/edit_prediction_context.rs](crates/edit_prediction_context/src/edit_prediction_context.rs)
- [crates/edit_prediction_context/src/edit_prediction_context_tests.rs](crates/edit_prediction_context/src/edit_prediction_context_tests.rs)
- [crates/edit_prediction_context/src/fake_definition_lsp.rs](crates/edit_prediction_context/src/fake_definition_lsp.rs)
- [crates/edit_prediction_types/src/edit_prediction_types.rs](crates/edit_prediction_types/src/edit_prediction_types.rs)
- [crates/edit_prediction_ui/src/edit_prediction_button.rs](crates/edit_prediction_ui/src/edit_prediction_button.rs)
- [crates/edit_prediction_ui/src/edit_prediction_context_view.rs](crates/edit_prediction_ui/src/edit_prediction_context_view.rs)
- [crates/edit_prediction_ui/src/rate_prediction_modal.rs](crates/edit_prediction_ui/src/rate_prediction_modal.rs)
- [crates/editor/src/edit_prediction.rs](crates/editor/src/edit_prediction.rs)
- [crates/editor/src/edit_prediction_tests.rs](crates/editor/src/edit_prediction_tests.rs)
- [crates/editor/src/inline_input.rs](crates/editor/src/inline_input.rs)
- [crates/language/src/language_settings.rs](crates/language/src/language_settings.rs)
- [crates/language_core/src/highlight_cache.rs](crates/language_core/src/highlight_cache.rs)
- [crates/settings_content/src/language.rs](crates/settings_content/src/language.rs)
- [crates/settings_ui/src/pages/edit_prediction_provider_setup.rs](crates/settings_ui/src/pages/edit_prediction_provider_setup.rs)
- [crates/zed/src/zed/edit_prediction_registry.rs](crates/zed/src/zed/edit_prediction_registry.rs)
- [crates/zeta_prompt/src/zeta_prompt.rs](crates/zeta_prompt/src/zeta_prompt.rs)

</details>



## Purpose and Scope
This page details the architecture and implementation of Zed's inline edit prediction system. It covers the core `EditPredictionStore` coordinator, multi-provider model integration (Zed Cloud/Zeta, Mercury, Ollama, Codestral, Copilot, and custom OpenAI-compatible endpoints), the Fill-In-the-Middle (FIM) and multi-region prompt formats defined in `zeta_prompt`, context retrieval via `edit_prediction_context`, and the editor-side UI integration including `EditPredictionButton`.

---

## 1. Edit Prediction Core Coordination (`EditPredictionStore`)
The core prediction engine is managed globally by `EditPredictionStore`, which coordinates active buffers, project states, background generation tasks, debounced request scheduling, and usage telemetry [crates/edit_prediction/src/edit_prediction.rs:168-182]().

When editors are created or settings change, `zed::edit_prediction_registry::init` wires up event listeners and assigns prediction providers [crates/zed/src/zed/edit_prediction_registry.rs:16-110](). The store maintains project-specific states, tracks rejection reasons, and manages requests via asynchronous tasks.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        BufferChange["Buffer Edit or Cursor Movement"]
        Trigger["EditPredictionRequestTrigger"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Registry["zed::edit_prediction_registry::init\n[crates/zed/src/zed/edit_prediction_registry.rs:16-110]"]
        Store["EditPredictionStore\n[crates/edit_prediction/src/edit_prediction.rs:168-182]"]
        ZetaRequest["request_prediction_with_zeta\n[crates/edit_prediction/src/zeta.rs:41-64]"]
        Mercury["Mercury Client\n[crates/edit_prediction/src/mercury.rs:25-36]"]
    end

    BufferChange --> Store
    Trigger --> Store
    Registry --> Store
    Store --> ZetaRequest
    Store --> Mercury

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [crates/edit_prediction/src/edit_prediction.rs:168-182](), [crates/zed/src/zed/edit_prediction_registry.rs:16-110](), [crates/edit_prediction/src/zeta.rs:41-64](), [crates/edit_prediction/src/mercury.rs:25-36]*

Sources: [crates/edit_prediction/src/edit_prediction.rs:168-182](), [crates/zed/src/zed/edit_prediction_registry.rs:16-110]()

---

## 2. Prediction Provider Implementations
Zed supports several pluggable providers configured via `EditPredictionProvider` settings [crates/settings_content/src/language.rs:88-102]():

| Provider Variant | Description / Implementation | Source Location |
| :--- | :--- | :--- |
| `Zed` | Zed's proprietary cloud-backed prediction model using Zeta/Zeta2/Zeta3 with rich context. | `[crates/edit_prediction/src/zeta.rs:41-64]()` |
| `Mercury` | Inception Labs API client implementation. | `[crates/edit_prediction/src/mercury.rs:25-36]()` |
| `Ollama` / `OpenAiCompatibleApi` | Local or custom endpoints supporting model string configuration, prompt format inference (`fim::infer_prompt_format`), and custom FIM/Sweep prompts. | `[crates/zed/src/zed/edit_prediction_registry.rs:121-154]()` |
| `Codestral` / `Copilot` | Third-party extension or API delegates (`CodestralEditPredictionDelegate`, `CopilotEditPredictionDelegate`). | `[crates/zed/src/zed/edit_prediction_registry.rs:2-4]()` |

The provider configuration resolver (`edit_prediction_provider_config_for_settings`) inspects user settings and maps them to appropriate internal execution models [crates/zed/src/zed/edit_prediction_registry.rs:111-155]().

Sources: [crates/settings_content/src/language.rs:88-102](), [crates/zed/src/zed/edit_prediction_registry.rs:111-155]()

---

## 3. Prompt Formats and `zeta_prompt`
The `zeta_prompt` crate handles prompt serialization, token budgets, and structured prompt input definitions [crates/zeta_prompt/src/zeta_prompt.rs:53-153]().

### Prompt Input Structures
*   `Zeta2PromptInput`: Encapsulates cursor path, cursor excerpt, excerpt ranges, active buffer diagnostics, event history, and related files [crates/zeta_prompt/src/zeta_prompt.rs:53-79]().
*   `Zeta3PromptInput`: Enhanced prompt structure supporting structured file positions and editable context segments [crates/zeta_prompt/src/zeta_prompt.rs:88-103]().
*   `PredictEditsV3Request`: Wraps `Zeta2PromptInput` for server transmission [crates/cloud_llm_client/src/predict_edits_v3.rs:32-35]().

### ZetaFormat Variants
`ZetaFormat` supports legacy, hash-line, and multi-region code completion outputs [crates/zeta_prompt/src/zeta_prompt.rs:119-153]():
*   `V0211SeedCoder`: Standard seed-coder format [crates/zeta_prompt/src/zeta_prompt.rs:128]().
*   `V0318SeedMultiRegions`: Multi-region marker spans with larger block sizes (`Zeta2.1`) [crates/zeta_prompt/src/zeta_prompt.rs:141]().
*   `V0608QwenMultiRegions`: Qwen FIM tokens and PSM ordering [crates/zeta_prompt/src/zeta_prompt.rs:146]().
*   `V0615HashRegions`: Content-hashed marker tags over related files [crates/zeta_prompt/src/zeta_prompt.rs:149-152]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CursorContext["Cursor Position & Active Buffer Text"]
        LSPDefs["LSP Definitions & Related Files"]
        Diagnostics["Active Buffer Diagnostics"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PromptInput["Zeta3PromptInput / Zeta2PromptInput\n[crates/zeta_prompt/src/zeta_prompt.rs:53-103]"]
        FormatEnum["ZetaFormat Enum\n[crates/zeta_prompt/src/zeta_prompt.rs:119-153]"]
        V3Request["PredictEditsV3Request\n[crates/cloud_llm_client/src/predict_edits_v3.rs:32-35]"]
    end

    CursorContext --> PromptInput
    LSPDefs --> PromptInput
    Diagnostics --> PromptInput
    PromptInput --> FormatEnum
    PromptInput --> V3Request
    FormatEnum --> V3Request

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [crates/zeta_prompt/src/zeta_prompt.rs:53-153](), [crates/cloud_llm_client/src/predict_edits_v3.rs:32-35]*

Sources: [crates/zeta_prompt/src/zeta_prompt.rs:53-153](), [crates/cloud_llm_client/src/predict_edits_v3.rs:32-35]()

---

## 4. Edit Prediction Context Retrieval (`edit_prediction_context`)
Context assembly is managed by `RelatedExcerptStore` in the `edit_prediction_context` crate [crates/edit_prediction_context/src/edit_prediction_context.rs:41-70]().

*   **Asynchronous Debounced Extraction**: Changes to buffer positions trigger an asynchronous background task with a debounce window (`DEBOUNCE_DURATION = 100ms`) to gather symbols without blocking the main event loop [crates/edit_prediction_context/src/edit_prediction_context.rs:98-128]().
*   **LSP & Definition Lookups**: Resolves symbol definitions across open worktrees to feed multi-file edit predictions with relevant declarations and type references.

Sources: [crates/edit_prediction_context/src/edit_prediction_context.rs:41-145]()

---

## 5. Editor Integration and UI Button (`edit_prediction_ui`)
The editor integration connects active predictions to ghost text rendering and provides status feedback through `EditPredictionButton` [crates/edit_prediction_ui/src/edit_prediction_button.rs:59-73]().

*   **Status & Popover Menu**: The status item inspects active provider states (e.g., GitHub Copilot authorization status, Zed AI availability, or error states) and renders interactive tooltips, progress indicators, and configuration popovers [crates/edit_prediction_ui/src/edit_prediction_button.rs:75-163]().
*   **Actions**: Integrates with commands like `ToggleMenu` [crates/edit_prediction_ui/src/edit_prediction_button.rs:45-51]() and `editor::ShowEditPrediction` [crates/edit_prediction_ui/src/edit_prediction_button.rs:8-10]() to manually trigger or toggle suggestions.

Sources: [crates/edit_prediction_ui/src/edit_prediction_button.rs:59-163]()

---

