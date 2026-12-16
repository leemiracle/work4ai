<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Cart Field Resolution · fetched 2026-11-17 -->

# Cart Field Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



## Purpose and Scope

This document details the cart field resolution system in Evershop, which defines and calculates all cart-level properties through a declarative field registration pattern. Field resolution handles the computation of cart totals, taxes, shipping fees, and address validation by executing resolver functions based on field dependencies.

For information about the underlying DataObject pattern and Cart/Item class architecture, see [Cart Service and DataObject Pattern](#4.2.1). For checkout-specific GraphQL operations, see [Checkout Flow and GraphQL API](#4.2.3). For coupon-specific discount calculations, see [Promotion System](#4.2.4).

## Field Definition Structure

Each cart field is registered with a structured definition containing three key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `key` | string | Unique identifier for the field |
| `resolvers` | function[] | Array of async functions that compute the field value |
| `dependencies` | string[] (optional) | Array of field keys that must be resolved first |

Field definitions are registered through the `registerCartBaseFields` function, which concatenates new field definitions to the existing field array.

**Field Registration Pattern:**

```javascript
{
  key: 'field_name',
  resolvers: [
    async function resolver(inputValue) {
      // Access cart data via this.getData('other_field')
      // Access items via this.getItems()
      // Set errors via this.setError('field_name', 'message')
      return computedValue;
    }
  ],
  dependencies: ['dependency_field_1', 'dependency_field_2']
}
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:16-745]()

## Field Categories

Cart fields are organized into functional categories that represent different aspects of cart computation:

```mermaid
graph TB
    subgraph "Identity_Fields"
        CART_ID["cart_id"]
        UUID["uuid"]
        CURRENCY["currency"]
        TIMESTAMPS["created_at<br/>updated_at"]
    end
    
    subgraph "Item_Aggregation"
        ITEMS["items"]
        TOTAL_QTY["total_qty"]
        TOTAL_WEIGHT["total_weight"]
        SUB_TOTAL["sub_total"]
        SUB_TOTAL_INCL["sub_total_incl_tax"]
    end
    
    subgraph "Tax_Fields"
        TAX_AMOUNT["tax_amount"]
        TAX_BEFORE_DISC["tax_amount_before_discount"]
        SHIPPING_TAX_PCT["shipping_fee_tax_percent"]
        SHIPPING_TAX_AMT["shipping_tax_amount"]
        TOTAL_TAX["total_tax_amount"]
    end
    
    subgraph "Shipping_Fields"
        NO_SHIP["no_shipping_required"]
        SHIP_ADDR["shipping_address"]
        SHIP_ZONE["shipping_zone_id"]
        SHIP_METHOD["shipping_method"]
        SHIP_METHOD_NAME["shipping_method_name"]
        SHIP_FEE_DRAFT["shipping_fee_draft"]
        SHIP_FEE_EXCL["shipping_fee_excl_tax"]
        SHIP_FEE_INCL["shipping_fee_incl_tax"]
    end
    
    subgraph "Payment_Fields"
        BILL_ADDR["billing_address"]
        PAY_METHOD["payment_method"]
        PAY_METHOD_NAME["payment_method_name"]
    end
    
    ITEMS --> TOTAL_QTY
    ITEMS --> TOTAL_WEIGHT
    ITEMS --> SUB_TOTAL
    ITEMS --> TAX_AMOUNT
    
    NO_SHIP --> SHIP_ADDR
    SHIP_ADDR --> SHIP_ZONE
    SHIP_ZONE --> SHIP_METHOD
    SHIP_METHOD --> SHIP_FEE_DRAFT
    SHIP_FEE_DRAFT --> SHIP_TAX_PCT
    SHIP_TAX_PCT --> SHIP_TAX_AMT
    SHIP_FEE_DRAFT --> SHIP_FEE_EXCL
    SHIP_FEE_EXCL --> SHIP_FEE_INCL
    
    TAX_AMOUNT --> TOTAL_TAX
    SHIP_TAX_AMT --> TOTAL_TAX
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:17-743]()

## Dependency-Based Resolution Order

Field dependencies define a directed acyclic graph (DAG) that determines resolution order. The DataObject `build()` process topologically sorts fields and executes resolvers in dependency order.

### Key Dependency Chains

