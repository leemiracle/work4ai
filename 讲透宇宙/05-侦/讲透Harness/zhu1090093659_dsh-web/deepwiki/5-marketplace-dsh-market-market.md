<!-- source: DeepWiki mcp.deepwiki.com · repo zhu1090093659/dsh-web · page 5 Marketplace (dsh-market & market/) · fetched 2026-11-13 -->

# Marketplace (dsh-market & market/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/dist/app.js](market/dist/app.js)
- [market/dist/index.html](market/dist/index.html)
- [market/dist/manifest.js](market/dist/manifest.js)
- [market/dist/manifest/pets.json](market/dist/manifest/pets.json)
- [market/dist/manifest/plugins.json](market/dist/manifest/plugins.json)
- [market/dist/manifest/presets.json](market/dist/manifest/presets.json)
- [market/dist/manifest/skins.json](market/dist/manifest/skins.json)
- [market/dist/sitemap.xml](market/dist/sitemap.xml)
- [market/dist/styles.js](market/dist/styles.js)
- [market/src/app.js](market/src/app.js)
- [market/src/index.html](market/src/index.html)
- [packages/dsh-community-plugins/community.json](packages/dsh-community-plugins/community.json)
- [packages/dsh-market/lib/client.js](packages/dsh-market/lib/client.js)
- [packages/dsh-market/lib/client.js.map](packages/dsh-market/lib/client.js.map)
- [packages/dsh-market/src/client/MarketCard.tsx](packages/dsh-market/src/client/MarketCard.tsx)
- [packages/dsh-market/src/client/market.module.css](packages/dsh-market/src/client/market.module.css)
- [packages/dsh-market/tests/market-card.spec.tsx](packages/dsh-market/tests/market-card.spec.tsx)
- [scripts/market-build](scripts/market-build)
- [scripts/market-layout.test.mjs](scripts/market-layout.test.mjs)

</details>



This section provides a high-level overview of the **Workshop Marketplace** subsystem within the dsh-web monorepo. The Marketplace serves as a foundational platform for community-driven distribution and usage of various extensions to the DeepSeek Harness (DSH) ecosystem, including skins, pets, plugins, and agent presets.

The Marketplace is composed of four key components that interact seamlessly:

- A **Static Site** for browsing and previewing marketplace offerings.
- A **Cloudflare Worker Backend** powering APIs and telemetry.
- An **In-Client Market Card** UI to browse and install assets from within the DSH client.
- **Community Registries** that organize and curate marketplace data.

This page serves as a parent overview with pointers to child pages containing detailed information on each component.

---

## 1. Static Site & market-build Pipeline

The Marketplace static site is a curated, modern web UI presenting community-contributed skins, pets, plugins, and presets. It features immersive ocean-themed visuals with a layout designed for intuitive exploration and highlighting popular content.

Key characteristics:

- The static site source is located under `market/src/`, with HTML, CSS, and WebGL-based background effects for ambiance.
- It renders a gallery style grid of items using manifests such as `plugins.json`, `skins.json`, `pets.json`, and `presets.json` generated as build artifacts.
- The build is automated via a specialized pipeline script `market-build` that compiles source manifests, assembles a zipped asset store, and deploys the site.
- Includes special preview shells for workflows like "try-on" for skin previews and a dedicated deep-sea thematic gallery page.

