<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [docs/contributing/01-start-here/01-contributing-to-wing.md](docs/contributing/01-start-here/01-contributing-to-wing.md)
- [docs/contributing/02-maintainers/050-operations.md](docs/contributing/02-maintainers/050-operations.md)
- [docs/contributing/998-archived/01-compile-targets.md](docs/contributing/998-archived/01-compile-targets.md)
- [docs/docs/01-start-here/06-learn-more.md](docs/docs/01-start-here/06-learn-more.md)
- [docs/docs/02-concepts/05-simulator.md](docs/docs/02-concepts/05-simulator.md)
- [docs/docs/999-faq/010-good-fit.md](docs/docs/999-faq/010-good-fit.md)
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md](docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md)
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md](docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)

</details>



Wing is an open-source programming language designed specifically for cloud applications (cloud-oriented). It enables developers to build distributed systems that leverage cloud services as first-class citizens by combining infrastructure and application code in a unified programming model through its unique preflight/inflight execution phases.

For information about the specific syntax and features of the Wing language, see [Wing Language](#2). For details about installing Wing and creating your first application, see [Getting Started](#1.2).

Sources:
- [README.md:25-28]()
- [README.md:49-54]()

## Core Concepts

### Preflight and Inflight Phases

The fundamental innovation of Wing is its separation of code into two distinct execution phases:

1. **Preflight Phase** - Code executed during compilation that produces infrastructure definitions (e.g., Terraform, CloudFormation)
2. **Inflight Phase** - Code executed at runtime within cloud compute environments (compiled to JavaScript)

This separation allows developers to express both infrastructure and application logic in a type-safe and unified programming model.

```mermaid
flowchart LR
    subgraph "Wing Source Code"
        WingSource[".w Source Files"]
        PreflightCode["Preflight Code\n(Resource Definitions)"]
        InflightCode["Inflight Code\n(Runtime Functions)"]
        WingSource --> PreflightCode
        WingSource --> InflightCode
    end
    
    subgraph "Compiler (wingc)"
        Parser["tree-sitter-wing Parser"]
        TypeChecker["Type Checker"]
        PhaseChecker["Phase Checker"]
        CodeGen["Code Generator"]
        
        Parser --> TypeChecker
        TypeChecker --> PhaseChecker
        PhaseChecker --> CodeGen
    end
    
    PreflightCode --> Parser
    InflightCode --> Parser
    
    subgraph "Deployment Artifacts"
        TerraformOutput["Terraform main.tf.json"]
        JSOutput["JavaScript Runtime Code"]
        SimOutput[".wsim Simulator File"]
        
        CodeGen --> TerraformOutput
        CodeGen --> JSOutput
        CodeGen --> SimOutput
    end
```

Sources: 
- [README.md:49-54]()
- [README.md:57-79]()

### Example of Preflight and Inflight Interaction

Here's an example that illustrates the preflight/inflight model:

```
bring cloud;

let queue = new cloud.Queue();
let counter = new cloud.Counter();
let bucket = new cloud.Bucket();

queue.setConsumer(inflight (message) => {
  let i = counter.inc();
  bucket.put("file-{i}.txt", message);
});
```

In this example:
- `cloud.Queue`, `cloud.Counter`, and `cloud.Bucket` are preflight objects representing cloud infrastructure
- `queue.setConsumer()` is a preflight method that configures the infrastructure
- The `inflight` keyword marks code that will run in the cloud at runtime
- `counter.inc()` and `bucket.put()` are inflight methods that can only be called from inflight contexts

Sources:
- [README.md:57-79]()

## System Architecture

The Wing system consists of several key components working together:

```mermaid
flowchart TB
    subgraph "Developer Tools"
        WingCLI["Wing CLI\n(wing compile, wing test)"]
        VSCode["VS Code Extension"]
        WingConsole["Wing Console\n(Visualization)"]
    end
    
    subgraph "Compiler Pipeline"
        SourceFiles[".w Source Files"]
        wingc["Wing Compiler (wingc)"]
        TreeSitter["tree-sitter-wing Parser"]
        TypeSystem["Type System & Checker"]
        PhaseSystem["Phase System\n(preflight/inflight)"]
        
        SourceFiles --> TreeSitter
        TreeSitter --> wingc
        TypeSystem --> wingc
        PhaseSystem --> wingc
    end
    
    subgraph "Wing SDK"
        CloudLibrary["cloud.* Library"]
        StdLibrary["std.* Library"]
        CloudResources["Cloud Resources\n(Bucket, Queue, Function, etc.)"]
        
        StdLibrary --> CloudLibrary
        CloudLibrary --> CloudResources
    end
    
    subgraph "Platforms"
        TF_AWS["Terraform AWS"]
        TF_Azure["Terraform Azure"]
        TF_GCP["Terraform GCP"]
        Simulator["Local Simulator"]
    end
    
    WingCLI --> wingc
    VSCode --> SourceFiles
    wingc --> TF_AWS & TF_Azure & TF_GCP & Simulator
    WingConsole --> Simulator
    CloudResources --> wingc
```

Sources:
- [README.md:25-28]()
- [README.md:89-99]()
- [docs/contributing/02-maintainers/050-operations.md:18-25]()

### Wing SDK: Cloud Resource Abstractions

The Wing SDK provides a standard set of cloud resource abstractions through its cloud library, making applications portable across cloud providers:

```mermaid
flowchart TB
    subgraph "Wing SDK Components"
        CloudLib["cloud Library"]
    end
    
    subgraph "Resource Abstractions"
        Bucket["cloud.Bucket"]
        Queue["cloud.Queue"]
        Counter["cloud.Counter"]
        Function["cloud.Function"]
        API["cloud.API"]
        Topic["cloud.Topic"]
        Website["cloud.Website"]
    end
    
    subgraph "Implementation Targets"
        AWS["AWS\n(S3, SQS, Lambda, etc.)"]
        Azure["Azure\n(Blob Storage, Service Bus, etc.)"]
        GCP["GCP\n(Cloud Storage, Pub/Sub, etc.)"]
        Sim["Simulator\n(.wsim)"]
    end
    
    CloudLib --> Bucket & Queue & Counter & Function & API & Topic & Website
    
    Bucket --> AWS & Azure & GCP & Sim
    Queue --> AWS & Azure & GCP & Sim
    Counter --> AWS & Azure & GCP & Sim
    Function --> AWS & Azure & GCP & Sim
    API --> AWS & Azure & GCP & Sim
    Topic --> AWS & Azure & GCP & Sim
    Website --> AWS & Azure & GCP & Sim
```

Sources:
- [README.md:89-96]()
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md:9-14]()

