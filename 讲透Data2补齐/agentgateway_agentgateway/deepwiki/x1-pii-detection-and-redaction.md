<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · extra page PII Detection and Redaction · fetched 2026-11-22 -->

# PII Detection and Redaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs](crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs)
- [crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs](crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs)
- [crates/agentgateway/src/llm/policy/pii/email_recognizer.rs](crates/agentgateway/src/llm/policy/pii/email_recognizer.rs)
- [crates/agentgateway/src/llm/policy/pii/mod.rs](crates/agentgateway/src/llm/policy/pii/mod.rs)
- [crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs](crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs)
- [crates/agentgateway/src/llm/policy/pii/tests.rs](crates/agentgateway/src/llm/policy/pii/tests.rs)

</details>



## Purpose and Scope

The PII (Personally Identifiable Information) detection and redaction subsystem, located in `crates/agentgateway/src/llm/policy/pii/`, provides built-in recognizers to scan, identify, and handle sensitive text patterns within LLM prompts and responses. This subsystem supports prompt guard policies by detecting various PII entity types such as phone numbers, credit cards, Social Insurance Numbers (SIN), Social Security Numbers (SSN), email addresses, and URLs.

By integrating these recognizers, the agent gateway can enforce redaction or rejection behavior on detected PII, preventing sensitive information from being forwarded to upstream model providers and thus maintaining privacy and compliance.

Sources: `[crates/agentgateway/src/llm/policy/pii/mod.rs:1-44]()`

---

## Core Recognizer Architecture and Trait

The subsystem is architected around a common `Recognizer` trait that standardizes the interface for scanning text and identifying PII entities. Each recognizer implements this trait and targets a specific PII type using appropriate detection heuristics.

### Recognizer Trait

- Defines the method `recognize(&self, text: &str) -> Vec<RecognizerResult>` which scans input text and returns matches with their offsets and confidence scores.
- Provides a `name(&self) -> &str` method for identifying the recognizer type.

### RecognizerResult

This structure encapsulates details of a detected entity:

- `entity_type`: The PII type (e.g., `PHONE_NUMBER`, `CREDIT_CARD`)
- `matched`: The exact text matched
- `start` and `end`: Byte offsets in the input string
- `score`: Confidence score for the match

### Static Global Recognizers

The module exposes thread-safe, lazily initialized global recognizer instances via `once_cell::sync::Lazy`, for example:

- `EMAIL`: `EmailRecognizer` `[crates/agentgateway/src/llm/policy/pii/mod.rs:19-20]()`
- `PHONE`: `PhoneRecognizer` `[crates/agentgateway/src/llm/policy/pii/mod.rs:22-23]()`
- `CC`: `CreditCardRecognizer` `[crates/agentgateway/src/llm/policy/pii/mod.rs:25-26]()`
- `SSN`: US Social Security Number Recognizer (`UsSsnRecognizer`) `[crates/agentgateway/src/llm/policy/pii/mod.rs:28-29]()`
- `CA_SIN`: Canadian Social Insurance Number Recognizer (`CaSinRecognizer`) `[crates/agentgateway/src/llm/policy/pii/mod.rs:31-32]()`

These static instances allow efficient reuse across prompt guard processing without repeated initialization.

### Diagram: Recognizer Architecture Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PromptText["PromptText"] --> LLMPromptGuard["LLMPromptGuard"]
    end
    subgraph "Code_Entity_Space"
        LLMPromptGuard --> Recognizer["Recognizer"]
        Recognizer --> PhoneRecognizer["PhoneRecognizer"]
        Recognizer --> CreditCardRecognizer["CreditCardRecognizer"]
        Recognizer --> CaSinRecognizer["CaSinRecognizer"]
        Recognizer --> UsSsnRecognizer["UsSsnRecognizer"]
        Recognizer --> EmailRecognizer["EmailRecognizer"]
        PhoneRecognizer --> RecognizerResult["RecognizerResult"]
        CreditCardRecognizer --> RecognizerResult
        CaSinRecognizer --> RecognizerResult
        UsSsnRecognizer --> RecognizerResult
        EmailRecognizer --> RecognizerResult
    end

    classDef default stroke:#000,fill:none;
