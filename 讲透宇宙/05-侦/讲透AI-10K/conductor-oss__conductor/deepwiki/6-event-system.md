<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 6 Event System · fetched 2026-11-19 -->

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amqp/build.gradle](amqp/build.gradle)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPConnection.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPConnection.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueConfiguration.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueConfiguration.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProperties.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProperties.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProvider.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProvider.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPRetryPattern.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPRetryPattern.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConfigurations.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConfigurations.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConstants.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConstants.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPSettings.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPSettings.java)
- [amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueueTest.java](amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueueTest.java)
- [amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPSettingsTest.java](amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPSettingsTest.java)
- [awss3-storage/build.gradle](awss3-storage/build.gradle)
- [awss3-storage/src/main/java/com/netflix/conductor/s3/config/S3Configuration.java](awss3-storage/src/main/java/com/netflix/conductor/s3/config/S3Configuration.java)
- [awss3-storage/src/main/java/com/netflix/conductor/s3/storage/S3PayloadStorage.java](awss3-storage/src/main/java/com/netflix/conductor/s3/storage/S3PayloadStorage.java)
- [awssqs-event-queue/build.gradle](awssqs-event-queue/build.gradle)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProperties.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProperties.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java)
- [awssqs-event-queue/src/test/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueueTest.java](awssqs-event-queue/src/test/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueueTest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java](common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java](common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java)
- [core/src/main/java/com/netflix/conductor/core/LifecycleAwareComponent.java](core/src/main/java/com/netflix/conductor/core/LifecycleAwareComponent.java)
- [core/src/main/java/com/netflix/conductor/core/config/SchedulerConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/SchedulerConfiguration.java)
- [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java](core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java](core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventQueueManager.java](core/src/main/java/com/netflix/conductor/core/events/DefaultEventQueueManager.java)
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java](core/src/main/java/com/netflix/conductor/core/events/EventQueues.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java](core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java](core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java)
- [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json](core/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [core/src/test/java/com/netflix/conductor/core/events/MockObservableQueue.java](core/src/test/java/com/netflix/conductor/core/events/MockObservableQueue.java)
- [core/src/test/java/com/netflix/conductor/core/events/MockQueueProvider.java](core/src/test/java/com/netflix/conductor/core/events/MockQueueProvider.java)
- [core/src/test/java/com/netflix/conductor/core/utils/JsonUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/JsonUtilsTest.java)
- [grpc/src/main/proto/model/dynamicforkjointask.proto](grpc/src/main/proto/model/dynamicforkjointask.proto)
- [grpc/src/main/proto/model/dynamicforkjointasklist.proto](grpc/src/main/proto/model/dynamicforkjointasklist.proto)
- [grpc/src/main/proto/model/eventexecution.proto](grpc/src/main/proto/model/eventexecution.proto)
- [grpc/src/main/proto/model/eventhandler.proto](grpc/src/main/proto/model/eventhandler.proto)
- [grpc/src/main/proto/model/polldata.proto](grpc/src/main/proto/model/polldata.proto)
- [grpc/src/main/proto/model/rerunworkflowrequest.proto](grpc/src/main/proto/model/rerunworkflowrequest.proto)
- [kafka-event-queue/README.md](kafka-event-queue/README.md)
- [kafka-event-queue/build.gradle](kafka-event-queue/build.gradle)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueConfiguration.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueConfiguration.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProperties.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProperties.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java)
- [kafka-event-queue/src/main/resources/META-INF/additional-spring-configuration-metadata.json](kafka-event-queue/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [kafka-event-queue/src/test/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueueTest.java](kafka-event-queue/src/test/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueueTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/config/RequestMappingConstants.java](rest/src/main/java/com/netflix/conductor/rest/config/RequestMappingConstants.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/QueueAdminResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/QueueAdminResource.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/S3ExternalPayloadStorageE2ESpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/S3ExternalPayloadStorageE2ESpec.groovy)
- [test-harness/src/test/java/com/netflix/conductor/test/config/LocalStackS3Configuration.java](test-harness/src/test/java/com/netflix/conductor/test/config/LocalStackS3Configuration.java)
- [test-harness/src/test/resources/application-s3test.properties](test-harness/src/test/resources/application-s3test.properties)
- [workflow-event-listener/build.gradle](workflow-event-listener/build.gradle)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWithTTLWorkflowStatusListener.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWithTTLWorkflowStatusListener.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerConfiguration.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerProperties.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerProperties.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowStatusListener.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowStatusListener.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowToS3.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowToS3.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisher.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisher.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherConfiguration.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherProperties.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherProperties.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/ArchivingWorkflowStatusListenerTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/ArchivingWorkflowStatusListenerTest.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/test/listener/WorkflowStatusPublisherIntegrationTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/test/listener/WorkflowStatusPublisherIntegrationTest.java)

