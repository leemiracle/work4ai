<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pom.xml](pom.xml)
- [yudao-dependencies/pom.xml](yudao-dependencies/pom.xml)
- [yudao-framework/pom.xml](yudao-framework/pom.xml)
- [yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/enums/DocumentEnum.java](yudao-framework/yudao-common/src/main/java/cn/iocoder/yudao/framework/common/enums/DocumentEnum.java)
- [yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/db/DataPermissionRuleHandler.java](yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/db/DataPermissionRuleHandler.java)
- [yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/util/DataPermissionUtils.java](yudao-framework/yudao-spring-boot-starter-biz-data-permission/src/main/java/cn/iocoder/yudao/framework/datapermission/core/util/DataPermissionUtils.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/TenantProperties.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/TenantProperties.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/context/TenantContextHolder.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/context/TenantContextHolder.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/redis/TenantRedisCacheManager.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/security/TenantSecurityWebFilter.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/security/TenantSecurityWebFilter.java)
- [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/web/TenantVisitContextInterceptor.java](yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/core/web/TenantVisitContextInterceptor.java)
- [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml](yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java](yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java)
- [yudao-framework/yudao-spring-boot-starter-redis/pom.xml](yudao-framework/yudao-spring-boot-starter-redis/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheProperties.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoCacheProperties.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoRedisAutoConfiguration.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/config/YudaoRedisAutoConfiguration.java)
- [yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/core/TimeoutRedisCacheManager.java](yudao-framework/yudao-spring-boot-starter-redis/src/main/java/cn/iocoder/yudao/framework/redis/core/TimeoutRedisCacheManager.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbAndRedisUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbAndRedisUnitTest.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseDbUnitTest.java)
- [yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseRedisUnitTest.java](yudao-framework/yudao-spring-boot-starter-test/src/main/java/cn/iocoder/yudao/framework/test/core/ut/BaseRedisUnitTest.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientRespVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientRespVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientSaveReqVO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/controller/admin/socail/vo/client/SocialClientSaveReqVO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/social/SocialClientDO.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/dal/dataobject/social/SocialClientDO.java)
- [yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/enums/social/SocialTypeEnum.java](yudao-module-system/src/main/java/cn/iocoder/yudao/module/system/enums/social/SocialTypeEnum.java)
- [yudao-server/pom.xml](yudao-server/pom.xml)
- [yudao-server/src/main/resources/application-dev.yaml](yudao-server/src/main/resources/application-dev.yaml)
- [yudao-server/src/main/resources/application-local.yaml](yudao-server/src/main/resources/application-local.yaml)
- [yudao-server/src/main/resources/application.yaml](yudao-server/src/main/resources/application.yaml)
- [yudao-server/src/test/java/cn/iocoder/yudao/ProjectReactor.java](yudao-server/src/test/java/cn/iocoder/yudao/ProjectReactor.java)

</details>



## Purpose and Scope

This document provides a high-level overview of the ruoyi-vue-pro system architecture, focusing on architectural patterns, module organization, and design principles. The system implements a **modular monolith** pattern where `yudao-server` acts as an executable Spring Boot container that selectively aggregates business modules.

**Key architectural characteristics:**
- Modular monolith with optional module selection.
- Centralized dependency management via Maven BOM.
- Layered framework with 20+ reusable starters.
- Multi-database support (MySQL, PostgreSQL, Oracle, DM8, etc.).
- Pluggable external integrations (payment, storage, messaging).

For detailed information about specific subsystems, refer to child pages in this section.

---

## Architecture Overview

The system implements a **modular monolith architecture** where `yudao-server` acts as an executable container that selectively includes business modules. This design optimizes compilation speed while maintaining deployment simplicity.

### System Composition

