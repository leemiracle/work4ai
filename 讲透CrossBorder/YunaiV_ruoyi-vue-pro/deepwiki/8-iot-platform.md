<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 8 IoT Platform · fetched 2026-11-17 -->

# IoT Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/config/YudaoRedisMQConsumerAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/config/YudaoRedisMQConsumerAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/config/YudaoRedisMQProducerAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/config/YudaoRedisMQProducerAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/core/job/RedisPendingMessageResendJob.java](yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/core/job/RedisPendingMessageResendJob.java)
- [yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/core/job/RedisStreamMessageCleanupJob.java](yudao-framework/yudao-spring-boot-starter-mq/src/main/java/cn/iocoder/yudao/framework/mq/redis/core/job/RedisStreamMessageCleanupJob.java)
- [yudao-framework/yudao-spring-boot-starter-mq/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports](yudao-framework/yudao-spring-boot-starter-mq/src/main/resources/META-INF/spring/org.springframework.boot.autoconfigure.AutoConfiguration.imports)
- [yudao-framework/yudao-spring-boot-starter-websocket/pom.xml](yudao-framework/yudao-spring-boot-starter-websocket/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-websocket/src/main/java/cn/iocoder/yudao/framework/websocket/config/WebSocketProperties.java](yudao-framework/yudao-spring-boot-starter-websocket/src/main/java/cn/iocoder/yudao/framework/websocket/config/WebSocketProperties.java)
- [yudao-framework/yudao-spring-boot-starter-websocket/src/main/java/cn/iocoder/yudao/framework/websocket/config/YudaoWebSocketAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-websocket/src/main/java/cn/iocoder/yudao/framework/websocket/config/YudaoWebSocketAutoConfiguration.java)
- [yudao-module-iot/pom.xml](yudao-module-iot/pom.xml)
- [yudao-module-iot/yudao-module-iot-biz/pom.xml](yudao-module-iot/yudao-module-iot-biz/pom.xml)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/IotDeviceController.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/IotDeviceController.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDevicePageReqVO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDevicePageReqVO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDeviceRespVO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDeviceRespVO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDeviceSaveReqVO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/device/vo/device/IotDeviceSaveReqVO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/IotProductController.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/IotProductController.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/vo/product/IotProductRespVO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/vo/product/IotProductRespVO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/vo/product/IotProductSaveReqVO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/controller/admin/product/vo/product/IotProductSaveReqVO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/product/IotProductDO.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/product/IotProductDO.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/mysql/device/IotDeviceMapper.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/mysql/device/IotDeviceMapper.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/mysql/product/IotProductMapper.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/mysql/product/IotProductMapper.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceService.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceService.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductService.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductService.java)
- [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java](yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java)
- [yudao-module-iot/yudao-module-iot-core/pom.xml](yudao-module-iot/yudao-module-iot-core/pom.xml)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/config/IotMessageBusAutoConfiguration.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/config/IotMessageBusAutoConfiguration.java)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/config/IotMessageBusProperties.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/config/IotMessageBusProperties.java)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/IotLocalMessage.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/IotLocalMessage.java)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/IotLocalMessageBus.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/IotLocalMessageBus.java)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/redis/IotRedisMessageBus.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/redis/IotRedisMessageBus.java)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/rocketmq/IotRocketMQMessageBus.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/rocketmq/IotRocketMQMessageBus.java)
- [yudao-module-iot/yudao-module-iot-core/src/test/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/LocalIotMessageBusIntegrationTest.java](yudao-module-iot/yudao-module-iot-core/src/test/java/cn/iocoder/yudao/module/iot/core/messagebus/core/local/LocalIotMessageBusIntegrationTest.java)
- [yudao-module-iot/yudao-module-iot-core/src/test/java/cn/iocoder/yudao/module/iot/core/messagebus/core/rocketmq/RocketMQIotMessageBusTest.java](yudao-module-iot/yudao-module-iot-core/src/test/java/cn/iocoder/yudao/module/iot/core/messagebus/core/rocketmq/RocketMQIotMessageBusTest.java)
- [yudao-module-iot/yudao-module-iot-gateway/pom.xml](yudao-module-iot/yudao-module-iot-gateway/pom.xml)
- [yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/http/package-info.java](yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/http/package-info.java)
- [yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/mqtt/package-info.java](yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/mqtt/package-info.java)
- [yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/package-info.java](yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/package-info.java)
- [yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/tcp/package-info.java](yudao-module-iot/yudao-module-iot-gateway/src/main/java/cn/iocoder/yudao/module/iot/gateway/protocol/tcp/package-info.java)

