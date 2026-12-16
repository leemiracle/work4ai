<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 5 Tool and Automation Plugins · fetched 2026-11-16 -->

# Tool and Automation Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camofox/camofox_client.py](camofox/camofox_client.py)
- [camofox/camofox_policy.py](camofox/camofox_policy.py)
- [camofox/camofox_tools.py](camofox/camofox_tools.py)
- [camofox/tests/test_camofox_cookies.py](camofox/tests/test_camofox_cookies.py)
- [camofox/tests/test_camofox_sessions.py](camofox/tests/test_camofox_sessions.py)
- [camofox/tests/test_camofox_tools.py](camofox/tests/test_camofox_tools.py)
- [homeassistant/README.md](homeassistant/README.md)
- [homeassistant/plugin.yaml](homeassistant/plugin.yaml)
- [homeassistant/tests/test_homeassistant_tools.py](homeassistant/tests/test_homeassistant_tools.py)
- [homeassistant/tools.py](homeassistant/tools.py)
- [spotify/spotify_tools.py](spotify/spotify_tools.py)
- [spotify/tests/test_spotify_play.py](spotify/tests/test_spotify_play.py)
- [spotify/tests/test_spotify_playlists.py](spotify/tests/test_spotify_playlists.py)

</details>



This page provides a high-level overview of plugins that equip Hermes Agent with operational toolsets and automation integrations: browser automation (Camofox), smart home control (Home Assistant), media playback (Spotify), and advanced security scanning/reverse engineering (REA and Snyk).

As a parent page, this section summarizes the architectural role of each automation plugin. For in-depth technical details, schema definitions, and implementation specifics, refer to the individual child pages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Agent Request"] --> B["Browse a web page"]
        A --> C["Turn on living room lights"]
        A --> D["Play a Spotify track"]
    end

    subgraph "Code Entity Space"
        B -->|Invokes| E["camofox_tools.py:browser_navigate()"]
        C -->|Invokes| F["homeassistant/tools.py:_handle_call_service()"]
        D -->|Invokes| G["spotify_spotify_tools.py:_handle_spotify_playback()"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none

    Sources: [camofox/camofox_tools.py:151-157](), [homeassistant/tools.py:3-5](), [spotify/spotify_tools.py:1-6]()
```

---

## 5.1 Camofox Browser Automation

The Camofox plugin integrates browser-based automation tools into Hermes using a self-hosted Node.js server wrapping Camoufox (a Firefox fork with fingerprint spoofing). It exposes standard browsing primitives (`browser_*`) mapped through a REST interface [camofox/camofox_tools.py:1-5, camofox/camofox_client.py:1-6].

For details, see [Camofox Browser Automation](#5.1).

Sources: [camofox/camofox_tools.py:1-5](), [camofox/camofox_client.py:1-6]()

---

## 5.2 Home Assistant

The Home Assistant plugin provides smart home control through both a gateway platform adapter and a REST API toolset (`ha_list_entities`, `ha_get_state`, `ha_list_services`, `ha_call_service`) [homeassistant/tools.py:1-19, homeassistant/plugin.yaml:1-21]. It supports event-bus subscription, WebSocket area registry integration, and robust operator allow/deny list filters [homeassistant/tools.py:70-111, homeassistant/plugin.yaml:1-15].

For details, see [Home Assistant](#5.2).

Sources: [homeassistant/tools.py:1-19](), [homeassistant/plugin.yaml:1-21]()

---

## 5.3 Spotify

The Spotify plugin equips Hermes with media control tools via a Web API wrapper (`spotify_client.py`) and a set of seven `spotify_*` tools managed in `spotify_tools.py` [spotify/spotify_tools.py:1-6]. It features Loopback PKCE authentication (`spotify_auth.py`) and command-line support through the Hermes CLI [spotify/spotify_tools.py:1-17].

For details, see [Spotify](#5.3).

Sources: [spotify/spotify_tools.py:1-6]()

---

## 5.4 REA and Snyk Security Skills

This category groups Model Context Protocol (MCP) server packages combined with operational skill sets designed for security scanning and reverse engineering tasks. This includes plugins like `reverse-engineer-anything`, `crash-triage`, and Snyk-based vulnerability auditing.

For details, see [REA and Snyk Security Skills](#5.4).

---

```mermaid
graph TD
    subgraph "Automation Plugins Ecosystem"
        P1["camofox"] -->|Provides| T1["browser_* tools"]
        P2["homeassistant"] -->|Provides| T2["ha_* tools & gateway"]
        P3["spotify"] -->|Provides| T3["spotify_* tools"]
        P4["security-skills"] -->|Provides| T4["MCP Server & Skills"]
    end

    style P1 fill:none
    style P2 fill:none
    style P3 fill:none
    style P4 fill:none
    style T1 fill:none
    style T2 fill:none
    style T3 fill:none
    style T4 fill:none

    Sources: [camofox/camofox_tools.py:1-5](), [homeassistant/plugin.yaml:1-22](), [spotify/spotify_tools.py:1-6]()
```

---

