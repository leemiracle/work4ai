<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 7 Guides and Tutorials · fetched 2026-11-17 -->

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