**Shipping Calculation Chain:**
```
items → total_weight → shipping_method → shipping_fee_draft → 
  shipping_fee_tax_percent → shipping_tax_amount → 
  shipping_fee_excl_tax → shipping_fee_incl_tax
```

**Tax Calculation Chain:**
```
items → tax_amount → total_tax_amount
shipping_tax_amount → total_tax_amount
```

**Total Calculation Chain:**
```
items → sub_total → shipping_method (validation)
items → sub_total_incl_tax
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:103-148](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:338-345](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:648]()

## Identity and Metadata Fields

```mermaid
graph LR
    subgraph "registerCartBaseFields"
        CART_ID_DEF["cart_id resolver<br/>line 19-24"]
        UUID_DEF["uuid resolver<br/>line 27-36<br/>dependencies: cart_id"]
        CURRENCY_DEF["currency resolver<br/>line 39-45<br/>from config"]
        CREATED_DEF["created_at resolver<br/>line 48-55<br/>dependencies: cart_id"]
        UPDATED_DEF["updated_at resolver<br/>line 58-65<br/>dependencies: cart_id"]
        USER_IP_DEF["user_ip resolver<br/>line 68-73"]
        SID_DEF["sid resolver<br/>line 76-81"]
        STATUS_DEF["status resolver<br/>line 84-89<br/>returns: 1"]
    end
    
    CART_ID_DEF -->|"generates if null"| UUID_DEF
    CART_ID_DEF -->|"loads from DB"| CREATED_DEF
    CART_ID_DEF -->|"loads from DB"| UPDATED_DEF
```

**Identity Field Implementations:**

- **`cart_id`**: Returns the stored cart ID from the database [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:19-24]()
- **`uuid`**: Generates a UUID v4 without hyphens if not present, used for public cart identification [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:27-36]()
- **`currency`**: Retrieves the shop currency from configuration (default: 'USD') [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:39-45]()
- **`user_ip`** and **`sid`**: Pass through values for session tracking [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:68-81]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:18-90]()

## Item Aggregation Fields

Item aggregation fields compute cart-level summaries by iterating over cart items:

```mermaid
graph TB
    ITEMS["items field<br/>line 720-742"]
    
    TOTAL_QTY["total_qty<br/>line 92-103<br/>Sum of item quantities"]
    TOTAL_WEIGHT["total_weight<br/>line 106-117<br/>Sum of (weight × qty)"]
    SUB_TOTAL["sub_total<br/>line 151-162<br/>Sum of line_total"]
    SUB_TOTAL_INCL["sub_total_incl_tax<br/>line 165-176<br/>Sum of line_total_incl_tax"]
    NO_SHIPPING["no_shipping_required<br/>line 179-187<br/>All items virtual?"]
    
    ITEMS -->|"this.getItems()"| TOTAL_QTY
    ITEMS -->|"this.getItems()"| TOTAL_WEIGHT
    ITEMS -->|"this.getItems()"| SUB_TOTAL
    ITEMS -->|"this.getItems()"| SUB_TOTAL_INCL
    ITEMS -->|"items.every()"| NO_SHIPPING
