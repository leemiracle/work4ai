<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Cart Service and DataObject Pattern · fetched 2026-11-17 -->

# Cart Service and DataObject Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/Coupon.tsx](packages/evershop/src/components/frontStore/Coupon.tsx)
- [packages/evershop/src/components/frontStore/cart/AddToCart.tsx](packages/evershop/src/components/frontStore/cart/AddToCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx](packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx)
- [packages/evershop/src/components/frontStore/cart/MiniCart.tsx](packages/evershop/src/components/frontStore/cart/MiniCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx](packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js](packages/evershop/src/modules/checkout/services/cart/Cart.js)
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js](packages/evershop/src/modules/checkout/services/cart/DataObject.js)
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js)
- [packages/evershop/src/modules/promotion/bootstrap.js](packages/evershop/src/modules/promotion/bootstrap.js)
- [packages/evershop/src/modules/promotion/services/couponValidator.js](packages/evershop/src/modules/promotion/services/couponValidator.js)
- [packages/evershop/src/modules/promotion/services/discountCalculator.js](packages/evershop/src/modules/promotion/services/discountCalculator.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js](packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js](packages/evershop/src/modules/promotion/services/registerDefaultValidators.js)
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js](packages/evershop/src/modules/tax/services/calculateTaxAmount.js)
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js](packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js)

</details>



## Purpose and Scope

This document explains the Cart Service architecture and the DataObject pattern used for cart and cart item management in Evershop. The DataObject pattern provides a sophisticated field resolution engine that automatically calculates dependent fields, validates data, and manages state consistency across cart operations.

