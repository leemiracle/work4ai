<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 3 Pulse — The Life Dashboard & Unified Daemon · fetched 2026-11-19 -->

# Pulse — The Life Dashboard & Unified Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/Tools/PulseHealth.ts](LifeOS/Tools/PulseHealth.ts)
- [LifeOS/Tools/SeedPulse.ts](LifeOS/Tools/SeedPulse.ts)

</details>



Pulse is the central orchestration layer of the LifeOS platform, running as a single always-on Bun process on port `31337` [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:18-21](). It serves as the visible and reactive surface of the OS, providing the infrastructure for real-time observability, voice synthesis, cron execution, and cross-platform integrations [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:12-18](). While the core intelligence handles reasoning, Pulse handles the "living" runtime environment—monitoring events, speaking to the user, and serving the Life Dashboard [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:12-16]().

Pulse's health, template provenance, and section drift are audited by `PulseHealth.ts` [LifeOS/Tools/PulseHealth.ts:3-12](). The `SeedPulse.ts` tool seeds Pulse from the populated `USER` tree by executing core generators like `GenerateTelosSummary.ts` and `UpdateLifeosState.ts` [LifeOS/Tools/SeedPulse.ts:11-15]().

This is a parent page. For deep technical details, see the child pages:
- [Pulse Architecture & Modules](#3.1)
- [Life Dashboard — Observability & Routes](#3.2)
- [Voice System & DA Identity](#3.3)
- [Spinner, Status Line & UI Customization](#3.4)

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:12-21](), [LifeOS/Tools/PulseHealth.ts:3-12](), [LifeOS/Tools/SeedPulse.ts:11-15]()

---

## High-Level Role

Pulse acts as the bridge between the headless LifeOS core and the user's physical and digital environment, consolidating multiple disparate functions into a unified daemon [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:18-21](). Key functional domains include:
*   **Observability:** Captures and visualizes system events via the Next.js dashboard [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:18-18]().
*   **Voice:** Manages ElevenLabs TTS and audio playback via `VoiceServer/voice.ts` [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:34-34]().
*   **Integrations:** Monitors communication channels like iMessage and Siri endpoints [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:55-62]().
*   **Automation:** Executes scheduled cron jobs and manages background workers [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:31-36]().

### System Architecture Overview

The following diagram illustrates how user-space interactions in Natural Language Space map directly to the underlying `pulse.ts` daemon and its code entities in Code Entity Space.

**Diagram: Pulse Bridge Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["Show_me_my_health_stats"]
        VoiceCmd["Hey_DA_whats_my_schedule"]
        Event["System_Event_Task_Completed"]
    end

    subgraph "CodeEntitySpace"
        PulseUnified["pulse.ts_Port_31337"]
        
        subgraph "CoreLoopsAndModules"
            ObsMod["observability.ts"]
            VoiceMod["voice.ts"]
            MsgMod["imessage.ts"]
            CronMod["pulse.ts_Cron_Loop"]
            DA["Assistant_Module"]
        end

        subgraph "StorageAndOutput"
            JSONL["work-events.jsonl"]
            NextJS["NextJS_Dashboard"]
            Audio["Audio_Playback"]
        end
    end

    UserPrompt --> NextJS
    VoiceCmd --> VoiceMod
    Event --> ObsMod
    
    PulseUnified --> ObsMod
    PulseUnified --> VoiceMod
    PulseUnified --> MsgMod
    PulseUnified --> CronMod
    PulseUnified --> DA

    ObsMod --> JSONL
    ObsMod --> NextJS
    VoiceMod --> Audio
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:18-38]()

---

## Pulse Architecture & Modules

Pulse is built on a crash-isolated module architecture where each subsystem runs in its own independent loop [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:27-28](). It is managed as a persistent `launchd` service named `com.lifeos.pulse` [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:18-18](). Utilities such as `PulseHealth.ts` probe service health via endpoints like `/healthz` [LifeOS/Tools/PulseHealth.ts:116-124](), while `SeedPulse.ts` ensures derived runtime artifacts are correctly bootstrapped from `LIFEOS/TOOLS/` generators [LifeOS/Tools/SeedPulse.ts:51-61]().

For details on daemon internals, `PULSE.toml`, the `manage.sh` lifecycle, background service registries, and health probes, see [Pulse Architecture & Modules](#3.1).

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:27-65](), [LifeOS/Tools/PulseHealth.ts:116-124](), [LifeOS/Tools/SeedPulse.ts:51-61]()

---

## Life Dashboard — Observability & Routes

The Life Dashboard is a Next.js application providing real-time views of LifeOS operations [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:12-14](). It consumes data from `MEMORY/STATE/` and `MEMORY/OBSERVABILITY/` to render operational tabs [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:118-125]().

| Category | Key Routes | Purpose |
| :--- | :--- | :--- |
| **System** | `/algorithm`, `/bunker`, `/atlas`, `/doctor` | System internals, security, asset graphs, and health diagnostics [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:43-50](). |
| **Work** | `/agents`, `/content` | Active agent runs (Climbs) and content pipeline [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:110-114](). |
| **Knowledge** | `/knowledge`, `/books` | Graph-based memory and reading lists [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:46-46](). |
| **Sensory** | `/conduit`, `/synapse` | Daily records from Conduit and graded input [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:48-48](). |

For details on the dashboard routes, JSONL event pipeline, observability architecture, and remote sync, see [Life Dashboard — Observability & Routes](#3.2).

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:43-65](), [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:107-125]()

---

## Voice System & DA Identity

Pulse handles the vocal identity of the system using an ElevenLabs-powered TTS engine [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:34-34](). The DA identity is formalized via configuration files defining machine-readable traits and personality prose [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:37-37]().

The following diagram bridges natural language inputs and identity configurations to code entities in the voice and assistant subsystem.

**Diagram: DA Identity Instantiation**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NaturalVoicePrompt["Speak_Notification_Via_TTS"]
        IdentityIntents["Configure_DA_Personality"]
    end

    subgraph "CodeEntitySpace"
        MD["DA_IDENTITY.md"]
        YAML["YAML_Frontmatter"]
        Registry["Registry_YAML"]
        Module["Assistant_Module"]
        Voice["VoiceServer_voice_ts"]
        Heartbeat["Heartbeat_Loop"]
    end

    IdentityIntents --> MD
    IdentityIntents --> YAML
    MD --> Module
    YAML --> Registry
    Registry --> Module
    NaturalVoicePrompt --> Voice
    Module --> Voice
    Module --> Heartbeat
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:34-37]()

For details on ElevenLabs TTS configuration, pronunciation normalization, notifications, DICTATION, and the DA subsystem, see [Voice System & DA Identity](#3.3).

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseSystem.md:34-37]()

---

## UI Customization: Spinner & Status Line

LifeOS provides visual feedback through terminal tab states, custom status lines, and dynamic tooltips [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:29-65](). The system uses terminal features to change tab colors and icons based on the current Ascent State [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:39-48]().

*   **Tab States:** Paints tab backgrounds and updates icons based on execution state [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:39-48]().
*   **Tooltips & Metadata:** Renders metrics, climb charts, and lifecycle pills across dashboard components [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:39-58]().

For details on spinner verbs/icon/color assets, `LIFEOS_StatusLine.sh`, Pulse tooltips, and terminal tab states, see [Spinner, Status Line & UI Customization](#3.4).

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/Pulse/PulseMetadata.md:29-65]()

---