```

**Implementation Details:**

- **`total_qty`**: Iterates items and sums `parseInt(item.getData('qty'), 10)` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:92-103]()
- **`total_weight`**: Calculates `weight * qty` for each item [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:106-117]()
- **`sub_total`**: Sums `item.getData('line_total')` and applies `toPrice()` for precision [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:151-162]()
- **`no_shipping_required`**: Returns `true` if all items have `no_shipping_required === true` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:179-187]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:92-187]()

## Shipping Field Resolution

Shipping fields implement a complex validation and calculation pipeline:

```mermaid
graph TB
    NO_SHIP["no_shipping_required"]
    SHIP_ADDR_ID["shipping_address_id<br/>line 231-240"]
    SHIP_ADDR["shipping_address<br/>line 243-267<br/>validateAddress()"]
    SHIP_ZONE["shipping_zone_id<br/>line 190-228<br/>Query shipping_zone"]
    
    SHIP_METHOD["shipping_method<br/>line 270-345<br/>Validate conditions"]
    SHIP_METHOD_NAME["shipping_method_name<br/>line 348-365"]
    
    SHIP_FEE_DRAFT["shipping_fee_draft<br/>line 368-467<br/>Calculate base fee"]
    SHIP_TAX_PCT["shipping_fee_tax_percent<br/>line 471-536<br/>Tax rate calculation"]
    SHIP_TAX_AMT["shipping_tax_amount<br/>line 539-565<br/>calculateTaxAmount()"]
    
    SHIP_FEE_EXCL["shipping_fee_excl_tax<br/>line 568-598"]
    SHIP_FEE_INCL["shipping_fee_incl_tax<br/>line 601-629"]
    
    NO_SHIP -->|"returns null if true"| SHIP_ADDR_ID
    SHIP_ADDR_ID -->|"load from cart_address"| SHIP_ADDR
    SHIP_ADDR -->|"query by country/province"| SHIP_ZONE
    SHIP_ZONE -->|"validate method"| SHIP_METHOD
    SHIP_METHOD -->|"load method name"| SHIP_METHOD_NAME
    SHIP_METHOD -->|"calculate cost"| SHIP_FEE_DRAFT
    SHIP_FEE_DRAFT -->|"get tax rates"| SHIP_TAX_PCT
    SHIP_TAX_PCT -->|"apply percentage"| SHIP_TAX_AMT
    SHIP_FEE_DRAFT -->|"split tax"| SHIP_FEE_EXCL
    SHIP_FEE_EXCL --> SHIP_FEE_INCL
    SHIP_TAX_AMT --> SHIP_FEE_INCL
```

### Shipping Zone Resolution

The `shipping_zone_id` resolver queries the `shipping_zone` and `shipping_zone_province` tables to find applicable zones based on the shipping address country and province [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:200-224](). If no zone is found, it sets an error: `this.setError('shipping_address', 'We do not ship to this address')` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:220]().

### Shipping Method Validation

The `shipping_method` resolver performs multi-stage validation [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:270-345]():

1. Verifies shipping address and zone exist
2. Queries `shipping_method` and `shipping_zone_method` tables
3. Validates weight or price conditions:
   - **Weight-based**: `total_weight >= min && total_weight <= max`
   - **Price-based**: `sub_total >= min && sub_total <= max`
4. Returns `method.uuid` if valid, `null` with error otherwise

### Shipping Fee Calculation

The `shipping_fee_draft` resolver supports multiple calculation strategies [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:368-467]():

| Strategy | Implementation |
|----------|---------------|
| **Flat Rate** | Returns `shippingMethod.cost` directly |
| **API-based** | Calls `shippingMethod.calculate_api` endpoint with axios |
| **Weight-based** | Iterates `weight_based_cost` array sorted by `min_weight` |
| **Price-based** | Iterates `price_based_cost` array sorted by `min_price` |
| **Free Shipping Coupon** | Checks `coupon.free_shipping` flag, returns 0 |

### Shipping Tax Calculation

The `shipping_fee_tax_percent` resolver implements three tax strategies based on `defaultShippingTaxClassId` setting [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:471-536]():

1. **Tax Class ID > 0**: Looks up specific tax class rates
2. **Tax Class ID = 0**: Uses highest tax rate from cart items
3. **Tax Class ID = -1**: Uses proportional allocation based on item totals

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:190-629]()

## Tax Field Resolution

```mermaid
graph TB
    ITEMS_TAX["Item tax_amount<br/>from items"]
    CART_TAX["tax_amount<br/>line 120-133<br/>Sum item taxes"]
    TAX_BEFORE_DISC["tax_amount_before_discount<br/>line 136-148"]
    
    SHIP_TAX_PCT["shipping_fee_tax_percent<br/>line 471-536"]
    SHIP_TAX_AMT["shipping_tax_amount<br/>line 539-565"]
    
    TOTAL_TAX["total_tax_amount<br/>line 640-648<br/>cart + shipping"]
    
    ITEMS_TAX -->|"sum"| CART_TAX
    ITEMS_TAX -->|"sum"| TAX_BEFORE_DISC
    SHIP_TAX_PCT -->|"calculateTaxAmount()"| SHIP_TAX_AMT
    
    CART_TAX --> TOTAL_TAX
    SHIP_TAX_AMT --> TOTAL_TAX