This page focuses on the core `Cart` and `Item` classes and their underlying DataObject mechanism. For information about specific field definitions and their resolution logic, see [Cart Field Resolution](#4.2.2). For the checkout flow and GraphQL API, see [Checkout Flow and GraphQL API](#4.2.3). For promotion-specific discount calculations, see [Promotion System](#4.2.4).

## DataObject Pattern Overview

The DataObject pattern is a field resolution engine that manages complex interdependent calculations. Classes extending `DataObject` define fields with resolver functions and dependencies, then execute a build process that recalculates all fields in dependency order whenever data changes.

### DataObject Class Structure

```mermaid
classDiagram
    class DataObject {
        -fields: Array
        -data: Object
        -errors: Object
        -triggeredField: string
        -requestedValue: any
        -isBuilding: boolean
        +build() Promise
        +getData(key) any
        +setData(key, value, force) Promise
        +setError(key, message) void
        +hasError() boolean
        +getErrors() Object
        +export() Object
    }
    
    class Item {
        -cart: Cart
        -product: Object
        +constructor(cart, initialData)
        +getProduct() Promise
        +getId() string
        +getCart() Cart
    }
    
    class Cart {
        +constructor(initialData)
        +getId() string
        +getItems() Array~Item~
        +addItem(productID, qty, context) Promise~Item~
        +removeItem(uuid, context) Promise~Item~
        +updateItemQty(uuid, qty, action, context) Promise~Item~
        +createItem(productId, qty) Promise~Item~
        +getItem(uuid) Item
        +hasItemError() boolean
        +exportData() Object
    }
    
    DataObject <|-- Item
    DataObject <|-- Cart
    Cart "1" *-- "*" Item
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:1-130](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:1-214]()

### Field Definition Structure

Each field in a DataObject is defined with the following structure:

| Property | Type | Description |
|----------|------|-------------|
| `key` | `string` | Unique identifier for the field |
| `resolvers` | `Array<Function>` | Array of resolver functions executed in sequence |
| `dependencies` | `Array<string>` | Optional array of field keys that must be resolved first |

The resolver functions receive the current field value and return the resolved value. They have access to `this.getData()` to read other field values and `this.setError()` to set validation errors.

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:4-19]()

## Cart and Item Class Architecture

### Item Class

The `Item` class represents a single product in the cart. It extends `DataObject` and maintains a reference to its parent `Cart` instance.

```mermaid
graph TB
    Item["Item (extends DataObject)"]
    ItemFields["Item Fields Registry"]
    ProductLoader["Product Loader Function"]
    Product["Product Data"]
    
    Item -->|"getValueSync('cartItemFields')"| ItemFields
    Item -->|"getProduct()"| ProductLoader
    ProductLoader -->|"loads"| Product
    
    ItemFields -->|"includes"| BaseFields["Base Fields<br/>registerCartItemBaseFields"]
    ItemFields -->|"includes"| PromotionFields["Promotion Fields<br/>registerCartItemPromotionFields"]
    ItemFields -->|"includes"| TaxFields["Tax Fields<br/>registerCartItemTaxPercentField"]
    
    style Item fill:#f9f9f9
    style ItemFields fill:#f0f0f0
```

**Key Responsibilities:**
- Load and cache product data via `getProduct()`
- Resolve item-specific fields (SKU, price, quantity, taxes, discounts)
- Validate stock availability and quantity constraints
- Calculate line totals and tax amounts

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:11-38]()

### Cart Class

The `Cart` class represents the shopping cart and manages a collection of `Item` instances. It extends `DataObject` to handle cart-level calculations.

```mermaid
graph TB
    Cart["Cart (extends DataObject)"]
    CartFields["Cart Fields Registry"]
    Items["Array&lt;Item&gt;"]
    
    Cart -->|"getValueSync('cartFields')"| CartFields
    Cart -->|"manages"| Items
    
    CartFields -->|"includes"| BaseCartFields["Base Cart Fields<br/>registerCartBaseFields"]
    CartFields -->|"includes"| PromotionCartFields["Promotion Cart Fields<br/>registerCartPromotionFields"]
    CartFields -->|"includes"| ShippingFields["Shipping Fields<br/>registerCartShippingFields"]
    
    Cart -.->|"addItem()"| AddCartItem["addCartItem service"]
    Cart -.->|"removeItem()"| RemoveCartItem["removeCartItem service"]
    Cart -.->|"updateItemQty()"| UpdateCartItemQty["updateCartItemQty service"]
    
    style Cart fill:#f9f9f9
    style CartFields fill:#f0f0f0
```

**Key Responsibilities:**
- Manage cart items collection
- Delegate item operations to service functions (`addCartItem`, `removeCartItem`, `updateCartItemQty`)
- Resolve cart-level fields (subtotals, taxes, shipping, grand total)
- Handle coupon application and discount calculations
- Maintain customer and address information

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:40-176]()

## Field Registry System

Fields are registered to the `Cart` and `Item` classes through the processor registry pattern. Modules can add fields by calling `addProcessor` with the appropriate registry key.

### Field Registration Pattern

```mermaid
sequenceDiagram
    participant Module as "Module Bootstrap"
    participant Registry as "Processor Registry"
    participant CartClass as "Cart/Item Constructor"
    participant DataObject as "DataObject Build"
    
    Module->>Registry: addProcessor('cartItemFields', registerFunction)
    Module->>Registry: addProcessor('cartFields', registerFunction)
    
    Note over Module,Registry: Registration Phase (Bootstrap)
    
    CartClass->>Registry: getValueSync('cartItemFields')
    Registry->>CartClass: return merged field definitions
    CartClass->>DataObject: new DataObject(fields, initialData)
    
    Note over CartClass,DataObject: Construction Phase
    
    DataObject->>DataObject: build()
    
    Note over DataObject: Field Resolution Phase
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:1-39](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:16-18,42-43]()

### Example Field Registrations

The promotion module registers additional fields for cart items:

```javascript
// From promotion/bootstrap.js
addProcessor('cartFields', registerCartPromotionFields, 0);
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);
```

The base checkout module registers fundamental item fields:

