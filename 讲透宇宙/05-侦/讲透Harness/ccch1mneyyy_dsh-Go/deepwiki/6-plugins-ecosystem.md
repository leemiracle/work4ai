<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 6 Plugins Ecosystem · fetched 2026-11-13 -->

# Plugins Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-plugin/SKILL.md](app/assets/skills/dsh-go-plugin/SKILL.md)
- [app/lib/state/plugins_state.dart](app/lib/state/plugins_state.dart)
- [app/test/plugins/market_official_cache_test.dart](app/test/plugins/market_official_cache_test.dart)
- [app/test/plugins/market_official_test.dart](app/test/plugins/market_official_test.dart)
- [docs/plugins/README.md](docs/plugins/README.md)
- [docs/plugins/checklist.md](docs/plugins/checklist.md)
- [docs/plugins/design-rules.md](docs/plugins/design-rules.md)
- [docs/plugins/en/README.md](docs/plugins/en/README.md)
- [docs/plugins/en/checklist.md](docs/plugins/en/checklist.md)
- [sdk/plugin-kit/skill/SKILL.md](sdk/plugin-kit/skill/SKILL.md)

</details>



This page provides an overview of the plugins ecosystem in DSH Go [app/lib/state/plugins_state.dart:27-32](), detailing native UI plugins in the app [app/assets/skills/dsh-go-plugin/SKILL.md:4-10](), the plugin-kit SDK [docs/plugins/en/README.md:27-31](), reference implementations [docs/plugins/en/README.md:29-30](), and the market index [app/test/plugins/market_official_test.dart:1-5]().

## Overview of Plugin Support

DSH Go allows extending the phone app's native interface through local DSH plugins [app/assets/skills/dsh-go-plugin/SKILL.md:4-10](). Plugins are ordinary npm packages whose logic runs in the host engine while the Flutter application renders declarations and JSON views securely [app/assets/skills/dsh-go-plugin/SKILL.md:10-10](), [docs/plugins/en/README.md:7-8](). 

```
+------------------------------------------+
|            Engine / Host                 |
|  - Logic & state processing              |
|  - Tool execution (presentationMeta)     |
|  - Plugin manifests & ctx.dshGo handlers |
+------------------------------------------+
                     |
                     | dsh-go bridge / RPC
                     v
+------------------------------------------+
|          Flutter Application             |
|  - Native UI capsules & panels           |
|  - Tool result cards                     |
|  - Declarative view rendering            |
+------------------------------------------+
```

Sources: [app/assets/skills/dsh-go-plugin/SKILL.md:10-10](), [docs/plugins/en/README.md:33-41]()

---

## Child Pages

- **6.1 [In-App Plugin UI and Configuration](#6.1)** — Covers native plugin sheets and capsules, the `ui_config` schema and management skills, plugin configuration pages, engine settings schema fields, and namespace copies.
- **6.2 [Plugin Kit SDK and Examples](#6.2)** — Covers the `sdk/plugin-kit` library (card, view, effects, checks, schemas, CLI bin, skill docs) and reference implementations in `examples/plugins/`.
- **6.3 [Plugin Market](#6.3)** — Covers the `market/` index, candidate intake, check/build/ci-entry scripts, risk flags, and market serving within the Cloudflare share worker.

Sources: [app/assets/skills/dsh-go-plugin/SKILL.md:4-11](), [docs/plugins/en/README.md:23-32]()

---

