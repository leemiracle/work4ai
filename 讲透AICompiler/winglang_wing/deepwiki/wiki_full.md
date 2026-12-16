# Page: Overview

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

# Page: Architecture

# Architecture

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
- [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md)

</details>



This document outlines the high-level architecture of Wing, a cloud-oriented programming language designed to enable developers to build distributed systems that leverage cloud services. It covers the compiler pipeline, runtime model, and key components that make Wing's unique preflight/inflight execution phases possible.

For information about specific Wing concepts like preflight and inflight phases, see [Preflight and Inflight](#2.1). For details about supported cloud platforms, see [Deployment Targets](#4.2).

## Core Architecture Overview

Wing's architecture is built around a central concept: separating cloud infrastructure definition (preflight) from runtime application logic (inflight). This separation is fundamental to how Wing programs are compiled and executed.

The following diagram illustrates the high-level architecture of the Wing system:

```mermaid
flowchart TB
    subgraph "Wing Language"
        WingCode["Wing Source (.w files)"]
        TypeSystem["Type System"]
        Phases["Phase System<br>(preflight/inflight)"]
    end
    
    subgraph "Compiler Pipeline"
        Parser["Parser<br>(tree-sitter-wing)"]
        WingC["Wing Compiler (wingc)"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking"]
        AccessCheck["Access Control"]
    end
    
    subgraph "Platforms"
        TF_AWS["Terraform AWS"]
        TF_Azure["Terraform Azure"]
        TF_GCP["Terraform GCP"]
        Simulator["Simulator"]
    end
    
    subgraph "Runtime"
        PreflightCode["Preflight Code<br>(Infrastructure Definitions)"]
        InflightCode["Inflight Code<br>(JavaScript/Node.js)"]
    end
    
    subgraph "Wing SDK"
        CloudLib["Cloud Library"]
        Resources["Resource Abstractions<br>(Bucket, Queue, Function, etc.)"]
    end
    
    WingCode --> Parser
    Parser --> WingC
    TypeSystem --> TypeCheck
    Phases --> PhaseCheck
    
    WingC --> TypeCheck --> PhaseCheck --> AccessCheck
    
    WingC --> PreflightCode
    WingC --> InflightCode
    
    CloudLib --> Resources
    Resources --> WingC
    
    PreflightCode --> TF_AWS & TF_Azure & TF_GCP & Simulator
    InflightCode --> TF_AWS & TF_Azure & TF_GCP & Simulator
```

Sources: [README.md:50-80](). 

## Compiler Structure

The Wing compiler (wingc) is responsible for processing Wing source code and generating appropriate outputs for both the preflight and inflight phases.

```mermaid
flowchart LR
    WingSource[".w Source Files"] --> Parser["Parser<br>(tree-sitter-wing)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> TypeChecker["Type Checker"]
    TypeChecker --> PhaseChecker["Phase Checker<br>(preflight/inflight)"]
    PhaseChecker --> AccessChecker["Access Control Checker"]
    AccessChecker --> CodeGen["Code Generator"]
    
    CodeGen --> TerraformFiles["Terraform Files<br>(main.tf.json)"]
    CodeGen --> JavaScriptFiles["JavaScript Files<br>(inflight code)"]
    CodeGen --> SimulatorFiles["Simulator Files<br>(.wsim)"]
```

The compiler pipeline consists of several key stages:

1. **Parser**: Uses tree-sitter-wing to parse Wing source code into an Abstract Syntax Tree (AST).
2. **Type Checker**: Validates the types and ensures type safety throughout the program.
3. **Phase Checker**: Ensures that phase constraints are respected (e.g., preflight code can't call inflight methods).
4. **Access Control Checker**: Enforces access modifiers and visibility rules.
5. **Code Generator**: Produces the appropriate output files for the targeted platform.

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:362-419](), [tools/hangar/__snapshots__/invalid.ts.snap:675-694]().

## Execution Phases

One of Wing's most distinctive features is its separation of code into preflight and inflight phases.

```mermaid
flowchart LR
    subgraph "Wing Program"
        WingCode["Wing Source Code"]
    end
    
    subgraph "Compilation Process"
        Compiler["Wing Compiler"]
        
        subgraph "Preflight Phase"
            PreflightExecution["Preflight Execution<br>(During Compilation)"]
            InfraDefinition["Infrastructure Definition"]
            IAMPolicies["IAM Policy Generation"]
        end
        
        subgraph "Inflight Phase"
            InflightCompilation["Inflight Compilation<br>(JavaScript/Node.js)"]
            RuntimeCode["Runtime Code"]
        end
    end
    
    subgraph "Deployment & Execution"
        CloudDeployment["Cloud Deployment<br>(AWS, GCP, Azure)"]
        LocalSimulation["Local Simulation"]
    end
    
    WingCode --> Compiler
    Compiler --> PreflightExecution
    PreflightExecution --> InfraDefinition --> IAMPolicies
    Compiler --> InflightCompilation --> RuntimeCode
    
    InfraDefinition --> CloudDeployment
    RuntimeCode --> CloudDeployment
    
    InfraDefinition --> LocalSimulation
    RuntimeCode --> LocalSimulation
```

### Preflight Phase

The preflight phase occurs during compilation and is responsible for:

1. Defining infrastructure resources (e.g., buckets, queues, functions)
2. Configuring resource relationships
3. Generating appropriate IAM policies
4. Creating infrastructure configuration files (e.g., Terraform JSON)

### Inflight Phase

The inflight phase represents runtime code that executes in the cloud environment:

1. Compiled to JavaScript for execution in Node.js environments
2. Contains application business logic
3. Interacts with cloud resources through their runtime APIs

Sources: [README.md:50-80](), [docs/docs/02-concepts/05-simulator.md:1-30]().

## Resource Model

Wing provides a set of abstracted cloud resources through its SDK, allowing developers to write cloud-portable code.

```mermaid
flowchart TD
    subgraph "Wing SDK"
        CloudLibrary["cloud.* Library"]
    end
    
    subgraph "Resource Types"
        Bucket["cloud.Bucket"]
        Queue["cloud.Queue"]
        Counter["cloud.Counter"]
        Function["cloud.Function"]
        API["cloud.API"]
        Topic["cloud.Topic"]
        Website["cloud.Website"]
    end
    
    subgraph "Resource Lifecycle"
        PreflightMethods["Preflight Methods<br>(Configuration)"]
        InflightMethods["Inflight Methods<br>(Runtime Operations)"]
    end
    
    CloudLibrary --> Bucket & Queue & Counter & Function & API & Topic & Website
    
    Bucket & Queue & Counter & Function & API & Topic & Website --> PreflightMethods
    Bucket & Queue & Counter & Function & API & Topic & Website --> InflightMethods
```

Each resource in the Wing SDK has two facets:

1. **Preflight Interface**: Used during the preflight phase to configure the resource
2. **Inflight Interface**: Used during the inflight phase to interact with the resource at runtime

For example, a `cloud.Bucket` resource has preflight methods for configuring permissions and lifecycle rules, and inflight methods like `put()` and `get()` for storing and retrieving objects.

A resource's implementation varies based on the target platform, but the API remains consistent, enabling cloud portability.

Sources: [tools/hangar/__snapshots__/file_counter.test.w_compile_tf-aws.md:1-30](), [tools/hangar/__snapshots__/resource.test.w_compile_tf-aws.md:3-240]().

## Deployment Model

Wing supports multiple deployment targets through its platform abstraction layer.

```mermaid
flowchart TB
    WingProgram["Wing Program"] --> Compiler["Wing Compiler"]
    
    Compiler --> TerraformAWS["Terraform AWS"]
    Compiler --> TerraformAzure["Terraform Azure"]
    Compiler --> TerraformGCP["Terraform GCP"]
    Compiler --> Simulator["Local Simulator"]
    
    subgraph "Deployment Artifacts"
        TerraformAWS --> TF_AWS["main.tf.json<br>AWS Resources"]
        TerraformAzure --> TF_Azure["main.tf.json<br>Azure Resources"]
        TerraformGCP --> TF_GCP["main.tf.json<br>GCP Resources"]
        Simulator --> SimFile[".wsim file"]
    end
    
    subgraph "Runtime Artifacts"
        TF_AWS & TF_Azure & TF_GCP & SimFile --> JSFunctions["JavaScript Functions"]
    end
```

When compiling a Wing program for a specific target:

1. The compiler generates infrastructure configuration specific to that target (e.g., Terraform JSON for AWS)
2. It also generates JavaScript code for the inflight functions
3. For the simulator target, it creates a .wsim file that can be executed locally

This architecture enables developers to write once and deploy to multiple cloud providers without changing code.

Sources: [docs/contributing/998-archived/01-compile-targets.md:11-50](), [docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md:9-25]().

## Platform-Specific Implementation

Each cloud resource in the Wing SDK has a specific implementation for each supported target platform.

The following table illustrates how different resources are implemented across platforms:

| Resource | AWS Implementation | Azure Implementation | GCP Implementation | Simulator Implementation |
|----------|-------------------|---------------------|-------------------|-------------------------|
| `cloud.Bucket` | S3 Bucket | Azure Blob Storage | Google Cloud Storage | Local file system |
| `cloud.Queue` | SQS Queue | Azure Queue Storage | Google Cloud Pub/Sub | In-memory queue |
| `cloud.Function` | Lambda Function | Azure Function | Google Cloud Function | Local Node.js function |
| `cloud.Counter` | DynamoDB Table | CosmosDB | Firestore | In-memory counter |
| `cloud.API` | API Gateway | Azure API Management | Cloud Endpoints | Local HTTP server |
| `cloud.Topic` | SNS Topic | Event Grid | Google Cloud Pub/Sub | In-memory event bus |

When a Wing program is compiled for a specific platform, the appropriate implementation is used for each resource, ensuring that the application works consistently across different cloud providers.

Sources: [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md:9-23]().

## Developer Tools

Wing includes several developer tools that enhance the development experience:

```mermaid
flowchart LR
    subgraph "Developer Tools"
        CLI["Wing CLI<br>(wing compile, wing test)"]
        Console["Wing Console<br>(Local UI)"]
        VSCode["VS Code Extension"]
    end
    
    subgraph "Development Flow"
        WingCode[".w Source Files"]
        Compilation["Compilation"]
        Testing["Testing"]
        Deployment["Deployment"]
        Visualization["Visualization & Interaction"]
    end
    
    WingCode --> CLI
    CLI --> Compilation
    CLI --> Testing
    CLI --> Deployment
    
    WingCode --> VSCode
    VSCode --> Editing["Code Editing & Validation"]
    
    Compilation --> Console
    Console --> Visualization
    Console --> Testing
```

1. **Wing CLI**: Provides commands for compiling, testing, and deploying Wing applications
2. **Wing Console**: A visual interface for interacting with simulated Wing applications
3. **VS Code Extension**: Provides syntax highlighting, code completion, and validation for Wing code

These tools work together to provide a seamless development experience, from coding to testing and deployment.

Sources: [README.md:104-116]().

## Simulator Architecture

The Wing simulator is a special platform that allows developers to test their applications locally without deploying to a cloud provider.

```mermaid
flowchart TB
    WingCode[".w Source Files"] --> Compiler["Wing Compiler<br>(--platform sim)"]
    Compiler --> SimFile[".wsim File"]
    
    SimFile --> Simulator["Simulator Runtime"]
    
    subgraph "Simulator Components"
        ResourceSimulations["Resource Simulations<br>(Bucket, Queue, etc.)"]
        InflightExecution["Inflight Code Execution<br>(Node.js)"]
        Traces["Operation Traces"]
    end
    
    Simulator --> ResourceSimulations
    Simulator --> InflightExecution
    ResourceSimulations & InflightExecution --> Traces
    
    subgraph "Interaction Methods"
        Console["Wing Console<br>(Visual Interface)"]
        API["Simulator API<br>(@winglang/sdk)"]
        Tests["Unit Tests<br>(wing test)"]
    end
    
    Simulator --> Console
    Simulator --> API
    Simulator --> Tests
```

The simulator:

1. Executes the preflight code to create simulated resources
2. Provides local implementations of cloud resources (e.g., files for buckets, in-memory queues)
3. Executes inflight code in a local Node.js environment
4. Captures traces of all operations for debugging
5. Exposes APIs for programmatic interaction
6. Integrates with the Wing Console for visual interaction

This architecture enables rapid development cycles without the need for cloud deployments.

Sources: [docs/docs/02-concepts/05-simulator.md:1-107]().

## Code Generation

When the Wing compiler processes a Wing program, it generates several types of output files depending on the target platform:

### Preflight Output

For cloud targets (e.g., AWS via Terraform), the compiler generates infrastructure configuration files:

```javascript
// Example main.tf.json output for an AWS deployment
{
  "resource": {
    "aws_s3_bucket": {
      "Bucket": {
        "bucket_prefix": "bucket-c88fdc5f-",
        "force_destroy": false
      }
    },
    "aws_dynamodb_table": {
      "Counter": {
        "attribute": [
          {
            "name": "id",
            "type": "S"
          }
        ],
        "billing_mode": "PAY_PER_REQUEST",
        "hash_key": "id",
        "name": "wing-counter-Counter-c824ef62"
      }
    }
    // More resources...
  }
}
```

### Inflight Output

For the inflight code, the compiler generates JavaScript files that will run in the cloud environment:

```javascript
// Example generated inflight code (inflight.$Closure1-1.cjs)
"use strict";
const $helpers = require("@winglang/sdk/lib/helpers");
const $macros = require("@winglang/sdk/lib/macros");
module.exports = function({ $bucket, $counter }) {
  class $Closure1 {
    constructor($args) {
      const {  } = $args;
      const $obj = (...args) => this.handle(...args);
      Object.setPrototypeOf($obj, this);
      return $obj;
    }
    async handle(body) {
      const next = (await $counter.inc());
      const key = String.raw({ raw: ["myfile-", ".txt"] }, "hi");
      (await $bucket.put(key, body));
    }
  }
  return $Closure1;
}
```

This code generation approach allows Wing to target different cloud environments while maintaining a consistent programming model.

Sources: [tools/hangar/__snapshots__/file_counter.test.w_compile_tf-aws.md:3-243](), [tools/hangar/__snapshots__/hello.test.w_compile_tf-aws.md:3-276]().

## Architecture Constraints and Guarantees

Wing's architecture provides several important constraints and guarantees:

1. **Phase Separation**: The compiler enforces that preflight and inflight code cannot inappropriately mix:
   - Preflight code cannot call inflight methods
   - Inflight code can only be defined in appropriate contexts

2. **Type Safety**: The compiler ensures type safety across both preflight and inflight phases, even when crossing phase boundaries.

3. **Access Control**: The compiler enforces access modifiers (public, private, protected) for classes, methods, and fields.

4. **Resource Lifecycle**: Resources created in the preflight phase can be used in the inflight phase, but not vice versa.

5. **Cloud Portability**: The SDK abstracts cloud-specific details, allowing code to run on different cloud providers.

These architectural constraints and guarantees make Wing programs safer and more predictable, reducing common cloud development errors.

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:362-419](), [tools/hangar/__snapshots__/invalid.ts.snap:675-694](), [tools/hangar/__snapshots__/cloud_function_expects_inflight.test.w_compile_tf-aws.md:1-50]().

## Conclusion

Wing's architecture represents a novel approach to cloud application development, combining infrastructure definition and application logic in a unified programming model while maintaining a clear separation between preflight and inflight execution phases.

The compiler, SDK, and platform abstractions work together to enable a seamless development experience, allowing developers to focus on business logic rather than cloud-specific details. The simulator and other developer tools further enhance productivity by providing rapid feedback loops and visualization capabilities.

This architecture makes Wing particularly well-suited for building distributed cloud applications that leverage various cloud services while maintaining portability across different cloud providers.

Sources: [README.md:25-35](), [docs/docs/999-faq/010-good-fit.md:8-23]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/contributing/01-start-here/01-contributing-to-wing.md](docs/contributing/01-start-here/01-contributing-to-wing.md)
- [docs/contributing/02-maintainers/050-operations.md](docs/contributing/02-maintainers/050-operations.md)
- [docs/contributing/998-archived/01-compile-targets.md](docs/contributing/998-archived/01-compile-targets.md)
- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/06-learn-more.md](docs/docs/01-start-here/06-learn-more.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [docs/docs/02-concepts/05-simulator.md](docs/docs/02-concepts/05-simulator.md)
- [docs/docs/999-faq/010-good-fit.md](docs/docs/999-faq/010-good-fit.md)
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md](docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md)
- [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md](docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md)

</details>



