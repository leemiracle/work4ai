<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 9 Bot and IM Relay · fetched 2026-11-19 -->

# Bot and IM Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/verify-packaged-app.cjs](build/verify-packaged-app.cjs)
- [electron-builder.json](electron-builder.json)
- [packages/core/src/agents/bot-gateway/env.ts](packages/core/src/agents/bot-gateway/env.ts)
- [packages/core/src/agents/bot-gateway/qr-login-service.ts](packages/core/src/agents/bot-gateway/qr-login-service.ts)
- [packages/core/src/agents/bot-gateway/sdk-import.ts](packages/core/src/agents/bot-gateway/sdk-import.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/gateway/runtime-change.ts](packages/core/src/gateway/runtime-change.ts)
- [packages/core/test/unit/agents/bot-gateway-env.test.mjs](packages/core/test/unit/agents/bot-gateway-env.test.mjs)
- [packages/ui/src/pages/home/components/settings.tsx](packages/ui/src/pages/home/components/settings.tsx)
- [packages/ui/src/pages/home/shared/config.ts](packages/ui/src/pages/home/shared/config.ts)

</details>



The Bot and IM Relay subsystem enables Claude Code Router (CCR) to bridge local AI agent sessions with various Instant Messaging (IM) platforms, providing real-time mobile notifications and session handoffs when the desktop becomes idle [packages/core/src/agents/bot-gateway/env.ts:10-77]().

This is a parent page. For deep technical details, see the child pages:
- [Bot Gateway Overview](#9.1) — BotGatewaySavedConfig, forward/handoff modes, bot-gateway env system, SDK import, QR login service, and binding bots to agent profiles.
- [Platform Setup Guides](#9.2) — Per-platform setup: Slack, Discord, Telegram, LINE, Weixin/iLink, WeCom, Feishu, and DingTalk — tokens, scopes, callback URLs, and CCR field mappings.

---

## System Overview

The Bot Gateway operates as an orchestration layer that translates CCR configuration into environment variables and runtime supervision parameters for agent processes [packages/core/src/agents/bot-gateway/env.ts:10-84](). It integrates with `@the-next-ai/bot-gateway-sdk` to connect to external chat services [packages/core/src/agents/bot-gateway/sdk-import.ts:4-21]().

**Diagram: Bot Gateway Process Bridge**

```mermaid
graph TD
    subgraph "CCR Core Config"
        AppConfig["AppConfig"] --> BotCfg["botGateway (default-config.ts)"]
        BotCfg --> SavedCfg["BotGatewaySavedConfig"]
    end

    subgraph "Environment Injection [env.ts]"
        SavedCfg --> ProfileEnv["botGatewayProfileEnv()"]
        ProfileEnv --> SDKImport["botGatewaySdkImportSpecifier()"]
    end

    subgraph "Runtime & IM Platforms"
        SDKImport --> AgentRuntime["Agent Process (Claude Code / Codex)"]
        AgentRuntime --> IM["IM Platforms (Slack, Discord, Weixin)"]
    end
```

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:10-84]()
- [packages/core/src/config/default-config.ts:56-92]()
- [packages/core/src/agents/bot-gateway/sdk-import.ts:4-21]()

---

## Bot Gateway Overview

The Bot Gateway allows users to mirror agent output or switch interaction modes dynamically. Key capabilities include:

*   **Forwarding Modes**: `forwardAllAgentMessages` dictates whether all agent logs and turns are mirrored to the IM platform [packages/core/src/agents/bot-gateway/env.ts:38-38]().
*   **Handoff Configuration**: The `handoff` subsystem tracks user inactivity, screen locking, and wireless targets (`phoneBluetoothTargets`, `phoneWifiTargets`) to trigger session handoff [packages/core/src/agents/bot-gateway/env.ts:16-23]() [packages/core/src/agents/bot-gateway/env.ts:56-61]().
*   **QR Login Services**: For platforms like Weixin (`weixin-ilink`), `startBotGatewayQrLogin` and `waitBotGatewayQrLogin` manage headless QR session generation and polling [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-165]().

For details, see [Bot Gateway Overview](#9.1).

**Diagram: QR Login and SDK Lifecycle**

```mermaid
graph TD
    subgraph "QR Login Service [qr-login-service.ts]"
        Start["startBotGatewayQrLogin()"] --> Client["createQrClient()"]
        Client --> Health["client.health()"]
        Health --> QRStart["auth.qr.start"]
        QRStart --> Wait["waitBotGatewayQrLogin()"]
    end

    subgraph "SDK Runtime"
        Client --> SDKMod["loadBotGatewaySdk()"]
        SDKMod --> Stdio["materializeBotGatewayStdioRunnerPath()"]
    end
```

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:16-61]()
- [packages/core/src/agents/bot-gateway/qr-login-service.ts:49-198]()

---

## Platform Setup Guides

CCR supports multiple IM platforms, mapping each to specific authentication types (such as `token`, `app_secret`, or `qr_login`) and default transports (`websocket`, `socket`, or `stdio`) [packages/core/src/agents/bot-gateway/env.ts:28-55]() [packages/core/src/agents/bot-gateway/qr-login-service.ts:131-145](). 

Platform integrations are configured via `botConfigs` in the application state and matched against agent profiles [packages/core/src/config/default-config.ts:55-55]() [packages/core/src/agents/bot-gateway/env.ts:93-109]().

For detailed configuration instructions and credential mapping per platform, see [Platform Setup Guides](#9.2).

**Sources:**
- [packages/core/src/agents/bot-gateway/env.ts:93-109]()
- [packages/core/src/config/default-config.ts:55-92]()

---

## Child Pages

- [Bot Gateway Overview](#9.1) — Detailed architecture of the relay system, including idle detection and the `bot-gateway-env` logic.
- [Platform Setup Guides](#9.2) — Step-by-step instructions for Slack, Discord, Telegram, LINE, Weixin/iLink, WeCom, Feishu, and DingTalk.

---

