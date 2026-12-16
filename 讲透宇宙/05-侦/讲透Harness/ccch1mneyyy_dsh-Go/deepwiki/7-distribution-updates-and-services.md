<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 7 Distribution, Updates and Services · fetched 2026-11-13 -->

# Distribution, Updates and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/design/delta-update.md](docs/design/delta-update.md)
- [docs/design/plugin-market.md](docs/design/plugin-market.md)
- [docs/design/share-links.md](docs/design/share-links.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [docs/release.md](docs/release.md)
- [services/share-worker/src/routes.ts](services/share-worker/src/routes.ts)
- [site/home/README.md](site/home/README.md)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



This page provides a high-level overview of release engineering, binary distribution channels, in-app update workflows, and the server-side Cloudflare Worker infrastructure supporting hosted conversation sharing, plugin catalogs, and update feeds for DSH Go [docs/release.md:1-11] [docs/design/share-links.md:1-25]. 

DSH Go is distributed primarily as sideloaded APKs rather than through traditional app stores, relying on automated tooling, manifest-driven update feeds, and multi-region mirrors [docs/release.md:3-11].

---

## 7.1. Release Tooling

Binary construction and release packaging are governed by dedicated scripts in the `tooling/` directory [docs/release.md:53-102]. The build pipeline enforces strict alignment between the Flutter pubspec version, native Android manifest version codes, and cryptographic checksums [tooling/release_assets.py:61-123].

Builds are generated via `tooling/build-apk.sh`, which encodes build timestamps into the Android `versionCode` using a UTC+8 formula to guarantee monotonic version progression across development and production builds [docs/release.md:62-73]. Asset compilation and delta patch generation are handled by `tooling/release_assets.py`, producing standardized `SHA256SUMS` manifests, `update.json` schemas, and compressed binary deltas (`.dshdelta`) for bandwidth-efficient updates [docs/release.md:11-45, 96-102].

```mermaid
graph TD
    subgraph ToolingNamespace ["tooling/ Namespace"]
        A["build-apk.sh"] -->|Produces| B["APK Binaries"]
        C["release_assets.py"] -->|Inspects via aapt2| B
        C -->|Generates| D["update.json"]
        C -->|Generates| E["SHA256SUMS"]
        F["apk_delta.py"] -->|Computes Delta| G["*.dshdelta"]
    end
    
    subgraph ReleaseOutputs ["dist/ Output"]
        D
        E
        G
    end

    C --> ReleaseOutputs
    F --> ReleaseOutputs

    classDef default stroke:#000,fill:none;
```
*Figure 7.1: Release asset generation pipeline translating raw APK artifacts into signed checksums and update manifests.*

For deep dives into release scripts, version code constraints, delta compression thresholds, and signing requirements, see [Release Tooling](#7.1).

Sources: `docs/release.md:1-48`, `tooling/release_assets.py:70-123`, `tooling/test_release_assets.py:64-106`.

---

## 7.2. In-App Update Client

The client-side update subsystem monitors remote update feeds, manages background check pacing, handles cryptographic verification of downloaded packages, and orchestrates installation via the system `PackageInstaller` [docs/release.md:3-11, 63-68]. 

When an update is detected via `update.json`, the client app evaluates semantic version constraints, checks beta channel authorization tokens, and presents an interactive update sheet UI [docs/release.md:49-50, 111-122]. If delta patches are available and valid, the client reconstructs the target APK locally before triggering the installation flow [docs/release.md:11].

For details on check throttling, beta token injection, download mirrors, and delta reconstruction logic, see [In-App Update Client](#7.2).

Sources: `docs/release.md:3-11`, `docs/guide/en/10-settings.md:63-68`, `docs/architecture.md:46-55`.

---

## 7.3. Share Worker Service

Server-side operations are hosted on a Cloudflare Worker located under `services/share-worker/` [docs/design/share-links.md:1-3]. The service manages multiple distinct routes and responsibilities, including end-to-end encrypted conversation sharing (storing raw gzip payloads secured via AES-256-GCM in Cloudflare R2), beta download endpoints, dynamic rate limiting, plugin market indices, and GitHub star count caching [docs/design/share-links.md:1-76].

The Worker leverages request inspection routines (`countryOf()`, `pickRoute()`, and `routesFor()`) to optimize download paths across geographic mirrors, selecting between regional buckets and GitHub releases based on client location and availability [services/share-worker/src/routes.ts:51-95].

```mermaid
graph TD
    subgraph WorkerNamespace ["services/share-worker/src/"]
        A["Request /api/v1/c"] -->|AES-256-GCM Encrypted Payload| B["Cloudflare R2 Bucket"]
        C["Request /download/..."] -->|countryOf & pickRoute| D["routesFor()"]
        D -->|RouteId: cn| E["CN_BASE_URL (Hong Kong Bucket)"]
        D -->|RouteId: global| F["DL_BASE_URL (Public Bucket)"]
        D -->|RouteId: github| G["GitHub Releases"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 7.2: Cloudflare Worker route resolution and storage distribution model.*

For comprehensive details on Worker routing rules, R2 prefix lifecycle policies, IP-based rate-limiting tiers, provisioning scripts, and static site generation (`services/share-worker/scripts/build-site.mjs`), see [Share Worker Service](#7.3).

Sources: `docs/design/share-links.md:1-75`, `services/share-worker/src/routes.ts:1-96`.

---

