<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Checkout Flow and GraphQL API · fetched 2026-11-17 -->

# Checkout Flow and GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



## Purpose and Scope

This document describes the checkout flow architecture and GraphQL API in Evershop. It covers the cart and checkout GraphQL schema, the React Context-based state management, the multi-step checkout process, and how payment methods integrate with the checkout flow.

For information about the Cart DataObject pattern and field resolution engine, see [Cart Service and DataObject Pattern](#4.2.1). For details on cart field calculations including taxes and discounts, see [Cart Field Resolution](#4.2.2). For coupon validation and discount calculators, see [Promotion System](#4.2.4).

---

## GraphQL Schema Overview

The checkout system exposes cart data through a GraphQL API defined in the `Cart.graphql` schema. The schema uses interfaces to allow both `Cart` and `Order` types to implement the same `ShoppingCart` interface.

### Core Types

| Type | Purpose | Key Fields |
|------|---------|------------|
| `ShoppingCart` (interface) | Common cart/order structure | `uuid`, `currency`, `items`, `grandTotal`, `taxAmount`, `discountAmount` |
| `Cart` (implements `ShoppingCart`) | Active shopping cart | `cartId`, `addItemApi`, `checkoutApi`, `availablePaymentMethods`, `availableShippingMethods` |
| `CartItem` (implements `ShoppingCartItem`) | Cart line item | `cartItemId`, `productId`, `qty`, `finalPrice`, `taxAmount`, `removeApi`, `updateQtyApi` |
| `CartAddress` (implements `Address`) | Cart shipping/billing address | `fullName`, `country`, `province`, `city`, `postcode` |

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-199]()

### GraphQL Queries

The schema defines two primary queries:

```graphql
extend type Query {
  cart(id: String!): Cart
  myCart: Cart
}
```

- **`cart(id: String!)`** - Fetch a cart by UUID (typically for order confirmation pages)
- **`myCart`** - Fetch the current user's active cart based on session cookie

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:195-198]()

---

## Cart GraphQL Query Structure

The following diagram shows the complete GraphQL query structure used by the frontend to fetch cart data:

