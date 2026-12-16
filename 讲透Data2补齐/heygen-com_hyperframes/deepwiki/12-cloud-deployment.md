<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 12 Cloud Deployment · fetched 2026-11-22 -->

# Cloud Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.mdx](docs/changelog.mdx)
- [examples/aws-lambda/README.md](examples/aws-lambda/README.md)
- [examples/aws-lambda/scripts/eval.sh](examples/aws-lambda/scripts/eval.sh)
- [examples/aws-lambda/scripts/smoke.sh](examples/aws-lambda/scripts/smoke.sh)
- [examples/aws-lambda/template.yaml](examples/aws-lambda/template.yaml)
- [packages/aws-lambda/README.md](packages/aws-lambda/README.md)
- [packages/aws-lambda/scripts/_chromeHeadlessShell.ts](packages/aws-lambda/scripts/_chromeHeadlessShell.ts)
- [packages/aws-lambda/scripts/build-zip.test.ts](packages/aws-lambda/scripts/build-zip.test.ts)
- [packages/aws-lambda/src/cdk/HyperframesRenderStack.snapshot.test.ts](packages/aws-lambda/src/cdk/HyperframesRenderStack.snapshot.test.ts)
- [packages/aws-lambda/src/cdk/HyperframesRenderStack.ts](packages/aws-lambda/src/cdk/HyperframesRenderStack.ts)
- [packages/aws-lambda/src/chromium.ts](packages/aws-lambda/src/chromium.ts)
- [packages/aws-lambda/src/events.ts](packages/aws-lambda/src/events.ts)
- [packages/aws-lambda/src/handler.test.ts](packages/aws-lambda/src/handler.test.ts)
- [packages/aws-lambda/src/handler.ts](packages/aws-lambda/src/handler.ts)
- [packages/aws-lambda/src/s3Stitch.test.ts](packages/aws-lambda/src/s3Stitch.test.ts)
- [packages/aws-lambda/src/s3Stitch.ts](packages/aws-lambda/src/s3Stitch.ts)
- [packages/gcp-cloud-run/package.json](packages/gcp-cloud-run/package.json)
- [packages/gcp-cloud-run/src/server.test.ts](packages/gcp-cloud-run/src/server.test.ts)
- [packages/gcp-cloud-run/src/server.ts](packages/gcp-cloud-run/src/server.ts)
- [packages/producer/src/distributed.ts](packages/producer/src/distributed.ts)
- [packages/producer/src/services/distributed/publicExports.test.ts](packages/producer/src/services/distributed/publicExports.test.ts)

</details>



## Purpose and scope

HyperFrames supports managed cloud rendering, provider-specific distributed-rendering adapters, and containerized jobs that adopters can orchestrate themselves. This parent page compares those paths and shows how they relate to the shared distributed-rendering primitives; deployment mechanics belong in the child pages. [packages/gcp-cloud-run/package.json:2-4]() [packages/producer/src/distributed.ts:1-10]()

Sources: [packages/gcp-cloud-run/package.json:2-4]() [packages/producer/src/distributed.ts:1-10]()

## Deployment options

