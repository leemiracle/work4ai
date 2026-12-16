<!-- source: DeepWiki mcp.deepwiki.com · repo dreammis/social-auto-upload · page 4 Frontend Application · fetched 2026-11-19 -->

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sau_frontend/src/App.vue](sau_frontend/src/App.vue)
- [sau_frontend/src/api/index.js](sau_frontend/src/api/index.js)
- [sau_frontend/src/api/user.js](sau_frontend/src/api/user.js)
- [sau_frontend/src/assets/vue.svg](sau_frontend/src/assets/vue.svg)
- [sau_frontend/src/main.js](sau_frontend/src/main.js)
- [sau_frontend/src/router/index.js](sau_frontend/src/router/index.js)
- [sau_frontend/src/stores/account.js](sau_frontend/src/stores/account.js)
- [sau_frontend/src/stores/app.js](sau_frontend/src/stores/app.js)
- [sau_frontend/src/stores/index.js](sau_frontend/src/stores/index.js)
- [sau_frontend/src/stores/user.js](sau_frontend/src/stores/user.js)
- [sau_frontend/src/views/About.vue](sau_frontend/src/views/About.vue)
- [sau_frontend/src/views/Dashboard.vue](sau_frontend/src/views/Dashboard.vue)

</details>



## Purpose and Scope

This document provides a technical overview of the Vue.js 3 frontend application for the social-auto-upload system. The frontend is a single-page application (SPA) that provides a web-based interface for managing video uploads to multiple social media platforms, handling account authentication, and organizing video materials.

