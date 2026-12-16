<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 12 Security Features · fetched 2026-11-17 -->

# Security Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/authorize.php](upload/admin/controller/common/authorize.php)
- [upload/admin/controller/common/dashboard.php](upload/admin/controller/common/dashboard.php)
- [upload/admin/controller/common/security.php](upload/admin/controller/common/security.php)
- [upload/admin/controller/cron/gdpr.php](upload/admin/controller/cron/gdpr.php)
- [upload/admin/controller/mail/authorize.php](upload/admin/controller/mail/authorize.php)
- [upload/admin/controller/mail/gdpr.php](upload/admin/controller/mail/gdpr.php)
- [upload/admin/controller/startup/authorize.php](upload/admin/controller/startup/authorize.php)
- [upload/admin/controller/startup/login.php](upload/admin/controller/startup/login.php)
- [upload/admin/controller/startup/permission.php](upload/admin/controller/startup/permission.php)
- [upload/admin/language/en-gb/common/authorize.php](upload/admin/language/en-gb/common/authorize.php)
- [upload/admin/language/en-gb/common/security.php](upload/admin/language/en-gb/common/security.php)
- [upload/admin/language/en-gb/customer/gdpr.php](upload/admin/language/en-gb/customer/gdpr.php)
- [upload/admin/language/en-gb/mail/authorize.php](upload/admin/language/en-gb/mail/authorize.php)
- [upload/admin/language/en-gb/mail/authorize_reset.php](upload/admin/language/en-gb/mail/authorize_reset.php)
- [upload/admin/language/en-gb/mail/gdpr_approve.php](upload/admin/language/en-gb/mail/gdpr_approve.php)
- [upload/admin/language/en-gb/mail/gdpr_delete.php](upload/admin/language/en-gb/mail/gdpr_delete.php)
- [upload/admin/language/en-gb/mail/gdpr_deny.php](upload/admin/language/en-gb/mail/gdpr_deny.php)
- [upload/admin/language/en-gb/mail/gdpr_export.php](upload/admin/language/en-gb/mail/gdpr_export.php)
- [upload/admin/view/template/common/authorize.twig](upload/admin/view/template/common/authorize.twig)
- [upload/admin/view/template/common/authorize_reset.twig](upload/admin/view/template/common/authorize_reset.twig)
- [upload/admin/view/template/common/authorize_unlock.twig](upload/admin/view/template/common/authorize_unlock.twig)
- [upload/admin/view/template/common/dashboard.twig](upload/admin/view/template/common/dashboard.twig)
- [upload/admin/view/template/common/security.twig](upload/admin/view/template/common/security.twig)
- [upload/admin/view/template/common/security_list.twig](upload/admin/view/template/common/security_list.twig)
- [upload/admin/view/template/mail/authorize.twig](upload/admin/view/template/mail/authorize.twig)
- [upload/admin/view/template/mail/authorize_reset.twig](upload/admin/view/template/mail/authorize_reset.twig)
- [upload/admin/view/template/mail/gdpr_approve.twig](upload/admin/view/template/mail/gdpr_approve.twig)
- [upload/admin/view/template/mail/gdpr_delete.twig](upload/admin/view/template/mail/gdpr_delete.twig)
- [upload/admin/view/template/mail/gdpr_deny.twig](upload/admin/view/template/mail/gdpr_deny.twig)
- [upload/admin/view/template/mail/gdpr_export.twig](upload/admin/view/template/mail/gdpr_export.twig)
- [upload/catalog/controller/account/authorize.php](upload/catalog/controller/account/authorize.php)
- [upload/catalog/controller/information/gdpr.php](upload/catalog/controller/information/gdpr.php)
- [upload/catalog/controller/mail/authorize.php](upload/catalog/controller/mail/authorize.php)
- [upload/catalog/controller/startup/authorize.php](upload/catalog/controller/startup/authorize.php)
- [upload/catalog/language/en-gb/account/authorize.php](upload/catalog/language/en-gb/account/authorize.php)
- [upload/catalog/language/en-gb/information/contact.php](upload/catalog/language/en-gb/information/contact.php)
- [upload/catalog/language/en-gb/information/gdpr.php](upload/catalog/language/en-gb/information/gdpr.php)
- [upload/catalog/language/en-gb/mail/gdpr.php](upload/catalog/language/en-gb/mail/gdpr.php)
- [upload/catalog/model/account/gdpr.php](upload/catalog/model/account/gdpr.php)
- [upload/extension/opencart/admin/controller/dashboard/activity.php](upload/extension/opencart/admin/controller/dashboard/activity.php)
- [upload/extension/opencart/admin/controller/dashboard/chart.php](upload/extension/opencart/admin/controller/dashboard/chart.php)
- [upload/extension/opencart/admin/controller/dashboard/customer.php](upload/extension/opencart/admin/controller/dashboard/customer.php)
- [upload/extension/opencart/admin/controller/dashboard/map.php](upload/extension/opencart/admin/controller/dashboard/map.php)
- [upload/extension/opencart/admin/controller/dashboard/online.php](upload/extension/opencart/admin/controller/dashboard/online.php)
- [upload/extension/opencart/admin/controller/dashboard/order.php](upload/extension/opencart/admin/controller/dashboard/order.php)
- [upload/extension/opencart/admin/controller/dashboard/recent.php](upload/extension/opencart/admin/controller/dashboard/recent.php)
- [upload/extension/opencart/admin/controller/dashboard/sale.php](upload/extension/opencart/admin/controller/dashboard/sale.php)
- [upload/extension/opencart/admin/controller/fraud/ddos.php](upload/extension/opencart/admin/controller/fraud/ddos.php)
- [upload/extension/opencart/admin/controller/fraud/ip.php](upload/extension/opencart/admin/controller/fraud/ip.php)
- [upload/extension/opencart/admin/controller/payment/bank_transfer.php](upload/extension/opencart/admin/controller/payment/bank_transfer.php)
- [upload/extension/opencart/admin/controller/shipping/flat.php](upload/extension/opencart/admin/controller/shipping/flat.php)
- [upload/extension/opencart/admin/controller/shipping/free.php](upload/extension/opencart/admin/controller/shipping/free.php)
- [upload/extension/opencart/admin/controller/shipping/item.php](upload/extension/opencart/admin/controller/shipping/item.php)
- [upload/extension/opencart/admin/controller/shipping/pickup.php](upload/extension/opencart/admin/controller/shipping/pickup.php)
- [upload/extension/opencart/admin/controller/shipping/weight.php](upload/extension/opencart/admin/controller/shipping/weight.php)
- [upload/extension/opencart/admin/view/template/fraud/ip.twig](upload/extension/opencart/admin/view/template/fraud/ip.twig)
- [upload/extension/opencart/admin/view/template/fraud/ip_ip.twig](upload/extension/opencart/admin/view/template/fraud/ip_ip.twig)