```javascript
// From registerCartItemBaseFields.js
{
  key: 'product_price',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      const catalogPriceInclTax = getConfig('pricing.tax.price_including_tax', false);
      if (catalogPriceInclTax) {
        const taxAmount = calculateTaxAmount(
          this.getData('tax_percent'),
          product.price,
          1,
          true
        );
        return toPrice(product.price - taxAmount);
      } else {
        return toPrice(product.price);
      }
    }
  ],
  dependencies: ['product_id', 'tax_percent']
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:140-163](), [packages/evershop/src/modules/promotion/bootstrap.js:23-24]()

## Build Process and Field Resolution

The build process is the core of the DataObject pattern. When `build()` is called, it executes all field resolvers in order, respecting field dependencies.

### Build Process Flow

```mermaid
flowchart TD
    Start["setData(key, value) called"]
    CheckBuilding{"isBuilding?"}
    SetTrigger["Set triggeredField and requestedValue"]
    CheckEqual{"Current value equals new value?"}
    SaveState["Save current data state"]
    Build["build() process"]
    IterateFields["Iterate through all fields"]
    CheckTrigger{"Field key === triggeredField?"}
    UseRequested["Use requestedValue"]
    UseCurrent["Use current data value"]
    ExecuteResolvers["Execute resolvers sequentially"]
    UpdateData["Update field in data"]
    Complete["Build complete"]
    Rollback["Rollback to saved state"]
    ThrowError["Throw error"]
    Return["Return resolved value"]
    
    Start --> CheckBuilding
    CheckBuilding -->|Yes| ThrowError
    CheckBuilding -->|No| SetTrigger
    SetTrigger --> CheckEqual
    CheckEqual -->|Yes| Return
    CheckEqual -->|No| SaveState
    SaveState --> Build
    Build --> IterateFields
    IterateFields --> CheckTrigger
    CheckTrigger -->|Yes| UseRequested
    CheckTrigger -->|No| UseCurrent
    UseRequested --> ExecuteResolvers
    UseCurrent --> ExecuteResolvers
    ExecuteResolvers -->|Success| UpdateData
    ExecuteResolvers -->|Error| Rollback
    UpdateData -->|More fields| IterateFields
    UpdateData -->|Done| Complete
    Rollback --> ThrowError
    Complete --> Return
    
    style Build fill:#e3f2fd
    style SaveState fill:#fff3e0
    style Rollback fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55](), [packages/evershop/src/modules/checkout/services/cart/DataObject.js:82-107]()

### Build Process Implementation Details

The `build()` method in DataObject:

1. **State Preservation:** Saves current data state for potential rollback [packages/evershop/src/modules/checkout/services/cart/DataObject.js:27]()
2. **Error Clearing:** Resets error state before building [packages/evershop/src/modules/checkout/services/cart/DataObject.js:31]()
3. **Field Iteration:** Processes each field in registration order [packages/evershop/src/modules/checkout/services/cart/DataObject.js:33-46]()
4. **Triggered Field Detection:** Uses `requestedValue` for the triggered field, current data for others [packages/evershop/src/modules/checkout/services/cart/DataObject.js:35-38]()
5. **Resolver Execution:** Executes resolver functions sequentially, passing value through pipeline [packages/evershop/src/modules/checkout/services/cart/DataObject.js:40-44]()
6. **Rollback on Error:** Reverts to saved state if any resolver throws [packages/evershop/src/modules/checkout/services/cart/DataObject.js:48-54]()

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55]()

### Field Dependencies

Fields can declare dependencies on other fields using the `dependencies` array. While the build process doesn't enforce execution order based on dependencies, they serve as documentation and can be used by extensions to understand field relationships.

Example from cart item base fields:

| Field | Dependencies | Purpose |
|-------|--------------|---------|
| `product_price` | `['product_id', 'tax_percent']` | Price depends on product data and tax configuration |
| `line_total` | `['final_price', 'qty']` | Line total depends on resolved price and quantity |
| `tax_amount` | `['discount_amount', 'tax_percent', 'final_price', 'qty']` | Tax depends on price, quantity, and discounts |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:162-163,274,216-222]()

## Error Handling

The DataObject pattern provides structured error handling through the `setError()` method. Resolvers can set field-specific errors without throwing exceptions.

### Error Management Flow

```mermaid
flowchart LR
    Resolver["Field Resolver"]
    CheckCondition{"Validation Failed?"}
    SetError["setError(key, message)"]
    ErrorsObject["errors Object"]
    HasError["hasError() returns true"]
    Export["export() includes errors"]
    
    Resolver --> CheckCondition
    CheckCondition -->|Yes| SetError
    CheckCondition -->|No| Continue["Continue Processing"]
    SetError --> ErrorsObject
    ErrorsObject --> HasError
    ErrorsObject --> Export
    
    style SetError fill:#ffebee
    style HasError fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:74-80,109-115]()

### Error Examples

Cart item quantity validation:

```javascript
// From registerCartItemBaseFields.js:249-265
{
  key: 'qty',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      if (product.manage_stock === true && product.qty < 1) {
        this.setError('qty', 'This item is out of stock');
      } else if (product.manage_stock === true && product.qty < qty) {
        this.setError('qty', 'We do not have enough stock');
      }
      return parseInt(qty, 10) ?? null;
    }
  ]
}
```

Product availability validation:

```javascript
// From registerCartItemBaseFields.js:36-45
{
  key: 'product_id',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      if (product.status === false) {
        this.setError('product_id', 'This product is not available');
      }
      return product.product_id;
    }
  ]
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:36-45,249-265]()

