<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pom.xml](pom.xml)
- [sql/dm/ruoyi-vue-pro-dm8.sql](sql/dm/ruoyi-vue-pro-dm8.sql)
- [sql/kingbase/ruoyi-vue-pro.sql](sql/kingbase/ruoyi-vue-pro.sql)
- [sql/mysql/ruoyi-vue-pro.sql](sql/mysql/ruoyi-vue-pro.sql)
- [sql/opengauss/ruoyi-vue-pro.sql](sql/opengauss/ruoyi-vue-pro.sql)
- [sql/oracle/ruoyi-vue-pro.sql](sql/oracle/ruoyi-vue-pro.sql)
- [sql/postgresql/ruoyi-vue-pro.sql](sql/postgresql/ruoyi-vue-pro.sql)
- [sql/sqlserver/ruoyi-vue-pro.sql](sql/sqlserver/ruoyi-vue-pro.sql)
- [yudao-dependencies/pom.xml](yudao-dependencies/pom.xml)
- [yudao-framework/pom.xml](yudao-framework/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml](yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml)
- [yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java](yudao-module-mall/yudao-module-trade/src/main/java/cn/iocoder/yudao/module/trade/controller/app/aftersale/AppAfterSaleController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/controller/admin/wm/sn/MesWmSnController.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/dal/mysql/wm/barcode/MesWmBarcodeMapper.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/MesBizTypeConstants.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/enums/wm/BarcodeBizTypeEnum.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeService.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/barcode/MesWmBarcodeServiceImpl.java)
- [yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java](yudao-module-mes/src/main/java/cn/iocoder/yudao/module/mes/service/wm/sn/MesWmSnServiceImpl.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientRespVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientRespVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientSaveReqVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientSaveReqVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/social/SocialClientDO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/social/SocialClientDO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/enums/social/SocialTypeEnum.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/enums/social/SocialTypeEnum.java)
- [yudao-server/pom.xml](yudao-server/pom.xml)
- [yudao-server/src/main/resources/application-dev.yaml](yudao-server/src/main/resources/application-dev.yaml)
- [yudao-server/src/main/resources/application-local.yaml](yudao-server/src/main/resources/application-local.yaml)
- [yudao-server/src/main/resources/application.yaml](yudao-server/src/main/resources/application.yaml)

</details>



## Purpose and Scope

RuoYi-Vue-Pro is a comprehensive, open-source enterprise management platform built on Spring Boot, designed to accelerate business application development through a modular architecture and extensive built-in functionality. The system provides a complete foundation for building enterprise applications including system administration, workflow automation, e-commerce, IoT device management, AI services integration, CRM, and ERP capabilities.

The platform is designed to be a "comprehensive" enterprise management platform, covering modules for BPM, e-commerce, IoT, AI, and more. [README.md:31-33](). It targets developers who need a production-ready starting point with pre-integrated enterprise features. [README.md:38-39]().

**Sources:** [README.md:1-115](), [pom.xml:31-33]()

---

## Architectural Philosophy

RuoYi-Vue-Pro follows a **microkernel architecture** where `yudao-server` acts as a lightweight container that aggregates business modules as optional dependencies. The system is designed with a "minimal by default, expand as needed" philosophy—by default, only core modules (`yudao-module-system` and `yudao-module-infra`) are enabled, with all other modules commented out to improve build speed during development. [yudao-server/pom.xml:24-137]().

### Request and Data Flow Bridge
The following diagram bridges the high-level request flow to specific code entities and starters used in the framework.

```mermaid
graph TB
    subgraph "Application Container [yudao-server]"
        SERVER["yudao-server<br/>(Spring Boot Entry)"]
    end
    
    subgraph "Core Framework Starters [yudao-framework]"
        SECURITY["yudao-spring-boot-starter-security<br/>(SpringSecurityConfig)"]
        MYBATIS["yudao-spring-boot-starter-mybatis<br/>(MyBatisPlusAutoConfiguration)"]
        REDIS["yudao-spring-boot-starter-redis<br/>(YudaoRedisAutoConfiguration)"]
        TENANT["yudao-spring-boot-starter-biz-tenant<br/>(TenantAutoConfiguration)"]
    end
    
    subgraph "Core Business Modules"
        SYSTEM["yudao-module-system-biz<br/>(AdminUserController)"]
        INFRA["yudao-module-infra-biz<br/>(CodegenController)"]
    end
    
    SERVER --> SECURITY
    SERVER --> MYBATIS
    SERVER --> TENANT
    
    SECURITY --> SYSTEM
    MYBATIS --> SYSTEM
    TENANT --> SYSTEM
    
    SYSTEM -.->|"Uses"| INFRA
```

**Sources:** [yudao-server/pom.xml:16-116](), [pom.xml:10-29](), [README.md:31-33](), [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml:77-88]()

---

## Maven Project Structure

The project follows a multi-module Maven structure with clear separation of concerns across four main layers:

### Dependency Management Layer

**`yudao-dependencies`** serves as a centralized Bill of Materials (BOM) that manages versions for 120+ dependencies. [yudao-dependencies/pom.xml:8-13](). This includes Spring Boot (2.7.18), Spring Framework (5.3.39), and MyBatis-Plus (3.5.16). [yudao-dependencies/pom.xml:20-30]().

