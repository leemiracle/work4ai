<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 8 Chord Runtime (packages/chord) · fetched 2026-11-19 -->

# Chord Runtime (packages/chord)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/chord/CHANGELOG.md](packages/chord/CHANGELOG.md)
- [packages/chord/docs/decisions.md](packages/chord/docs/decisions.md)
- [packages/chord/docs/design.md](packages/chord/docs/design.md)
- [packages/chord/docs/plugin-authoring.md](packages/chord/docs/plugin-authoring.md)
- [packages/chord/docs/slices.md](packages/chord/docs/slices.md)
- [packages/chord/src/host/README.md](packages/chord/src/host/README.md)
- [packages/chord/src/host/attempt.ts](packages/chord/src/host/attempt.ts)
- [packages/chord/src/host/host.ts](packages/chord/src/host/host.ts)
- [packages/chord/src/host/route.ts](packages/chord/src/host/route.ts)
- [packages/chord/src/host/staging.ts](packages/chord/src/host/staging.ts)
- [packages/chord/src/link/README.md](packages/chord/src/link/README.md)
- [packages/chord/src/link/channel.ts](packages/chord/src/link/channel.ts)
- [packages/chord/src/remote/host-link.ts](packages/chord/src/remote/host-link.ts)
- [packages/chord/src/state/framed.ts](packages/chord/src/state/framed.ts)
- [packages/chord/src/telemetry.ts](packages/chord/src/telemetry.ts)
- [packages/chord/test/host/list.test.ts](packages/chord/test/host/list.test.ts)
- [packages/chord/test/host/route.test.ts](packages/chord/test/host/route.test.ts)
- [packages/chord/test/link/channel.test.ts](packages/chord/test/link/channel.test.ts)
- [packages/chord/test/state/framed.test.ts](packages/chord/test/state/framed.test.ts)
- [packages/chord/test/support.ts](packages/chord/test/support.ts)

</details>



## Purpose and Scope

`@earendil-works/chord` is a distributed object and host runtime: hosts serve typed objects, references connect callers to those objects, and links carry interactions between hosts. The package includes the runtime’s contracts, host and remote layers, store, reload machinery, and Node app kit. Chord v2’s design emphasizes object ownership, factories that declare capabilities before activation, and explicit reloads that can replace plugin code without restarting hosts [packages/chord/docs/design.md:20-42](). The package’s slice plan tracks implementation across `src/host`, `src/remote`, `src/store`, and `src/node/app` [packages/chord/docs/slices.md:26-46]().

