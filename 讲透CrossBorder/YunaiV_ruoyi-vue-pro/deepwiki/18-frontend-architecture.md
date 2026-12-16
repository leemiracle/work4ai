<!-- source: DeepWiki mcp.deepwiki.com · repo YunaiV/ruoyi-vue-pro · page 18 Frontend Architecture · fetched 2026-11-17 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pom.xml](pom.xml)
- [yudao-dependencies/pom.xml](yudao-dependencies/pom.xml)
- [yudao-framework/pom.xml](yudao-framework/pom.xml)
- [yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml](yudao-framework/yudao-spring-boot-starter-mybatis/pom.xml)
- [yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo03/erp/Demo03StudentErpController.java](yudao-module-infra/src/main/java/cn/iocoder/yudao/module/infra/controller/admin/demo/demo03/erp/Demo03StudentErpController.java)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/form.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/form.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/form_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/form_sub_erp.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/form_sub_normal.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/form_sub_normal.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/list_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/general/views/modules/list_sub_erp.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/data.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/data.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/form.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/form.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/form_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/form_sub_erp.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/form_sub_normal.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/form_sub_normal.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/list_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/list_sub_erp.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/views/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/views/modules/list_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/general/views/modules/list_sub_erp.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/api/api.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/api/api.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/data.ts.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/data.ts.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/form.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/form.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/index.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/index.vue.vm)
- [yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/modules/list_sub_erp.vue.vm](yudao-module-infra/src/main/resources/codegen/vue3_vben5_ele/schema/views/modules/list_sub_erp.vue.vm)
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

This document describes the frontend architecture of the RuoYi-Vue-Pro system, covering the multiple frontend applications, their technology stacks, and integration patterns with the backend API services. This includes the admin management interfaces (Vue 2/3 and Vben5 versions), mobile applications (uni-app), and specialized UIs for data visualization.

