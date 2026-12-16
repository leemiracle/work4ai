<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 2 Frontend (Web Application) · fetched 2026-11-17 -->

# Frontend (Web Application)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/AssetManifest.json](public/assets/AssetManifest.json)
- [public/assets/FontManifest.json](public/assets/FontManifest.json)
- [public/assets/LICENSE](public/assets/LICENSE)
- [public/assets/NOTICES](public/assets/NOTICES)
- [public/assets/assets/google_fonts/Roboto-Regular.ttf](public/assets/assets/google_fonts/Roboto-Regular.ttf)
- [public/assets/assets/images/google-icon.png](public/assets/assets/images/google-icon.png)
- [public/assets/assets/images/google_logo.png](public/assets/assets/images/google_logo.png)
- [public/assets/assets/images/logo.png](public/assets/assets/images/logo.png)
- [public/assets/assets/images/logo_dark.png](public/assets/assets/images/logo_dark.png)
- [public/assets/assets/images/logo_light.png](public/assets/assets/images/logo_light.png)
- [public/assets/fonts/MaterialIcons-Regular.otf](public/assets/fonts/MaterialIcons-Regular.otf)
- [public/assets/fonts/MaterialIcons-Regular.ttf](public/assets/fonts/MaterialIcons-Regular.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-brands-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-regular-400.ttf)
- [public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf](public/assets/packages/font_awesome_flutter/lib/fonts/fa-solid-900.ttf)
- [public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf](public/assets/packages/material_design_icons_flutter/lib/fonts/materialdesignicons-webfont.ttf)
- [public/assets/shaders/ink_sparkle.frag](public/assets/shaders/ink_sparkle.frag)
- [public/canvaskit/canvaskit.js](public/canvaskit/canvaskit.js)
- [public/canvaskit/canvaskit.wasm](public/canvaskit/canvaskit.wasm)
- [public/canvaskit/chromium/canvaskit.js](public/canvaskit/chromium/canvaskit.js)
- [public/canvaskit/chromium/canvaskit.wasm](public/canvaskit/chromium/canvaskit.wasm)
- [public/canvaskit/profiling/canvaskit.js](public/canvaskit/profiling/canvaskit.js)
- [public/canvaskit/profiling/canvaskit.wasm](public/canvaskit/profiling/canvaskit.wasm)
- [public/canvaskit/skwasm.js](public/canvaskit/skwasm.js)
- [public/canvaskit/skwasm.wasm](public/canvaskit/skwasm.wasm)
- [public/flutter.js](public/flutter.js)
- [public/flutter_service_worker.js](public/flutter_service_worker.js)
- [public/main.dart.js](public/main.dart.js)
- [public/main.dart.js.map](public/main.dart.js.map)
- [public/main.foss.dart.js](public/main.foss.dart.js)
- [public/main.foss.dart.js.map](public/main.foss.dart.js.map)
- [public/main.html.dart.js](public/main.html.dart.js)
- [public/main.last.dart.js](public/main.last.dart.js)
- [public/main.next.dart.js](public/main.next.dart.js)
- [public/main.profile.dart.js](public/main.profile.dart.js)
- [public/main.wasm.dart.js](public/main.wasm.dart.js)
- [public/manifest.json](public/manifest.json)
- [public/version.json](public/version.json)

</details>



This document provides a technical overview of Invoice Ninja's frontend web application architecture. The frontend is built with Flutter for web, enabling cross-platform compatibility while providing a responsive user interface for invoice management, client interactions, and payment processing.

