<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 12 Security · fetched 2026-11-25 -->

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.js](main.js)
- [src/App.jsx](src/App.jsx)
- [src/helpers/environment.js](src/helpers/environment.js)
- [src/helpers/whisper.js](src/helpers/whisper.js)
- [src/helpers/whisperServer.js](src/helpers/whisperServer.js)
- [src/helpers/windowManager.js](src/helpers/windowManager.js)
- [test/helpers/whisperGpuResolve.test.js](test/helpers/whisperGpuResolve.test.js)
- [test/helpers/whisperServerVadArgs.test.js](test/helpers/whisperServerVadArgs.test.js)

</details>



OpenWhispr implements a multi-layered security model designed to protect user audio data, API credentials, and system integrity. The architecture follows a local-first philosophy, ensuring that audio processing remains on-device by default, while sensitive secrets are protected using industry-standard encryption integrated with native operating system keychains.

### Security Architecture Overview

The security model is built upon four primary pillars:
1.  **Local-First Processing**: Audio is transcribed on-device using `whisper.cpp` or NVIDIA Parakeet. Recordings are not sent to external servers unless explicitly configured by the user [SECURITY.md:39-41]().
2.  **Secret Encryption**: Sensitive data like API keys and OAuth tokens are encrypted at rest using AES-256-GCM [src/helpers/secretCrypto.js:9-12]().
3.  **OS Integration**: Encryption keys are managed via the OS keyring (macOS Keychain, Windows Credential Manager, Linux libsecret) [src/helpers/secretCrypto.js:50-85]().
4.  **Process Isolation**: Electron's context isolation and restricted preload bridges prevent renderer-side vulnerabilities from compromising the host system [SECURITY.md:52-53]().

---

### Secret Management and Encryption

OpenWhispr uses a specialized utility, `secretCrypto.js`, to manage the encryption of sensitive strings. It prioritizes the use of a master key stored in the hardware-backed OS keychain via `@napi-rs/keyring`. If the keychain is unavailable, it falls back to Electron's `safeStorage` API [src/helpers/secretCrypto.js:87-99]().

The system also maintains a backup of the master key encrypted via `safeStorage` to ensure recoverability if the primary keychain entry is lost [src/helpers/secretCrypto.js:22-34]().

The `EnvironmentManager` class is responsible for loading and saving environment variables, including sensitive secrets. It initializes encryption lazily to avoid touching the macOS Keychain before any window is visible. It also handles the migration of secrets from plaintext `.env` files to secure storage [src/helpers/environment.js:99-108]().