```mermaid
graph TB
    Query["Query.myCart"]
    Cart["Cart Object"]
    
    subgraph "Cart Scalar Fields"
        ScalarFields["uuid<br/>currency<br/>customerId<br/>customerEmail<br/>coupon<br/>status<br/>noShippingRequired<br/>shippingMethod<br/>paymentMethod<br/>shippingNote"]
    end
    
    subgraph "Cart Price Fields"
        PriceFields["subTotal<br/>subTotalInclTax<br/>subTotalWithDiscount<br/>grandTotal<br/>taxAmount<br/>discountAmount<br/>shippingFeeExclTax<br/>shippingFeeInclTax"]
    end
    
    subgraph "Cart Items"
        Items["items[]"]
        ItemFields["cartItemId<br/>uuid<br/>productId<br/>productSku<br/>productName<br/>qty<br/>finalPrice<br/>taxAmount<br/>discountAmount<br/>lineTotal<br/>removeApi<br/>updateQtyApi<br/>errors[]"]
    end
    
    subgraph "Addresses"
        ShippingAddr["shippingAddress"]
        BillingAddr["billingAddress"]
        AddrFields["fullName<br/>telephone<br/>address1<br/>city<br/>country{code,name}<br/>province{code,name}<br/>postcode"]
    end
    
    subgraph "API Endpoints"
        APIs["addItemApi<br/>addPaymentMethodApi<br/>addShippingMethodApi<br/>addContactInfoApi<br/>addAddressApi<br/>checkoutApi<br/>applyCouponApi<br/>removeCouponApi"]
    end
    
    subgraph "Available Methods"
        AvailMethods["availablePaymentMethods[]<br/>availableShippingMethods[]"]
    end
    
    Query --> Cart
    Cart --> ScalarFields
    Cart --> PriceFields
    Cart --> Items
    Cart --> ShippingAddr
    Cart --> BillingAddr
    Cart --> APIs
    Cart --> AvailMethods
    Items --> ItemFields
    ShippingAddr --> AddrFields
    BillingAddr --> AddrFields
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:149-193]()

---

## GraphQL Resolvers

The cart resolvers implement the GraphQL queries and field resolvers for cart data.

### Query Resolvers

| Resolver | Implementation | Description |
|----------|---------------|-------------|
| `Query.cart` | [getCartByUUID](#) | Fetches cart by UUID parameter |
| `Query.myCart` | [getMyCart](#) | Fetches cart by session cookie and customer ID |

### Field Resolvers

The `Cart` type includes computed field resolvers that inject API URLs:

| Field | Resolver | Returns |
|-------|----------|---------|
| `items` | [Cart.items]() | Array of cart items with `removeApi` and `updateQtyApi` injected |
| `shippingAddress` | [Cart.shippingAddress]() | Loads cart_address record by `shippingAddressId` |
| `billingAddress` | [Cart.billingAddress]() | Loads cart_address record by `billingAddressId` |
| `addItemApi` | [buildUrl](#)`('addCartItem')` | URL for adding items to cart |
| `addPaymentMethodApi` | [buildUrl](#)`('addCartPaymentMethod')` | URL for setting payment method |
| `addShippingMethodApi` | [buildUrl](#)`('addCartShippingMethod')` | URL for setting shipping method |
| `checkoutApi` | [buildUrl](#)`('cartCheckout')` | URL for placing order |

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:9-95]()

---

## Frontend Context Architecture

The checkout system uses a hierarchical React Context pattern to manage state across the checkout flow.

```mermaid
graph TB
    Base["Base.tsx<br/>Application Root"]
    
    CustomerProvider["CustomerProvider<br/>packages/evershop/src/components/frontStore/customer/CustomerContext.tsx"]
    CartProvider["CartProvider<br/>packages/evershop/src/components/frontStore/cart/CartContext.tsx"]
    CheckoutProvider["CheckoutProvider<br/>packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx"]
    
    CheckoutPage["Checkout.tsx<br/>Checkout Page"]
    
    subgraph "Customer Context State"
        CustomerState["customer: Customer<br/>isLoading: boolean"]
    end
    
    subgraph "Customer Context Methods"
        CustomerMethods["login()<br/>logout()<br/>register()<br/>addAddress()<br/>updateAddress()<br/>deleteAddress()"]
    end
    
    subgraph "Cart Context State"
        CartState["data: CartData<br/>loading: boolean<br/>loadingStates: {...}<br/>syncStatus: {...}"]
    end
    
    subgraph "Cart Context Methods"
        CartMethods["addItem()<br/>removeItem()<br/>updateItem()<br/>addPaymentMethod()<br/>addShippingMethod()<br/>addShippingAddress()<br/>addBillingAddress()<br/>addContactInfo()<br/>applyCoupon()<br/>removeCoupon()"]
    end
    
    subgraph "Checkout Context State"
        CheckoutState["orderPlaced: boolean<br/>orderId: string<br/>checkoutData: CheckoutData<br/>registeredPaymentComponents"]
    end
    
    subgraph "Checkout Context Methods"
        CheckoutMethods["checkout()<br/>placeOrder()<br/>getPaymentMethods()<br/>getShippingMethods()<br/>registerPaymentComponent()"]
    end
    
    Base --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider --> CheckoutPage
    CheckoutPage --> CheckoutProvider
    
    CustomerProvider --> CustomerState
    CustomerProvider --> CustomerMethods
    CartProvider --> CartState
    CartProvider --> CartMethods
    CheckoutProvider --> CheckoutState
    CheckoutProvider --> CheckoutMethods
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:26-56](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:278-610](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:402-1308](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:145-397]()

### Context Provider Hierarchy

The contexts are nested to provide cascading state access:

1. **CustomerProvider** - Outermost provider, manages authentication and customer data
2. **CartProvider** - Nested in CustomerProvider, manages cart state and operations
3. **CheckoutProvider** - Nested in checkout page, manages checkout-specific state

