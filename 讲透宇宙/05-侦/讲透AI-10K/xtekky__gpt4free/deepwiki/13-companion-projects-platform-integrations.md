<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 13 Companion Projects & Platform Integrations · fetched 2026-11-19 -->

# Companion Projects & Platform Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/unittest/test_lightpanda.py](etc/unittest/test_lightpanda.py)
- [g4f-go/README.md](g4f-go/README.md)
- [g4f-go/bundle.go](g4f-go/bundle.go)
- [g4f-go/go.mod](g4f-go/go.mod)
- [g4f-go/turn.go](g4f-go/turn.go)
- [g4f-go/turn_test.go](g4f-go/turn_test.go)
- [g4f-go/version.go](g4f-go/version.go)
- [g4f/providers.json](g4f/providers.json)
- [projects/discord-bot/.env.example](projects/discord-bot/.env.example)
- [projects/discord-bot/README.md](projects/discord-bot/README.md)
- [projects/discord-bot/bot.py](projects/discord-bot/bot.py)
- [projects/discord-bot/live_feed.py](projects/discord-bot/live_feed.py)

</details>



## Purpose and Scope

The `gpt4free` (g4f) ecosystem extends beyond a core Python library and HTTP API server [g4f-go/README.md:1-7] into a suite of standalone companion projects and platform integrations. These satellite projects facilitate native cross-platform execution, mobile wrappers, browser-based relay systems, chat platform bots, and WebRTC streaming tools. 