### Hierarchical Error Checking

The `Cart` class overrides `hasError()` to check both cart-level and item-level errors:

```mermaid
graph TD
    CartHasError["Cart.hasError()"]
    SuperHasError["super.hasError()"]
    HasItemError["hasItemError()"]
    IterateItems["Iterate through items"]
    ItemHasError["item.hasError()"]
    
    CartHasError --> SuperHasError
    CartHasError --> HasItemError
    HasItemError --> IterateItems
    IterateItems --> ItemHasError
    
    SuperHasError -->|"Cart errors"| Return["Return true if any"]
    ItemHasError -->|"Item errors"| Return
    
    style Return fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:148-163]()

## Cart Operations

The `Cart` class provides high-level operations that delegate to service functions. These operations trigger hooks and update the cart state.

### Cart Item Operations

| Method | Service Function | Description |
|--------|-----------------|-------------|
| `addItem(productID, qty, context)` | `addCartItem` | Adds a new item or increases quantity of existing item |
| `removeItem(uuid, context)` | `removeCartItem` | Removes an item from the cart |
| `updateItemQty(uuid, qty, action, context)` | `updateCartItemQty` | Updates item quantity (increase/decrease) |
| `createItem(productId, qty)` | N/A | Creates and builds an Item instance without persistence |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:64-141]()

### Cart Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Cart as "Cart Instance"
    participant Service as "Service Function"
    participant Hooks as "Hook System"
    participant DB as "Database"
    participant Item as "Item Instance"
    
    Client->>Cart: addItem(productID, qty, context)
    Cart->>Service: addCartItem(this, productID, qty, context)
    Service->>Hooks: hookBefore('addCartItem')
    Hooks-->>Service: allow/block
    Service->>Service: Create or find existing item
    Service->>Item: new Item(cart, data)
    Service->>Item: build()
    Item-->>Service: built item
    Service->>DB: Insert/update cart_item
    DB-->>Service: saved
    Service->>Hooks: hookAfter('addCartItem')
    Service->>Cart: setData('items', updatedItems)
    Cart->>Cart: build()
    Service-->>Cart: return Item
    Cart-->>Client: return Item
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:64-67]()

## Cart Loading and Persistence

### Loading a Cart

The `getCart(uuid)` function loads a cart from the database and constructs the full object graph:

```mermaid
flowchart TD
    Start["getCart(uuid)"]
    LoadCart["Load cart from database"]
    CheckStatus{"Cart exists and active?"}
    CreateCart["new Cart(cartData)"]
    LoadItems["Load cart_item records"]
    CreateItems["Create Item instances"]
    BuildItems["Build each Item"]
    InitialItems["getValue('cartInitialItems')"]
    SetItems["cart.setData('items')"]
    Return["Return Cart"]
    Error["Throw 'Cart not found'"]
    
    Start --> LoadCart
    LoadCart --> CheckStatus
    CheckStatus -->|No| Error
    CheckStatus -->|Yes| CreateCart
    CreateCart --> LoadItems
    LoadItems --> CreateItems
    CreateItems --> BuildItems
    BuildItems --> InitialItems
    InitialItems --> SetItems
    SetItems --> Return
    
    style CreateCart fill:#e3f2fd
    style BuildItems fill:#e3f2fd