This hierarchy ensures customer data is available to cart operations, and cart data is available to checkout operations.

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:36-55]()

---

## Cart Context API

The `CartContext` provides state and operations for managing the shopping cart.

### State Structure

```typescript
interface CartState {
  data: CartData;
  loading: boolean;
  loadingStates: {
    addingItem: boolean;
    removingItem: string | null;
    updatingItem: string | null;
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
    trigger?: string;
  };
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:259-280]()

### Cart Operations

All cart operations follow the same pattern:

1. Set specific loading state
2. Make REST API call with retry logic
3. Call `syncCartWithServer()` to refetch cart via GraphQL
4. Clear loading state

| Method | REST Endpoint | Triggers GraphQL Sync |
|--------|--------------|----------------------|
| `addItem(sku, qty)` | `cart.addItemApi` | Yes, with trigger `CartSyncTrigger.ADD_ITEM` |
| `removeItem(itemId)` | `item.removeApi` | Yes, with trigger `CartSyncTrigger.REMOVE_ITEM` |
| `updateItem(itemId, qty)` | `item.updateQtyApi` | Yes, with trigger `CartSyncTrigger.UPDATE_ITEM` |
| `addPaymentMethod(code, name)` | `cart.addPaymentMethodApi` | Yes, with trigger `CartSyncTrigger.ADD_PAYMENT_METHOD` |
| `addShippingMethod(code, name)` | `cart.addShippingMethodApi` | Yes, with trigger `CartSyncTrigger.ADD_SHIPPING_METHOD` |
| `addShippingAddress(address)` | `cart.addAddressApi` | Yes, with trigger `CartSyncTrigger.ADD_SHIPPING_ADDRESS` |
| `addBillingAddress(address)` | `cart.addAddressApi` | Yes, with trigger `CartSyncTrigger.ADD_BILLING_ADDRESS` |
| `addContactInfo(email)` | `cart.addContactInfoApi` | Yes, with trigger `CartSyncTrigger.ADD_CONTACT_INFO` |
| `applyCoupon(code)` | `cart.applyCouponApi` | Yes, with trigger `CartSyncTrigger.APPLY_COUPON` |
| `removeCoupon()` | `cart.removeCouponApi` | Yes, with trigger `CartSyncTrigger.REMOVE_COUPON` |

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:301-324](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

### Cart Synchronization

The `syncCartWithServer()` method refetches the cart via GraphQL using the urql client:

```typescript
const syncCartWithServer = useCallback(
  async (trigger?: string): Promise<void> => {
    dispatch({
      type: 'SET_SYNC_STATUS',
      payload: { syncing: true, synced: false, trigger }
    });

    await refetchCart({ requestPolicy: 'network-only' });

    dispatch({
      type: 'SET_SYNC_STATUS',
      payload: { syncing: false, synced: true, trigger }
    });
  },
  [refetchCart]
);
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:516-547]()

---

## Checkout Flow

The checkout flow is a multi-step process managed by the `CheckoutProvider` and `CheckoutContext`.

### Checkout Page Structure

```mermaid
graph TB
    CheckoutPage["Checkout.tsx<br/>Main Checkout Page"]
    CheckoutProvider["CheckoutProvider"]
    Form["React Hook Form"]
    
    ContactInfo["ContactInformation<br/>Email for guest checkout"]
    Shipment["Shipment<br/>Shipping address + method"]
    Payment["Payment<br/>Billing address + method"]
    CheckoutButton["CheckoutButton<br/>Submit order"]
    
    CartItems["CartItems<br/>Order summary"]
    CartTotalSummary["CartTotalSummary<br/>Price breakdown"]
    
    CheckoutPage --> CheckoutProvider
    CheckoutProvider --> Form
    Form --> ContactInfo
    Form --> Shipment
    Form --> Payment
    Form --> CheckoutButton
    CheckoutPage --> CartItems
    CheckoutPage --> CartTotalSummary
```

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:23-82]()

### Checkout Steps

The checkout process follows this sequence:

