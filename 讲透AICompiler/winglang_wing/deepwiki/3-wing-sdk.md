<!-- source: DeepWiki mcp.deepwiki.com · repo winglang/wing · page 3 Wing SDK · fetched 2026-11-17 -->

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