## Compilation and Deployment Process

The Wing compilation and deployment process involves several steps:

```mermaid
flowchart LR
    WingCode[".w Source Files"] --> Compiler["wing compile"]
    
    subgraph "Compilation Process"
        Compiler
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking\n(preflight/inflight)"]
        AccessCheck["Access Control Checking"]
        IAMGen["IAM Policy Generation"]
        
        Compiler --> TypeCheck --> PhaseCheck --> AccessCheck --> IAMGen
    end
    
    subgraph "Generated Artifacts"
        TF["Terraform main.tf.json"]
        JS["JavaScript (.js)"]
        SimFile[".wsim File"]
    end
    
    Compiler --> TF & JS & SimFile
    
    subgraph "Execution/Deployment"
        CLI["wing deploy"]
        Console["Wing Console"]
        TFCli["terraform apply"]
    end
    
    TF --> TFCli
    TF --> CLI
    SimFile --> Console
    
    TFCli --> CloudResources["Provisioned Cloud Resources"]
    CLI --> CloudResources
```

Sources:
- [README.md:52-54]()
- [docs/docs/02-concepts/05-simulator.md:27-106]()
- [docs/contributing/998-archived/01-compile-targets.md:10-32]()

## Local Development with the Simulator

One of Wing's key features is its local simulator, which allows developers to test applications without deploying to the cloud:

