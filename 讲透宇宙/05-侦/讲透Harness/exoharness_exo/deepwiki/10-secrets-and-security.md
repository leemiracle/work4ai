<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 10 Secrets and Security · fetched 2026-11-13 -->

# Secrets and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/cli/src/secret_tests.rs](crates/cli/src/secret_tests.rs)
- [crates/cli/tests/integration_chat.rs](crates/cli/tests/integration_chat.rs)
- [crates/executor/src/harness_basic.rs](crates/executor/src/harness_basic.rs)
- [crates/executor/src/harness_helpers.rs](crates/executor/src/harness_helpers.rs)
- [crates/executor/src/rlm.rs](crates/executor/src/rlm.rs)
- [crates/executor/src/shared.rs](crates/executor/src/shared.rs)
- [crates/executor/src/typescript.rs](crates/executor/src/typescript.rs)
- [crates/exoharness/src/secrets.rs](crates/exoharness/src/secrets.rs)
- [website/docs-src/concepts/bindings-and-secrets.md](website/docs-src/concepts/bindings-and-secrets.md)

</details>



The Exo secret management system is designed around a **sealed secret model**. Its primary goal is to ensure that sensitive credential material (API keys, OAuth tokens) is never exposed to the LLM or stored in plain text within the event log. Security is enforced through a multi-layered approach involving strong encryption at rest, a hierarchical resolution strategy, and a strict separation between configuration (Bindings) and sensitive data (Secrets).

## Secret Management Architecture

Exo distinguishes between **Secrets** (the raw sensitive material) and **Bindings** (configuration that points to a secret). This allows agents and conversations to be shared or versioned without leaking keys [website/docs-src/concepts/bindings-and-secrets.md:8-10]().

### SecretCipher and Encryption
All secrets are encrypted at rest using **AES-256-GCM** via the `SecretCipher` struct [crates/exoharness/src/secrets.rs:20-22](). 

*   **Encryption**: When a secret is stored, `SecretCipher::encrypt_secret` generates a random 12-byte nonce and encrypts the JSON-serialized `Secret` payload [crates/exoharness/src/secrets.rs:29-44]().
*   **Decryption**: `SecretCipher::decrypt_secret` uses the same provider-derived key to return the plaintext `Secret` [crates/exoharness/src/secrets.rs:46-65]().

### SecretKeyProvider Implementations
The master key used for AES encryption is managed by implementations of the `SecretKeyProvider` trait [crates/exoharness/src/secrets.rs:68-70]().

| Implementation | Platform | Storage Mechanism |
| :--- | :--- | :--- |
| `AppleKeychainSecretKeyProvider` | macOS | Stores the master key in the system keychain under service `exo-exoharness-master-key` [crates/exoharness/src/secrets.rs:89-130](). |
| `FileBackedSecretKeyProvider` | Linux/Generic | Stores the master key in a local file with restricted permissions (`0o600`) [crates/exoharness/src/secrets.rs:132-167](). |
| `StaticSecretKeyProvider` | Testing | Uses a fixed in-memory key [crates/exoharness/src/secrets.rs:72-86](). |

### Code Entity Space: Secret Storage
The following diagram illustrates how the `SecretCipher` interacts with key providers to protect `Secret` data.

Title: Secret Encryption Flow
```mermaid
graph TD
    subgraph "crates/exoharness/src/secrets.rs"
        SC["SecretCipher"]
        SKP["<<interface>> SecretKeyProvider"]
        AKP["AppleKeychainSecretKeyProvider"]
        FBP["FileBackedSecretKeyProvider"]
    end

    subgraph "Storage Layer"
        KC["macOS Keychain"]
        FS["Filesystem (.exo/master.key)"]
    end

    SC -->|"get_or_create_key()"| SKP
    SKP <|-- AKP
    SKP <|-- FBP
    AKP -->|"entry.get_password()"| KC
    FBP -->|"std::fs::read(path)"| FS
    SC -->|"encrypt_secret(Secret)"| S["Secret (Plaintext)"]
    S -->|"EncryptedSecret"| ES["EncryptedSecret (AES-256-GCM)"]
```
Sources: [crates/exoharness/src/secrets.rs:20-167]()