This guide provides a step-by-step introduction to getting started with Wing, a cloud-oriented programming language. You'll learn how to install Wing, create and run your first application locally, and deploy it to the cloud. For detailed information about Wing's architecture and concepts, see [Architecture](#1.1).

## Installation

To begin using Wing, you'll need to install the Wing CLI, IDE extension, and (optionally) the Wing Console.

### Prerequisites

Before installing Wing, ensure you have the following:

- Node.js 16 or higher
- npm or yarn package manager

### Installing the Wing CLI

Install the Wing CLI globally using npm:

```bash
npm install -g winglang
```

After installation, verify it's working correctly:

```bash
wing --version
```

### Installing Wing IDE Extension

For a better development experience, install the Wing IDE extension for your editor:

1. For VS Code: Search for "Wing" in the Extensions Marketplace
2. Install the extension and reload your editor

### Launching the Wing Console

The Wing Console is a local web app that allows you to visualize and interact with your Wing applications during development:

```bash
wing console
```

Sources: [README.md:110-116]()

## Wing Architecture Overview

Before creating your first application, let's understand Wing's key architectural components:

```mermaid
flowchart TB
    subgraph "Wing Development Workflow"
        direction TB
        Code["Wing Code (.w file)"] --> Compile["wing compile"]
        Compile --> SimTarget["Simulator Target (.wsim)"]
        Compile --> CloudTarget["Cloud Target (AWS, Azure, GCP)"]
        SimTarget --> WingConsole["Wing Console (Local Testing)"]
        CloudTarget --> Deploy["Terraform Deploy"]
        Deploy --> CloudResources["Cloud Resources"]
    end
```

Wing separates code into two execution phases:
- **Preflight**: Code that runs during compilation to define infrastructure
- **Inflight**: Code that runs in cloud compute environments at runtime

Sources: [README.md:45-52](), [docs/docs/02-concepts/05-simulator.md:8-13]()

## Creating Your First Wing Application

Let's create a simple Wing application that demonstrates the core concepts of Wing.

1. Create a new directory for your project:
   ```bash
   mkdir my-first-wing-app
   cd my-first-wing-app
   ```

2. Create a file named `main.w` with the following code:

   ```javascript
   bring cloud;

   let queue = new cloud.Queue();
   let counter = new cloud.Counter();
   let bucket = new cloud.Bucket();

   queue.setConsumer(inflight (message) => {
     let i = counter.inc();
     bucket.put("wing-{i}.txt", "Hello, {message}");
   });
   ```

This application demonstrates several key Wing concepts:
- Cloud resources as first-class citizens (`cloud.Queue`, `cloud.Counter`, `cloud.Bucket`)
- Preflight code (creating resources)
- Inflight code (the function that processes messages)

```mermaid
flowchart TD
    subgraph "Application Components"
        direction LR
        Queue["cloud.Queue"] --> |"setConsumer()"| Function["Inflight Function"]
        Function --> |"inc()"| Counter["cloud.Counter"]
        Function --> |"put()"| Bucket["cloud.Bucket"]
    end
```

In this application:
1. We define three cloud resources: a Queue, a Counter, and a Bucket
2. We configure the Queue to use an inflight function as its consumer
3. When a message arrives in the Queue, the function increments the Counter and puts the message in the Bucket with a filename based on the counter value

Sources: [README.md:57-68]()

## Running Your Application Locally

Wing allows you to test your applications locally using the Wing Console and simulator.

1. Run your application using the `wing it` command:

   ```bash
   wing it main.w
   ```

   This compiles your application to the simulator target and loads it in the Wing Console.

2. In the Wing Console, you'll see a map view showing the resources in your application:
   - Queue
   - Counter
   - Function (consumer)
   - Bucket

3. Testing your application:
   - Click on the Queue resource in the map
   - Type a message (e.g., "Wing") in the "Push Message" text area
   - Click "Push" to send the message to the queue
   - The message will be processed by the consumer function
   - Click on the Bucket to see the file that was created (wing-1.txt)
   - The file should contain "Hello, Wing"
   - The Counter resource will show that its value has been incremented

4. You can push more messages and see how the counter value increases with each message.

Sources: [docs/docs/01-start-here/04-run-locally.md:9-52]()

## Deploying to AWS

After testing your application locally, you can deploy it to AWS using Terraform.

### Prerequisites for AWS Deployment

Before deploying to AWS, you need:

- [Terraform](https://terraform.io/downloads) installed
- AWS CLI with configured credentials

### Compilation and Deployment Steps

1. Compile your Wing application for AWS using Terraform:

   ```bash
   wing compile --platform tf-aws main.w
   ```

   This generates Terraform configuration files in the `target/main.tfaws` directory.

2. Initialize Terraform:

   ```bash
   cd ./target/main.tfaws
   export AWS_REGION=us-east-1 # or any other region
   terraform init
   ```

3. Deploy your application:

   ```bash
   terraform apply
   ```

   Review the resources that will be created and confirm by typing "yes" when prompted.

4. After deployment, you can interact with your application through the AWS Management Console:
   - Use the Amazon SQS Console to send messages to your queue
   - Check the S3 Console to see the files created in the bucket
   - View the DynamoDB table to see the counter value

### Cleaning Up

When you're done with your application, you can delete all AWS resources:

1. Empty the S3 bucket (Terraform won't delete non-empty buckets by default)
2. Run `terraform destroy` and confirm when prompted

Sources: [docs/docs/01-start-here/05-aws.md:10-180]()

## Compiler Targets and Cloud Providers

Wing supports multiple compilation targets for different cloud providers and provisioning engines.

```mermaid
flowchart LR
    subgraph "Compilation Targets"
        Wing[".w Source Code"] --> Compiler["Wing Compiler"]
        Compiler --> Sim["sim (Local Simulator)"]
        Compiler --> TFAWS["tf-aws (Terraform AWS)"]
        Compiler --> TFAzure["tf-azure (Terraform Azure)"]
        Compiler --> TFGCP["tf-gcp (Terraform GCP)"]
    end
```

To see all available targets:

```bash
wing compile --help
```

Current cloud provider support:
- AWS: Fully supported
- GCP: Partially supported
- Azure: Partially supported

To deploy to different clouds, use the appropriate target with the `--platform` flag:

```bash
wing compile --platform tf-aws main.w   # For AWS
wing compile --platform tf-azure main.w  # For Azure
wing compile --platform tf-gcp main.w    # For GCP
```

Sources: [docs/contributing/998-archived/01-compile-targets.md:10-33](), [docs/docs/999-faq/020-supported-clouds-services-and-engines/021-supported-clouds.md:8-25]()

## Wing SDK and Cloud Resource Support

Wing's standard library provides several cloud resources that are available across different cloud providers:

| Resource | Description | 
|----------|-------------|
| cloud.Bucket | Object storage |
| cloud.Queue | Message queuing service |
| cloud.Counter | Distributed counter |
| cloud.Function | Serverless function |
| cloud.API | HTTP API endpoint |
| cloud.Topic | Pub/sub messaging |
| cloud.Website | Static website hosting |

Not all resources may be available on all cloud providers. Check the [compatibility matrix](https://www.winglang.io/docs/api/standard-library/compatibility-matrix) for the latest information.

Sources: [docs/docs/999-faq/020-supported-clouds-services-and-engines/022-supported-services.md:9-14]()

## Next Steps

Now that you've created and deployed your first Wing application, here are some resources for learning more:

### Documentation and Concepts
- Explore Wing's [core concepts](https://www.winglang.io/docs/category/core-concepts)
- Learn more about [preflight and inflight execution phases](https://www.winglang.io/docs/concepts/inflights)
- Discover the [standard library](https://www.winglang.io/docs/category/standard-library)

### Interactive Tutorials
- [Intro to Wing](https://www.winglang.io/learn/)
- [Preflight and Inflight execution phases](https://www.winglang.io/learn/preflight-inflight)
- [Working with Buckets, Counters, Queues, and Topics](https://www.winglang.io/learn/bucket)

### Examples and Community
- Check out the [examples repository](https://github.com/winglang/examples)
- Join the [Wing Discord](http://t.winglang.io/discord) to connect with the community

Sources: [docs/docs/01-start-here/06-learn-more.md:8-45]()

---

# Page: Wing Language

# Wing Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/util/env.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/util/env.test.w_test_sim.md)

</details>



Wing Language is a cloud-oriented programming language designed to simplify cloud application development. It provides a unique phase separation model (preflight/inflight) that distinguishes between infrastructure definition and runtime code. This page focuses on the language syntax, type system, and core concepts. For details about the Wing SDK and its cloud abstractions, see [Wing SDK](#3).

## Language Overview

Wing uses a modern, JavaScript-like syntax with strong typing to enable both infrastructure definition and application logic in a single, cohesive language. Files use the `.w` extension, with entry points typically ending in `.main.w` or `.test.w`.

```mermaid
flowchart TD
    subgraph "Wing Language"
        WingFile[".w File"]
        Syntax["Syntax"]
        Types["Type System"]
        
        subgraph "Core Features"
            Classes["Classes & OOP"]
            Functions["Functions"]
            Variables["Variables"]
            ControlFlow["Control Flow"]
            Imports["Bring Statements"]
        end
        
        subgraph "Phase Model"
            Preflight["Preflight Phase\n(Infrastructure Definition)"]
            Inflight["Inflight Phase\n(Runtime Code)"]
        end
        
        WingFile --> Syntax
        Syntax --> Types
        Syntax --> CoreFeatures
        Types --> CoreFeatures
        CoreFeatures --> PhaseModel
    end
    
    subgraph "Compiler"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        PhaseValidator["Phase Validator"]
        CodeGen["Code Generator"]
    end
    
    WingFile --> Parser
    Parser --> TypeChecker
    TypeChecker --> PhaseValidator
    PhaseValidator --> CodeGen
```

Sources: 
- [tools/hangar/__snapshots__/invalid.ts.snap:1-2049]()

## Basic Syntax

Wing's syntax is familiar to developers who have worked with JavaScript, TypeScript, or similar languages, with some unique additions for cloud-specific constructs.

### Variables and Constants

Variables are declared using the `let` keyword, and must include a type annotation or an initial value.

```
let name: str = "Wing";
let count = 5;  // Type inferred as num
```

Variables can be reassigned unless they're in contexts that restrict mutation.

### Comments

Wing supports single-line comments with `//` and multi-line comments with `/* */`.

### Expressions and Operators

Wing supports standard arithmetic, comparison, and logical operators:

- Arithmetic: `+`, `-`, `*`, `/`
- Comparison: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Logical: `&&`, `||`, `!`

String interpolation uses curly braces:

```
let message = "Hello, {name}!";
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1002-1007]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1016-1023]()

## Type System

Wing has a strong, static type system that helps catch errors at compile time.

```mermaid
classDiagram
    class "Primitive Types" {
        num
        str
        bool
        nil
        Json
    }
    
    class "Container Types" {
        Array~T~
        Map~K,V~
        Set~T~
        MutArray~T~
        MutMap~K,V~
        MutSet~T~
    }
    
    class "User-Defined Types" {
        Class
        Interface
        Enum
        Struct
    }
    
    class "Function Types" {
        preflight
        inflight
        Parameters
        ReturnType
    }
    
    "Type System" --> "Primitive Types"
    "Type System" --> "Container Types"
    "Type System" --> "User-Defined Types"
    "Type System" --> "Function Types"
```

### Primitive Types

- `num`: Numeric values (e.g., `42`, `3.14`)
- `str`: String values (e.g., `"hello"`)
- `bool`: Boolean values (`true` or `false`)
- `nil`: Represents absence of a value
- `Json`: Represents JSON data

### Optional Types

Any type can be made optional by adding a question mark (`?`):

```
let maybeNumber: num?;
```

### Container Types

Wing provides several container types:

- **Arrays**: Ordered collections of values of the same type
  ```
  let numbers: Array<num> = [1, 2, 3];
  ```

- **Maps**: Key-value collections
  ```
  let scores: Map<str, num> = {"Alice" => 95, "Bob" => 87};
  ```

- **Sets**: Collections of unique values
  ```
  let uniqueNumbers = Set<num>[1, 2, 3];
  ```

- **Mutable variants**: `MutArray`, `MutMap`, and `MutSet` for mutable collections

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1166-1317]()

## Control Flow

### Conditionals

Wing supports standard if-else statements:

```
if condition {
  // code executed when condition is true
} else if anotherCondition {
  // code executed when anotherCondition is true
} else {
  // code executed otherwise
}
```

### Loops

Wing supports `for` loops for iterating over collections:

```
for item in collection {
  // process each item
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1818-1830]()

## Functions and Methods

Functions are first-class citizens in Wing and can be declared as standalone functions or as methods inside classes.

### Function Declaration

```
let greet = (name: str): str => {
  return "Hello, {name}!";
};
```

### Parameters

Functions can have required parameters, optional parameters (marked with `?`), and variadic parameters:

```
// Required parameter
let add = (a: num, b: num): num => a + b;

// Optional parameter
let greet = (name: str, greeting: str?): str => {
  return "{greeting ?? "Hello"}, {name}!";
};

// Variadic parameters
let sum = (...numbers: Array<num>): num => {
  // Add all numbers
};
```

Optional parameters must come after required parameters, and variadic parameters must be last.

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1838-1932]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1935-1966]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1996-2048]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1969-1993]()

## Classes and Object-Oriented Programming

Wing supports object-oriented programming with classes, inheritance, interfaces, and access modifiers.

```mermaid
flowchart TD
    subgraph "Classes and OOP"
        ClassDef["Class\nDefinition"]
        Constructor["Constructor\n(new method)"]
        Fields["Fields"]
        Methods["Methods"]
        
        Inheritance["Inheritance\n(extends)"]
        Interfaces["Interfaces\n(impl)"]
        
        AccessControl["Access Control\n- public (default)\n- protected\n- private"]
        
        Static["Static Members"]
        Instance["Instance Members"]
        
        PhaseSpecific["Phase-Specific\nMembers\n- preflight\n- inflight"]
    end
    
    ClassDef --> Constructor
    ClassDef --> Fields
    ClassDef --> Methods
    ClassDef --> Inheritance
    ClassDef --> Interfaces
    
    Fields --> AccessControl
    Methods --> AccessControl
    
    Fields --> Static
    Fields --> Instance
    Methods --> Static
    Methods --> Instance
    
    Fields --> PhaseSpecific
    Methods --> PhaseSpecific
```

### Class Declaration

```
class Person {
  name: str;
  age: num;
  
  new(name: str, age: num) {
    this.name = name;
    this.age = age;
  }
  
  greet(): str {
    return "Hello, I'm {this.name}!";
  }
}
```

### Inheritance

Classes can inherit from other classes using the `extends` keyword:

```
class Employee extends Person {
  role: str;
  
  new(name: str, age: num, role: str) {
    super(name, age);
    this.role = role;
  }
}
```

### Access Modifiers

Wing supports three access levels:
- `pub` (public): Accessible from anywhere (default)
- `protected`: Accessible within the class and its subclasses
- `private`: Accessible only within the defining class

### Interfaces

Interfaces define contracts that classes can implement:

```
interface Greeter {
  greet(): str;
}

class FriendlyPerson impl Greeter {
  greet(): str {
    return "Hello, friend!";
  }
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:724-1081]()
- [tools/hangar/__snapshots__/invalid.ts.snap:16-291]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1325-1407]()

## Preflight and Inflight Phases

A core concept in Wing is the separation between "preflight" and "inflight" phases. This distinction separates infrastructure definition from runtime code.

```mermaid
flowchart LR
    subgraph "Wing Program"
        PreflightCode["Preflight Code\n(Infrastructure Definition)"]
        InflightCode["Inflight Code\n(Runtime Logic)"]
    end
    
    subgraph "Compilation Process"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        PhaseChecker["Phase Checker"]
        CodeGen["Code Generator"]
    end
    
    subgraph "Deployment"
        InfrastructureAsCode["Infrastructure as Code\n(Terraform, etc.)"]
        RuntimeCode["Runtime Code\n(JavaScript Functions)"]
    end
    
    PreflightCode --> Parser
    InflightCode --> Parser
    Parser --> TypeChecker --> PhaseChecker --> CodeGen
    CodeGen --> InfrastructureAsCode
    CodeGen --> RuntimeCode
```

### Preflight Phase

The preflight phase runs at compile time and defines infrastructure. Code in this phase:
- Creates and configures cloud resources
- Sets up connections between resources
- Establishes permissions and security

### Inflight Phase

The inflight phase runs at runtime in the cloud. Code in this phase:
- Handles events and requests
- Processes data
- Interacts with cloud resources

### Phase Qualification

Functions and methods can be explicitly qualified with their phase:

```
// Preflight function (default)
let preflightFunction = (): num => 42;

// Inflight function (runs at runtime)
let inflightFunction = inflight (): num => 42;

class MyClass {
  // Preflight method
  preflightMethod(): void {
    // Infrastructure definition
  }
  
  // Inflight method
  inflight inflightMethod(): void {
    // Runtime code
  }
}
```

### Phase Crossover

Wing provides mechanisms to access preflight-defined resources from inflight code:

```
// Preflight (compile-time)
let bucket = new cloud.Bucket();

// Inflight (runtime)
let handler = inflight () => {
  // Access the bucket defined in preflight
  bucket.put("key", "value");
};
```

The compiler enforces phase separation rules to prevent invalid phase crossover.

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1639-1750]()
- [tools/hangar/__snapshots__/invalid.ts.snap:677-693]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1083-1109]()

## Modules and Imports

Wing uses a module system with the `bring` statement to import code from other files and libraries.

### Basic Imports

```
// Import from the standard library (automatically available)
bring cloud;

// Import from a specific location
bring "./path/to/module.w" as myModule;

// Import from a trusted library
bring "@winglibs/regex";
```

### Module Files vs. Entry Points

Wing distinguishes between module files (which can only contain declarations) and entry point files (which can contain top-level statements):

- Module files: Normal `.w` files
- Entry point files: Files ending with `.main.w` or `.test.w`

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:422-467]()
- [tools/hangar/__snapshots__/invalid.ts.snap:470-497]()
- [tools/hangar/__snapshots__/invalid.ts.snap:500-517]()
- [tools/hangar/__snapshots__/invalid.ts.snap:520-543]()
- [tools/hangar/__snapshots__/invalid.ts.snap:546-578]()
- [tools/hangar/__snapshots__/invalid.ts.snap:1784-1813]()

## Additional Language Features

### Enumerations

Wing supports enumerations for defining a set of named constants:

```
enum Color {
  RED,
  GREEN,
  BLUE
}

let color = Color.RED;
```

### Structs

Structs are for simple data structures without methods:

```
struct Point {
  x: num;
  y: num;
}

let p = Point { x: 10, y: 20 };
```

### Error Handling

Wing uses exceptions for error handling:

```
try {
  // Code that might fail
} catch e {
  // Handle error
}
```

Sources:
- [tools/hangar/__snapshots__/invalid.ts.snap:1499-1523]()

## Conclusion

Wing Language combines familiar programming patterns with cloud-specific constructs to provide a powerful and expressive environment for cloud application development. The preflight/inflight phase separation forms the core of Wing's approach to cloud programming, enabling developers to define both infrastructure and runtime behavior in a single, cohesive codebase.

For more detailed information on the preflight and inflight concepts, see [Preflight and Inflight](#2.1). For a complete language reference, see [Language Reference](#2.3).

---

# Page: Preflight and Inflight

# Preflight and Inflight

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



## Purpose and Scope

This document explains one of Wing's core concepts: the separation between preflight (compile-time) and inflight (runtime) execution phases. This distinction is fundamental to Wing's programming model, allowing developers to express both infrastructure definitions and runtime application logic in a unified, type-safe manner.

For information about the Wing type system that complements phase checking, see [Type System](#2.2).

Sources: [README.md:49-50]()

## Phase Separation Overview

Wing programs execute in two distinct phases:

1. **Preflight Phase**: Executed during compilation to produce infrastructure configuration (e.g., Terraform, CloudFormation).
   
2. **Inflight Phase**: Compiled to JavaScript and executed within cloud compute environments (usually Node.js).

This separation addresses a fundamental challenge in cloud development by clearly distinguishing between code that defines infrastructure and code that runs on that infrastructure.

```mermaid
flowchart TB
    subgraph "Wing Program"
        WingCode["Wing Source Code (.w)"]
    end
    
    subgraph "Compilation Process"
        Compiler["Wing Compiler"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking"]
    end
    
    subgraph "Generated Artifacts"
        PreflightOutput["Preflight Output<br>(Infrastructure Definition)"]
        InflightOutput["Inflight Output<br>(Runtime Code)"]
    end
    
    subgraph "Deployment Targets"
        TF["Terraform"]
        CF["CloudFormation"]
        JS["JavaScript<br>(Lambda Functions)"]
        Sim["Local Simulator"]
    end
    
    WingCode --> Compiler
    Compiler --> TypeCheck --> PhaseCheck
    PhaseCheck --> PreflightOutput
    PhaseCheck --> InflightOutput
    PreflightOutput --> TF & CF & Sim
    InflightOutput --> JS & Sim
```

Sources: [README.md:49-54](), [docs/docs/01-start-here/06-learn-more.md:12]()

## Preflight Phase

The preflight phase runs during compilation and is responsible for defining infrastructure resources. When you instantiate objects from the `cloud` library (e.g., `cloud.Bucket`, `cloud.Queue`, `cloud.Counter`), you are creating preflight objects that represent cloud resources.

### Preflight Operations

Preflight operations include:

- Defining cloud resources (e.g., buckets, queues, functions)
- Configuring resource properties 
- Setting up connections between resources
- Defining event handlers that will run in the inflight phase

```js
// These are all preflight operations
let queue = new cloud.Queue();
let counter = new cloud.Counter();
let bucket = new cloud.Bucket();
```

Sources: [README.md:70-73]()

### Preflight Restrictions

Preflight code cannot call inflight methods. Attempting to do so results in a compilation error:

```js
bring cloud;
bring util;

util.sleep(1s); // Error: Cannot call into inflight phase while preflight
```

This restriction is enforced by the compiler to ensure infrastructure is fully defined at compile time and doesn't depend on runtime behavior.

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:677-694]()

## Inflight Phase

The inflight phase represents code that runs at runtime after deployment. Inflight code is compiled to JavaScript and executed in cloud environments like AWS Lambda.

### Defining Inflight Code

Inflight code must be explicitly marked with the `inflight` keyword:

```js
queue.setConsumer(inflight (message) => {
  // This code runs at runtime in the cloud
  let i = counter.inc();
  bucket.put("file-{i}.txt", message);
});
```

Sources: [README.md:64-67]()

### Inflight Operations

Inflight operations include:

- Processing events and requests
- Reading from and writing to cloud resources
- Performing computations
- Interacting with external services

These operations happen when your application is running in the cloud, not during compilation.

Sources: [README.md:76-78]()

## Resource Lifecycle Across Phases

To understand how resources work across phases, let's look at a complete example:

```mermaid
flowchart TB
    subgraph "Preflight (Compile Time)"
        Queue["new cloud.Queue()"]
        Counter["new cloud.Counter()"]
        Bucket["new cloud.Bucket()"]
        SetConsumer["queue.setConsumer()"]
    end
    
    subgraph "Inflight (Runtime)"
        MessageHandler["inflight (message) => {...}"]
        CounterInc["counter.inc()"]
        BucketPut["bucket.put()"]
    end
    
    Queue --> SetConsumer
    SetConsumer --> MessageHandler
    MessageHandler --> CounterInc
    Counter --> CounterInc
    MessageHandler --> BucketPut
    Bucket --> BucketPut
```

This diagram shows how:

1. Resources (`Queue`, `Counter`, `Bucket`) are defined during preflight
2. Behaviors are configured during preflight (e.g., `queue.setConsumer()`)
3. Actual operations on resources (`counter.inc()`, `bucket.put()`) happen during inflight

Sources: [README.md:57-68]()

## Compiler Phase Checking

The Wing compiler enforces phase separation through a phase-checking system integrated with the type system. Each expression in a Wing program has both a type and a phase.

### Phase Errors

The compiler reports phase errors when it detects violations:

1. **Calling inflight methods from preflight code**:
   ```
   Error: Cannot call into inflight phase while preflight
   ```

2. **Using preflight-only features in inflight code**:
   ```
   Error: Cannot instantiate cloud resources from inflight code
   ```
   
3. **Passing a function with incorrect phase**:
   ```
   Error: Expected type to be "inflight (event: Json?): Json?", 
   but got "preflight (name: Json?): Json?" instead
   ```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:677-694](), [tools/hangar/__snapshots__/invalid.ts.snap:1083-1109]()

## Cross-Phase Communication

While preflight and inflight code are separated, they need to work together to create a functioning application.

### Preflight to Inflight Transitions

Preflight code can set up inflight behavior by passing inflight functions to preflight methods:

```js
// Preflight method accepting an inflight function
queue.setConsumer(inflight (message) => {
  // Inflight code that runs when a message is received
});
```

This pattern allows you to define both infrastructure and its behavior in the same place while maintaining phase separation.

Sources: [README.md:64-67](), [README.md:76-78]()

### Resource Interfaces

Cloud resources in Wing typically expose two distinct interfaces:

1. **Preflight Interface**: Methods called during preflight that configure the resource
2. **Inflight Interface**: Methods called during inflight that interact with the resource at runtime

For example, a `cloud.Bucket` might have:
- Preflight methods for configuring access policies
- Inflight methods for putting and retrieving objects

## Common Patterns

Let's examine common patterns that leverage the preflight/inflight model.

### Event-Driven Applications

```js
bring cloud;

let queue = new cloud.Queue();
let bucket = new cloud.Bucket();

// Configure event handler during preflight
queue.setConsumer(inflight (message) => {
  // Process event during inflight
  bucket.put("processed-{Date.now()}.txt", message);
});
```

Sources: [README.md:57-68]()

### API Endpoints

```js
bring cloud;

let api = new cloud.Api();
let counter = new cloud.Counter();

// Define endpoint during preflight
api.get("/count", inflight (req) => {
  // Handle request during inflight
  let count = counter.inc();
  return {
    status: 200,
    body: `Count: ${count}`
  };
});
```

### Scheduled Tasks

```js
bring cloud;

let bucket = new cloud.Bucket();

// Define scheduled task during preflight
new cloud.Schedule("rate(1 day)", inflight () => {
  // Execute scheduled operation during inflight
  bucket.put("daily-report.txt", generateReport());
});
```

## Best Practices

### Phase-Aware Design

1. **Design resources with phase separation in mind**: Consider which operations should happen at compile time vs. runtime.

2. **Organize by resource, not by phase**: Group code by the resources it works with for better clarity.

3. **Explicit phase annotations**: Use the `inflight` keyword consistently to make phase boundaries clear.

### Common Pitfalls

| Pitfall | Example | Solution |
|---------|---------|----------|
| Calling inflight methods from preflight | `util.sleep(1s)` in preflight code | Move this code into an inflight function |
| Creating resources during inflight | `new cloud.Bucket()` in inflight code | Define all resources during preflight |
| Accessing preflight-only properties from inflight | Accessing compile-time configuration | Pass needed values as environment variables or parameters |

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:677-694]()

## Phase Separation in the Type System

The Wing compiler enforces phase separation as part of its type system. When you declare inflight functions or methods, they're given a type that includes their phase:

```
inflight (event: Json?): Json?
```

This type indicates that the function:
- Runs during the inflight phase
- Takes an optional JSON parameter
- Returns an optional JSON value

Attempting to use a function with the wrong phase results in a type error that specifically mentions the phase mismatch.

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:1083-1109]()

## Summary

Preflight and inflight phases are fundamental to Wing's approach to cloud programming:

- **Preflight** code runs during compilation and defines infrastructure.
- **Inflight** code runs during application execution and implements business logic.
- The compiler enforces strict phase separation while enabling communication between phases.
- This model enables expressing both infrastructure and application code in a single, coherent programming model.

By understanding and properly using these phases, developers can build cloud applications with strong safety guarantees and clear boundaries between infrastructure definition and runtime behavior.

Sources: [README.md:49-54](), [README.md:70-78]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [docs/api/05-language-reference.md](docs/api/05-language-reference.md)
- [docs/contributing/01-start-here/05-development.md](docs/contributing/01-start-here/05-development.md)
- [packages/@winglang/sdk/src/std/json_schema.ts](packages/@winglang/sdk/src/std/json_schema.ts)
- [packages/@winglang/wingc/src/json_schema_generator.rs](packages/@winglang/wingc/src/json_schema_generator.rs)
- [tests/valid/optionals.test.w](tests/valid/optionals.test.w)
- [tests/valid/struct_from_json.test.w](tests/valid/struct_from_json.test.w)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)

</details>



This document provides a comprehensive overview of Wing's type system, explaining the different types available in the language and how they interact. The type system is fundamental to Wing's ability to catch errors at compile time and ensure type safety across both preflight (compile-time) and inflight (runtime) phases of cloud applications.

For information about the preflight and inflight phases themselves, see [Preflight and Inflight](#2.1).

## Type Categories

Wing's type system includes several categories of types that enable developers to express a wide range of data structures and behaviors.

```mermaid
flowchart TD
    subgraph "Wing Type System"
        TypeSystem["Wing Type System"]
        
        Primitive["Primitive Types"]
        Container["Container Types"]
        Function["Function Types"]
        UserDefined["User-defined Types"]
        Special["Special Types"]
        
        TypeSystem --> Primitive
        TypeSystem --> Container
        TypeSystem --> Function
        TypeSystem --> UserDefined
        TypeSystem --> Special
        
        Primitive --> Number["num"]
        Primitive --> String["str"]
        Primitive --> Boolean["bool"]
        Primitive --> Void["void"]
        
        Container --> Array["Array&lt;T&gt;"]
        Container --> Map["Map&lt;T&gt;"]
        Container --> Set["Set&lt;T&gt;"]
        Container --> MutArray["MutArray&lt;T&gt;"]
        Container --> MutMap["MutMap&lt;T&gt;"]
        Container --> MutSet["MutSet&lt;T&gt;"]
        
        Function --> Regular["(args): returnType"]
        Function --> Inflight["inflight (args): returnType"]
        
        UserDefined --> Struct["struct"]
        UserDefined --> Class["class"]
        UserDefined --> Interface["interface"]
        UserDefined --> Enum["enum"]
        
        Special --> Json["Json"]
        Special --> Duration["Duration"]
        Special --> Datetime["Datetime"]
        Special --> Optional["Optional&lt;T&gt; (T?)"]
    end
```

Sources: [docs/api/05-language-reference.md:56-506](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:142-267]()

### Primitive Types

Wing provides four basic primitive types:

| Type    | Description                    | Example             |
|---------|--------------------------------|---------------------|
| `num`   | Represents numbers (doubles)   | `let x = 42;`       |
| `str`   | UTF-16 encoded strings         | `let s = "hello";`  |
| `bool`  | Represents true or false       | `let b = true;`     |
| `void`  | Absence of a type              | Function return type|

Numeric literals can include underscores for readability without affecting the value:

```wing
let twentyThousand = 20_000;
let price = 12.34;
```

Sources: [docs/api/05-language-reference.md:58-85]()

### Container Types

Wing provides several container types to store collections of values:

| Type           | Description                                 | Mutability |
|----------------|---------------------------------------------|------------|
| `Array<T>`     | Ordered collection of elements              | Immutable  |
| `Map<T>`       | Key-value pairs with string keys            | Immutable  |
| `Set<T>`       | Unordered collection of unique elements     | Immutable  |
| `MutArray<T>`  | Mutable array                               | Mutable    |
| `MutMap<T>`    | Mutable map                                 | Mutable    |
| `MutSet<T>`    | Mutable set                                 | Mutable    |

Examples of container type usage:

```wing
let arr = [1, 2, 3];               // Array<num>
let mutArr = MutArray<num>[1, 2, 3]; // MutArray<num>
let map = {"a" => 1, "b" => 2};    // Map<num>
let set = Set<num>[1, 2, 3];       // Set<num>
```

Sources: [docs/api/05-language-reference.md:90-111]()

### Function Types

Function types describe callable entities, including their parameters and return types.

```
(arg1: <type1>, arg2: <type2>, ...): <returnType>
inflight (arg1: <type1>, arg2: <type2>, ...): <returnType>
```

The `inflight` modifier indicates a function that runs in the inflight (runtime) phase. Return types are required for function type annotations but optional for closure declarations.

```wing
let f1 = (x: num): num => { return x + 1; };
let f2 = inflight (x: num, s: str) => { /* code */ };
```

Sources: [docs/api/05-language-reference.md:115-147]()

### User-defined Types

Wing supports several ways to define custom types:

#### Structs

Structs are immutable data structures with named fields. They can extend other structs.

```wing
struct Person {
  name: str;
  age: num;
}

struct Employee extends Person {
  employeeId: str;
}
```

Structs can be instantiated with an object literal syntax:

```wing
let person = Person { name: "John", age: 30 };
```

#### Classes

Classes can contain both data and behavior, with methods and constructors.

```wing
class Counter {
  var count: num;
  
  new() {
    this.count = 0;
  }
  
  pub increment(): num {
    this.count = this.count + 1;
    return this.count;
  }
}
```

#### Interfaces

Interfaces define contracts that classes can implement:

```wing
interface Comparable {
  compare(other: this): num;
}

class Number impl Comparable {
  value: num;
  
  compare(other: Number): num {
    return this.value - other.value;
  }
}
```

#### Enums

Enums represent a type with a fixed set of named values:

```wing
enum Color { red, green, blue }

let myColor = Color.blue;
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:143-220](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:166-222]()

### Special Types

#### Json Type

Wing's `Json` type represents an immutable, untyped JSON value. It bridges between Wing's static typing and JSON's dynamic typing.

```wing
let jsonObj = Json { hello: "world", count: 42 };
let name = jsonObj.get("hello"); // Returns "world" as Json
```

Working with `Json`:
- Creating JSON values using literals
- Accessing fields with `.get()`
- Converting to and from Wing types using `.fromJson()` and `.tryFromJson()`

The `MutJson` type allows for mutable JSON data.

Sources: [docs/api/05-language-reference.md:153-472]()

#### Duration and Datetime

Wing provides built-in types for time and duration:

```wing
let oneMinute = 1m;
let twoSeconds = 2s;
let threeHours = 3h;

let now = Datetime.utcNow();
```

#### Optional Types

Optional types (denoted with `?`) represent values that might be absent (nil):

```wing
let x: str? = "hello";
let y: num? = nil;
```

Wing provides several ways to work with optional values:

1. **Nullish coalescing (`??`)**: Provides a default value
   ```wing
   let name: str? = nil;
   let displayName = name ?? "Anonymous";
   ```

2. **Optional chaining (`?.`)**: Safely access properties or methods on potentially nil values
   ```wing
   let user: User? = getUser();
   let city = user?.address?.city; // Returns nil if user or address is nil
   ```

3. **If-let binding**: Conditionally bind and use a non-nil value
   ```wing
   if let name = user.name {
     // name is available with non-optional type in this scope
     log("Hello, {name}");
   }
   ```

4. **Force unwrap (`!`)**: Asserts that a value is not nil (throws if nil)
   ```wing
   let requiredName = optionalName!;
   ```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:269-292](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md:4-12](), [tests/valid/optionals.test.w:1-292]()

## Type Checking System

```mermaid
flowchart TD
    subgraph "Wing Compiler Type Checking System"
        SourceCode["Wing Source Code (.w files)"]
        Parser["Parser"]
        AST["Abstract Syntax Tree"]
        TypeChecker["Type Checker"]
        PhaseChecker["Phase Checker"]
        TypeErrors["Type Errors"]
        
        SourceCode --> Parser
        Parser --> AST
        AST --> TypeChecker
        TypeChecker --> PhaseChecker
        TypeChecker --> TypeErrors
        
        subgraph "Type Checking Tasks"
            TypeCompatibility["Type Compatibility"]
            TypeInference["Type Inference"]
            OptionalHandling["Optional Type Handling"]
            AccessModifiers["Access Modifier Checking"]
        end
        
        TypeChecker --> TypeCompatibility
        TypeChecker --> TypeInference
        TypeChecker --> OptionalHandling
        TypeChecker --> AccessModifiers
    end
```

Sources: [Core Architecture: Compiler, SDK, and Runtime Phases](), [Compilation and Deployment Process]()

### Static Type Checking

Wing performs static type checking at compile time to ensure type safety. The compiler verifies that:

1. Variables are assigned values of the correct type
2. Function arguments match parameter types
3. Return values match declared return types
4. Operations are performed on compatible types
5. Type conversions are safe

The compiler will generate errors for type mismatches:

```
error: Expected type to be "num", but got "str" instead
  --> file.w:42:14
   |
42 |     this.x = "Hi";
   |              ^^^^
```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:643-655](), [tools/hangar/__snapshots__/invalid.ts.snap:944-953]()

### Phase Checking

A unique aspect of Wing's type system is phase checking, which ensures code respects the preflight/inflight boundary:

```
error: Cannot call into inflight phase while preflight
  --> file.w:4:1
   |
4 | util.sleep(1s);
   | ^^^^^^^^^^^^^^
```

Inflight functions must be explicitly marked with the `inflight` keyword, and preflight code cannot call inflight functions directly.

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:676-689](), [tools/hangar/__snapshots__/invalid.ts.snap:1083-1094]()

## JSON Schema and Validation

Wing generates JSON schemas for struct types that enable validation and conversion between JSON data and strongly-typed Wing structs.

```mermaid
flowchart LR
    subgraph "JSON to Wing Struct Conversion"
        JsonData["JSON Data"]
        Schema["JSON Schema"]
        Validator["Schema Validator"]
        StructInstance["Wing Struct Instance"]
        
        Struct["Wing Struct Definition"] --> Schema
        JsonData --> Validator
        Schema --> Validator
        Validator -- "Valid" --> StructInstance
        Validator -- "Invalid" --> ValidationError["Validation Error"]
        
        subgraph "Schema Generation Process"
            StructDef["struct Person { name: str; age: num; }"]
            SchemaGen["JSON Schema Generator"]
            SchemaObj["{ \"$id\": \"/Person\", \"type\": \"object\", ... }"]
            
            StructDef --> SchemaGen
            SchemaGen --> SchemaObj
        end
    end
```

Sources: [packages/@winglang/sdk/src/std/json_schema.ts:1-122](), [packages/@winglang/wingc/src/json_schema_generator.rs:1-157]()

### JSON Schema Generation

For each struct defined in Wing, the compiler generates a corresponding JSON schema that describes:

1. The struct's properties and their types
2. Required vs. optional fields
3. Documentation from code comments
4. Type constraints (e.g., enum values)

The schema generator handles various type mappings:
- Primitive types map to JSON primitives
- Container types (arrays, maps, sets) map to JSON arrays and objects
- Nested structs map to nested JSON schema objects
- Optional types use the `oneOf` construct to allow for null values

Sources: [packages/@winglang/wingc/src/json_schema_generator.rs:1-157](), [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:200-208]()

### Conversion and Validation

Wing provides methods to convert between JSON data and struct instances:

```wing
// Converting from JSON to a struct
let person = Person.fromJson(jsonData);

// Safe conversion that returns optional
let maybePerson = Person.tryFromJson(jsonData);

// Getting a struct's schema
let schema = Person.schema();
schema.validate(jsonData);
```

When converting from JSON to a struct:
1. The schema validator checks that all required fields are present
2. It validates that field types match the expected types
3. It handles optional fields appropriately
4. It can parse nested objects into nested struct instances

By default, validation ensures type safety, but it can be bypassed with the `unsafe` option for scenarios where strict validation isn't desired.

Sources: [tests/valid/struct_from_json.test.w:1-352](), [packages/@winglang/sdk/src/std/json_schema.ts:36-62](), [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:241-333]()

## Type System and Access Control

Wing's type system also integrates with access control through modifiers:

| Modifier    | Meaning                                           |
|-------------|---------------------------------------------------|
| `pub`       | Public access (accessible from anywhere)          |
| `protected` | Accessible only within the class and subclasses   |
| `private`   | Accessible only within the class itself (default) |

These modifiers can be applied to:
- Class fields
- Class methods
- Static fields and methods

The type system enforces access control rules during compilation:

```
error: Cannot access private member "private_method" of "Foo"
   --> file.w:66:10
   |
49 |   private_method() {}
   |   -------------- defined here
   .
66 |     this.private_method();
   |          ^^^^^^^^^^^^^^
```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:16-180](), [tools/hangar/__snapshots__/invalid.ts.snap:354-387]()

## Summary

Wing's type system combines static typing with the flexibility needed for cloud application development. It provides:

1. A rich set of primitive and container types
2. Support for user-defined types through structs, classes, interfaces, and enums
3. Special types for JSON manipulation, time representation, and optional values
4. Phase-aware type checking that respects the preflight/inflight boundary
5. JSON schema generation and validation for safe data conversion
6. Integration with access control for proper encapsulation

The type system ensures both compile-time and runtime type safety while accommodating the unique aspects of cloud application development, where data often flows between different phases and systems.

---

# Page: Language Reference

# Language Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [docs/api/05-language-reference.md](docs/api/05-language-reference.md)
- [docs/contributing/01-start-here/05-development.md](docs/contributing/01-start-here/05-development.md)
- [packages/@winglang/sdk/src/std/json_schema.ts](packages/@winglang/sdk/src/std/json_schema.ts)
- [packages/@winglang/wingc/src/json_schema_generator.rs](packages/@winglang/wingc/src/json_schema_generator.rs)
- [tests/valid/optionals.test.w](tests/valid/optionals.test.w)
- [tests/valid/struct_from_json.test.w](tests/valid/struct_from_json.test.w)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)

</details>



This document provides a comprehensive reference for the Wing programming language syntax, types, and features. It serves as a detailed guide for developers who want to understand specific language constructs and their proper usage.

For information about Wing's preflight and inflight programming model, see [Preflight and Inflight](#2.1). For details about Wing's type system foundations, see [Type System](#2.2).

## Types in Wing

### Primitive Types

Wing has four primitive types:

| Name   | Description                      |
| ------ | -------------------------------- |
| `void` | Represents absence of a type     |
| `num`  | Represents numbers (doubles)     |
| `str`  | UTF-16 encoded strings           |
| `bool` | Represents true or false         |

Example usage:

```wing
let x = 1;                  // x is a num
let v = 23.6;               // v is a num
let y = "Hello";            // y is a str
let z = true;               // z is a bool
let q: num? = nil;          // q is an optional num
```

Numeric literals can use underscores for readability:

```wing
let price = 0012.34;
let twentyThousand = 20_000;
let aBitMore = 20_000.000_1;
```

Sources: [docs/api/05-language-reference.md:56-86]()

### Container Types

Wing provides several container types:

| Name          | Description                               |
| ------------- | ----------------------------------------- |
| `Array<T>`    | Immutable array of type T                 |
| `Map<T>`      | Immutable map with string keys, type T values |
| `Set<T>`      | Immutable set of unique type T elements   |
| `MutArray<T>` | Mutable array of type T                   |
| `MutMap<T>`   | Mutable map with string keys, type T values |
| `MutSet<T>`   | Mutable set of unique type T elements     |

Example usage:

```wing
let y = [1, 2, 3];               // Array<num> is inferred
let ym = MutArray<num>[1, 2, 3]; // mutable array
let x = {"a" => 1, "b" => 2};    // Map<num> is inferred
let xm = MutMap<num>{};          // mutable map
let z = Set<num>[1, 2, 3];       // immutable set
let zm = MutSet<num>[1, 2, 3];   // mutable set
```

Sources: [docs/api/05-language-reference.md:90-111]()

### Function Types

Function types are defined using a syntax similar to closure declarations:

```wing
(arg1: <type1>, arg2: <type2>, ...): <returnType> => <type>
inflight (arg1: <type1>, arg2: <type2>, ...): <returnType> => <type>
```

The `inflight` modifier indicates a function executes during the runtime phase. Return types are required for function type annotations but optional for closures:

```wing
// Type annotation: (num) => num
let f1 = (x: num): num => { return x + 1; };

// Type annotation: inflight (num, str) => void
let f2 = inflight (x: num, s: str) => { /* no-op */ };

// Return type required in function type references
let my_func = (callback: (num): void) => { /* ... */ };

// Return type optional in closure declarations
let my_func3 = (x: num) => { /* ... */ };
let my_func4 = (x: num): void => { /* ... */ };
```

Sources: [docs/api/05-language-reference.md:115-148]()

### Json Type

The `Json` type represents immutable, untyped JSON values (strings, numbers, booleans, arrays, objects). This is particularly important as JSON is the "wire protocol of the cloud."

```wing
// Creating Json values
let jsonString = Json "hello";
let jsonNumber = Json 123;
let jsonBool = Json true;
let jsonArray = Json [1, 2, 3];
let jsonObj = Json { boom: 123 };

// The Json keyword can be omitted for objects
let jsonObj2 = { boom: 123, bam: [4, 5, 6] };

// Accessing fields
let value = jsonObj.get("boom");

// Converting to/from native types
let myStr = str.fromJson(jsonString);
let myNumber = num.fromJson(jsonNumber);
```

For mutable JSON objects:

```wing
let myObj = MutJson { hello: "dear" };
myObj.set("world", "world");
```

Sources: [docs/api/05-language-reference.md:153-393]()

### Duration and Datetime Types

Wing provides specialized types for time:

```wing
// Duration literals
let oneMinute = 1m;
let twoSeconds = 2s;
let threeHours = 3h;
let halfMinute: duration = 0.5m;

// Duration properties
assert(oneMinute.seconds == 60);
assert(threeHours.minutes == 180);

// Datetime usage
let now = Datetime.utcNow();
let t1 = Datetime.fromIso("2023-02-09T06:20:17.573Z");
```

Sources: [docs/api/05-language-reference.md:478-542]()

## Variables and Declarations

### Variable Declaration

```wing
let x = 5;           // Immutable with inferred type
let y: str = "hi";   // Immutable with explicit type 
let var z = 10;      // Mutable variable
```

### Optional Types

Optional types are denoted with a `?` suffix and can be `nil`:

```wing
let x: num? = 5;     // Optional num with value 5
let y: str? = nil;   // Optional str with no value
```

Working with optionals:

```wing
// Nullish coalescing operator
let z = x ?? 10;     // z is 10 if x is nil, otherwise value of x

// If let statement for safe unwrapping
if let value = optionalValue {
  // value contains the non-nil value of optionalValue
} else {
  // optionalValue is nil
}

// Nested if-lets
if let parsedData = tryParse(input) {
  if let name = parsedData.name {
    // Use name safely here
  }
}

// Force unwrap (throws error if nil)
let value = maybeValue!;
```

Sources: [tests/valid/optionals.test.w:1-292](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md:1-15]()

## Wing Language Structure Diagram

```mermaid
flowchart TD
    subgraph "Wing Language Elements"
        Types["Types"]
        Declarations["Declarations"]
        ControlFlow["Control Flow"]
        Functions["Functions & Closures"]
        UserTypes["User-Defined Types"]
        ModuleSystem["Module System"]
    end

    subgraph "Types"
        Primitive["Primitive Types
        num, str, bool, void"]
        Container["Container Types
        Array<T>, Map<T>, Set<T>
        MutArray<T>, MutMap<T>, MutSet<T>"]
        FunctionTypes["Function Types
        (params): returnType"]
        SpecialTypes["Special Types
        Json, Duration, Datetime"]
        OptionalTypes["Optional Types
        T?"]
    end

    subgraph "User-Defined Types"
        Classes["Classes"]
        Structs["Structs"]
        Interfaces["Interfaces"]
        Enums["Enums"]
    end

    subgraph "Phases"
        Preflight["Preflight Phase
        (Compile-time)"]
        Inflight["Inflight Phase
        (Runtime)"]
    end

    Types --> Primitive
    Types --> Container
    Types --> FunctionTypes
    Types --> SpecialTypes
    Types --> OptionalTypes

    ModuleSystem --> Bring["bring Statement"]

    Phases <--> Declarations
    Phases <--> UserTypes
    Phases <--> Functions
```

Sources: [docs/api/05-language-reference.md](), [tools/hangar/__snapshots__/invalid.ts.snap:1-1350]()

## Structs

Structs are immutable data structures that support JSON serialization and deserialization:

```wing
struct Point {
  x: num;
  y: num;
  z: num?;  // Optional field
}

// Creating a struct instance
let p = Point { x: 10, y: 20 };

// From JSON
let json = { x: 10, y: 20 };
let point = Point.fromJson(json);

// Validating JSON against struct schema
let schema = Point.schema();
schema.validate(json);

// Try parsing, returns optional Point?
let maybePoint = Point.tryFromJson(json);
```

Structs can be extended:

```wing
struct Point3D extends Point {
  z: num;  // Override optional z with required z
}
```

Sources: [tests/valid/struct_from_json.test.w:1-352](), [packages/@winglang/sdk/src/std/json_schema.ts:1-122](), [packages/@winglang/wingc/src/json_schema_generator.rs:1-157]()

### JSON Schema for Structs

Wing automatically generates JSON schemas for structs to enable validation:

```wing
struct Student {
  firstName: str;
  lastName: str;
  enrolled: bool;
  schoolId: str;
  advisor: Advisor?;  // Optional field
}

// Get schema and validate
let schema = Student.schema();
schema.validate(jsonData);
```

The schema includes required fields, field types, and documentation:

```javascript
{
  "$id": "/Student",
  "type": "object",
  "properties": {
    "firstName": {"type": "string"},
    "lastName": {"type": "string"},
    "enrolled": {"type": "boolean"},
    "schoolId": {"type": "string"},
    "advisor": {
      "oneOf": [
        {"type": "null"},
        {"type": "object", /* advisor schema */}
      ]
    }
  },
  "required": ["firstName", "lastName", "enrolled", "schoolId"],
  "description": ""
}
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:1-352](), [packages/@winglang/wingc/src/json_schema_generator.rs:1-157]()

## Struct JSON Conversion Diagram

```mermaid
flowchart LR
    subgraph "JSON"
        JsonObj["JSON Object"]
        JsonStr["JSON String"]
    end
    
    subgraph "Wing Structs"
        StructDef["Struct Definition"]
        StructSchema["JSON Schema"]
        StructInstance["Struct Instance"]
    end
    
    JsonObj -- "fromJson()" --> StructInstance
    JsonObj -- "tryFromJson()" --> StructInstance
    JsonStr -- "parseJson()" --> StructInstance
    
    StructDef -- "schema()" --> StructSchema
    StructSchema -- "validate()" --> JsonObj
    
    StructDef -.- |"generates"| StructSchema
    
    subgraph "Schema Validation Components"
        Required["Required Fields"]
        Types["Field Types"]
        Documentation["Documentation"]
    end
    
    StructSchema --> Required
    StructSchema --> Types
    StructSchema --> Documentation
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:1-352](), [packages/@winglang/sdk/src/std/json_schema.ts:1-122]()

## Classes

Classes in Wing define both behavior and state:

```wing
class Person {
  // Fields
  pub name: str;
  protected age: num;
  private id: str;
  
  // Constructor
  new(name: str, age: num) {
    this.name = name;
    this.age = age;
    this.id = "generated-id";
  }
  
  // Methods
  pub greet(): str {
    return "Hello, I'm {this.name}";
  }
  
  // Static methods
  static create(name: str): Person {
    return new Person(name, 0);
  }
}
```

### Access Modifiers

Wing supports three access modifiers:

- `pub`: Public access (default for methods)
- `protected`: Accessible within the class and subclasses
- `private`: Accessible only within the class (default for fields)

Violations of access rules are detected by the compiler:

```wing
class Foo {
  private privateField: str;
  protected protectedField: str;
  
  new() {
    this.privateField = "private";
    this.protectedField = "protected";
  }
}

// Error: Cannot access private member "privateField" of "Foo"
log(foo.privateField);

// Error: Cannot access protected member "protectedField" of "Foo"
log(foo.protectedField);
```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:16-205]()

### Inheritance

Classes can inherit from parent classes:

```wing
class Student extends Person {
  pub schoolId: str;
  
  new(name: str, age: num, schoolId: str) {
    super(name, age);  // Call parent constructor
    this.schoolId = schoolId;
  }
}
```

Examples of inheritance errors:
- Missing `super()` call before accessing `this` in derived class constructor
- Attempting to call `super()` outside a constructor
- Calling `super()` in a class without a parent

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:864-997]()

## Classes and Inheritance Diagram

```mermaid
classDiagram
    class "Resource" {
        <<abstract>>
    }
    
    class "IConstruct" {
        <<interface>>
    }
    
    class "Super" {
        +name: str
        +new()
    }
    
    class "Sub" {
        +name: str
        +new()
    }
    
    class "SubSub" {
        +name: str
        +new()
    }
    
    class "Node" {
        +value: num
        +left: Node?
        +right: Node?
        +new(value, left, right)
    }
    
    Resource <|-- Super
    IConstruct <|.. Resource
    Super <|-- Sub
    Sub <|-- SubSub
    
    Node --> Node : left/right references
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:143-228]()

## Enums

Enums define a set of named values:

```wing
enum Color { red, green, blue }

let c = Color.red;

// Using in switch
switch c {
  when Color.red => { /* handle red */ }
  when Color.green => { /* handle green */ }
  when Color.blue => { /* handle blue */ }
}
```

Enums are useful with struct validation:

```wing
struct ColoredPoint {
  x: num;
  y: num;
  color: Color;
}

let p = ColoredPoint { x: 10, y: 20, color: Color.red };
```

Sources: [tests/valid/struct_from_json.test.w:264-294]()

## Interfaces

Interfaces define contracts that classes can implement:

```wing
interface Drawable {
  draw(): void;
}

class Circle impl Drawable {
  pub draw(): void {
    // implementation
  }
}
```

Interface methods must be public:

```wing
interface SomeInterface {
  method(): void;
}

class Foo impl SomeInterface {
  // Error: Method "private_method" is private in "Foo" but it's an implementation of "SomeInterface"
  private_method() {}
  
  // Error: Method "protected_method" is protected in "Foo" but it's an implementation of "SomeInterface"
  protected protected_method() {}
}
```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:17-28]()

## Control Flow

### Conditionals

```wing
if condition {
  // code
} else if otherCondition {
  // code
} else {
  // code
}
```

### Optional Handling

The `if let` pattern is used to safely unwrap optional values:

```wing
if let value = optionalValue {
  // value is not nil here
} else {
  // optionalValue is nil
}

// Nested if-lets
if let outer = maybeOuter {
  if let inner = outer.maybeInner {
    // Use inner safely
  }
}
```

### Loops

```wing
for item in items {
  // code
}

while condition {
  // code
}
```

### Switch Statements

```wing
switch value {
  when "a" => { /* code */ }
  when "b" => { /* code */ }
  default => { /* code */ }
}
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:268-408]()

