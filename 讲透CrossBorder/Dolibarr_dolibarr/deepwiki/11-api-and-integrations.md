<!-- source: DeepWiki mcp.deepwiki.com · repo Dolibarr/dolibarr · page 11 API and Integrations · fetched 2026-11-17 -->

# API and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [htdocs/adherents/class/api_members.class.php](htdocs/adherents/class/api_members.class.php)
- [htdocs/adherents/class/api_memberstypes.class.php](htdocs/adherents/class/api_memberstypes.class.php)
- [htdocs/adherents/class/api_subscriptions.class.php](htdocs/adherents/class/api_subscriptions.class.php)
- [htdocs/admin/dav.php](htdocs/admin/dav.php)
- [htdocs/admin/system/modules.php](htdocs/admin/system/modules.php)
- [htdocs/admin/triggers.php](htdocs/admin/triggers.php)
- [htdocs/api/admin/index.php](htdocs/api/admin/index.php)
- [htdocs/api/class/api.class.php](htdocs/api/class/api.class.php)
- [htdocs/api/class/api_access.class.php](htdocs/api/class/api_access.class.php)
- [htdocs/api/class/api_login.class.php](htdocs/api/class/api_login.class.php)
- [htdocs/api/class/api_status.class.php](htdocs/api/class/api_status.class.php)
- [htdocs/api/index.php](htdocs/api/index.php)
- [htdocs/bom/class/api_boms.class.php](htdocs/bom/class/api_boms.class.php)
- [htdocs/categories/class/api_categories.class.php](htdocs/categories/class/api_categories.class.php)
- [htdocs/comm/action/class/api_agendaevents.class.php](htdocs/comm/action/class/api_agendaevents.class.php)
- [htdocs/comm/propal/class/api_proposals.class.php](htdocs/comm/propal/class/api_proposals.class.php)
- [htdocs/commande/class/api_orders.class.php](htdocs/commande/class/api_orders.class.php)
- [htdocs/compta/bank/class/api_bankaccounts.class.php](htdocs/compta/bank/class/api_bankaccounts.class.php)
- [htdocs/compta/facture/class/api_invoices.class.php](htdocs/compta/facture/class/api_invoices.class.php)
- [htdocs/contrat/class/api_contracts.class.php](htdocs/contrat/class/api_contracts.class.php)
- [htdocs/core/class/interfaces.class.php](htdocs/core/class/interfaces.class.php)
- [htdocs/core/lib/functions2.lib.php](htdocs/core/lib/functions2.lib.php)
- [htdocs/core/lib/ws.lib.php](htdocs/core/lib/ws.lib.php)
- [htdocs/core/modules/modDav.class.php](htdocs/core/modules/modDav.class.php)
- [htdocs/core/tpl/onlinepaymentlinks.tpl.php](htdocs/core/tpl/onlinepaymentlinks.tpl.php)
- [htdocs/dav/dav.class.php](htdocs/dav/dav.class.php)
- [htdocs/dav/dav.lib.php](htdocs/dav/dav.lib.php)
- [htdocs/dav/fileserver.php](htdocs/dav/fileserver.php)
- [htdocs/debugbar/class/autoloader.php](htdocs/debugbar/class/autoloader.php)
- [htdocs/don/class/api_donations.class.php](htdocs/don/class/api_donations.class.php)
- [htdocs/expedition/class/api_shipments.class.php](htdocs/expedition/class/api_shipments.class.php)
- [htdocs/expensereport/class/api_expensereports.class.php](htdocs/expensereport/class/api_expensereports.class.php)
- [htdocs/fichinter/class/api_interventions.class.php](htdocs/fichinter/class/api_interventions.class.php)
- [htdocs/fourn/class/api_supplier_invoices.class.php](htdocs/fourn/class/api_supplier_invoices.class.php)
- [htdocs/fourn/class/api_supplier_orders.class.php](htdocs/fourn/class/api_supplier_orders.class.php)
- [htdocs/holiday/class/api_holidays.class.php](htdocs/holiday/class/api_holidays.class.php)
- [htdocs/modulebuilder/template/class/api_mymodule.class.php](htdocs/modulebuilder/template/class/api_mymodule.class.php)
- [htdocs/mrp/class/api_mos.class.php](htdocs/mrp/class/api_mos.class.php)
- [htdocs/multicurrency/class/api_multicurrencies.class.php](htdocs/multicurrency/class/api_multicurrencies.class.php)
- [htdocs/partnership/class/api_partnerships.class.php](htdocs/partnership/class/api_partnerships.class.php)
- [htdocs/product/admin/price_rules.php](htdocs/product/admin/price_rules.php)
- [htdocs/product/class/api_products.class.php](htdocs/product/class/api_products.class.php)
- [htdocs/projet/class/api_projects.class.php](htdocs/projet/class/api_projects.class.php)
- [htdocs/projet/class/api_tasks.class.php](htdocs/projet/class/api_tasks.class.php)
- [htdocs/reception/class/api_receptions.class.php](htdocs/reception/class/api_receptions.class.php)
- [htdocs/societe/class/api_contacts.class.php](htdocs/societe/class/api_contacts.class.php)
- [htdocs/societe/class/api_thirdparties.class.php](htdocs/societe/class/api_thirdparties.class.php)
- [htdocs/supplier_proposal/class/api_supplier_proposals.class.php](htdocs/supplier_proposal/class/api_supplier_proposals.class.php)
- [htdocs/ticket/class/api_tickets.class.php](htdocs/ticket/class/api_tickets.class.php)
- [htdocs/user/class/api_users.class.php](htdocs/user/class/api_users.class.php)
- [htdocs/webservices/admin/index.php](htdocs/webservices/admin/index.php)

</details>



