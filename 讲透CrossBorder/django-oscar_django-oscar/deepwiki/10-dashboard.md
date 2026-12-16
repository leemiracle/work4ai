<!-- source: DeepWiki mcp.deepwiki.com · repo django-oscar/django-oscar · page 10 Dashboard · fetched 2026-11-17 -->

# Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gulpfile.js/subtasks/copy.js](gulpfile.js/subtasks/copy.js)
- [src/oscar/apps/dashboard/apps.py](src/oscar/apps/dashboard/apps.py)
- [src/oscar/apps/dashboard/nav.py](src/oscar/apps/dashboard/nav.py)
- [src/oscar/apps/dashboard/views.py](src/oscar/apps/dashboard/views.py)
- [src/oscar/templates/oscar/base.html](src/oscar/templates/oscar/base.html)
- [src/oscar/templates/oscar/customer/order/order_list.html](src/oscar/templates/oscar/customer/order/order_list.html)
- [src/oscar/templates/oscar/dashboard/layout.html](src/oscar/templates/oscar/dashboard/layout.html)
- [src/oscar/templates/oscar/dashboard/login.html](src/oscar/templates/oscar/dashboard/login.html)
- [src/oscar/templates/oscar/layout.html](src/oscar/templates/oscar/layout.html)
- [tests/functional/dashboard/test_dashboard.py](tests/functional/dashboard/test_dashboard.py)
- [tests/integration/dashboard/test_nav.py](tests/integration/dashboard/test_nav.py)

</details>



The Oscar dashboard is the primary administrative interface for managing the e-commerce platform. Unlike the standard Django Admin, the Oscar dashboard is a custom-built, feature-rich management suite designed for both staff members and fulfillment partners. It provides specialized interfaces for catalogue management, order fulfillment, marketing promotions, and reporting.

The dashboard is built using a modular architecture where the main `dashboard` app acts as a container for several sub-apps, each responsible for a specific domain (e.g., `catalogue_dashboard`, `orders_dashboard`).

### Dashboard Structure and Permissions

The dashboard employs a tiered permission model. Access is generally controlled via the `dashboard_access` permission, which distinguishes between global staff and partner-linked users [src/oscar/apps/dashboard/apps.py:16-24]().

*   **Staff Users:** Have full access to all dashboard modules including reports, user management, and global site settings [src/oscar/apps/dashboard/views.py:39-42]().
*   **Partner Users:** Access is restricted to data associated with their specific `Partner` record. For example, a partner user only sees orders containing their products and stock alerts for their own stock records [src/oscar/apps/dashboard/views.py:122-133]().

#### Navigation and Routing
Navigation is dynamically generated based on the `OSCAR_DASHBOARD_NAVIGATION` setting and the `nav.py` menu system. Each node in the navigation tree can have an `access_fn` to determine visibility based on the current user's permissions [src/oscar/apps/dashboard/nav.py:14-50]().

**Dashboard Component Mapping**

| Code Entity | Role |
| :--- | :--- |
| `OscarDashboardConfig` | Base configuration class for dashboard sub-apps [src/oscar/core/application.py:1-20](). |
| `IndexView` | Provides the main dashboard landing page with statistical reports [src/oscar/apps/dashboard/views.py:29-49](). |
| `DashboardPermission` | Utility for defining and checking dashboard-specific permissions [src/oscar/apps/dashboard/apps.py:17-17](). |
| `nav.py` | Defines the `Node` class used to build the sidebar/top-nav hierarchy [src/oscar/apps/dashboard/nav.py:14-14](). |

For a deep dive into the underlying mechanics, see [Dashboard Architecture and Navigation](#10.1).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:9-67]()
- [src/oscar/apps/dashboard/views.py:29-178]()
- [src/oscar/apps/dashboard/nav.py:14-118]()

---

### Catalogue and Offer Management

The catalogue dashboard is the interface for the product information management (PIM) system. It allows administrators to manage the complex relationships between products, their classes, attributes, and categories.

The Offer dashboard provides a wizard-based interface for creating `ConditionalOffer` objects, managing `Range` definitions (sets of products eligible for discounts), and uploading bulk product files for offer targeting.

**Catalogue and Offer Entities**
```mermaid
graph TD
    subgraph "Catalogue Dashboard"
        ProductView["ProductListView"] --> ProductForm["ProductForm"]
        ProductForm --> Attr["ProductAttributes"]
        CatView["CategoryListView"] --> CatForm["CategoryForm"]
    end

    subgraph "Offer Dashboard"
        OfferWizard["OfferCreateWizard"] --> Cond["Condition"]
        OfferWizard --> Ben["Benefit"]
        RangeView["RangeListView"] --> RangeForm["RangeForm"]
    end

    ProductView -.->|Manages| Product["catalogue.Product"]
    OfferWizard -.->|Creates| Offer["offer.ConditionalOffer"]
```

For details on managing products and discounts, see [Catalogue and Offer Dashboard](#10.2).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:31-38]()
- [src/oscar/apps/dashboard/views.py:19-23]()

---

### Orders, Vouchers, and Users

The fulfillment and customer service aspects of the dashboard focus on order processing and user interaction. The `orders_dashboard` provides a comprehensive search and detail view for every order placed on the system, allowing staff to trigger status changes and shipping events.

*   **Orders:** Management of the `Order` lifecycle, including status updates (e.g., from "Ordered" to "Shipped") and address corrections [src/oscar/apps/dashboard/views.py:114-115]().
*   **Vouchers:** Creation of `Voucher` and `VoucherSet` instances, which are essentially "keys" that activate specific `ConditionalOffers`.
*   **Users:** View and manage customer accounts, including their order history and active alerts.
*   **Reports:** A reporting engine that generates CSV or HTML reports for sales, stock levels, and voucher usage.

**Order Fulfillment Flow**
```mermaid
sequenceDiagram
    participant U as Dashboard User
    participant OV as OrderListView
    participant OD as OrderDetailView
    participant OM as Order Model

    U->>OV: Search for Order
    OV->>U: Display Results
    U->>OD: Select Order
    OD->>OM: Fetch status_pipeline
    U->>OD: Trigger Status Change
    OD->>OM: set_status()
```

For details on fulfillment, customer management, and reporting, see [Orders, Vouchers, and Users Dashboard](#10.3).

**Sources:**
- [src/oscar/apps/dashboard/apps.py:33-40]()
- [src/oscar/apps/dashboard/views.py:162-172]()
- [src/oscar/templates/oscar/dashboard/layout.html:23-53]()

---

