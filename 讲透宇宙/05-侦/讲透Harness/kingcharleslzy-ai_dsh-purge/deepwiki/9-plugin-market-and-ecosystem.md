<!-- source: DeepWiki mcp.deepwiki.com · repo kingcharleslzy-ai/dsh-purge · page 9 Plugin Market and Ecosystem · fetched 2026-11-13 -->

# Plugin Market and Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/releases/1.6.44.md](docs/releases/1.6.44.md)
- [lib/market-migration.js](lib/market-migration.js)
- [market/README.md](market/README.md)
- [market/breeze-voice.json](market/breeze-voice.json)
- [market/h3-video.json](market/h3-video.json)
- [scripts/build-market.mjs](scripts/build-market.mjs)
- [scripts/check-market-migration-runtime.mjs](scripts/check-market-migration-runtime.mjs)
- [test/market-migration.test.mjs](test/market-migration.test.mjs)

</details>



The plugin market and ecosystem subsystem manages discovery, installation, and source migration for DSH plugins, producing an official format-1 compliant plugin index. It automates the generation of `index.json` from verified stable releases, bundles companion plugins, and provides installer-level reference migration from legacy `dsh-purge` package identifiers to `dsh-purge-community`.

For a breakdown of child topics, see:
- [Market Index Build Pipeline](#9.1)
- [Companion Plugins and Market Migration](#9.2)

---

## 9.1 Market Index Build Pipeline

The market index build pipeline is implemented in `scripts/build-market.mjs` [scripts/build-market.mjs:1-62](). It aggregates qualified stable releases, validates semver rules and asset checksums, pins Git commit hashes, fetches remote ecosystem indices, and deploys standard format-1 metadata to GitHub Pages. 

For deep technical coverage on release filtering, semantic validation, asset verification, commit pinning, remote index integration, and spec compliance, see [Market Index Build Pipeline](#9.1).

### Build Pipeline Architecture

```mermaid
graph TD
    A["GitHubReleasesAPI"] -->|FetchReleases| B["buildMarket(releases)"]
    B -->|FilterSemVer| C["ReleaseArtifacts"]
    C -->|GitCommitPin| D["SourceGitCommit"]
    E["RemoteQwenIndex"] -->|FetchAndValidate| F["PluginMetadata"]
    G["LocalCompanionManifests"] -->|ReadJSON| H["BreezeVoiceAndH3Video"]
    D --> I["Format1IndexJSON"]
    F --> I
    H --> I
    I -->|WriteOutput| J["market-dist/index.json"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
```
Sources: `scripts/build-market.mjs:7-60`

---

## 9.2 Companion Plugins and Market Migration

The ecosystem integrates official companion plugins such as MiniMax H3 Video (`market/h3-video.json`) [market/h3-video.json:1-54]() and Breeze Voice (`market/breeze-voice.json`) [market/breeze-voice.json:1-30](), alongside Qwen Studio. Furthermore, `lib/market-migration.js` provides installer-only reference migration for `cordis.patch.yml` to transparently transition legacy package names (`dsh-purge` and its submodules) to `dsh-purge-community` while strictly preserving user configuration, custom settings, comments, and prompt text [lib/market-migration.js:8-58](). 

For complete details on companion plugin manifests, source transition logic, and migration safety guarantees, see [Companion Plugins and Market Migration](#9.2).

### Migration Engine Architecture

```mermaid
graph TD
    A["cordis.patch.yml"] -->|readProfilePatch| B["migrateReferences(text, yaml, reverse)"]
    B -->|ParseYamlDocument| C["yaml.parseDocument(text)"]
    C -->|InspectNodes| D["inspect(row, inserted)"]
    D -->|CheckLegacyIds| E["ids Map Match"]
    E -->|RewriteReference| F["edits Array Push"]
    F -->|ApplyEdits| G["UpdatedYamlText"]
    H["aliasRollbackReferences()"] -->|ProvideReverse| B

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```
Sources: `lib/market-migration.js:8-58`, `lib/market-migration.js:67-71`

---