1. **Contact Information** - Guest users enter email; logged-in users see their email
2. **Shipment** - Select shipping address and shipping method
3. **Payment** - Select billing address and payment method
4. **Place Order** - Submit order via payment method's custom checkout button

Each step validates its data before proceeding to the next step.

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:44-52]()

### Checkout Context State

```typescript
interface CheckoutState {
  orderPlaced: boolean;
  orderId?: string;
  loadingStates: {
    placingOrder: boolean;
  };
  allowGuestCheckout: boolean;
  checkoutData: CheckoutData;
  registeredPaymentComponents: Record<string, PaymentMethodComponent>;
}
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:50-82]()

### Checkout Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `checkout()` | Submit entire checkout in single API call | None - uses `checkoutData` from context |
| `placeOrder()` | Legacy method - expects cart data already saved | None - uses `cartId` |
| `getPaymentMethods()` | Get available payment methods from cart | None |
| `getShippingMethods(params?)` | Get shipping methods, optionally by address | `ShippingAddressParams` |
| `updateCheckoutData(data)` | Update checkout data in context | `Partial<CheckoutData>` |
| `registerPaymentComponent(code, component)` | Register payment UI components | `code: string, component: PaymentMethodComponent` |

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:125-143](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:247-349]()

---

## Checkout Process Flow

The following diagram illustrates the complete checkout flow from cart to order:

```mermaid
sequenceDiagram
    participant User
    participant CheckoutPage as "Checkout.tsx"
    participant CheckoutContext as "CheckoutContext"
    participant CartContext as "CartContext"
    participant PaymentComponent as "Payment Component<br/>(Stripe/PayPal/etc)"
    participant REST as "REST API"
    participant GraphQL as "GraphQL API"
    
    User->>CheckoutPage: Navigate to checkout
    CheckoutPage->>GraphQL: Query myCart
    GraphQL-->>CheckoutPage: Cart with items, addresses, methods
    
    User->>CheckoutPage: Enter shipping address
    CheckoutPage->>CartContext: addShippingAddress(address)
    CartContext->>REST: POST addAddressApi
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart
    
    User->>CheckoutPage: Select shipping method
    CheckoutPage->>CartContext: addShippingMethod(code)
    CartContext->>REST: POST addShippingMethodApi
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart with shipping cost
    
    User->>CheckoutPage: Enter billing address
    CheckoutPage->>CartContext: addBillingAddress(address)
    CartContext->>REST: POST addAddressApi (type: billing)
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart
    
    User->>CheckoutPage: Select payment method
    CheckoutPage->>CheckoutContext: updateCheckoutData({paymentMethod})
    
    User->>CheckoutPage: Click checkout button
    CheckoutPage->>CheckoutContext: checkout()
    CheckoutContext->>REST: POST checkoutApi<br/>(all checkout data)
    REST-->>CheckoutContext: Order created {orderId}
    CheckoutContext->>CheckoutContext: SET_ORDER_PLACED
    
    CheckoutContext->>PaymentComponent: Render with orderPlaced=true
    PaymentComponent->>PaymentComponent: Handle payment flow<br/>(redirect, iframe, etc)
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

---

## Payment Method Integration

Payment methods integrate with the checkout flow through a component registry pattern.

### Payment Component Interface

```typescript
interface PaymentMethodComponent {
  nameRenderer: React.ComponentType<PaymentMethodRendererProps>;
  formRenderer: React.ComponentType<PaymentMethodRendererProps>;
  checkoutButtonRenderer: React.ComponentType<PaymentMethodRendererProps>;
}
```

Each payment method registers three React components:

1. **nameRenderer** - Displays payment method name and logo
2. **formRenderer** - Displays payment-specific form fields or instructions
3. **checkoutButtonRenderer** - Custom checkout button with payment branding

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:24-32]()

### Payment Component Registration

Payment extensions register their components using `registerPaymentComponent()`:

