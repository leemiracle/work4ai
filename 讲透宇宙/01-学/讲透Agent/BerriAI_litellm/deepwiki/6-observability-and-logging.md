<!-- source: DeepWiki mcp.deepwiki.com · repo BerriAI/litellm · page 6 Observability and Logging · fetched 2026-11-13 -->

# Observability and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [litellm/_logging.py](litellm/_logging.py)
- [litellm/integrations/custom_logger.py](litellm/integrations/custom_logger.py)
- [litellm/litellm_core_utils/secret_redaction.py](litellm/litellm_core_utils/secret_redaction.py)

</details>



## Purpose and Scope

This page provides a high-level overview of LiteLLM's observability and logging capabilities, which manage comprehensive monitoring of LLM usage, request lifecycle events, cost tracking, and privacy controls. The architecture leverages a callback-based system that integrates with multiple external observability platforms and supports consistent logging for both the SDK and Proxy modes of LiteLLM.

The goal is to unify LLM interface telemetry and provide flexible extensibility for monitoring and alerting pipelines. Specific capabilities and integrations are documented in detailed child pages for users who want to implement or configure individual components.

For in-depth details, see the related child pages:  
- [Callbacks and Logging System](#6.1)  
- [Langfuse Integration](#6.2)  
- [Message Redaction and Privacy Controls](#6.3)  
- [OpenTelemetry and Other Observability Integrations](#6.4)  
- [Spend Logs and Analytics UI](#6.5)  
- [FOCUS Cost Export and FinOps](#6.6)  
- [Alerting](#6.7)

---

## System Architecture Overview

### Callback Registration and Execution Flow

LiteLLM implements a flexible callback architecture for observability via a registry pattern. Callback classes derived from the base `CustomLogger` defined in `litellm/integrations/custom_logger.py` specify hooks that trigger at various points in a request's lifecycle. Global callback lists for success, failure, input, and audit events manage central dispatching, while the core `Logging` class handles payload assembly and invocation across registered handlers.

**Callback System Architecture - Code Entity Mapping**

```mermaid
graph TB
    subgraph "litellm/integrations/custom_logger.py"
        CustomLoggerClass["CustomLogger"]
        LogPreAPICall["log_pre_api_call"]
        LogSuccessEvent["log_success_event"]
        LogFailureEvent["log_failure_event"]
    end
    
    subgraph "litellm/litellm_core_utils/litellm_logging.py"
        LoggingObj["Logging"]
        InitDynamicParams["_initialize_standard_callback_dynamic_params"]
    end

    subgraph "litellm/__init__.py"
        GlobalCallbacks["success_callback"]
        GlobalFailures["failure_callback"]
        GlobalInputs["input_callback"]
    end
    
    GlobalCallbacks --> InitDynamicParams
    GlobalFailures --> InitDynamicParams
    GlobalInputs --> InitDynamicParams
    InitDynamicParams --> LoggingObj
    LoggingObj --> CustomLoggerClass
    
    CustomLoggerClass --> LogPreAPICall
    CustomLoggerClass --> LogSuccessEvent
    CustomLoggerClass --> LogFailureEvent
```

**Sources:**  
[litellm/integrations/custom_logger.py:1-182](), [litellm/__init__.py:105-115]()

---

### Logging Object Lifecycle in Request Flow

Each LiteLLM request generates a standardized logging payload capturing metadata, usage statistics, and cost breakdowns. This payload flows through the callback lifecycle, triggering success and failure event hooks. For further details on callback orchestration, see [Callbacks and Logging System](#6.1).

**Request Logging Lifecycle Diagram**

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant SDK as "litellm.main.completion"
    participant LoggerObj as "litellm.litellm_core_utils.litellm_logging.Logging"
    participant CustomLogger as "litellm.integrations.custom_logger.CustomLogger"
    participant LLM as "LLM Provider"
    
    Client->>SDK: "Request (model, messages)"
    SDK->>LoggerObj: "pre_call()"
    LoggerObj->>CustomLogger: "log_pre_api_call()"
    
    SDK->>LLM: "Provider API Call"
    
    alt Success
        LLM-->>SDK: "ModelResponse"
        SDK->>LoggerObj: "post_call()"
        LoggerObj->>CustomLogger: "log_success_event()"
        SDK-->>Client: "Return Response"
    else Failure
        LLM-->>SDK: "Exception"
        SDK->>LoggerObj: "post_call(status='failure')"
        LoggerObj->>CustomLogger: "log_failure_event()"
        SDK-->>Client: "Raise Error"
    end
```

**Sources:**  
[litellm/integrations/custom_logger.py:1-182]()

---

## Core Logging Components

### CustomLogger Base Class

`CustomLogger` defined in `litellm/integrations/custom_logger.py` serves as the foundational abstract class that all observability callbacks extend. It defines hooks such as `log_pre_api_call()`, `log_success_event()`, `log_failure_event()`, and parameter transformation hooks like `async_pre_request_hook()`. For details on building custom callbacks, see [Callbacks and Logging System](#6.1).

### Internal Verbose Logging and Redaction

The internal `_logging.py` module provides utilities for diagnostic logging, paired with secret redaction routines defined in `litellm/litellm_core_utils/secret_redaction.py`. Functions like `redact_string()` apply regex-based scrubbing to prevent credential leakage in logs.

| Feature                    | Description                                                 | Reference                                         |
|----------------------------|-------------------------------------------------------------|-------------------------------------------------|
| **Callback Hooks**           | Defined interfaces for logging events on request lifecycle | [litellm/integrations/custom_logger.py:65-182]() |
| **Secret Redaction**         | Redacts credentials and sensitive info in logs             | [litellm/_logging.py:74-77](), [litellm/litellm_core_utils/secret_redaction.py:90-101]() |

**Sources:**  
[litellm/integrations/custom_logger.py:65-182](), [litellm/_logging.py:74-77](), [litellm/litellm_core_utils/secret_redaction.py:90-101]()

---

## Privacy and Message Redaction Controls

LiteLLM provides strict privacy controls to prevent sensitive content from leaking into logs or external observability backends:
- Global message redaction via `turn_off_message_logging` [litellm/integrations/custom_logger.py:90-101]().
- Credential and token scrubbing via regular expression pattern matching [litellm/litellm_core_utils/secret_redaction.py:18-85]().

For complete implementation instructions, see [Message Redaction and Privacy Controls](#6.3).

**Sources:**  
[litellm/integrations/custom_logger.py:90-101](), [litellm/litellm_core_utils/secret_redaction.py:18-85]()

---

## Specialized Observability Integrations

LiteLLM integrates with a broad spectrum of external telemetry and FinOps platforms:
- **OpenTelemetry:** Native OpenTelemetry tracing and GenAI semantic conventions. See [OpenTelemetry and Other Observability Integrations](#6.4).
- **Langfuse:** Comprehensive trace, span, and generation tracking. See [Langfuse Integration](#6.2).
- **Spend & FinOps:** Spend log aggregation, analytics UI, and cost exports. See [Spend Logs and Analytics UI](#6.5) and [FOCUS Cost Export and FinOps](#6.6).
- **Alerting:** Notifications for routing failures, budget breaches, and system health via Slack and MS Teams. See [Alerting](#6.7).

**Sources:**  
[litellm/integrations/custom_logger.py:1-182]()

---

## Child Pages

- [Callbacks and Logging System](#6.1)  
- [Langfuse Integration](#6.2)  
- [Message Redaction and Privacy Controls](#6.3)  
- [OpenTelemetry and Other Observability Integrations](#6.4)  
- [Spend Logs and Analytics UI](#6.5)  
- [FOCUS Cost Export and FinOps](#6.6)  
- [Alerting](#6.7)

**Sources:**  
[litellm/integrations/custom_logger.py:1-182]()

---