</details>



The IoT Platform module (`yudao-module-iot`) provides a comprehensive system for managing connected IoT devices. It implements a product-device hierarchy where **products** serve as templates defining device capabilities, and **devices** are concrete instances of these products. The platform supports device lifecycle management, authentication, state tracking, thing model definitions, and time-series data storage.

For payment-related integrations, see [Payment Integration](#7.4). For workflow automation, see [Business Process Management (BPM)](#6).

## Architecture Overview

The IoT Platform follows a template-instance pattern where products define the schema and devices are the physical instances. The system is split into a business logic module (`yudao-module-iot-biz`) and a connectivity gateway (`yudao-module-iot-gateway`).

```mermaid
graph TB
    subgraph "Product Layer"
        PRODUCT["IotProductDO<br/>Product Template"]
        CATEGORY["IotProductCategoryDO<br/>Product Category"]
        THING_MODEL["Thing Model<br/>Properties, Events, Services"]
    end
    
    subgraph "Device Layer"
        DEVICE["IotDeviceDO<br/>Device Instance"]
        DEVICE_GROUP["IotDeviceGroupDO<br/>Device Groups"]
        GATEWAY["Gateway Device"]
        SUB_DEVICE["Sub-device"]
    end
    
    subgraph "Data Layer"
        MYSQL["MySQL<br/>Device Metadata"]
        TDENGINE["TDengine<br/>Time-Series Data"]
        REDIS["Redis Cache<br/>Device Info"]
    end
    
    subgraph "Services"
        DEVICE_SVC["IotDeviceService"]
        PRODUCT_SVC["IotProductService"]
        AUTH["Device Authentication"]
        STATE["State Management"]
    end
    
    CATEGORY -->|categorizes| PRODUCT
    PRODUCT -->|template for| DEVICE
    THING_MODEL -->|defines schema| PRODUCT
    DEVICE_GROUP -->|organizes| DEVICE
    GATEWAY -->|manages| SUB_DEVICE
    
    DEVICE_SVC -->|manages| DEVICE
    PRODUCT_SVC -->|manages| PRODUCT
    AUTH -->|validates| DEVICE
    STATE -->|tracks| DEVICE
    
    DEVICE_SVC -.->|metadata| MYSQL
    DEVICE_SVC -.->|cache| REDIS
    DEVICE_SVC -.->|time-series| TDENGINE
```

**Sources:** [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java:19-139](), [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java:70-84]()

## Core Domain Model

The IoT Platform organizes entities in a hierarchical structure:

| Entity | Description | Key Identifier | Storage |
|--------|-------------|---------------|---------|
| **Product** | Template defining device type and capabilities | `productKey` | MySQL |
| **Device** | Physical instance of a product | `productKey` + `deviceName` | MySQL + Redis |
| **Product Category** | Classification of products | `id` | MySQL |
| **Device Group** | Logical grouping of devices | `groupIds` (set) | MySQL |
| **Thing Model** | Schema of properties/events | Tied to product | MySQL |
| **Device Data** | Time-series property values | Device ID + timestamp | TDengine |

**Sources:** [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/product/IotProductDO.java:1-87](), [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java:23-139]()

## Product Templates and Device Management

For detailed implementation of product definitions and device lifecycle, see [Product Templates and Device Management](#8.1).

### Product Definition

Products serve as templates that define device types and capabilities. Each product is identified by a `productKey` and contains a `productSecret` for security [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java:53-65]().

**Key Fields:**
- **`productKey`**: Globally unique identifier used in MQTT topics.
- **`status`**: UNPUBLISHED or PUBLISHED. Only published products can activate TDengine storage [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java:148-156]().
- **`deviceType`**: Supports Direct, Gateway, and Gateway Sub-devices [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java:78-90]().

### Device Management

Devices are instances of products. The `IotDeviceService` handles the creation, validation, and metadata management of these instances.

```mermaid
sequenceDiagram
    participant Admin
    participant Service as IotDeviceServiceImpl
    participant Mapper as IotDeviceMapper
    participant Redis as RedisCache
    
    Admin->>Service: createDevice(reqVO)
    Service->>Service: validateProductExists()
    Service->>Service: validateSerialNumberUnique()
    Service->>Service: initDevice(generateSecret)
    Service->>Mapper: insert(IotDeviceDO)
    Service-->>Admin: deviceId
    
    Admin->>Service: getDeviceFromCache(id)
    Service->>Redis: @Cacheable(value=DEVICE)
    Redis-->>Service: Cached DO
```

**Sources:** [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java:90-151](), [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceService.java:117-128]()

## Device Authentication and State Management

For details on authentication flows and online/offline tracking, see [Device Authentication and State Management](#8.2).

Devices authenticate using a combination of `productKey`, `deviceName`, and `deviceSecret` [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java:235](). The platform tracks `onlineTime`, `offlineTime`, and `activeTime` to manage the device lifecycle [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/dal/dataobject/device/IotDeviceDO.java:99-110]().

## Thing Model and Device Operations

For documentation on the property/event/service model, see [Thing Model and Device Operations](#8.3).

The Thing Model defines how device data is structured. When a product is published, the system triggers `devicePropertyDataService.defineDevicePropertyData(id)` to synchronize the schema [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java:154-156]().

## Device Data and Time-Series Storage

For details on TDengine integration and data caching, see [Device Data and Time-Series Storage](#8.4).

The platform uses **TDengine** for high-performance time-series storage of device property data [yudao-module-iot/yudao-module-iot-biz/pom.xml:50-53](). The `syncProductPropertyTable` method allows manual synchronization of table structures between MySQL and TDengine [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java:184-199]().

## IoT Gateway and Protocol Support

For details on protocol connectivity (MQTT, TCP, CoAP, etc.), see [IoT Gateway and Protocol Support](#8.5).

The `yudao-module-iot-gateway` module acts as the entry point for physical devices. It supports:
- **MQTT**: Via Vert.x MQTT [yudao-module-iot/yudao-module-iot-gateway/pom.xml:50-53]().
- **CoAP**: Via Eclipse Californium [yudao-module-iot/yudao-module-iot-gateway/pom.xml:61-65]().
- **Modbus**: Via j2mod [yudao-module-iot/yudao-module-iot-gateway/pom.xml:55-59]().

## Scene Rules, Alerts, and OTA

For details on automation rules, alert records, and firmware updates, see [Scene Rules, Alerts, and OTA](#8.6).

The platform includes an **IotMessageBus** to decouple device messages from business processing, supporting local, Redis, RocketMQ, and Kafka implementations [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/config/IotMessageBusAutoConfiguration.java:43-152](). It also manages firmware versions through `updateDeviceFirmware` [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceService.java:263-268]().

## Data Access and Caching

The IoT module utilizes Spring Cache for performance, with key constants defined in `RedisKeyConstants`.

```mermaid
graph LR
    subgraph "Cache Keys"
        K_PROD["PRODUCT:#id"]
        K_DEV["DEVICE:#id"]
        K_DEV_NAME["DEVICE:#productKey_#deviceName"]
    end
    
    subgraph "Service Methods"
        M_PROD["IotProductServiceImpl.getProductFromCache"]
        M_DEV["IotDeviceServiceImpl.getDeviceFromCache"]
    end
    
    M_PROD --> K_PROD
    M_DEV --> K_DEV
    M_DEV --> K_DEV_NAME
```

**Sources:** [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/product/IotProductServiceImpl.java:129-133](), [yudao-module-iot/yudao-module-iot-biz/src/main/java/cn/iocoder/yudao/module/iot/service/device/IotDeviceServiceImpl.java:248-260]()

---