## Secret Resolution Hierarchy

Secrets and Bindings follow a hierarchical resolution strategy. When the system needs a value (e.g., an API key for a model), it searches in the following order:

1.  **Conversation Scope**: Specific to a single chat session.
2.  **Agent Scope**: Defined for all conversations owned by a specific agent.
3.  **Global/Harness Scope**: Default values available to the entire system.

This hierarchy allows a single agent to use different credentials per conversation by overriding them at the conversation level [website/docs-src/concepts/bindings-and-secrets.md:33-38]().

### Model Binding Resolution
A common use case is resolving the API key for an LLM. The `resolve_model_binding` function demonstrates this flow:
1.  It searches for a `Binding::Llm` by name in the conversation's bindings [crates/executor/src/harness_helpers.rs:201-210]().
2.  It extracts the `secret_id` from the binding [crates/executor/src/harness_helpers.rs:211-216]().
3.  The executor later uses this `secret_id` to retrieve the decrypted value from the substrate, which handles the `SecretCipher` logic [crates/executor/src/harness_helpers.rs:197-219]().

Sources: [crates/executor/src/harness_helpers.rs:197-219](), [website/docs-src/concepts/bindings-and-secrets.md:33-38]()

## Sealed Secret Model

Exo employs a "Sealed Secret" architecture to prevent the LLM from ever seeing raw credential values.

*   **Host-Side Resolution**: Secrets are resolved by the `HarnessExecutor` or the `ExoHarness` substrate, which are "trusted" components [crates/executor/src/typescript.rs:176-198]().
*   **Tool Execution**: When a tool requires a secret (e.g., a shell command needing an API key), the executor injects the secret into the tool's environment variables or parameters just before execution [website/docs-src/concepts/bindings-and-secrets.md:40-47]().
*   **Event Log Safety**: The event log stores the `EncryptedSecret` structure (containing algorithm, nonce, and ciphertext) but never the plaintext `Secret` value [crates/exoharness/src/secrets.rs:170-174]().

### Code Entity Space: Execution Security
This diagram shows how secrets are injected into the runtime without passing through the LLM's context.

Title: Secure Secret Injection
```mermaid
graph TD
    subgraph "Trusted Host (Rust Substrate)"
        HE["TypeScriptExecutor"]
        SC["SecretCipher"]
        TR["BasicToolRuntime"]
    end

    subgraph "Untrusted Sandbox / Guest"
        Agent["LLM / runner.ts Process"]
        Tool["Executed Tool (e.g. curl)"]
    end

    Agent -->|"RuntimeRequest::ExecuteTool"| HE
    HE -->|"resolve_model_binding"| SC
    SC -->|"Plaintext Key"| TR
    TR -->|"Inject via Env"| Tool
    Tool -.->|"LLM never sees key"| Agent
```
Sources: [crates/executor/src/typescript.rs:176-198](), [crates/executor/src/harness_helpers.rs:197-219](), [website/docs-src/concepts/bindings-and-secrets.md:40-47]()

## Security Policy and Redaction

The system includes mechanisms to ensure sensitive data does not leak into the conversation history provided to the LLM.

*   **Event Materialization**: The `materialize_conversation_messages` function explicitly filters the event log. It only converts `EventData::Messages` and `EventData::ToolResult` into `lingua::Message` objects for the LLM [crates/executor/src/harness_helpers.rs:80-132]().
*   **Custom Event Handling**: Configuration changes like model overrides use a custom event type `conversation_model_config`. These are used for internal state management by the executor and are not automatically appended to the LLM's prompt history [crates/executor/src/harness_helpers.rs:18-28](), [crates/executor/src/harness_helpers.rs:134-160]().
*   **CLI Safety**: The CLI is designed to avoid echoing sensitive values in error messages. For example, `secret_value_from_env_arg` ensures that if a secret cannot be resolved from an environment variable, the error message does not accidentally reveal the variable's expanded content [crates/cli/src/secret_tests.rs:5-27]().

Sources: [crates/executor/src/harness_helpers.rs:18-160](), [crates/cli/src/secret_tests.rs:5-27]()

---

