<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 7 Frontend Architecture · fetched 2026-11-17 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/common/Editor.scss](packages/evershop/src/components/common/Editor.scss)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/lib/webpack/dev/createConfigClient.js](packages/evershop/src/lib/webpack/dev/createConfigClient.js)
- [packages/evershop/src/lib/webpack/loaders/AreaLoader.js](packages/evershop/src/lib/webpack/loaders/AreaLoader.js)
- [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts](packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts)
- [packages/evershop/src/lib/webpack/prod/createConfigClient.js](packages/evershop/src/lib/webpack/prod/createConfigClient.js)
- [packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss](packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss)
- [packages/evershop/src/modules/base/pages/admin/all/global.scss](packages/evershop/src/modules/base/pages/admin/all/global.scss)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/global.scss](packages/evershop/src/modules/base/pages/frontStore/all/global.scss)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js](packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



## Purpose and Scope

This page documents the React-based frontend architecture of Evershop, covering the component rendering system, state management via React Context providers, the dynamic Area-based component loading system, and the Webpack build pipeline. The frontend supports both **admin** and **frontstore** contexts with separate styling and component hierarchies.

For backend module architecture and data flow, see [Architecture](#2). For GraphQL API schemas and resolvers, see [GraphQL API Reference](#8). For specific UI components in individual modules, see [Core Modules](#4).

---

## Application Entry Points and Rendering

Evershop uses server-side rendering with React to deliver fully hydrated HTML. Each route has a designated entry component that establishes the provider hierarchy and renders the initial page structure.

### Frontstore Base Component

The frontstore entry point is [`Base.tsx`](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:1-348)() which sets up the provider hierarchy and renders the main layout:

```mermaid
graph TB
    subgraph "Base Component Hierarchy"
        Base["Base.tsx<br/>Entry Point"]
        CustomerProvider["CustomerProvider<br/>Auth & Addresses"]
        CartProvider["CartProvider<br/>Cart State"]
        LoadingBar["LoadingBar"]
        Header["Header"]
        Content["Area id='content'<br/>Page Content"]
        Footer["Footer"]
    end
    
    Base --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider --> LoadingBar
    CartProvider --> Header
    CartProvider --> Content
    CartProvider --> Footer
    
    style Base fill:#e1f5ff
    style CustomerProvider fill:#c8e6c9
    style CartProvider fill:#ffccbc
```

**Diagram: Frontstore Component Hierarchy**

The `Base` component establishes the nested provider pattern:

1. **CustomerProvider** wraps the entire application, providing authentication state and customer data
2. **CartProvider** is nested within, providing cart operations and state
3. **LoadingBar**, **Header**, **Content** (via `Area`), and **Footer** consume these contexts

**Key characteristics:**
- GraphQL query fetches initial `myCart` and `customer` data server-side ([Base.tsx:63-347]())
- Context providers receive hydration data via props ([Base.tsx:26-56]())
- The `Area` component with `id="content"` serves as the dynamic content placeholder ([Base.tsx:50]())

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

### Layout Export Pattern

Components declare their placement in the page hierarchy using a `layout` export:

```javascript
export const layout = {
  areaId: 'body',
  sortOrder: 1
};
```

This pattern is processed by the build system to generate the component tree ([Base.tsx:58-61]()).

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

---

## Build System and Code Splitting

The build pipeline uses Webpack with separate configurations for development and production, implementing a sophisticated code-splitting strategy to optimize bundle sizes.

### Webpack Configuration Architecture

```mermaid
graph TB
    subgraph "Build Pipeline"
        RouteDiscovery["Route Discovery<br/>getRoutes()"]
        ComponentScan["Component Scanning<br/>getAllRouteComponents()"]
        AreaLoader["AreaLoader.js<br/>Webpack Loader"]
        ClientConfig["createConfigClient.js<br/>Webpack Config"]
    end
    
    subgraph "Output Bundles"
        AdminVendor["admin-vendor.js<br/>Third-party libs"]
        FrontstoreVendor["frontstore-vendor.js<br/>Third-party libs"]
        AdminComponents["admin-components.js<br/>@components/admin"]
        FrontstoreComponents["frontstore-components.js<br/>@components/frontStore"]
        Common["common.js<br/>@components/common"]
        RouteSpecific["Route Bundles<br/>routeId/client/*.js"]
    end
    
    RouteDiscovery --> ComponentScan
    ComponentScan --> AreaLoader
    AreaLoader --> ClientConfig
    ClientConfig --> AdminVendor
    ClientConfig --> FrontstoreVendor
    ClientConfig --> AdminComponents
    ClientConfig --> FrontstoreComponents
    ClientConfig --> Common
    ClientConfig --> RouteSpecific
    
    style AreaLoader fill:#ff9800
    style ClientConfig fill:#e1f5ff
```

**Diagram: Build Pipeline and Bundle Generation**

### Code Splitting Strategy

The production build ([createConfigClient.js:109-247]()) implements five cache groups:

| Bundle Type | Test Pattern | Priority | Purpose |
|------------|--------------|----------|---------|
| `admin-vendor` | `node_modules` (admin routes) | 20 | Third-party dependencies for admin |
| `frontstore-vendor` | `node_modules` (frontstore routes) | 20 | Third-party dependencies for frontstore |
| `common` | `@components/common` | 15 | Shared components across all routes |
| `admin-components` | `@components/admin` | 10 | Admin-specific components |
| `frontstore-components` | `@components/frontStore` | 10 | Frontstore-specific components |

**Key exclusions:** The `@evershop/evershop` core package and extensions are excluded from vendor bundles to enable hot reloading during development ([createConfigClient.js:136-150]()).

**Sources:** `packages/evershop/src/lib/webpack/prod/createConfigClient.js`

### AreaLoader: Dynamic Component Registry

The `AreaLoader` ([AreaLoader.js:1-117]()) is a custom Webpack loader that generates a component registry by scanning all React components for `layout` exports:

```mermaid
graph LR
    subgraph "AreaLoader Process"
        ScanFiles["Scan Component Files"]
        ParseLayout["Parse 'layout' Export<br/>Regex Match"]
        GenerateImports["Generate Import Statements"]
        BuildRegistry["Build Component Registry"]
        InjectCode["Inject into Index.js"]
    end
    
    ScanFiles --> ParseLayout
    ParseLayout --> GenerateImports
    GenerateImports --> BuildRegistry
    BuildRegistry --> InjectCode
    
    style AreaLoader fill:#ff9800
```

**Diagram: AreaLoader Processing Flow**

The loader ([AreaLoader.js:11-54]()):
1. Reads each component file and extracts `layout` metadata via regex ([AreaLoader.js:19-21]())
2. Parses `areaId` and `sortOrder` from the layout object ([AreaLoader.js:28-29]())
3. Generates import statements with unique component keys ([AreaLoader.js:36]())
4. Builds a nested registry structure organized by route and area ([AreaLoader.js:38-45]())
5. Injects the registry into the client entry point ([AreaLoader.js:104-116]())

**Output structure:**
```javascript
const components = {
  [routeId]: {
    [areaId]: {
      [componentKey]: {
        id: 'componentKey',
        sortOrder: 10,
        component: { default: ComponentReference }
      }
    }
  }
};
```

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

### Tailwind CSS Processing

The build system processes Tailwind CSS differently for admin and frontstore contexts using the `Tailwindcss` plugin ([Tailwindcss.ts:15-136]()):

```mermaid
graph TB
    subgraph "Tailwind Processing"
        RouteAssets["Route CSS Assets"]
        JSContent["Collect Route JS<br/>for content scanning"]
        TailwindProcess["postcss + tailwindcss"]
        PrefixSelector["postcss-prefix-selector<br/>.admin or .frontStore"]
        CleanCSS["CleanCSS Minification"]
        Output["Optimized CSS Bundle"]
    end
    
    RouteAssets --> JSContent
    JSContent --> TailwindProcess
    TailwindProcess --> PrefixSelector
    PrefixSelector --> CleanCSS
    CleanCSS --> Output
    
    style TailwindProcess fill:#e1f5ff
```

**Diagram: Tailwind CSS Processing Pipeline**

**Key features:**
- **Context-aware configs:** Admin uses `tailwind.admin.config.js`, frontstore uses `tailwind.frontStore.config.js`
- **Prefix scoping:** CSS classes are prefixed with `.admin` or `.frontStore` to prevent conflicts ([createConfigClient.js:60-80]())
- **Content scanning:** Tailwind scans route-specific JavaScript bundles to include only used classes ([Tailwindcss.ts:116-124]())

**Sources:** 
- `packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts`
- `packages/evershop/src/lib/webpack/dev/createConfigClient.js`

---

## React Context State Management

Evershop uses React Context API for global state management, implementing three primary context providers that form a nested hierarchy.

### Provider Hierarchy and Data Flow

```mermaid
graph TB
    subgraph "Context Provider Hierarchy"
        AppContext["AppContext<br/>(implicit)"]
        CustomerProvider["CustomerProvider<br/>CustomerContext + CustomerDispatchContext"]
        CartProvider["CartProvider<br/>CartStateContext + CartDispatchContext"]
        CheckoutProvider["CheckoutProvider<br/>CheckoutContext + CheckoutDispatchContext<br/>(conditional)"]
    end
    
    subgraph "State Dependencies"
        CustomerState["Customer State<br/>- customer: Customer<br/>- isLoading: boolean"]
        CartState["Cart State<br/>- data: CartData<br/>- loading: boolean<br/>- loadingStates<br/>- syncStatus"]
        CheckoutState["Checkout State<br/>- orderPlaced: boolean<br/>- orderId: string<br/>- checkoutData<br/>- registeredPaymentComponents"]
    end
    
    AppContext --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider -.->|optional| CheckoutProvider
    
    CustomerProvider --> CustomerState
    CartProvider --> CartState
    CheckoutProvider --> CheckoutState
    
    CartState -.->|reads| CustomerState
    CheckoutState -.->|reads| CartState
    
    style CustomerProvider fill:#c8e6c9
    style CartProvider fill:#ffccbc
    style CheckoutProvider fill:#e1bee7
```

**Diagram: Context Provider Hierarchy and Dependencies**

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

### CustomerContext: Authentication and Profile

The `CustomerContext` ([CustomerContext.tsx:1-631]()) manages authentication state and customer profile data.

**State shape:**
```typescript
interface CustomerState {
  customer: Customer | undefined;  // undefined for guest users
  isLoading: boolean;
}

interface Customer {
  uuid: string;
  email: string;
  fullName: string;
  addresses: ExtendedCustomerAddress[];
  orders: Order[];
  addAddressApi: string;
}
```

**Dispatch methods:**
| Method | Purpose | API Endpoint |
|--------|---------|--------------|
| `login(data, redirectUrl)` | Authenticate customer | `loginAPI` prop |
| `register(data, loginIfSuccess, redirectUrl)` | Create account | `registerAPI` prop |
| `logout()` | End session | `logoutAPI` prop |
| `addAddress(addressData)` | Add customer address | `customer.addAddressApi` |
| `updateAddress(addressId, addressData)` | Modify address | `address.updateApi` |
| `deleteAddress(addressId)` | Remove address | `address.deleteApi` |

**Key features:**
- **Automatic sync:** After mutations, calls `appDispatch.fetchPageData()` to refresh customer data ([CustomerContext.tsx:369, 414, 489, 536, 578]())
- **Retry logic:** All API calls use exponential backoff retry ([CustomerContext.tsx:293-307]())
- **Effect-based updates:** `useEffect` syncs state when `initialCustomer` prop changes ([CustomerContext.tsx:324-332]())

**Usage example:**
```typescript
const { customer, isLoading } = useCustomer();
const { login, logout } = useCustomerDispatch();

// In a login form
await login({ email, password }, '/account');
```

**Sources:** `packages/evershop/src/components/frontStore/customer/CustomerContext.tsx`

### CartContext: Shopping Cart State

The `CartContext` ([CartContext.tsx:1-1312]()) provides comprehensive cart state management with granular loading states.

**State shape:**
```typescript
interface CartState {
  data: CartData;
  loading: boolean;  // Computed from loadingStates
  loadingStates: {
    addingItem: boolean;
    removingItem: string | null;  // Item ID being removed
    updatingItem: string | null;  // Item ID being updated
    addingPaymentMethod: boolean;
    addingShippingMethod: boolean;
    addingShippingAddress: boolean;
    addingBillingAddress: boolean;
    addingContactInfo: boolean;
    applyingCoupon: boolean;
    removingCoupon: boolean;
    fetchingShippingMethods: boolean;
  };
  syncStatus: {
    syncing: boolean;
    synced: boolean;
    trigger?: string;  // Reason for sync (CartSyncTrigger enum)
  };
}
```

**CartData structure** (extensible by third-party modules):
```typescript
interface CartData {
  uuid?: string;
  currency: string;
  items: CartItem[];
  totalQty: number;
  totalWeight: { value: number; unit: string };
  // Price breakdowns
  subTotal: Price;
  taxAmount: Price;
  discountAmount: Price;
  shippingFeeExclTax: Price;
  grandTotal: Price;
  // Methods and addresses
  shippingMethod?: string;
  paymentMethod?: string;
  shippingAddress?: CustomerAddressGraphql;
  billingAddress?: CustomerAddressGraphql;
  // API endpoints
  addItemApi: string;
  addPaymentMethodApi: string;
  addShippingMethodApi: string;
  checkoutApi: string;
  // Available methods
  availablePaymentMethods: { code: string; name: string }[];
  availableShippingMethods: { code: string; name: string; cost?: Price }[];
  // Extension point
  [extendedFields: string]: any;
}
```

**Dispatch methods:**
| Method | State Key | Sync Trigger |
|--------|-----------|--------------|
| `addItem(payload)` | `addingItem` | `CartSyncTrigger.ADD_ITEM` |
| `removeItem(itemId)` | `removingItem: itemId` | `CartSyncTrigger.REMOVE_ITEM` |
| `updateItem(itemId, payload)` | `updatingItem: itemId` | `CartSyncTrigger.UPDATE_ITEM` |
| `addPaymentMethod(code, name)` | `addingPaymentMethod` | `CartSyncTrigger.ADD_PAYMENT_METHOD` |
| `addShippingMethod(code, name)` | `addingShippingMethod` | `CartSyncTrigger.ADD_SHIPPING_METHOD` |
| `addShippingAddress(address)` | `addingShippingAddress` | `CartSyncTrigger.ADD_SHIPPING_ADDRESS` |
| `addBillingAddress(address)` | `addingBillingAddress` | `CartSyncTrigger.ADD_BILLING_ADDRESS` |
| `applyCoupon(code)` | `applyingCoupon` | `CartSyncTrigger.APPLY_COUPON` |
| `removeCoupon()` | `removingCoupon` | `CartSyncTrigger.REMOVE_COUPON` |
| `fetchAvailableShippingMethods(params)` | `fetchingShippingMethods` | N/A |

**Server sync mechanism:**
All mutation methods follow a consistent pattern ([CartContext.tsx:589-633]()):
1. Set specific loading state
2. Execute REST API call with retry logic
3. Call `syncCartWithServer(trigger)` to refetch via GraphQL
4. Clear loading state

**GraphQL integration:**
The context uses `urql` for GraphQL queries ([CartContext.tsx:476-498]()). The `myCart` query is defined in [`Base.tsx:63-161`]() and fetches comprehensive cart data including items, addresses, totals, and available methods.

**Sources:** `packages/evershop/src/components/frontStore/cart/CartContext.tsx`

### CheckoutContext: Order Placement

The `CheckoutContext` ([CheckoutContext.tsx:1-423]()) orchestrates the checkout flow and manages payment method rendering.

**State shape:**
```typescript
interface CheckoutState {
  orderPlaced: boolean;
  orderId?: string;
  loadingStates: {
    placingOrder: boolean;
  };
  allowGuestCheckout: boolean;
  checkoutData: CheckoutData;  // Accumulated form data
  registeredPaymentComponents: Record<string, PaymentMethodComponent>;
}
```

**CheckoutData accumulation:**
The context maintains a `checkoutData` object that components update as the user progresses through checkout:
```typescript
interface CheckoutData {
  shippingAddress?: Address;
  billingAddress?: Address;
  shippingMethod?: string;
  paymentMethod?: string;
  contactInfo?: { email: string };
  [customFields: string]: any;  // Extensions can add fields
}
```

**Dispatch methods:**
| Method | Purpose |
|--------|---------|
| `checkout()` | Submit all checkout data to `cart.checkoutApi` |
| `placeOrder()` | Legacy method for pre-filled cart data |
| `getPaymentMethods()` | Return available payment methods from cart |
| `getShippingMethods(params?)` | Fetch shipping methods (optionally by address) |
| `updateCheckoutData(data)` | Merge partial data into `checkoutData` |
| `registerPaymentComponent(code, component)` | Register payment UI components |

**Payment component registry:**
Payment methods (e.g., Stripe, PayPal) register custom UI components ([CheckoutContext.tsx:341-349]()):
```typescript
interface PaymentMethodComponent {
  nameRenderer: React.ComponentType<{ isSelected: boolean }>;
  formRenderer: React.ComponentType<{ isSelected: boolean }>;
  checkoutButtonRenderer: React.ComponentType<{ isSelected: boolean }>;
}
```

Example registration from PayPal integration ([Paypal.tsx:79-161]()):
```typescript
registerPaymentComponent('paypal', {
  nameRenderer: () => <div><span>PayPal</span><PaypalLogo /></div>,
  formRenderer: () => <div>You will be redirected to PayPal...</div>,
  checkoutButtonRenderer: () => <button onClick={checkout}>Pay with PayPal</button>
});
```

**React Hook Form integration:**
The context accepts an external `form` instance ([CheckoutContext.tsx:159]()) created with `react-hook-form`, enabling:
- Centralized validation across checkout steps
- Form state control via `enableForm()` / `disableForm()`
- Trigger validation before order placement ([CheckoutContext.tsx:283-288]())

**Sources:** 
- `packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx`
- `packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx`

---

## Area-Based Component System

The Area system enables dynamic, extensible component placement throughout the application. Components self-register with areas via `layout` exports, and the build system generates a component registry.

### Area Component and Registration

```mermaid
graph TB
    subgraph "Component Registration Flow"
        ComponentFile["Component File<br/>export const layout = {...}"]
        AreaLoader["AreaLoader Webpack Plugin"]
        Registry["Component Registry<br/>window.eContext.components"]
        AreaComponent["Area Component<br/>Renders registered components"]
    end
    
    subgraph "Runtime Rendering"
        RouteMatch["Route Match"]
        LookupComponents["Lookup components[routeId][areaId]"]
        SortComponents["Sort by sortOrder"]
        RenderComponents["Render Components"]
    end
    
    ComponentFile --> AreaLoader
    AreaLoader --> Registry
    Registry --> AreaComponent
    
    RouteMatch --> LookupComponents
    LookupComponents --> SortComponents
    SortComponents --> RenderComponents
    
    style AreaLoader fill:#ff9800
    style AreaComponent fill:#e1f5ff
```

**Diagram: Area Component Registration and Rendering**

**Component registration pattern:**
```typescript
// In any component file
export default function MyComponent() {
  return <div>Content</div>;
}

export const layout = {
  areaId: 'content',    // Target area
  sortOrder: 20         // Rendering order
};
```

**Build-time processing:**
The `AreaLoader` ([AreaLoader.js:84-116]()):
1. Scans all component files for `layout` exports
2. Generates a global `components` registry keyed by route and area
3. Injects the registry into the client bundle
4. Assigns to `Area.defaultProps.components`

**Runtime rendering:**
The `Area` component (from `@components/common/Area.js`) looks up registered components for the current route and area, sorts by `sortOrder`, and renders them in sequence.

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

### Widget Integration

Widgets are CMS-managed components that integrate with the Area system. The `WidgetManager` maintains a registry of widget types with their display components ([AreaLoader.js:56-82]()):

```typescript
interface Widget {
  type: string;                    // e.g., 'text_block', 'product_slider'
  component: string;               // Frontstore display component path
  settingComponent: string;        // Admin settings component path
  sortOrder?: number;
}
```

**Build integration:**
During the build, the AreaLoader includes widgets in the component registry under a special `'*'` area key ([AreaLoader.js:102]()), making them available for dynamic injection based on CMS configuration.

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

---

## Styling Architecture

Evershop implements context-scoped styling with Tailwind CSS and SCSS, ensuring admin and frontstore styles don't conflict.

### CSS Scoping Strategy

```mermaid
graph TB
    subgraph "Admin Styles"
        AdminGlobal["global.scss<br/>body.admin wrapper"]
        AdminTailwind["@tailwind directives<br/>prefixed with .admin"]
        AdminVars["CSS Variables<br/>--primary, --surface, etc."]
    end
    
    subgraph "Frontstore Styles"
        FrontstoreGlobal["global.scss<br/>body.frontStore wrapper"]
        FrontstoreTailwind["@tailwind directives<br/>prefixed with .frontStore"]
        FrontstoreVars["CSS Variables<br/>--primary, --interactive, etc."]
    end
    
    subgraph "PostCSS Processing"
        TailwindPlugin["tailwindcss plugin"]
        PrefixPlugin["postcss-prefix-selector"]
        Autoprefixer["autoprefixer"]
    end
    
    AdminGlobal --> TailwindPlugin
    FrontstoreGlobal --> TailwindPlugin
    TailwindPlugin --> PrefixPlugin
    PrefixPlugin --> Autoprefixer
    
    style PrefixPlugin fill:#ff9800
```

**Diagram: CSS Scoping and Processing**

**Global style files:**
- Admin: [`packages/evershop/src/modules/base/pages/admin/all/global.scss`](packages/evershop/src/modules/base/pages/admin/all/global.scss:1-451)()
- Frontstore: [`packages/evershop/src/modules/base/pages/frontStore/all/global.scss`](packages/evershop/src/modules/base/pages/frontStore/all/global.scss:1-586)()

**Context identification:**
Both files define `body.admin` and `body.frontStore` selectors with context-specific CSS variables ([global.scss:5-24]()).

**Tailwind prefix scoping:**
The `postcss-prefix-selector` plugin adds `.admin` or `.frontStore` prefixes to all Tailwind classes ([createConfigClient.js:60-80]()), except for `:root`, `html`, `body`, and `*` selectors.

**Form styling:**
Both contexts define extensive form field styles within `@layer base` ([global.scss:93-437]() for admin, [global.scss:231-573]() for frontstore), including:
- Input, select, textarea styling
- Checkbox and radio button styles
- react-select integration
- Error states and validation styling

**Sources:**
- `packages/evershop/src/modules/base/pages/admin/all/global.scss`
- `packages/evershop/src/modules/base/pages/frontStore/all/global.scss`
- `packages/evershop/src/lib/webpack/dev/createConfigClient.js`

### Tailwind Configuration

Separate Tailwind configs define theme tokens for each context:

**Frontstore theme** ([tailwind.frontStore.config.js:3-37]()):
```javascript
{
  colors: {
    primary: '#008060',
    interactive: '#2c6ecb',
    critical: '#fa4545',
    button: '#008060'
  }
}
```

**Admin theme:** Similar structure with potentially different values for admin-specific UI.

**Sources:** `packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js`

---

## Form Components and Validation

Evershop uses `react-hook-form` for form state management, with custom field components that integrate validation and styling.

### Form Architecture

```mermaid
graph TB
    subgraph "Form Component Hierarchy"
        FormComponent["Form Component<br/>useForm() hook"]
        FormContext["FormContext<br/>via FormProvider"]
        FieldComponents["Field Components<br/>InputField, SelectField, etc."]
        ValidationRules["Validation Rules<br/>required, pattern, custom"]
    end
    
    subgraph "Usage Example"
        LoginForm["LoginForm.tsx"]
        CustomerDispatch["useCustomerDispatch()"]
        SubmitHandler["onSubmit handler"]
    end
    
    FormComponent --> FormContext
    FormContext --> FieldComponents
    FieldComponents --> ValidationRules
    
    LoginForm --> FormComponent
    LoginForm --> CustomerDispatch
    LoginForm --> SubmitHandler
    
    style FormComponent fill:#e1f5ff
    style FieldComponents fill:#c8e6c9
```

**Diagram: Form Component Architecture**

### Custom Form Component

The `Form` component ([imported in LoginForm.tsx:3]()) wraps `react-hook-form`:
```typescript
<Form
  id="loginForm"
  method="POST"
  onSubmit={async (data) => {
    await login({ email: data.email, password: data.password }, redirectUrl);
  }}
  submitBtn={false}  // Optionally disable default submit button
>
  {/* Field components */}
</Form>
```

### Field Components with Validation

**InputField example** ([LoginForm.tsx:80-89]()):
```typescript
<InputField
  prefixIcon={<EnvelopeIcon className="h-5 w-5" />}
  name="email"
  label={_('Email')}
  placeholder={_('Email')}
  required
  validation={{
    required: _('Email is required')
  }}
/>
```

**PasswordField with toggle** ([LoginForm.tsx:97-107]()):
```typescript
<PasswordField
  prefixIcon={<LockClosedIcon className="h-5 w-5" />}
  name="password"
  label={_('Password')}
  placeholder={_('Password')}
  required
  showToggle  // Show/hide password button
  validation={{
    required: _('Password is required')
  }}
/>
```

### Address Form with Dynamic Fields

The `CustomerAddressForm` ([AddressForm.tsx:24-139]()) demonstrates field name prefixing for nested forms:

```typescript
<CustomerAddressForm
  areaId="checkoutBillingAddressForm"
  fieldNamePrefix="billingAddress"  // Generates fields like 'billingAddress.country'
  address={initialAddress}
/>
```

**Dynamic province selection** ([AddressForm.tsx:36-39, 122-127]()):
```typescript
const selectedCountry = watch('billingAddress.country');
const provinces = allowCountries.find(c => c.value === selectedCountry)?.provinces || [];

<ProvinceAndPostcode provinces={provinces} />
```

**Sources:**
- `packages/evershop/src/components/frontStore/customer/LoginForm.tsx`
- `packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx`
- `packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx`

---

## GraphQL Integration

The frontend uses `urql` for GraphQL queries and mutations, with query definitions co-located with components.

### Query Export Pattern

Components export GraphQL queries alongside their default export:

**Base.tsx query** ([Base.tsx:63-161]()):
```typescript
export const query = `
  query Query {
    myCart {
      ...ShoppingCart
      addItemApi
      items {
        ...ShoppingCartItem
        removeApi
        updateQtyApi
      }
    }
    customer: currentCustomer {
      email
      fullName
      addresses { ... }
      orders { ... }
    }
  }
`;

export const fragments = `
  fragment ShoppingCart on ShoppingCart { ... }
  fragment ShoppingCartItem on ShoppingCartItem { ... }
`;
```

**Query execution:**
Queries are executed server-side during SSR, and results are passed as props to components.

### urql Client Usage

For client-side queries, components use the `useQuery` hook ([Index.tsx:31-35]()):
```typescript
const [result] = useQuery({ query: CountriesQuery });
const { data, fetching, error } = result;
```

**Sources:**
- `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`
- `packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx`

---

## Key Frontend Patterns

### 1. Hydration from Server Props

Components receive initial data from GraphQL queries executed during SSR:
```typescript
export default function Base({ myCart, customer }: BaseProps) {
  return (
    <CustomerProvider initialCustomer={customer}>
      <CartProvider cart={myCart}>
        {/* ... */}
      </CartProvider>
    </CustomerProvider>
  );
}
```

### 2. Optimistic UI Updates

Cart operations update immediately while syncing with server:
```typescript
// Set loading state
dispatch({ type: 'SET_SPECIFIC_LOADING', payload: { operation: 'addingItem', loading: true } });
// API call
await fetch(addItemApi, { ... });
// Sync with GraphQL
await syncCartWithServer(CartSyncTrigger.ADD_ITEM);
```

### 3. Retry Logic

All API calls use exponential backoff ([CustomerContext.tsx:293-307]()):
```typescript
const retry = async (fn, retries = 3, delay = 1000) => {
  try {
    return await fn();
  } catch (error) {
    if (retries > 0) {
      await new Promise(resolve => setTimeout(resolve, delay));
      return retry(fn, retries - 1, delay * 2);
    }
    throw error;
  }
};
```

### 4. Extension Points

- **CartData extensibility:** `[extendedFields: string]: any` allows third-party fields
- **CheckoutData accumulation:** Custom checkout fields via `updateCheckoutData()`
- **Payment component registry:** `registerPaymentComponent()` for custom payment UIs
- **Area system:** Components register with any area ID via `layout` exports

**Sources:**
- `packages/evershop/src/components/frontStore/cart/CartContext.tsx`
- `packages/evershop/src/components/frontStore/customer/CustomerContext.tsx`
- `packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx`

---

