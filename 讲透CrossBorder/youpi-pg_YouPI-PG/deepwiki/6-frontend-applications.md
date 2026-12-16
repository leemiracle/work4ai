<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 6 Frontend Applications · fetched 2026-11-17 -->

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/index.js](apps/checkout-portal/src/index.js)

</details>



This page provides a high-level overview of the browser-facing applications and user interfaces within the YouPI-PG monorepo. The frontend suite consists of the checkout portal for consumer payments, the merchant admin dashboard for operations and store management, a reference demo store, a customer payment help portal, and an internal control center for process supervision. 

As a parent page, this section introduces each browser application and its core responsibilities. For detailed documentation on implementation, internal routing, and state management, refer to the child pages:
- Checkout Portal: see [Checkout Portal](#6.1)
- Merchant Admin Dashboard: see [Merchant Admin Dashboard](#6.2)
- Coin Wallet Demo Store: see [Coin Wallet Demo Store](#6.3)
- Control Center and Payment Help: see [Control Center and Payment Help](#6.4)

```mermaid
graph TD
    Client["Browser Client"] --> CheckoutPortal["CheckoutServer apps/checkout-portal/src/index.js"]
    Client --> AdminSPA["MerchantAdminApps apps/merchant-admin"]
    Client --> DemoStore["CoinWalletDemoStore apps/demo-store"]
    Client --> ControlCenter["ControlCenter apps/control-center"]
```
Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.1 Checkout Portal

The checkout portal (`apps/checkout-portal`) is the primary payment interface presented to end-users when completing a transaction. It handles the rendering of the payment page (`checkout.html`), dynamic QR code generation, real-time Server-Sent Events (SSE) for transaction state changes, and hosting of the universal client SDK bundles.

The server is initialized via `startCheckoutServer`, binding by default to port `7000` on the loopback interface (`127.0.0.1`), where it interfaces with local tunnel services and the core payment API [apps/checkout-portal/src/index.js:5-24](). For details on the payment flow, QR rendering, and SDK hosting, see [Checkout Portal](#6.1).

```mermaid
graph TD
    BrowserClient["BrowserClient"] --> CheckoutServerInstance["CheckoutServer apps/checkout-portal/src/index.js"]
    CheckoutServerInstance --> CheckoutAPI["PaymentApiApps apps/payment-api"]
```
Sources: `apps/checkout-portal/src/index.js:5-24`

---

## 6.2 Merchant Admin Dashboard

The Merchant Admin Dashboard is a single-page application (`admin.html`) designed for merchants and administrators to monitor live operations, configure store settings, manage developer credentials, and review security settings. It features a dedicated cashier dock, an authentication wrapper, and active SSE and polling pipelines to reflect transaction states instantly.

The dashboard communicates directly with administrative endpoints to supervise the payment queue, manage UPI accounts, handle Cash-on-Delivery (COD) orders, and oversee Gmail/WhatsApp integrations. For deeper technical specifics on views and polling logic, see [Merchant Admin Dashboard](#6.2).

```mermaid
graph TD
    AdminUser["AdminUser"] --> AdminDashboard["AdminSPA apps/merchant-admin/admin.html"]
    AdminDashboard --> AdminAPI["PaymentApiApps apps/payment-api"]
```
Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.3 Coin Wallet Demo Store

The Coin Wallet Demo Store serves as a fully functioning reference merchant integration within the ecosystem. It demonstrates product detail pages (PDP), five distinct payment outcome flows (including success, timeout, failure, and manual verification), and a webhook receiver endpoint to validate server-to-server notifications.

Developers use this reference store to test out-of-the-box integration behaviors, verify universal SDK data attributes, and observe end-to-end webhook validation without configuring a separate third-party e-commerce backend. For a complete review of the demo store implementation, see [Coin Wallet Demo Store](#6.3).

Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.4 Control Center and Payment Help

The Control Center is an internal management and process supervision dashboard operating on port `8090`. It gives operators the ability to start, stop, and restart individual backend services, stream live diagnostic logs, and oversee gateway health. 

Alongside the Control Center, the customer payment help portal provides end-users with troubleshooting tools, payment status lookups, and dispute resolution guides. For configuration and operational details, see [Control Center and Payment Help](#6.4).

```mermaid
graph TD
    Operator["OperatorUser"] --> ControlCenterSvc["ControlCenter apps/control-center"]
    ControlCenterSvc --> ProcessSupervisor["ProcessSupervisor scripts/"]
```
Sources: `apps/checkout-portal/src/index.js:5-24`

---