</details>



This page provides a technical overview of the security mechanisms integrated into OpenCart. It covers the authorization system, two-factor authentication (2FA), CSRF protection, the security dashboard, GDPR compliance tools, and fraud prevention measures.

## 1. Authorization and Permission System

OpenCart employs a Role-Based Access Control (RBAC) system for the administrative interface. Permissions are managed via User Groups and enforced at the controller level during the routing process.

### Permission Enforcement Flow

The `Opencart\Admin\Controller\Startup\Permission` controller intercepts requests to ensure the authenticated user has rights to the requested route.

```mermaid
sequenceDiagram
    participant B as Browser
    participant R as Router
    participant S as Startup/Permission
    participant U as User Library
    participant C as Target Controller

    B->>R: Request route (e.g., "common/security")
    R->>S: before() hook
    S->>U: hasPermission("access", route)
    U-->>S: boolean
    alt Has Access
        S->>C: Dispatch Action
        C->>U: hasPermission("modify", route)
        U-->>C: boolean
        alt Has Modify
            C->>C: Execute logic
        else No Modify
            C-->>B: Error: error_permission
        end
    else No Access
        S-->>B: Redirect to "error/permission"
    end
```

Key files involved:
- **User Library**: `Opencart\System\Library\Cart\User` defines the core logic for `hasPermission()`.
- **Startup Guard**: `Opencart\Admin\Controller\Startup\Permission` handles the global check [upload/admin/controller/startup/permission.php:1]().
- **Modify Check**: Controllers manually check for "modify" permissions before state-changing operations [upload/admin/controller/common/security.php:123-125]().

