<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 7 Messaging Channel Plugins · fetched 2026-11-22 -->

# Messaging Channel Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [external_plugins/discord/.claude-plugin/plugin.json](external_plugins/discord/.claude-plugin/plugin.json)
- [external_plugins/discord/README.md](external_plugins/discord/README.md)
- [external_plugins/discord/server.ts](external_plugins/discord/server.ts)
- [external_plugins/telegram/.claude-plugin/plugin.json](external_plugins/telegram/.claude-plugin/plugin.json)
- [external_plugins/telegram/README.md](external_plugins/telegram/README.md)
- [external_plugins/telegram/server.ts](external_plugins/telegram/server.ts)

</details>



## Purpose and scope

Messaging channel plugins connect a running Claude Code session to external chat platforms. Telegram and Discord are documented as MCP-server bridges: they forward incoming messages to Claude and expose tools for replying and other platform actions. [external_plugins/telegram/README.md:3-5](), [external_plugins/discord/README.md:3-5]()

This parent page summarizes the channel options and how they fit together. For implementation details, see the child pages: [Channel Architecture and Access Control](#7.1), [Telegram Channel Plugin](#7.2), [Discord Channel Plugin](#7.3), [iMessage Channel Plugin](#7.4), and [fakechat (Local Testing Channel)](#7.5).

Sources: [external_plugins/telegram/README.md:3-5](), [external_plugins/discord/README.md:3-5]()

## Channel Architecture and Access Control

The Telegram and Discord plugins run as MCP servers and require Claude Code to be launched with the `--channels` flag. Both document pairing and allowlist policies, with per-channel state stored in `access.json`. [external_plugins/telegram/README.md:42-55](), [external_plugins/discord/README.md:63-76](), [external_plugins/telegram/server.ts:27-31](), [external_plugins/discord/server.ts:39-42]()

The servers define a default `dmPolicy` of `pairing`, along with `allowFrom`, `groups`, and `pending` fields. The plugin READMEs direct users to channel-specific access skills for pairing and policy management. For the shared contract and security details, see [Channel Architecture and Access Control](#7.1). [external_plugins/telegram/server.ts:111-135](), [external_plugins/discord/server.ts:107-132](), [external_plugins/telegram/README.md:50-68](), [external_plugins/discord/README.md:71-89]()

Sources: [external_plugins/telegram/README.md:42-68](), [external_plugins/telegram/server.ts:27-31](), [external_plugins/telegram/server.ts:111-135](), [external_plugins/discord/README.md:63-89](), [external_plugins/discord/server.ts:39-42](), [external_plugins/discord/server.ts:107-132]()

### Natural Language to Code Entity Mapping: Access Control

This diagram connects the access-control concepts described in the plugin documentation to the corresponding server-side fields and types. [external_plugins/telegram/server.ts:98-135](), [external_plugins/discord/server.ts:94-132]()

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pairing["Pairing"]
        Allowlist["Allowlist"]
        Policy["DM policy"]
        GroupAccess["Group access"]
    end

    subgraph "Code Entity Space"
        PendingEntry["PendingEntry"]
        AllowFrom["allowFrom"]
        DmPolicy["dmPolicy"]
        GroupPolicy["GroupPolicy"]
        Groups["groups"]
        Pairing --> PendingEntry
        Allowlist --> AllowFrom
        Policy --> DmPolicy
        GroupAccess --> GroupPolicy
        GroupPolicy --> Groups
    end
```

Sources: [external_plugins/telegram/server.ts:98-135](), [external_plugins/discord/server.ts:94-132]()

### Natural Language to Code Entity Mapping: Channel State

Both servers derive channel state paths from a state directory and define paths for `access.json`, `.env`, and `inbox`. Telegram additionally defines a `bot.pid` path. [external_plugins/telegram/server.ts:27-31](), [external_plugins/telegram/server.ts:55-56](), [external_plugins/discord/server.ts:39-42](), [external_plugins/discord/server.ts:66-66]()

```mermaid
graph LR
    subgraph "Natural Language Space"
        Credentials["Bot credentials"]
        AccessState["Access policies"]
        InboundFiles["Inbound files"]
        Poller["Telegram poller process"]
    end

    subgraph "Code Entity Space"
        TelegramEnv["telegram/.env"]
        TelegramAccess["telegram/access.json"]
        TelegramInbox["telegram/inbox"]
        BotPid["telegram/bot.pid"]
        DiscordEnv["discord/.env"]
        DiscordAccess["discord/access.json"]
        DiscordInbox["discord/inbox"]
    end

    Credentials --> TelegramEnv
    Credentials --> DiscordEnv
    AccessState --> TelegramAccess
    AccessState --> DiscordAccess
    InboundFiles --> TelegramInbox
    InboundFiles --> DiscordInbox
    Poller --> BotPid
```

Sources: [external_plugins/telegram/server.ts:27-31](), [external_plugins/telegram/server.ts:55-56](), [external_plugins/discord/server.ts:39-42](), [external_plugins/discord/server.ts:66-66]()

## Telegram Channel Plugin

Telegram uses `grammy` in its server and documents support for direct messages and groups. Its setup guide covers bot configuration, launching with `--channels`, and pairing through `/telegram:access`. [external_plugins/telegram/server.ts:19-19](), [external_plugins/telegram/server.ts:3-7](), [external_plugins/telegram/README.md:14-64]()

The plugin exposes `reply`, `react`, and `edit_message`. Its README also describes outbound message chunking and attachments; Telegram’s Bot API does not provide history or search. For details, see [Telegram Channel Plugin](#7.2). [external_plugins/telegram/README.md:72-98]()

Sources: [external_plugins/telegram/server.ts:3-7](), [external_plugins/telegram/server.ts:19-19](), [external_plugins/telegram/README.md:14-64](), [external_plugins/telegram/README.md:72-98]()

## Discord Channel Plugin

Discord uses `discord.js` and requires the bot’s Message Content Intent for message content to be available. Its setup guide covers bot configuration, launching with `--channels`, and pairing through `/discord:access`. [external_plugins/discord/server.ts:20-33](), [external_plugins/discord/README.md:14-24](), [external_plugins/discord/README.md:63-79]()

The plugin exposes tools for replying, reacting, editing messages, fetching recent messages, and downloading attachments; its README also documents guild-channel setup. For details, see [Discord Channel Plugin](#7.3). [external_plugins/discord/README.md:91-101]()

Sources: [external_plugins/discord/server.ts:20-33](), [external_plugins/discord/README.md:14-24](), [external_plugins/discord/README.md:63-79](), [external_plugins/discord/README.md:91-101]()

## iMessage Channel Plugin

The iMessage channel is covered by its child page. For its platform requirements, message handling, and security details, see [iMessage Channel Plugin](#7.4).

Sources: No iMessage implementation files were included in the provided source excerpts.

## fakechat (Local Testing Channel)

The local testing channel is covered by its child page. For its implementation and testing workflow, see [fakechat (Local Testing Channel)](#7.5).

Sources: No fakechat implementation files were included in the provided source excerpts.

## Channel Plugin Comparison

| Channel | Integration and documented capabilities |
|---|---|
| Telegram | MCP server using `grammy`; exposes reply, reaction, and edit tools. The Bot API provides no history or search. [external_plugins/telegram/server.ts:12-19](), [external_plugins/telegram/README.md:72-98]() |
| Discord | MCP server using `discord.js`; exposes reply, reaction, edit, recent-message fetch, and attachment-download tools. [external_plugins/discord/server.ts:13-18](), [external_plugins/discord/server.ts:20-33](), [external_plugins/discord/README.md:91-101]() |
| iMessage | See [iMessage Channel Plugin](#7.4). |
| fakechat | See [fakechat (Local Testing Channel)](#7.5). |

Sources: [external_plugins/telegram/server.ts:12-19](), [external_plugins/telegram/README.md:72-98](), [external_plugins/discord/server.ts:13-33](), [external_plugins/discord/README.md:91-101](), no iMessage or fakechat implementation files were included in the provided source excerpts.

---