```

**Implementation Details:**

1. **Cart Loading:** Query `cart` table by UUID [packages/evershop/src/modules/checkout/services/cart/Cart.js:185-188]()
2. **Item Loading:** Query `cart_item` table filtered by `cart_id`, ordered by `cart_item_id DESC` [packages/evershop/src/modules/checkout/services/cart/Cart.js:191-194]()
3. **Item Construction:** Create `Item` instances for each record [packages/evershop/src/modules/checkout/services/cart/Cart.js:196-204]()
4. **Item Building:** Execute `build()` on each item to resolve all fields [packages/evershop/src/modules/checkout/services/cart/Cart.js:201]()
5. **Extension Point:** Apply `cartInitialItems` processor for extensions to modify items [packages/evershop/src/modules/checkout/services/cart/Cart.js:206-209]()

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:184-212]()

### Creating a New Cart

The `createNewCart(initialData)` function creates a cart without database persistence:

```javascript
async function createNewCart(initialData) {
  const cart = new Cart(initialData);
  await cart.build();
  return cart;
}
```

This is useful for guest carts or temporary cart calculations.

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:178-182]()

## Data Export

The DataObject pattern provides `export()` and `exportData()` methods for serializing cart data, typically for API responses or frontend consumption.

### Export Methods

| Method | Scope | Includes Errors | Special Handling |
|--------|-------|----------------|------------------|
| `export()` | Current object fields | As `errors` object | Uses `structuredClone` for deep copy |
| `exportData()` | Cart with items | Flattened array | Transforms item errors to array format |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:117-128](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:165-175]()

### Export Data Structure

```mermaid
graph LR
    Cart["Cart Object"]
    Export["exportData()"]
    CartData["Cart Fields"]
    Errors["errors: Array"]
    Items["items: Array"]
    ItemData["Item Fields"]
    ItemErrors["item.errors: Array"]
    
    Cart --> Export
    Export --> CartData
    Export --> Errors
    Export --> Items
    Items --> ItemData
    Items --> ItemErrors
    
    style Export fill:#f0f0f0
    style CartData fill:#e3f2fd
    style Items fill:#e3f2fd
```

Example exported structure:

```javascript
{
  uuid: "cart-uuid",
  customer_id: 123,
  sub_total: 100.00,
  grand_total: 110.00,
  errors: ["Coupon expired"],
  items: [
    {
      uuid: "item-uuid",
      product_sku: "PROD-001",
      qty: 2,
      product_price: 50.00,
      line_total: 100.00,
      errors: []
    }
  ]
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:165-175]()

## Extension Points

The Cart Service provides multiple extension points for modules to customize behavior:

### Field Registration Extension Points

| Registry Key | Purpose | Priority Pattern |
|-------------|---------|------------------|
| `cartFields` | Register cart-level fields | Numeric priority (lower executes first) |
| `cartItemFields` | Register item-level fields | Numeric priority (lower executes first) |
| `cartItemProductLoaderFunction` | Override product loading logic | Typically priority 1 |
| `cartInitialItems` | Transform items after loading | Numeric priority |

**Example Extension:**

```javascript
// From promotion/bootstrap.js
addProcessor('cartFields', registerCartPromotionFields, 0);
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);
addProcessor('couponLoaderFunction', () => async (couponCode) => {
  const coupon = await select()
    .from('coupon')
    .where('coupon', '=', couponCode)
    .load(pool);
  return coupon;
}, 0);
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:12-26]()

### Hook-Based Extension Points

Cart operations trigger hooks that allow extensions to:
- Validate operations before execution (`hookBefore`)
- Perform side effects after operations (`hookAfter`)
- Block operations by throwing errors
- Modify cart state

For detailed information about hook-based extensibility, see [Hooks and Processors](#6.3).

**Sources:** Referenced in high-level architecture diagrams

## Integration with Promotion System

The Cart Service integrates with the promotion system through field registration and calculation hooks. Discount calculations are executed during the field resolution process.

### Promotion Integration Flow

```mermaid
sequenceDiagram
    participant Cart
    participant ItemBuild as "Item.build()"
    participant DiscountField as "discount_amount Field"
    participant Validator as "couponValidator"
    participant Calculator as "discountCalculator"
    participant Coupon as "Coupon Data"
    
    Cart->>Cart: setData('coupon', couponCode)
    Cart->>ItemBuild: Rebuild items
    ItemBuild->>DiscountField: Resolve discount_amount
    DiscountField->>Validator: validateCoupon(cart, couponCode)
    Validator->>Coupon: Load coupon data
    Validator->>Validator: Run validator functions
    Validator-->>DiscountField: Valid/Invalid
    DiscountField->>Calculator: calculateDiscount(cart, coupon)
    Calculator->>Calculator: Run calculator functions
    Calculator->>Cart: Set discount on items
    Calculator-->>DiscountField: Complete
    DiscountField-->>ItemBuild: Resolved value
    ItemBuild-->>Cart: Items rebuilt