Sources:
- [upload/admin/controller/startup/permission.php:6-30]()
- [upload/admin/controller/common/security.php:123-125]()

## 2. CSRF Protection via user_token

OpenCart protects the administrative interface from Cross-Site Request Forgery (CSRF) by appending a unique `user_token` to every URL and session-validated request.

### Implementation Details
1. **Token Generation**: Upon successful login, a random string is generated and stored in `$this->session->data['user_token']`.
2. **URL Persistence**: The `Url` library and controllers ensure the token is appended to all internal links.
3. **Validation**: The `Opencart\Admin\Controller\Startup\Login` controller verifies that the `user_token` in the GET/POST request matches the one stored in the session [upload/admin/controller/startup/login.php:54-56]().

Sources:
- [upload/admin/controller/startup/login.php:54-56]()

## 3. Two-Factor Authentication (2FA)

OpenCart supports Two-Factor Authentication for both administrative users and catalog customers. This is managed via the `authorize` controllers and can be configured in the global settings.

### 2FA Process (Admin/Catalog)
- **Trigger**: When a login attempt is detected from a new device or IP, the `startup/authorize` controller redirects the user to an authorization page.
- **Delivery**: A code is typically sent via email using the `mail/authorize` controllers [upload/admin/controller/mail/authorize.php:1]().
- **Validation**: The user must enter the code which is validated against the `customer_authorize` or `user_authorize` tables.

| Entity | Startup Controller | Mail Controller | Template |
| :--- | :--- | :--- | :--- |
| **Admin** | `startup/authorize` [upload/admin/controller/startup/authorize.php]() | `mail/authorize` [upload/admin/controller/mail/authorize.php]() | `common/authorize.twig` [upload/admin/view/template/common/authorize.twig]() |
| **Catalog** | `startup/authorize` [upload/catalog/controller/startup/authorize.php]() | `mail/authorize` [upload/catalog/controller/mail/authorize.php]() | `account/authorize.twig` |

### Admin 2FA Flow
```mermaid
graph TD
    A[Admin Login] --> B{New Device/IP?};
    B -- Yes --> C[Generate `admin_authorize` token];
    C --> D[Set `admin_authorize` cookie];
    D --> E[Redirect to `common/authorize`];
    E --> F[Generate 6-digit code];
    F --> G[Store code in session];
    G --> H[Email code via `mail/authorize`];
    H --> I[Display 2FA input form];
    I --> J[User enters code];
    J --> K[Submit to `common/authorize.save`];
    K --> L{Code matches session?};
    L -- No --> M[Increment attempt count];
    M --> N{Attempts > 2?};
    N -- Yes --> O[Redirect to `common/authorize.reset`];
    N -- No --> I;
    L -- Yes --> P[Reset attempt count];
    P --> Q[Mark token as authorized];
    Q --> R[Redirect to requested page];
    B -- No --> R;
```
Sources:
- [upload/admin/controller/common/authorize.php:10-24]()
- [upload/catalog/controller/account/authorize.php:10-20]()
- [upload/admin/controller/mail/authorize.php:8-15]()

## 4. Security Dashboard & Notifications

The Security Dashboard provides automated checks for common misconfigurations. It is triggered on the main admin dashboard via the `common/security` controller.