```typescript
useEffect(() => {
  registerPaymentComponent('paypal', {
    nameRenderer: () => (
      <div className="flex items-center justify-between">
        <span>{paypalDisplayName}</span>
        <PaypalLogo />
      </div>
    ),
    formRenderer: () => (
      <div className="text-center">
        You will be redirected to PayPal...
      </div>
    ),
    checkoutButtonRenderer: () => {
      const { checkout } = useCheckoutDispatch();
      return (
        <button onClick={() => checkout()}>
          Pay with PayPal
        </button>
      );
    }
  });
}, [registerPaymentComponent]);
```

**Sources:** [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:79-192]()

### Payment Flow After Order Creation

After `checkout()` creates an order, the payment component takes over:

```mermaid
graph TB
    CheckoutButton["CheckoutButton<br/>User clicks submit"]
    CheckoutMethod["checkout() method<br/>POST checkoutApi"]
    OrderCreated["Order Created<br/>orderPlaced = true<br/>orderId set"]
    
    PaymentComponent["Payment Component<br/>useEffect watches orderPlaced"]
    
    subgraph "Payment-Specific Flow"
        StripeFlow["Stripe:<br/>Show Stripe Elements<br/>Create payment intent"]
        PayPalFlow["PayPal:<br/>Create PayPal order<br/>Redirect to PayPal"]
        CODFlow["COD:<br/>Redirect to success"]
    end
    
    SuccessPage["Checkout Success Page"]
    
    CheckoutButton --> CheckoutMethod
    CheckoutMethod --> OrderCreated
    OrderCreated --> PaymentComponent
    
    PaymentComponent --> StripeFlow
    PaymentComponent --> PayPalFlow
    PaymentComponent --> CODFlow
    
    StripeFlow --> SuccessPage
    PayPalFlow --> SuccessPage
    CODFlow --> SuccessPage
```

**Sources:** [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:46-77](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325]()

---

## API Endpoints Summary

The checkout system uses these REST API endpoints:

| Route ID | HTTP Method | Purpose | Request Body |
|----------|-------------|---------|--------------|
| `addCartItem` | POST | Add item to cart | `{sku, qty}` |
| `removeCartItem` | DELETE | Remove item from cart | None |
| `updateCartItemQty` | PATCH | Update item quantity | `{qty, action}` |
| `addCartPaymentMethod` | POST | Set payment method | `{method_code, method_name}` |
| `addCartShippingMethod` | POST | Set shipping method | `{method_code, method_name}` |
| `addCartAddress` | POST | Add shipping/billing address | `{address, type}` |
| `addCartContactInfo` | POST | Set customer email | `{email}` |
| `cartCheckout` | POST | Place order | `{cart_id, ...checkoutData}` |

All endpoints return updated cart data, which triggers a GraphQL refetch via `syncCartWithServer()`.

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:62-71](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

---

## Guest vs. Authenticated Checkout

The checkout flow supports both guest and authenticated users:

### Guest Checkout

- User provides email via `ContactInformation` component
- Email saved to cart via `addContactInfo()` API
- Shipping/billing addresses saved to `cart_address` table
- Order created without `customer_id`

### Authenticated Checkout

- `CustomerContext` provides logged-in customer data
- Customer's saved addresses available in `customer.addresses`
- Email pre-filled from customer account
- Order created with `customer_id` linking to customer record

The `allowGuestCheckout` flag controls whether unauthenticated users can complete checkout.

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:73-82](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:181-197]()

---

## Address Management

The checkout flow includes address forms for shipping and billing addresses.

### Address Form Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `CustomerAddressForm` | [packages/evershop/.../AddressForm.tsx]() | Main address form with all fields |
| `NameAndTelephone` | [packages/evershop/.../NameAndTelephone.tsx]() | Name and phone inputs |
| `ProvinceAndPostcode` | [packages/evershop/.../ProvinceAndPostcode.tsx]() | Province/state and postal code |

The form supports a `fieldNamePrefix` parameter to namespace fields (e.g., `shippingAddress.country` vs `billingAddress.country`).

**Sources:** [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:11-139](), [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx:20-50]()

### Billing Address Logic

The `BillingAddress` component provides a toggle to use shipping address as billing address:

