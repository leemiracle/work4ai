<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 17 Development and Operations · fetched 2026-11-17 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sql/highgo/quartz.sql](sql/highgo/quartz.sql)
- [sql/highgo/ruoyi-vue-pro.sql](sql/highgo/ruoyi-vue-pro.sql)
- [sql/tools/README.md](sql/tools/README.md)
- [sql/tools/convertor.py](sql/tools/convertor.py)
- [sql/tools/docker-compose.yaml](sql/tools/docker-compose.yaml)
- [sql/tools/oracle/1_create_user.sql](sql/tools/oracle/1_create_user.sql)
- [sql/tools/oracle/2_create_schema.sh](sql/tools/oracle/2_create_schema.sh)
- [sql/tools/sqlserver/create_schema.sh](sql/tools/sqlserver/create_schema.sh)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo01/vo/Demo01ContactPageReqVO.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo01/vo/Demo01ContactPageReqVO.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/codegen/config/CodegenProperties.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/codegen/config/CodegenProperties.java)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java)
- [yudao-module-infra/src/main/resources/codegen/java/controller/controller.vm](yudao-module-infra/src/main/resources/codegen/java/controller/controller.vm)
- [yudao-module-infra/src/main/resources/codegen/java/dal/do.vm](yudao-module-infra/src/main/resources/codegen/java/dal/do.vm)
- [yudao-module-infra/src/main/resources/codegen/java/service/service.vm](yudao-module-infra/src/main/resources/codegen/java/service/service.vm)
- [yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm](yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/components/search-form.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/components/search-form.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/detail/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/detail/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/form/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/form/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_admin_uniapp/views/index.vue.vm)
- [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java](yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/detail/index](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/detail/index)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/form/index](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/form/index)
- [yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/search-form](yudao-module-infra/src/test/resources/codegen/vue3_admin_uniapp_one/vue/search-form)

</details>



This page documents the development, deployment, and operational monitoring tools and configurations in the RuoYi-Vue-Pro system. It covers environment-specific configurations, database setup for multiple platforms, monitoring integrations, and operational utilities that support both development and production deployments.