For a deep dive into the encryption scheme, master key rotation, and the migration from plaintext to encrypted storage, see **[Secret Management and Encryption](#12.1)**.

#### Secret Persistence Flow

The following diagram illustrates how a secret (like an OpenAI API key) moves from the application into secure storage.

**Secret Persistence Pipeline**
```mermaid
graph TD
    subgraph "Renderer Process"
        A["UI Input (SettingsPage)"] -- "IPC" --> B["Main Process"]
    end

    subgraph "Main Process (src/helpers/)"
        B -- "Calls EnvironmentManager.setEnvVar()" --> C["EnvironmentManager._saveSecretKey()"]
        C --> D{"secretCrypto.encrypt()"}
        D -- "Requires Master Key" --> E{"secretCrypto._ensureInit()"}
        E -- "Retrieves/Sets Master Key" --> F["@napi-rs/keyring (Entry.getPassword/setPassword)"]
        F -- "Master Key" --> G["crypto.createCipheriv('aes-256-gcm')"]
        G --> H["Encrypted Blob (IV + Tag + CT)"]
        H -- "Writes to" --> I["File System (secure-keys/{KEY}.enc)"]
    end

    subgraph "OS Security Layer"
        F -- "OS Keyring API" --> J["macOS Keychain / Windows Credential Manager / Linux libsecret"]
    end
```
**Sources:** [src/helpers/secretCrypto.js:60-85](), [src/helpers/secretCrypto.js:106-116](), [src/helpers/tokenStore.js:32-43](), [SECURITY.md:42-49](), [src/helpers/environment.js:151-168]()

---

### Network Security and Allowlist

OpenWhispr maintains a strict policy regarding outbound network connections. The application only contacts external hosts for specific purposes:
*   **Authentication**: `auth.openwhispr.com`
*   **Cloud Transcription**: `api.openwhispr.com` or BYOK providers (OpenAI, Groq, etc.)
*   **Updates & Assets**: GitHub (for releases) and HuggingFace (for model downloads).

All connections are required to use TLS. The application extends Node.js's TLS trust with the OS store to recognize corporate CAs that Chromium already trusts [main.js:32-42]().

For detailed configuration of firewall rules and a complete list of contacted endpoints, see **[Network Security and Allowlist](#12.2)**.

---

### Data Integrity and Recovery

To prevent data loss while maintaining security, OpenWhispr implements a re-encryption strategy. If a secret was previously stored using a legacy method (like raw `safeStorage`), the `decrypt` function flags it with `needsReencrypt: true`, triggering the `tokenStore` to update the file using the modern `secretCrypto` keychain-backed method [src/helpers/secretCrypto.js:133-138](), [src/helpers/tokenStore.js:21-24]().

The `EnvironmentManager` also handles a migration process to secure storage. If a migration sentinel file is not found, it attempts to migrate existing plaintext secrets from the `.env` file to encrypted storage. If this migration fails, the plaintext `.env` is preserved [src/helpers/environment.js:103-106](), [src/helpers/environment.js:179-213]().

**Secret Decryption and Migration**
```mermaid
graph TD
    subgraph "EnvironmentManager._loadSecretKey()"
        A["fsPromises.readFile(secure-keys/{KEY}.enc)"] --> B["secretCrypto.decrypt(buffer)"]
    end

    subgraph "secretCrypto.js"
        B --> C{"Is Keychain Blob?"}
        C -- "No (Legacy safeStorage)" --> D["safeStorage.decryptString()"]
        D --> E["Return { value, needsReencrypt: true }"]
        C -- "Yes (Current Keychain)" --> F["crypto.createDecipheriv()"]
        F --> G["Return { value, needsReencrypt: false }"]
    end

    E -- "If needsReencrypt" --> H["EnvironmentManager._saveSecretKey(value)"]
    H --> I["Write new encrypted blob to secure-keys/{KEY}.enc"]
    G --> J["process.env[KEY] = value"]
```
**Sources:** [src/helpers/secretCrypto.js:118-140](), [src/helpers/tokenStore.js:11-30](), [src/helpers/environment.js:130-149]()

---

### Native Binary Security

OpenWhispr relies on native helpers for performance-critical tasks such as global hotkey listening and fast clipboard pasting.
*   **Compilation**: Binaries are compiled from source during the build process to prevent supply chain tampering [SECURITY.md:50-51]().
*   **Permissions**: On macOS, the application requires Accessibility permissions to simulate keystrokes; on Linux, it utilizes `uinput` via `ydotool` for Wayland compatibility [SECURITY.md:25-26]().
*   **Model Validation**: For local transcription models, `WhisperManager` validates model names against a registry to prevent path traversal attacks [src/helpers/whisper.js:121-128]().
*   **GPU Backend Resolution**: The `WhisperManager` dynamically resolves GPU backend options (CUDA/Vulkan) based on installed packs, environment variables (`WHISPER_CUDA_ENABLED`, `WHISPER_VULKAN_ENABLED`), and remembered failures (`WHISPER_GPU_FAILED`), ensuring that a crashed backend isn't re-attempted on every launch [src/helpers/whisper.js:90-102](), [test/helpers/whisperGpuResolve.test.js:7-10]().

#### Whisper Server GPU Backend Resolution
```mermaid
graph TD
    A[WhisperManager.resolveGpuStartOptions()] --> B{Is WHISPER_CUDA_ENABLED 'false'?};
    B -- No --> C{Is 'cuda' in WHISPER_GPU_FAILED?};
    C -- No --> D{Is CUDA pack downloaded?};
    D -- Yes --> E[useCuda = true];
    E -- Sets useCuda --> F[Return {useCuda, useVulkan}];

    B -- Yes --> G[useCuda = false];
    C -- Yes --> G;
    D -- No --> G;

    G --> H{Is WHISPER_VULKAN_ENABLED 'false'?};
    H -- No --> I{Is 'vulkan' in WHISPER_GPU_FAILED?};
    I -- No --> J{Is Vulkan pack downloaded?};
    J -- Yes --> K[useVulkan = true];
    K -- Sets useVulkan --> F;

    H -- Yes --> L[useVulkan = false];
    I -- Yes --> L;
    J -- No --> L;

    L --> F;
```
**Sources:** [src/helpers/whisper.js:90-102](), [test/helpers/whisperGpuResolve.test.js:7-10]()

---

### Vulnerability Disclosure

OpenWhispr follows a coordinated disclosure policy. Security researchers are encouraged to report vulnerabilities privately rather than through public issues.

| Channel | Link/Address |
| :--- | :--- |
| **GitHub Private Reporting** | [Submit Advisory](https://github.com/OpenWhispr/openwhispr/security/advisories/new) |
| **Email** | security@openwhispr.com |
| **Response Time** | Acknowledgement within 48 hours; fix within 7 days for critical issues |

**Sources:** [SECURITY.md:10-19]()

---

### Security Model Summary

| Feature | Implementation |
| :--- | :--- |
| **Encryption Algorithm** | AES-256-GCM [src/helpers/secretCrypto.js:9]() |
| **Master Key Storage** | OS Keychain via `@napi-rs/keyring` [src/helpers/secretCrypto.js:60-71]() |
| **Fallback Storage** | Electron `safeStorage` [src/helpers/secretCrypto.js:114]() |
| **Token Persistence** | `auth-token.bin` (Encrypted, mode 0o600) [src/helpers/tokenStore.js:7](), [src/helpers/tokenStore.js:38]() |
| **Process Security** | Context Isolation & Sandbox [SECURITY.md:52-53]() |
| **Model Name Validation** | `WhisperManager.validateModelName()` [src/helpers/whisper.js:121-128]() |
| **GPU Backend Resolution** | `WhisperManager.resolveGpuStartOptions()` [src/helpers/whisper.js:90-102]() |

**Sources:** [src/helpers/secretCrypto.js:1-142](), [src/helpers/tokenStore.js:1-55](), [SECURITY.md:1-58](), [src/helpers/whisper.js:121-128](), [src/helpers/whisper.js:90-102]()

---