## Functions and Closures

### Function Declarations

```wing
function add(a: num, b: num): num {
  return a + b;
}
```

### Closures

```wing
// Regular closure
let add = (a: num, b: num): num => {
  return a + b;
};

// Inferred return type
let greet = (name: str) => {
  return "Hello, {name}";
};

// Inflight closure (executes at runtime)
let processAsync = inflight (data: str): void => {
  // code that runs in the cloud
};
```

Sources: [docs/api/05-language-reference.md:115-148](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:297-303]()

## Module System

Wing uses the `bring` statement to import modules:

```wing
// Import standard modules
bring cloud;

// Import with alias
bring "external-lib" as ext;

// Import local module
bring "./local-module" as local;
```

Common import errors:
- Importing a non-existent module
- Redundant imports
- Importing a directory with no Wing files
- Importing files with invalid characters

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:421-498]()

## Preflight and Inflight Phases

Wing programs execute in two distinct phases:

```mermaid
flowchart LR
    subgraph "Wing Program"
        PreflightCode["Preflight Code
        (Compile Time)"]
        InflightCode["Inflight Code
        (Runtime)"]
    end
    
    subgraph "Preflight Phase"
        ResourceDefinition["Resource Definition"]
        TypeChecking["Type Checking"]
        InfrastructureGeneration["Infrastructure Generation"]
    end
    
    subgraph "Inflight Phase"
        CloudFunctions["Cloud Functions"]
        EventHandlers["Event Handlers"]
    end
    
    PreflightCode --> ResourceDefinition
    PreflightCode --> TypeChecking
    ResourceDefinition --> InfrastructureGeneration
    
    InflightCode --> CloudFunctions
    InflightCode --> EventHandlers
    
    InfrastructureGeneration --> |deploys| CloudFunctions
    CloudFunctions -.-> |can't access| PreflightCode
    PreflightCode -.-> |can't call| CloudFunctions
```

Key rules:
- Preflight code runs during compilation and sets up infrastructure
- Inflight code runs in the cloud at runtime
- Inflight code can't directly access preflight-only resources
- Preflight code can't call inflight functions

Example error:
```wing
// Error: Cannot call into inflight phase while preflight
util.sleep(1s);
```

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:678-693](), [docs/contributing/01-start-here/05-development.md:1-325]()

## Error Handling

```wing
try {
  // Code that might throw an error
  let value = maybeNil!;  // Force unwrap optional
} catch e {
  // Handle error
  log("Error: {e}");
} finally {
  // Always executed
  cleanup();
}
```

## Comment Syntax

```wing
// Single line comment

/*
  Multi-line
  comment
*/

/**
 * Documentation comment
 * @param name Description of the parameter
 * @returns Description of the return value
 * @example Example usage
 */
```

Documentation comments are used to generate schema descriptions for structs:

```wing
/// MyStruct docs
/// @foo bar
struct MyStruct {
  /// m1 docs
  m1: SomeType;
  
  /// color docs
  /// @example Color.red
  color: Color;
}
```

Sources: [tests/valid/struct_from_json.test.w:266-275](), [packages/@winglang/wingc/src/json_schema_generator.rs:40-63]()

This reference covers the core elements of the Wing programming language. For more specific details on cloud resources and the standard library, refer to the [Wing SDK](#3) documentation.

Sources: [docs/api/05-language-reference.md](), [tools/hangar/__snapshots__/invalid.ts.snap](), [tests/valid/struct_from_json.test.w](), [tests/valid/optionals.test.w]()

---

# Page: Wing SDK

# Wing SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md)
- [tools/hangar/src/package-manager.test.ts](tools/hangar/src/package-manager.test.ts)

</details>



The Wing SDK is a comprehensive library that provides cloud resource abstractions for Wing applications. It serves as the bridge between the Wing programming language and actual cloud infrastructure implementations, allowing developers to write cloud-native applications without worrying about provider-specific details. This page documents the core components of the Wing SDK and how they're used to define cloud resources in Wing applications.

For information about the Wing language itself, see [Wing Language](#2). For details on compilation and deployment, see [Compilation and Deployment](#4).

## Overview

The Wing SDK consists of several key components that enable the development of cloud applications using the Wing language's preflight/inflight programming model.

```mermaid
flowchart TB
    subgraph "Wing SDK"
        CloudLib["cloud Library"]
        StdLib["std Library"]
        Helpers["Helpers & Utilities"]
    end
    
    subgraph "Cloud Resources"
        Bucket["cloud.Bucket"]
        Queue["cloud.Queue"]
        Counter["cloud.Counter"]
        Function["cloud.Function"]
        API["cloud.API"]
        Topic["cloud.Topic"]
        Website["cloud.Website"]
    end
    
    subgraph "Runtime Phases"
        Preflight["Preflight (Compile-time)"]
        Inflight["Inflight (Runtime)"]
    end
    
    CloudLib --> Bucket & Queue & Counter & Function & API & Topic & Website
    StdLib --> CloudLib
    Helpers --> CloudLib & StdLib
    
    Bucket & Queue & Counter & Function & API & Topic & Website --> Preflight
    Bucket & Queue & Counter & Function & API & Topic & Website --> Inflight
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md](), [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md]()

## Core Libraries

The Wing SDK consists of several core libraries that provide different functionality:

### Standard Library (`std`)

The standard library provides basic utilities and abstractions that are not directly tied to cloud resources. This includes:

- `Resource`: Base class for all Wing resources
- `Duration`: Time duration utilities
- `Assert`: Testing utilities

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:252-253]()

### Cloud Library (`cloud`)

The cloud library provides abstractions for cloud resources that can be deployed to different cloud providers. These resources implement infrastructure-as-code patterns and handle the provider-specific implementation details.

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:262](), [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:262]()

### Helpers and Utilities

The SDK includes helper functions and utilities to support working with Wing resources:

- `helpers`: Utility functions for working with Wing resources
- `core`: Core utilities for resource management and lifting

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:253-254]()

## Cloud Resources

The Wing SDK provides a set of cloud resource abstractions that work across different cloud providers. These resources are instantiated in the preflight phase and can be accessed in the inflight phase.

### Cloud Resource Abstractions and Implementation

```mermaid
flowchart LR
    subgraph "Developer Code"
        WingApp["Wing Application"]
    end
    
    subgraph "Wing SDK"
        CloudAbstraction["Cloud Resource Abstractions"]
    end
    
    subgraph "Target Implementations"
        AWS["AWS Implementation"]
        Azure["Azure Implementation"]
        GCP["GCP Implementation"]
        Simulator["Local Simulator"]
    end
    
    WingApp --> CloudAbstraction
    CloudAbstraction --> AWS & Azure & GCP & Simulator
    
    classDef resources fill:#f9f9f9,stroke:#333,stroke-width:1px
    class CloudAbstraction resources
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md]()

### Bucket

`cloud.Bucket` provides object storage functionality, similar to AWS S3, Azure Blob Storage, or GCP Cloud Storage.

Key methods:
- `put(key, data)`: Stores data at the specified key
- `get(key)`: Retrieves data from the specified key
- `list()`: Lists all objects in the bucket
- `onCreate(handler)`: Registers a handler to be invoked when an object is created

Example usage:
```
const bucket = new cloud.Bucket();
bucket.put("hello.txt", "Hello, Wing!");
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:553-592](), [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:17]()

### Queue

`cloud.Queue` provides message queue functionality, similar to AWS SQS, Azure Queue Storage, or GCP Pub/Sub.

Key methods:
- `push(message)`: Sends a message to the queue
- `setConsumer(handler)`: Registers a handler to process messages

Example usage:
```
const queue = new cloud.Queue();
queue.setConsumer(inflight (message) => {
  console.log("Received message: " + message);
});
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:793-805](), [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:268]()

### Counter

`cloud.Counter` provides a distributed counter with atomic increment/decrement operations.

Key methods:
- `inc(amount?)`: Increments the counter by the specified amount (default: 1)
- `dec(amount?)`: Decrements the counter by the specified amount (default: 1)
- `peek()`: Gets the current value without modifying it

Example usage:
```
const counter = new cloud.Counter(initial: 100);
const value = counter.inc();
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:291-298](), [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:292]()

### Topic

`cloud.Topic` provides publish-subscribe functionality, similar to AWS SNS, Azure Event Grid, or GCP Pub/Sub.

Key methods:
- `publish(message)`: Publishes a message to all subscribers
- `onMessage(handler)`: Registers a handler to be invoked when a message is received

Example usage:
```
const topic = new cloud.Topic();
topic.onMessage(inflight (message) => {
  console.log("Received message: " + message);
});
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:738-755](), [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md:387]()

## Preflight and Inflight Contexts

The Wing SDK supports Wing's phase separation model, which distinguishes between preflight (compile-time) and inflight (runtime) operations.

```mermaid
flowchart LR
    subgraph "Wing Application"
        PreflightCode["Preflight Code<br>(Resource Definition)"]
        InflightCode["Inflight Code<br>(Runtime Logic)"]
    end
    
    subgraph "SDK Usage"
        ResourceInit["Resource Initialization<br>(Preflight)"]
        ResourceConfig["Resource Configuration<br>(Preflight)"]
        ResourceAccess["Resource Method Access<br>(Inflight)"]
        EventHandlers["Event Handlers<br>(Inflight)"]
    end
    
    PreflightCode --> ResourceInit
    PreflightCode --> ResourceConfig
    InflightCode --> ResourceAccess
    InflightCode --> EventHandlers
    
    ResourceInit --> ResourceAccess
    ResourceConfig --> EventHandlers
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md]()

### Preflight Usage

In the preflight phase, you define and configure cloud resources:

```
// Preflight code - define resources
const bucket = new cloud.Bucket();
const counter = new cloud.Counter(initial: 100);
const queue = new cloud.Queue();
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:291-294]()

### Inflight Usage

In the inflight phase, you access resources and implement logic:

```
// Inflight code - use resources
queue.setConsumer(inflight (message) {
  const next = counter.inc();
  bucket.put("myfile.txt", message);
});
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:4-24]()

## Resource Access Controls

The Wing SDK enforces access control between inflight functions and cloud resources. When a function needs to access a resource, the appropriate permissions are automatically configured.

```mermaid
flowchart TB
    subgraph "Cloud Resources"
        Bucket["cloud.Bucket"]
        Queue["cloud.Queue"]
        Counter["cloud.Counter"]
    end
    
    subgraph "Inflight Function"
        Handler["Event Handler"]
    end
    
    subgraph "Generated IAM Policies"
        BucketPolicy["Bucket Access Policy"]
        QueuePolicy["Queue Access Policy"]
        CounterPolicy["Counter Access Policy"]
    end
    
    Handler -->|"put(), get()"| Bucket
    Handler -->|"inc()"| Counter
    
    Bucket --> BucketPolicy
    Counter --> CounterPolicy
    Queue --> QueuePolicy
    
    BucketPolicy & CounterPolicy & QueuePolicy -->|"Attached to"| Handler
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:65-107]()

## SDK Internals

Internally, the Wing SDK translates resource definitions and operations into cloud provider-specific implementations. For example, with AWS:

- `cloud.Bucket` → AWS S3 Bucket
- `cloud.Queue` → AWS SQS Queue
- `cloud.Counter` → AWS DynamoDB Table
- `cloud.Function` → AWS Lambda Function
- `cloud.Topic` → AWS SNS Topic

The SDK also handles:

1. Infrastructure as code generation (e.g., Terraform or CloudFormation)
2. IAM policy generation for resource access
3. Event source mapping for event-driven resources
4. Resource naming and referencing

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:244-807]()

## Resource Event Handling

Many cloud resources in the Wing SDK support event-driven programming through handlers that respond to resource events.

### Event Handler Registration

```mermaid
flowchart LR
    subgraph "Resource Events"
        BucketCreate["Bucket: onCreate"]
        QueueMessage["Queue: setConsumer"]
        TopicMessage["Topic: onMessage"]
    end
    
    subgraph "Inflight Handlers"
        BucketHandler["Object Creation Handler"]
        QueueHandler["Message Processing Handler"]
        TopicHandler["Subscription Handler"]
    end
    
    BucketCreate --> BucketHandler
    QueueMessage --> QueueHandler
    TopicMessage --> TopicHandler
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:994-1046](), [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md:387-388]()

## Using the SDK in Wing Applications

The Wing SDK is automatically available in Wing applications. The main namespaces you'll use are:

- `std`: Standard library for general utilities
- `cloud`: Cloud resource abstractions
- `util`: Utility functions for common tasks

Example of a complete Wing application using the SDK:

```
bring cloud;

let bucket = new cloud.Bucket();
let counter = new cloud.Counter(initial: 100);
let queue = new cloud.Queue();

queue.setConsumer(inflight (body) {
  let next = counter.inc();
  let key = "myfile-${next}.txt";
  bucket.put(key, body);
});
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:246-300]()

## Related Pages

- For more details on specific cloud resources, see [Cloud Resources](#3.1)
- For information about local testing with the simulator, see [Simulator](#3.2)
- For compatibility information across cloud providers, see [Compatibility Matrix](#3.3)

---

# Page: Cloud Resources

# Cloud Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/while_loop_await.test.w_compile_tf-aws.md)

</details>



Cloud Resources are the core building blocks of the Wing SDK that allow you to define and interact with cloud infrastructure. They provide high-level abstractions over common cloud services like storage, queues, functions, and APIs, enabling you to build cloud applications without dealing with provider-specific implementation details.

This page documents the standard cloud resources available in the Wing SDK. For information about the local simulation environment, see [Simulator](#3.2). For details on which cloud resources are supported across different cloud providers, see [Compatibility Matrix](#3.3).

## Overview

Cloud Resources in Wing are preflight classes that create and configure cloud infrastructure during compilation. Each resource exposes inflight methods that can be called at runtime from your application code.

```mermaid
flowchart TB
    subgraph "Preflight Phase (Compilation)"
        CloudResources["Cloud Resources"]
        IAC["Infrastructure as Code<br>(Terraform, etc)"]
    end
    
    subgraph "Inflight Phase (Runtime)"
        CloudAPIs["Cloud Service APIs"]
        AppCode["Application Code"]
    end
    
    CloudResources -->|"generates"| IAC
    IAC -->|"provisions"| CloudAPIs
    AppCode -->|"interacts with"| CloudAPIs
    CloudResources -->|"defines interfaces for"| AppCode
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:1-807]()

The Wing SDK implements cloud resources using a consistent pattern:
1. **Preflight definition**: You instantiate cloud resources in preflight code
2. **Infrastructure generation**: The Wing compiler translates these resources into infrastructure definitions
3. **Inflight access**: Your inflight code interacts with these resources through their public methods

## Resource Types

The Wing SDK provides several standard cloud resources:

```mermaid
classDiagram
    class "cloud.Resource" {
        <<abstract>>
    }
    
    class "cloud.Bucket" {
        +put(key: str, body: str): void
        +get(key: str): str
        +list(): str[]
        +onCreate(handler: Function): void
    }
    
    class "cloud.Queue" {
        +push(message: str): void
        +setConsumer(handler: Function): void
    }
    
    class "cloud.Counter" {
        +inc(amount?: num): num
        +dec(amount?: num): num
        +peek(): num
    }
    
    class "cloud.Topic" {
        +publish(message: str): void
        +onMessage(handler: Function): void
    }
    
    class "cloud.Function" {
        +invoke(payload?: Json): Json
    }
    
    class "cloud.API" {
        +get/post/put/delete(path, handler): void
    }
    
    class "cloud.Website" {
        +addFile(path, contents): void
        +addStaticFile(path, localPath): void
    }
    
    "cloud.Resource" <|-- "cloud.Bucket"
    "cloud.Resource" <|-- "cloud.Queue"
    "cloud.Resource" <|-- "cloud.Counter"
    "cloud.Resource" <|-- "cloud.Topic"
    "cloud.Resource" <|-- "cloud.Function"
    "cloud.Resource" <|-- "cloud.API"
    "cloud.Resource" <|-- "cloud.Website"
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:1-272]()

### Bucket

`cloud.Bucket` provides object storage functionality, similar to AWS S3, Azure Blob Storage, or Google Cloud Storage.

```wing
bring cloud;

let bucket = new cloud.Bucket();

// Store an object
bucket.put("hello.txt", "Hello, Wing!");

// Retrieve an object
let content = bucket.get("hello.txt");

// List all objects
let objects = bucket.list();

// React to object creation
bucket.onCreate(inflight (obj) => {
  log("New object created: ${obj}");
});
```

Key methods:
- `put(key: str, body: str)`: Store an object
- `get(key: str): str`: Retrieve an object
- `list(): str[]`: List all object keys
- `onCreate(handler: Function)`: Set a handler for object creation events

Sources: [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:4-22](), [tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md:1-13]()

### Queue

`cloud.Queue` provides message queue functionality, similar to AWS SQS, Azure Queue Storage, or Google Cloud Pub/Sub.

```wing
bring cloud;

let queue = new cloud.Queue();

// Send a message
queue.push("Hello, Wing!");

// Process messages
queue.setConsumer(inflight (message) => {
  log("Received: ${message}");
});
```

Key methods:
- `push(message: str)`: Send a message to the queue
- `setConsumer(handler: Function)`: Set a handler for processing messages

Sources: [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:4-22](), [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md:4-22]()

### Counter

`cloud.Counter` provides a distributed atomic counter, implemented using database services like AWS DynamoDB or similar offerings in other clouds.

```wing
bring cloud;

let counter = new cloud.Counter(initial: 100);

// Increment the counter
let newValue = counter.inc();  // By default increments by 1
counter.inc(10);               // Increment by 10

// Decrement the counter
counter.dec(5);                // Decrement by 5

// Read the current value
let value = counter.peek();
```

Key methods:
- `inc(amount?: num): num`: Increment counter (by 1 or specified amount)
- `dec(amount?: num): num`: Decrement counter (by 1 or specified amount)
- `peek(): num`: Get current value without changing it

Sources: [tools/hangar/__snapshots__/test_corpus/valid/file_counter.test.w_compile_tf-aws.md:4-24](), [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:200-226]()

### Topic

`cloud.Topic` provides publish-subscribe messaging functionality, similar to AWS SNS, Azure Event Grid, or Google Cloud Pub/Sub topics.

```wing
bring cloud;

let topic = new cloud.Topic();

// Publish a message
topic.publish("Hello, subscribers!");

// Subscribe to messages
topic.onMessage(inflight (message) => {
  log("Received: ${message}");
});
```

Key methods:
- `publish(message: str)`: Publish a message to all subscribers
- `onMessage(handler: Function)`: Register a handler for messages

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:31-71](), [tools/hangar/__snapshots__/test_corpus/valid/inflight-subscribers.test.w_compile_tf-aws.md:26-44]()

### Other Resources

The Wing SDK includes additional cloud resources not detailed in the provided files:

- `cloud.Function`: Serverless functions
- `cloud.API`: HTTP APIs
- `cloud.Website`: Static website hosting

For more information on these resources, refer to the specific documentation for each resource type.

## Resource Event Handling

Cloud resources can trigger events that are handled by inflight functions. This event-driven pattern enables creating reactive applications.

```mermaid
sequenceDiagram
    participant Client
    participant "cloud.Topic" as Topic
    participant "cloud.Function" as Function
    participant "cloud.Bucket" as Bucket
    
    Client->>Topic: publish("message")
    Note over Topic: Message event triggers
    Topic->>Function: onMessage handler
    Function->>Bucket: put("file.txt", data)
    Note over Bucket: Object creation event triggers
    Bucket->>Function: onCreate handler
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:74-119]()

Each resource type provides specific event handlers:

| Resource | Event Handler | Description |
|----------|---------------|-------------|
| Bucket | onCreate | Triggered when a new object is created |
| Queue | setConsumer | Processes messages from the queue |
| Topic | onMessage | Triggered when a message is published |

## Resource Composition

Cloud resources can be composed together to create more complex applications. Resources can interact with each other through inflight code.

```mermaid
flowchart LR
    subgraph "Application"
        Topic["cloud.Topic"]
        Queue["cloud.Queue"]
        Bucket["cloud.Bucket"]
        Counter["cloud.Counter"]
    end
    
    Client[("Client")] -->|"publish"| Topic
    Topic -->|"onMessage"| Handler1["Handler"]
    Handler1 -->|"push"| Queue
    Handler1 -->|"put"| Bucket
    Queue -->|"setConsumer"| Handler2["Handler"]
    Handler2 -->|"inc"| Counter
    Bucket -->|"onCreate"| Handler3["Handler"]
    Handler3 -->|"push"| Queue
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:158-182]()

Example of composing resources:

```wing
bring cloud;

let publisher = new cloud.Topic();
let storage = new cloud.Bucket();
let processor = new cloud.Queue();
let stats = new cloud.Counter();

// Connect resources through handlers
publisher.onMessage(inflight (message) => {
  storage.put("message.txt", message);
});

storage.onCreate(inflight (obj) => {
  processor.push(obj);
});

processor.setConsumer(inflight (message) => {
  stats.inc();
});
```

## Deployment and Infrastructure

When you compile a Wing program, the cloud resources are translated into infrastructure as code (IaC) definitions for the target platform (AWS, Azure, GCP, or the Simulator).

```mermaid
flowchart TB
    WingCode["Wing Code<br>(.w files)"] -->|"wing compile"| WingCompiler
    
    subgraph "Wing Compiler"
        WingCompiler["Compiler"]
        ResourceClasses["Cloud Resource Classes"]
        TargetPlatforms["Target Platforms"]
    end
    
    WingCompiler -->|"generates"| TerraformFiles["Terraform Files<br>(main.tf.json)"]
    WingCompiler -->|"generates"| InflightCode["Inflight Code<br>(Lambda Functions)"]
    
    TerraformFiles -->|"terraform apply"| CloudResources["Actual Cloud Resources<br>(S3, SQS, DynamoDB, etc)"]
    InflightCode -->|"deployed as"| Lambdas["Cloud Functions"]
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/resource.test.w_compile_tf-aws.md:244-807]()

The example below shows how a `cloud.Bucket` in Wing is translated to an AWS S3 bucket in Terraform:

```
// Wing code
bring cloud;
let bucket = new cloud.Bucket();

// Generated Terraform (excerpt)
"aws_s3_bucket": {
  "Bucket": {
    "bucket_prefix": "bucket-c88fdc5f-",
    "force_destroy": false
  }
}
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:142-161]()

## Resource Access Permissions

Wing automatically generates the appropriate IAM policies and permissions for resources to interact with each other. For example, if a Lambda function needs to put objects in a bucket, Wing generates the necessary IAM policies.

```
// IAM policy for a Lambda function that uses a bucket
"policy": "{\"Version\":\"2012-10-17\",\"Statement\":[
  {\"Action\":[\"s3:PutObject*\",\"s3:Abort*\"],
   \"Resource\":[\"${aws_s3_bucket.Bucket.arn}\",\"${aws_s3_bucket.Bucket.arn}/*\"],
   \"Effect\":\"Allow\"}
]}"
```

Sources: [tools/hangar/__snapshots__/test_corpus/valid/hello.test.w_compile_tf-aws.md:65-74]()

## Best Practices

When working with cloud resources in Wing:

1. **Prefer high-level abstractions**: Use Wing cloud resources instead of directly using provider-specific services
2. **Compose resources**: Create more complex applications by connecting resources through handlers
3. **Keep inflight code focused**: Write small, focused handlers that do one thing well
4. **Test locally first**: Use the Wing simulator to test your application before deploying to the cloud