This page provides a high-level architectural overview of these companion projects. For deep technical details, implementation specifics, and configuration guides, refer to the individual child sections below:
- **[g4f-go Launcher](#13.1)** — Standalone Go binary, runtime bootstrapping, embedded Python management [g4f-go/README.md:1-31].
- **[Android App](#13.2)** — Chaquopy-based Android wrapper and WebView CDP integration.
- **[Browser Extension](#13.3)** — Side panel UI and background service worker for CDP relay.
- **[Discord Bot](#13.4)** — Discord bot implementation with MCP tool-calling and live feed [projects/discord-bot/bot.py:1-17].
- **[Remote Desktop](#13.5)** — WebRTC remote desktop, input bridging, and embedded STUN/TURN server [g4f-go/turn.go:1-10].

---

```mermaid
graph TD
    subgraph "Companion Ecosystem"
        GoLauncher["g4f-go Launcher\n(g4f-go/README.md)"]
        AndroidApp["Android App\n(Chaquopy Wrapper)"]
        BrowserExt["Browser Extension\n(CDP Relay)"]
        DiscordBot["Discord Bot\n(projects/discord-bot/bot.py)"]
        RemoteDesk["Remote Desktop\n(g4f-go/turn.go)"]
    end

    subgraph "Core GPT4Free Engine"
        Client["g4f.client\n(ClientFactory)"]
        APIServer["HTTP API Server\n(FastAPI / Flask)"]
        MCPServer["MCP Tool Manager\n(mcp_tools.py)"]
    end

    GoLauncher -->|Bootstraps & Runs| APIServer
    AndroidApp -->|Embeds Python & WebView| Client
    BrowserExt -->|Relays CDP Commands| APIServer
    DiscordBot -->|Uses AsyncClient & MCP| Client
    DiscordBot -->|Polls logs & members| APIServer
    RemoteDesk -->|Relays WebRTC via TURN| GoLauncher
```
*Figure 1: High-level architecture bridging companion projects to core GPT4Free entities.*

Sources: `g4f-go/README.md:1-31`, `projects/discord-bot/bot.py:1-102`, `g4f-go/turn.go:1-10`

---

## 13.1 g4f-go Launcher

The `g4f-go` utility is a lightweight Go standalone binary designed to launch `gpt4free` without requiring a pre-installed system Python runtime [g4f-go/README.md:1-7]. It manages platform-specific CPython bootstrapping, downloads and verifies runtimes on first execution [g4f-go/README.md:17-28], caches interpreter packages in user configuration directories, and exposes subcommands for running the API server, CLI clients, web GUI, and embedded infrastructure services [g4f-go/README.md:55-73].

Additionally, `g4f-go` bundles Python modules (such as `remote_desktop`) directly via `go:embed` [g4f-go/bundle.go:14-25], automatically resolves module dependencies [g4f-go/bundle.go:36-38], and embeds a high-performance STUN/TURN server using `pion/turn` to support WebRTC NAT traversal [g4f-go/turn.go:1-10].

For details, see [g4f-go Launcher](#13.1).

Sources: `g4f-go/README.md:1-73`, `g4f-go/bundle.go:14-38`, `g4f-go/turn.go:1-10`

---

## 13.2 Android App

The Android companion application wraps the core `gpt4free` capabilities inside a native mobile package. By employing Chaquopy to embed a Python execution environment directly within the Android APK, the app executes client requests locally or bridges them to remote instances. It integrates a customized WebView combined with Chrome DevTools Protocol (CDP) and proxy handlers to manage authentication flows, token capture, and provider interactions seamlessly on mobile hardware.

For details, see [Android App](#13.2).

Sources: `g4f-go/README.md:32-37`

---

## 13.3 Browser Extension

The browser extension provides a side panel user interface and a background service worker designed to bridge browser sessions directly with the local `g4f` API server. It captures session cookies, intercepts web requests, and leverages a Chrome DevTools Protocol (CDP) relay to authenticate against guarded AI service providers without manual HAR file extraction or cookie export steps.

For details, see [Browser Extension](#13.3).

Sources: `g4f-go/README.md:99-137`

---

## 13.4 Discord Bot

The Discord bot project (`projects/discord-bot/bot.py`) enables Discord servers to interact with AI models through slash commands such as `/ask` and `/chat` without requiring user API keys [projects/discord-bot/README.md:1-3]. It features per-user history management [projects/discord-bot/bot.py:103-104], in-place streaming edits for typing feedback [projects/discord-bot/README.md:13], and an autonomous MCP (Model Context Protocol) tool-calling loop where models execute web searches, scrapers, and image generation tasks [projects/discord-bot/bot.py:10-12].

The companion `LiveFeed` module (`projects/discord-bot/live_feed.py`) polls the API request logs and member events, pushing real-time activity embeddings—such as image thumbnails, tool executions, heavy token completions, server errors, and new user registrations—directly to a configured Discord channel [projects/discord-bot/live_feed.py:1-27].

For details, see [Discord Bot](#13.4).

---

```mermaid
graph TD
    subgraph "Discord Bot Subsystem"
        DiscordUser["Discord User\n(/ask or /chat)"] -->|Triggers command| BotScript["Bot Service\n(projects/discord-bot/bot.py)"]
        BotScript -->|Invokes AsyncClient| G4FClient["g4f.client.AsyncClient\n(ClientFactory)"]
        BotScript -->|Executes tools| MCPManager["MCPToolManager\n(mcp_tools.py)"]
        
        LiveFeedCog["LiveFeed Cog\n(projects/discord-bot/live_feed.py)"] -->|Polls logs & metrics| APIServer["g4f HTTP API Server\n(API_BASE/api/logs)"]
        LiveFeedCog -->|Posts embeds| DiscordChannel["Discord Channel\n(G4F_LIVE_FEED_CHANNEL)"]
    end
```
*Figure 2: Workflow linking Discord interactions and the LiveFeed telemetry loop.*

Sources: `projects/discord-bot/bot.py:1-102`, `projects/discord-bot/live_feed.py:1-27`, `projects/discord-bot/README.md:1-160`

---

## 13.5 Remote Desktop

The Remote Desktop companion project provides WebRTC-based screen streaming and remote control capabilities, packaged as a bundled Python module (`remote_desktop`) within the `g4f-go` binary [g4f-go/bundle.go:18-38]. It includes host and viewer JavaScript components, an input event bridge using libraries like `pynput` [g4f-go/bundle.go:36-38], and TURN REST API credential generation (`turn_credentials()`) that interoperates with the embedded Go STUN/TURN server (`g4f-go turn`) to bypass strict firewalls and NAT barriers [g4f-go/turn.go:1-10].

For details, see [Remote Desktop](#13.5).

Sources: `g4f-go/bundle.go:14-38`, `g4f-go/turn.go:1-10`

---