For backend API implementation details, see [System Architecture](#2). For specific module functionalities, refer to the corresponding module pages (e.g., [System Module](#4), [Business Process Management (BPM)](#6), etc.).

---

## Frontend Application Landscape

The RuoYi-Vue-Pro project provides multiple frontend applications targeting different use cases and technology preferences. All applications communicate with the same backend server (`yudao-server`) through RESTful APIs.

```mermaid
graph TB
    subgraph "Admin Management UIs"
        VUE2["yudao-ui-admin-vue2<br/>Vue 2 + element-ui<br/>Legacy Admin Interface"]
        VUE3["yudao-ui-admin-vue3<br/>Vue 3 + element-plus<br/>Modern Admin Interface"]
        VBEN["yudao-ui-admin-vben<br/>Vue 3 + vben(ant-design-vue)<br/>Enterprise Admin Interface"]
        VBEN5["yudao-ui-admin-vben5<br/>Vue 3 + Vben5 + AntD/Element<br/>Next-Gen Enterprise UI"]
        ADMIN_UNI["yudao-ui-admin-uniapp<br/>uni-app<br/>Mobile Admin Interface"]
    end
    
    subgraph "User-Facing UIs"
        MALL_UNI["yudao-mall-uniapp<br/>uni-app<br/>Mall Mini-Program/App/H5"]
    end
    
    subgraph "Data Visualization"
        GOVIEW["yudao-ui-go-view<br/>Vue 3 + naive-ui<br/>Dashboard & Big Screen"]
    end
    
    subgraph "Backend API Server"
        SERVER["yudao-server:48080<br/>Spring Boot Application<br/>RESTful API Provider"]
    end
    
    VUE2 -->|"HTTP/REST"| SERVER
    VUE3 -->|"HTTP/REST"| SERVER
    VBEN -->|"HTTP/REST"| SERVER
    VBEN5 -->|"HTTP/REST"| SERVER
    ADMIN_UNI -->|"HTTP/REST"| SERVER
    MALL_UNI -->|"HTTP/REST"| SERVER
    GOVIEW -->|"HTTP/REST"| SERVER
```

**Sources:** [README.md:76-85](), [README.md:46-48](), [yudao-server/pom.xml:16-20]()

### Frontend Project Overview

| Project | Repository | Technology Stack | Purpose |
|---------|-----------|------------------|---------|
| `yudao-ui-admin-vue3` | yudaocode/yudao-ui-admin-vue3 | Vue 3 + element-plus + TypeScript | Modern admin interface with latest Vue ecosystem |
| `yudao-ui-admin-vben` | yudaocode/yudao-ui-admin-vben | Vue 3 + vben + ant-design-vue | Enterprise-grade admin with rich components |
| `yudao-ui-admin-vue2` | yudaocode/yudao-ui-admin-vue2 | Vue 2 + element-ui + JavaScript | Legacy admin interface for compatibility |
| `yudao-ui-admin-uniapp` | yudaocode/yudao-ui-admin-uniapp | uni-app + Vue 2 | Mobile admin for iOS/Android/H5/Mini-Programs |
| `yudao-mall-uniapp` | yudaocode/yudao-mall-uniapp | uni-app + Vue 3 | E-commerce mall for multiple platforms |
| `yudao-ui-go-view` | yudaocode/yudao-ui-go-view | Vue 3 + GoView + naive-ui | Data visualization and big screen dashboards |

**Sources:** [README.md:76-85](), [README.md:18-22]()

---

## Communication and Integration

### API Communication Pattern

All frontend applications follow a unified communication pattern using HTTP/REST protocols. The backend exposes a single unified API surface through `yudao-server` on port 48080 [yudao-server/src/main/resources/application-local.yaml:2]().

The backend organizes API endpoints into two main categories:
- `/admin-api/*`: Management operations for admin users.
- `/app-api/*`: User-facing operations for customers (e.g., Mall members).

**Sources:** [README.md:49](), [yudao-server/pom.xml:16-20]()

### Authentication and Authorization

The frontend applications use a token-based authentication system with Spring Security and OAuth2 on the backend [README.md:52]().

- **Token Storage**: Access tokens are typically stored in `localStorage` or `sessionStorage`.
- **RBAC Control**: Frontend UIs conditionally render elements based on permission strings (e.g., `system:user:create`) returned during the login flow or profile fetch.
- **Multi-Tenancy**: The frontend propagates the tenant context via HTTP headers (e.g., `tenant-id`) or domain-based detection [yudao-server/src/main/resources/application-local.yaml:56]().

**Sources:** [README.md:52-54](), [yudao-dependencies/pom.xml:21-22]()

---

## Code Generation Integration

The system includes a powerful code generator in `yudao-module-infra` that produces both backend and frontend code. It supports multiple frontend templates, including the latest Vben5 architectures.

### Frontend Template Structure (Vben5 Example)

The code generator creates standard CRUD views and API definitions. For Vben5, it generates:
- **Index View**: The main list page using `useVbenVxeGrid` [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:153]().
- **Form Component**: Modal-based forms for create/update operations [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:52]().
- **API Service**: Type-safe API call definitions [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:1-4]().
- **Data Schemas**: Column and form field definitions in `data.ts` [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:34]().

### Support for Complex Relations

The generator handles advanced UI patterns such as:
- **Tree Tables**: Using `treeConfig` for hierarchical data [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:199-207]().
- **Main-Sub (ERP) Tables**: Handling master-detail relationships where sub-tables are loaded based on the selected master row [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/list_sub_erp.vue.vm:171-181]().

**Sources:** [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/index.vue.vm:1-222](), [yudao-module-infra/src/main/resources/codegen/vue3_vben5_antd/schema/views/modules/list_sub_erp.vue.vm:1-182]()

---

## Detailed Frontend Applications

For deep technical details on specific frontend implementations, refer to the following child pages:

### [Admin UI Applications](#18.1)
Covers the architecture of the web-based management consoles:
- **Vue 3 + Element Plus**: The primary modern recommendation.
- **Vue 3 + Vben (Ant Design)**: Targeted at complex enterprise ERP/CRM scenarios.
- **Vben5 Integration**: Next-generation modular frontend supporting both Ant Design and Element Plus adapters.
- **Vue 2 Legacy**: Maintenance details for the original RuoYi-based UI.

### [WeChat and Mobile Integration](#18.2)
Covers mobile and social platform integration:
- **uni-app**: The cross-platform mobile solution for Mall and Admin.
- **WeChat Official Accounts**: Integration with `yudao-module-mp` for menu management and auto-replies.
- **WeChat Mini-Programs**: Authentication and payment flows for the e-commerce module.

**Sources:** [README.md:46-48](), [README.md:151-168]()

---