For detailed build process, manifest formats, and the static site structure, see the child page: [Static Site & market-build Pipeline](#5.1).

---

## 2. Cloudflare Worker API & Telemetry Backend

Behind the scenes, a Cloudflare Worker serves as the backend API for the Marketplace. This worker implements routes exposed as `/api/*` endpoints providing:

- The main API for querying available marketplace assets.
- A telemetry system to record usage metrics like likes, downloads, and installs.
- A system for authenticating user actions via Cloudflare Turnstile tokens.
- Migration management for the D1 SQL database storing telemetry and state.
- An OpenAPI specification and an API documentation UI.

The worker is instrumental in correlating community activities, enabling moderated voting and popularity rankings.

For details on route implementation, telemetry collection, API schema, and the D1 database, see the child page: [Cloudflare Worker API & Telemetry](#5.2).

---

## 3. In-Client Market Card & Install Gateway

To integrate the Marketplace experience directly into the DSH client, there is a **Market Card** React UI component:

- Presents detailed information about marketplace items.
- Supports staging installation requests with a multi-step form.
- Integrates a Turnstile token relay that transparently fetches and relays tokens from the marketplace origin to verify interactions like likes and installs.
- Communicates with host asset install routes to seamlessly fetch and activate marketplace assets in the user’s environment.

This integration allows smooth user workflows for discovering, previewing, and installing assets without leaving the DSH UI.

For implementation details and usage, see the child page: [In-Client Market Card & Install Gateway](#5.3).

---

## 4. Community Registries: Plugins, Pets & Presets

Central to the Marketplace’s data organization are **Community Registries**, structured JSON manifests that list and classify contributed assets:

- `community.json` defines a taxonomy linking plugins, pets, and presets into categories and subcategories.
- Individual manifests such as `pets.json` and `presets.json` describe metadata, display properties, asset files, and usage instructions.
- The `preset-center` package extends the plugin to allow writing/managing these manifests programmatically, powered by backend endpoints.

These registries form the authoritative source for marketplace content, underpinning all frontend and backend views.

For manifest schemas, taxonomy design, and programmatic registry management, see the child page: [Community Registries: Plugins, Pets & Presets](#5.4).

---

## Architectural Diagram: Marketplace System and Code Entities

```mermaid
flowchart LR
  subgraph Natural Language Space
    S1["Static Site Visualization"]
    S2["Cloudflare Worker Backend"]
    S3["In-Client Market Card UI"]
    S4["Community Registries"]
  end

  subgraph Code Entity Space
    M1[market/src/index.html & market/src/app.js]
    M2[market/worker/* (Cloudflare Worker API & telemetry)]
    M3[packages/dsh-market/lib/client.js (MarketCard, Turnstile relay)]
    M4[packages/dsh-community-plugins/community.json & market/dist/manifest/*.json]
  end

  S1 --> M1
  S2 --> M2
  S3 --> M3
  S4 --> M4

  M1 -- generates/manages --> M4
  M3 -- fetches/manipulates --> M2
  M3 -- renders data from --> M4
```

---

## Marketplace Component Relationships

- The **Static Site** (market/src) is the client-facing storefront presenting data compiled from the registry manifests (`market/dist/manifest/*.json`).
- The **Cloudflare Worker** (`market/worker`) provides API endpoints that both the static site and the in-client market card consume for telemetry and data queries.
- The **In-Client Market Card** component (`packages/dsh-market/lib/client.js`) incorporates security measures like Turnstile token relay for interactions and connects to backend install routes.
- **Community Registries** serve as the authoritative manifests coordinating assets shown in UI and stored in static builds.

---

## Summary

The Marketplace subsystem constitutes a full-stack ecosystem enabling users to explore, vote on, and install community content such as skins, pets, plugins, and agent presets. Its architecture balances:

- A visually rich, static web experience with immersive theming.
- A performant, secure runtime backend on Cloudflare Workers handling APIs and telemetry.
- Seamless in-client integration with Turnstile anti-abuse mechanisms.
- Community-driven registry manifests defining asset taxonomy and metadata.

For further exploration, please consult the specific child pages dedicated to each component:

- [Static Site & market-build Pipeline](#5.1)
- [Cloudflare Worker API & Telemetry](#5.2)
- [In-Client Market Card & Install Gateway](#5.3)
- [Community Registries: Plugins, Pets & Presets](#5.4)

---

# Sources

- `market/src/index.html` [2-77]()
- `market/src/app.js` [1-51]()
- `market/dist/manifest/plugins.json` [1-141]()
- `market/dist/manifest/skins.json` [1-198]()
- `market/dist/manifest/pets.json` [1-168]()
- `market/dist/manifest.js` [1-132]()
- `packages/dsh-market/lib/client.js` [1-84]()
- `packages/dsh-community-plugins/community.json` [1-135]()

---