```

**Tax Field Implementations:**

- **`tax_amount`**: Aggregates `item.getData('tax_amount')` from all items [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:120-133]()
- **`tax_amount_before_discount`**: Aggregates pre-discount tax amounts for reporting [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:136-148]()
- **`shipping_tax_amount`**: Calls `calculateTaxAmount()` with percentage and base fee, respecting `pricing.tax.price_including_tax` config [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:539-565]()
- **`total_tax_amount`**: Sums cart and shipping tax amounts [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:640-648]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:120-148](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:539-648]()

## Address Field Resolution

Address fields handle both guest checkout (transient addresses) and customer addresses (stored in `cart_address` table):

```mermaid
graph LR
    subgraph "Shipping_Address"
        SHIP_ADDR_ID["shipping_address_id<br/>line 231-240"]
        SHIP_ADDR["shipping_address<br/>line 243-267"]
        VALIDATE_SHIP["validateAddress()"]
        LOAD_SHIP["SELECT from cart_address"]
    end
    
    subgraph "Billing_Address"
        BILL_ADDR_ID["billing_address_id<br/>line 651-657"]
        BILL_ADDR["billing_address<br/>line 660-677"]
        VALIDATE_BILL["validateAddress()"]
        LOAD_BILL["SELECT from cart_address"]
    end
    
    SHIP_ADDR_ID -->|"if null"| VALIDATE_SHIP
    SHIP_ADDR_ID -->|"if exists"| LOAD_SHIP
    VALIDATE_SHIP --> SHIP_ADDR
    LOAD_SHIP --> SHIP_ADDR
    
    BILL_ADDR_ID -->|"if null"| VALIDATE_BILL
    BILL_ADDR_ID -->|"if exists"| LOAD_BILL
    VALIDATE_BILL --> BILL_ADDR
    LOAD_BILL --> BILL_ADDR
```

**Resolution Logic:**

Both `shipping_address` and `billing_address` follow the same pattern [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:243-267](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:660-677]():

1. If no address ID exists, validate the passed address object using `validateAddress(address)`
2. If address ID exists, load from `cart_address` table using `select().from('cart_address').where('cart_address_id', '=', id).load(pool)`
3. Shipping address returns `null` if `no_shipping_required` is true

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:231-267](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:651-677]()

## Payment Method Field Resolution

Payment method fields integrate with the payment method registry system:

```mermaid
graph TB
    PAY_METHODS["getAvailablePaymentMethods()<br/>from registry"]
    
    PAY_METHOD["payment_method<br/>line 680-703<br/>Validate code"]
    PAY_METHOD_NAME["payment_method_name<br/>line 707-717<br/>Resolve name"]
    
    PAY_METHODS -->|"validate code"| PAY_METHOD
    PAY_METHODS -->|"find method"| PAY_METHOD_NAME
    
    PAY_METHOD -->|"dependency"| PAY_METHOD_NAME
```

**Payment Method Resolver Logic:**

The `payment_method` resolver [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-703]():

1. Calls `getAvailablePaymentMethods()` to retrieve registered payment methods
2. Checks if the provided `paymentMethod` code exists in available methods
3. Sets appropriate errors:
   - Method not available: `Payment method ${paymentMethod} is not available`
   - Method missing: `Payment method is required`
4. Returns the validated payment method code or `null`

**Payment Method Name Resolution:**

The `payment_method_name` resolver finds the method in the registry and returns its display name, falling back to the code if not found [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:707-717]().

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-717](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:17-48]()

## Items Field Resolution

The `items` field implements special handling to manage cart item updates:

```mermaid
graph TB
    ITEMS_FIELD["items field resolver<br/>line 720-742"]
    
    TRIGGERED["this.getTriggeredField()"]
    REQUESTED["this.getRequestedValue()"]
    
    CHECK_TRIGGER{"triggeredField<br/>=== 'items'?"}
    CHECK_NEW{"!item.getId() &&<br/>!item.hasError()"}
    
    ITEMS_FIELD --> TRIGGERED
    ITEMS_FIELD --> REQUESTED
    TRIGGERED --> CHECK_TRIGGER
    
    CHECK_TRIGGER -->|"yes"| REQUESTED
    REQUESTED -->|"forEach item"| CHECK_NEW
    CHECK_NEW -->|"true: new item"| ADD_ITEM["Add to items array"]
    CHECK_NEW -->|"false: existing"| ADD_EXISTING["Add to items array"]
    
    CHECK_TRIGGER -->|"no"| RETURN_CURRENT["return this.getData('items')"]
