<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 13 Add-on Platform · fetched 2026-11-19 -->

# Add-on Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/http/endpoints/addons/files_auth_test.go](core/http/endpoints/addons/files_auth_test.go)
- [core/http/endpoints/addons/hostgrants.go](core/http/endpoints/addons/hostgrants.go)
- [core/http/endpoints/addons/hostgrants_auth_test.go](core/http/endpoints/addons/hostgrants_auth_test.go)
- [core/http/endpoints/addons/hostgrants_test.go](core/http/endpoints/addons/hostgrants_test.go)
- [core/services/addons/admission.go](core/services/addons/admission.go)
- [core/services/addons/autoupgrade.go](core/services/addons/autoupgrade.go)
- [core/services/addons/catalog/official.go](core/services/addons/catalog/official.go)
- [core/services/addons/fileinstall.go](core/services/addons/fileinstall.go)
- [core/services/addons/fileservice.go](core/services/addons/fileservice.go)
- [core/services/addons/gateway/hostgrants_test.go](core/services/addons/gateway/hostgrants_test.go)
- [core/services/addons/gateway/wire_test.go](core/services/addons/gateway/wire_test.go)
- [core/services/addons/grants.go](core/services/addons/grants.go)
- [core/services/addons/hostaccess.go](core/services/addons/hostaccess.go)
- [core/services/addons/journal.go](core/services/addons/journal.go)
- [core/services/addons/manager.go](core/services/addons/manager.go)
- [core/services/addons/manager_file_test.go](core/services/addons/manager_file_test.go)
- [core/services/addons/manager_grants_test.go](core/services/addons/manager_grants_test.go)
- [core/services/addons/manager_identity_test.go](core/services/addons/manager_identity_test.go)
- [core/services/addons/state.go](core/services/addons/state.go)
- [core/services/addons/updates.go](core/services/addons/updates.go)
- [core/services/addons/upgrade_operation.go](core/services/addons/upgrade_operation.go)
- [core/services/addons/upgrade_state.go](core/services/addons/upgrade_state.go)
- [core/services/addons/upgrade_state_test.go](core/services/addons/upgrade_state_test.go)
- [core/services/addons/uploads/uploads.go](core/services/addons/uploads/uploads.go)
- [core/services/addons/uploads/uploads_test.go](core/services/addons/uploads/uploads_test.go)
- [pkg/addons/contract/README.md](pkg/addons/contract/README.md)
- [pkg/addons/contract/connector.go](pkg/addons/contract/connector.go)
- [pkg/addons/contract/connector_test.go](pkg/addons/contract/connector_test.go)
- [pkg/addons/contract/connectorfiles.go](pkg/addons/contract/connectorfiles.go)
- [pkg/addons/contract/connectorfiles_test.go](pkg/addons/contract/connectorfiles_test.go)
- [pkg/addons/contract/i18n.go](pkg/addons/contract/i18n.go)
- [pkg/addons/contract/manifest.go](pkg/addons/contract/manifest.go)
- [pkg/addons/contract/manifest_test.go](pkg/addons/contract/manifest_test.go)
- [pkg/addons/contract/provider-slots.json](pkg/addons/contract/provider-slots.json)
- [pkg/addons/contract/providerslots.go](pkg/addons/contract/providerslots.go)
- [pkg/addons/contract/providerslots_test.go](pkg/addons/contract/providerslots_test.go)
- [pkg/addons/contract/resourcelist.go](pkg/addons/contract/resourcelist.go)
- [pkg/addons/contract/setup_test.go](pkg/addons/contract/setup_test.go)

</details>



## Purpose and Scope

The Add-on Platform provides a modular architecture for extending LocalAI with managed processes, UI bundles, data connectors, and custom tooling. The version-one contracts define managed-process add-ons that are installed, verified, started, and supervised by an owner process [docs/content/features/addons.md:7-9](). 