For information about the backend API that this frontend communicates with, see [Backend API (sau_backend.py)](#3). For details on specific views, see [PublishCenter View](#4.1), [AccountManagement View](#4.2), and [MaterialManagement View](#4.3). For build configuration details, see [Frontend Build Configuration](#4.4).

**Sources**: [sau_frontend/src/views/PublishCenter.vue:1-50](), [sau_frontend/src/views/AccountManagement.vue:1-50](), [sau_frontend/src/views/MaterialManagement.vue:1-50]()

---

## Architecture Overview

The frontend application follows a modern Vue.js 3 architecture with clear separation of concerns across presentation, state management, and data access layers. It uses `Element Plus` as the UI component library [sau_frontend/src/main.js:5-7]().

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main.js<br/>App Initialization"]
    end
    
    subgraph "Routing Layer"
        Router["router/index.js<br/>Vue Router"]
    end
    
    subgraph "View Components"
        Dashboard["Dashboard.vue<br/>Stats & Quick Actions"]
        PC["PublishCenter.vue<br/>Multi-tab Publishing"]
        AM["AccountManagement.vue<br/>Account CRUD + SSE Auth"]
        MM["MaterialManagement.vue<br/>Material Library"]
        About["About.vue<br/>Info Page"]
    end
    
    subgraph "State Management - Pinia"
        AccountStore["accountStore<br/>• accounts: Array<br/>• setAccounts()<br/>• updateAccount()"]
        AppStore["appStore<br/>• materials: Array<br/>• isAccountRefreshing: Boolean<br/>• setMaterials()"]
        UserStore["userStore<br/>• userInfo: Object<br/>• isLoggedIn: Boolean"]
    end
    
    subgraph "API Layer"
        AccountAPI["api/account.js<br/>accountApi object"]
        MaterialAPI["api/material.js<br/>materialApi object"]
        UserAPI["api/user.js<br/>userApi object"]
    end
    
    subgraph "HTTP Client"
        Request["utils/request.js<br/>http object<br/>Axios wrapper"]
    end
    
    Main --> Router
    Router --> Dashboard
    Router --> PC
    Router --> AM
    Router --> MM
    Router --> About
    
    Dashboard --> AccountStore
    Dashboard --> AppStore
    
    PC --> AccountStore
    PC --> AppStore
    PC --> MaterialAPI
    
    AM --> AccountStore
    AM --> AppStore
    AM --> AccountAPI
    
    MM --> AppStore
    MM --> MaterialAPI
    
    AccountAPI --> Request
    MaterialAPI --> Request
    UserAPI --> Request
```

**Sources**: [sau_frontend/src/main.js:1-20](), [sau_frontend/src/router/index.js:1-39](), [sau_frontend/src/stores/index.js:1-9](), [sau_frontend/src/api/index.js:1-9]()

---

## View Components

### Component Hierarchy and Responsibilities

The application consists of five main view components [sau_frontend/src/router/index.js:8-34]():

| Component | File | Primary Responsibility | Key Features |
|-----------|------|----------------------|--------------|
| Dashboard | `sau_frontend/src/views/Dashboard.vue` | System status overview | Account/Material stats, quick action cards |
| PublishCenter | `sau_frontend/src/views/PublishCenter.vue` | Video publishing workflow | Multi-tab interface, batch publishing, scheduling |
| AccountManagement | `sau_frontend/src/views/AccountManagement.vue` | Account lifecycle management | SSE-based QR login, cookie upload/download |
| MaterialManagement | `sau_frontend/src/views/MaterialManagement.vue` | Video material library | Upload progress tracking, preview, search |
| About | `sau_frontend/src/views/About.vue` | System information | Tech stack and supported platform listing |

**Sources**: [sau_frontend/src/router/index.js:1-39](), [sau_frontend/src/views/Dashboard.vue:1-125](), [sau_frontend/src/views/About.vue:1-53]()

### Dashboard Component Structure

The `Dashboard.vue` component provides a high-level summary of the system state, calculating statistics reactively from the Pinia stores [sau_frontend/src/views/Dashboard.vue:179-215]().

- **Account Statistics**: Calculates total, normal, and abnormal accounts based on `accountStore.accounts` [sau_frontend/src/views/Dashboard.vue:179-188]().
- **Platform Statistics**: Breaks down account counts by platform (Kuaishou, Douyin, etc.) [sau_frontend/src/views/Dashboard.vue:191-201]().
- **Recent Materials**: Displays the latest uploaded files from `appStore.materials` [sau_frontend/src/views/Dashboard.vue:128-156]().

**Sources**: [sau_frontend/src/views/Dashboard.vue:179-215]()

### PublishCenter, AccountManagement, and MaterialManagement
These core views handle the primary business logic of the application. 
- For details on the publishing workflow, see [PublishCenter View](#4.1).
- For details on account authentication and SSE, see [AccountManagement View](#4.2).
- For details on material handling and upload speed calculation, see [MaterialManagement View](#4.3).

---

## State Management with Pinia

The application uses Pinia for centralized state management, organized into three functional stores [sau_frontend/src/stores/index.js:1-9]().

### Account Store (`useAccountStore`)
Manages the global list of social media accounts and handles platform type mapping [sau_frontend/src/stores/account.js:4-62]().
- **State**: `accounts` array [sau_frontend/src/stores/account.js:6]().
- **Mapping**: `platformTypes` (1: 小红书, 2: 视频号, 3: 抖音, 4: 快手) [sau_frontend/src/stores/account.js:9-14]().
- **Actions**: `setAccounts`, `addAccount`, `updateAccount`, `deleteAccount` [sau_frontend/src/stores/account.js:17-47]().

### App Store (`useAppStore`)
Manages application-wide UI states and the material library [sau_frontend/src/stores/app.js:4-68]().
- **UI State**: `isFirstTimeAccountManagement`, `isAccountRefreshing` [sau_frontend/src/stores/app.js:6-12]().
- **Material State**: `materials` array [sau_frontend/src/stores/app.js:15]().
- **Actions**: `setMaterials`, `addMaterial`, `removeMaterial` [sau_frontend/src/stores/app.js:34-49]().

### User Store (`useUserStore`)
Reserved for future user authentication features [sau_frontend/src/stores/user.js:4-31]().

**Sources**: [sau_frontend/src/stores/account.js:1-62](), [sau_frontend/src/stores/app.js:1-68](), [sau_frontend/src/stores/user.js:1-31]()

---

## API Communication Layer

The API layer provides a clean abstraction over HTTP communication with the backend, using a unified export strategy in `api/index.js` [sau_frontend/src/api/index.js:1-9]().

### API Module Structure

| Module | File | Methods |
|-----------|------|---------|
| `accountApi` | `sau_frontend/src/api/account.js` | `getValidAccounts`, `getAccounts`, `addAccount`, `updateAccount`, `deleteAccount` |
| `materialApi` | `sau_frontend/src/api/material.js` | `getAllMaterials`, `uploadMaterial`, `deleteMaterial`, `getMaterialPreviewUrl` |
| `userApi` | `sau_frontend/src/api/user.js` | Reserved for user-specific operations |

**Sources**: [sau_frontend/src/api/account.js:1-29](), [sau_frontend/src/api/material.js:1-30](), [sau_frontend/src/api/user.js:1-5]()

### HTTP Client Implementation
The `utils/request.js` module provides an Axios wrapper with interceptors to handle the application's specific response format and authorization headers. For more details, see the [Backend API (sau_backend.py)](#3).

---

## Navigation and Layout

The application layout is defined in `App.vue`, using a sidebar-based navigation structure [sau_frontend/src/App.vue:1-58]().

### Sidebar Structure
The sidebar utilizes `el-menu` with the `router` property enabled to sync with Vue Router [sau_frontend/src/App.vue:10-39]().

- **Home (`/`)**: Navigates to `Dashboard.vue` [sau_frontend/src/App.vue:19-22]().
- **Account Management (`/account-management`)**: Navigates to `AccountManagement.vue` [sau_frontend/src/App.vue:23-26]().
- **Material Management (`/material-management`)**: Navigates to `MaterialManagement.vue` [sau_frontend/src/App.vue:27-30]().
- **Publish Center (`/publish-center`)**: Navigates to `PublishCenter.vue` [sau_frontend/src/App.vue:31-34]().

**Sources**: [sau_frontend/src/App.vue:1-58](), [sau_frontend/src/router/index.js:8-34]()

---

## Build Configuration and Environment

The frontend uses **Vite** for fast development and optimized production builds.

- **Development Proxy**: Configured in `vite.config.js` to route `/api` requests to the Flask backend at `http://localhost:5409` [sau_frontend/vite.config.js:17-23]().
- **Path Aliasing**: Uses `@` as an alias for the `src` directory [sau_frontend/vite.config.js:9-11]().
- **Environment Variables**: Managed via `.env.development` and `.env.production` files to toggle base URLs and mock modes [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]().

For detailed build and deployment steps, see [Frontend Build Configuration](#4.4).

**Sources**: [sau_frontend/vite.config.js:1-45](), [sau_frontend/.env.development:1-11](), [sau_frontend/.env.production:1-8]()

---