```

*Diagram 1: Bridging Natural Language PII detection to Rust Code Entities (`Recognizer`, `PhoneRecognizer`, `CreditCardRecognizer`, and `RecognizerResult`).*

Sources: `[crates/agentgateway/src/llm/policy/pii/mod.rs:1-44]()`

---

## Built-in Recognizers and Validation Logic

The PII detection pipeline relies on specialized recognizers, each implementing custom detection techniques combining regex patterns, structural parsing, and heuristic scoring.

### Phone Number Recognizer

The `PhoneRecognizer` targets phone numbers using a two-step approach:

1. **Candidate Extraction:** Uses a compiled regex `CANDIDATE_RE` to find potential phone number substrings in the text. `CANDIDATE_RE` is lazily initialized and defined as `r"(?i)(^|[^0-9])([+()]?[0-9][0-9\t\p{Zs}().\-+]{6,255})"` `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:27-28]()`.
2. **Parsing & Validation:** For each candidate, it attempts to parse it using the `phonenumber::parse()` function `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:52-52]()` against configured regions (`US, GB, DE, IL, IN, CA, BR`) `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:20-20]()`.
3. **Scoring:** Valid parsed numbers get a confidence score based on digit count; longer digit sequences raise confidence `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:58-59]()`.

This process ensures international and local formatted phone numbers are detected reliably, minimizing false positives. The `split_numbers` helper function `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:102-158]()` further refines the detection by maximizing digits covered and preferring fewer, longer matches.

### Diagram: Phone Number Recognition Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        RawTextString["RawTextString"] --> CANDIDATE_RE["RegexCandidateExtraction CANDIDATE_RE"]
    end
    subgraph "Code_Entity_Space"
        CANDIDATE_RE --> PhoneRecognizer_recognize["PhoneRecognizer::recognize"]
        PhoneRecognizer_recognize --> phonenumber_parse["phonenumber::parse"]
        phonenumber_parse --> num_is_valid{"num.is_valid"}
        num_is_valid -->|Yes| CalculateConfidenceScore["CalculateConfidenceScore"]
        num_is_valid -->|No| DiscardCandidate["DiscardCandidate"]
        CalculateConfidenceScore --> RecognizerResult["RecognizerResult"]
    end

    classDef default stroke:#000,fill:none;
```

*Diagram 2: Phone Number recognition flow from raw text through regex filtering, parsing, validation, to scoring and match result.*

Sources: `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:25-95]()`, `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:102-158]()`

---

### Credit Card Recognizer and Luhn Validation

Credit card detection is powered by the `CreditCardRecognizer` `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:4-6]()` which extends a generic `PatternRecognizer` preconfigured with multiple issuer-specific regex patterns:

- Visa, Mastercard, Discover, Amex, Diners Club, and other popular card brands `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:28-52]()`
- Patterns handle typical card formatting with optional delimiters like hyphens or spaces.

Once potential matches are found, each candidate number undergoes **Luhn checksum validation** via `luhn_checksum_is_valid()` `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:73-98]()` to confirm syntactic validity and reduce false positives.

#### Luhn Algorithm Overview

- Processes the candidate string by doubling every second digit from the right `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:78-78]()`.
- Summation of digits adjusted for double-digit values `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:86-90]()`.
- Valid credit card numbers have a total sum divisible by 10 `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:97-97]()`.

The integration of Luhn validation ensures only legitimately structured card numbers are redacted or flagged.

Sources: `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:1-98]()`

---

### Canadian SIN Recognizer

The `CaSinRecognizer` `[crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs:4-6]()` specializes in detecting Canadian Social Insurance Numbers:

