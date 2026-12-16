<!-- source: DeepWiki mcp.deepwiki.com · repo OpenWhispr/openwhispr · page 9 Integrations and External APIs · fetched 2026-11-25 -->

# Integrations and External APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/IntegrationsView.tsx](src/components/IntegrationsView.tsx)
- [src/components/UpcomingMeetings.tsx](src/components/UpcomingMeetings.tsx)
- [src/utils/dateFormatting.ts](src/utils/dateFormatting.ts)
- [test/helpers/dateGroupFormatting.test.js](test/helpers/dateGroupFormatting.test.js)
- [test/utils/dateFormatting.test.js](test/utils/dateFormatting.test.js)

</details>



OpenWhispr provides a robust set of interfaces for extending its core transcription and reasoning capabilities beyond the desktop application. This includes a local-first **Model Context Protocol (MCP)** server, a comprehensive **Command Line Interface (CLI)** for programmatic access, and native **Google Calendar**, **Microsoft Calendar**, and **Apple Calendar** integrations for automated meeting detection.

### System Overview
The integration layer bridges the gap between the desktop environment and external workflows. While the primary UI handles user interaction, the background managers handle OAuth flows, local HTTP bridges, and secure API key storage.

| Integration | Primary Code Entity | Purpose |
| :--- | :--- | :--- |
| **CLI** | `cliBridge.js` | Loopback HTTP bridge for programmatic control. |
| **MCP** | `McpIntegrationCard.tsx` | UI for exposing notes/context to external AI agents. |
| **Calendar** | `GoogleCalendarManager`, `MicrosoftCalendarManager`, `AppleCalendarManager` | Meeting detection and metadata enrichment. |
| **API Keys** | `ApiKeysSection.tsx` | Secure management of external provider keys. |
| **Local LLM** | `llamaServer.js` | Local inference server for reasoning tasks. |

Sources: [src/components/IntegrationsView.tsx:1-22](), [src/components/IntegrationsView.tsx:121-162](), [src/helpers/cliBridge.js:82-90](), [src/helpers/llamaServer.js:22-34]()

---

## 9.1 CLI and Programmatic Access
OpenWhispr includes a dedicated CLI package (`@openwhispr/cli`) that communicates with the running desktop application via a loopback HTTP bridge defined in `cliBridge.js`. This allows developers to script transcriptions, manage notes, and trigger agent skills from the terminal or external scripts.

**Key Features:**
*   **Loopback Bridge:** The `CliBridge` class starts an HTTP server on a port in the range `8200-8219` [src/helpers/cliBridge.js:9-10](). It uses a timing-safe token-based authentication mechanism [src/helpers/cliBridge.js:169-177]().
*   **Backend Auto-Detection:** The CLI can target either the `local` desktop app (via the bridge file at `~/.openwhispr/cli-bridge.json`) or the `remote` cloud API [agent-skills/openwhispr-cli/SKILL.md:18-34]().
*   **Command Reference:** Comprehensive support for `notes`, `folders`, `transcriptions`, and `auth` management [agent-skills/openwhispr-cli/SKILL.md:91-140]().