Dolibarr provides a comprehensive suite of external-facing interfaces to facilitate integration with third-party ecosystems, mobile applications, and automated workflows. The primary modern interface is the **REST API**, supplemented by specialized **Payment Gateways**, and legacy or protocol-specific services like **SOAP** and **WebDAV**.

### Architecture Overview

The integration layer acts as a wrapper around the [CommonObject Architecture](#3.1). Most API endpoints instantiate a core class (e.g., `Societe`, `Facture`, `Product`) and map HTTP methods to the corresponding CRUD operations in the business logic layer.

#### Integration Landscape
```mermaid
graph TD
    subgraph "External Clients"
        A["Mobile/Web Apps"]
        B["Zapier/n8n"]
        C["Payment Providers"]
    end

    subgraph "Dolibarr Integration Layer"
        D["htdocs/api/index.php (REST)"]
        E["htdocs/webservices/ (SOAP)"]
        F["htdocs/dav/ (WebDAV)"]
        G["htdocs/core/lib/payments.lib.php"]
    end

    subgraph "Core Business Logic"
        H["CommonObject"]
        I["DoliDB"]
    end

    A --> D
    B --> D
    C --> G
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I
```
Sources: [htdocs/api/index.php:27-28](), [htdocs/api/class/api.class.php:32-42](), [htdocs/core/lib/functions2.lib.php:84-90]()

---

### REST API

The REST API is the recommended interface for all new integrations. It is built on the **Restler** framework and provides a Swagger-based explorer for interactive documentation.

*   **Entry Point**: All requests are routed through `htdocs/api/index.php`, which initializes the `Restler` engine and loads resource-specific classes [htdocs/api/index.php:1-130]().
*   **Base Class**: Every API resource inherits from `DolibarrApi`, providing standard methods for data cleaning (`_cleanObjectDatas`) and property filtering (`_filterObjectProperties`) [htdocs/api/class/api.class.php:32-156]().
*   **Authentication**: Managed via `DolibarrApiAccess`, requiring a `DOLAPIKEY` provided in the HTTP header [htdocs/api/index.php:58-60]().

| Resource | API Class | Core Class |
| :--- | :--- | :--- |
| Third Parties | `Thirdparties` [htdocs/societe/class/api_thirdparties.class.php:37]() | `Societe` |
| Invoices | `Invoices` [htdocs/compta/facture/class/api_invoices.class.php:36]() | `Facture` |
| Products | `Products` [htdocs/product/class/api_products.class.php:41]() | `Product` |
| Orders | `Orders` [htdocs/commande/class/api_orders.class.php:33]() | `Commande` |

For details, see [REST API](#11.1).

---

### Payment Gateways

Dolibarr integrates with global payment providers to allow customers to pay invoices or orders online.

*   **Core Logic**: The system uses `htdocs/core/lib/payments.lib.php` to generate secure payment URLs [htdocs/compta/facture/class/api_invoices.class.php:187-188]().
*   **Workflow**: When a payment is initiated, the system redirects to `newpayment.php`, which handles the handoff to providers like **Stripe**, **PayPal**, or **Paybox**.
*   **Online Signature**: Integration with signature providers allows for the legal validation of proposals and contracts before payment.

For details, see [Payment Gateways](#11.2).

---

### Web Portal and External Access

Beyond standard APIs, Dolibarr provides specialized access methods for different protocols and automation needs.

*   **WebPortal Module**: A self-service interface for customers and suppliers to view their own documents (invoices, orders) without full ERP access.
*   **WebDAV**: Implemented via `htdocs/core/modules/modDav.class.php`, allowing users to mount the Dolibarr document repository as a network drive [htdocs/admin/dav.php:1-20]().
*   **SOAP Web Services**: Legacy XML-based services located in `htdocs/webservices/`, maintained for backward compatibility.
*   **Webhooks**: A trigger-based system that can send outgoing HTTP POST requests to external services (like Zapier) when events occur within the ERP [htdocs/core/class/interfaces.class.php:1-50]().

For details, see [Web Portal and External Access](#11.3).

---

### Code Mapping: API Resource Resolution

The following diagram shows how a natural language request (e.g., "Get Invoice #123") maps to specific code entities within the integration layer.

```mermaid
sequenceDiagram
    participant Client as "REST Client"
    participant Router as "htdocs/api/index.php"
    participant API as "Invoices (api_invoices.class.php)"
    participant Core as "Facture (facture.class.php)"
    participant DB as "DoliDB (llx_facture)"

    Client->>Router: GET /api/index.php/invoices/123
    Router->>API: instantiate Invoices()
    API->>API: call get(123)
    API->>Core: call fetch(123)
    Core->>DB: SELECT * FROM llx_facture WHERE rowid = 123
    DB-->>Core: row data
    Core-->>API: Facture object
    API->>API: call _cleanObjectDatas()
    API-->>Client: JSON Response
```
Sources: [htdocs/api/index.php:126-170](), [htdocs/compta/facture/class/api_invoices.class.php:59-91](), [htdocs/api/class/api.class.php:198-210]()

### Key Integration Files

| File Path | Role |
| :--- | :--- |
| `htdocs/api/index.php` | Main entry point for all RESTful requests. |
| `htdocs/api/class/api.class.php` | Base logic for all REST API endpoints. |
| `htdocs/api/class/api_access.class.php` | Handles API security and token validation. |
| `htdocs/core/lib/payments.lib.php` | Utility functions for external payment links. |
| `htdocs/dav/fileserver.php` | Entry point for WebDAV file access. |

Sources: [htdocs/api/index.php:1-50](), [htdocs/api/class/api.class.php:32-40](), [htdocs/compta/facture/class/api_invoices.class.php:187-189]()

---