```mermaid
graph TB
    subgraph "yudao Root Project"
        ROOT["pom.xml<br/>(Parent POM)"]
        BOM["yudao-dependencies<br/>(BOM Module)"]
        FW["yudao-framework<br/>(Framework Layer)"]
        SERVER["yudao-server<br/>(Executable Container)"]
        
        subgraph "Core Modules (Always Active)"
            SYSTEM["yudao-module-system"]
            INFRA["yudao-module-infra"]
        end
        
        subgraph "Business Modules (Optional - Commented Out)"
            MEMBER["yudao-module-member"]
            BPM["yudao-module-bpm"]
            PAY["yudao-module-pay"]
            MALL["yudao-module-mall<br/>(product, promotion, trade, statistics)"]
            CRM["yudao-module-crm"]
            ERP["yudao-module-erp"]
            IOT["yudao-module-iot"]
            AI["yudao-module-ai"]
            MP["yudao-module-mp"]
            REPORT["yudao-module-report"]
        end
    end
    
    ROOT --> BOM
    ROOT --> FW
    ROOT --> SERVER
    ROOT --> SYSTEM
    ROOT --> INFRA
    
    SERVER --> SYSTEM
    SERVER --> INFRA
    SERVER -.->|"commented"| MEMBER
    SERVER -.->|"commented"| BPM
    SERVER -.->|"commented"| PAY
    SERVER -.->|"commented"| MALL
    SERVER -.->|"commented"| CRM
    SERVER -.->|"commented"| ERP
    SERVER -.->|"commented"| IOT
    SERVER -.->|"commented"| AI
    SERVER -.->|"commented"| MP
    SERVER -.->|"commented"| REPORT
    
    BOM -.->|"manages versions"| FW
    BOM -.->|"manages versions"| SYSTEM
    BOM -.->|"manages versions"| INFRA
```

**Sources:** [pom.xml:10-32](), [yudao-server/pom.xml:23-137]()

### Key Architectural Principles

| Principle | Implementation | Benefits |
|-----------|---------------|----------|
| **Modular Monolith** | Modules can be included/excluded via Maven dependencies | Flexible deployment, faster compilation |
| **Bill of Materials** | Centralized version management in `yudao-dependencies` | Consistent dependency versions across 120+ libraries |
| **Layered Framework** | `yudao-framework` provides cross-cutting concerns | Reusable infrastructure components |
| **Selective Compilation** | Business modules commented out by default | Reduced build time during development |
| **Multi-Database Support** | Abstraction layer supports 7+ databases | Database portability without code changes |

**Sources:** [yudao-dependencies/pom.xml:7-14](), [pom.xml:10-32](), [README.md:46-56]()

---

## Maven Project Structure

### Project Hierarchy

The project uses Maven's multi-module structure with a sophisticated dependency management strategy:

```mermaid
graph TB
    ROOT["Root POM<br/>cn.iocoder.boot:yudao<br/>revision: 2026.06-jdk8-SNAPSHOT"]
    
    subgraph "Dependency Management"
        BOM["yudao-dependencies<br/>(packaging: pom)<br/>Spring Boot 2.7.18<br/>MyBatis Plus 3.5.16<br/>Flowable 6.8.0<br/>Redisson 4.6.1<br/>120+ dependencies"]
    end
    
    subgraph "Framework Layer"
        FW_COMMON["yudao-common<br/>(Common Utilities)"]
        FW_SECURITY["yudao-spring-boot-starter-security<br/>(Token Auth)"]
        FW_WEB["yudao-spring-boot-starter-web<br/>(REST/Swagger)"]
        FW_MYBATIS["yudao-spring-boot-starter-mybatis<br/>(Dynamic Datasource)"]
        FW_REDIS["yudao-spring-boot-starter-redis<br/>(Cache/Lock)"]
        FW_MQ["yudao-spring-boot-starter-mq<br/>(Event/RabbitMQ/RocketMQ)"]
        FW_PROTECTION["yudao-spring-boot-starter-protection<br/>(Rate Limit/Idempotency)"]
    end
    
    subgraph "Application Module"
        SERVER["yudao-server<br/>(packaging: jar)<br/>Spring Boot Application"]
    end
    
    ROOT --> BOM
    ROOT --> FW_COMMON
    ROOT --> FW_SECURITY
    ROOT --> FW_WEB
    ROOT --> FW_MYBATIS
    ROOT --> FW_REDIS
    ROOT --> FW_MQ
    ROOT --> FW_PROTECTION
    ROOT --> SERVER
    
    BOM --> FW_COMMON
    BOM --> FW_SECURITY
    BOM --> FW_WEB
    BOM --> FW_MYBATIS
    
    SERVER --> FW_SECURITY
    SERVER --> FW_WEB
    SERVER --> FW_MYBATIS
    SERVER --> FW_REDIS
    SERVER --> FW_MQ
    SERVER --> FW_PROTECTION
```

