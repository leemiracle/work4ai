<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 10 Error Handling, Logging and Testing · fetched 2026-11-17 -->

# Error Handling, Logging and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/engines/builtinEngine.ts](main/helpers/engines/builtinEngine.ts)
- [main/helpers/logger.ts](main/helpers/logger.ts)
- [main/helpers/subtitleSegmentation.ts](main/helpers/subtitleSegmentation.ts)
- [main/service/asr/elevenlabsUtils.ts](main/service/asr/elevenlabsUtils.ts)
- [renderer/components/LogDialog.tsx](renderer/components/LogDialog.tsx)
- [scripts/longgap/run-outcomes.ts](scripts/longgap/run-outcomes.ts)
- [scripts/longgap/run.ts](scripts/longgap/run.ts)
- [scripts/test-engine-units.ts](scripts/test-engine-units.ts)

</details>



SmartSub (妙幕) provides a robust diagnostic and quality assurance framework spanning runtime error handling, structured file logging, credential sanitization, diagnostic UI dialogs, and comprehensive test harnesses. This parent page provides a high-level overview of application diagnostics and quality assurance.

```mermaid
flowchart TD
    subgraph "Diagnostics & Logging"
        A["main/helpers/logger.ts"] --> B["Log Storage & Rotation"]
        A --> C["Credential Sanitization"]
        D["renderer/components/LogDialog.tsx"] --> E["IPC Log Queries"]
    end

    subgraph "Quality Assurance & Testing"
        F["scripts/test-engine-units.ts"] --> G["Engine Unit Harnesses"]
        H["scripts/longgap/run-outcomes.ts"] --> I["Real-device Long-gap Tests"]
    end

    A -->|"IPC newLog"| D
    G & I -->|"Regression Guard"| J["Engine & Pipeline Validation"]
```
Sources: [main/helpers/logger.ts:1-29](), [renderer/components/LogDialog.tsx:41-130](), [scripts/test-engine-units.ts:1-13]()

## 10.1 Logging and Diagnostics

The logging subsystem captures runtime events, warnings, and errors across the main and background processes, formatting them into sanitized log records. The core logging utility is implemented in `logMessage` within `main/helpers/logger.ts`, which ensures that sensitive information such as API credentials and tokens are scrubbed via `sanitizeLogMessage` before being persisted to disk or broadcasted to renderer windows via IPC (`newLog`) [main/helpers/logger.ts:1-29]().

Users can inspect historical and real-time logs directly within the application using the log viewer dialog (`renderer/components/LogDialog.tsx`), which supports date filtering, severity selection, log copying, and log clearing [renderer/components/LogDialog.tsx:41-130](). 

For details on log storage, rotation, credential sanitization, and user-facing error messaging, see [Logging and Diagnostics](#10.1).

Sources: [main/helpers/logger.ts:1-29](), [renderer/components/LogDialog.tsx:41-130]()

## 10.2 Test and Script Infrastructure

Quality assurance in SmartSub relies on a suite of unit tests, standalone verification harnesses, and script-based regression checks located under `scripts/`. These include pure-logic test suites like `scripts/test-engine-units.ts` that validate transcription parameter mappings, time formatting, VAD settings, protocol support, and subtitle segmentation rules without requiring Electron or native model dependencies [scripts/test-engine-units.ts:1-13]().

Additionally, specialized diagnostic harnesses such as `scripts/longgap/run-outcomes.ts` provide real-device benchmarking for subtitle outcome presets under long audio gaps and complex background noise conditions [scripts/longgap/run-outcomes.ts:1-35](). 

For details on unit harnesses, renderer test suites, end-to-end `.mjs` scripts, and CI checks, see [Test and Script Infrastructure](#10.2).

Sources: [scripts/test-engine-units.ts:1-13](), [scripts/longgap/run-outcomes.ts:1-35]()

---