| Dependency Category | Key Libraries | Purpose |
|---|---|---|
| Core Framework | Spring Boot 2.7.18, Spring Security 5.8.16 | Application foundation [yudao-dependencies/pom.xml:21-22]() |
| Database | MyBatis-Plus 3.5.16, Druid 1.2.28, Dynamic DataSource 4.5.0 | Data access [yudao-dependencies/pom.xml:28-32]() |
| Caching | Redisson 4.6.1 | Redis client [yudao-dependencies/pom.xml:34]() |
| Workflow | Flowable 6.8.0 | BPMN process engine [yudao-dependencies/pom.xml:52]() |
| Message Queue | RocketMQ 2.3.6 | Asynchronous messaging [yudao-dependencies/pom.xml:40]() |
| Domestic DB | DM8 8.1.3.140, KingBase 9.0.1, OpenGauss 7.0.0 | Domestic database support [yudao-dependencies/pom.xml:35-37]() |
| IoT | TDengine 3.8.4 | Time-series data storage [yudao-dependencies/pom.xml:38]() |
| AI | OpenAI, DeepSeek, etc. | LLM Integration [yudao-server/src/main/resources/application.yaml:167-196]() |

**Sources:** [yudao-dependencies/pom.xml:16-83](), [yudao-dependencies/pom.xml:94-150]()

### Framework Layer

**`yudao-framework`** contains Spring Boot starter modules that encapsulate cross-cutting concerns. [yudao-framework/pom.xml:12-31]().

**Sources:** [yudao-framework/pom.xml:12-31](), [yudao-dependencies/pom.xml:117-147]()

### Business Module Layer

Business modules follow an **API/BIZ pattern**. While many are optional, `yudao-module-system` and `yudao-module-infra` are the core foundations. [yudao-server/pom.xml:24-33]().

**Sources:** [pom.xml:16-28](), [yudao-server/pom.xml:24-137]()

---

## Core Capabilities by Domain

The system provides functionality across multiple business domains, organized as independently deployable modules:

### Domain to Code Entity Mapping
This diagram maps business domains to their primary entry points and configuration keys within the codebase.

```mermaid
graph LR
    subgraph "Domain Space"
        BPM["BPM (Workflows)"]
        MALL["E-commerce Mall"]
        IOT["IoT Platform"]
        AI["AI Integration"]
    end

    subgraph "Code Entity Space"
        BPM_CODE["yudao-module-bpm-biz<br/>Config: flowable.*"]
        MALL_CODE["yudao-module-mall-biz<br/>Config: yudao.pay.*"]
        IOT_CODE["yudao-module-iot-biz<br/>Config: spring.datasource.dynamic.datasource.tdengine"]
        AI_CODE["yudao-module-ai-biz<br/>Config: spring.ai.*"]
    end

    BPM --- BPM_CODE
    MALL --- MALL_CODE
    IOT --- IOT_CODE
    AI --- AI_CODE
```

**Sources:** [yudao-server/src/main/resources/application.yaml:56-65](), [yudao-server/src/main/resources/application.yaml:148-166](), [yudao-server/src/main/resources/application-local.yaml:75-80](), [yudao-server/src/main/resources/application-dev.yaml:172-176]()

---

## Technology Foundation

### Backend Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| **Framework** | Spring Boot | 2.7.18 | Application framework [yudao-dependencies/pom.xml:22]() |
| **ORM** | MyBatis-Plus | 3.5.16 | Database access [yudao-dependencies/pom.xml:30]() |
| **Workflow** | Flowable | 6.8.0 | BPMN engine [yudao-dependencies/pom.xml:52]() |
| **Domestic DB** | DM8, KingBase, OpenGauss | Multiple | Credentialed DB support [yudao-dependencies/pom.xml:35-37]() |
| **AI** | Spring AI (Backported) | - | LLM Integration [yudao-server/src/main/resources/application.yaml:149]() |

**Sources:** [yudao-dependencies/pom.xml:16-83](), [README.md:310-331]()

### Multi-Database Support

The system supports deployment on multiple database platforms through unified SQL scripts. [sql/mysql/ruoyi-vue-pro.sql:1-52](), [sql/postgresql/ruoyi-vue-pro.sql:1-60](), [sql/oracle/ruoyi-vue-pro.sql:1-41](), [sql/sqlserver/ruoyi-vue-pro.sql:1-68](). It supports domestic databases like DM8, KingBase, and OpenGauss. [README.md:50]().

**Sources:** [yudao-dependencies/pom.xml:35-37](), [README.md:50]()

---

## Development Model

### Configuration Management
The system uses Spring Profiles to manage environments. The default active profile is `local`. [yudao-server/src/main/resources/application.yaml:5-6]().
- `application-local.yaml`: Optimized for local development, excluding heavy auto-configurations like Quartz or AI vector stores if not needed. [yudao-server/src/main/resources/application-local.yaml:9-12]().
- `application-dev.yaml`: Used for development/test server environments, including configurations for WeChat MP and MiniApp. [yudao-server/src/main/resources/application-dev.yaml:151-168]().

### Code Generation Workflow
The infrastructure module includes a code generator that produces CRUD operations from database tables. [sql/mysql/ruoyi-vue-pro.sql:104-123](). It manages table metadata in `infra_codegen_table` and column metadata in `infra_codegen_column`. [sql/mysql/ruoyi-vue-pro.sql:106-123]().

**Sources:** [yudao-server/src/main/resources/application.yaml:1-10](), [yudao-server/src/main/resources/application-local.yaml:1-12](), [sql/mysql/ruoyi-vue-pro.sql:104-123]()

---

## License and Community

RuoYi-Vue-Pro is an open-source project that emphasizes its "all code open source" status. [README.md:7](). It provides a full version including BPM, Mall, ERP, WMS, MES, IM, AI, and IoT features. [README.md:31]().

**Sources:** [README.md:7-15](), [README.md:31-33]()

---