| Option | High-level model | Details |
|---|---|---|
| **HyperFrames Cloud** | Managed cloud rendering, exposed through the `hyperframes cloud render` CLI. | For details, see [HyperFrames Cloud, Auth and Publishing](#12.1). |
| **AWS Lambda** | AWS adapter for distributed rendering, with a Lambda handler and Step Functions orchestration. [packages/aws-lambda/src/handler.ts:1-11]() [examples/aws-lambda/README.md:1-6]() | For details, see [AWS Lambda Deployment](#12.2). |
| **GCP Cloud Run** | The `@hyperframes/gcp-cloud-run` package provides a request handler, client-side SDK, and Terraform module. [packages/gcp-cloud-run/package.json:2-4]() | For details, see [GCP Cloud Run Deployment](#12.3). |
| **Docker and Kubernetes jobs** | Adopters can use containerized jobs with their own orchestration. The producer’s distributed-rendering library lists Kubernetes Jobs and plain SSH among its adopter options. [packages/producer/src/distributed.ts:1-10]() | See the relevant deployment example and child-page guidance for your setup. |

Sources: [packages/aws-lambda/src/handler.ts:1-11]() [examples/aws-lambda/README.md:1-6]() [packages/gcp-cloud-run/package.json:2-4]() [packages/producer/src/distributed.ts:1-10]()

## How the options relate

The deployment adapters keep infrastructure-specific orchestration and transport separate from the render work. The producer’s `@hyperframes/producer/distributed` library exposes plan, chunk-rendering, and assembly primitives; its documentation describes the primitives as local-file operations, with networking and orchestration in adapters. [packages/producer/src/distributed.ts:1-10,34]() AWS and GCP handlers dispatch actions to those primitives and handle their respective cloud-storage transport. [packages/aws-lambda/src/handler.ts:1-11,118-155]() [packages/gcp-cloud-run/src/server.ts:1-16,94-135]()

The sharing and review kernel is a related but distinct capability: it provides shared review workflows rather than a cloud render backend. For details, see [Sharing and Review Kernel](#12.4).

Sources: [packages/producer/src/distributed.ts:1-10,34]() [packages/aws-lambda/src/handler.ts:1-11,118-155]() [packages/gcp-cloud-run/src/server.ts:1-16,94-135]()

### Deployment landscape

```mermaid
flowchart LR
    User["Render operator"] --> Managed["HyperFrames Cloud"]
    User --> AWS["AWS Lambda"]
    User --> GCP["GCP Cloud Run"]
    User --> Jobs["Docker / Kubernetes jobs"]

    AWS --> AWSHandler["packages/aws-lambda/src/handler.ts"]
    AWSHandler --> Primitives["@hyperframes/producer/distributed"]

    GCP --> GCPServer["packages/gcp-cloud-run/src/server.ts"]
    GCPServer --> Primitives

    Jobs --> Primitives
    Primitives --> Activities["planV2 / renderChunkV2 / assembleV2"]

    User --> Review["Sharing and review"]
```

Sources: [packages/aws-lambda/src/handler.ts:1-11,118-155]() [packages/gcp-cloud-run/src/server.ts:1-16,94-135]() [packages/producer/src/distributed.ts:1-10,59-90]()

## Code entities and deployment paths

The provider adapters wrap the same producer-side distributed-rendering primitives. AWS dispatches handler events by `Action`; Cloud Run dispatches requests through `dispatch()`. Both delegate render work to `@hyperframes/producer/distributed`. [packages/aws-lambda/src/handler.ts:1-11,118-155]() [packages/gcp-cloud-run/src/server.ts:1-16,94-135]() [packages/producer/src/distributed.ts:1-10,34]()

### Cloud adapters and shared primitives

```mermaid
flowchart LR
    AWS["AWS Lambda"] --> Handler["handler"]
    Handler --> S3["s3Transport"]
    Handler --> Producer["@hyperframes/producer/distributed"]

    GCP["GCP Cloud Run"] --> Dispatch["dispatch"]
    Dispatch --> GCS["gcsTransport"]
    Dispatch --> Producer

    Producer --> Plan["planV2"]
    Producer --> Chunk["renderChunkV2"]
    Producer --> Assemble["assembleV2"]
```

Sources: [packages/aws-lambda/src/handler.ts:1-11,118-155,62-71]() [packages/gcp-cloud-run/src/server.ts:1-16,94-135,54-62]() [packages/producer/src/distributed.ts:59-90]()

### Distributed-rendering activity flow

`planV2`, `renderChunkV2`, and `assembleV2` are the public plan-v2 primitives exported by the producer package. Adapters supply orchestration and transport around them. [packages/producer/src/distributed.ts:4-10,59-90,127-136]()

```mermaid
flowchart LR
    Controller["Controller"] --> Plan["planV2"]
    Plan --> Manifest["Plan v2 manifest / artifacts"]
    Manifest --> Worker["Worker"]
    Worker --> Chunk["renderChunkV2"]
    Chunk --> Outputs["Chunk outputs"]
    Outputs --> Assembler["Assembler"]
    Assembler --> Assemble["assembleV2"]
    Assemble --> Final["Final render"]
```

Sources: [packages/producer/src/distributed.ts:4-10,59-90]()

## Shared sharing and review kernel

The sharing and review kernel is a shared capability used alongside deployment choices, not another rendering adapter. It has its own child page covering its integrations and review workflows. For details, see [Sharing and Review Kernel](#12.4).

Sources: [packages/producer/src/distributed.ts:1-10]()

## Child pages

- [HyperFrames Cloud, Auth and Publishing](#12.1) — Managed cloud rendering, authentication, publishing, and feedback workflows.
- [AWS Lambda Deployment](#12.2) — AWS Lambda and Step Functions deployment using the distributed-rendering primitives.
- [GCP Cloud Run Deployment](#12.3) — Cloud Run adapter, server, and Terraform deployment path.
- [Sharing and Review Kernel](#12.4) — Shared sharing and review workflows across supported HyperFrames surfaces.

Sources: [packages/aws-lambda/src/handler.ts:1-11]() [examples/aws-lambda/README.md:1-6]() [packages/gcp-cloud-run/package.json:2-4]() [packages/producer/src/distributed.ts:1-10]()

---