For detailed command references and setup instructions, see **[CLI and Programmatic Access](#9.1)**.

Sources: [src/helpers/cliBridge.js:18-27](), [src/helpers/cliBridge.js:134-150](), [agent-skills/openwhispr-cli/SKILL.md:1-60]()

---

## 9.2 Calendar Integrations and MCP
OpenWhispr integrates deeply with productivity tools to provide context-aware assistance.

### Calendar Integrations
The `IntegrationsView` component [src/components/IntegrationsView.tsx:161-161]() manages connections to Google, Microsoft, and Apple calendar accounts. The integration flow for these services typically involves:
*   **OAuth Flows:** Initiating OAuth for Google (`gcalStartOAuth`) and Microsoft (`mcalStartOAuth`) calendars via `window.electronAPI` [src/components/IntegrationsView.tsx:200-201](). Apple Calendar integration involves requesting system permissions [src/components/IntegrationsView.tsx:209-210]().
*   **Account Management:** Displaying connected accounts and allowing disconnection [src/components/IntegrationsView.tsx:113-132]().
*   **Primary-Only Filtering:** Option to only show events from primary calendars [src/components/IntegrationsView.tsx:136-140]().
*   **Upcoming Meetings UI:** The `UpcomingMeetings` component [src/components/UpcomingMeetings.tsx:14-19]() displays events, parses attendees [src/components/UpcomingMeetings.tsx:29-37](), and detects meeting join URLs [src/components/UpcomingMeetings.tsx:11-11]().
*   **Reminder Scheduler:** A background process schedules reminders for upcoming meetings.

### Model Context Protocol (MCP)
The application acts as an MCP server, allowing external AI tools (like Claude Desktop) to securely access local OpenWhispr notes. This is configured via the `McpIntegrationCard` [src/components/IntegrationsView.tsx:23](). It enables external agents to use OpenWhispr as a knowledge base.

For OAuth flow details, calendar manager specifics, and MCP configuration, see **[Calendar Integrations and MCP](#9.2)**.

Sources: [src/components/IntegrationsView.tsx:161-184](), [src/components/IntegrationsView.tsx:200-210](), [src/components/UpcomingMeetings.tsx:14-19](), [src/components/UpcomingMeetings.tsx:29-37](), [src/components/UpcomingMeetings.tsx:11-11]()

---

## Local Inference and External APIs
OpenWhispr supports both cloud-based and local AI reasoning. Local reasoning is powered by `llama-server` [src/helpers/llamaServer.js:22](), which is managed by the `LlamaServerManager`.

**Local Reasoning Architecture**
```mermaid
graph LR
    subgraph "Reasoning Layer"
        LRS["LocalReasoningService"]
        MMB["modelManagerBridge.js"]
        LSM["LlamaServerManager"]
    end

    subgraph "Native Binaries"
        LSB["llama-server"]
    end

    LRS -- "runInference" --> MMB
    MMB -- "start/manage" --> LSM
    LSM -- "spawn" --> LSB
    LSB -- "HTTP/OpenAI API" --> LRS
```
Sources: [src/services/localReasoningBridge.js:4-17](), [src/helpers/modelManagerBridge.js:37-43](), [src/helpers/llamaServer.js:217-226]()

---

## API Key Management and Security
The `ApiKeysSection` provides a UI for managing credentials for external providers such as OpenAI, Anthropic, and Groq [src/components/IntegrationsView.tsx:21](). 

### Code-to-System Mapping: Integration Flow
The following diagram illustrates how the frontend components interact with backend managers to handle external integrations and local servers.

**Integration Architecture**
```mermaid
graph TD
    subgraph "Renderer Process (React UI)"
        IV["IntegrationsView.tsx"]
        AKS["ApiKeysSection.tsx"]
        CIC["CliIntegrationCard.tsx"]
        UM["UpcomingMeetings.tsx"]
    end

    subgraph "Main Process (Node.js Runtime)"
        CB["CliBridge (cliBridge.js)"]
        WSM["WhisperServerManager"]
        LSM["LlamaServerManager"]
        GCM["GoogleCalendarManager"]
        MCM["MicrosoftCalendarManager"]
        ACM["AppleCalendarManager"]
    end

    IV -- "gcalStartOAuth" --> GCM
    IV -- "mcalStartOAuth" --> MCM
    IV -- "requestAppleCalendarAccess" --> ACM
    AKS -- "IPC: setApiKey" --> SC["Secure Storage"]
    CIC -- "Bridge Status" --> CB
    UM -- "IPC: joinCalendarMeeting" --> GCM
    UM -- "IPC: joinCalendarMeeting" --> MCM
    UM -- "IPC: joinCalendarMeeting" --> ACM
    
    CB -- "Loopback: 8200" --> CLI["@openwhispr/cli"]
    WSM -- "Spawn: 8178" --> WSB["whisper-server binary"]
    LSM -- "Spawn: 8200" --> LSB["llama-server binary"]
```
Sources: [src/components/IntegrationsView.tsx:21](), [src/components/IntegrationsView.tsx:200-210](), [src/helpers/cliBridge.js:92-104](), [src/helpers/whisperServer.js:15-16](), [src/helpers/llamaServer.js:12-13](), [src/components/UpcomingMeetings.tsx:170-171]()

---

## Network Requirements
OpenWhispr maintains a strict network policy for external integrations:
*   **OAuth:** `accounts.google.com` for Google Calendar [src/components/IntegrationsView.tsx:200]() and `login.microsoftonline.com` for Microsoft Calendar [src/components/IntegrationsView.tsx:201]().
*   **Documentation:** External API documentation is linked via `https://docs.openwhispr.com/api/overview` [src/components/IntegrationsView.tsx:28]().
*   **Local Ports:** The application reserves port ranges for local services:
    *   **Whisper Server:** `8178-8199` [src/helpers/whisperServer.js:15-16]().
    *   **Llama Server:** `8200-8220` [src/helpers/llamaServer.js:12-13]().
    *   **CLI Bridge:** `8200-8219` [src/helpers/cliBridge.js:9-10]().

Sources: [src/components/IntegrationsView.tsx:28](), [src/components/IntegrationsView.tsx:200-201](), [src/helpers/whisperServer.js:15-16](), [src/helpers/llamaServer.js:12-13](), [src/helpers/cliBridge.js:9-10]()

---

