<!-- source: DeepWiki mcp.deepwiki.com · repo apache/fineract · page 11 External Integrations and Events · fetched 2026-11-12 -->

# External Integrations and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fineract-avro-schemas/src/main/avro/loan/v1/LoanAccountDataV1.avsc](fineract-avro-schemas/src/main/avro/loan/v1/LoanAccountDataV1.avsc)
- [fineract-avro-schemas/src/main/avro/loan/v1/LoanTransactionDataV1.avsc](fineract-avro-schemas/src/main/avro/loan/v1/LoanTransactionDataV1.avsc)
- [fineract-core/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/ExternalEventCustomDataSerializer.java](fineract-core/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/ExternalEventCustomDataSerializer.java)
- [fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanAccountData.java](fineract-loan/src/main/java/org/apache/fineract/portfolio/loanaccount/data/LoanAccountData.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/mapper/loan/LoanAccountDataMapper.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/mapper/loan/LoanAccountDataMapper.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/mapper/loan/LoanTransactionDataMapper.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/mapper/loan/LoanTransactionDataMapper.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializer.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializer.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanChargeOffBusinessEventSerializer.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanChargeOffBusinessEventSerializer.java)
- [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java](fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializerTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializerTest.java)
- [fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializerTest.java](fineract-provider/src/test/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializerTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanAccountDisbursementToSavingsWithAutoDownPaymentTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanAccountDisbursementToSavingsWithAutoDownPaymentTest.java)
- [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanDownPaymentTransactionChargebackTest.java](integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanDownPaymentTransactionChargebackTest.java)

</details>



This document describes Apache Fineract's event-driven architecture and external integration capabilities. It covers the internal business event system, external event producers (JMS/Kafka), hook-based integrations, and external service integrations including AWS S3, email services, and observability platforms.

For information about background job scheduling and batch processing, see [Background Jobs and Batch Processing](#9). For REST API architecture and webhooks, see [REST API Layer](#8).

---

## Business Event System Architecture

Apache Fineract implements a sophisticated internal event bus using the `BusinessEventNotifierService` to publish domain events throughout the loan and savings account lifecycles. This enables loose coupling between core business logic and external integrations. For details, see [Business Events and External Event System](#11.1).

### Event Serialization and Avro Integration

Fineract uses Apache Avro for external event serialization. Classes like `LoanBusinessEventSerializer` and `LoanTransactionBusinessEventSerializer` translate internal domain entities into standardized Avro schemas defined in the `fineract-avro-schemas` module.

```mermaid
graph LR
    subgraph "Internal Domain Space"
        LoanEvent["LoanBusinessEvent"]
        TxEvent["LoanTransactionBusinessEvent"]
        LoanData["LoanAccountData"]
    end

    subgraph "Serialization Layer"
        LoanSerializer["LoanBusinessEventSerializer"]
        TxSerializer["LoanTransactionBusinessEventSerializer"]
        Mapper["LoanAccountDataMapper"]
    end

    subgraph "Avro Schema Space"
        AvroLoan["LoanAccountDataV1.avsc"]
        AvroTx["LoanTransactionDataV1.avsc"]
    end

    LoanEvent --> LoanSerializer
    TxEvent --> TxSerializer
    LoanSerializer --> Mapper
    Mapper --> AvroLoan
    TxSerializer --> AvroTx
```

**Sources:** [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializer.java:51-52](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java:41-42](), [fineract-avro-schemas/src/main/avro/loan/v1/LoanAccountDataV1.avsc:1-5]()

### Business Event Types and Serializers

The system provides specialized serializers for different event types to ensure data enrichment (e.g., delinquency buckets or unpaid charges).

| Serializer Class | Handled Event Type | Key Features |
|---|---|---|
| `LoanBusinessEventSerializer` | `LoanBusinessEvent` | Fetches repayment schedules, charges, and calculates delinquency via `DelinquencyReadPlatformService`. |
| `LoanTransactionBusinessEventSerializer` | `LoanTransactionBusinessEvent` | Maps transaction data and flags like `changedTerms`. |
| `LoanChargeOffBusinessEventSerializer` | `LoanChargeOffPostBusinessEvent` | Specifically fetches total unpaid charges for charge-off reporting. |

**Sources:** [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializer.java:71-115](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java:55-71](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanChargeOffBusinessEventSerializer.java:55-66]()

---

## External Event Producers

Fineract can asynchronously publish business events to external message brokers (JMS/Kafka). This follows a transactional outbox pattern where events are stored in `m_external_event` before being dispatched. For details, see [Business Events and External Event System](#11.1).

### Custom Data Extension
External integrations can extend event payloads using the `ExternalEventCustomDataSerializer` interface. This allows developers to append tenant-specific or integration-specific byte arrays to the Avro `customData` map.

**Sources:** [fineract-core/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/ExternalEventCustomDataSerializer.java:24-42](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java:63]()

---

## External Asset Ownership and Loan Origination

Fineract supports complex integrations for asset externalization (investor module) and loan origination. This includes tracking external ownership of loans and enriching loan data with origination details. For details, see [External Asset Ownership and Loan Origination](#11.2).

### Investor and Origination Data Flow

```mermaid
graph TD
    subgraph "fineract-investor"
        OwnerService["ExternalAssetOwnersWriteService"]
        TransferStep["LoanAccountOwnerTransferBusinessStep"]
    end
    
    subgraph "fineract-loan-origination"
        OriginationService["LoanOriginatorLinkingService"]
        Enricher["Avro Enrichers"]
    end
    
    subgraph "Data Entities"
        Loan["LoanAccountDataV1"]
        Tx["LoanTransactionDataV1"]
    end

    OwnerService --> Loan
    TransferStep --> Tx
    OriginationService --> Enricher
    Enricher --> Loan
```

**Sources:** [fineract-avro-schemas/src/main/avro/loan/v1/LoanAccountDataV1.avsc:32](), [fineract-avro-schemas/src/main/avro/loan/v1/LoanTransactionDataV1.avsc:152](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/mapper/loan/LoanAccountDataMapper.java:36-42]()

---

## Hooks, Notifications, and Messaging

The hook system provides HTTP callback capabilities (Webhooks) and integrations for SMS and Email campaigns. For details, see [Hooks, Notifications, and Messaging](#11.3).

### Messaging and Integration Points
- **Webhooks**: Synchronous/Asynchronous HTTP POST calls to external URLs.
- **SMS Campaigns**: Integrated via `SmsMessageScheduledJobService`.
- **Email**: Support for SMTP and AWS SES.
- **Notifications**: Internal notification tray and GCM push notifications.

**Sources:** [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanAccountDisbursementToSavingsWithAutoDownPaymentTest.java:63-64](), [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanDownPaymentTransactionChargebackTest.java:74-75]()

---

## External Service Integrations

### AWS S3 Document Storage
Fineract supports Amazon S3 for storing client and loan documents, configured via `ContentS3Config`.

### Observability
Integration with Micrometer enables exporting metrics to Prometheus, CloudWatch, or OTLP (OpenTelemetry) for monitoring system health and event throughput.

---

**Sources:** This document is based on [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanBusinessEventSerializer.java](), [fineract-provider/src/main/java/org/apache/fineract/infrastructure/event/external/service/serialization/serializer/loan/LoanTransactionBusinessEventSerializer.java](), [fineract-avro-schemas/src/main/avro/loan/v1/LoanAccountDataV1.avsc](), and [integration-tests/src/test/java/org/apache/fineract/integrationtests/LoanAccountDisbursementToSavingsWithAutoDownPaymentTest.java]().

---