As a parent page, this document outlines the high-level architecture of the add-on system, including manifest contracts, the gateway and runtime supervisor, tool integration, shipped add-ons, and internal UI build libraries. For deep technical implementation details, refer to the following child pages:
- [Add-on Contract and Manifests](#13.1) — Schema definitions, feature levels, tool definitions, permissions, skills, credentials, and internationalization (`pkg/addons/contract`) [pkg/addons/contract/manifest.go:1-3]().
- [Add-on Gateway, Runtime and Policy](#13.2) — Owner service gateway, carrier communication, resource management, and policy enforcement (`core/services/addons`) [docs/content/features/addons.md:40-44]().
- [Add-on Tools and Host Grants](#13.3) — Tool adapters, consumer matrices, host-grant mapping, and chat tool shadowing.
- [Shipped Add-ons Catalog](#13.4) — Catalog of bundled add-ons under `addons/` (sandbox, office, tables, mail, calendar, etc.) and packaging conventions [docs/content/features/addons.md:10-12]().
- [Add-on UI Build and Internal Libraries](#13.5) — UI build pipelines, host-compatibility SDKs, and internal shared libraries (`addons/internal`).

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5_1 ["Managed Add-on Extension"] --> sub6 ["Code Entity Space"]
    sub6_1 ["Manifest Parser: pkg/addons/contract/manifest.go"]
    sub6_2 ["Owner Supervisor: core/services/addons/manager.go"]
    sub6_3 ["Host Durable Policy: core/services/addons/hostsettings"]
    sub6_4 ["Runtime Worker: core/services/addons/runtime"]
    
    sub5_1 -.-> sub6_1
    sub5_1 -.-> sub6_2
    sub5_1 -.-> sub6_3
    sub5_1 -.-> sub6_4
```
Sources: `docs/content/features/addons.md`, `pkg/addons/contract/manifest.go`, `core/services/addons/manager.go`

---

## 13.1 Add-on Contract and Manifests

The add-on contract package [pkg/addons/contract/manifest.go:1-3]() defines version-one add-on manifests, schema structures, feature levels, and wire DTOs. Trust models rely on three distinct pillars: package identity verification via digests, non-sandboxed execution under the owner's user account, and strict host-controlled authority for actor permissions and mutations [docs/content/features/addons.md:16-36]().

Manifests use explicit version ranges for hosts, APIs, protocols, and data formats [pkg/addons/contract/manifest.go:144-154](), alongside additive feature levels (`HostFeatureLevel`) to safely introduce optional capabilities without breaking backwards compatibility [pkg/addons/contract/manifest.go:72-83](). Internationalization (`i18n`) dictionaries translate user-facing UI titles, descriptions, and connector capabilities while keeping underlying model schemas strictly in English [pkg/addons/contract/i18n.go:21-30]().

For detailed contract validation rules, field limits, and internationalization schemas, see [Add-on Contract and Manifests](#13.1).

```mermaid
graph TD
    Manifest["Manifest struct\npkg/addons/contract/manifest.go"] --> Schema["SchemaVersion\nconst SchemaVersion = 1"]
    Manifest --> Caps["Capabilities struct\npkg/addons/contract/manifest.go"]
    Manifest --> I18n["Translation map\npkg/addons/contract/i18n.go"]
    Caps --> Service["Service bool"]
    Caps --> Connector["ConnectorCapability"]
    Caps --> UI["UICapability\nHostSDKVersion = 2"]
```
Sources: `pkg/addons/contract/manifest.go`, `pkg/addons/contract/i18n.go`, `docs/content/features/addons.md`

---

## 13.2 Add-on Gateway, Runtime and Policy

The add-on runtime is anchored by `core/services/addons` and managed via `Manager` [core/services/addons/manager.go:118-143]() which owns durable add-on intent and lifecycle states on a designated host. Frontends communicate with the owner process over a pinned mutual TLS carrier, forwarding lifecycle proposals, carrier streams, and chat turn resources [docs/content/features/addons.md:7-10]().

Durable policy is maintained via `core/services/addons/hostsettings`, storing network restrictions, egress ceilings, port rules, and provider pins (`chats_tool_providers`) [docs/content/features/addons.md:40-45, 100-108](). The runtime supervisor handles process instantiation, health tracking, and recovery routines without blocking core application loops [core/services/addons/manager.go:139-148]().

For complete details on gateway proposals, carrier communication, runtime clients, and recovery journals, see [Add-on Gateway, Runtime and Policy](#13.2).

```mermaid
graph TD
    Manager["Manager struct\ncore/services/addons/manager.go"] --> Catalog["catalog.Catalog"]
    Manager --> Installer["packages.Installer"]
    Manager --> Supervisor["addonruntime.Supervisor"]
    Manager --> Journal["journal struct"]
    Supervisor --> Instance["addonruntime.Instance"]
```
Sources: `core/services/addons/manager.go`, `docs/content/features/addons.md`

---

## 13.3 Add-on Tools and Host Grants

Add-ons expose capabilities, tools, and skills that integrate directly into LocalAI's agent and chat loops. Provider configuration maps replaceable tools (`bash`, `web_search`, `web_fetch`) and skills (`xlsx`, `docx`, `pptx`, `pdf`) to add-on providers [docs/content/features/addons.md:100-107](). 

When add-ons are enabled, tool adapters map external schemas to internal inference execution models. Host grants and policy checks validate actor permissions before any tool execution occurs, failing closed if policy providers or owner stores become unavailable [docs/content/features/addons.md:78-82]().

For tool adapters, consumer matrices, and chat tool shadowing rules, see [Add-on Tools and Host Grants](#13.3).

```mermaid
graph TD
    sub1 ["Tool Selection Space"]
    sub1_1 ["Provider Pins: chats_tool_providers"] --> sub2 ["Code Entity Space"]
    sub2_1 ["Manager toolCache\ncore/services/addons/manager.go"]
    sub2_2 ["Tool Declarations\nptr: toolDeclaration"]
    sub1_1 -.-> sub2_1
    sub2_1 -.-> sub2_2
```
Sources: `docs/content/features/addons.md`, `core/services/addons/manager.go`

---

## 13.4 Shipped Add-ons Catalog

LocalAI bundles several first-party add-ons located under the `addons/` directory [docs/content/features/addons.md:10-14](). These include productivity and system extensions such as sandbox, office, tables, mail, calendar, contacts, github, jellyfin, home-assistant, pikvm, memory, voice, face, talk, web, studio, quantization, and fine-tuning tools [Section 13.4].

Each bundled add-on implements the standard contract layout, pairing a verified manifest with executable code and optional localized UI assets.

For a comprehensive tour of bundled add-ons and their repository conventions, see [Shipped Add-ons Catalog](#13.4).

```mermaid
graph TD
    AddonsDir["addons/ Directory"] --> Tables["tables/\nmanifest.json"]
    AddonsDir --> Telegram["telegram/\nmanifest.json"]
    AddonsDir --> Sandbox["sandbox/\nmanifest.json"]
    Tables --> Contract["Validated via pkg/addons/contract"]
    Telegram --> Contract
    Sandbox --> Contract
```
Sources: `docs/content/features/addons.md`, `pkg/addons/packaging/translations_test.go`

---

## 13.5 Add-on UI Build and Internal Libraries

The `addons/internal` package provides internal tooling and shared components supporting the add-on platform [Section 13.5]. This includes the `uibuild` pipeline, protocol adapters, host clients (`hostclient`), identity utilities (`identity-ui`), tool rendering libraries (`tools-ui`), file processing helpers (`pdfread`, `atomicfile`), and shared component copies ensuring visual consistency across add-on views.

Host compatibility SDK versions (such as `HostSDKVersion = 2`) govern which UI primitives and hooks are exposed to add-on frontends [pkg/addons/contract/manifest.go:19-23]().

For deeper information on the UI build pipeline and internal support libraries, see [Add-on UI Build and Internal Libraries](#13.5).

```mermaid
graph TD
    Internal["addons/internal/"] --> UIBuild["uibuild pipeline"]
    Internal --> HostClient["protocol/hostclient"]
    Internal --> UIComps["tools-ui & identity-ui"]
    Internal --> Helpers["pdfread & atomicfile"]
```
Sources: `pkg/addons/contract/manifest.go`

---