```mermaid
flowchart TB
    WingSource[".w Files"] --> WingCompile["wing compile --platform sim"]
    
    WingCompile --> SimFile[".wsim File"]
    
    SimFile --> Simulator["Wing Simulator"]
    
    subgraph "Simulator Components"
        Resources["Simulated Resources\n(BucketImpl, QueueImpl, etc.)"]
        Console["Wing Console UI"]
        Traces["Resource Traces"]
        RESTAPIs["Simulated REST APIs"]
    end
    
    Simulator --> Resources
    Simulator --> Console
    Resources --> Traces
    Resources --> RESTAPIs
    
    subgraph "Simulator APIs"
        TreeAPI["sim.tree()"]
        GetResourceAPI["sim.getResource()"]
        TracesAPI["sim.listTraces()"]
    end
    
    Simulator --> TreeAPI & GetResourceAPI & TracesAPI
```

Sources:
- [README.md:96-98]()
- [docs/docs/02-concepts/05-simulator.md:15-19]()
- [docs/docs/02-concepts/05-simulator.md:39-107]()

## Cloud Provider Support

Wing currently supports multiple cloud providers with varying levels of maturity:

| Cloud Provider | Support Level | Deployment Target Flag |
|----------------|---------------|------------------------|
| AWS            | Full          | `--target tf-aws`      |
| Azure          | Partial       | `--target tf-azure`    |
| GCP            | Partial       | `--target tf-gcp`      |
| Simulator      | Full          | `--target sim`         |

Not all Wing SDK resources are available on every cloud provider. The compatibility matrix for specific cloud resources can be found in the documentation.

Sources:
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md:11-16]()
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md:13-14]()
- [docs/contributing/998-archived/01-compile-targets.md:24-27]()

## Developer Tools

### Wing CLI

The Wing CLI is the primary interface for working with Wing applications:

```
wing compile <entrypoint>     # Compile a Wing program
wing test <entrypoint>        # Run Wing tests
wing deploy <entrypoint>      # Deploy a Wing program to the cloud
```

### Wing Console

The Wing Console provides a visual interface for interacting with simulated Wing applications, allowing developers to visualize resource relationships and interact with them directly.

### VS Code Extension

The VS Code extension provides IDE features for Wing development, including syntax highlighting, code completion, and error checking.

Sources:
- [README.md:111-113]()
- [docs/contributing/02-maintainers/050-operations.md:18-25]()
- [docs/docs/01-start-here/06-learn-more.md:10-17]()

## Key Features

Wing includes several features that make it well-suited for cloud development:

- **Cloud services as first-class citizens** with dedicated phase modifiers
- **Wing Cloud Library** providing a standard set of portable cloud resources
- **Custom platforms** for customizing infrastructure definitions and policy checks
- **JavaScript interoperability** for leveraging existing JS libraries
- **Automatic IAM policy generation** based on the code's resource usage
- **Local simulator** for testing without cloud deployment
- **JSON as a primitive type** with schema validation support
- **Immutability by default** and safety from nulls/undefined

Sources:
- [README.md:89-99]()
- [docs/docs/999-faq/010-good-fit.md:8-22]()

## Project Structure

Wing is managed as a monorepo using modern JavaScript tooling:

- **pnpm** for package management
- **turbo** for task orchestration
- **projen** for project generation

The project includes several key packages:
- `@winglang/sdk` - The Wing SDK containing cloud resources
- `winglang` - The Wing compiler and CLI
- VS Code extension for developer tooling

Sources:
- [docs/contributing/02-maintainers/050-operations.md:19-24]()
- [README.md:133-138]()

---