```typescript
const [useSameAddress, setUseSameAddress] = useState(!noShippingRequired);

useEffect(() => {
  if (useSameAddress && shippingAddress) {
    updateCheckoutData({ billingAddress: shippingAddress });
  } else if (!useSameAddress) {
    setValue('billingAddress', billingAddress);
  }
}, [useSameAddress, checkoutData.shippingAddress]);
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx:48-66]()

---

## Shipping Methods

The `ShippingMethods` component displays available shipping methods and handles selection.

### Shipping Method Selection Flow

```mermaid
sequenceDiagram
    participant User
    participant ShippingMethods as "ShippingMethods Component"
    participant CheckoutContext as "CheckoutContext"
    participant CartContext as "CartContext"
    participant API as "REST API"
    
    User->>ShippingMethods: Enter shipping address
    ShippingMethods->>CheckoutContext: getShippingMethods({country, province})
    CheckoutContext->>CartContext: fetchAvailableShippingMethods()
    CartContext->>API: Query availableShippingMethods(country, province)
    API-->>CartContext: [methods with costs]
    CartContext-->>CheckoutContext: Updated methods
    CheckoutContext-->>ShippingMethods: Render methods
    
    User->>ShippingMethods: Select method
    ShippingMethods->>ShippingMethods: onSelect(method) callback
    ShippingMethods->>CartContext: addShippingMethod(code, name)
    CartContext->>API: POST addShippingMethodApi
    API-->>CartContext: Success
    CartContext-->>ShippingMethods: Cart updated with shipping cost
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx:45-210](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:209-238]()

### Shipping Method Display

The component shows:
- Method name and description
- Cost (with "FREE" badge if cost is 0)
- Loading skeleton while fetching
- Validation message if no method selected

**Sources:** [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx:88-209]()

---

## Form State Management

The checkout uses `react-hook-form` for form state management.

### Form Setup

```typescript
const form = useForm({
  disabled: disabled,
  mode: 'onBlur',
  reValidateMode: 'onBlur',
  defaultValues: {}
});
```

The form is passed to `CheckoutProvider` and shared across all checkout steps.

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:27-33]()

### Form Field Registration

Checkout components register fields with prefixes:

- Shipping address: `shippingAddress.country`, `shippingAddress.city`, etc.
- Billing address: `billingAddress.country`, `billingAddress.city`, etc.
- Shipping method: `shippingMethod`
- Payment method: `paymentMethod`

**Sources:** [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:24-139]()

### Form Validation

The `checkout()` method triggers validation before submission:

```typescript
const isValid = await form.trigger(undefined, {
  shouldFocus: true
});
if (!isValid) {
  return;
}
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:283-288]()

---

## Error Handling

The cart and checkout contexts provide comprehensive error handling.

### Cart Error State

```typescript
interface CartData {
  // ... other fields
  errors: CartError[];
  error: string | null;
}

interface CartError {
  field?: string;
  message: string;
  code?: string;
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:144-256]()

### Error Display

Cart items can have validation errors displayed inline:

```typescript
interface CartItem {
  // ... other fields
  errors?: any[];
}
```

These errors are populated by cart field validators and displayed in the cart UI.

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:143](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:45-123]()

---

## Loading States

The cart context tracks granular loading states for each operation:

| Loading State | Type | Purpose |
|--------------|------|---------|
| `addingItem` | `boolean` | Adding item to cart |
| `removingItem` | `string \| null` | Item ID being removed |
| `updatingItem` | `string \| null` | Item ID being updated |
| `addingPaymentMethod` | `boolean` | Setting payment method |
| `addingShippingMethod` | `boolean` | Setting shipping method |
| `addingShippingAddress` | `boolean` | Setting shipping address |
| `addingBillingAddress` | `boolean` | Setting billing address |
| `addingContactInfo` | `boolean` | Setting email |
| `applyingCoupon` | `boolean` | Applying coupon code |
| `removingCoupon` | `boolean` | Removing coupon |
| `fetchingShippingMethods` | `boolean` | Fetching shipping methods by address |

The overall `loading` state is computed as true if any specific loading state is active.

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:262-274](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:353-365]()

---