This page is an overview. For details, see [Chord Object Model and Host Runtime](#8.1), [Remote Links, Flow Control, and Sync](#8.2), [Chord App Kit, Workers, and Store](#8.3), [Chord Files Subsystem](#8.4), and [Chord Docs, Tutorials, and Examples](#8.5).

Sources: [packages/chord/docs/design.md:20-42](), [packages/chord/docs/slices.md:26-46]()

## Runtime at a Glance

Chord’s central concepts connect application-level declarations to a running distributed system. Contracts define object types and their members; facets declare what a host serves; hosts activate objects and expose references; links connect hosts. The design distinguishes addressable hosts, such as servers and workers, from clients, and describes principals as the identity stamped onto calls by links [packages/chord/docs/design.md:46-73](). The `createHost` options include an optional address and principal, and the host implementation coordinates links, references, routes, registries, and reloads [packages/chord/src/host/host.ts:1-5](), [packages/chord/src/host/host.ts:102-124]().

**Diagram: From runtime concepts to code entities**

```mermaid
flowchart LR
    Contract["Contract: remote() / local()"] --> Facet["Facet: defineFacet()"]
    Facet --> Host["Host: createHost()"]
    Host --> Object["Object: host.serve()"]
    Object --> Ref["Reference: host.get() / host.hold()"]
    Host --> Link["HostLink"]
    Link --> Remote["ConsumerSide / ProviderSide"]
```

Sources: [packages/chord/docs/design.md:46-73](), [packages/chord/src/host/README.md:18-20](), [packages/chord/src/host/host.ts:1-5](), [packages/chord/src/remote/host-link.ts:24-31]()

## Contracts, Hosts, and Objects

Contracts describe object identity, members, and—in the case of remote objects—placement. A facet declares the types a host serves. The design’s factory principle is that factories synchronously declare what an object needs; Chord performs activation. Objects own their data and behavior, while references provide callers with access to object state and methods [packages/chord/docs/design.md:25-29](), [packages/chord/docs/design.md:50-73](). For details on `createHost`, `remote()` and `local()` contracts, activation, principals, references, documents, routines, jobs, registries, and reload, see [Chord Object Model and Host Runtime](#8.1).

**Diagram: Host-to-object lifecycle and code entry points**

```mermaid
flowchart TD
    App["Application"] --> Create["createHost()"]
    Create --> Load["host.load(facets)"]
    Load --> Declare["defineFacet() / host.serve()"]
    Declare --> Activate["Object activation"]
    Activate --> Get["host.get() / host.hold()"]
    Get --> Reference["Reference state and members"]
    Reference --> Call["Method call or state observation"]
```

Sources: [packages/chord/src/host/README.md:18-20](), [packages/chord/src/host/README.md:59-74](), [packages/chord/docs/design.md:25-29]()

## Links and Remote Interaction

A host link carries communication between hosts. `HostLink` combines a channel with a consumer side for holds and calls sent by the local host, and provider sides for origins represented on that link. Its handshake supplies the peer’s incarnation; link closure ends both sides and affects their holds [packages/chord/src/remote/host-link.ts:1-5](), [packages/chord/src/remote/host-link.ts:46-66](), [packages/chord/src/remote/host-link.ts:97-135](). Hosts can also route work to addressable hosts; relays pass holds through intermediate hosts [packages/chord/src/host/README.md:77-106]().

For details on `ProviderSide`, `ConsumerSide`, the wire protocol, flow control, relays, slices, and sync, see [Remote Links, Flow Control, and Sync](#8.2).

Sources: [packages/chord/src/remote/host-link.ts:1-5](), [packages/chord/src/remote/host-link.ts:46-66](), [packages/chord/src/remote/host-link.ts:97-135](), [packages/chord/src/host/README.md:77-106]()

## Store and Live Data

The store supports host-owned data and queries. The slice plan identifies the store and documents as part of the host runtime, and describes live queries and named queries as store capabilities [packages/chord/src/host/README.md:3-9](), [packages/chord/docs/slices.md:47-48](), [packages/chord/docs/slices.md:65-71](). Chord’s changelog also records named queries, live reads, counts, and paginated lists as store features [packages/chord/CHANGELOG.md:11-20](). For details on the app kit, workers, store, bundles, and surfaces, see [Chord App Kit, Workers, and Store](#8.3).

Sources: [packages/chord/src/host/README.md:3-9](), [packages/chord/docs/slices.md:47-48](), [packages/chord/docs/slices.md:65-71](), [packages/chord/CHANGELOG.md:11-20]()

## Reload and Plugin Evolution

Chord’s design aims to reload changed plugin code while hosts continue running. Reload is explicit; the design distinguishes plugin changes from base-code changes, for which hosts restart [packages/chord/docs/design.md:20-24](). The slice plan places staging and `host.reload` in the host runtime, and plugin discovery, builds, evaluation, and rollout in `src/node/plugins/` [packages/chord/docs/slices.md:33-40](). The changelog describes reload behavior in which affected objects restart while old work can finish on old code [packages/chord/CHANGELOG.md:31-38](). For detailed reload and staging semantics, see [Chord Object Model and Host Runtime](#8.1).

Sources: [packages/chord/docs/design.md:20-24](), [packages/chord/docs/slices.md:33-40](), [packages/chord/CHANGELOG.md:31-38]()

## App Kit and Files

The Node app kit builds on the runtime with server and worker startup, plugin support, and application-facing facilities. The slice plan lists `startServer`, `startWorker`, sign-ins, owner links, pairing, and file import/export among the app kit’s capabilities [packages/chord/docs/slices.md:40-46](). For details on server and worker processes, HTTP routing, plugin changes, store integration, and surfaces, see [Chord App Kit, Workers, and Store](#8.3). For file management and its endpoints, see [Chord Files Subsystem](#8.4).

Sources: [packages/chord/docs/slices.md:40-46]()

## Documentation and Examples

Chord’s design document states the current design rules; the decisions log records their history, and the slice plan tracks implementation [packages/chord/docs/design.md:1-6](), [packages/chord/docs/decisions.md:1-5](), [packages/chord/docs/slices.md:1-4](). The slice plan also calls for runnable numbered examples and tests as implementation proceeds [packages/chord/docs/slices.md:13-24](). For the docs, tutorials, and executable examples, see [Chord Docs, Tutorials, and Examples](#8.5).

Sources: [packages/chord/docs/design.md:1-6](), [packages/chord/docs/decisions.md:1-5](), [packages/chord/docs/slices.md:1-4](), [packages/chord/docs/slices.md:13-24]()

---