For specific subsystems:
- [Code Generation System](#17.1) — Detail the automatic code generation from database schema with template customization for Java backend and multiple Vue frontend frameworks
- [Multi-Database Support and Migration](#17.2) — Explain support for MySQL, PostgreSQL, Oracle, SQL Server, DM8, KingBase, OpenGauss with unified SQL scripts and conversion tools
- [Monitoring and Administration](#17.3) — Document Spring Boot Admin integration, Actuator endpoints, Druid monitoring, and SkyWalking tracing
- [Testing Utilities and Demo Mode](#17.4) — Explain the testing framework, mock data support, and demo mode for preventing write operations

---

## Configuration Architecture

The system uses Spring Boot's profile-based configuration to support different deployment environments. Configuration is organized hierarchically with a base configuration and environment-specific overrides.

### Configuration Profile Structure

```mermaid
graph TB
    BASE["application.yaml<br/>Base Configuration<br/>Port: 48080"]
    
    LOCAL["application-local.yaml<br/>Local Development<br/>Single MySQL Instance"]
    DEV["application-dev.yaml<br/>Development Server<br/>Shared Dev Database"]
    PROD["application-prod.yaml<br/>Production<br/>High Availability Setup"]
    
    BASE --> LOCAL
    BASE --> DEV
    BASE --> PROD
    
    LOCAL --> LOCAL_DB["MySQL 127.0.0.1:3306<br/>Username: root<br/>Password: 123456"]
    LOCAL --> LOCAL_REDIS["Redis 127.0.0.1:6379<br/>Database: 0"]
    
    DEV --> DEV_DB["MySQL 127.0.0.1:3306<br/>Shared Dev Instance"]
    DEV --> DEV_REDIS["Redis 400-infra.server.iocoder.cn:6379<br/>Database: 1"]
    
    LOCAL --> QUARTZ_OFF["Quartz: auto-startup=true"]
    DEV --> QUARTZ_ON["Quartz: auto-startup=true"]
    
    LOCAL --> CAPTCHA_OFF["Captcha: enable=false"]
    LOCAL --> DEMO_OFF["Demo Mode: false"]
    DEV --> DEMO_OFF2["Demo Mode: false"]
```

**Sources:** `yudao-server/src/main/resources/application.yaml`, `yudao-server/src/main/resources/application-local.yaml`, `yudao-server/src/main/resources/application-dev.yaml`

---

## Database Configuration

The system supports dynamic multi-datasource configuration through `dynamic-datasource-spring-boot-starter` and provides a robust migration toolset for heterogeneous databases.

### Multi-Database Support and Migration

The system includes a Python-based conversion tool `sql/tools/convertor.py` to translate MySQL schemas into other supported dialects.

```mermaid
graph LR
    MYSQL_SQL["sql/mysql/ruoyi-vue-pro.sql"]
    
    CONVERTOR["sql/tools/convertor.py<br/>(simple-ddl-parser)"]
    
    MYSQL_SQL --> CONVERTOR
    
    CONVERTOR --> PG["PostgreSQL<br/>sql/postgresql/"]
    CONVERTOR --> ORACLE["Oracle<br/>sql/oracle/"]
    CONVERTOR --> SQLSERVER["SQL Server<br/>sql/sqlserver/"]
    CONVERTOR --> DM8["DM8 (达梦)<br/>sql/dm/"]
    CONVERTOR --> KINGBASE["KingBase (人大金仓)<br/>sql/kingbase/"]
    CONVERTOR --> OPENGAUSS["OpenGauss<br/>sql/opengauss/"]
```

The conversion logic handles data type translation (e.g., `varchar` to `nvarchar`), primary key definitions, and comment extraction across different database engines [sql/tools/convertor.py:94-177](). For details, see [Multi-Database Support and Migration](#17.2).

**Sources:** [sql/tools/convertor.py:1-16](), [sql/tools/README.md:125-153]()

### Docker-Based Development Environments

To facilitate rapid development, the project provides a comprehensive `docker-compose.yaml` in `sql/tools` to spin up any supported database instance with pre-configured environment variables [sql/tools/docker-compose.yaml:12-148]().

| Service | Image | Default Port | Init Script |
|---------|-------|--------------|-------------|
| `mysql` | `mysql:8.0.33` | 3306 | `init.sql` |
| `postgres` | `postgres:14.2` | 5432 | `quartz.sql`, `ruoyi-vue-pro.sql` |
| `oracle` | `gvenzl/oracle-xe:18-slim` | 1521 | `1_create_user.sql` |
| `dm8` | `dm8_single` | 5236 | `/tmp/schema.sql` |

**Sources:** [sql/tools/docker-compose.yaml:1-148](), [sql/tools/README.md:7-113]()

---

## Code Generation System

The `CodegenEngine` is the core of the development acceleration suite. It uses Velocity templates to generate full-stack code (Java, Vue, SQL) from database metadata [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:61-99]().

### Template Architecture

The engine manages templates for multiple frontend and backend layers:

| Layer | Template Path | Output Path Example |
|-------|---------------|---------------------|
| **Backend (Java)** | `codegen/java/dal/do.vm` | `dal/dataobject/${table.businessName}/${table.className}DO.java` |
| **Backend (Java)** | `codegen/java/service/serviceImpl.vm` | `service/${table.businessName}/${table.className}ServiceImpl.java` |
| **Frontend (Vue 3)** | `codegen/vue3_admin_uniapp/views/index.vue.vm` | `views/${table.moduleName}/${table.businessName}/index.vue` |
| **Mobile (uni-app)** | `codegen/vue3_admin_uniapp/components/search-form.vue.vm` | Mobile search component |

For details, see [Code Generation System](#17.1).

**Sources:** [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngine.java:69-123](), [yudao-module-infra/src/main/resources/codegen/java/service/serviceImpl.vm:1-51]()

---

## Monitoring and Administration

The system integrates multiple monitoring tools to provide comprehensive observability.

### Monitoring Stack

```mermaid
graph TB
    subgraph "Infrastructure Monitoring"
        ADMIN["Spring Boot Admin<br/>AdminServerConfiguration"]
        ACTUATOR["Spring Boot Actuator<br/>/actuator"]
        DRUID["Druid Monitoring<br/>/druid"]
    end
    
    subgraph "Tracing"
        SKYWALKING["SkyWalking APM<br/>Distributed Tracing"]
    end
    
    ADMIN --> ACTUATOR
    ADMIN --> DRUID
```

The `AdminServerConfiguration` defines security filter chains for the monitoring dashboard, ensuring that endpoints like `/admin/**` are protected via `adminServerSecurityFilterChain` [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/monitor/config/AdminServerConfiguration.java:45-75]().

For details, see [Monitoring and Administration](#17.3).

**Sources:** [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/monitor/config/AdminServerConfiguration.java:18-43]()

---

## Testing Utilities and Demo Mode

The framework provides a standardized testing environment for developers.

### Automated Testing Support

The `CodegenEngineAbstractTest` class provides a base for unit testing the code generation logic, including "snapshot" assertion capabilities to compare generated code against expected outputs [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java:35-115]().

### Demo Mode

A `Demo Mode` is available to protect public demonstration instances. When active, it prevents sensitive write operations while allowing full read access. This is controlled via `CodegenProperties` and system-wide configurations.

For details, see [Testing Utilities and Demo Mode](#17.4).

**Sources:** [yudao-module-infra/src/test/java/cn/iocoder/yudao/module/infra/service/codegen/inner/CodegenEngineAbstractTest.java:91-100](), [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/framework/codegen/config/CodegenProperties.java:1-30]()

---