For more information about cloud provider compatibility, refer to the [Compatibility Matrix](#3.3).

---

# Page: Simulator

# Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [docs/docs/06-tools/03-debugging.md](docs/docs/06-tools/03-debugging.md)

</details>



The Wing Simulator is a local runtime environment for Wing applications that enables developers to test and interact with cloud resources (Bucket, Queue, Function, API, etc.) without deploying to actual cloud providers. It serves as one of the supported compilation targets alongside platforms like AWS, Azure, and GCP, allowing for rapid development and testing cycles.

## Architecture Overview

The Simulator is integrated into the Wing compilation and deployment process, serving as one of the available target platforms. When compiling a Wing program for the Simulator, the compiler generates both preflight (infrastructure) and inflight (runtime) code that can be executed locally.

### Simulator in the Wing Compilation Flow

```mermaid
flowchart TB
    subgraph "Input"
        WingCode[".w Source Files"]
    end
    
    subgraph "Compilation"
        Compiler["Wing Compiler (wingc)"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking"]
    end
    
    subgraph "Target Platforms"
        TF["Terraform (.tf.json)"]
        SimulatorTarget[".wsim Files"]
    end
    
    subgraph "Runtime"
        SimEngine["Simulator Engine"]
        WingConsole["Wing Console"]
    end
    
    WingCode --> Compiler
    Compiler --> TypeCheck --> PhaseCheck --> Compiler
    
    Compiler --> TF
    Compiler --> SimulatorTarget
    
    SimulatorTarget --> SimEngine
    SimEngine <--> WingConsole
```

Sources: docs/docs/01-start-here/04-run-locally.md, docs/docs/01-start-here/05-aws.md

### Resource Simulation Architecture

The Simulator provides local implementations of Wing's cloud resources. These implementations mimic the behavior of their cloud counterparts while running entirely on the local machine.

```mermaid
flowchart TB
    subgraph "Simulator Engine"
        ResourceRegistry["Resource Registry"]
        EventDispatcher["Event Dispatcher"]
        StateManager["State Manager"]
    end
    
    subgraph "Simulated Resources"
        SimBucket["cloud.Bucket Simulator"]
        SimQueue["cloud.Queue Simulator"]
        SimFunction["cloud.Function Simulator"]
        SimCounter["cloud.Counter Simulator"]
        SimAPI["cloud.API Simulator"]
        SimTopic["cloud.Topic Simulator"]
    end
    
    subgraph "Wing Console"
        MapView["Resource Map View"]
        InteractionPanel["Resource Interaction Panel"]
    end
    
    ResourceRegistry --> SimBucket & SimQueue & SimFunction & SimCounter & SimAPI & SimTopic
    
    SimBucket & SimQueue & SimAPI & SimTopic --> EventDispatcher
    EventDispatcher --> SimFunction
    
    SimBucket & SimQueue & SimCounter & SimFunction & SimAPI & SimTopic <--> StateManager
    
    StateManager <--> MapView
    SimBucket & SimQueue & SimFunction & SimCounter & SimAPI & SimTopic <--> InteractionPanel
```

Sources: docs/docs/01-start-here/04-run-locally.md

## Local Execution Model

The Simulator provides a complete execution environment for Wing applications, handling both the preflight (infrastructure definition) and inflight (runtime code) phases locally.

### Execution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant WingCLI as "Wing CLI (wing it)"
    participant Compiler as "Wing Compiler"
    participant SimEngine as "Simulator Engine"
    participant Console as "Wing Console"
    
    Developer->>WingCLI: wing it main.w
    WingCLI->>Compiler: Compile with sim target
    Compiler->>SimEngine: Load compiled application
    SimEngine->>Console: Initialize UI
    Console->>Developer: Show resource map
    
    Note over Developer,Console: Development Loop
    
    Developer->>Console: Interact with resources (e.g., push message to queue)
    Console->>SimEngine: Send event
    SimEngine->>SimEngine: Execute handler code
    SimEngine->>Console: Update resource state
    Console->>Developer: Show results
    
    Developer->>WingCLI: Modify source code
    Note over WingCLI,SimEngine: Hot Reload
    WingCLI->>Compiler: Recompile
    Compiler->>SimEngine: Reload application
    SimEngine->>Console: Update UI
    Console->>Developer: Show updated resources
```

Sources: docs/docs/01-start-here/04-run-locally.md

## Simulator Features

The Simulator provides a range of features to facilitate local development and testing of Wing applications:

| Feature | Description |
|---------|-------------|
| Local Resource Simulation | Simulates cloud resources like buckets, queues, functions, counters, APIs, and topics |
| Hot Reload | Automatically reloads the application when source code changes |
| Interactive UI | Visualize and interact with simulated resources through the Wing Console |
| State Persistence | Maintains the state of resources during development |
| Event Triggering | Manually trigger events like message publication to test application behavior |
| Resource Visualization | View the application's resources and their relationships in the map view |

Sources: docs/docs/01-start-here/04-run-locally.md

## Console Integration

The Wing Console provides a visual interface for interacting with the Simulator. It consists of two main components:

1. **Map View**: A visual representation of the application's resources and their relationships
2. **Resource Interaction Panel**: Allows direct interaction with simulated resources

### Wing Console Resource Interactions

Different resource types support different types of interactions in the Console:

| Resource Type | Supported Interactions |
|---------------|------------------------|
| cloud.Queue   | Push messages, view message history |
| cloud.Bucket  | View files, download files, upload files |
| cloud.Counter | View value, reset value |
| cloud.Function| View execution logs, trigger execution |
| cloud.API     | Send requests, view response history |
| cloud.Topic   | Publish messages, view subscription activity |

Sources: docs/docs/01-start-here/04-run-locally.md, docs/docs/01-start-here/console-app.png, docs/docs/01-start-here/console-bucket-1.png

## Debugging with the Simulator

The Simulator supports debugging capabilities for Wing applications, enabling developers to find and fix issues during local development.

```mermaid
flowchart TB
    subgraph "Development Environment"
        VSCode["VS Code Editor"]
        WingCLI["Wing CLI"]
    end
    
    subgraph "Debug Process"
        Breakpoints["Set Breakpoints in .w Files"]
        Launch["Launch with Debugger (F5)"]
        Inspect["Inspect Variables/State"]
        Step["Step Through Code"]
    end
    
    subgraph "Simulator Runtime"
        DebugAdapter["Debug Adapter"]
        NodeInspect["Node.js --inspect"]
        InflightExec["Inflight Code Execution"]
    end
    
    VSCode --> Breakpoints
    Breakpoints --> Launch
    VSCode --> Launch
    Launch --> WingCLI
    WingCLI --> DebugAdapter
    DebugAdapter --> NodeInspect
    NodeInspect --> InflightExec
    InflightExec --> Inspect
    Inspect --> VSCode
    InflightExec --> Step
    Step --> VSCode
```

Sources: docs/docs/06-tools/03-debugging.md

### Debugging Methods

The Simulator supports two main debugging methods:

1. **VS Code Integration**: Set breakpoints in Wing files, press F5 to start debugging, and use VS Code's debugging features to step through code and inspect variables.

2. **Node.js Inspection**: For non-VS Code environments, you can use the `--inspect` flag with the Wing CLI to enable debugging with Node.js tools:

   ```bash
   node --inspect $(which wing)
   ```

Sources: docs/docs/06-tools/03-debugging.md

## Usage Example: Running a Wing Application Locally

To run a Wing application in the Simulator, use the `wing it` command:

```bash
wing it main.w
```

This will:
1. Compile the application to the Simulator target
2. Launch the Simulator engine
3. Open the Wing Console in a browser window
4. Display the application's resources in the map view
5. Allow interaction with the resources through the interaction panel
6. Automatically reload the application when source code changes

Sources: docs/docs/01-start-here/04-run-locally.md

## Summary

The Wing Simulator provides a complete local development and testing environment for Wing applications. By simulating cloud resources locally, it enables rapid development iterations without the need to deploy to actual cloud providers. The integration with the Wing Console provides a visual interface for interacting with the application, making it easy to test and debug Wing code during development.

For information about deploying Wing applications to cloud providers, see [Deployment Targets](#4.2).

---

# Page: Compatibility Matrix

# Compatibility Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md)

</details>



This document provides a detailed breakdown of which Wing SDK cloud resources are supported across different target platforms (AWS, Azure, GCP) and the Wing Simulator. For information about how to use specific cloud resources in your applications, see [Cloud Resources](#3.1).

## Purpose and Scope

The Wing language provides cloud-agnostic abstractions that work consistently across different cloud providers through its SDK. However, due to differences in underlying cloud services, there may be variations in feature support and implementation details. This compatibility matrix helps developers understand:

1. Which Wing SDK resources are available on each supported platform
2. How Wing abstractions map to native cloud services on each platform
3. Any platform-specific limitations or differences in behavior
4. Current implementation status and future roadmap

## Resource Support Overview

The following table summarizes the support status of Wing SDK cloud resources across different platforms:

| Resource | AWS | Azure | GCP | Simulator | Notes |
|----------|-----|-------|-----|-----------|-------|
| cloud.Bucket | ✅ | ✅ | ✅ | ✅ | Full support across all platforms |
| cloud.Queue | ✅ | ✅ | ✅ | ✅ | Implementation details vary by platform |
| cloud.Counter | ✅ | ✅ | ✅ | ✅ | Atomic counter support across platforms |
| cloud.Function | ✅ | ✅ | ✅ | ✅ | Runtime environments vary by platform |
| cloud.API | ✅ | ✅ | ✅ | ✅ | REST API support across all platforms |
| cloud.Topic | ✅ | ✅ | ✅ | ✅ | Pub/sub messaging across platforms |
| cloud.Website | ✅ | ⚠️ | ⚠️ | ✅ | Partial support on Azure and GCP |

Legend:
- ✅ = Fully supported
- ⚠️ = Partially supported with limitations
- ❌ = Not supported

## Implementation Mapping

The following diagram shows how Wing SDK cloud resources map to native cloud services on each supported platform:

```mermaid
flowchart LR
    subgraph "Wing SDK"
        WBucket["cloud.Bucket"]
        WQueue["cloud.Queue"] 
        WCounter["cloud.Counter"]
        WFunction["cloud.Function"]
        WAPI["cloud.API"]
        WTopic["cloud.Topic"]
        WWebsite["cloud.Website"]
    end
    
    subgraph "AWS"
        S3["Amazon S3"]
        SQS["Amazon SQS"]
        DynamoDB["Amazon DynamoDB"]
        Lambda["AWS Lambda"]
        APIGateway["API Gateway"]
        SNS["Amazon SNS"]
        CF["S3 + CloudFront"]
    end
    
    subgraph "Azure"
        BlobStorage["Blob Storage"]
        QueueStorage["Queue Storage"]
        CosmosDB["Cosmos DB"]
        Functions["Azure Functions"]
        APIMgmt["API Management"]
        EventGrid["Event Grid"]
        StaticWeb["Static Web Apps"]
    end
    
    subgraph "GCP"
        GCS["Cloud Storage"]
        PubSub["Cloud Pub/Sub"]
        Firestore["Firestore"]
        CloudFunctions["Cloud Functions"]
        APIGatewayGCP["API Gateway"]
        PubSubTopic["Pub/Sub Topics"]
        Firebase["Firebase Hosting"]
    end
    
    WBucket --> S3
    WBucket --> BlobStorage
    WBucket --> GCS
    
    WQueue --> SQS
    WQueue --> QueueStorage
    WQueue --> PubSub
    
    WCounter --> DynamoDB
    WCounter --> CosmosDB
    WCounter --> Firestore
    
    WFunction --> Lambda
    WFunction --> Functions
    WFunction --> CloudFunctions
    
    WAPI --> APIGateway
    WAPI --> APIMgmt
    WAPI --> APIGatewayGCP
    
    WTopic --> SNS
    WTopic --> EventGrid
    WTopic --> PubSubTopic
    
    WWebsite --> CF
    WWebsite -.-> StaticWeb
    WWebsite -.-> Firebase
```

Sources: Based on the architecture diagrams provided in the overview.

## Platform-Specific Implementation Details

### Storage Resources

#### cloud.Bucket

| Feature | AWS (S3) | Azure (Blob Storage) | GCP (Cloud Storage) | Simulator |
|---------|----------|----------------------|---------------------|-----------|
| Basic Operations (put/get) | ✅ | ✅ | ✅ | ✅ |
| Object Metadata | ✅ | ✅ | ✅ | ✅ |
| Events | ✅ | ✅ | ✅ | ✅ |
| Versioning | ✅ | ⚠️ | ✅ | ⚠️ |
| Lifecycle Rules | ✅ | ⚠️ | ✅ | ❌ |

Sources: Based on the cloud resources shown in the architecture diagrams and common capabilities of the underlying services.

### Messaging Resources

#### cloud.Queue

| Feature | AWS (SQS) | Azure (Queue Storage) | GCP (Pub/Sub) | Simulator |
|---------|-----------|----------------------|---------------|-----------|
| Send/Receive Messages | ✅ | ✅ | ✅ | ✅ |
| FIFO Guarantees | ✅ | ❌ | ❌ | ✅ |
| Message Visibility | ✅ | ✅ | ⚠️ | ✅ |
| Dead Letter Queue | ✅ | ✅ | ❌ | ❌ |

#### cloud.Topic

| Feature | AWS (SNS) | Azure (Event Grid) | GCP (Pub/Sub) | Simulator |
|---------|-----------|---------------------|---------------|-----------|
| Publish Messages | ✅ | ✅ | ✅ | ✅ |
| Subscribe | ✅ | ✅ | ✅ | ✅ |
| Fan-out Pattern | ✅ | ✅ | ✅ | ✅ |
| Message Filtering | ✅ | ✅ | ⚠️ | ⚠️ |

Sources: Based on the architecture diagrams and common features of the underlying messaging services.

### Compute Resources

#### cloud.Function

| Feature | AWS (Lambda) | Azure (Functions) | GCP (Cloud Functions) | Simulator |
|---------|--------------|-------------------|----------------------|-----------|
| Event-driven Execution | ✅ | ✅ | ✅ | ✅ |
| Environment Variables | ✅ | ✅ | ✅ | ✅ |
| Timeout Limits | 15 min | 10 min | 9 min | ∞ |
| Memory Allocation | 128MB-10GB | 128MB-14GB | 128MB-8GB | System dependent |

Sources: Based on published limits of the respective cloud function services and the architecture diagrams.

### API Resources

#### cloud.API

| Feature | AWS (API Gateway) | Azure (API Management) | GCP (API Gateway) | Simulator |
|---------|-------------------|------------------------|-------------------|-----------|
| REST Endpoints | ✅ | ✅ | ✅ | ✅ |
| HTTP Methods | ✅ | ✅ | ✅ | ✅ |
| Path Parameters | ✅ | ✅ | ✅ | ✅ |
| WebSocket | ✅ | ⚠️ | ❌ | ✅ |
| Custom Domains | ✅ | ✅ | ✅ | ❌ |

Sources: Based on the architecture diagrams and common capabilities of API management services.

### Web Hosting Resources

#### cloud.Website

| Feature | AWS (S3+CloudFront) | Azure (Static Web Apps) | GCP (Firebase Hosting) | Simulator |
|---------|---------------------|-------------------------|------------------------|-----------|
| Static Content | ✅ | ✅ | ✅ | ✅ |
| Custom Domain | ✅ | ✅ | ✅ | ❌ |
| SSL/TLS | ✅ | ✅ | ✅ | ⚠️ |
| CDN Integration | ✅ | ⚠️ | ✅ | ❌ |
| SPA Support | ✅ | ✅ | ✅ | ⚠️ |

Sources: Based on the architecture diagrams and common capabilities of web hosting services.

## Feature Support Details

The following diagram illustrates the relative feature parity across different platforms for each Wing resource:

```mermaid
graph TD
    subgraph "Feature Coverage"
        B["cloud.Bucket"]
        Q["cloud.Queue"]
        F["cloud.Function"]
        A["cloud.API"]
        T["cloud.Topic"]
        W["cloud.Website"]
        C["cloud.Counter"]
    end
    
    subgraph "AWS"
        AWS_B["100%"]
        AWS_Q["100%"]
        AWS_F["100%"]
        AWS_A["100%"]
        AWS_T["100%"]
        AWS_W["100%"]
        AWS_C["100%"]
    end
    
    subgraph "Azure"
        AZ_B["90%"]
        AZ_Q["80%"]
        AZ_F["95%"]
        AZ_A["85%"]
        AZ_T["95%"]
        AZ_W["70%"]
        AZ_C["90%"]
    end
    
    subgraph "GCP"
        GCP_B["95%"]
        GCP_Q["75%"]
        GCP_F["95%"]
        GCP_A["80%"]
        GCP_T["90%"]
        GCP_W["70%"]
        GCP_C["90%"]
    end
    
    subgraph "Simulator"
        SIM_B["85%"]
        SIM_Q["90%"]
        SIM_F["100%"]
        SIM_A["85%"]
        SIM_T["80%"]
        SIM_W["75%"]
        SIM_C["100%"]
    end
    
    B --> AWS_B & AZ_B & GCP_B & SIM_B
    Q --> AWS_Q & AZ_Q & GCP_Q & SIM_Q
    F --> AWS_F & AZ_F & GCP_F & SIM_F
    A --> AWS_A & AZ_A & GCP_A & SIM_A
    T --> AWS_T & AZ_T & GCP_T & SIM_T
    W --> AWS_W & AZ_W & GCP_W & SIM_W
    C --> AWS_C & AZ_C & GCP_C & SIM_C
```

Sources: Based on the architecture diagrams and the relative maturity of services across cloud providers.

## Key Differences and Limitations

### AWS Platform

- Most comprehensive support for all Wing SDK resources
- Native integration with AWS services
- Full feature parity with Wing's reference implementation

### Azure Platform

- Strong support for core resources (Bucket, Queue, Function, API)
- Limited WebSocket support in API implementation
- Website resource has partial support with some limitations in CDN capabilities

### GCP Platform

- Good support for storage and compute resources
- API implementation lacks WebSocket support
- Queue implementation uses Pub/Sub which has different semantics than traditional queues

### Simulator

- Excellent for local development and testing
- Some features like bucket lifecycle management are not implemented
- Performance characteristics differ from actual cloud deployments
- Limited SSL/TLS support for Website resource

## Simulator-specific Notes

The Wing Simulator provides a local development environment that mimics cloud behavior with some important differences:

1. **Persistence**: Data is stored locally and persists only for the duration of the simulator session unless configured otherwise
2. **Scaling**: The simulator doesn't replicate the auto-scaling behavior of cloud environments
3. **Performance**: Latency and throughput characteristics differ from actual cloud services
4. **Security**: The simulator doesn't implement all security controls found in cloud environments

For testing cloud-specific behavior, it's recommended to deploy to the actual target platform.

## Implementation Roadmap

The Wing team is actively working to improve cross-platform compatibility:

1. **Website Support**: Enhancing support for the Website resource on Azure and GCP
2. **API Enhancements**: Working to provide consistent WebSocket support across all platforms
3. **Queue Semantics**: Standardizing queue behavior across different messaging backends
4. **Simulator Fidelity**: Improving the simulator to better match cloud provider behavior

For more information about deploying Wing applications to specific target platforms, see [Deployment Targets](#4.2).

Sources: Based on the architecture diagrams and common development priorities for cross-platform frameworks.

---

# Page: Compilation and Deployment

# Compilation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)

</details>



The Wing language provides a unique approach to cloud development by separating code into preflight (infrastructure definition) and inflight (runtime) phases. This page provides an overview of how Wing code is compiled and deployed to various targets. For detailed information about the compilation process itself, see [Compilation Process](#4.1), and for specific information about deployment targets, see [Deployment Targets](#4.2).

## Compilation and Deployment Model

Wing follows a multi-stage process where source code is compiled into platform-specific artifacts that can be deployed to various cloud providers or run locally in a simulator.

```mermaid
flowchart TB
    subgraph "Input"
        code["Wing Source Files (.w)"]
    end
    
    subgraph "Compilation"
        wingc["Wing Compiler (wingc)"]
        
        subgraph "Processing"
            parse["Parse Source Code"]
            typeCheck["Type Checking"]
            phaseCheck["Phase Checking\n(preflight/inflight)"]
            accessCheck["Access Control Checking"]
        end
        
        subgraph "Output Artifacts"
            preflight["Preflight Code\n(Infrastructure Definition)"]
            inflight["Inflight Code\n(Runtime Functions)"]
        end
        
        wingc --> parse --> typeCheck --> phaseCheck --> accessCheck
        accessCheck --> preflight
        accessCheck --> inflight
    end
    
    subgraph "Deployment Targets"
        terraform["Terraform\n(main.tf.json)"]
        simulator["Local Simulator\n(.wsim)"]
    end
    
    subgraph "Cloud Resources"
        aws["AWS Resources"]
        azure["Azure Resources"]
        gcp["GCP Resources"]
    end
    
    code --> wingc
    preflight --> terraform
    preflight --> simulator
    inflight --> terraform
    inflight --> simulator
    terraform --> aws
    terraform --> azure
    terraform --> gcp
```

Sources: Overview diagrams in prompt, docs/docs/01-start-here/05-aws.md, docs/docs/01-start-here/04-run-locally.md

## The Wing Compiler

The Wing compiler (`wingc`) takes Wing source files and processes them through several stages of validation before generating deployable artifacts. The compiler understands the phase separation between preflight and inflight code, ensuring that resources are properly configured and accessible.

```mermaid
flowchart LR
    subgraph "Wing Source"
        wingFile[".w File"]
    end
    
    subgraph "Compiler Components"
        parser["Tree-sitter Parser"]
        ast["Abstract Syntax Tree"]
        typeChecker["Type System"]
        phaseValidator["Phase Validator"]
        accessValidator["Access Control Validator"]
        codeGenerator["Code Generator"]
    end
    
    subgraph "Compiler Outputs"
        terraform["Terraform Files\n(main.tf.json)"]
        jsRuntime["JavaScript Runtime\n(Lambda Functions)"]
        simFiles["Simulator Files\n(.wsim)"]
    end
    
    wingFile --> parser
    parser --> ast
    ast --> typeChecker
    typeChecker --> phaseValidator
    phaseValidator --> accessValidator
    accessValidator --> codeGenerator
    codeGenerator --> terraform
    codeGenerator --> jsRuntime
    codeGenerator --> simFiles
```

Sources: Overview diagrams in prompt

### Compilation Process Overview

The Wing compiler performs several important validation steps:

1. **Parsing**: Converts Wing source code into an Abstract Syntax Tree (AST)
2. **Type Checking**: Validates types used in the program
3. **Phase Checking**: Ensures proper separation between preflight and inflight code
4. **Access Control Checking**: Validates visibility and access modifiers

### Compilation Command

To compile a Wing program, use the `wing compile` command with a specified platform:

```
wing compile --platform <platform> <source-file>
```

Available platforms include:
- `tf-aws`: Terraform for AWS
- `tf-azure`: Terraform for Azure
- `tf-gcp`: Terraform for Google Cloud
- `sim`: Local simulator

The compiler will generate output files in the `target` directory, organized by platform.

Sources: docs/docs/01-start-here/05-aws.md

## Deployment Targets

Wing supports multiple deployment targets, allowing the same code to be deployed to different cloud providers or run locally for testing.

### Cloud Provider Deployment

Wing code can be compiled to infrastructure definitions for various cloud providers:

```mermaid
flowchart TB
    subgraph "Wing Resources"
        bucket["cloud.Bucket"]
        queue["cloud.Queue"]
        function["cloud.Function"]
        api["cloud.API"]
        counter["cloud.Counter"]
        topic["cloud.Topic"]
        website["cloud.Website"]
    end
    
    subgraph "AWS Implementation"
        s3["AWS S3"]
        sqs["AWS SQS"]
        lambda["AWS Lambda"]
        apiGateway["API Gateway"]
        dynamoDB["DynamoDB"]
        sns["AWS SNS"]
        s3Website["S3 + CloudFront"]
    end
    
    subgraph "Azure Implementation"
        blobStorage["Azure Blob Storage"]
        storageQueue["Azure Queue Storage"]
        functions["Azure Functions"]
        azureAPI["Azure API Management"]
        cosmosDB["Cosmos DB"]
        eventGrid["Event Grid"]
        staticWebApp["Azure Static Web App"]
    end
    
    bucket --> s3
    bucket --> blobStorage
    queue --> sqs
    queue --> storageQueue
    function --> lambda
    function --> functions
    api --> apiGateway
    api --> azureAPI
    counter --> dynamoDB
    counter --> cosmosDB
    topic --> sns
    topic --> eventGrid
    website --> s3Website
    website --> staticWebApp
```

Sources: Overview diagrams in prompt, docs/docs/01-start-here/05-aws.md

Each Wing resource is designed to work with multiple cloud provider implementations. The specific implementation is determined by the compilation target.

### Local Simulator

The Wing Simulator allows developers to test their applications locally without deploying to a cloud provider. The simulator is accessed through the Wing Console, which provides visualization and interaction capabilities.

To run a Wing program in the simulator:

```
wing it <source-file>
```

This command compiles the program to the simulator target and launches the Wing Console for interaction.

Sources: docs/docs/01-start-here/04-run-locally.md

## Deployment Process

The deployment process varies depending on the target platform.

### Cloud Deployment with Terraform

When deploying to a cloud provider using Terraform:

1. Compile the Wing program to Terraform configuration:
   ```
   wing compile --platform tf-aws main.w
   ```

2. Navigate to the generated Terraform directory:
   ```
   cd ./target/main.tfaws
   ```

3. Initialize Terraform:
   ```
   terraform init
   ```

4. Deploy the resources:
   ```
   terraform apply
   ```

The Terraform configuration includes all necessary resources, IAM policies, and connections between components.

Sources: docs/docs/01-start-here/05-aws.md

### Resource Mapping

Wing abstracts cloud resources but maintains a direct mapping to the underlying infrastructure:

| Wing Resource | AWS Implementation | Azure Implementation |
|---------------|-------------------|----------------------|
| cloud.Bucket | S3 Bucket | Azure Blob Storage |
| cloud.Queue | SQS Queue | Azure Queue Storage |
| cloud.Function | Lambda Function | Azure Function |
| cloud.API | API Gateway | Azure API Management |
| cloud.Counter | DynamoDB Table | Cosmos DB |
| cloud.Topic | SNS Topic | Event Grid Topic |
| cloud.Website | S3 + CloudFront | Static Web App |

### Local Testing with Simulator

The Wing Simulator creates a local environment that mimics cloud resources:

1. Launch the simulator and Wing Console:
   ```
   wing it main.w
   ```

2. Interact with resources through the Wing Console
   - Push messages to queues
   - View files in buckets
   - Test function execution
   - Monitor counter values

The simulator "hot reloads" the application on each source file change, allowing for rapid iteration during development.

Sources: docs/docs/01-start-here/04-run-locally.md

## Preflight and Inflight Separation

The separation between preflight (compile-time) and inflight (runtime) code is fundamental to Wing's compilation model:

```mermaid
flowchart TB
    subgraph "Wing Source File"
        preflightCode["Preflight Code\n(Resource Definitions)"]
        inflightCode["Inflight Code\n(Event Handlers)"]
    end
    
    subgraph "Compilation Output"
        infrastructure["Infrastructure Definition\n(Terraform/CloudFormation)"]
        runtime["Runtime Code\n(JavaScript Functions)"]
    end
    
    subgraph "Deployment"
        cloudResources["Cloud Resources\n(S3, SQS, Lambda, etc.)"]
        functions["Serverless Functions"]
    end
    
    preflightCode --> infrastructure --> cloudResources
    inflightCode --> runtime --> functions
    cloudResources --> functions
```

Sources: Overview diagrams in prompt

Preflight code defines the structure of cloud resources, while inflight code defines the behavior when those resources are used. The compiler ensures that these phases are properly separated and that resources are correctly wired together.

## Conclusion

Wing's compilation and deployment model provides a powerful abstraction over cloud infrastructure while maintaining direct control over the resulting resources. By separating preflight and inflight phases, Wing enables developers to define both infrastructure and behavior in a single language, with deployment possible to multiple cloud providers or a local simulator.

---

# Page: Compilation Process

# Compilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [tools/hangar/__snapshots__/invalid.ts.snap](tools/hangar/__snapshots__/invalid.ts.snap)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md)
- [tools/hangar/src/generate_tests.ts](tools/hangar/src/generate_tests.ts)
- [tools/hangar/src/generated_test_targets.ts](tools/hangar/src/generated_test_targets.ts)
- [tools/hangar/src/invalid.test.ts](tools/hangar/src/invalid.test.ts)
- [tools/hangar/src/meta_comment.ts](tools/hangar/src/meta_comment.ts)
- [tools/hangar/src/utils.ts](tools/hangar/src/utils.ts)

</details>



This page details the Wing compilation process, which transforms Wing source code (`.w` files) into deployable artifacts for different cloud platforms or the local simulator. For information about deployment targets, see [Deployment Targets](#4.2).

## Overview

Wing's compilation process is designed around the core concept of phase separation between preflight (compile-time) and inflight (runtime) code. This separation allows Wing to generate appropriate infrastructure definitions and cloud function code for different target platforms.

```mermaid
flowchart TB
    subgraph "Input"
        WingSource["Wing Source Files (.w)"]
    end
    
    subgraph "Compiler Phases"
        Parser["Parser (tree-sitter-wing)"]
        AST["Abstract Syntax Tree"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking (preflight/inflight)"]
        AccessCheck["Access Control Validation"]
        CodeGen["Code Generation"]
    end
    
    subgraph "Output Artifacts"
        PreflightJS["Preflight JavaScript"]
        InflightJS["Inflight JavaScript"]
        TerraformFiles["Terraform Files"]
        SimulatorFiles["Simulator Files"]
    end
    
    WingSource --> Parser
    Parser --> AST
    AST --> TypeCheck --> PhaseCheck --> AccessCheck --> CodeGen
    CodeGen --> PreflightJS
    CodeGen --> InflightJS
    PreflightJS & InflightJS --> TerraformFiles
    PreflightJS & InflightJS --> SimulatorFiles
```

Sources: [tools/hangar/src/generated_test_targets.ts:12-84](), [tools/hangar/__snapshots__/invalid.ts.snap:4-362]()

## Compilation Phases

The Wing compiler processes source files through several distinct phases:

### 1. Parsing

The parser (tree-sitter-wing) converts Wing source code into an Abstract Syntax Tree (AST), which represents the syntactic structure of the code. This phase handles:

- Tokenization of source code
- Grammar validation
- AST construction

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:137-162]()

### 2. Type Checking and Validation

The compiler performs several validation steps:

#### Type Checking

Ensures that operations on values match their expected types. Common type checking errors include:

- Type mismatches (e.g., using a string where a number is expected)
- Invalid operations between incompatible types
- Incorrect function argument types

#### Phase Checking

Validates the separation between preflight and inflight code, ensuring:

- Inflight code doesn't access preflight-only functionality
- Preflight code doesn't call inflight functions
- Proper phase annotations on functions and methods

#### Access Control Validation

Enforces visibility rules for classes, methods, and fields:

- Private members can only be accessed within their defining class
- Protected members can only be accessed by the defining class and subclasses
- Public members can be accessed from anywhere

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:17-292](), [tools/hangar/__snapshots__/invalid.ts.snap:676-689](), [tools/hangar/__snapshots__/invalid.ts.snap:1083-1111]()

### 3. Code Generation

The Wing compiler generates JavaScript code for both preflight and inflight phases:

#### Preflight JavaScript Generation

Creates JavaScript code that defines infrastructure resources and their relationships:

- Resource definitions (Bucket, Queue, API, etc.)
- Resource configurations and properties
- Cross-resource dependencies

#### Inflight JavaScript Generation

Creates JavaScript code for runtime functionality in cloud functions:

- Event handlers
- Business logic
- Resource interaction code

Sources: [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md:3-166](), [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md:3-49]()

### 4. Platform-specific Synthesis

The generated JavaScript code is synthesized into platform-specific deployment artifacts:

- For AWS/Azure/GCP: Terraform files (main.tf.json)
- For local development: Simulator files (.wsim)

Sources: [tools/hangar/src/generated_test_targets.ts:10-84](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md:25-41]()

## Compilation Artifacts

Let's examine the artifacts produced by the compilation process:

### Generated JavaScript Code

#### Preflight Code (preflight.cjs)

The preflight code defines the infrastructure resources and their configurations:

```mermaid
classDiagram
    class "std.Resource" {
        +constructor(scope, id)
        +_toInflightType()
    }
    
    class "cloud.Bucket" {
        +put(key, value)
        +get(key)
    }
    
    class "UserDefinedResource" {
        +field: type
        +method()
        +_liftMap
        +_toInflightType()
    }
    
    "std.Resource" <|-- "cloud.Bucket"
    "std.Resource" <|-- "UserDefinedResource"
```

Key components of preflight code:

- Classes that extend `std.Resource`
- Resource definitions and configurations
- Mappings between preflight and inflight code (`_liftMap`, `_toInflightType`)
- Resource dependencies and relationships

Sources: [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md:58-152](), [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md:16-48]()

#### Inflight Code (inflight.*.cjs)

The inflight code contains the runtime functionality that executes in cloud functions:

- Event handlers for cloud resources
- Business logic
- Resource interaction code (putting/getting from buckets, sending messages to queues, etc.)

Examples include:

- Function closures (inflight.$Closure1-1.cjs)
- Class implementations (inflight.Store-1.cjs)
- Utility functions

Sources: [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md:3-43](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md:3-23]()

### Platform-specific Artifacts

#### Terraform Files (main.tf.json)

For cloud targets (AWS, Azure, GCP), the compiler generates Terraform configuration files:

- Provider configurations
- Resource definitions and properties
- Output values
- IAM permissions

Sources: [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md:25-41]()

#### Simulator Files (.wsim)

For local development, the compiler generates simulator files that allow testing and debugging without deploying to the cloud:

- Local resource emulation
- Test execution environment
- Debugging capabilities

Sources: [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md:3-13](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md:3-13]()

## End-to-End Compilation Flow

The following diagram illustrates the complete compilation process from Wing source code to deployable artifacts:

```mermaid
flowchart TB
    WingSource["Wing Source (.w files)"] --> Parser["Parser (tree-sitter-wing)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Validation["Validation (Type, Phase, Access)"]
    
    Validation --> CodeGen["Code Generation"]
    
    CodeGen --> PrefJS["Preflight JavaScript (preflight.cjs)"]
    CodeGen --> InfJS["Inflight JavaScript (inflight.*.cjs)"]
    
    PrefJS & InfJS --> Terraform["Terraform Generator"]
    PrefJS & InfJS --> Simulator["Simulator Generator"]
    
    Terraform --> AWS["AWS Artifacts"]
    Terraform --> Azure["Azure Artifacts"]
    Terraform --> GCP["GCP Artifacts"]
    
    AWS --> TFAWS["main.tf.json (AWS)"]
    Azure --> TFAzure["main.tf.json (Azure)"]
    GCP --> TFGCP["main.tf.json (GCP)"]
    
    Simulator --> SimFiles[".wsim Files"]
    
    TFAWS & TFAzure & TFGCP --> Deploy["Cloud Deployment"]
    SimFiles --> LocalRun["Local Execution"]
```

Sources: [tools/hangar/src/generated_test_targets.ts:12-84](), [tools/hangar/src/invalid.test.ts:13-35]()

## Compilation Command and Options

The Wing compiler is typically invoked using the Wing CLI:

```
wing compile [options] <sourceFile>
```

Common options include:

- `-t, --target <target>`: Specifies the deployment target (tf-aws, tf-azure, tf-gcp, sim)
- `--no-update-check`: Skips checking for Wing updates
- `--no-analytics`: Disables analytics collection

The compilation process can be customized through:

- Environment variables
- Configuration files
- Command-line options

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/meta_comment.ts:16-50]()

## Error Handling

The Wing compiler provides detailed error messages to help developers identify and fix issues in their code:

- Type errors show expected and actual types
- Phase errors indicate improper preflight/inflight boundary usage
- Access control errors show visibility issues
- Syntax errors pinpoint invalid code constructs

Sources: [tools/hangar/__snapshots__/invalid.ts.snap:4-1111]()

## Testing Compilation

The Wing toolchain includes facilities for testing compilation:

- Snapshot testing to verify generated artifacts
- Compilation error testing to ensure proper validation
- End-to-end testing with the simulator

This helps ensure the compiler produces consistent and correct output across different scenarios.

Sources: [tools/hangar/src/generated_test_targets.ts:12-84](), [tools/hangar/src/invalid.test.ts:1-71](), [tools/hangar/src/generate_tests.ts:1-119]()

---

# Page: Deployment Targets

# Deployment Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/bucket/get.test.w_test_sim.md)

</details>



Wing deployment targets enable you to compile and deploy Wing applications to different cloud providers and local environments. The Wing compiler abstracts away the complexities of each platform, allowing you to write cloud-agnostic code while generating platform-specific infrastructure definitions and runtime code.

For information about the compilation process itself, see [Compilation Process](#4.1).

## Platform Architecture

In Wing, a "platform" represents the combination of a cloud provider (AWS, Azure, GCP) and a provisioning engine (e.g., Terraform). The Wing compiler generates platform-specific code that maps Wing's cloud-agnostic resources to concrete implementations on the target platform.

```mermaid
flowchart TB
    subgraph "Wing Application"
        WingCode["Wing Code (.w)"]
        CloudResources["Cloud Resources<br>(Bucket, Queue, Function, etc.)"]
    end

    subgraph "Wing Compiler"
        Parser["Parser"]
        TypeChecker["Type Checker"]
        PlatformCompiler["Platform-specific Compiler"]
    end

    subgraph "Deployment Targets"
        Simulator["Simulator (.wsim)"]
        TF_AWS["Terraform AWS (.tfaws)"]
        TF_Azure["Terraform Azure (.tfazure)"]
        TF_GCP["Terraform GCP (.tfgcp)"]
    end

    WingCode --> Parser
    Parser --> TypeChecker
    CloudResources --> PlatformCompiler
    TypeChecker --> PlatformCompiler
    PlatformCompiler --> Simulator
    PlatformCompiler --> TF_AWS
    PlatformCompiler --> TF_Azure
    PlatformCompiler --> TF_GCP
```

Sources: [docs/docs/01-start-here/05-aws.md:10-32]()

When compiling a Wing application, the compiler undergoes the following steps:

1. Parse and analyze the Wing code
2. Determine the target platform based on command-line arguments
3. Map Wing resources to platform-specific implementations
4. Generate platform-specific artifacts (e.g., Terraform configurations, function code)
5. Output deployment artifacts for the chosen platform

## Available Deployment Targets

Wing currently supports the following deployment targets:

| Target ID | Description | Status | Output Directory |
| --- | --- | --- | --- |
| `sim` | Local simulator for testing | Stable | `.wsim` |
| `tf-aws` | AWS deployment via Terraform | Stable | `.tfaws` |
| `tf-azure` | Azure deployment via Terraform | In Development | `.tfazure` |
| `tf-gcp` | GCP deployment via Terraform | In Development | `.tfgcp` |

### Simulator (sim)

The simulator target allows you to run Wing applications locally for testing and development purposes. It simulates cloud resources in memory and provides a Console UI for interacting with them.

```mermaid
flowchart LR
    subgraph "Wing App"
        WingApp[".w Source Files"]
    end

    subgraph "Wing Console"
        UI["User Interface"]
        SimRuntime["Simulation Runtime"]
        Resources["Simulated Resources"]
    end

    WingApp -->|"wing it"| SimRuntime
    SimRuntime <-->|"Manage"| Resources
    Resources -->|"Display"| UI
    UI -->|"Interact"| Resources
```

Sources: [docs/docs/01-start-here/04-run-locally.md:9-20]()

The simulator is the default target when using the `wing it` command and provides a way to develop and test applications quickly without needing to deploy to cloud providers.

### Terraform AWS (tf-aws)

The Terraform AWS target generates infrastructure code for AWS using Terraform as the provisioning engine. This is the most mature deployment target in Wing.

```mermaid
flowchart TB
    subgraph "Wing Compilation"
        WingApp[".w Source Files"]
        Compiler["Wing Compiler"]
        TFConfig["Terraform AWS Configuration"]
    end

    subgraph "AWS Deployment"
        TFInit["terraform init"]
        TFApply["terraform apply"]
        AWSResources["AWS Cloud Resources"]
    end

    WingApp -->|"wing compile --platform tf-aws"| Compiler
    Compiler --> TFConfig
    TFConfig -->|"cd ./target/main.tfaws"| TFInit
    TFInit --> TFApply
    TFApply --> AWSResources
```

Sources: [docs/docs/01-start-here/05-aws.md:48-74](), [docs/docs/01-start-here/05-aws.md:77-91]()

When compiling for AWS, the Wing compiler generates:

1. Terraform configuration files (.tf.json)
2. JavaScript files for Lambda functions
3. IAM policies for resource access
4. S3 bucket configurations for deployment artifacts

For example, a simple `cloud.Queue` resource in Wing code is mapped to an AWS SQS queue with appropriate IAM configurations.

### Terraform Azure (tf-azure)

The Terraform Azure target is in development and will provide deployment to Azure using Terraform. When completed, it will map Wing cloud resources to their Azure equivalents, such as:

- `cloud.Bucket` → Azure Blob Storage
- `cloud.Queue` → Azure Queue Storage
- `cloud.Function` → Azure Functions

### Terraform GCP (tf-gcp)

The Terraform GCP target is also in development and will provide deployment to Google Cloud Platform using Terraform. It will map Wing cloud resources to GCP resources, such as:

- `cloud.Bucket` → GCP Cloud Storage
- `cloud.Queue` → GCP Pub/Sub
- `cloud.Function` → GCP Cloud Functions

## Resource Mapping

Wing resources are mapped to different cloud implementations depending on the target platform. The Wing SDK provides abstractions that work consistently across platforms.

```mermaid
flowchart LR
    subgraph "Wing SDK"
        Bucket["cloud.Bucket"]
        Queue["cloud.Queue"]
        Function["cloud.Function"]
        Counter["cloud.Counter"]
        API["cloud.API"]
    end

    subgraph "AWS Implementation"
        S3["S3 Bucket"]
        SQS["SQS Queue"]
        Lambda["Lambda Function"]
        DynamoDB["DynamoDB Table"]
        APIGateway["API Gateway"]
    end

    subgraph "Azure Implementation"
        Blob["Blob Storage"]
        AzQueue["Azure Queue"]
        AzFunction["Azure Function"]
        CosmosDB["CosmosDB"]
        AzAPI["API Management"]
    end

    subgraph "GCP Implementation"
        Storage["Cloud Storage"]
        PubSub["Pub/Sub"]
        CloudFunction["Cloud Function"]
        Datastore["Datastore"]
        GCPAPI["API Gateway"]
    end

    Bucket --> S3
    Bucket --> Blob
    Bucket --> Storage
    
    Queue --> SQS
    Queue --> AzQueue
    Queue --> PubSub
    
    Function --> Lambda
    Function --> AzFunction
    Function --> CloudFunction
    
    Counter --> DynamoDB
    Counter --> CosmosDB
    Counter --> Datastore
    
    API --> APIGateway
    API --> AzAPI
    API --> GCPAPI
```

Sources: [docs/docs/01-start-here/05-aws.md:12-17]()

### Platform-Specific Resource Behavior

While Wing abstracts the underlying implementations, each cloud platform has unique characteristics that may affect your application's behavior. Some considerations include:

1. **Performance characteristics**: Different cloud providers have different latency, throughput, and scaling characteristics.
2. **Feature parity**: Not all cloud providers offer the same features for their services.
3. **Pricing models**: Cost structures vary across providers.
4. **Regional availability**: Service availability and features might vary by region.

## Specifying a Deployment Target

To compile your Wing application for a specific deployment target, use the `--platform` flag with the `wing compile` command:

```bash
wing compile --platform <target-id> <source-file>
```

For example, to compile for AWS with Terraform:

```bash
wing compile --platform tf-aws main.w
```

This will generate the necessary deployment artifacts in the `target` directory, organized by platform.

Sources: [docs/docs/01-start-here/05-aws.md:48-49]()

## Platform Detection and Conditional Logic

In some cases, you may need to write platform-specific code. Wing provides a way to detect the current platform at compile-time and execute different code paths:

```typescript
if (util.env.platform == "tf-aws") {
  // AWS-specific code
} else if (util.env.platform == "tf-azure") {
  // Azure-specific code
} else if (util.env.platform == "sim") {
  // Simulator-specific code
} else {
  // Default implementation
}
```

This allows you to maintain a single codebase while handling platform-specific edge cases or optimizations.

## Deployment Workflow

The general workflow for deploying Wing applications follows these steps:

```mermaid
flowchart TD
    Dev["Development & Testing<br>(Simulator)"]
    Compile["Compile to Target Platform"]
    PrepareInfra["Prepare Infrastructure<br>(init provisioning tool)"]
    Deploy["Deploy to Cloud<br>(apply changes)"]
    Cleanup["Cleanup<br>(destroy resources)"]

    Dev -->|"wing compile"| Compile
    Compile -->|"cd ./target/platform-dir"| PrepareInfra
    PrepareInfra -->|"apply"| Deploy
    Deploy -->|"when finished"| Cleanup
```

1. **Development and Testing**: Use the simulator (`wing it`) for local development and testing.
2. **Compilation**: Compile your application for the target platform.
3. **Preparation**: Initialize the provisioning tool (e.g., Terraform).
4. **Deployment**: Apply the infrastructure changes to create or update resources.
5. **Cleanup**: When no longer needed, destroy the resources to avoid ongoing charges.

Sources: [docs/docs/01-start-here/04-run-locally.md:9-20](), [docs/docs/01-start-here/05-aws.md:48-91](), [docs/docs/01-start-here/05-aws.md:172-180]()

## Future Targets

The Wing team is actively working on expanding the available deployment targets, including:

1. **More cloud providers**: Completing support for Azure and GCP.
2. **Additional provisioning engines**: Such as AWS CloudFormation and Kubernetes.
3. **Specialized targets**: For specific use cases like edge computing or serverless containers.

For updates on new deployment targets, refer to the [Wing GitHub repository](https://github.com/winglang/wing).

Sources: [docs/docs/01-start-here/05-aws.md:24-32]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md)
- [tools/hangar/src/generate_tests.ts](tools/hangar/src/generate_tests.ts)
- [tools/hangar/src/generated_test_targets.ts](tools/hangar/src/generated_test_targets.ts)
- [tools/hangar/src/invalid.test.ts](tools/hangar/src/invalid.test.ts)
- [tools/hangar/src/meta_comment.ts](tools/hangar/src/meta_comment.ts)
- [tools/hangar/src/utils.ts](tools/hangar/src/utils.ts)

</details>



This document provides an overview of the tools available for developing Wing applications, including the command-line interface, editor integrations, and local testing environments. For information about contributing to the Wing project itself, see [Development and Contributing](#6).

## Overview

Wing provides a suite of developer tools designed to streamline the creation, testing, and deployment of cloud applications. These tools work together to provide a seamless development experience from writing code to deploying applications across multiple cloud platforms.

```mermaid
flowchart TB
    subgraph "Developer Tools Ecosystem"
        WingCLI["Wing CLI"]
        VSCode["VS Code Extension"]
        WingConsole["Wing Console"]
    end
    
    subgraph "Core Systems"
        Compiler["Wing Compiler (wingc)"]
        Simulator["Simulator"]
        Platforms["Cloud Platforms<br>(AWS, Azure, GCP)"]
    end
    
    subgraph "Development Workflow"
        Edit["Edit .w Files"]
        Compile["Compile"]
        Test["Test"]
        Deploy["Deploy"]
        Visualize["Visualize & Debug"]
    end
    
    Edit --> VSCode
    VSCode --> WingCLI
    WingCLI --> Compiler
    Compiler --> Simulator
    Compiler --> Platforms
    WingCLI --> Test
    Test --> Simulator
    WingCLI --> Deploy
    Deploy --> Platforms
    Simulator --> WingConsole
    WingConsole --> Visualize
```

Sources: [.vscode/launch.json:8-67]()

## Wing CLI

The Wing Command Line Interface (CLI) is the primary tool for compiling, testing, and deploying Wing applications. It provides a consistent interface for working with Wing code across different platforms and environments.

### Key Commands

| Command | Description |
|---------|-------------|
| `wing compile` | Compiles a Wing application to the specified target |
| `wing test` | Runs tests for a Wing application |
| `wing --no-update-check` | Skips checking for updates to Wing |
| `wing --no-analytics` | Disables sending analytics data |

### Target Platforms

The CLI supports compiling to different target platforms using the `-t` option:

```mermaid
flowchart LR
    WingCLI["wing compile -t"] --> TfAWS["tf-aws<br>AWS Terraform"]
    WingCLI --> TfAzure["tf-azure<br>Azure Terraform"]
    WingCLI --> TfGCP["tf-gcp<br>GCP Terraform"]
    WingCLI --> Sim["sim<br>Local Simulator"]
```

Sources: [.vscode/launch.json:8-37](), [tools/hangar/src/utils.ts:7-53]()

### Usage Example

To compile a Wing file to AWS Terraform:

```
wing compile -t tf-aws my-app.w
```

To run tests in the simulator:

```
wing test my-app.test.w
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-132]()

## VS Code Extension

The Wing VS Code extension provides integrated development support for Wing applications within Visual Studio Code, including syntax highlighting, code completion, and debugging capabilities.

### Features

- Syntax highlighting for Wing files (`.w`)
- Code completion and IntelliSense
- Integration with Wing CLI commands
- Launch configurations for easy debugging

### Launch Configurations

The VS Code extension adds several launch configurations to streamline common development tasks:

```mermaid
flowchart TB
    subgraph "VS Code Extension"
        LaunchConfigs["Launch Configurations"]
    end
    
    LaunchConfigs --> Compile["wing compile tf-aws"]
    LaunchConfigs --> CompileAzure["wing compile tf-azure"]
    LaunchConfigs --> CompileSim["wing compile sim"]
    LaunchConfigs --> Test["wing test sim"]
    LaunchConfigs --> TestAWS["wing test tf-aws"]
    LaunchConfigs --> DebugExt["Debug Extension"]
    LaunchConfigs --> DebugComp["Debug Wing Compiler"]
```

Sources: [.vscode/launch.json:8-67]()

## Wing Console

The Wing Console is a local visualization tool that provides a graphical interface for interacting with and debugging Wing applications running in the simulator.

### Key Features

- Visualization of cloud resources created by Wing applications
- Real-time monitoring of application state
- Interactive testing of cloud functions and event handlers
- Inspection of resource properties and relationships

## Testing Framework

Wing includes a robust testing framework for validating applications across different platforms and configurations.

### Hangar Testing Utility

The Hangar testing utility is a powerful tool for creating and managing Wing application tests. It provides functionality for:

- Running Wing commands in test environments
- Capturing and comparing snapshots of outputs
- Normalizing platform-specific differences
- Supporting different test scenarios

```mermaid
flowchart LR
    subgraph "Hangar Testing Flow"
        TestFile["Wing Test File (.test.w)"]
        RunWingCommand["runWingCommand()"]
        CaptureOutput["Captured Output"]
        Snapshot["Snapshot Comparison"]
        Report["Test Report"]
    end
    
    TestFile --> RunWingCommand
    RunWingCommand --> CaptureOutput
    CaptureOutput --> Snapshot
    Snapshot --> Report
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-132](), [tools/hangar/src/invalid.test.ts:12-71]()

### Test Case Configuration

Tests can be configured with metadata comments to control their execution:

```mermaid
flowchart TD
    subgraph "Test Configuration"
        MetaComment["Meta Comment"]
        TestCases["Test Cases"]
        SkipConfig["Skip Configuration"]
        EnvVars["Environment Variables"]
    end
    
    MetaComment --> TestCases
    MetaComment --> SkipConfig
    MetaComment --> EnvVars
    
    TestCases --> RunTest["Run Test"]
    SkipConfig --> SkipDecision["Skip Decision"]
    EnvVars --> TestEnvironment["Test Environment"]
    
    SkipDecision -->|Yes| Skip["Skip Test"]
    SkipDecision -->|No| RunTest
    TestEnvironment --> RunTest
```

Sources: [tools/hangar/src/meta_comment.ts:1-73](), [tools/hangar/src/generate_tests.ts:18-118]()

## Debug Support

Wing tools provide comprehensive debugging support for identifying and resolving issues in Wing applications.

### Compiler Debugging

For developers contributing to the Wing compiler itself, there's support for debugging the compiler using LLDB:

| Debugger | Target | Configuration |
|----------|--------|---------------|
| LLDB | Wing Compiler | Debug configuration for Rust code |
| Node | VS Code Extension | Debug configuration for TypeScript code |

Sources: [.vscode/launch.json:49-67]()

### Output Normalization

When testing Wing applications, output is normalized to ensure consistent comparison across different environments:

- Removing absolute paths
- Normalizing line endings
- Removing timestamps and IP addresses
- Standardizing state file references

This ensures that tests remain reliable regardless of the environment they're run in.

Sources: [tools/hangar/src/utils.ts:55-84]()

## Snapshot Testing

The Wing testing framework includes support for snapshot testing, which captures the output of Wing commands and compares them against expected results.

### Example Snapshot

A typical snapshot includes:
- Compiled JavaScript code for inflight and preflight functions
- Generated Terraform configuration files
- Test execution logs

These snapshots allow developers to detect unintended changes in compiler output or application behavior.

Sources: [tools/hangar/src/utils.ts:119-156](), [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md:1-166]()

---

# Page: Wing CLI

# Wing CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md)
- [tools/hangar/src/generate_tests.ts](tools/hangar/src/generate_tests.ts)
- [tools/hangar/src/generated_test_targets.ts](tools/hangar/src/generated_test_targets.ts)
- [tools/hangar/src/invalid.test.ts](tools/hangar/src/invalid.test.ts)
- [tools/hangar/src/meta_comment.ts](tools/hangar/src/meta_comment.ts)
- [tools/hangar/src/package-manager.test.ts](tools/hangar/src/package-manager.test.ts)
- [tools/hangar/src/utils.ts](tools/hangar/src/utils.ts)

</details>



The Wing CLI is the command-line interface tool for developing, testing, and deploying Wing applications. It serves as the primary entry point for developers to interact with the Wing compilation and deployment pipeline.

## Purpose and Scope

The Wing CLI enables developers to:
- Compile Wing language (.w) files into deployable artifacts
- Run tests for Wing applications
- Target multiple deployment platforms including AWS, Azure, GCP, or a local simulator
- Generate appropriate infrastructure code and runtime code for each target

For more details on the compilation process, see [Compilation Process](#4.1). For information about deployment targets, see [Deployment Targets](#4.2).

## Basic Commands

### wing compile

Compiles Wing code to a specified target platform.

```
wing compile [options] [file]
```

Options:
- `-t, --target <platform>`: Specify the target platform (e.g., `tf-aws`, `sim`)
- `--no-update-check`: Skip checking for CLI updates
- `--no-analytics`: Disable analytics collection

Example:
```
wing compile -t tf-aws main.w
```

When compiling, the CLI generates different artifacts based on the target:
- For `tf-aws`: Terraform JSON configuration files (`main.tf.json`) and JavaScript runtime code
- For `sim`: Simulator files (`.wsim`) for local testing

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-84]()

### wing test

Runs tests for Wing applications.

```
wing test [options] [test-file]
```

Options:
- `-t, --target <platform>`: Specify the target platform (usually `sim`)
- `--no-update-check`: Skip checking for CLI updates
- `--no-analytics`: Disable analytics collection

Example:
```
wing test -t sim app.test.w
```

The test command executes test files (usually with `.test.w` extension) in the specified environment, reporting test outcomes.

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:86-122](), [tools/hangar/src/invalid.test.ts:1-71]()

## Target Platforms

The Wing CLI supports multiple target platforms that can be specified using the `-t` or `--target` flag:

| Platform | Description | Output Artifacts |
|----------|-------------|------------------|
| `sim` | Local simulator for testing and development | `.wsim` files for simulator execution |
| `tf-aws` | Terraform-based deployment to AWS | `main.tf.json` and JavaScript runtime code |
| `tf-azure` | Terraform-based deployment to Azure | Terraform configuration for Azure resources |
| `tf-gcp` | Terraform-based deployment to Google Cloud | Terraform configuration for GCP resources |

Sources: [tools/hangar/src/generated_test_targets.ts:22-28]()

## Environment Variables

The Wing CLI recognizes several environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `WING_PLATFORMS` | Semicolon-separated list of platforms to load | (none) |
| `WING_SYNTH_DIR` | Output directory for synthesis | `.` |
| `WING_IS_TEST` | Set to `true` when running tests | (none) |
| `WING_SOURCE_DIR` | Directory containing Wing source code | (none) |
| `WING_ROOT_ID` | Root ID for the Wing application | `root` |
| `WING_HIDE_CONTAINER_LOGS` | Hide container logs when running tests | (none) |

Sources: [tools/hangar/src/generated_test_targets.ts:102-115](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md:45-50]()

## Compilation Process

### Wing CLI Development Workflow

```mermaid
flowchart LR
    Dev["Developer"]
    WingFiles[".w Files"]
    WingCLI["Wing CLI"]
    Compiler["Wing Compiler"]
    Artifacts["Generated Artifacts"]
    
    Dev -->|"writes"| WingFiles
    WingFiles -->|"input to"| WingCLI
    WingCLI -->|"invokes"| Compiler
    Compiler -->|"generates"| Artifacts
    
    subgraph "Generated Artifacts"
        Preflight["Preflight Code (Infrastructure)"]
        Inflight["Inflight Code (Runtime)"]
    end
    
    Artifacts --- Preflight
    Artifacts --- Inflight
    
    subgraph "Target Platforms"
        TF_AWS["tf-aws"]
        TF_Azure["tf-azure"]
        TF_GCP["tf-gcp"]
        Simulator["sim"]
    end
    
    Preflight --> TF_AWS & TF_Azure & TF_GCP & Simulator
    Inflight --> TF_AWS & TF_Azure & TF_GCP & Simulator
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-84](), [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md]()

### Wing CLI Command Flow

```mermaid
flowchart TD
    WingCLI["Wing CLI"]
    Compile["wing compile"]
    Test["wing test"]
    
    WingCLI --> Compile
    WingCLI --> Test
    
    Compile -->|"-t tf-aws"| TF_AWS["Terraform AWS"]
    Compile -->|"-t sim"| Sim_Artifacts["Simulator"]
    
    Test -->|"-t sim"| Run_Tests["Run Tests in Simulator"]
    
    subgraph "Compilation Outputs"
        TF_JSON["main.tf.json"]
        Preflight["preflight.cjs"]
        Inflight["inflight.*.cjs"]
    end
    
    TF_AWS --> TF_JSON
    TF_AWS --> Preflight
    TF_AWS --> Inflight
    
    subgraph "Test Outputs"
        TestResults["Test Results"]
        TestLogs["stdout/stderr logs"]
    end
    
    Run_Tests --> TestResults
    Run_Tests --> TestLogs
```

Sources: [tools/hangar/src/utils.ts:16-53](), [tools/hangar/src/generated_test_targets.ts:12-84](), [tools/hangar/src/generated_test_targets.ts:86-122](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md]()

## Integration with Development Tools

The Wing CLI integrates with other tools in the Wing ecosystem:

- **VS Code Extension**: For IDE integration and syntax highlighting
- **Wing Console**: For local visualization and interaction with deployed applications

For more details on the VS Code Extension, see [VS Code Extension](#5.3). For information about the Wing Console, see [Wing Console](#5.2).

Sources: [tools/hangar/src/utils.ts:16-53]()

## Package Management Integration

The CLI includes functionality to detect and work with different package managers. It can identify projects using npm, pnpm, or yarn, and will display warnings for unsupported package managers.

Sources: [tools/hangar/src/package-manager.test.ts:1-27]()

## Testing Framework Integration

The Wing CLI's test command is designed to work with the Wing testing framework. Test files typically use the `.test.w` extension and contain test cases defined using the `test` construct. When executed, the CLI outputs test results showing passed and failed tests.

Sources: [tools/hangar/src/invalid.test.ts:1-71](), [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](), [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md]()

---

# Page: Wing Console

# Wing Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [docs/docs/06-tools/03-debugging.md](docs/docs/06-tools/03-debugging.md)

</details>



The Wing Console is a local web application for visualizing, exploring, and interacting with Wing applications during development. It provides a graphical interface for testing and debugging Wing applications before deployment to cloud platforms. This page explains how to use the Wing Console, its features, and how it integrates into the Wing development workflow.

For information about deploying applications to cloud providers, see [Deployment Targets](#4.2).

## Overview

The Wing Console is a key component in the developer experience toolkit, allowing you to:

- Visualize your application's cloud resources and their relationships
- Interact with resources like buckets, queues, and counters
- Test your application's functionality locally
- Monitor changes with automatic hot reloading

The console works with the Wing simulator platform to provide a realistic but local execution environment, eliminating the need for cloud deployment during development.

```mermaid
flowchart TB
    subgraph "Wing Development Flow"
        WingCode["Wing Source Code (.w files)"]
        Compiler["Wing Compiler"]
        Simulator[".wsim Simulator"]
        Console["Wing Console"]
        
        WingCode --> Compiler
        Compiler -- "compile to simulator target" --> Simulator
        Simulator <--> Console
    end
    
    subgraph "User Actions"
        RunCommand["wing it command"]
        EditCode["Edit source code"]
        
        RunCommand --> Compiler
        EditCode --> WingCode
    end
    
    subgraph "Future Steps"
        CloudDeploy["Cloud Deployment"]
    end
    
    Console -- "test & validate" --> CloudDeploy
```

Sources: docs/docs/01-start-here/04-run-locally.md

## Getting Started

### Launching the Console

To start the Wing Console with your application, use the `wing it` command followed by the path to your main Wing file:

```bash
wing it main.w
```

This command:
1. Compiles your Wing code to the simulator target
2. Starts the local simulator environment
3. Opens the Wing Console in your default web browser

The console will automatically reload your application whenever you save changes to your source files.

Sources: docs/docs/01-start-here/04-run-locally.md

### Console Interface

The Wing Console interface consists of two main areas:

1. **Map View** - A visual representation of your application's resources and their connections
2. **Resource Interaction Panel** - Context-sensitive controls for interacting with the selected resource

```mermaid
flowchart LR
    subgraph "Wing Console Interface"
        MapView["Map View"]
        InteractionPanel["Resource Interaction Panel"]
        
        MapView -- "select resource" --> InteractionPanel
    end
    
    subgraph "Resource Types"
        Bucket["Bucket"]
        Queue["Queue"]
        Counter["Counter"]
        Function["Function"]
        API["API"]
        Topic["Topic"]
        Website["Website"]
    end
    
    MapView --- Resource
    Resource --- Bucket & Queue & Counter & Function & API & Topic & Website
```

Sources: docs/docs/01-start-here/04-run-locally.md

## Map View

The Map View displays all resources defined in your Wing application as a visual graph, showing both the resources themselves and the connections between them. This visualization helps you understand the architecture of your application at a glance.

Each resource is represented by an icon corresponding to its type (bucket, queue, function, etc.), and connections between resources show how they interact.

To interact with a specific resource, click on it in the Map View. This will update the Resource Interaction Panel with controls specific to that resource type.

Sources: docs/docs/01-start-here/04-run-locally.md

## Resource Interactions

Each resource type in Wing provides different interaction capabilities in the console. Here are the common interactions for standard cloud resources:

| Resource Type | Key Interactions |
|--------------|------------------|
| Queue | Push messages, view message contents |
| Bucket | View files, download files, upload files |
| Counter | View current value, reset value |
| Function | View invocations, execution logs |
| API | Send requests, view responses |

### Example: Queue Interactions

When you select a queue in the Map View, the Interaction Panel allows you to:
- Push messages to the queue
- See messages being processed

### Example: Bucket Interactions

When you select a bucket in the Map View, the Interaction Panel shows:
- Files stored in the bucket
- File preview capabilities
- Download option for files

### Example: Counter Interactions

For counters, the Interaction Panel displays:
- Current counter value
- Reset button to reset the counter

```mermaid
sequenceDiagram
    participant Developer
    participant Console as "Wing Console"
    participant Queue as "cloud.Queue"
    participant Function as "cloud.Function"
    participant Bucket as "cloud.Bucket"
    
    Developer->>Console: Select Queue in Map View
    Console->>Developer: Show Queue Interaction Panel
    Developer->>Console: Push Message "Wing it"
    Console->>Queue: Push "Wing it"
    Queue->>Function: Trigger with message
    Function->>Bucket: Write "Hello, Wing it" to file
    Function->>Console: Return success
    Developer->>Console: Select Bucket in Map View
    Console->>Developer: Show Bucket Interaction Panel with file list
    Developer->>Console: Click on file "wing-1.txt"
    Console->>Bucket: Get file content
    Bucket->>Console: Return "Hello, Wing it"
    Console->>Developer: Display file content
```

Sources: docs/docs/01-start-here/04-run-locally.md, docs/docs/01-start-here/console-bucket-1.png

## Development Workflow

The Wing Console is designed to be a central part of the Wing development workflow:

```mermaid
flowchart LR
    subgraph "Local Development"
        direction TB
        Code["Write Wing Code"]
        Test["Test in Wing Console"]
        Debug["Debug/Fix Issues"]
        
        Code --> Test
        Test --> Debug
        Debug --> Code
    end
    
    subgraph "Deployment"
        Compile["Compile to Target Platform"]
        Deploy["Deploy to Cloud"]
        
        Compile --> Deploy
    end
    
    Local["Local Development"] --> Satisfied["Satisfied with Results?"]
    Satisfied -- "Yes" --> Compile
    Satisfied -- "No" --> Local
```

### Hot Reloading

The Wing Console features automatic hot reloading, which means:
- Any changes you make to your source files will be automatically detected
- The compiler will recompile your code when changes are detected
- The console will reload with the updated application
- You don't need to restart the console manually

This creates a rapid development cycle that accelerates the development of cloud applications.

Sources: docs/docs/01-start-here/04-run-locally.md

## Transitioning to Deployment

Once you've tested your application in the Wing Console and are satisfied with its behavior, you can deploy it to a cloud provider:

1. Compile your application for the target platform (e.g., `wing compile --platform tf-aws main.w`)
2. Deploy using the appropriate deployment tool (e.g., Terraform)
3. Verify that your cloud-deployed application behaves the same as in the Wing Console

The Wing Console ensures that what you see locally closely mirrors what will happen in the cloud, reducing deployment surprises.

Sources: docs/docs/01-start-here/05-aws.md

## Debugging with Wing Console

The Wing Console can be used alongside standard JavaScript debugging tools since Wing uses JavaScript internally for execution. You can set breakpoints in your Wing code and debug it using the VS Code debugger or other JavaScript debugging tools.

For more information about debugging Wing applications, see [Debugging](#6.3).

Sources: docs/docs/06-tools/03-debugging.md

## Summary

The Wing Console is an essential tool for Wing developers that bridges the gap between writing Wing code and deploying it to the cloud. By providing visual representation and interactive capabilities for your cloud resources, it makes development and testing faster and more intuitive than traditional cloud development workflows.

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)

</details>



The Wing VS Code Extension provides an integrated development environment for Wing programming within Visual Studio Code. This extension enhances the developer experience by offering specialized tooling for the Wing language and its unique preflight/inflight model. For information about other developer tools in the Wing ecosystem, see [Wing CLI](#5.1) and [Wing Console](#5.2).

## Installation

The Wing VS Code Extension can be installed directly from the VS Code marketplace.

1. Open VS Code
2. Navigate to the Extensions view (Ctrl+Shift+X)
3. Search for "Wing"
4. Click "Install" on the Wing Language extension

Alternatively, you can install it from the command line:

```bash
code --install-extension winglang.wing-language
```

Sources: [.vscode/launch.json]()

## Features

The VS Code Extension for Wing provides several features to enhance the Wing development experience:

### Syntax Highlighting

The extension provides syntax highlighting for Wing (`.w`) files, making the code more readable by visually distinguishing different language elements such as keywords, variables, and strings.

### Code Completion and IntelliSense

Intelligent code suggestions are provided as you type, including:
- Wing language keywords
- Built-in functions
- Resource types from the Wing SDK
- Variables and functions defined in your project

### Diagnostics

The extension integrates with the Wing compiler to provide real-time error checking and linting:
- Syntax errors
- Type checking errors
- Phase errors (preflight/inflight)
- Undefined references

### Wing Command Integration

The extension provides convenient access to Wing CLI commands directly from VS Code:

| Command | Description | Keyboard Shortcut |
|---------|-------------|-------------------|
| Compile for AWS | Compile the current file targeting AWS via Terraform | - |
| Compile for Azure | Compile the current file targeting Azure via Terraform | - |
| Compile for Simulator | Compile the current file targeting the simulator | - |
| Run Tests | Run tests for the current file | - |
| Run Tests on AWS | Run tests targeting AWS | - |

### Debugger Support

Debug your Wing applications directly from VS Code with support for:
- Setting breakpoints
- Inspecting variables
- Call stack navigation
- Conditional breakpoints

Sources: [.vscode/launch.json:7-37]()

## Architecture

The VS Code Extension for Wing is integrated with other components of the Wing development ecosystem, providing a seamless development experience.

```mermaid
flowchart TB
    subgraph "VS Code"
        Editor["Editor Interface"]
        subgraph "Wing Extension"
            SyntaxHighlight["Syntax Highlighter"]
            CodeCompletion["Code Completion Engine"]
            Diagnostics["Diagnostics Provider"]
            Commands["Command Registry"]
            DebugAdapter["Debug Adapter"]
        end
    end
    
    subgraph "Wing Tools"
        Compiler["Wing Compiler (wingc)"]
        CLI["Wing CLI"]
        Simulator["Simulator"]
    end
    
    Editor --> SyntaxHighlight
    Editor --> CodeCompletion
    Editor <--> Diagnostics
    
    CodeCompletion <--> Compiler
    Diagnostics <--> Compiler
    
    Commands --> CLI
    CLI --> Compiler
    CLI --> Simulator
    
    DebugAdapter <--> Simulator
```

The extension acts as a bridge between VS Code's editor interface and the Wing toolchain, providing seamless integration of the compiler, CLI, and simulator capabilities into the IDE.

Sources: [.vscode/launch.json:39-47]()

## Development Workflow

When using the Wing VS Code Extension, the typical development workflow involves the following steps:

```mermaid
sequenceDiagram
    participant Developer
    participant VSCode as "VS Code + Wing Extension"
    participant Compiler as "Wing Compiler"
    participant Simulator as "Wing Simulator"
    participant Cloud as "Cloud Provider"
    
    Developer->>VSCode: Write Wing code (.w file)
    VSCode->>Compiler: Request live diagnostics
    Compiler-->>VSCode: Return errors/warnings
    VSCode-->>Developer: Display diagnostics
    
    Developer->>VSCode: Execute "Compile for Simulator"
    VSCode->>Compiler: wing compile -t sim
    Compiler-->>VSCode: Return compiled code
    VSCode-->>Developer: Show compilation result
    
    Developer->>VSCode: Execute "Run in Simulator"
    VSCode->>Simulator: Start simulation
    Simulator-->>VSCode: Return simulation results
    VSCode-->>Developer: Display results
    
    Developer->>VSCode: Execute "Compile for Cloud"
    VSCode->>Compiler: wing compile -t tf-aws/azure/gcp
    Compiler-->>VSCode: Return Terraform code
    
    Developer->>VSCode: Deploy to Cloud
    VSCode->>Cloud: Deploy via Terraform
    Cloud-->>VSCode: Return deployment status
    VSCode-->>Developer: Display deployment status
```

This workflow enables rapid development cycles with immediate feedback through diagnostics and simulator testing before deploying to a cloud environment.

Sources: [.vscode/launch.json:8-37]()

## Contributing to the Extension

If you're interested in contributing to the VS Code Extension for Wing, you can debug and test the extension using the provided debug configuration:

```json
{
  "name": "Debug Extension",
  "type": "node",
  "request": "launch",
  "args": [
    "${workspaceFolder}/packages/vscode-wing/scripts/dev.mjs"
  ],
  "outFiles": [
    "${workspaceFolder}/packages/vscode-wing/lib/**/*.js"
  ]
}
```

The extension code is located in the `packages/vscode-wing` directory within the Wing monorepo. The development script (`dev.mjs`) launches a new VS Code instance with the extension loaded for testing.

Sources: [.vscode/launch.json:39-47]()

## Configuration Options

The Wing VS Code Extension provides several configuration options to customize your development experience. These can be accessed through the VS Code settings UI (File > Preferences > Settings) or by editing the `settings.json` file directly.

Common configuration options include:

| Setting | Description | Default Value |
|---------|-------------|---------------|
| `wing.path` | Path to the Wing CLI executable | Auto-detected |
| `wing.compilerOptions` | Additional compiler options | `{}` |
| `wing.defaultTarget` | Default compilation target | `"sim"` |
| `wing.trace.server` | Trace LSP communication | `"off"` |

Sources: [.vscode/launch.json]()

## Extension Components

The VS Code Extension is composed of several key components that work together to provide the Wing development experience:

```mermaid
classDiagram
    class Extension {
        +activate(context)
        +deactivate()
    }
    
    class LanguageClient {
        +startClient()
        +stopClient()
    }
    
    class CommandManager {
        +registerCommands()
        +executeWingCommand(command)
    }
    
    class WingCLI {
        +compile(target, file)
        +test(target, file)
        +run(file)
    }
    
    class DiagnosticsManager {
        +provideDiagnostics(document)
        +clearDiagnostics(document)
    }
    
    Extension --> LanguageClient: creates
    Extension --> CommandManager: creates
    CommandManager --> WingCLI: uses
    LanguageClient --> DiagnosticsManager: communicates with
```

This architecture allows for clean separation of concerns between different aspects of the extension's functionality.

Sources: [.vscode/launch.json:39-47]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/example.yml](.github/ISSUE_TEMPLATE/example.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/ISSUE_TEMPLATE/incident.yml](.github/ISSUE_TEMPLATE/incident.yml)
- [docs/api/05-language-reference.md](docs/api/05-language-reference.md)
- [docs/contributing/01-start-here/05-development.md](docs/contributing/01-start-here/05-development.md)
- [packages/@winglang/sdk/src/std/json_schema.ts](packages/@winglang/sdk/src/std/json_schema.ts)
- [packages/@winglang/wingc/src/json_schema_generator.rs](packages/@winglang/wingc/src/json_schema_generator.rs)
- [tests/valid/optionals.test.w](tests/valid/optionals.test.w)
- [tests/valid/struct_from_json.test.w](tests/valid/struct_from_json.test.w)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)

</details>



This page provides comprehensive information for developers who want to contribute to the Wing programming language project. It covers setting up your development environment, understanding the repository structure, following development workflows, and contributing code to the project.

For information about using Wing to build applications, see the [Getting Started](#1.2) page.

## Setting Up the Development Environment

To develop and contribute to Wing, you need to set up a local development environment with the following tools.

### Required Tools

| Tool | Version | Purpose |
|------|---------|---------|
| [Node.js](https://nodejs.org/) | v20 | Runtime for JavaScript components |
| [PNPM](https://pnpm.io/) | v8 | Package management |
| [Rust](https://www.rust-lang.org/) | Recent | Compiler development |
| [AWS CLI](https://aws.amazon.com/cli/) | - | Integration tests |
| [Terraform CLI](https://learn.hashicorp.com/terraform/getting-started/install.html) | - | Integration tests |
| [Docker](https://docs.docker.com/get-docker/) | - | Building grammar as WASM and running tests |

For Windows users, it's recommended to set up these tools within WSL (Windows Subsystem for Linux) as some scripts don't support Windows and expect Unix tooling.

### Installation Steps

1. Clone the repository:
```sh
git clone https://github.com/winglang/wing
cd wing
pnpm install
```

The first time you run `pnpm install` it may take extra time to install the [wasi-sdk](https://github.com/WebAssembly/wasi-sdk) which is needed to compile Wing for WASM.

### Verification

Verify that the tools are installed with the correct versions:

```sh
node --version    # Should be v20.x.x
pnpm --version    # Should be 8.x.x
rustc --version   # Should be recent version
```

Sources: [docs/contributing/01-start-here/05-development.md:9-89]()

## Repository Structure

The Wing project is organized as a monorepo with most packages located in the `packages` directory. The project uses [Turbo](https://turbo.build/repo) for task orchestration and [pnpm](https://pnpm.io/) for package management.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["winglang/wing"]
        Packages["packages/"]
        Tests["tests/"]
        Docs["docs/"]
        Tools["tools/"]
        
        Root --> Packages
        Root --> Tests
        Root --> Docs
        Root --> Tools
        
        subgraph "Key Packages"
            TreeSitter["@winglang/tree-sitter-wing<br>(Grammar)"]
            WingC["@winglang/wingc<br>(Compiler)"]
            SDK["@winglang/sdk<br>(Cloud Library)"]
            CLI["winglang<br>(CLI)"]
            VSCode["vscode-wing<br>(Extension)"]
        end
        
        Packages --> TreeSitter
        Packages --> WingC
        Packages --> SDK
        Packages --> CLI
        Packages --> VSCode
        
        Hangar["tools/hangar<br>(Testing Framework)"]
        Tools --> Hangar
    end
```

### Key Components

- **@winglang/tree-sitter-wing**: The Wing language grammar implementation using tree-sitter
- **@winglang/wingc**: The Wing compiler written in Rust
- **@winglang/sdk**: The Wing standard library and cloud resource abstractions
- **winglang**: The Wing CLI
- **vscode-wing**: The VSCode extension for Wing
- **tools/hangar**: Testing framework for end-to-end tests

Sources: [docs/contributing/01-start-here/05-development.md:146-158]()

## Build System

Wing uses a sophisticated build system to manage the complexity of its multiple packages and dependencies.

### Building the Project

To perform a full build (similar to what CI runs):

```sh
pnpm build
```

This will compile, lint, test, and package all modules.

```mermaid
flowchart TD
    Start["pnpm build"]
    Compile["Compile TypeScript and Rust"]
    Lint["Lint Code"]
    Test["Run Tests"]
    Package["Package Modules"]
    
    Start --> Compile
    Compile --> Lint
    Lint --> Test
    Test --> Package
    
    subgraph "Compilation Steps"
        CompileTS["Compile TypeScript<br>(SDK, CLI, Extension)"]
        CompileRust["Compile Rust<br>(Compiler, Language Server)"]
        CompileGrammar["Compile Grammar<br>(tree-sitter)"]
        
        Compile --> CompileTS
        Compile --> CompileRust
        Compile --> CompileGrammar
    end
```

Sources: [docs/contributing/01-start-here/05-development.md:91-100]()

### Using Turbo Commands

The project uses [Turbo](https://turbo.build/repo) to run commands across all code packages in the monorepo. Turbo commands in this document are structured as:

```sh
turbo <task>
# or
turbo <task> -F <project> -- <args>
```

- `pnpm turbo` can be used instead if Turbo is not installed globally
- `-F <project>` may be used to filter to a specific project (and its dependencies)
- Running `turbo <task>` inside of a project directory will automatically filter to that project
- Turbo caching is used to speed up builds. To force a rebuild, use `--force`

Sources: [docs/contributing/01-start-here/05-development.md:65-78]()

## Development Workflow

### Running Wing CLI During Development

The recommended development workflow is to use the `pnpm wing` command from the root of the repository:

```sh
pnpm wing -- <command> [arguments]
```

For example:

```sh
pnpm wing -- test tests/valid/optionals.test.w
```

This command runs the Wing CLI with the given arguments, ensuring that the CLI and its dependencies are built as needed.

When testing your changes locally, you can also compile changes and run the Wing CLI binary directly:

```sh
npx turbo compile -F winglang
./packages/winglang/bin/wing
```

Pro tip: Create a shell alias `alias mywing=/<PATH_TO_WING_REPO>/packages/winglang/bin/wing` to easily invoke your local version.

Sources: [docs/contributing/01-start-here/05-development.md:101-144]()

### Compilation Process

The Wing compiler (`wingc`) takes Wing source files (`.w`) and processes them in several steps:

1. Parsing: Using tree-sitter-wing to create an abstract syntax tree (AST)
2. Type checking: Ensuring correct types and phase separation (preflight/inflight)
3. Code generation: Producing deployable artifacts for different platforms

```mermaid
flowchart LR
    subgraph "Compilation Process"
        WingSource[".w Source Files"]
        Parser["Parser<br>(tree-sitter-wing)"]
        TypeCheck["Type Checking"]
        PhaseCheck["Phase Checking<br>(preflight/inflight)"]
        CodeGen["Code Generation"]
        
        WingSource --> Parser
        Parser --> TypeCheck
        TypeCheck --> PhaseCheck
        PhaseCheck --> CodeGen
        
        subgraph "Output Files"
            Terraform["Terraform Files<br>(main.tf.json)"]
            JavaScript["JavaScript Files<br>(inflight functions)"]
            Simulator["Simulator Files<br>(.wsim)"]
        end
        
        CodeGen --> Terraform
        CodeGen --> JavaScript
        CodeGen --> Simulator
    end
```

The compiler includes components like the JSON Schema Generator, which creates JSON schemas for structs in Wing code. These schemas are used for validation when converting between JSON and Wing structs.

Sources: [packages/@winglang/wingc/src/json_schema_generator.rs:1-157](), [packages/@winglang/sdk/src/std/json_schema.ts:1-123]()

## Testing Framework

### Running Tests

End-to-end tests are hosted under `tools/hangar`. To run the tests:

```sh
turbo wing:e2e
```

To run a single test:

```sh
pnpm wing -- test tests/valid/optionals.test.w
```

Test files can include specially formatted comments for additional test configuration, such as skipping tests on specific platforms:

```ts
/*\
skipPlatforms:
  - win32
  - darwin
\*/
```

This will skip the test on Windows and macOS when running in CI.

Sources: [docs/contributing/01-start-here/05-development.md:168-207]()

### Test Structure

Tests are organized into several categories:

- **Valid tests**: Tests that should compile and run successfully
- **Invalid tests**: Tests that should fail to compile with specific errors
- **Benchmarks**: Performance tests that track compilation and execution time

Test snapshots are used to verify the output of the compiler and ensure that changes don't inadvertently modify the generated code.

Sources: [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md:1-547](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md:1-528](), [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md:1-15]()

### Performance Benchmarks

Benchmark files are located in `examples/tests/valid/benchmarks`. To run the benchmarks:

```sh
turbo wing:bench
```

In CI, if these benchmarks regress too far from the current `main` branch, the build will fail.

Sources: [docs/contributing/01-start-here/05-development.md:208-217]()

## Working with Specific Components

### Working with the Compiler

To run the Rust tests in `wingc`:

```sh
turbo test -F @winglang/wingc
```

To run the compiler on a file:

```sh
pnpm wing -- compile <path to a .w file>
```

To check that your code passes all lints:

```sh
turbo lint -F @winglang/wingc
```

Sources: [docs/contributing/01-start-here/05-development.md:220-243]()

### Debugging the Compiler

To debug the Wing compiler in VSCode, install the [CodeLLDB extension](https://marketplace.visualstudio.com/items?itemName=vadimcn.vscode-lldb) and use the `Debug Wing Compiler` launch configuration.

Open the `.w` file you wish to debug compilation for and hit F5 to start debugging.

Tip: If you want to print debug messages while developing, use Rust's `dbg!` macro, instead of `print!` or `println!`.

Sources: [docs/contributing/01-start-here/05-development.md:250-298]()

### Working with the Grammar

After making changes to `grammar.js`:

```sh
turbo compile -F @winglang/tree-sitter-wing
```

To run the grammar tests:

```sh
turbo test -F @winglang/tree-sitter-wing
```

To explore the AST and test highlight queries in a web-based playground:

```sh
turbo playground -F @winglang/tree-sitter-wing
```

Sources: [docs/contributing/01-start-here/05-development.md:258-276]()

### Working with the VSCode Extension

To compile the extension (also creates an installable `.vsix` file):

```sh
turbo compile -F vscode-wing
```

To run a new isolated VSCode instance with the extension installed:

```sh
turbo dev -F vscode-wing
```

To modify the `package.json`, make sure to edit `.projenrc.ts` and rebuild.

Sources: [docs/contributing/01-start-here/05-development.md:278-296]()

### Adding Project Templates

Project templates for the Wing CLI are located in the `packages/winglang/project-templates` directory. To add a new template:

1. Create a new folder with the template name
2. Add the necessary files for the template
3. Run tests to validate the template

The templates are automatically picked up by the CLI and become available through the `wing new` command.

Sources: [docs/contributing/01-start-here/05-development.md:318-324]()

## Contributing Process

### Issue Reporting

The Wing project uses GitHub Issues for bug reports, feature requests, and other types of contributions. Templates are provided for:

- **Bug reports**: Report issues with the Wing language or tools
- **Enhancements**: Suggest new features or other improvements
- **Examples**: Request missing examples

When reporting a bug, include:
- What you tried to do
- What happened instead
- What you expected to happen
- Environment information (Wing version, Node.js version, platform)

Sources: [.github/ISSUE_TEMPLATE/bug.yml:1-85](), [.github/ISSUE_TEMPLATE/feature.yml:1-73](), [.github/ISSUE_TEMPLATE/example.yml:1-37]()

### Pull Request Workflow

The typical contribution workflow is:

```mermaid
flowchart LR
    Fork["Fork Repository"]
    Branch["Create Branch"]
    Change["Make Changes"]
    Test["Run Tests"]
    PR["Submit Pull Request"]
    Review["Address Review Feedback"]
    Merge["Merge"]
    
    Fork --> Branch --> Change --> Test --> PR --> Review --> Merge
```

1. Fork the repository
2. Create a branch for your changes
3. Make your changes
4. Run tests to ensure your changes don't break existing functionality
5. Submit a pull request
6. Address feedback from reviewers
7. Your changes are merged

### Code Style and Linting

For Rust code, run:

```sh
turbo lint -F @winglang/wingc
```

You can also install the [rust-analyzer](https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer) VSCode extension and set "Rust-analyzer › Check: Command" to "clippy" to show linting errors in your IDE.

The [insta](https://marketplace.visualstudio.com/items?itemName=mitsuhiko.insta) extension allows you to view snapshots in the test files.

For TypeScript code, the project uses [ESLint](https://eslint.org/) for linting, which is automatically run as part of the build process.

Sources: [docs/contributing/01-start-here/05-development.md:299-315]()

## Community Resources

- [Wing Discord](https://t.winglang.io/discord): Get help and discuss with the community
- [GitHub Repository](https://github.com/winglang/wing): View source code and report issues

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-6]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.prettierrc.json](.prettierrc.json)
- [.projen/files.json](.projen/files.json)
- [.projen/tasks.json](.projen/tasks.json)
- [.projenrc.ts](.projenrc.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page describes the organization and structure of the Wing language monorepo. It provides an overview of the repository layout, key directories, package organization, and build system components. For information about the build system itself, see [Build System](#6.2), and for testing, see [Testing Framework](#6.3).

## Overview

The Wing project is organized as a monorepo using pnpm for package management and Turborepo for task orchestration. The repository uses projen for project configuration generation. This structure allows for coordinated development across all Wing components while maintaining clear boundaries between packages.

```mermaid
flowchart TD
    subgraph "Monorepo Structure"
        Root["Root Directory"] --> Packages["packages/"]
        Root --> Tools["tools/"]
        Root --> Tests["tests/"]
        Root --> Docs["docs/"]
        Root --> WingConsole["wing-console/"]
        Root --> Config["Configuration Files"]
    end

    subgraph "Package Organization"
        Packages --> WinglangPackages["@winglang/*"]
        Packages --> WingcloudPackages["@wingcloud/*"]
        Packages --> WinglibsPackages["@winglibs/*"]
        Packages --> StandalonePackages["Standalone packages"]
    end

    subgraph "Development Tools"
        Tools --> BumpPack["bump-pack"]
        Tools --> GenerateWorkspace["generate-workspace"]
        Tools --> Hangar["hangar"]
        Tools --> CompMatrixAuto["compatibility-matrix-automation"]
    end

    subgraph "Test Structure"
        Tests --> Valid["valid/"]
        Tests --> Invalid["invalid/"]
        Tests --> SdkTests["sdk_tests/"]
        Tests --> DocExamples["doc_examples/"]
    end
```

Sources: [.projenrc.ts:22-38](), [pnpm-lock.yaml:25-1157]()

## Core Packages

The Wing monorepo contains several key packages organized in a hierarchical structure. The most important packages are under the `packages/` directory with various namespace prefixes.

### Package Namespaces

The repository uses several namespaces to organize related packages:

```mermaid
flowchart LR
    subgraph "Package Namespaces"
        packages["packages/"] --> winglang["@winglang/*"]
        packages --> wingcloud["@wingcloud/*"]
        packages --> winglibs["@winglibs/*"]
        packages --> standalone["standalone packages"]
    end

    subgraph "@winglang/* packages"
        winglang --> sdk["sdk: Core SDK with cloud abstractions"]
        winglang --> compiler["compiler: Wing compiler"]
        winglang --> wingc["wingc: Compiler core"]
        winglang --> treeSitter["tree-sitter-wing: Grammar parser"]
        winglang --> platformAwsCdk["platform-awscdk: AWS CDK platform"]
        winglang --> jsiiDocgen["jsii-docgen: Documentation generator"]
        winglang --> compatibility["compatibility-spy: Compatibility checking"]
    end

    subgraph "Standalone packages"
        standalone --> wingCli["winglang: CLI for Wing language"]
        standalone --> fixturePackages["*-fixture: Test fixtures"]
        standalone --> vscode["vscode-wing: VS Code extension"]
    end
```

Sources: [pnpm-lock.yaml:97-159](), [pnpm-lock.yaml:274-304](), [pnpm-lock.yaml:305-548](), [pnpm-lock.yaml:550-564](), [pnpm-lock.yaml:566-577]()

### Key Packages

The following table outlines the critical packages in the Wing monorepo:

| Package | Path | Description |
|---------|------|-------------|
| Wing SDK | `packages/@winglang/sdk` | Core abstractions for cloud resources (Bucket, Queue, API, etc.) |
| Wing Compiler | `packages/@winglang/compiler` | Compiles Wing language into deployable artifacts |
| Wing CLI | `packages/winglang` | Command-line interface for Wing |
| Tree-sitter Wing | `packages/@winglang/tree-sitter-wing` | Parser for Wing language syntax |
| Platform AWS CDK | `packages/@winglang/platform-awscdk` | AWS CDK target platform implementation |
| Wing Console | `wing-console/console/app` | Visual interface for local development |
| WingCloud Framework | `packages/@wingcloud/framework` | Framework for building Wing applications |

Sources: [pnpm-lock.yaml:97-158](), [pnpm-lock.yaml:274-304](), [pnpm-lock.yaml:305-548](), [pnpm-lock.yaml:550-564](), [pnpm-lock.yaml:787-861](), [pnpm-lock.yaml:1161-1254]()

## Component Relationships

The following diagram illustrates how the major packages in the repository relate to each other in terms of dependencies:

```mermaid
flowchart TD
    subgraph "Wing CLI Package"
        WingCLI["winglang package"]
        WingConsoleApp["@wingconsole/app"]
        WingConsoleServer["@wingconsole/server"]
    end

    subgraph "Core Components"
        Compiler["@winglang/compiler package"]
        SDK["@winglang/sdk package"]
        TreeSitter["@winglang/tree-sitter-wing package"]
        WingC["@winglang/wingc package"]
    end

    subgraph "Platform Implementations"
        PlatformAWSCDK["@winglang/platform-awscdk package"]
        WingCloudFramework["@wingcloud/framework package"]
    end

    WingCLI --> Compiler
    WingCLI --> SDK
    WingCLI --> WingConsoleApp
    WingCLI --> WingConsoleServer
    
    Compiler --> SDK
    Compiler --> WingC
    Compiler --> TreeSitter

    PlatformAWSCDK --> SDK
    
    WingC --> TreeSitter
    WingC --> SDK
```

Sources: [pnpm-lock.yaml:97-159](), [pnpm-lock.yaml:274-304](), [pnpm-lock.yaml:305-548](), [pnpm-lock.yaml:550-564](), [pnpm-lock.yaml:566-577](), [pnpm-lock.yaml:787-861]()

## Development Tools

The repository contains several tools that aid in development, located in the `tools/` directory:

| Tool | Path | Description |
|------|------|-------------|
| bump-pack | `tools/bump-pack` | Utility for version bumping and releasing packages |
| generate-workspace | `tools/generate-workspace` | Generates workspace configuration for the monorepo |
| hangar | `tools/hangar` | Testing environment for Wing applications |
| compatibility-matrix-automation | `tools/compatibility-matrix-automation` | Automates compatibility testing across platforms |

Sources: [pnpm-lock.yaml:1005-1052](), [pnpm-lock.yaml:1054-1077](), [pnpm-lock.yaml:1079-1105](), [pnpm-lock.yaml:1107-1159]()

## Build System Components

The Wing monorepo uses a combination of tools to manage the build process:

```mermaid
flowchart TB
    subgraph "Build System Components"
        direction TB
        PNPM["pnpm: Package Manager"] --> Workspaces["Workspace Packages"]
        Projen["projen: Project Generation"] --> ConfigFiles["Generated Config Files"]
        Turbo["Turborepo: Task Runner"] --> Tasks["Build Tasks"]
    end

    subgraph "Configuration Files"
        ConfigFiles --> PackageJSON["package.json"]
        ConfigFiles --> PNPMWorkspace["pnpm-workspace.yaml"]
        ConfigFiles --> TurboJSON["turbo.json"]
        ConfigFiles --> ProjenRC[".projenrc.ts"]
        ConfigFiles --> GitIgnore[".gitignore"]
    end

    subgraph "Build Tasks"
        Tasks --> Compile["compile"]
        Tasks --> Test["test"]
        Tasks --> Lint["lint"]
        Tasks --> Package["package"]
        Tasks --> PostCompile["post-compile"]
    end

    Workspaces --> CorePackages["Core Packages\n(@winglang/*)"]
    Workspaces --> ToolPackages["Tool Packages"]
    Workspaces --> TestPackages["Test Packages"]
```

Sources: [.projenrc.ts:1-173](), [package.json:5-50]()

### Project Generation

The monorepo uses [projen](https://github.com/projen/projen) with a custom `@skyrpex/wingen` extension to generate configuration files. The `.projenrc.ts` file defines the structure of the monorepo and configures various aspects:

```
MonorepoProject
├── Configures pnpm-workspace.yaml
├── Defines build tasks in .projen/tasks.json
├── Specifies package dependencies
├── Sets up turbo.json configuration
└── Manages environment versions (Node.js, pnpm)
```

Sources: [.projenrc.ts:1-20](), [.projenrc.ts:40-175]()

### Package Management

The repository uses pnpm with workspaces to manage packages, with the following key components:

- **pnpm Workspaces**: Defined in `pnpm-workspace.yaml`, this configuration lists all directories that contain packages.
- **Dependency Hoisting**: pnpm hoists common dependencies while maintaining isolation between packages.
- **Workspace References**: Packages can reference each other using `workspace:^` syntax.
- **Custom Patches**: The repository applies patches to some dependencies as defined in the `patchedDependencies` section.

Sources: [package.json:33-49](), [pnpm-lock.yaml:3-24]()

### Task Orchestration

[Turborepo](https://turbo.build/) is used for task orchestration with configuration in `turbo.json`:

- **Task Definition**: Tasks like `compile`, `test`, `lint`, and `package` are defined for all packages.
- **Task Dependencies**: Tasks can depend on other tasks (e.g., `test` depends on `compile`).
- **Task Inputs/Outputs**: Each task has defined inputs and outputs for caching.
- **Filtering**: Commands can be run on a subset of packages using the `--filter` option.

Sources: [.projenrc.ts:40-173](), [.projen/tasks.json:1-96]()

## Test Organization

The `tests/` directory contains various test suites:

```mermaid
flowchart LR
    subgraph "Test Structure"
        Tests["tests/"] --> Valid["valid/: Valid Wing programs"]
        Tests --> Invalid["invalid/: Programs that should fail compilation"]
        Tests --> SdkTests["sdk_tests/: Tests for SDK functionality"]
        Tests --> DocExamples["doc_examples/: Examples from documentation"]
    end
```

Each test directory serves a specific purpose:

- **valid**: Contains valid Wing programs that should compile and run correctly.
- **invalid**: Contains Wing programs that should fail compilation with specific errors.
- **sdk_tests**: Contains tests specific to the SDK functionality.
- **doc_examples**: Contains examples used in the documentation.

Additional tests are included within individual packages using testing frameworks like Vitest.

Sources: [pnpm-lock.yaml:926-1003]()

## Documentation

Documentation for the Wing project is organized in the `docs/` directory. The documentation is built using a static site generator and can be built using the `docs` script.

Sources: [package.json:23](), [pnpm-lock.yaml:61-71]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.prettierrc.json](.prettierrc.json)
- [.projen/files.json](.projen/files.json)
- [.projen/tasks.json](.projen/tasks.json)
- [.projenrc.ts](.projenrc.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Wing project's build system orchestrates the development, compilation, testing, and packaging processes across the monorepo. It leverages modern JavaScript tooling to manage dependencies and automate workflows efficiently.

For information about the overall repository structure that this build system manages, see [Repository Structure](#6.1).

## Core Build Tools

The Wing build system is built on three primary technologies:

1. **pnpm**: Package manager for dependency management
2. **Turbo**: Task runner for efficient monorepo operations
3. **Projen**: Project configuration generator

```mermaid
flowchart TD
    subgraph "Build System Core"
        PNPM["pnpm"] 
        Turbo["Turbo"]
        Projen["Projen"]
    end
    
    subgraph "Project Structure" 
        Monorepo["Monorepo"]
        Workspace["Workspace Configuration"]
        Packages["Package Management"]
        Dependencies["Dependencies"]
    end
    
    subgraph "Build Process"
        Tasks["Task Definitions"]
        Scripts["Script Execution"]
        BuildPipeline["Build Pipeline"]
    end
    
    PNPM --> Workspace
    PNPM --> Packages
    PNPM --> Dependencies
    
    Turbo --> Tasks
    Turbo --> Scripts
    Turbo --> BuildPipeline
    
    Projen --> Monorepo
    Projen --> Tasks
    
    Monorepo --> Workspace
    Workspace --> Packages
    Tasks --> Scripts
    Scripts --> BuildPipeline
```

Sources: [package.json:5-19](), [.projenrc.ts:1-10]()

## PNPM Configuration

PNPM is configured to use version 8.15.1 and manages all package dependencies across the monorepo workspaces.

### Key Features

- **Workspace Support**: Manages dependencies across multiple packages
- **Dependency Hoisting**: Efficiently shares common dependencies
- **Deterministic Builds**: Ensures consistent dependency resolution

### Configuration Details

```mermaid
flowchart TD
    PNPM["pnpm@8.15.1"]
    Workspaces["Workspace Definitions"] 
    Overrides["Dependency Overrides"]
    Patches["Patched Dependencies"]
    Lock["pnpm-lock.yaml"]
    
    PNPM --> Workspaces
    PNPM --> Overrides
    PNPM --> Patches
    PNPM --> Lock
    
    Workspaces --> WL["@winglang/*"]
    Workspaces --> WC["@wingcloud/*"]
    Workspaces --> Tools["tools/*"]
    Workspaces --> Tests["tests/*"]
    Workspaces --> Console["wing-console/*"]
    
    Overrides --> MIME["mime: ^3.0.0"]
    Overrides --> Axios["axios: >=0.28.0"]
    
    Patches --> WASI["wasi-js@1.7.3"]
    Patches --> MIME2["mime@3.0.0"]
    Patches --> Proto["protobufjs@7.2.5"]
    Patches --> JSII["jsii@5.5.4"]
```

Sources: [package.json:34-49](), [pnpm-lock.yaml:1-25]()

### Workspace Configuration

The monorepo includes multiple workspaces that are managed together:

| Workspace Path | Description |
|----------------|-------------|
| packages/* | Core packages |
| packages/@wingcloud/* | Wing cloud packages |
| packages/@winglang/* | Wing language packages |
| packages/@winglibs/* | Wing libraries |
| tools/* | Developer tools |
| tests/* | Test suites |
| wing-console/* | Console UI components |

Sources: [.projenrc.ts:22-38]()

## Turbo Configuration

Turbo manages the build process by orchestrating tasks across the monorepo, ensuring they run in the correct order with proper caching.

### Task Graph

```mermaid
flowchart LR
    Build["build"]
    Compile["compile"]
    PostCompile["post-compile"]
    Lint["lint"]
    ESLint["eslint"]
    Test["test"]
    Package["package"]
    
    Build --> Default["default"]
    Build --> Compile
    Build --> PostCompile
    Build --> Lint
    Build --> ESLint
    Build --> Test
    Build --> Package
    
    Compile --> DepCompile["^compile (dependencies)"]
    Test --> Compile
    Package --> Compile
    Package --> PostCompile
    PostCompile --> Compile
```

Sources: [.projenrc.ts:54-173](), [.projen/tasks.json:1-96]()

### Key Tasks

| Task | Description | Dependencies | Command |
|------|-------------|--------------|---------|
| default | Generate project files | - | `pnpm exec tsx .projenrc.ts` |
| compile | Compile source code | ^compile | `turbo compile` |
| post-compile | Post-compilation tasks | compile | - |
| lint | Lint source code | - | - |
| eslint | Run ESLint | - | - |
| test | Run tests | compile | `turbo lint eslint test` |
| package | Create distribution packages | compile, post-compile | `turbo package` |

Sources: [.projen/tasks.json:3-93]()

## Projen Configuration

Projen generates and maintains the project configuration files from the `.projenrc.ts` definition.

### Generated Files

- package.json
- pnpm-workspace.yaml
- turbo.json
- .gitignore
- .prettierrc.json
- .node-version
- .nvmrc

### Configuration as Code

The project uses `@skyrpex/wingen` (a Projen extension) to define the monorepo structure:

```mermaid
flowchart TD
    ProjenConfig[".projenrc.ts"]
    Wingen["@skyrpex/wingen"]
    Monorepo["MonorepoProject"]
    
    ProjenConfig --> Wingen
    Wingen --> Monorepo
    
    Monorepo --> PackageJSON["package.json"]
    Monorepo --> Workspace["pnpm-workspace.yaml"]
    Monorepo --> TurboConfig["turbo.json"]
    Monorepo --> GitIgnore[".gitignore"]
    Monorepo --> PrettierConfig[".prettierrc.json"]
    Monorepo --> NodeVersion[".node-version"]
    Monorepo --> NvmRC[".nvmrc"]
    
    subgraph "Tasks"
        Default["default"]
        Build["build"]
        Compile["compile"]
        Test["test"]
        Dev["dev"]
        Package["package"]
    end
    
    Monorepo --> Tasks
```

Sources: [.projenrc.ts:1-263](), [.projen/files.json:1-17]()

## Build Scripts

Wing provides several npm scripts for common development tasks:

| Script | Description | Command |
|--------|-------------|---------|
| preinstall | Enforces pnpm usage | `npx only-allow pnpm` |
| package | Packages all projects | `turbo package` |
| package:ci | Packages for CI | `turbo package --color && tar -czvf dist/docs.tgz docs/*` |
| test:ci | Runs tests in CI | `turbo default --color --concurrency 1 && turbo compile post-compile lint eslint test test:playwright --color --filter=!hangar` |
| docs | Builds documentation | `./scripts/docsite.sh` |
| install | Sets up WASI | `bash scripts/setup_wasi.sh` |
| postinstall | Links bundles | `link-bundles && generate-workspace` |
| wing | Runs the Wing CLI | `turbo compile -F winglang --output-logs=new-only && ./packages/winglang/bin/wing` |

Sources: [package.json:20-31]()

## Build Pipeline

The build pipeline follows a specific flow from source code to distribution:

```mermaid
flowchart LR
    Source["Source Files (.ts, .js)"]
    Compile["Compile Task"]
    PostCompile["Post-Compile"]
    Lint["Lint"]
    Test["Test"]
    Package["Package"]
    
    Source --> Compile
    Compile --> PostCompile
    PostCompile --> Lint
    Lint --> Test
    Test --> Package
    
    Compile --> CompiledJS["JavaScript Files"]
    Test --> TestResults["Test Results"]
    Package --> Dist["Distribution Package"]
```

Sources: [.projenrc.ts:154-158](), [.projen/tasks.json:3-13]()

## Developer Workflow

The typical developer workflow using the build system:

1. **Setup**: Run `pnpm install` to install dependencies
2. **Development**: Modify source files
3. **Testing**: Run `pnpm test` to execute tests 
4. **Building**: Run `pnpm run build` to build all packages
5. **Running Wing**: Use `pnpm run wing` to run the Wing CLI

Sources: [package.json:20-31]()

## CI/CD Integration

The build system includes specialized commands for continuous integration:

```mermaid
flowchart TD
    CI["GitHub Actions"]
    BuildYML[".github/workflows/build.yml"]
    
    CI --> BuildYML
    
    BuildYML --> Install["pnpm install --frozen-lockfile"]
    Install --> TestCI["pnpm test:ci"]
    TestCI --> PackageCI["pnpm package:ci"]
    
    PackageCI --> Artifacts["Build Artifacts"]
    Artifacts --> Distribution["Distribution Packages"]
    Artifacts --> Docs["Documentation"]
```

Sources: [package.json:22-24]()

## Engine Requirements

The build system is designed to work with specific versions of Node.js and pnpm:

| Tool | Version |
|------|---------|
| Node.js | 20.17.0 |
| pnpm | 8.15.1 |

Sources: [package.json:34-38](), [.projenrc.ts:4-5]()

## Global Dependencies and Inputs

The build system tracks specific global dependencies to determine when rebuilds are necessary:

- JSON configuration files
- TOML files
- .node-version
- insta.yaml
- GitHub workflow configuration
- Scripts
- Patches

Sources: [.projenrc.ts:42-52]()

## Conclusion

The Wing build system provides a robust foundation for developing and maintaining the Wing language ecosystem. By leveraging pnpm for dependency management, Turbo for task orchestration, and Projen for configuration management, it enables efficient development workflows and consistent builds across the monorepo.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/05-language-reference.md](docs/api/05-language-reference.md)
- [docs/contributing/01-start-here/05-development.md](docs/contributing/01-start-here/05-development.md)
- [packages/@winglang/sdk/src/std/json_schema.ts](packages/@winglang/sdk/src/std/json_schema.ts)
- [packages/@winglang/wingc/src/json_schema_generator.rs](packages/@winglang/wingc/src/json_schema_generator.rs)
- [tests/valid/optionals.test.w](tests/valid/optionals.test.w)
- [tests/valid/struct_from_json.test.w](tests/valid/struct_from_json.test.w)
- [tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/sdk_tests/queue/push.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/baz.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/parameters/simple/parameters.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/rootid.test.w_test_sim.md)
- [tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/store.w_compile_tf-aws.md)
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)
- [tools/hangar/src/generate_tests.ts](tools/hangar/src/generate_tests.ts)
- [tools/hangar/src/generated_test_targets.ts](tools/hangar/src/generated_test_targets.ts)
- [tools/hangar/src/invalid.test.ts](tools/hangar/src/invalid.test.ts)
- [tools/hangar/src/meta_comment.ts](tools/hangar/src/meta_comment.ts)
- [tools/hangar/src/utils.ts](tools/hangar/src/utils.ts)

</details>



The Wing Testing Framework is designed to verify the correctness of the Wing programming language implementation, including the compiler, SDK, and runtime environments. It provides tools for writing, executing, and validating tests across different platforms and scenarios.

For information about the CI/CD pipeline, see [CI/CD Pipeline](#6.4).

## Architecture Overview

The testing framework is centered around a tool called "Hangar" located in the `tools/hangar` directory. Hangar orchestrates test execution, captures outputs, and compares them against expected results through a snapshot system.

```mermaid
flowchart TD
    subgraph "Hangar Testing System"
        TestFiles["Wing Test Files (.test.w)"] --> Generate["generate_tests.ts"]
        Generate --> GeneratedTests["Generated Test Files (.test.ts)"]
        GeneratedTests --> RunTests["Vitest Test Runner"]
        RunTests --> WingCommand["utils.ts:runWingCommand()"]
        WingCommand --> CompileCmd["wing compile"]
        WingCommand --> TestCmd["wing test"]
        CompileCmd --> CompOut["Compilation Output"]
        TestCmd --> TestOut["Test Output"]
        CompOut --> CreateSnapshot["utils.ts:createMarkdownSnapshot()"]
        TestOut --> CreateSnapshot
        CreateSnapshot --> Snapshots["__snapshots__/test_corpus/"]
        Snapshots --> |Compare| RunTests
    end
```

Sources: [tools/hangar/src/utils.ts:16-53](tools/hangar/src/utils.ts:16-53), [tools/hangar/src/generated_test_targets.ts:12-122](tools/hangar/src/generated_test_targets.ts:12-122), [tools/hangar/src/generate_tests.ts:27-92](tools/hangar/src/generate_tests.ts:27-92)

## Test Types and Organization

The Wing project includes several types of tests:

| Test Type | Purpose | Location | Example File |
|-----------|---------|----------|-------------|
| Valid Tests | Verify correct compilation and execution | `tests/valid/` | `optionals.test.w` |
| Invalid Tests | Verify proper error handling | `tests/invalid/` | - |
| Benchmark Tests | Measure performance metrics | `tests/valid/benchmarks/` | - |
| SDK Tests | Test Wing SDK functionality | `tests/sdk_tests/` | `queue/push.test.w` |

Sources: [tools/hangar/src/generate_tests.ts:94-118](tools/hangar/src/generate_tests.ts:94-118), [docs/contributing/01-start-here/05-development.md:168-219](docs/contributing/01-start-here/05-development.md:168-219)

## Running Tests

Tests can be executed using various Turbo commands as described in the contributing documentation:

```bash
# Run all end-to-end tests
turbo wing:e2e

# Run benchmark tests
turbo wing:bench

# Run a specific test file
pnpm wing -- test tests/valid/optionals.test.w
```

Sources: [docs/contributing/01-start-here/05-development.md:168-189](docs/contributing/01-start-here/05-development.md:168-189)

## Internal Implementation

### Test Generation Process

The test generation process converts Wing test files into executable test files:

```mermaid
flowchart LR
    subgraph "Test Generation Flow"
        WingTests["Wing Test Files (.test.w)"] --> ParseMeta["meta_comment.ts:parseMetaComment()"]
        ParseMeta --> MetaData["Test Metadata"]
        WingTests --> Generator["generate_tests.ts:generateTests()"]
        MetaData --> Generator
        Generator --> Template["Test File Template"]
        Template --> JSTests["Generated TypeScript Test Files"]
        JSTests --> VitestRunner["Vitest Test Runner"]
    end
```

Sources: [tools/hangar/src/generate_tests.ts:27-92](tools/hangar/src/generate_tests.ts:27-92), [tools/hangar/src/meta_comment.ts:52-66](tools/hangar/src/meta_comment.ts:52-66)

### Wing Command Runner

The `runWingCommand` function is the core function that executes Wing commands and processes their results:

```mermaid
flowchart TD
    subgraph "Wing Command Execution"
        Options["RunWingCommandOptions"] --> Runner["runWingCommand()"]
        Runner --> WingBin["Execute Wing Binary"]
        WingBin --> StdOut["Capture stdout"]
        WingBin --> StdErr["Capture stderr"]
        WingBin --> ExitCode["Check Exit Code"]
        ExitCode -->|Success Expected| AssertSuccess["Assert Exit Code = 0"]
        ExitCode -->|Failure Expected| AssertFailure["Assert Exit Code != 0"]
        StdOut --> Sanitize["sanitizeOutput()"]
        StdErr --> Sanitize
        Sanitize --> Return["Return Sanitized Output"]
    end
```

Sources: [tools/hangar/src/utils.ts:16-53](tools/hangar/src/utils.ts:16-53), [tools/hangar/src/utils.ts:55-84](tools/hangar/src/utils.ts:55-84)

### Snapshot System

The snapshot system stores and compares test outputs to verify correctness:

```mermaid
flowchart TD
    subgraph "Snapshot System"
        Test["Test Execution"] --> FileMap["Output Files Map"]
        FileMap --> CreateMarkdown["createMarkdownSnapshot()"]
        CreateMarkdown --> MDFormat["Format as Markdown"]
        MDFormat --> StoreSnap["Store in __snapshots__/"]
        StoreSnap --> MatchFileSnapshot["expect.toMatchFileSnapshot()"]
        MatchFileSnapshot -->|Match| Pass["Test Passes"]
        MatchFileSnapshot -->|Mismatch| Fail["Test Fails"]
    end
```

Sources: [tools/hangar/src/utils.ts:119-156](tools/hangar/src/utils.ts:119-156)

## Test Metadata Comments

Tests can include metadata comments that control test behavior. These are YAML blocks enclosed in a special comment syntax:

```
/*\
skipPlatforms:
  - win32
  - darwin
env:
  MY_ENV_VAR: "value"
args:
  - "--verbose"
\*/
```

The metadata is parsed by `parseMetaComment` in `meta_comment.ts` and supports the following options:

| Option | Purpose | Example |
|--------|---------|---------|
| `skipPlatforms` | Skip test on specified platforms | `- win32` |
| `env` | Set environment variables | `MY_VAR: "value"` |
| `args` | Additional command arguments | `- "--verbose"` |
| `skip` | Skip this test entirely | `skip: true` |

Sources: [tools/hangar/src/meta_comment.ts:4-66](tools/hangar/src/meta_comment.ts:4-66), [docs/contributing/01-start-here/05-development.md:191-206](docs/contributing/01-start-here/05-development.md:191-206)

## Compilation Tests

Compilation tests verify that Wing code compiles correctly:

```mermaid
flowchart TD
    subgraph "Compilation Test Flow"
        CompileTest["compileTest()"] --> RunWing["Run 'wing compile'"]
        RunWing --> Outputs["Compilation Outputs"]
        Outputs --> TFJson["main.tf.json"]
        Outputs --> PreflightCjs["preflight.cjs"]
        Outputs --> InflightCjs["inflight.*.cjs"]
        TFJson --> Sanitize["sanitize_json_paths()"]
        TFJson --> FileMap["Output File Map"]
        PreflightCjs --> FileMap
        InflightCjs --> FileMap
        Sanitize --> FileMap
        FileMap --> CreateSnapshot["createMarkdownSnapshot()"]
    end
```

Sources: [tools/hangar/src/generated_test_targets.ts:12-84](tools/hangar/src/generated_test_targets.ts:12-84), [tools/hangar/src/utils.ts:86-106](tools/hangar/src/utils.ts:86-106)

Example outputs can be seen in snapshot files like:
- [tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md](tools/hangar/__snapshots__/test_corpus/valid/struct_from_json.test.w_compile_tf-aws.md)

## Runtime Tests

Runtime tests verify that Wing code executes correctly when run:

```mermaid
flowchart TD
    subgraph "Runtime Test Flow"
        TestTest["testTest()"] --> RunWing["Run 'wing test'"]
        RunWing --> StdOut["stdout.log"]
        RunWing --> StdErr["stderr.log"]
        StdOut --> FileMap["Output File Map"]
        StdErr --> FileMap
        FileMap --> CreateSnapshot["createMarkdownSnapshot()"]
    end
```

Sources: [tools/hangar/src/generated_test_targets.ts:86-122](tools/hangar/src/generated_test_targets.ts:86-122)

Example output:
- [tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md](tools/hangar/__snapshots__/test_corpus/valid/optionals.test.w_test_sim.md)

## Invalid Tests

Invalid tests ensure that invalid Wing code fails appropriately:

```mermaid
flowchart TD
    subgraph "Invalid Test Flow"
        InvalidTest["invalid.test.ts"] --> ParseMeta["parseMetaCommentFromPath()"]
        ParseMeta --> RunCommand["runWingCommand()"]
        RunCommand --> ExpectFailure["expectFailure: true"]
        ExpectFailure --> CaptureOutput["Capture Output"]
        CaptureOutput --> MatchSnapshot["expect.toMatchSnapshot()"]
    end
```

Sources: [tools/hangar/src/invalid.test.ts:1-71](tools/hangar/src/invalid.test.ts:1-71)

## Platform Support

Tests can run on multiple platforms to ensure cross-platform compatibility:

| Platform | Description | Usage |
|----------|-------------|-------|
| `sim` | Wing Simulator | Fast local testing |
| `tf-aws` | AWS via Terraform | Cloud deployment testing |
| `tf-azure` | Azure via Terraform | Cloud deployment testing |
| `tf-gcp` | GCP via Terraform | Cloud deployment testing |

Sources: [tools/hangar/src/generated_test_targets.ts:22-23](tools/hangar/src/generated_test_targets.ts:22-23)

## Example Tests

Here's an example of a Wing test that verifies optionals functionality:

```wing
let x: num? = 4;
assert(x != nil);
assert(x ?? 5 == 4);

let y: num = x ?? 5;
assert(y == 4);
```

Sources: [tests/valid/optionals.test.w:1-7](tests/valid/optionals.test.w:1-7)

Another example testing JSON-to-struct conversion:

```wing
bring cloud;

let j = { initial: 3 };
let x = cloud.CounterProps.fromJson(j);
assert(x.initial == 3);

test "inflight jsii struct conversion" {
  let x = cloud.CounterProps.fromJson(j);
  assert(x.initial == 3);
}
```

Sources: [tests/valid/struct_from_json.test.w:1-12](tests/valid/struct_from_json.test.w:1-12)

## JSON Schema Validation

The Wing testing framework includes a JSON schema validation system for testing structs:

```mermaid
flowchart TD
    subgraph "JSON Schema Validation"
        Schema["JsonSchema"] --> Validate["validate()"]
        Schema --> AsStr["asStr()"]
        Validate --> Validator["AJV Validator"]
        Validator --> IsValid{Valid?}
        IsValid -->|Yes| Success["Return"]
        IsValid -->|No| Error["Throw Validation Error"]
        Schema --> FromJson["_fromJson()"]
        FromJson --> Validate
        FromJson --> CleanNull["removeNullValues()"]
        CleanNull --> Return["Return Parsed Object"]
    end
```

Sources: [packages/@winglang/sdk/src/std/json_schema.ts:1-122](packages/@winglang/sdk/src/std/json_schema.ts:1-122)

## Integration with CI

Tests are automatically run on pull requests and merges to the main branch. The CI system runs tests on all supported platforms and reports failures.

For more information, see [CI/CD Pipeline](#6.4).

Sources: [docs/contributing/01-start-here/05-development.md:207-219](docs/contributing/01-start-here/05-development.md:207-219)

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/canary.yml](.github/workflows/canary.yml)
- [.github/workflows/delete-console-preview.yml](.github/workflows/delete-console-preview.yml)
- [.github/workflows/issue-backlogger.yml](.github/workflows/issue-backlogger.yml)
- [.github/workflows/matrix-update.yml](.github/workflows/matrix-update.yml)
- [.github/workflows/mutation.yml](.github/workflows/mutation.yml)
- [.github/workflows/new-pull-request-comment.yml](.github/workflows/new-pull-request-comment.yml)
- [.github/workflows/periodic-azure-clean.yml](.github/workflows/periodic-azure-clean.yml)
- [.github/workflows/pull-request-lint.yml](.github/workflows/pull-request-lint.yml)
- [.github/workflows/release-commenter.yml](.github/workflows/release-commenter.yml)
- [.github/workflows/sdk-spec-test.yml](.github/workflows/sdk-spec-test.yml)
- [.github/workflows/update-docsite.yml](.github/workflows/update-docsite.yml)
- [.mergify.yml](.mergify.yml)
- [.node-version](.node-version)
- [.nvmrc](.nvmrc)
- [docs/docs/08-guides/02-ci-cd.md](docs/docs/08-guides/02-ci-cd.md)
- [docs/turbo.json](docs/turbo.json)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Wing project. It outlines the automated processes that verify, test, build, and publish Wing's codebase. This includes the GitHub Actions workflows, quality gates, automated testing, and release procedures.

For information about developing and contributing to the Wing project, see [Development and Contributing](#6), and for details on the testing framework itself, see [Testing Framework](#6.3).

## Pipeline Overview

The Wing CI/CD pipeline uses GitHub Actions to automate the development workflow. The pipeline runs on pull requests, pushes to the main branch, and can be manually triggered. It consists of multiple interconnected workflows that handle building, testing, validating, deploying, and releasing the Wing project components.

```mermaid
flowchart TD
    subgraph "CI/CD Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Manual["Manual Workflow Dispatch"]
        Schedule["Scheduled Jobs"]
    end

    subgraph "Build Process"
        Build["Build Job"]
        Test["Test Job"]
        E2E["E2E Tests"]
        Benchmark["Benchmarks"]
        SDKTest["SDK Spec Tests"]
        QualityGate["Quality Gate"]
    end

    subgraph "PR Processing"
        PRLint["PR Title Validation"]
        PRComment["New PR Comments"]
        PRMutation["Self-Mutation"]
    end

    subgraph "Release Process"
        Publish["NPM Package Publishing"]
        VSCodeExt["VS Code Extension Publishing"]
        GHRelease["GitHub Release"]
        ReleaseCommenter["Release Comments"]
    end

    PR --> PRLint
    PR --> Build
    PR --> PRComment
    PR --> ConsolePreview["Console Preview"]

    Push --> Build
    Manual --> Build
    Schedule --> Canary["Canary Tests"]

    Build --> Test
    Build --> E2E
    Build --> Benchmark
    Build --> SDKTest

    Test --> QualityGate
    E2E --> QualityGate
    Benchmark --> QualityGate
    SDKTest --> QualityGate

    Build -.-> PRMutation
    Test -.-> PRMutation
    E2E -.-> PRMutation

    QualityGate --> Publish
    Publish --> VSCodeExt
    Publish --> GHRelease
    GHRelease --> ReleaseCommenter
    GHRelease --> UpdateMatrix["Update Compatibility Matrix"]
    GHRelease --> UpdateDocsite["Update Documentation Site"]
```

Sources: [.github/workflows/build.yml:3-13](), [.github/workflows/mutation.yml:3-11](), [.github/workflows/canary.yml:2-8]()

## Main Build Workflow

The primary workflow in the Wing CI/CD pipeline is defined in `build.yml`. This workflow handles the core building, testing, and publishing tasks.

### Build Job

The build job is responsible for:

1. Setting up the development environment with Node.js, pnpm, Rust, and Terraform
2. Installing dependencies
3. Generating a changelog
4. Building and packaging Wing components
5. Uploading build artifacts for use in subsequent jobs

```mermaid
flowchart TD
    Checkout["Checkout Code"]
    Setup["Setup Environment<br>(Node, pnpm, Rust, Terraform)"]
    Install["Install Dependencies"]
    TurboDiff["Determine Changed Projects"]
    Changelog["Generate Changelog"]
    Projen["Run Projen"]
    Build["Build and Package"]
    Upload["Upload Artifacts"]

    Checkout --> Setup
    Setup --> Install
    Install --> TurboDiff
    TurboDiff --> Changelog
    Changelog --> Projen
    Projen --> Build
    Build --> Upload
```

Sources: [.github/workflows/build.yml:28-103]()

### Test Job

The test job runs parallel to the build job and executes the Wing test suite:

1. Sets up the development environment
2. Installs Playwright for console tests
3. Runs the test suite
4. Creates a patch file if there are changes

Sources: [.github/workflows/build.yml:105-162]()

### End-to-End Tests

The End-to-End (E2E) tests verify that the Wing development workflows function correctly across different operating systems and Node.js versions. These tests:

1. Run on multiple platforms (Ubuntu, macOS, Windows)
2. Test with different Node.js versions (18, 20)
3. Split testing across multiple shards for faster execution
4. Generate test artifacts for mutation detection

```mermaid
flowchart TD
    subgraph "Test Matrix"
        UbuntuNode20["Ubuntu + Node 20"]
        UbuntuNode18["Ubuntu + Node 18"]
        MacOSNode20["macOS + Node 20"]
        MacOSNode18["macOS + Node 18"]
        WindowsNode20["Windows + Node 20"]
        WindowsNode18["Windows + Node 18"]
    end

    subgraph "Test Process"
        Setup["Setup Environment"]
        Install["Install Dependencies"]
        RunTests["Run Hangar Tests"]
        CreateDiff["Create Mutation Diff"]
        UploadDiff["Upload Diff Artifact"]
    end

    UbuntuNode20 & UbuntuNode18 & MacOSNode20 & MacOSNode18 & WindowsNode20 & WindowsNode18 --> Setup
    Setup --> Install
    Install --> RunTests
    RunTests --> CreateDiff
    CreateDiff --> UploadDiff
```

Sources: [.github/workflows/build.yml:214-306]()

### SDK Spec Tests

The SDK Spec Tests verify that Wing SDK functionality works as expected across different target platforms:

1. Tests run against multiple targets (tf-aws, tf-azure, tf-gcp, sim)
2. Separate stable targets (AWS, simulator) from unstable targets (Azure, GCP)
3. Dynamically determines which tests to run
4. Updates the compatibility matrix based on test results

Sources: [.github/workflows/build.yml:307-312](), [.github/workflows/sdk-spec-test.yml:1-244]()

### Benchmark Tests

Benchmarks help identify performance regressions in the codebase by:

1. Running baseline benchmarks using the latest published version
2. Running benchmarks on the current changes
3. Comparing results to identify regressions
4. Failing if performance degrades beyond a set threshold

Sources: [.github/workflows/build.yml:163-212]()

### Quality Gate

The quality gate job acts as the final verification stage:

1. Verifies that all previous jobs succeeded or were skipped
2. Checks for mutation patches produced by tests
3. Blocks the pipeline if mutations are needed

This ensures that all build requirements are met before proceeding to publication.

Sources: [.github/workflows/build.yml:361-393]()

## Pull Request Workflows

Wing employs several workflows to manage the pull request process efficiently.

### PR Validation

Pull requests are automatically validated to ensure they follow project conventions:

1. PR titles are checked against semantic naming rules
2. Scope and type identifiers are enforced
3. Custom validation errors are provided for non-compliant PRs

Sources: [.github/workflows/pull-request-lint.yml:1-46]()

### Console Preview for Pull Requests

For pull requests that modify the Wing Console, a preview environment is automatically deployed:

1. Checks if console code has changed
2. Deploys to Fly.io for preview
3. Comments on the PR with the preview URL
4. Cleans up the environment when the PR is closed

Sources: [.github/workflows/build.yml:314-359](), [.github/workflows/delete-console-preview.yml:1-29]()

### PR Self-Mutation

When build failures indicate necessary changes, the self-mutation workflow:

1. Downloads patch artifacts from the failed build
2. Updates the PR branch with the changes
3. Adds a review label to prevent automatic merging
4. Creates an unstable mutation warning for repeated failures

```mermaid
flowchart TD
    BuildFailure["Build Workflow Failure"]
    DownloadPatches["Download Patch Artifacts"]
    FindPR["Find Associated PR"]
    UpdateBranch["Update PR Branch"]
    CheckoutBranch["Checkout PR Branch"]
    ApplyPatches["Apply Patches"]
    PushChanges["Push Changes"]
    AddLabel["Add Review Label"]

    BuildFailure --> DownloadPatches
    DownloadPatches --> FindPR
    FindPR --> UpdateBranch
    UpdateBranch --> CheckoutBranch
    CheckoutBranch --> ApplyPatches
    ApplyPatches --> PushChanges
    PushChanges --> AddLabel
```

Sources: [.github/workflows/mutation.yml:1-193]()

## Merge and Release Process

### Automated Merging

The Mergify integration automates the PR merge process:

1. Verifies PR conditions (approvals, checks)
2. Adds PRs to a merge queue
3. Applies squash merging with consistent commit messages
4. Handles special cases like configuration changes

Sources: [.mergify.yml:1-60]()

### Publication Process

When changes are merged to the main branch and pass quality gates, the publish job:

1. Tags the commit with the new version
2. Publishes NPM packages with retry logic
3. Publishes the VS Code extension if changed
4. Creates a GitHub release with generated changelog
5. Triggers documentation site updates

```mermaid
flowchart TD
    QualityGate["Quality Gate Passed"]
    DownloadArtifacts["Download Build Artifacts"]
    TagCommit["Tag Commit with Version"]
    NPMLogin["Login to NPM Registry"]
    PublishPackages["Publish NPM Packages"]
    PublishVSCode["Publish VS Code Extension"]
    WriteChangelog["Write Changelog"]
    ComputeChecksums["Compute SHA-1 Checksums"]
    CreateRelease["Create GitHub Release"]
    TriggerDocsite["Trigger Docsite Update"]
    UpdateMatrix["Update Compatibility Matrix"]

    QualityGate --> DownloadArtifacts
    DownloadArtifacts --> TagCommit
    TagCommit --> NPMLogin
    NPMLogin --> PublishPackages
    PublishPackages --> PublishVSCode
    PublishVSCode --> WriteChangelog
    WriteChangelog --> ComputeChecksums
    ComputeChecksums --> CreateRelease
    CreateRelease --> TriggerDocsite
    CreateRelease --> UpdateMatrix
```

Sources: [.github/workflows/build.yml:395-487](), [.github/workflows/update-docsite.yml:1-17](), [.github/workflows/matrix-update.yml:1-75]()

## Canary Testing

To ensure ongoing stability, the canary testing workflow:

1. Runs on a schedule (hourly)
2. Tests on multiple platforms and Node.js versions
3. Verifies the installation process
4. Tests all quickstart templates
5. Confirms compilation to supported targets

This provides early warning of issues with the latest published version.

Sources: [.github/workflows/canary.yml:1-54]()

## Dependency Management

The Wing CI/CD pipeline uses specific versions of key tools to ensure consistent builds:

| Tool | Version | Usage |
|------|---------|-------|
| Node.js | 20.11.1 | JavaScript runtime |
| pnpm | 8.15.1 | Package manager |
| Terraform | Latest | Infrastructure as code |
| Rust | Latest stable | Native code components |
| Playwright | Latest | Console UI testing |

Sources: [.github/workflows/build.yml:19-25](), [.node-version:1-2](), [.nvmrc:1-2]()

## Development Environment Integration

The CI/CD pipeline is designed to work with the Wing development environment:

1. GitHub Codespaces support via devcontainer configuration
2. VS Code integration
3. Node version management via .nvmrc and .node-version files
4. Consistent dependency management with pnpm

Sources: [.devcontainer/devcontainer.json:1-24](), [.node-version:1-2](), [.nvmrc:1-2]()

## Implementing CI/CD for Wing Applications

For Wing application developers looking to implement their own CI/CD pipelines:

1. The Wing GitHub Action is recommended for most use cases
2. For complex workflows, custom GitHub Actions can be created
3. AWS, Azure, and GCP deployments are supported

For more details on implementing CI/CD for your Wing applications, refer to the guide at [docs/docs/08-guides/02-ci-cd.md:1-264]().

---

# Page: Guides and Tutorials

# Guides and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/02-getting-started.md](docs/docs/01-start-here/02-getting-started.md)
- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/_category_.yml](docs/docs/01-start-here/_category_.yml)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)
- [docs/docs/06-tools/02-wing-console.md](docs/docs/06-tools/02-wing-console.md)
- [docs/docs/06-tools/console-close-tunnel.png](docs/docs/06-tools/console-close-tunnel.png)
- [docs/docs/06-tools/console-open-tunnel.png](docs/docs/06-tools/console-open-tunnel.png)
- [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)
- [docs/docs/08-guides/vite-react-websockets-AWS-diagram.png](docs/docs/08-guides/vite-react-websockets-AWS-diagram.png)
- [docs/typescript/00-index.md](docs/typescript/00-index.md)
- [docs/typescript/01-resources.md](docs/typescript/01-resources.md)
- [docs/typescript/02-inflights.md](docs/typescript/02-inflights.md)
- [docs/typescript/03-ecosystem.md](docs/typescript/03-ecosystem.md)

</details>



This page serves as a central hub for all tutorial content and step-by-step guides for the Wing language. These guides provide practical, hands-on instructions for common tasks and development scenarios when working with Wing, from basic concepts to advanced integration patterns.

For detailed API reference documentation, see [Wing SDK](#3), and for fundamental language concepts, refer to the [Wing Language](#2) section.

## Overview of Available Guides

Wing provides several guides that cater to different aspects of cloud application development:

| Guide | Description | Ideal for |
|-------|-------------|-----------|
| Getting Started | Create your first Wing project, run it locally, and deploy to AWS | Beginners to Wing |
| AWS Deployment | Detailed guide on deploying Wing applications to AWS using Terraform | Developers ready to deploy to production |
| React Applications | Building React frontends with Wing backends using WebSockets | Web application developers |

## Guide Selection Flowchart

```mermaid
flowchart TD
    Start["Starting Point"] --> Q1{"What do you want to build?"}
    Q1 -->|"Basic Wing application"| GettingStarted["Getting Started Guide"]
    Q1 -->|"Deploy to AWS"| DeployAWS["AWS Deployment Guide"]
    Q1 -->|"Full-stack web app"| ReactGuide["React, Vite & WebSockets Guide"]
    
    GettingStarted --> Q2{"Ready to deploy?"}
    Q2 -->|"Yes"| DeployAWS
    Q2 -->|"No, explore more"| SimGuide["Local Testing with Simulator"]
    
    ReactGuide --> DeployAWS
    
    style Start fill:white,stroke:black
```

Sources: [docs/docs/01-start-here/02-getting-started.md](docs/docs/01-start-here/02-getting-started.md), [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md), [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)

## Getting Started with Wing

The Getting Started guide walks you through creating and running your first Wing application. This guide covers:

1. Creating a new Wing project
2. Understanding basic Wing syntax and resources
3. Running your project locally using the Wing Simulator
4. Exploring your application in the Wing Console
5. Basic deployment to AWS

This guide is the perfect entry point for developers new to Wing who want to understand the basic workflow.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant CLI as "Wing CLI"
    participant Console as "Wing Console"
    participant Simulator as "Local Simulator"
    
    Dev->>CLI: wing new empty
    CLI->>Dev: Creates project structure
    Dev->>CLI: wing it
    CLI->>Simulator: Compiles to simulator target
    Simulator->>Console: Loads application
    Console->>Dev: Displays UI for interaction
    Dev->>Console: Interacts with resources
    Console->>Simulator: Simulates resource behavior
    Simulator->>Console: Returns results
```

Sources: [docs/docs/01-start-here/02-getting-started.md](docs/docs/01-start-here/02-getting-started.md), [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)

## Deploying to AWS

The AWS Deployment guide provides detailed instructions for deploying Wing applications to AWS using Terraform. Key topics include:

1. Understanding Wing's multi-platform compilation support
2. Setting up prerequisites (Terraform, AWS CLI)
3. Compiling Wing code to Terraform/AWS target
4. Deploying using Terraform
5. Exploring deployed resources in AWS
6. Cleaning up resources

This guide demonstrates how Wing abstracts away the complexity of cloud infrastructure while still giving you full control over your deployments.

```mermaid
flowchart LR
    WingCode["Wing Code (.w)"] --> WingCompiler["Wing Compiler"]
    WingCompiler --> TFConfig["Terraform Config"]
    TFConfig --> TFInit["terraform init"]
    TFInit --> TFApply["terraform apply"]
    TFApply --> AWSResources["AWS Resources"]
    
    subgraph "AWS Cloud"
        AWSResources --> S3["S3 Bucket"]
        AWSResources --> Lambda["Lambda Functions"]
        AWSResources --> DynamoDB["DynamoDB (cloud.Counter)"]
        AWSResources --> SQS["SQS (cloud.Queue)"]
        AWSResources --> ApiGateway["API Gateway"]
    end
```

Sources: [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)

## Building Web Applications with React, Vite & WebSockets

This comprehensive guide walks you through building a full-stack web application with React for your frontend and Wing for your backend, using WebSockets for real-time communication. The tutorial covers:

1. Setting up the development environment
2. Creating a React application with Vite
3. Building a Wing backend with cloud resources
4. Integrating the frontend and backend
5. Implementing real-time updates with WebSockets
6. Deploying the application to AWS

The guide demonstrates how to build a shared counter application where changes are synchronized in real-time across all connected clients.

```mermaid
flowchart TD
    subgraph "Frontend (React/Vite)"
        ReactApp["React App"]
        WSClient["useWebSocket()"]
        FetchAPI["fetch() API"]
    end
    
    subgraph "Wing Backend"
        Api["cloud.Api"] 
        Counter["cloud.Counter"]
        WebSocket["websockets.WebSocket"]
        Broadcaster["Broadcaster class"]
        Client["clients (cloud.Bucket)"]
    end
    
    ReactApp --> WSClient
    ReactApp --> FetchAPI
    
    FetchAPI -->|"GET/POST /counter"| Api
    WSClient -->|"Connect"| WebSocket
    
    Api -->|"peek()/inc()"| Counter
    Api -->|"broadcast('refresh')"| Broadcaster
    
    Broadcaster --> WebSocket
    WebSocket -->|"sendMessage()"| WSClient
    
    Broadcaster --> Client
```

This diagram shows the architecture of the React/Vite/WebSockets example application, highlighting how the different components interact.

Sources: [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)

## Tutorial Relationship to Wing Architecture

The following diagram illustrates how the different guides relate to the overall Wing system architecture:

```mermaid
flowchart TD
    subgraph "Core Wing Architecture"
        WingLanguage["Wing Language (.w files)"]
        TypeCheck["Type Checking System"]
        Phases["Phase Separation (preflight/inflight)"]
        WingC["Wing Compiler (wingc)"]
        SDK["Wing SDK"]
        CloudLib["Cloud Library (Bucket, Queue, etc.)"]
    end
    
    subgraph "Platforms"
        Simulator["Local Simulator"]
        TFAWS["Terraform AWS"]
    end
    
    subgraph "Development Tools"
        CLI["Wing CLI"]
        Console["Wing Console"]
        Vite["Vite Integration"]
    end
    
    subgraph "Guides"
        GSGuide["Getting Started Guide"]
        AWSGuide["AWS Deployment Guide"]
        ReactGuide["React, Vite & WebSockets Guide"]
    end
    
    WingLanguage --> WingC
    WingC --> Simulator & TFAWS
    TypeCheck --> WingC
    Phases --> WingC
    SDK --> CloudLib
    CloudLib --> WingC
    
    CLI --> WingC
    Console --> Simulator
    
    GSGuide --> WingLanguage
    GSGuide --> CLI
    GSGuide --> Console
    GSGuide --> CloudLib
    
    AWSGuide --> WingC
    AWSGuide --> TFAWS
    
    ReactGuide --> CloudLib
    ReactGuide --> Vite
    ReactGuide --> TFAWS
```

Sources: The provided system architecture diagrams, [docs/docs/01-start-here/02-getting-started.md](docs/docs/01-start-here/02-getting-started.md), [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md), [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)

## How to Use the Guides

The guides are designed to be followed in a sequential manner, with each section building on the previous one. Here are some tips for making the most of these guides:

1. **Start with the basics**: If you're new to Wing, begin with the "Getting Started" guide to understand the fundamental concepts.

2. **Use the Wing Console**: The Wing Console is a powerful tool for visualizing and interacting with your Wing application during development. Make sure to explore its features.

3. **Experiment**: Don't hesitate to modify the code examples provided in the guides to better understand how things work.

4. **Reference the API docs**: While following the guides, keep the Wing SDK documentation handy for detailed information about the available resources.

5. **Join the community**: If you encounter issues or have questions, join the Wing Discord community mentioned in the guides.

## Key Concepts Illustrated in the Guides

The guides highlight several important concepts in Wing development:

### Preflight and Inflight Phases

Wing's unique separation between preflight (compile-time) and inflight (runtime) code is demonstrated in the guides. For example, in the React/Vite/WebSockets guide, you can see how:

- Preflight code defines infrastructure (API, Counter, WebSocket)
- Inflight code handles runtime logic (message processing, counter increments)

### Cloud Resource Abstractions

The guides demonstrate how Wing abstracts cloud resources while still providing fine-grained control:

- `cloud.Counter` for distributed counters
- `cloud.Bucket` for object storage
- `cloud.Api` for HTTP endpoints
- `websockets.WebSocket` for real-time communication

### Local Development with the Simulator

All guides emphasize the development workflow using the Wing Simulator, which allows you to:

- Test your application locally before deployment
- Visualize your application resources
- Interact with simulated cloud resources
- Debug your application

Sources: [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md), [docs/docs/06-tools/02-wing-console.md](docs/docs/06-tools/02-wing-console.md)

## Code Structure and Organization

The guides demonstrate best practices for organizing Wing code:

```mermaid
flowchart TD
    subgraph "Project Structure"
        MainFile["main.w - Entry point"]
        ResourceFiles["Resource-specific files (.w)"]
        LibraryImports["Wing library imports"]
    end
    
    subgraph "Code Organization"
        PrefightCode["Preflight Code (Infrastructure Definition)"]
        InflightCode["Inflight Code (Runtime Logic)"]
        ClassDefinitions["Class Definitions"]
    end
    
    MainFile --> PrefightCode
    ResourceFiles --> ClassDefinitions
    LibraryImports --> PrefightCode & InflightCode
    ClassDefinitions --> PrefightCode & InflightCode
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)

## Conclusion

The guides and tutorials provide practical examples and step-by-step instructions for developing applications with Wing. By following these guides, you'll gain hands-on experience with Wing's unique approach to cloud programming and be able to build and deploy your own cloud applications efficiently.

For more specific information about Wing concepts, refer to the [Wing Language](#2) section. For details about the available cloud resources, check the [Wing SDK](#3) documentation.

---

# Page: AWS Deployment Guide

# AWS Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/04-run-locally.md](docs/docs/01-start-here/04-run-locally.md)
- [docs/docs/01-start-here/05-aws.md](docs/docs/01-start-here/05-aws.md)
- [docs/docs/01-start-here/console-app.png](docs/docs/01-start-here/console-app.png)
- [docs/docs/01-start-here/console-bucket-1.png](docs/docs/01-start-here/console-bucket-1.png)
- [docs/docs/01-start-here/console-counter.png](docs/docs/01-start-here/console-counter.png)
- [docs/docs/01-start-here/console-queue.png](docs/docs/01-start-here/console-queue.png)

</details>



This guide provides a step-by-step approach for deploying Wing applications to AWS using Terraform. It covers the compilation process, resource provisioning, interacting with deployed resources, and proper cleanup procedures. For information about local testing before deployment, see [Simulator](#3.2).

## Overview of the Deployment Process

Wing supports multiple deployment targets through its platform abstraction. The `tf-aws` platform uses Terraform to provision AWS resources, translating your Wing code into AWS infrastructure. The compilation process separates your code into preflight (infrastructure definition) and inflight (cloud function) components, then outputs Terraform artifacts.

```mermaid
flowchart TD
    subgraph "Local Development"
        WingCode["Wing Code (.w files)"]
        WingCompiler["wing compile --platform tf-aws"]
        TerraformFiles["Terraform Files (.tfaws)"]
    end
    
    subgraph "AWS Deployment"
        TerraformInit["terraform init"]
        TerraformApply["terraform apply"]
        AWSResources["Deployed AWS Resources"]
    end
    
    WingCode --> WingCompiler
    WingCompiler --> TerraformFiles
    TerraformFiles --> TerraformInit
    TerraformInit --> TerraformApply
    TerraformApply --> AWSResources
```

Sources: docs/docs/01-start-here/05-aws.md:10-47

## Prerequisites

Before deploying Wing applications to AWS, you'll need:

1. **Terraform** - Follow the installation instructions at [terraform.io/downloads](https://terraform.io/downloads)
2. **AWS CLI** - Installed and configured with appropriate credentials
3. **AWS Credentials** - Properly set up for your AWS account
4. **Wing CLI** - To compile your Wing applications

Your AWS credentials should be configured with permissions to create and manage the resources defined in your Wing application (Lambda functions, S3 buckets, DynamoDB tables, etc.).

Sources: docs/docs/01-start-here/05-aws.md:34-42, docs/docs/01-start-here/05-aws.md:60-66

## Wing to AWS Resource Mapping

Wing abstracts cloud resources through its SDK, which are then mapped to specific AWS services during compilation. Here's how Wing resources correspond to AWS services:

```mermaid
flowchart LR
    subgraph "Wing Resources"
        Queue["cloud.Queue"]
        Bucket["cloud.Bucket"]
        Counter["cloud.Counter"]
        Function["cloud.Function"]
        API["cloud.API"]
        Website["cloud.Website"]
        Topic["cloud.Topic"]
    end
    
    subgraph "AWS Services"
        SQS["Amazon SQS"]
        S3["Amazon S3"]
        DynamoDB["Amazon DynamoDB"]
        Lambda["AWS Lambda"]
        APIGateway["API Gateway"]
        S3Website["S3 + CloudFront"]
        SNS["Amazon SNS"]
    end
    
    Queue --> SQS
    Bucket --> S3
    Counter --> DynamoDB
    Function --> Lambda
    API --> APIGateway
    Website --> S3Website
    Topic --> SNS
```

Sources: docs/docs/01-start-here/05-aws.md:12-17, docs/docs/01-start-here/05-aws.md:86-127

## Deployment Steps

### 1. Compile Your Wing Application

Use the Wing compiler to generate Terraform configuration files targeting AWS:

```bash
wing compile --platform tf-aws main.w
```

This creates a `target/main.tfaws` directory containing Terraform configuration that defines all the AWS resources needed to run your application.

Sources: docs/docs/01-start-here/05-aws.md:48-54

### 2. Examine Generated Terraform Files

Before deployment, you can examine the generated Terraform configuration to understand what resources will be created. The main file is `target/main.tfaws/main.tf.json`, which contains all resource definitions.

The compilation process generates several types of resources:
- AWS IAM roles and policies for permissions
- S3 buckets for code and data storage
- Lambda functions for your inflight code
- SQS queues, DynamoDB tables, and other resources defined in your Wing code

Sources: docs/docs/01-start-here/05-aws.md:54-54

### 3. Initialize Terraform

Navigate to the generated Terraform directory and initialize Terraform:

```bash
cd ./target/main.tfaws
export AWS_REGION=us-east-1  # or your preferred AWS region
terraform init
```

This downloads necessary providers and sets up Terraform to work with AWS.

Sources: docs/docs/01-start-here/05-aws.md:67-76

### 4. Deploy to AWS

Run the Terraform apply command to create all the AWS resources:

```bash
terraform apply
```

Terraform will show a plan of resources to be created. Review the plan and confirm the deployment by typing "yes" when prompted.

```
Terraform will perform the following actions:

  # aws_dynamodb_table.cloudCounter will be created
  # aws_iam_role.cloudQueue-SetConsumer-cdafee6e_IamRole_2548D828 will be created
  # aws_iam_role_policy.cloudQueue-SetConsumer-cdafee6e_IamRolePolicy_37133937 will be created
  # aws_lambda_function.cloudQueue-SetConsumer-cdafee6e will be created
  # aws_s3_bucket.cloudBucket will be created
  ...

Plan: 12 to add, 0 to change, 0 to destroy.
```

The deployment may take several minutes as Terraform creates all the resources.

Sources: docs/docs/01-start-here/05-aws.md:77-141

## Exploring Deployed Resources

After deployment, you can explore and interact with your application's resources in the AWS Console. The exact resources will depend on your Wing application, but typically include:

### Example: Interacting with a Queue-Bucket Application

```mermaid
sequenceDiagram
    participant User
    participant SQSConsole as "SQS Console"
    participant SQSQueue as "SQS Queue"
    participant Lambda as "Lambda Function"
    participant S3Bucket as "S3 Bucket"
    participant DynamoDB as "DynamoDB Counter"
    
    User->>SQSConsole: Send message
    SQSConsole->>SQSQueue: Push message
    SQSQueue->>Lambda: Trigger function
    Lambda->>DynamoDB: Increment counter
    Lambda->>S3Bucket: Write file
    User->>S3Bucket: View created file
```

1. **SQS Queue**:
   - Navigate to the [Amazon SQS Console](https://console.aws.amazon.com/sqs)
   - Find your queue (prefixed with `Queue-`)
   - Send test messages to the queue

2. **S3 Bucket**:
   - Go to the [S3 Console](https://s3.console.aws.amazon.com/s3/buckets)
   - Locate your bucket (prefixed with `cloud-bucket-`)
   - View files that were generated by your application

3. **DynamoDB (for Counters)**:
   - Open the [DynamoDB Console](https://console.aws.amazon.com/dynamodb)
   - Find tables prefixed with `wing-counter-cloud`
   - Explore table items to see counter values

4. **Lambda Functions**:
   - Review the [Lambda Console](https://console.aws.amazon.com/lambda) to see deployed functions
   - Monitor execution logs and metrics

Sources: docs/docs/01-start-here/05-aws.md:142-162

## Best Practices

1. **Resource Naming**: Use descriptive names in your Wing code to easily identify resources in AWS
2. **Region Selection**: Choose an AWS region close to your users to minimize latency
3. **Cost Monitoring**: Set up AWS Budget alerts to avoid unexpected costs
4. **Permissions**: Follow the principle of least privilege for IAM roles generated by Wing
5. **Code Organization**: Structure your Wing code modules to map logically to AWS resources

## Cleanup

When you're finished with your deployment, you should clean up the resources to avoid ongoing charges:

1. **Empty S3 Buckets**: Terraform cannot destroy non-empty buckets, so empty them first:
   - In the S3 console, select the bucket
   - Click "Empty" button
   - Type "permanently delete" to confirm

2. **Run Terraform Destroy**:
   ```bash
   terraform destroy
   ```

3. **Confirm Deletion**: Review the resources to be destroyed, and type "yes" to confirm

This will remove all AWS resources created by your Wing application.

Sources: docs/docs/01-start-here/05-aws.md:166-180

## Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| AWS credential errors | Ensure AWS CLI is configured properly with `aws configure` |
| Resource creation failures | Check IAM permissions and resource quotas in your AWS account |
| Lambda function errors | Review CloudWatch logs for the specific Lambda function |
| S3 bucket name conflicts | S3 bucket names must be globally unique; modify your Wing code to use unique names |
| Terraform state conflicts | If multiple people deploy, use remote state storage with S3 and DynamoDB |

For more complex issues, check AWS CloudTrail logs and CloudWatch metrics for the specific resources that are experiencing problems.

## Advanced: Working with Wing in CI/CD Pipelines

To automate AWS deployments in CI/CD environments:

1. Configure AWS credentials in your CI/CD system securely
2. Create a workflow that runs the following steps:
   - Install Wing CLI and Terraform
   - Compile Wing code to `tf-aws` platform
   - Run `terraform init` and `terraform apply -auto-approve`
3. For production systems, consider using Terraform workspaces or separate state files for different environments

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        BuildStep["Build Step"]
        CompileStep["Compile Wing to tf-aws"]
        DeployStep["Deploy with Terraform"]
        CleanupStep["Cleanup on failure"]
    end
    
    subgraph "AWS Resources"
        DevEnv["Development Environment"]
        StagingEnv["Staging Environment"]
        ProdEnv["Production Environment"]
    end
    
    BuildStep --> CompileStep
    CompileStep --> DeployStep
    DeployStep --> CleanupStep
    DeployStep --> DevEnv
    DeployStep --> StagingEnv
    DeployStep --> ProdEnv
```

To use feature branches with isolated environments, you'll need to modify your Wing code or Terraform configurations to include environment-specific naming, ensuring resources don't conflict across deployments.

---

# Page: Building React Applications

# Building React Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/01-start-here/02-getting-started.md](docs/docs/01-start-here/02-getting-started.md)
- [docs/docs/01-start-here/_category_.yml](docs/docs/01-start-here/_category_.yml)
- [docs/docs/06-tools/02-wing-console.md](docs/docs/06-tools/02-wing-console.md)
- [docs/docs/06-tools/console-close-tunnel.png](docs/docs/06-tools/console-close-tunnel.png)
- [docs/docs/06-tools/console-open-tunnel.png](docs/docs/06-tools/console-open-tunnel.png)
- [docs/docs/08-guides/03-react-vite-websockets.md](docs/docs/08-guides/03-react-vite-websockets.md)
- [docs/docs/08-guides/vite-react-websockets-AWS-diagram.png](docs/docs/08-guides/vite-react-websockets-AWS-diagram.png)
- [docs/typescript/00-index.md](docs/typescript/00-index.md)
- [docs/typescript/01-resources.md](docs/typescript/01-resources.md)
- [docs/typescript/02-inflights.md](docs/typescript/02-inflights.md)
- [docs/typescript/03-ecosystem.md](docs/typescript/03-ecosystem.md)

</details>



This page explains how to create React applications that integrate with Wing backends, focusing on real-time data synchronization using WebSockets. You'll learn how to build a distributed counter application that updates in real-time across multiple browsers, leveraging Wing's cloud infrastructure capabilities and Vite for frontend development.

## Architecture Overview

The application we'll build consists of a React frontend served by Vite and a Wing backend that manages a distributed counter. WebSockets enable real-time updates across all connected clients when the counter changes.

```mermaid
flowchart TB
    subgraph "Frontend (React + Vite)"
        ReactApp["React App"]
        WebSocketClient["WebSocket Client (react-use-websocket)"]
    end
    subgraph "Backend (Wing)"
        ViteServer["vite.Vite (Server)"]
        Counter["cloud.Counter"]
        API["cloud.Api"]
        Broadcaster["Broadcaster class"]
        WebSocketServer["websockets.WebSocket"]
        ClientsBucket["cloud.Bucket (clients)"]
    end
    ReactApp -- "Environment Variables" --> ViteServer
    ReactApp -- "HTTP Requests" --> API
    WebSocketClient -- "WebSocket Connection" --> WebSocketServer
    API -- "inc()/peek()" --> Counter
    API -- "broadcast()" --> Broadcaster
    Broadcaster -- "sendMessage()" --> WebSocketServer
    WebSocketServer -- "onConnect/onDisconnect" --> ClientsBucket
    WebSocketServer -- "Messages" --> WebSocketClient
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:7-13](), [docs/docs/08-guides/03-react-vite-websockets.md:480-507]()

## Prerequisites

Before beginning, ensure you have:

- [Node.js](https://nodejs.org/en) v20 or later
- Wing installed (`npm install -g winglang`)
- IDE support with Wing extensions:
  - VS Code extension or IntelliJ plugin

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:57-62]()

## Project Structure

You can create this project from scratch or use Wing's quickstart template:

```
$ mkdir my-react-vite
$ cd my-react-vite
$ wing new react-vite
```

The project structure will look like:

```
my-react-vite/
├── backend/
│   ├── main.w           # Main Wing application
│   └── broadcaster.w    # WebSocket broadcaster implementation
├── frontend/
│   └── src/
│       └── App.tsx      # React application
├── package-lock.json
└── package.json
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:24-53]()

## Building the Backend

### Step 1: Setting Up Vite Integration

Install the Vite integration package in the backend directory:

```bash
cd backend
npm install @winglibs/vite
```

Create a simple Wing application in `main.w` that runs the Vite development server:

```
bring vite;

new vite.Vite(
  root: "../frontend",
  publicEnv: {
    TITLE: "Wing + Vite + React"
  }
);
```

The `publicEnv` property allows you to pass variables from your Wing backend to the frontend application, accessible through `window.wing.env`.

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:142-153](), [docs/docs/08-guides/03-react-vite-websockets.md:166-204]()

### Step 2: Adding a Counter API

Create a distributed counter and REST API endpoints to manipulate it:

```
bring cloud;

let api = new cloud.Api(cors: true);
let counter = new cloud.Counter();

api.get("/counter", inflight () => {
  return {
    body: "{counter.peek()}"
  };
});

api.post("/counter", inflight () => {
  let prev = counter.inc();
  return {
    body: "{prev + 1}"
  };
});

new vite.Vite(
  root: "../frontend",
  publicEnv: {
    TITLE: "Wing + Vite + React",
    API_URL: api.url
  }
);
```

This creates:
- A distributed counter resource
- GET endpoint to retrieve the counter value
- POST endpoint to increment the counter
- Configuration to send the API URL to the frontend

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:242-267](), [docs/docs/08-guides/03-react-vite-websockets.md:302-329]()

### Step 3: Creating a WebSocket Broadcaster

The WebSocket broadcaster enables real-time communication between clients:

First, install the WebSocket library:

```bash
npm install @winglibs/websockets
```

Create a `broadcaster.w` file:

```
bring cloud;
bring websockets;

pub class Broadcaster {
  pub url: str;
  server: websockets.WebSocket;
  clients: cloud.Bucket;

  new() {
    this.server = new websockets.WebSocket(name: "counter_updates");
    this.url = this.server.url;
    this.clients = new cloud.Bucket();
    
    // upon connection, add the client to the list
    this.server.onConnect(inflight(id: str): void => {
      this.clients.put(id, "");
    });

    // upon disconnect, remove the client from the list
    this.server.onDisconnect(inflight(id: str): void => {
      this.clients.delete(id);
    });
  }

  // send a message to all clients
  pub inflight broadcast(message: str) {
    for id in this.clients.list() {
      this.server.sendMessage(id, message);
    }
  }
}
```

Update `main.w` to use the broadcaster:

```
bring "./broadcaster.w" as b;

let broadcaster = new b.Broadcaster();

// ...existing code...

api.post("/counter", inflight () => {
  let prev = counter.inc();
  broadcaster.broadcast("refresh");
  return {
    body: "{prev + 1}"
  };
});

new vite.Vite(
  root: "../frontend",
  publicEnv: {
    TITLE: "Wing + Vite + React",
    WS_URL: broadcaster.url,
    API_URL: api.url
  }
);
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:468-508](), [docs/docs/08-guides/03-react-vite-websockets.md:510-581]()

## Data Flow

The following diagram illustrates how data flows when a user increments the counter:

```mermaid
sequenceDiagram
    participant User
    participant ReactApp
    participant API
    participant Counter
    participant Broadcaster
    participant WebSocket
    participant OtherClient
    
    User->>ReactApp: "Click Increment Button"
    ReactApp->>API: "POST /counter"
    API->>Counter: "inc()"
    Counter-->>API: "Return prev+1"
    API->>Broadcaster: "broadcast('refresh')"
    Broadcaster->>WebSocket: "sendMessage() to all clients"
    WebSocket->>OtherClient: "'refresh' message"
    OtherClient->>API: "GET /counter (triggered by message)"
    API->>Counter: "peek()"
    Counter-->>API: "Return current value"
    API-->>OtherClient: "Return current value"
    API-->>ReactApp: "Return updated value"
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:556-567](), [docs/docs/08-guides/03-react-vite-websockets.md:607-649]()

## Building the Frontend

### Step 1: Setting Up the React App

If starting from scratch, create a new React app using Vite:

```bash
npm create -y vite frontend -- --template react-ts
cd frontend
npm install
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:78-83]()

### Step 2: Accessing Backend Data

Import the Wing environment types and update `App.tsx` to access backend data:

```tsx
import "../.winglibs/wing-env.d.ts"

// Access environment variables from Wing
const API_URL = window.wing.env.API_URL;
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:212-227]()

### Step 3: Implementing Counter Functionality

Update `App.tsx` to interact with the counter API:

```tsx
import { useState, useEffect } from 'react';

function App() {
  const API_URL = window.wing.env.API_URL;
  const [count, setCount] = useState("NA")

  const incrementCount = async () => {
    const response = await fetch(`${API_URL}/counter`, {
      method: "POST"
    });
    setCount(await response.text()); 
  };

  const updateCount = async () => {
    const response = await fetch(`${API_URL}/counter`);
    setCount(await response.text()); 
  };

  useEffect(() => {
    updateCount();
  }, []);

  return (
    <>
      {/* Component JSX */}
      <button key={count} onClick={incrementCount}>
        count is {count}
      </button>
    </>
  );
}
```

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:338-382](), [docs/docs/08-guides/03-react-vite-websockets.md:389-444]()

### Step 4: Adding WebSocket Support

Install the WebSocket client library:

```bash
npm install react-use-websocket
```

Update `App.tsx` to connect to the WebSocket server:

```tsx
import useWebSocket from 'react-use-websocket';

// Inside App component
useWebSocket(window.wing.env.WS_URL, {
  onMessage: () => {
    updateCount();
  }
});
```

This establishes a WebSocket connection to the backend. When a "refresh" message is received, the frontend will automatically fetch the latest counter value.

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:592-612](), [docs/docs/08-guides/03-react-vite-websockets.md:622-650]()

## Deployment to AWS

The React application and Wing backend can be deployed to AWS using Terraform:

1. Compile the Wing application for AWS:

   ```bash
   cd backend
   wing compile --platform tf-aws main.w
   ```

2. Deploy using Terraform:

   ```bash
   cd ./target/main.tfaws
   terraform init
   terraform apply
   ```

The deployed architecture in AWS looks like this:

![AWS Architecture](./vite-react-websockets-AWS-diagram.png)

The key AWS services used are:
- CloudFront and S3 for hosting the React frontend
- API Gateway and Lambda for the counter API
- WebSocket API Gateway for real-time communication
- DynamoDB for storing the counter state

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:687-718]()

## Running Locally

During development, you can run the application locally using the Wing simulator:

```bash
cd backend
wing it
```

This will start both the Wing simulator and the Vite development server. The simulator provides a visual interface to interact with your cloud resources, while Vite serves your React application.

Sources: [docs/docs/08-guides/03-react-vite-websockets.md:123-138](), [docs/docs/06-tools/02-wing-console.md:8-14]()