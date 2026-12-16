<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 5 Infrastructure Module · fetched 2026-11-17 -->

# Infrastructure Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/util/http/HttpUtils.java](yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/util/http/HttpUtils.java)
- [yudao-framework/yudao-common/src/test/java/cn/iocoder/yudao/framework/common/util/http/HttpUtilsTest.java](yudao-framework/yudao-common/src/test/java/cn/iocoder/yudao/framework/common/util/http/HttpUtilsTest.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/api/file/FileApi.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/api/file/FileApi.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/api/file/FileApiImpl.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/api/file/FileApiImpl.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo01/vo/Demo01ContactPageReqVO.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo01/vo/Demo01ContactPageReqVO.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/FileController.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/FileController.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/dal/mysql/file/FileMapper.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/dal/mysql/file/FileMapper.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/codegen/config/CodegenProperties.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/codegen/config/CodegenProperties.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/AbstractFileClient.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/AbstractFileClient.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/FileClient.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/FileClient.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClient.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClient.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClientConfig.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClientConfig.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/utils/FileTypeUtils.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/utils/FileTypeUtils.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileService.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileService.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImpl.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImpl.java)
- [yudao-module-infra/src/main/resources/codegen/java/controller/controller.vm](yudao-module-infra/src/main/resources/codegen/java/controller/controller.vm)
- [yudao-module-infra/src/main/resources/codegen/java/dal/do.vm](yudao-module-infra/src/main/resources/codegen/java/dal/do.vm)
- [yudao-module-infra/src/main/resources/codegen/java/service/service.vm](yudao-module-infra/src/main/resources/codegen/java/service/service.vm)
- [yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm](yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/components/search-form.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/components/search-form.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/detail/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/detail/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/form/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/form/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/index.vue.vm)
- [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/framework/file/core/local/LocalFileClientTest.java](yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/framework/file/core/local/LocalFileClientTest.java)
- [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/framework/file/core/s3/S3FileClientTest.java](yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/framework/file/core/s3/S3FileClientTest.java)
- [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java](yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java)
- [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImplTest.java](yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImplTest.java)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/detail/index](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/detail/index)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/form/index](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/form/index)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/search-form](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/search-form)
- [yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/kafka/IotKafkaMessageBus.java](yudao-module-iot/yudao-module-iot-core/src/main/java/cn/iocoder/yudao/module/iot/core/messagebus/core/kafka/IotKafkaMessageBus.java)

</details>



The Infrastructure Module (`yudao-module-infra`) provides essential cross-cutting services that support the entire application. It manages file storage with multiple backend options, scheduled task execution via Quartz, automated code generation from database schemas, system configuration management, and comprehensive API access and error logging. This module operates independently of business logic, offering reusable infrastructure capabilities across all other modules.