For information on backend systems, please refer to [Backend Core](#3). For payment-specific implementation details, see [Payment System](#5).

## Overview

The Invoice Ninja frontend is a Flutter web application that serves as the primary user interface for the entire system. It handles rendering UI components, managing client-side state, processing user input, and communicating with backend services via API calls.

Key responsibilities include:
- Rendering the user interface and handling user interactions
- Managing client-side state and validation
- Connecting to the backend API for data persistence
- Enabling offline functionality through service worker caching
- Processing payments through various payment gateways
- Supporting responsive layouts for different device types

Sources: [public/flutter_service_worker.js:1-12](), [public/main.dart.js:1-10](), [public/version.json:1-1]()

## Flutter Web Architecture

The Flutter web application uses a combination of compiled Dart code (converted to JavaScript) and web-specific integration components to deliver a seamless user experience in the browser.

### Architecture Diagram
```mermaid
graph TD
    main_dart_js["main.dart.js"]
    service_worker["flutter_service_worker.js"]
    canvaskit["CanvasKit.wasm"]
    flutter_engine["Flutter Web Engine"]
    web_rendering["Web Rendering Pipeline"]
    browser_integration["Browser Integration"]
    assets["AssetManifest.json"]
    
    api_controllers["API Controllers"]
    auth["Authentication"]
    data_models["Data Models"]
    
    main_dart_js --- service_worker
    main_dart_js --- flutter_engine
    service_worker --- assets
    flutter_engine --- canvaskit
    flutter_engine --- web_rendering
    flutter_engine --- browser_integration
    flutter_engine --- assets
    
    browser_integration --- api_controllers
    api_controllers --- auth
    api_controllers --- data_models
```

Sources: [public/flutter_service_worker.js:1-478](), [public/main.dart.js:1-30](), [public/canvaskit/canvaskit.js:1-5](), [public/canvaskit/canvaskit.wasm:1-5]()

### Key Components

#### Compiled Application Code
- **main.dart.js**: The primary application entry point containing compiled Dart code. This file includes all UI components, business logic, state management, routing, and API client implementations.

#### Service Worker
- **flutter_service_worker.js**: Manages caching and offline capabilities for the application. It handles resource caching (lines 6-312), defines core files needed for startup (lines 315-317), and implements service worker lifecycle events (install, activate, fetch).

```javascript
// Core files that must be cached before service worker can start
const CORE = ["main.dart.js",
"assets/AssetManifest.bin.json",
"assets/FontManifest.json"];
```

#### Rendering Engine
- **CanvasKit**: A WebAssembly-based Skia graphics implementation used for high-fidelity rendering. This enables the application to maintain visual consistency across platforms.
- **Web Rendering Pipeline**: Handles DOM manipulation and rendering Flutter widgets to the browser.

#### Assets
- **AssetManifest.json**: Contains metadata about application assets including images, fonts, and other resources.
- **FontManifest.json**: Defines font resources used by the application.
- **MaterialIcons**: Icon fonts used throughout the UI.

Sources: [public/flutter_service_worker.js:313-318](), [public/assets/FontManifest.json:1-1](), [public/assets/AssetManifest.json:1-1]()

## Client-Side Payment Processing

Invoice Ninja includes a sophisticated client-side payment system that integrates with multiple payment gateways to process transactions.

### Payment System Architecture
```mermaid
graph TD
    payment_controller["PaymentController"]
    client_portal_ui["Client Portal UI"]
    payment_method_controller["PaymentMethodController"]
    
    base_driver["BaseDriver"]
    company_gateway["CompanyGateway"]
    payment_hash["PaymentHash"]
    payment_service["PaymentService"]
    
    stripe_driver["StripePaymentDriver"]
    authorize_driver["AuthorizePaymentDriver"]
    paypal_driver["PayPalExpressPaymentDriver"]
    other_drivers["Other Payment Drivers"]
    
    invoice_service["InvoiceService"]
    auto_bill_invoice["AutoBillInvoice"]
    mark_paid["MarkPaid"]
    add_gateway_fee["AddGatewayFee"]
    
    payment_controller --- base_driver
    payment_method_controller --- base_driver
    client_portal_ui --- payment_controller
    
    base_driver --- stripe_driver
    base_driver --- authorize_driver
    base_driver --- paypal_driver
    base_driver --- other_drivers
    
    base_driver --- payment_hash
    base_driver --- invoice_service
    base_driver --- company_gateway
    
    invoice_service --- auto_bill_invoice
    invoice_service --- mark_paid
    invoice_service --- add_gateway_fee
    
    stripe_driver --- payment_service
    authorize_driver --- payment_service
    paypal_driver --- payment_service
```

Sources: [public/flutter_service_worker.js:275-289]() (payment type images references)

### Payment Components

#### Payment Controllers
- **PaymentController**: Orchestrates the overall payment process, handling payment submission, validation, and response processing.
- **PaymentMethodController**: Manages different payment methods and their configurations.
- **Client Portal UI**: User interface components for payment entry and processing in the client portal.

#### Payment Gateway Integrations
The system includes drivers for multiple payment gateways:
- **StripePaymentDriver**: Integration with Stripe payments
- **AuthorizePaymentDriver**: Integration with Authorize.net
- **PayPalExpressPaymentDriver**: Integration with PayPal Express Checkout
- Other payment gateway drivers for different providers

#### Core Payment System
- **BaseDriver**: Abstract base class that defines the common interface for all payment drivers.
- **CompanyGateway**: Manages company-specific payment gateway configurations.
- **PaymentHash**: Stores and manages payment transaction data.
- **PaymentService**: Core service handling common payment functionality.

#### Invoice Services
- **InvoiceService**: Manages invoice-related operations during payment processing.
- **AutoBillInvoice**: Handles automatic billing for invoices.
- **MarkPaid**: Updates invoice status when payments are completed.
- **AddGatewayFee**: Manages the addition of gateway fees to transactions.

### Payment Workflow

The typical payment workflow consists of these steps:
1. Client selects a payment method in the UI
2. Frontend collects payment details through secure forms
3. Payment request is submitted to the appropriate payment gateway driver
4. Transaction is processed through the payment gateway
5. Response is received and processed
6. Invoice status is updated based on payment result
7. Client is presented with appropriate confirmation or error message

## Frontend-Backend Communication

The frontend communicates with backend systems through REST API calls, maintaining a clear separation of concerns between presentation and business logic.

### API Communication Pattern

1. **API Client**: The frontend includes centralized API client services that handle communication with backend endpoints.

2. **Authentication**: 
   - Token-based authentication is used to secure API requests
   - Authentication state is maintained client-side
   - Authentication tokens are included in API request headers

3. **Data Flow**:
   - Frontend sends HTTP requests to backend API controllers
   - Backend processes requests and returns JSON responses
   - Frontend deserializes JSON into model objects
   - UI is updated to reflect the latest data

4. **Error Handling**:
   - Network errors are caught and handled appropriately
   - API error responses include structured error data
   - User-friendly error messages are displayed

### API Structure

The frontend interacts with these primary API endpoints:
- Authentication (login, register, password reset)
- Company management
- Client management
- Invoice operations (create, read, update, delete)
- Quote and credit note management
- Payment processing
- Dashboard metrics

## Assets and Resources

The frontend includes various assets to support the user interface:

### Image Assets
- **Logo files**: Logo variations for dark and light themes
- **Payment type icons**: Visual representations of payment methods
- **Other UI assets**: Icons and graphics used throughout the interface

```
assets/images/payment_types/ach.png
assets/images/payment_types/amex.png
assets/images/payment_types/visa.png
assets/images/payment_types/mastercard.png
...
```

### Font Resources
- **Roboto**: Primary application font
- **MaterialIcons**: Icon font for standard material icons
- **Material Design Icons**: Extended icon set

Sources: [public/flutter_service_worker.js:273-291](), [public/assets/fonts/MaterialIcons-Regular.otf:1-5](), [public/assets/google_fonts/Roboto-Regular.ttf:1-1]()

## Offline Capabilities

The service worker implementation enables offline functionality:

- **Resource Caching**: Application resources are cached during initial load
- **Cache-First Strategy**: Requests try cache first, falling back to network
- **Background Sync**: Changes made offline can be synchronized when connectivity is restored
- **Cache Management**: Outdated caches are cleaned up during service worker activation

Sources: [public/flutter_service_worker.js:319-477]()

This architecture allows Invoice Ninja to function as a Progressive Web App (PWA), providing a better user experience in unstable network conditions.

---