</details>



## Purpose and Scope

The Event System enables Conductor to react to external events (such as messages from SQS, Kafka, or other message brokers) and internal state changes by executing configured actions. These actions include starting new workflows, completing tasks, terminating workflows, or updating workflow variables.

The system is designed to be pluggable, allowing Conductor to integrate with various messaging infrastructures while maintaining a consistent internal processing logic.

Sources:
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:54-57]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]()

---

## Core Components

The Event System consists of several key components that work together to process events and execute actions:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Event Handler** | Configuration defining how to respond to specific events | `EventHandler` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:31-56]() |
| **Event Execution** | Runtime tracking of event handler execution | `EventExecution` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:29-40]() |
| **Event Actions** | Specific actions triggered by events | `EventHandler.Action` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174](), `EventHandler.StartWorkflow` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:299-304]() |
| **Event Processor** | Dispatches actions based on incoming messages | `DefaultEventProcessor` [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:59-64]() |
| **Action Processor** | Executes specific actions defined in an event handler | `ActionProcessor` [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java:19-23]() |
| **Event Queues** | Registry for internal and external observable event queues | `EventQueues` [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:30-37](), `ObservableQueue` [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:23-37]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:59-64]()
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:30-37]()
- [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:21-88]()

---

## Event System Architecture

The following diagram illustrates the flow from external message reception to Conductor internal actions.

```mermaid
graph TB
    subgraph "External Event Sources"
        SQS["SQS Queue"]
        KAFKA["Kafka Topic"]
        AMQP["AMQP Exchange"]
    end
    
    subgraph "Event Queue Layer"
        EQP["EventQueueProvider"]
        OQ["ObservableQueue"]
        EQS["EventQueues"]
    end
    
    subgraph "Event Processing"
        DEP["DefaultEventProcessor"]
        AP["ActionProcessor"]
    end
    
    subgraph "Orchestration Engine"
        MS["MetadataService"]
        ES["ExecutionService"]
        WE["WorkflowExecutor"]
    end
    
    SQS -- "Messages" --> EQP
    KAFKA -- "Messages" --> EQP
    AMQP -- "Messages" --> EQP
    
    EQP -- "getQueue()" --> OQ
    OQ -- "Registers" --> EQS
    
    EQS -- "getQueue()" --> DEP
    DEP -- "handle(ObservableQueue, Message)" --> DEP
    
    DEP -- "getEventHandlersForEvent()" --> MS
    DEP -- "execute(Action, payload)" --> AP
    
    AP -- "startWorkflow()" --> WE
    AP -- "updateTask()" --> ES
    AP -- "terminateWorkflow()" --> ES
    
    DEP -- "addEventExecution()" --> ES
```

**Event Processing Flow:**

1.  **Queue Abstraction**: `EventQueueProvider` implementations (e.g., `SQSEventQueueProvider` [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java:29-32](), `KafkaEventQueueProvider` [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java:29-32]()) provide `ObservableQueue` instances.
2.  **Event Polling**: The `DefaultEventProcessor` polls messages from these queues [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:113-143]().
3.  **Condition Evaluation**: For each message, the processor retrieves active `EventHandler` definitions. If a `condition` is present, it is evaluated using registered `Evaluator` instances [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:93-94]().
4.  **Action Execution**: The `ActionProcessor` executes the specific actions (e.g., `start_workflow`) [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java:21-22]().
5.  **Tracking**: The system records the execution status in `EventExecution` objects via `ExecutionService` [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:118-119]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:113-143]()
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:53-68]()
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java:29-32]()