```

**Item Resolution Logic:**

The items field has dependencies on `cart_id` and `currency` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:741]() and implements conditional logic [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:722-738]():

1. Checks if the triggered field is `items` using `this.getTriggeredField()`
2. If triggered, processes `this.getRequestedValue()` to filter items:
   - New items without errors are added
   - Existing items are added regardless of error state
3. If not triggered, returns the current items array

This pattern allows the cart to handle item additions while preserving existing items during field recalculation.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:720-742]()

## Error Handling in Field Resolvers

Field resolvers use `this.setError(fieldKey, message)` to register validation errors:

| Field | Error Condition | Error Message |
|-------|----------------|---------------|
| `shipping_address` | No shipping zone found | "We do not ship to this address" |
| `shipping_method` | Invalid method conditions | "Shipping method is invalid" |
| `shipping_fee_excl_tax` | API calculation failed | Response message from API |
| `shipping_fee_excl_tax` | No calculation method | "Could not calculate shipping fee" |
| `payment_method` | Method not available | "Payment method {code} is not available" |
| `payment_method` | Method required | "Payment method is required" |

**Error Clearing:**

Resolvers clear errors by setting them to `undefined`:
```javascript
this.setError('shipping_address', undefined); // Clear error
this.setError('payment_method', undefined);   // Clear error
```

Errors are stored in the DataObject and accessible via `hasError()` and `getErrors()` methods, preventing order creation when present.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:220-223](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:330](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:424](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:459-461](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:688-701]()

## Extension Points for Custom Fields

Extensions can register additional cart fields by importing and extending the field registry. The system processes fields in the order they are registered, respecting the dependency graph.

**Extension Pattern:**

```javascript
// In extension bootstrap.js
import { addProcessor } from '@evershop/evershop/lib/util/registry.js';

addProcessor('cartFields', (fields) => {
  return fields.concat([
    {
      key: 'custom_fee',
      resolvers: [
        async function resolver() {
          // Custom calculation logic
          const subTotal = this.getData('sub_total');
          return subTotal * 0.05; // 5% custom fee
        }
      ],
      dependencies: ['sub_total']
    }
  ]);
});
```

**Payment Method Registration Example:**

The Stripe and PayPal modules demonstrate extension integration through payment method registration [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]():

```javascript
registerPaymentMethod({
  init: async () => ({
    code: 'stripe',
    name: await getSetting('stripeDisplayName', 'Stripe')
  }),
  validator: async () => {
    const stripeStatus = await getSetting('stripePaymentStatus', 0);
    return parseInt(stripeStatus, 10) === 1;
  }
});
```

This enables the `payment_method` field resolver to validate and accept extension-registered payment methods.

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:55-59]()

## Field Resolution Flow Summary

```mermaid
graph TB
    START["Cart.build() triggered"]
    
    TOPO["Topological sort of fields<br/>based on dependencies"]
    
    RESOLVE_LOOP["For each field in sorted order"]
    
    CHECK_DEPS{"All dependencies<br/>resolved?"}
    
    EXEC_RESOLVER["Execute resolver function<br/>await resolver.call(cart, value)"]
    
    STORE_VALUE["Store resolved value<br/>in DataObject"]
    
    CHECK_ERROR{"Resolver set<br/>an error?"}
    
    NEXT_FIELD["Process next field"]
    
    COMPLETE["Resolution complete<br/>Cart data ready"]
    
    START --> TOPO
    TOPO --> RESOLVE_LOOP
    RESOLVE_LOOP --> CHECK_DEPS
    CHECK_DEPS -->|"yes"| EXEC_RESOLVER
    CHECK_DEPS -->|"no"| NEXT_FIELD
    EXEC_RESOLVER --> STORE_VALUE
    STORE_VALUE --> CHECK_ERROR
    CHECK_ERROR -->|"yes"| NEXT_FIELD
    CHECK_ERROR -->|"no"| NEXT_FIELD
    NEXT_FIELD -->|"more fields"| RESOLVE_LOOP
    NEXT_FIELD -->|"done"| COMPLETE
```

The field resolution system ensures that all cart properties are calculated consistently and in the correct order, with validation errors preventing invalid cart states from progressing to order creation. The dependency graph ensures that fields like `shipping_fee_incl_tax` are never calculated before their dependencies (`shipping_fee_draft`, `shipping_tax_amount`) are resolved.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:16-745]()

---

