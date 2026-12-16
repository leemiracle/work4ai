<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 6 Cloud Messaging & Analytics · fetched 2026-11-22 -->

# Cloud Messaging & Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [scripts/print_env.sh](scripts/print_env.sh)
- [src/README.md](src/README.md)
- [src/apps/sample_apps/README.md](src/apps/sample_apps/README.md)
- [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README](src/apps/sample_apps/deepstream-infer-tensor-meta-test/README)
- [src/gst-plugins/README.md](src/gst-plugins/README.md)
- [src/service-maker/README.md](src/service-maker/README.md)
- [src/utils/README.md](src/utils/README.md)
- [src/utils/ds3d/README.md](src/utils/ds3d/README.md)
- [src/utils/nvds_msgapi/README.md](src/utils/nvds_msgapi/README.md)

</details>



This page provides a high-level overview of the DeepStream cloud connectivity and spatial analytics subsystems. These components bridge on-device computer vision pipelines with cloud infrastructure, message brokers, and live management control planes. For deep technical details, configuration schemas, and advanced topologies, see the child pages:
- [Message Broker & Protocol Adaptors](#6.1)
- [Analytics & Spatial Intelligence](#6.2)

---

## System Overview

DeepStream transforms raw video frames and detection bounding boxes into actionable business intelligence by combining spatial analytics with standardized cloud messaging protocols. The pipeline tracks objects using `nvtracker` (`gst-nvtracker`), analyzes their movement and spatial relationships using `nvdsanalytics` (`gst-nvdsanalytics`), serializes the generated events via `nvmsgconv` (`libnvds_msgconv.so`), and publishes payloads to cloud brokers via `nvmsgbroker` (`gst-nvmsgbroker`) utilizing the `nvds_msgapi` framework.

**Vision to Cloud Metadata Flow**
```mermaid
graph TD
    subgraph "Vision Pipeline & Analytics"
        nvtracker["gst-nvtracker"] --> |"NvDsBatchMeta"| nvdsanalytics["gst-nvdsanalytics"]
        nvdsanalytics --> |"Event Metadata"| nvmsgconv["libnvds_msgconv.so"]
    end

    subgraph "Messaging Subsystem (nvds_msgapi)"
        nvmsgconv --> |"JSON/Protobuf Payload"| gstnvmsgbroker["gst-nvmsgbroker"]
        gstnvmsgbroker --> libnvds_msgbroker["libnvds_msgbroker.so"]
        libnvds_msgbroker --> ProtocolAdaptors["libnvds_kafka_proto.so / libnvds_mqtt_proto.so"]
    end

    subgraph "External Brokers"
        ProtocolAdaptors -.-> |"Kafka / MQTT / AMQP / Redis"| Broker["Cloud / Edge Message Broker"]
    end
```
**Sources:** [src/utils/README.md:49-58](), [src/gst-plugins/README.md:52-55]()

---

## Message Broker & Protocol Adaptors

The messaging subsystem relies on the **DeepStream Messaging Interface (DSMI)** API defined in `nvds_msgapi` (`src/utils/nvds_msgapi/`) [src/utils/README.md:57](). This architecture isolates pipeline code from specific wire protocols, enabling developers to switch messaging backends dynamically. Protocol adaptors are implemented as standalone shared libraries loaded at runtime by `libnvds_msgbroker.so` [src/utils/README.md:53]().

Payload serialization is handled by dedicated conversion libraries such as `libnvds_msgconv.so` [src/utils/README.md:54](), `libnvds_msgconv_mega.so` [src/utils/README.md:55](), and `libnvds_msgconv_mega2d.so` [src/utils/README.md:56](), which map internal `NvDsBatchMeta` structures into structured JSON or Protobuf messages.

For comprehensive configuration guides, message schemas, and broker authentication settings, see **[Message Broker & Protocol Adaptors](#6.1)**.

**Sources:** [src/utils/README.md:49-58](), [src/utils/nvds_msgapi/README.md:18-36]()

---

## Analytics & Spatial Intelligence

The analytics subsystem evaluates object tracking states against geometric configurations to detect spatial events. Powered by the `gst-nvdsanalytics` GStreamer plugin [src/gst-plugins/README.md:55]() and backed by `libnvds_analytics.so` [src/utils/README.md:47](), pipelines can perform real-time line crossing counting, Region of Interest (ROI) filtering, overcrowding detection, and directional movement classification.

Additionally, the embedded REST server library `libnvds_rest_server.so` (`nvds_rest_server`) provides an HTTP control plane for live pipeline management, enabling dynamic source addition, removal, and runtime configuration reloading without pipeline restarts [src/utils/README.md:65-70]().

For detailed configuration parameters, rule definition files, and REST API endpoints, see **[Analytics & Spatial Intelligence](#6.2)**.

**Sources:** [src/utils/README.md:43-48](), [src/utils/README.md:65-70](), [src/gst-plugins/README.md:52-55]()

---

## Code Entity Map

The following diagram maps the logical messaging and analytics modules to their concrete C/C++ source implementations, GStreamer elements, and compiled library binaries.

**Messaging & Analytics Code Entity Mapping**
```mermaid
classDiagram
    class GstNvMsgBroker {
        <<GStreamer Plugin>>
        gst-nvmsgbroker / gstnvmsgbroker.cpp
    }
    class libnvds_msgbroker_so {
        <<Utility Library>>
        libnvds_msgbroker.so
    }
    class KafkaAdaptor {
        <<Protocol Adaptor>>
        libnvds_kafka_proto.so
    }
    class MqttAdaptor {
        <<Protocol Adaptor>>
        libnvds_mqtt_proto.so
    }
    class GstNvDsAnalytics {
        <<GStreamer Plugin>>
        gst-nvdsanalytics / gstnvdsanalytics.cpp
    }
    class LibNvDsAnalytics {
        <<Backend Library>>
        libnvds_analytics.so
    }
    class RestServer {
        <<Control Plane>>
        libnvds_rest_server.so
    }

    GstNvMsgBroker --> libnvds_msgbroker_so : "invokes"
    libnvds_msgbroker_so ..> KafkaAdaptor : "dlopen / loads"
    libnvds_msgbroker_so ..> MqttAdaptor : "dlopen / loads"
    GstNvDsAnalytics --> LibNvDsAnalytics : "delegates spatial math"
    RestServer --> GstNvDsAnalytics : "controls dynamically"
```
**Sources:** [src/utils/README.md:43-58](), [src/utils/README.md:65-70](), [src/utils/nvds_msgapi/README.md:24-36]()

---