```

**Key Components:**

- **Coupon Validation:** Multiple validators check coupon eligibility (time, usage limits, customer groups, subtotal requirements, required products) [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:6-418]()
- **Discount Calculation:** Calculator functions apply discounts based on coupon type (percentage, fixed amount, product-specific, buy X get Y) [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:6-357]()
- **Field Dependencies:** Discount fields depend on price and quantity fields, ensuring correct calculation order

For detailed promotion logic, see [Promotion System](#4.2.4).

**Sources:** [packages/evershop/src/modules/promotion/services/couponValidator.js:1-34](), [packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12]()

## Integration with Tax System

Tax calculations are integrated through the `tax_percent` and `tax_amount` fields on cart items.

### Tax Calculation Integration

```mermaid
graph TB
    TaxPercentField["tax_percent Field"]
    TaxClassId["tax_class_id Field"]
    Address["Cart Address"]
    TaxRates["getTaxRates()"]
    CalculateTax["calculateTaxAmount()"]
    TaxAmountField["tax_amount Field"]
    
    TaxPercentField -->|"depends on"| TaxClassId
    TaxPercentField -->|"reads"| Address
    TaxPercentField --> TaxRates
    TaxRates -->|"returns percentage"| TaxPercentField
    
    TaxAmountField -->|"depends on"| TaxPercentField
    TaxAmountField -->|"depends on"| PriceFields["Price & Quantity Fields"]
    TaxAmountField --> CalculateTax
    CalculateTax -->|"applies tax"| TaxAmountField
    
    style TaxPercentField fill:#e3f2fd
    style TaxAmountField fill:#e3f2fd
```

**Tax Resolution Process:**

1. **Tax Percent Resolution:** Loads tax class, determines calculation address (billing/shipping/store), queries tax rates for that location [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:12-69]()
2. **Tax Amount Calculation:** Applies tax percentage to price considering discounts and configuration (price including/excluding tax) [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()
3. **Configuration Awareness:** Respects `pricing.tax.price_including_tax` setting for proper tax extraction/addition [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:145-159]()

**Sources:** [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:7-75](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

## Frontend Integration

The Cart Service is consumed by React components through the CartContext, which provides state management and operations.

### Frontend Cart Flow

```mermaid
graph LR
    CartContext["CartContext"]
    API["Cart REST API"]
    CartService["Cart Service"]
    DataObject["Cart DataObject"]
    
    Components["React Components"]
    MiniCart["MiniCart"]
    AddToCart["AddToCart"]
    ItemQuantity["ItemQuantity"]
    Coupon["Coupon"]
    
    Components --> CartContext
    MiniCart --> CartContext
    AddToCart --> CartContext
    ItemQuantity --> CartContext
    Coupon --> CartContext
    
    CartContext -->|"HTTP calls"| API
    API --> CartService
    CartService --> DataObject
    DataObject -->|"exportData()"| API
    API -->|"JSON response"| CartContext
    
    style CartContext fill:#e3f2fd
    style DataObject fill:#f0f0f0
```

**Frontend Components:**

- **MiniCart:** Displays cart icon with item count, dropdown with cart summary [packages/evershop/src/components/frontStore/cart/MiniCart.tsx:35-107]()
- **AddToCart:** Manages adding items to cart with validation [packages/evershop/src/components/frontStore/cart/AddToCart.tsx:36-108]()
- **ItemQuantity:** Provides quantity controls with debounced updates [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx:41-163]()
- **Coupon:** Handles coupon application and removal [packages/evershop/src/components/frontStore/Coupon.tsx:30-131]()

For detailed frontend architecture, see [React Context System](#7.1).

**Sources:** [packages/evershop/src/components/frontStore/cart/MiniCart.tsx:1-108](), [packages/evershop/src/components/frontStore/cart/AddToCart.tsx:1-109](), [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx:1-181](), [packages/evershop/src/components/frontStore/Coupon.tsx:1-132]()

---