- Supports multiple formats:
  - **Formatted** with hyphens or spaces (e.g., `123-456-789` or `123 456 789`) with higher confidence scores `[crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs:15-19]`.
  - **Unformatted** 9 digit sequences with a lower confidence score `[crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs:20-21]()`.
- Uses regex patterns layered by confidence to reduce false positives.

This recognizer is crucial for redacting SINs which are sensitive personal data in the Canadian context.

Sources: `[crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs:1-34]()`

---

### Other Recognizers

Other built-in recognizers exposed include:

- **EmailRecognizer:** Detects typical email address patterns using a standard email regex `r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+"` `[crates/agentgateway/src/llm/policy/pii/email_recognizer.rs:19-19]()`.
- **UsSsnRecognizer:** Detects US Social Security Numbers with appropriate pattern matching.
- **UrlRecognizer:** Detects URLs with various schemes (`http`, `https`, `www.` prefix).

All recognizers follow the same `Recognizer` interface, enabling composability and scalable extension for new PII types.

Sources: `[crates/agentgateway/src/llm/policy/pii/mod.rs:19-33]()`, `[crates/agentgateway/src/llm/policy/pii/email_recognizer.rs:1-32]()`

---

## Dataflow from Prompt Guards to PII Redaction

In the context of LLM prompt guards, PII detection is integrated into the policy evaluation pipeline for guard enforcement.

```mermaid
sequenceDiagram
    participant UserPrompt as "UserPrompt"
    participant LLMPromptGuard as "LLMPromptGuard"
    participant PIIDetectionSubsystem as "PIIDetectionSubsystem"
    participant RecognizerInstances as "RecognizerInstances"
    participant PromptGuardPolicy as "PromptGuardPolicy"
    participant UpstreamLLMProvider as "UpstreamLLMProvider"

    UserPrompt->>LLMPromptGuard: ReceivePromptText
    LLMPromptGuard->>PIIDetectionSubsystem: InvokePIIRecognizers
    PIIDetectionSubsystem->>RecognizerInstances: RunAllRecognizers
    RecognizerInstances-->>PIIDetectionSubsystem: ReturnRecognizerResults
    PIIDetectionSubsystem->>PromptGuardPolicy: ReturnPIIResults
    PromptGuardPolicy->>LLMPromptGuard: ApplyRedactionOrRejection
    LLMPromptGuard->>UpstreamLLMProvider: ForwardCleanedRequest
    UpstreamLLMProvider-->>LLMPromptGuard: ReturnLLMResponse
    LLMPromptGuard->>UserPrompt: ReturnSafeResponse
```

*Diagram 3: Sequence of request flow through prompt guard and PII redaction pipeline.*

This sequence assures that unsafe PII-laden prompts or responses are either sanitized or blocked, protecting sensitive information end-to-end in agent gateway operations.

Sources: `[crates/agentgateway/src/llm/policy/pii/mod.rs:1-44]()`

---

## Summary

- The PII detection subsystem offers extensible, pattern-based recognizers implementing a common trait for scanning prompt text.
- Recognizers include phone, credit card (with Luhn validation), SIN, SSN, email, and URLs—all crucial for privacy compliance.
- Static global instances optimize reuse within prompt guard policies for prompt evaluation.
- The subsystem supports automated redaction or prompt rejection to prevent PII leakage to AI providers.
- Confidence scores and multi-regional support improve detection accuracy and reduce false positives.

Sources: `[crates/agentgateway/src/llm/policy/pii/mod.rs:1-44]()`

---

# References

- `[crates/agentgateway/src/llm/policy/pii/mod.rs:1-44]()`
- `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:8-93]()`
- `[crates/agentgateway/src/llm/policy/pii/phone_recognizer.rs:102-158]()`
- `[crates/agentgateway/src/llm/policy/pii/credit_card_recognizer.rs:1-98]()`
- `[crates/agentgateway/src/llm/policy/pii/ca_sin_recognizer.rs:1-34]()`
- `[crates/agentgateway/src/llm/policy/pii/email_recognizer.rs:1-32]()`

---