For business process automation, see [Business Process Management (BPM)](#6). For system-level security and authentication, see [Authentication and Authorization](#4.1).

---

## Core Infrastructure Components

The following diagram maps the main infrastructure capabilities to their code entities and database tables:

```mermaid
graph TB
    subgraph "File Storage Subsystem"
        FileController["FileController"]
        FileService["FileServiceImpl"]
        FileClient["FileClient Interface"]
        S3Client["S3FileClient"]
        FileMapper["FileMapper"]
        
        FileController --> FileService
        FileService --> FileClient
        FileClient <|-- S3Client
        FileService --> FileMapper
        
        FileMapper -.->|"maps to"| FileTable["infra_file<br/>Metadata"]
    end
    
    subgraph "Code Generation Subsystem"
        CodegenEngine["CodegenEngine"]
        Velocity["Velocity Template Engine"]
        CodegenProperties["CodegenProperties"]
        CodegenTableDO["CodegenTableDO"]
        
        CodegenEngine --> Velocity
        CodegenEngine --> CodegenProperties
        CodegenEngine -.->|"uses"| CodegenTableDO
        
        CodegenTableDO -.->|"maps to"| CodegenTable["infra_codegen_table"]
    end
    
    subgraph "Logging & Config"
        ApiAccessLog["@ApiAccessLog"]
        ConfigTable["infra_config"]
        AccessLogTable["infra_api_access_log"]
        ErrorLogTable["infra_api_error_log"]
    end
    
    style FileController fill:#ffffff,stroke:#333,stroke-width:2px
    style CodegenEngine fill:#ffffff,stroke:#333,stroke-width:2px
```

**Sources:** [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImpl.java:37-64](), [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:61-99](), [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/FileController.java:41-45]()

---

## File Storage System

The file storage system provides a multi-backend abstraction layer supporting local storage, S3-compatible providers (Aliyun OSS, MinIO, etc.), SFTP, and database storage.

### Core Architecture
The system uses a `FileClient` abstraction to decouple business logic from specific storage protocols. `FileServiceImpl` handles metadata persistence in the `infra_file` table while delegating actual byte transfers to the active `FileClient`.

- **Storage Abstraction:** `FileClient` defines methods like `upload`, `delete`, and `getContent`. [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/FileClient.java:1-20]()
- **S3 Integration:** `S3FileClient` implements the S3 protocol using the AWS SDK, supporting pre-signed URLs for direct frontend uploads. [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClient.java:32-113]()
- **Path Generation:** Files are automatically organized into directories by date (e.g., `yyyyMMdd/`) with optional unique suffixes to prevent collisions. [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImpl.java:108-146]()

For details, see [File Storage System](#5.1).

**Sources:** [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/file/FileServiceImpl.java:73-105](), [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/file/core/client/s3/S3FileClient.java:76-88]()

---

## Scheduled Job Management

The system utilizes Quartz for managing distributed scheduled tasks. It provides a management UI to control job status, cron expressions, and execution parameters without code changes.

- **Persistence:** Job definitions and execution logs are stored in `infra_job` and `infra_job_log` tables.
- **Execution Tracking:** Every execution is logged, capturing duration, success/failure status, and exception stack traces for troubleshooting.
- **Cluster Support:** Quartz is configured in clustered mode to ensure high availability and prevent duplicate execution across multiple server instances.

For details, see [Scheduled Job Management](#5.2).

**Sources:** [sql/mysql/ruoyi-vue-pro.sql:322-395]()

---

## Code Generation System

The `yudao-module-infra` module contains a powerful code generator that reduces boilerplate by creating complete CRUD operations from database tables.

### Engine and Templates
The `CodegenEngine` uses the Velocity template engine to generate Java backend code and various frontend framework components.

```mermaid
graph LR
    DB["Database Table"] --> Introspect["Table Introspection"]
    Introspect --> CodegenTable["CodegenTableDO"]
    CodegenTable --> Engine["CodegenEngine"]
    Engine --> Templates["Velocity Templates (.vm)"]
    Templates --> Java["Java (Controller, Service, DO, VO)"]
    Templates --> Vue["Vue 3 / Uni-app Components"]
    Templates --> SQL["SQL Migration Scripts"]
```

- **Backend Templates:** Generates Controller, Service, Mapper, and Data Objects. [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:69-99]()
- **Frontend Templates:** Supports Vue 3 Admin and Uni-app (mobile), including search forms, list views, and detail pages. [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/index.vue.vm:1-25](), [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/components/search-form.vue.vm:1-85]()
- **Master-Detail Support:** Specifically handles complex relationships like sub-table CRUD operations. [yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm:88-102]()

For details, see [Code Generation System](#5.3).

**Sources:** [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:108-125](), [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/form/index.vue.vm:14-127]()

---

## API Logging and Monitoring

Comprehensive monitoring is built into the infrastructure module to ensure system stability and auditability.

- **Access Logging:** The `@ApiAccessLog` annotation triggers the capture of HTTP request metadata, user identification, and performance metrics. [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:11-12]()
- **Error Tracking:** Global exception handling captures unhandled errors and stores them in the `infra_api_error_log` table, allowing administrators to review and mark them as "processed".
- **External Monitoring:** Integration points for Spring Boot Admin, Druid SQL monitor, and SkyWalking distributed tracing are managed via system configurations.

For details, see [API Logging and Monitoring](#5.4).

**Sources:** [sql/mysql/ruoyi-vue-pro.sql:21-100](), [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/file/FileController.java:101-129]()

---