---

## EventHandler Configuration

The `EventHandler` class defines the mapping between an event and the actions to take.

### EventHandler Structure

```mermaid
classDiagram
    class EventHandler {
        +String name
        +String event
        +String condition
        +List~Action~ actions
        +boolean active
        +String evaluatorType
    }
    
    class Action {
        +Type action
        +StartWorkflow start_workflow
        +TaskDetails complete_task
        +TaskDetails fail_task
        +TerminateWorkflow terminate_workflow
        +UpdateWorkflowVariables update_workflow_variables
        +boolean expandInlineJSON
    }
    
    EventHandler "1" --> "*" Action : contains
```

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Unique name of the handler [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:61-63]() |
| `event` | String | Event URI in format `type:name` (e.g., `kafka:topic_name`) [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:75-77]() |
| `condition` | String | Script expression evaluated to determine if actions should run [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:89-91]() |
| `actions` | List | List of `Action` objects to execute [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:101-103]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:31-56]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174]()

---

## Action Types

The `EventHandler.Action.Type` enum defines the operations supported by the event system [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]():

1.  **`start_workflow`**: Triggers a new workflow instance. Requires `StartWorkflow` configuration [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:299-304]().
2.  **`complete_task`**: Completes a task in a running workflow. Uses `TaskDetails` to locate the task [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:349-354]().
3.  **`fail_task`**: Fails a task in a running workflow.
4.  **`terminate_workflow`**: Terminates a workflow instance [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:391-396]().
5.  **`update_workflow_variables`**: Updates the variables of an existing workflow instance [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:423-428]().

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:349-354]()

---

## Event Queue Implementations

Conductor supports multiple queue types via the `ObservableQueue` interface [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:21-88]().

### Supported Queue Types

| Type | Implementation | Description |
|------|----------------|-------------|
| **Kafka** | `KafkaObservableQueue` | Consumes from Kafka topics [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java:43-44]() |
| **SQS** | `SQSObservableQueue` | Integrates with Amazon SQS [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java:58-59]() |
| **AMQP** | `AMQPObservableQueue` | Supports RabbitMQ and other AMQP brokers [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java:48-49]() |
| **Conductor** | `ConductorObservableQueue` | Internal queueing mechanism [core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java:30-31]() |

### Kafka Integration Example
To use Kafka, the property `conductor.event-queues.kafka.enabled` must be set to `true` [kafka-event-queue/README.md:74](). The event URI follows the pattern `kafka:topic_name` [kafka-event-queue/README.md:23]().

Sources:
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java:43-44]()
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java:58-59]()
- [kafka-event-queue/README.md:23-30]()

---

## Event Execution Tracking

The system tracks every action taken in response to an event using `EventExecution` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:29-40]().

### EventExecution Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> IN_PROGRESS: Message Received
    IN_PROGRESS --> COMPLETED: Action Successful
    IN_PROGRESS --> FAILED: Action Error
    IN_PROGRESS --> SKIPPED: Condition Not Met
```

| Status | Code Symbol | Description |
|--------|-------------|-------------|
| **IN_PROGRESS** | `Status.IN_PROGRESS` | Processing has started [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:32]() |
| **COMPLETED** | `Status.COMPLETED` | Action executed successfully [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:33]() |
| **FAILED** | `Status.FAILED` | Action failed during execution [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:34]() |
| **SKIPPED** | `Status.SKIPPED` | Handler condition was false [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:35]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:31-36]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:128-143]()

---

## Configuration Properties

The event system behavior can be tuned via `application.properties`.

| Property | Default | Description |
|----------|---------|-------------|
| `conductor.default-event-processor.enabled` | `true` | Enables the event processing engine [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json:74-79]() |
| `conductor.event-processor.thread-count` | `1` | Number of threads for executing actions [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:96-107]() |
| `conductor.event-queues.sqs.enabled` | `false` | Enables AWS SQS support [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java:44]() |
| `conductor.event-queues.kafka.enabled` | `false` | Enables Kafka support [kafka-event-queue/README.md:74]() |

Sources:
- [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json:74-79]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:96-107]()
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java:44]()

---

