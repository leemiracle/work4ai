<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 4 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[chromium].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[firefox].png)
- [e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png](e2e_playwright/__snapshots__/linux/custom_theme_test/custom_themed_app[webkit].png)
- [e2e_playwright/theming/custom_theme_test.py](e2e_playwright/theming/custom_theme_test.py)
- [frontend/lib/src/theme/utils.test.ts](frontend/lib/src/theme/utils.test.ts)
- [frontend/lib/src/theme/utils.ts](frontend/lib/src/theme/utils.ts)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-packaged-components.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-state-sync.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-theme-css-variables.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/ccv2-troubleshooting.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/cli.md)
- [lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md](lib/streamlit/.agents/skills/developing-with-streamlit/references/code-organization.md)
- [lib/streamlit/config.py](lib/streamlit/config.py)
- [lib/streamlit/config_option.py](lib/streamlit/config_option.py)
- [lib/streamlit/config_util.py](lib/streamlit/config_util.py)
- [lib/streamlit/runtime/app_session.py](lib/streamlit/runtime/app_session.py)
- [lib/streamlit/runtime/credentials.py](lib/streamlit/runtime/credentials.py)
- [lib/streamlit/util.py](lib/streamlit/util.py)
- [lib/streamlit/web/bootstrap.py](lib/streamlit/web/bootstrap.py)
- [lib/streamlit/web/cli.py](lib/streamlit/web/cli.py)
- [lib/tests/streamlit/config_option_test.py](lib/tests/streamlit/config_option_test.py)
- [lib/tests/streamlit/config_test.py](lib/tests/streamlit/config_test.py)
- [lib/tests/streamlit/config_util_test.py](lib/tests/streamlit/config_util_test.py)
- [lib/tests/streamlit/proto_compatibility_test.py](lib/tests/streamlit/proto_compatibility_test.py)
- [lib/tests/streamlit/runtime/app_session_test.py](lib/tests/streamlit/runtime/app_session_test.py)
- [lib/tests/streamlit/runtime/credentials_test.py](lib/tests/streamlit/runtime/credentials_test.py)
- [lib/tests/streamlit/util_test.py](lib/tests/streamlit/util_test.py)
- [lib/tests/streamlit/web/bootstrap_test.py](lib/tests/streamlit/web/bootstrap_test.py)
- [lib/tests/streamlit/web/cli_test.py](lib/tests/streamlit/web/cli_test.py)
- [proto/streamlit/proto/NewSession.proto](proto/streamlit/proto/NewSession.proto)

</details>



The Configuration System manages all settings that control Streamlit's behavior, ranging from server and network configuration to visual theme customization. The system provides a hierarchical approach to configuration management supporting multiple input sources, validation, precedence resolution, and runtime modifications.

For detailed technical dives into specific subsystems, see the following child pages:
- [ConfigOption & Configuration Sources](#4.1) — ConfigOption architecture, CLI flags, environment variables, config.toml precedence, config_util helpers, and validation.
- [Theming System](#4.2) — CustomThemeConfig, theme inheritance, createEmotionTheme, theme primitives, sidebar theming, and theming E2E snapshots.

## Configuration Architecture Overview

Configuration settings are represented as `ConfigOption` instances stored within the global `_config_options` dictionary defined in `lib/streamlit/config.py` [lib/streamlit/config.py:38-60](). The system loads defaults from templates, overlays configuration files (`config.toml`), processes environment variables and command-line flags, and exposes options via internal and external APIs.

### Architecture and Code Entities

```mermaid
graph TD
    "ConfigSources"["Configuration Sources"] -->|"Defaults"| "ConfigOptionTemplate"["_config_options_template<br/>lib/streamlit/config.py"]
    "ConfigSources" -->|"TOML Files"| "ParseToml"["_update_config_with_toml()<br/>lib/streamlit/config.py"]
    "ConfigSources" -->|"CLI Flags"| "CliParser"["configurator_options<br/>lib/streamlit/web/cli.py"]
    "ConfigSources" -->|"Runtime API"| "SetUserOption"["set_user_option()<br/>lib/streamlit/config.py"]
    
    "ConfigOptionTemplate" --> "Clone"["Deep Copy"]
    "Clone" --> "ConfigOptions"["_config_options<br/>lib/streamlit/config.py"]
    
    "ParseToml" --> "SetOption"["set_option()<br/>lib/streamlit/config.py"]
    "CliParser" --> "SetOption"
    "SetUserOption" --> "SetOption"
    
    "SetOption" --> "ConfigOptions"
    "ConfigOptions" --> "GetOption"["get_option()<br/>lib/streamlit/config.py"]
    "GetOption" --> "AppSession"["AppSession<br/>lib/streamlit/runtime/app_session.py"]
    "GetOption" --> "NewSessionProto"["NewSession<br/>proto/streamlit/proto/NewSession.proto"]
```

Sources: [lib/streamlit/config.py:38-60](), [lib/streamlit/config.py:128-152]()

## Configuration Sources and Precedence

Streamlit resolves configuration values following a strict precedence order (from lowest to highest priority):

1. **Default Values**: Defined when initializing `ConfigOption` templates [lib/streamlit/config.py:56-56]().
2. **Global TOML**: Loaded from `~/.streamlit/config.toml` [lib/streamlit/config.py:1478-1500]().
3. **Project TOML**: Loaded from `.streamlit/config.toml` relative to the working directory or script path [lib/streamlit/config.py:1478-1500]().
4. **Environment Variables**: Variables matching the `STREAMLIT_SECTION_OPTION` pattern [lib/streamlit/config_option.py:219-228]().
5. **CLI Flags**: Command-line arguments passed to `streamlit run` [lib/streamlit/web/cli.py:44-113]().
6. **Runtime API**: Programmatic overrides set via `st.set_option()` (mapped internally to `set_user_option`) [lib/streamlit/config.py:154-198]().

For a detailed analysis of option parsing, validation, environment variable expansion, and helper functions in `config_util`, see [ConfigOption & Configuration Sources](#4.1).

Sources: [lib/streamlit/config.py:56-56](), [lib/streamlit/config.py:154-198](), [lib/streamlit/config_option.py:219-228](), [lib/streamlit/web/cli.py:44-113]()

## Theme Configuration

The theming subsystem allows granular customization of Streamlit's visual presentation. Theme options are structured around a base configuration and support distinct subsections for light mode, dark mode, and sidebar variants.

Theme properties are synchronized with the frontend via the `NewSession` protocol buffer schema [proto/streamlit/proto/NewSession.proto:48-50](), which carries the `CustomThemeConfig` message to construct emotion-based theme themes in the React frontend [frontend/lib/src/theme/utils.ts:107-128]().

For a complete breakdown of `CustomThemeConfig`, theme inheritance rules, typography/color primitives, and E2E visual snapshots, see [Theming System](#4.2).

Sources: [proto/streamlit/proto/NewSession.proto:48-50](), [frontend/lib/src/theme/utils.ts:107-128]()

---