**Sources:** [pom.xml:1-64](), [yudao-dependencies/pom.xml:7-92](), [yudao-server/pom.xml:1-152]()

### Version Management Strategy

The system uses the `flatten-maven-plugin` to manage a single version property across all modules:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **revision property** | `2026.06-jdk8-SNAPSHOT` | Single version property for all modules |
| **flatten-maven-plugin** | Version: `1.7.2` | Resolves `${revision}` placeholder before deployment |
| **Spring Boot BOM** | Version: `2.7.18` | Provides base Spring Boot dependency versions |
| **Spring Framework BOM** | Version: `5.3.39` | Overrides Spring Boot's Framework version for JDK8 |
| **Spring Security BOM** | Version: `5.8.16` | Overrides Spring Boot's Security version for JDK8 |

**Sources:** [pom.xml:39](), [pom.xml:118-142](), [yudao-dependencies/pom.xml:17-22](), [yudao-dependencies/pom.xml:97-124]()

### Annotation Processor Chain

The build process coordinates multiple annotation processors:

```mermaid
graph LR
    SOURCE["Java Source Code"] --> COMPILER["maven-compiler-plugin"]
    
    COMPILER --> SPRING_CONFIG["spring-boot-configuration-processor<br/>(Generate metadata)"]
    COMPILER --> LOMBOK["Lombok<br/>(Generate getters/setters)"]
    COMPILER --> LOMBOK_MAPSTRUCT["lombok-mapstruct-binding<br/>(Ensure compatibility)"]
    COMPILER --> MAPSTRUCT["MapStruct Processor<br/>(Generate converters)"]
    
    SPRING_CONFIG --> OUTPUT["Compiled Classes + Metadata"]
    LOMBOK --> OUTPUT
    LOMBOK_MAPSTRUCT --> OUTPUT
    MAPSTRUCT --> OUTPUT
```

**Sources:** [pom.xml:78-108](), [yudao-dependencies/pom.xml:58-59]()

---

## Module Architecture

### Module Selection Strategy

The `yudao-server/pom.xml` acts as a container. By default, only core modules are active, while business-specific modules are commented out to improve compilation speed:

| Module | Artifact ID | Status | Purpose |
|--------|------------|--------|---------|
| System | `yudao-module-system` | ✅ Active | User/Role/Menu/OAuth2/SSO |
| Infrastructure | `yudao-module-infra` | ✅ Active | Files/Jobs/Codegen/WebSocket |
| Member | `yudao-module-member` | ❌ Commented | Member management |
| BPM | `yudao-module-bpm` | ❌ Commented | Flowable workflow |
| Pay | `yudao-module-pay` | ❌ Commented | Alipay/WeChat payment |
| Mall | `yudao-module-product`, `yudao-module-promotion`, `yudao-module-trade` | ❌ Commented | E-commerce |
| CRM | `yudao-module-crm` | ❌ Commented | Customer relations |
| ERP | `yudao-module-erp` | ❌ Commented | Enterprise resource |
| IoT | `yudao-module-iot-biz` | ❌ Commented | Device management |
| AI | `yudao-module-ai` | ❌ Commented | LLM integration |

**Sources:** [yudao-server/pom.xml:24-137](), [pom.xml:14-32]()

### Framework Starters

The `yudao-framework` project provides reusable infrastructure components as Spring Boot Starters:

