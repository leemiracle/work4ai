<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · extra page Verifier Feedback Loop · fetched 2026-11-16 -->

# Verifier Feedback Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decomp/llm_verifier_feedback.h](include/decomp/llm_verifier_feedback.h)
- [src/extension/llm_verifier_feedback.cpp](src/extension/llm_verifier_feedback.cpp)

</details>



## Purpose and Scope

The Verifier Feedback Loop subsystem is responsible for translating quality and semantic validation failures—identified by the pseudo-C verifier (`VerifyReport`)—into actionable correction prompts for subsequent LLM generation attempts. When the generated pseudo-C contains errors, ungrounded control-flow claims, missing arguments, or dataflow anomalies, this component constructs a targeted retry feedback prompt (`BuildVerifierFeedbackPrompt`) and decides whether another iteration is warranted based on issue severity and count.

Sources: [include/decomp/llm_verifier_feedback.h:1-16](), [src/extension/llm_verifier_feedback.cpp:1-177]()

---

## Core API and Functions

The module exports a concise set of functions defined in `include/decomp/llm_verifier_feedback.h` and implemented in `src/extension/llm_verifier_feedback.cpp`:

* `decomp::CountHardVerifierIssues(const VerifyReport& report)`: Evaluates a verification report and returns the total number of issues classified as errors (`severity == "error"`).
* `decomp::ShouldRetryWithVerifierFeedback(const VerifyReport& report)`: Determines whether the number and nature of verification issues justify an automatic retry pass.
* `decomp::ShouldAcceptVerifierFeedbackRetry(const VerifyReport& originalReport, const VerifyReport& retryReport)`: Compares the verification results of an original attempt versus a retry attempt to decide if progress was made.
* `decomp::std::string BuildVerifierFeedbackPrompt(const VerifyReport& report)`: Iterates through verification issues, maps them against known correction rules, and aggregates structured hint directives into a retry prompt string.

Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:165-185]()

---

## Verifier Issue Correction Rules

The feedback generator relies on a rule-matching engine (`VerifierIssueCorrectionRule`) that groups specific verification issue error/warning codes into targeted semantic correction hints [src/extension/llm_verifier_feedback.h:1-16](), [src/extension/llm_verifier_feedback.cpp:13-147]().

```mermaid
graph TD
    A["VerifyReport"] --> B["CountHardVerifierIssues"]
    A --> C["BuildVerifierFeedbackPrompt"]
    C --> D["VerifierIssueCorrectionRule Matcher"]
    D --> E["obfuscation.* Rules"]
    D --> F["control_flow.* Rules"]
    D --> G["call.* / identifier.* Rules"]
    E --> H["BuildVerifierIssueCorrectionHint"]
    F --> H
    G --> H
    H --> I["Retry Prompt Content"]

    subCodes["Code Entity Space: decomp::BuildVerifierFeedbackPrompt"]
    style subCodes fill:none,stroke:none
```
*Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:13-163]()*

### Rule Categories and Mappings

1. **Obfuscation Rules**: Catches ungrounded dead edges (`obfuscation.dead_edge_claim_without_opaque_predicate`, `obfuscation.dead_edge_claim_without_matching_evidence`, `obfuscation.dead_edge_rendered_as_live`), substitution errors, and raw dispatcher loops without uncertainty [src/extension/llm_verifier_feedback.cpp:37-64]().
2. **Control Flow Rules**: Detects invented control-flow edges (`control_flow.edge_claim_without_evidence`), loops missing back-edges (`control_flow.loop_without_back_edge`), and ungrounded switch cases [src/extension/llm_verifier_feedback.cpp:67-91]().
3. **Branch and Evidence Rules**: Flags branch structures missing normalization evidence and low coverage indicators (`evidence.missing_for_high_confidence`, `evidence_graph.missing`) [src/extension/llm_verifier_feedback.cpp:93-118]().
4. **Dataflow and Call Signatures**: Addresses unconverged value states, omitted or excess call arguments (`call.arguments_omitted`, `call.arguments_excess`), and undefined result placeholders (`identifier.undefined_result_placeholder`) [src/extension/llm_verifier_feedback.cpp:120-146]().

Sources: [src/extension/llm_verifier_feedback.cpp:35-147]()

---

## Feedback Loop Architecture

The feedback loop integrates between analysis generation passes and transport execution, acting as a quality gate that feeds structured diagnostics back into the model context.

```mermaid
graph TD
    subgraph "Natural Language & LLM Space"
        LLM["LLM Client Transport"] -->| "Generates Pseudo-C" | Output["Raw Pseudo-C Output"]
    end

    subgraph "Code Entity Space: Analysis & Verification"
        Output --> Verifier["decomp::Verifier (verifier.h)"]
        Verifier --> Report["decomp::VerifyReport"]
        Report --> CountCheck["decomp::CountHardVerifierIssues"]
        CountCheck --> RetryEval{"decomp::ShouldRetryWithVerifierFeedback"}
        
        RetryEval -->| "True" | FeedbackBuilder["decomp::BuildVerifierFeedbackPrompt"]
        FeedbackBuilder -->| "Appends Hints" | NextPrompt["Next Chunk / Retry Prompt"]
        NextPrompt --> LLM
    end

    style LLM fill:none,stroke:none
    style Verifier fill:none,stroke:none
```
*Sources: [include/decomp/llm_verifier_feedback.h:10-15](), [src/extension/llm_verifier_feedback.cpp:1-177]()*

---

## Fallback and Wildcard Matching

If an issue code does not match any explicit `VerifierIssueCorrectionRule` entry, the module checks for prefix matches. For instance, any issue code starting with `obfuscation.` invokes a generalized heuristic warning [src/extension/llm_verifier_feedback.cpp:157-160]():

```cpp
if (StartsWithInsensitive(issue.Code, "obfuscation."))
{
    return "Revise the obfuscation claim using only grounded obfuscation and semantic_control_flow facts, or lower confidence and move the claim to uncertainties.";
}
```

If no rules or prefixes match, an empty string is returned, omitting that specific issue from the feedback prompt while still allowing other valid hints to guide the retry attempt [src/extension/llm_verifier_feedback.cpp:162-163]().

Sources: [src/extension/llm_verifier_feedback.cpp:157-163]()

---