### Security Check Logic
The `getList()` method in `Opencart\Admin\Controller\Common\Security` performs the following checks:
- **Install Directory**: Checks if `DIR_OPENCART . 'install/'` still exists [upload/admin/controller/common/security.php:44-50]().
- **Storage Location**: Verifies if `DIR_STORAGE` is located outside the public web root [upload/admin/controller/common/security.php:53-75]().
- **Admin Rename**: Detects if the admin directory is still named `admin` [upload/admin/controller/common/security.php:87-93]().

```mermaid
graph TD
    A["Dashboard index()"] --> B["Security index()"]
    B --> C["getList()"]
    C --> D{"Install Dir?"}
    C --> E{"Storage in Web Root?"}
    C --> F{"Admin Dir default?"}
    D -- "Exists" --> G["Add to Warning List"]
    E -- "Yes" --> G
    F -- "Yes" --> G
    G --> H["Render common/security_list.twig"]
```

Sources:
- [upload/admin/controller/common/security.php:42-111]()
- [upload/admin/view/template/common/security_list.twig:1-20]()

## 5. GDPR Compliance Tools

OpenCart includes a suite of tools to handle General Data Protection Regulation (GDPR) requests, including data portability (export) and the "right to be forgotten" (deletion).

### GDPR Workflow
1. **Request**: Customers submit requests via the storefront [upload/catalog/controller/information/gdpr.php:1]().
2. **Approval**: Administrators manage these requests in **Customer > GDPR**.
3. **Execution**: 
    - **Export**: Generates a JSON/CSV of customer data and emails it via `Opencart\Admin\Controller\Mail\Gdpr.export` [upload/admin/controller/mail/gdpr.php:60-227]().
    - **Deletion**: Anonymizes or deletes the customer record and associated data (addresses, orders) after a configurable limit. This process is often handled by a cron job, as seen in `admin/controller/cron/gdpr.php` [upload/admin/controller/cron/gdpr.php]().

### GDPR Request Processing
```mermaid
graph TD
    C[Customer] -- "Submits GDPR Request" --> F[Frontend `information/gdpr.action`];
    F -- "Adds request to `oc_gdpr` table" --> DB[(Database)];
    DB -- "Admin views requests" --> A[Admin Panel `customer/gdpr`];
    A -- "Admin approves/denies" --> M[Mail Controller `mail/gdpr`];
    M -- "Sends email (export/approve/deny/remove)" --> E[Email Service];
    M -- "Updates `oc_gdpr` status" --> DB;
    subgraph Cron Job
        CR[Cron `cron/gdpr`] -- "Processes pending removal requests" --> DB;
        CR -- "Anonymizes/Deletes data" --> DB;
    end
```

Sources:
- [upload/catalog/controller/information/gdpr.php:1]
- [upload/admin/controller/mail/gdpr.php:60-227]()
- [upload/admin/controller/cron/gdpr.php]()
- [upload/catalog/model/account/gdpr.php]()

## 6. Fraud Detection and IP Management

OpenCart provides IP-based security and fraud detection through several mechanisms:
- **Login Attempts**: Limits failed login attempts per IP/account.
- **IP Blacklisting**: Administrators can ban specific IP addresses from accessing the store. This is often managed through extensions like `extension/opencart/admin/controller/fraud/ip.php` [upload/extension/opencart/admin/controller/fraud/ip.php]().
- **Customer Approval**: New accounts can be held for manual review via the `Customer Approval` system.

Sources:
- [upload/extension/opencart/admin/controller/fraud/ip.php]()

## 7. Storage and File Security

- **Storage Relocation**: The system allows moving the `DIR_STORAGE` directory (containing logs, cache, and uploads) outside the public `public_html` folder via an automated tool [upload/admin/controller/common/security.php:151-260](). The `common/security` controller provides an interface for this operation [upload/admin/controller/common/security.php:147-260]().
- **Upload Validation**: The `tool/upload` controller validates file extensions and MIME types for all customer uploads.

Sources:
- [upload/admin/controller/common/security.php:147-260]()

---