```mermaid
graph TB
    subgraph "yudao-framework Starters"
        COMMON["yudao-common<br/>BeanUtils, PageResult, ErrorCode"]
        
        subgraph "Web Layer"
            WEB["yudao-spring-boot-starter-web<br/>GlobalExceptionHandler<br/>ApiAccessLogFilter<br/>Swagger/Knife4j"]
            SECURITY["yudao-spring-boot-starter-security<br/>TokenAuthenticationFilter<br/>OAuth2TokenHandler"]
            WEBSOCKET["yudao-spring-boot-starter-websocket<br/>WebSocketMessageSender"]
        end
        
        subgraph "Data Layer"
            MYBATIS["yudao-spring-boot-starter-mybatis<br/>BaseMapperX<br/>DynamicDataSource<br/>TenantLineInnerInterceptor"]
            REDIS["yudao-spring-boot-starter-redis<br/>TimeoutRedisCacheManager<br/>RedissonConfig"]
        end
        
        subgraph "Integration Layer"
            MQ["yudao-spring-boot-starter-mq<br/>RabbitMQ/RocketMQ/Kafka"]
            JOB["yudao-spring-boot-starter-job<br/>QuartzAutoConfiguration"]
        end
        
        subgraph "Business Infrastructure"
            TENANT["yudao-spring-boot-starter-biz-tenant<br/>TenantContextHolder<br/>TenantDatabaseInterceptor"]
            DATA_PERMISSION["yudao-spring-boot-starter-biz-data-permission<br/>DataPermissionRule"]
        end
    end
    
    WEB --> COMMON
    SECURITY --> COMMON
    MYBATIS --> COMMON
    TENANT --> MYBATIS
    DATA_PERMISSION --> MYBATIS
```

**Sources:** [yudao-framework/pom.xml:12-31](), [yudao-framework/yudao-spring-boot-starter-mybatis/src/main/java/cn/iocoder/yudao/framework/mybatis/core/mapper/BaseMapperX.java:32](), [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:80]()

---

## Technology Stack Layers

### Presentation Layer

| Technology | Version | Purpose |
|-----------|---------|---------|
| Spring Boot | 2.7.18 | Core application framework |
| Spring MVC | 5.3.39 | RESTful API implementation |
| Swagger/Knife4j | 4.5.0 | API documentation at `/swagger-ui` |
| Spring Security | 5.8.16 | Authentication and Authorization |

**Sources:** [yudao-dependencies/pom.xml:20-25](), [yudao-server/src/main/resources/application.yaml:41-54]()

**Security and Multi-Tenancy Flow**

```mermaid
graph LR
    REQUEST["HTTP Request"] --> SECURITY_FILTER["SecurityFilterChain"]
    
    SECURITY_FILTER --> TOKEN_AUTH["TokenAuthenticationFilter"]
    TOKEN_AUTH --> TENANT_CONTEXT_FILTER["TenantContextWebFilter"]
    
    TENANT_CONTEXT_FILTER --> TENANT_CONTEXT["TenantContextHolder.setTenantId()"]
    TENANT_CONTEXT --> TENANT_SECURITY_FILTER["TenantSecurityWebFilter"]
    
    TENANT_SECURITY_FILTER --> CONTROLLER["@RestController"]
```

Key classes:
- `TenantContextWebFilter`: Extracts tenant ID from HTTP headers or parameters. [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:90]()
- `TenantContextHolder`: Thread-local storage for the current tenant ID. [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:131]()
- `TenantSecurityWebFilter`: Validates if the current tenant is active. [yudao-framework/yudao-spring-boot-starter-biz-tenant/src/main/java/cn/iocoder/yudao/framework/tenant/config/YudaoTenantAutoConfiguration.java:119]()

### Data Access Layer

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **ORM** | MyBatis Plus | 3.5.16 | Enhanced CRUD and Mapper capabilities |
| **Connection Pool** | Druid | 1.2.28 | Database connection management and monitoring |
| **Dynamic DS** | Dynamic Datasource | 4.5.0 | Multi-datasource routing (master/slave) |
| **Join Query** | MyBatis Plus Join | 1.5.7 | Type-safe join queries |
| **Cache** | Redis (Redisson) | 4.6.1 | Distributed caching and locking |

