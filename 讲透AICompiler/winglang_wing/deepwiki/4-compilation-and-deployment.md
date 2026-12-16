<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 4 Compilation and Deployment · fetched 2026-11-17 -->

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