**Sources:** [yudao-dependencies/pom.xml:28-34](), [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml:73-92]()

### Multi-Database Support

The system supports a wide range of databases via JDBC drivers managed in the BOM:

| Database | Driver Artifact | Support |
|----------|----------------|---------|
| **MySQL** | `mysql-connector-j` | Primary support |
| **Oracle** | `ojdbc8` | Supported |
| **PostgreSQL** | `postgresql` | Supported |
| **SQL Server** | `mssql-jdbc` | Supported |
| **DM8** (达梦) | `DmJdbcDriver18` | Supported |
| **Kingbase** | `kingbase8` | Supported |
| **OpenGauss** | `opengauss-jdbc` | Supported |
| **TDengine** | `taos-jdbcdriver` | IoT time-series support |

**Sources:** [yudao-dependencies/pom.xml:35-38](), [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml:33-70]()

---

## Configuration Architecture

### Profile Strategy

The system uses Spring profiles to manage environment-specific settings:

| Profile | File | Purpose |
|---------|------|---------|
| **Default** | `application.yaml` | Base settings (Jackson, MyBatis, Flowable) |
| **local** | `application-local.yaml` | Local dev settings (127.0.0.1 DB/Redis) |
| **dev** | `application-dev.yaml` | Shared development environment settings |

**Sources:** [yudao-server/src/main/resources/application.yaml:5-6](), [yudao-server/src/main/resources/application-local.yaml:50-89](), [yudao-server/src/main/resources/application-dev.yaml:50-64]()

### Configuration Hierarchy

```mermaid
graph TB
    BASE["application.yaml<br/>(Global Defaults)"]
    
    subgraph "Environment Profiles"
        LOCAL["application-local.yaml<br/>(Local DB/Redis)"]
        DEV["application-dev.yaml<br/>(Remote DB/Redis)"]
    end
    
    BASE -->|active: local| LOCAL
    BASE -->|active: dev| DEV
    
    subgraph "Feature Configuration"
        QUARTZ["spring.quartz<br/>(Job Store: JDBC)"]
        REDIS["spring.redis<br/>(Host/Port)"]
        DATASOURCE["spring.datasource.dynamic<br/>(Master/Slave URLs)"]
    end
    
    LOCAL --> QUARTZ
    LOCAL --> REDIS
    LOCAL --> DATASOURCE
```

**Sources:** [yudao-server/src/main/resources/application-local.yaml:33-121](), [yudao-server/src/main/resources/application.yaml:66-82]()

---

## Build and Deployment

### Maven Build Lifecycle

The build process is managed by several key plugins in the root POM:

1.  **flatten-maven-plugin**: Resolves the `${revision}` property for CI/CD. [pom.xml:118-142]()
2.  **maven-compiler-plugin**: Handles the annotation processor chain (Lombok, MapStruct). [pom.xml:78-108]()
3.  **spring-boot-maven-plugin**: Packages the final executable JAR in the `yudao-server` module. [yudao-server/pom.xml:159-171]()

### Deployment Container

The `yudao-server` module produces a "Fat JAR" containing all dependencies.

- **Final Name**: `yudao-server.jar`. [yudao-server/pom.xml:156]()
- **Main Class**: Automatically detected by Spring Boot plugin.
- **Port**: Default `48080`. [yudao-server/src/main/resources/application-local.yaml:2]()

---

## Summary

The ruoyi-vue-pro architecture is designed for enterprise-grade scalability and flexibility. By utilizing a **Modular Monolith** pattern, it allows developers to start simple while maintaining a clear path toward microservices if needed. The heavy reliance on **Spring Boot Starters** in the `yudao-framework` layer ensures that cross-cutting concerns like multi-tenancy, security, and data auditing are handled consistently across all business modules.

For more details, see:
- [Modular Server Architecture](#2.1)
- [Maven Project Structure and Dependencies](#2.2)
- [Database Schema and Multi-Database Support](#2.3)
- [Configuration Management](#2.4)
- [Technology Stack and Integration Points](#2.5)

---

