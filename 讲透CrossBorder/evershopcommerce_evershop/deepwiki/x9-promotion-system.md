<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · extra page Promotion System · fetched 2026-11-17 -->

# Promotion System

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

The Promotion System provides coupon-based discount functionality for the Evershop e-commerce platform. It validates coupon eligibility based on configurable rules (date ranges, usage limits, customer criteria, cart requirements) and applies various discount types (percentage, fixed amount, product-specific, buy-X-get-Y) to cart items. The system integrates with the Cart Field Resolution engine (see [Cart Field Resolution](#4.2.2)) to recalculate cart totals when coupons are applied or removed.

For information about the broader cart architecture and DataObject pattern, see [Cart Service and DataObject Pattern](#4.2.1). For checkout flow integration, see [Checkout Flow and GraphQL API](#4.2.3).

---

## Architecture Overview

The Promotion System operates through two primary registries: `couponValidatorFunctions` and `discountCalculatorFunctions`. During module bootstrap, the promotion module registers cart fields for coupon data, default validators for eligibility checks, and default calculators for discount computation. Extensions can add custom validators and calculators by appending to these registries.

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOT["promotion/bootstrap.js"]
        LOADER["couponLoaderFunction"]
        VALIDATORS["couponValidatorFunctions"]
        CALCULATORS["discountCalculatorFunctions"]
    end
    
    subgraph "Cart Field Registration"
        CART_PROMO_FIELDS["registerCartPromotionFields"]
        ITEM_PROMO_FIELDS["registerCartItemPromotionFields"]
        CART["Cart DataObject"]
        ITEM["Item DataObject"]
    end
    
    subgraph "Validation Flow"
        VALIDATE["validateCoupon(cart, couponCode)"]
        LOAD_COUPON["Load coupon from DB"]
        RUN_VALIDATORS["Execute validator functions"]
        VALIDATOR_1["generalValidator"]
        VALIDATOR_2["timeUsedValidator"]
        VALIDATOR_3["customerGroupValidator"]
        VALIDATOR_N["..."]
    end
    
    subgraph "Calculation Flow"
        CALCULATE["calculateDiscount(cart, coupon)"]
        RUN_CALCS["Execute calculator functions"]
        CALC_1["percentageDiscountToEntireOrderCalculator"]
        CALC_2["fixedDiscountToEntireOrderCalculator"]
        CALC_3["discountToSpecificProductsCalculator"]
        CALC_4["buyXGetYCalculator"]
    end
    
    BOOT --> LOADER
    BOOT --> VALIDATORS
    BOOT --> CALCULATORS
    BOOT --> CART_PROMO_FIELDS
    BOOT --> ITEM_PROMO_FIELDS
    
    CART_PROMO_FIELDS --> CART
    ITEM_PROMO_FIELDS --> ITEM
    
    VALIDATE --> LOAD_COUPON
    LOAD_COUPON --> RUN_VALIDATORS
    RUN_VALIDATORS --> VALIDATOR_1
    RUN_VALIDATORS --> VALIDATOR_2
    RUN_VALIDATORS --> VALIDATOR_3
    RUN_VALIDATORS --> VALIDATOR_N
    
    CALCULATE --> RUN_CALCS
    RUN_CALCS --> CALC_1
    RUN_CALCS --> CALC_2
    RUN_CALCS --> CALC_3
    RUN_CALCS --> CALC_4
    
    CALC_1 --> ITEM
    CALC_2 --> ITEM
    CALC_3 --> ITEM
    CALC_4 --> ITEM
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:1-39](), [packages/evershop/src/modules/promotion/services/couponValidator.js:1-34](), [packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12]()

---

## Module Bootstrap and Registry Configuration

The promotion module's bootstrap file registers core processors and field definitions using the `addProcessor` API. The `couponLoaderFunction` processor loads coupon data from the database, while `couponValidatorFunctions` and `discountCalculatorFunctions` hold arrays of validation and calculation functions.

| Processor Key | Function | Priority | Purpose |
|---------------|----------|----------|---------|
| `couponLoaderFunction` | Anonymous function | 0 | Loads coupon from `coupon` table by code |
| `cartFields` | `registerCartPromotionFields` | 0 | Adds `coupon` and `discount_amount` fields to Cart |
| `cartItemFields` | `registerCartItemPromotionFields` | 11 | Adds `discount_amount` field to Item |
| `couponValidatorFunctions` | `registerDefaultValidators` | Default | Registers validation functions |
| `discountCalculatorFunctions` | `registerDefaultCalculators` | Default | Registers calculator functions |
| `couponCollectionFilters` | `registerDefaultCouponCollectionFilters` | 1 | Adds filters for coupon admin grid |

```mermaid
graph LR
    subgraph "bootstrap.js"
        AP1["addProcessor('couponLoaderFunction', ...)"]
        AP2["addProcessor('cartFields', registerCartPromotionFields)"]
        AP3["addProcessor('cartItemFields', registerCartItemPromotionFields)"]
        AP4["addProcessor('couponValidatorFunctions', registerDefaultValidators)"]
        AP5["addProcessor('discountCalculatorFunctions', registerDefaultCalculators)"]
    end
    
    subgraph "Registry Storage"
        REG["Global Processor Registry"]
    end
    
    subgraph "Field Definitions"
        CART_FIELDS["Cart Fields Array"]
        ITEM_FIELDS["Item Fields Array"]
    end
    
    AP1 --> REG
    AP2 --> REG
    AP3 --> REG
    AP4 --> REG
    AP5 --> REG
    
    REG --> CART_FIELDS
    REG --> ITEM_FIELDS
```

The `couponLoaderFunction` executes a simple query against the `coupon` table:

```javascript
// From bootstrap.js:14-19
async (couponCode) => {
  const coupon = await select()
    .from('coupon')
    .where('coupon', '=', couponCode)
    .load(pool);
  return coupon;
}
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:11-39]()

---

## Coupon Validation System

The `validateCoupon` function orchestrates multiple validator functions to determine coupon eligibility. Each validator receives the `Cart` instance and coupon object, returning `true` if the condition is satisfied. All validators must pass for the coupon to be considered valid.

```mermaid
graph TD
    START["validateCoupon(cart, couponCode)"]
    GET_VALIDATORS["getValueSync('couponValidatorFunctions', [])"]
    LOAD["couponLoader(couponCode)"]
    CHECK_EXISTS{"coupon exists?"}
    LOOP["Loop through validators"]
    RUN_VALIDATOR["await validator(cart, coupon)"]
    CHECK_RESULT{"validator returns true?"}
    SET_FLAG_FALSE["flag = false"]
    ALL_PASS{"all validators passed?"}
    RETURN_TRUE["return true"]
    RETURN_FALSE["return false"]
    
    START --> GET_VALIDATORS
    GET_VALIDATORS --> LOAD
    LOAD --> CHECK_EXISTS
    CHECK_EXISTS -->|No| RETURN_FALSE
    CHECK_EXISTS -->|Yes| LOOP
    LOOP --> RUN_VALIDATOR
    RUN_VALIDATOR --> CHECK_RESULT
    CHECK_RESULT -->|No| SET_FLAG_FALSE
    CHECK_RESULT -->|Yes| LOOP
    SET_FLAG_FALSE --> LOOP
    LOOP --> ALL_PASS
    ALL_PASS -->|Yes| RETURN_TRUE
    ALL_PASS -->|No| RETURN_FALSE
```

**Sources:** [packages/evershop/src/modules/promotion/services/couponValidator.js:10-33]()

### Default Validators

The promotion module provides comprehensive default validators covering common e-commerce scenarios:

| Validator | Purpose | Key Logic |
|-----------|---------|-----------|
| `generalValidator` | Status, amount, date range | Checks `status === true`, `discount_amount > 0`, and date within `start_date` to `end_date` |
| `timeUsedValidator` | Usage limits | Verifies `used_time < max_uses_time_per_coupon` and per-customer usage via `customer_coupon_use` table |
| `customerGroupValidator` | Customer group restrictions | Compares `cart.getData('customer_group_id')` against `coupon.user_condition.customer_group` array |
| `subTotalValidator` | Minimum order value | Compares cart subtotal against `coupon.condition.order_total` |
| `minimumQtyValidator` | Minimum item quantity | Checks `cart.getData('total_qty') >= coupon.condition.order_qty` |
| `requiredProductByCategoryValidator` | Category requirements | Validates cart contains required category IDs with minimum quantities |
| `requiredProductByCollectionValidator` | Collection requirements | Queries `product_collection` table to verify collection membership |
| `requiredProductByAttributeGroupValidator` | Attribute group requirements | Checks item `group_id` fields against required attribute groups |
| `requiredProductByPriceValidator` | Price range requirements | Uses `eval()` to apply comparison operators (`>`, `>=`, `<`, `<=`, `=`, `!=`) |
| `requiredProductBySkuValidator` | SKU requirements | Validates presence or absence of specific SKUs |
| `customerEmailValidator` | Email whitelist | Checks `cart.getData('customer_email')` against `coupon.user_condition.emails` array |
| `customerPurchasesAmountValidator` | Previous purchase amount | Queries `order` table for customer's total `grand_total` with `payment_status = 'paid'` |

```mermaid
graph TB
    subgraph "General Validators"
        GEN["generalValidator"]
        TIME["timeUsedValidator"]
        CUST_GROUP["customerGroupValidator"]
    end
    
    subgraph "Cart Value Validators"
        SUBTOTAL["subTotalValidator"]
        MIN_QTY["minimumQtyValidator"]
    end
    
    subgraph "Product Requirement Validators"
        CAT["requiredProductByCategoryValidator"]
        COLL["requiredProductByCollectionValidator"]
        ATTR["requiredProductByAttributeGroupValidator"]
        PRICE["requiredProductByPriceValidator"]
        SKU["requiredProductBySkuValidator"]
    end
    
    subgraph "Customer Validators"
        EMAIL["customerEmailValidator"]
        PURCHASES["customerPurchasesAmountValidator"]
    end
    
    GEN -->|"checks status, amount, dates"| COUPON_DB[("coupon table")]
    TIME -->|"queries usage"| USAGE_DB[("customer_coupon_use table")]
    PURCHASES -->|"queries orders"| ORDER_DB[("order table")]
    COLL -->|"queries collections"| PC_DB[("product_collection table")]
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:6-418]()

#### Validator Implementation Example

The `requiredProductByCategoryValidator` demonstrates the pattern for complex validation logic:

```javascript
// From registerDefaultValidators.js:103-149
async function requiredProductByCategoryValidator(cart, coupon) {
  let flag = true;
  const items = cart.getItems();
  const conditions = coupon.condition;
  const requiredProducts = conditions.required_products || [];
  
  for (let index = 0; index < requiredProducts.length; index += 1) {
    const condition = requiredProducts[index];
    const { operator } = condition;
    const { value } = condition;
    const minQty = parseInt(condition.qty, 10) || 1;
    let qty = 0;
    
    if (condition.key !== 'category') {
      continue;
    } else if (['IN', 'NOT IN'].includes(operator) && Array.isArray(value)) {
      const requiredCategoryIds = value.map((v) => parseInt(v.trim(), 10));
      if (operator === 'IN') {
        items.forEach((item) => {
          const categoryId = item.getData('category_id');
          if (requiredCategoryIds.includes(categoryId)) {
            qty += item.getData('qty');
          }
        });
      }
      // ... NOT IN logic
    }
    if (qty < minQty) {
      flag = false;
    }
  }
  return flag;
}
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:103-149]()

---

## Discount Calculation System

The `calculateDiscount` function executes registered calculator functions in sequence. Each calculator examines the coupon's `discount_type` field, applies the appropriate discount logic, and calls `item.setData('discount_amount', value)` on matching cart items. The DataObject's `build()` process then recalculates dependent fields like `tax_amount` and `final_price`.

```mermaid
sequenceDiagram
    participant Client
    participant calculateDiscount
    participant Registry
    participant Calculator
    participant Item
    participant DataObject
    
    Client->>calculateDiscount: calculateDiscount(cart, couponCode)
    calculateDiscount->>Registry: getValueSync('discountCalculatorFunctions')
    calculateDiscount->>Registry: getValueSync('couponLoaderFunction')
    calculateDiscount->>Registry: couponLoader(couponCode)
    Registry-->>calculateDiscount: coupon object
    
    loop For each calculator
        calculateDiscount->>Calculator: calculator(cart, coupon)
        Calculator->>Calculator: Check discount_type
        alt Matches this calculator
            Calculator->>Item: setData('discount_amount', amount)
            Item->>DataObject: build()
            DataObject-->>Item: Recalculate all fields
        else Does not match
            Calculator-->>calculateDiscount: return false
        end
    end
    
    calculateDiscount-->>Client: Discounts applied
```

**Sources:** [packages/evershop/src/modules/promotion/services/discountCalculator.js:3-11]()

### Discount Types and Calculators

| Discount Type | Calculator Function | Application Logic |
|---------------|---------------------|-------------------|
| `percentage_discount_to_entire_order` | `percentageDiscountToEntireOrderCalculator` | Distributes percentage discount proportionally across all items based on line totals |
| `fixed_discount_to_entire_order` | `fixedDiscountToEntireOrderCalculator` | Distributes fixed amount proportionally across all items, capped at cart subtotal |
| `fixed_discount_to_specific_products` | `discountToSpecificProductsCalculator` | Applies fixed per-unit discount to matching products up to `maxQty` |
| `percentage_discount_to_specific_products` | `discountToSpecificProductsCalculator` | Applies percentage discount to matching products up to `maxQty` |
| `buy_x_get_y` | `buyXGetYCalculator` | Applies discount to Y units when X+Y units are purchased |

```mermaid
graph TB
    subgraph "Entire Order Calculators"
        PERC_ORDER["percentageDiscountToEntireOrderCalculator"]
        FIXED_ORDER["fixedDiscountToEntireOrderCalculator"]
        DISTRIBUTE["Distribute discount proportionally<br/>by line_total / sub_total"]
        LAST_ITEM["Last item gets remainder<br/>to fix rounding errors"]
    end
    
    subgraph "Specific Product Calculator"
        SPEC_PROD["discountToSpecificProductsCalculator"]
        FILTER["Filter items by target_products config"]
        FILTER_CAT["category IN/NOT IN"]
        FILTER_COLL["collection IN/NOT IN"]
        FILTER_ATTR["attribute_group IN/NOT IN"]
        FILTER_PRICE["price >, <, =, !="]
        FILTER_SKU["sku IN/NOT IN"]
        APPLY_DISCOUNT["Apply discount up to maxQty"]
    end
    
    subgraph "Buy X Get Y Calculator"
        BUY_X["buyXGetYCalculator"]
        MATCH_SKU["Match items by SKU"]
        CHECK_QTY["Check qty >= buy_qty + get_qty"]
        CALC_UNITS["discountableUnits = floor(qty / buy_qty) * get_qty"]
        APPLY_MAX_Y["Apply discount capped at max_y"]
    end
    
    PERC_ORDER --> DISTRIBUTE
    FIXED_ORDER --> DISTRIBUTE
    DISTRIBUTE --> LAST_ITEM
    
    SPEC_PROD --> FILTER
    FILTER --> FILTER_CAT
    FILTER --> FILTER_COLL
    FILTER --> FILTER_ATTR
    FILTER --> FILTER_PRICE
    FILTER --> FILTER_SKU
    FILTER --> APPLY_DISCOUNT
    
    BUY_X --> MATCH_SKU
    MATCH_SKU --> CHECK_QTY
    CHECK_QTY --> CALC_UNITS
    CALC_UNITS --> APPLY_MAX_Y
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:6-357]()

#### Proportional Distribution Algorithm

The order-wide discount calculators distribute the total discount amount proportionally to avoid rounding errors. The last item receives the remainder to ensure the sum equals the intended discount:

```javascript
// From registerDefaultCalculators.js:29-56
items.forEach((item, index) => {
  let sharedDiscount = 0;
  if (index === items.length - 1) {
    const precision = getConfig('pricing.precision', '2');
    const precisionFix = 10 ** precision;
    sharedDiscount =
      (cartDiscountAmount * precisionFix - distributedAmount * precisionFix) /
      precisionFix;
    sharedDiscount = parseFloat(sharedDiscount.toFixed(precision));
  } else {
    const lineTotal = priceIncludingTax
      ? item.getData('line_total_incl_tax')
      : item.getData('line_total');
    sharedDiscount = toPrice(
      (lineTotal * cartDiscountAmount) / cartSubTotal,
      0
    );
  }
  discounts[item.getId()] = sharedDiscount;
  distributedAmount += sharedDiscount;
});
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:29-56]()

#### Buy X Get Y Logic

The `buyXGetYCalculator` implements tiered discounts based on quantity thresholds:

```javascript
// From registerDefaultCalculators.js:295-355
configs.forEach((row) => {
  const sku = row.sku ?? null;
  const buyQty = parseInt(row.buy_qty, 10) || null;
  const getQty = parseInt(row.get_qty, 10) || null;
  const maxY = row.max_y.trim() ? Math.max(parseInt(row.max_y, 10), 0) : 10000000;
  const discount = row.discount ? parseFloat(row.discount) || 0 : 100;
  
  for (let i = 0; i < items.length; i += 1) {
    const item = items[i];
    if (item.getData('product_sku') === sku.trim() && 
        item.getData('qty') >= buyQty + getQty) {
      const discountPerUnit = toPrice(
        (discount * item.getData('final_price_incl_tax')) / 100
      );
      const discountAbleUnits = Math.floor(item.getData('qty') / buyQty) * getQty;
      let discountAmount;
      if (discountAbleUnits < maxY) {
        discountAmount = toPrice(discountAbleUnits * discountPerUnit);
      } else {
        discountAmount = toPrice(discountPerUnit * maxY);
      }
      discounts[item.getId()] = discountAmount;
    }
  }
});
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:295-355]()

---

## Integration with Cart Field Resolution

The promotion system integrates seamlessly with the cart field resolution engine by registering `discount_amount` fields on both `Cart` and `Item` DataObjects. When a calculator calls `item.setData('discount_amount', value)`, the DataObject's `build()` process recalculates dependent fields based on registered dependencies.

```mermaid
graph LR
    subgraph "Promotion Fields"
        COUPON["coupon field (Cart)"]
        DISCOUNT_CART["discount_amount field (Cart)"]
        DISCOUNT_ITEM["discount_amount field (Item)"]
    end
    
    subgraph "Dependent Fields"
        TAX_AMT["tax_amount field (Item)"]
        FINAL_PRICE["final_price field (Item)"]
        SUBTOTAL["sub_total field (Cart)"]
        GRAND_TOTAL["grand_total field (Cart)"]
    end
    
    subgraph "Calculation Flow"
        CALC["calculateDiscount()"]
        SET_DATA["item.setData('discount_amount', value)"]
        BUILD["item.build()"]
        RESOLVE["Resolve dependencies"]
    end
    
    CALC --> SET_DATA
    SET_DATA --> DISCOUNT_ITEM
    SET_DATA --> BUILD
    BUILD --> RESOLVE
    
    DISCOUNT_ITEM -->|dependency| TAX_AMT
    DISCOUNT_ITEM -->|dependency| FINAL_PRICE
    TAX_AMT -->|dependency| SUBTOTAL
    FINAL_PRICE -->|dependency| SUBTOTAL
    SUBTOTAL -->|dependency| GRAND_TOTAL
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:22-55](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

### Tax Recalculation After Discount

The `tax_amount` field resolver in `registerCartItemBaseFields.js` accounts for discounts when calculating tax:

```javascript
// From registerCartItemBaseFields.js:196-223
{
  key: 'tax_amount',
  resolvers: [
    async function resolver() {
      const priceIncludingTax = getConfig('pricing.tax.price_including_tax', false);
      const discountAmount = this.getData('discount_amount');
      const discountAmountPerUnit = discountAmount / this.getData('qty');
      const finalPricePerUnit = priceIncludingTax
        ? this.getData('final_price_incl_tax') - discountAmountPerUnit
        : this.getData('final_price') - discountAmountPerUnit;
      return calculateTaxAmount(
        this.getData('tax_percent'),
        finalPricePerUnit,
        this.getData('qty'),
        priceIncludingTax
      );
    }
  ],
  dependencies: ['discount_amount', 'tax_percent', 'final_price', 'final_price_incl_tax', 'qty']
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

---

## Coupon Data Model

The `coupon` table stores coupon configuration with the following key columns:

| Column | Type | Purpose |
|--------|------|---------|
| `coupon` | string | Unique coupon code |
| `status` | boolean | Active/inactive status |
| `discount_type` | string | One of: `percentage_discount_to_entire_order`, `fixed_discount_to_entire_order`, `fixed_discount_to_specific_products`, `percentage_discount_to_specific_products`, `buy_x_get_y` |
| `discount_amount` | decimal | Amount or percentage value |
| `start_date` | timestamp | Coupon validity start |
| `end_date` | timestamp | Coupon validity end |
| `max_uses_time_per_coupon` | integer | Global usage limit |
| `max_uses_time_per_customer` | integer | Per-customer usage limit |
| `used_time` | integer | Current usage count |
| `condition` | JSON | Cart requirements: `order_total`, `order_qty`, `required_products`, `customer_group` |
| `user_condition` | JSON | Customer requirements: `emails`, `purchased`, `customer_group` |
| `target_products` | JSON | Product targeting for specific discount types: `maxQty`, `products` array |
| `buyx_gety` | JSON | Buy X Get Y configuration array |

The `customer_coupon_use` table tracks per-customer usage:

| Column | Type | Purpose |
|--------|------|---------|
| `customer_id` | integer | Foreign key to customer |
| `coupon` | string | Coupon code |
| `used_time` | integer | Number of times used |

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:44-53](), [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:134-140]()

---

## Frontend Integration

The frontend provides a `Coupon` render prop component that handles coupon application and removal through the `CartContext`.

```mermaid
graph TB
    subgraph "Frontend Components"
        COUPON_COMP["Coupon.tsx<br/>Render Prop Component"]
        CART_CTX["CartContext"]
        DISPATCH["CartDispatch"]
    end
    
    subgraph "Component State"
        LOCAL_ERROR["localError"]
        APPLIED["appliedCoupon from cart.data"]
        CAN_APPLY["canApplyCoupon"]
        CAN_REMOVE["canRemoveCoupon"]
    end
    
    subgraph "Actions"
        APPLY_ACTION["applyCoupon(code)"]
        REMOVE_ACTION["removeCoupon()"]
        CLEAR_ERROR["clearError()"]
    end
    
    subgraph "Backend API"
        APPLY_ENDPOINT["POST /api/cart/apply-coupon"]
        REMOVE_ENDPOINT["POST /api/cart/remove-coupon"]
        VALIDATE["validateCoupon()"]
        CALCULATE["calculateDiscount()"]
    end
    
    COUPON_COMP --> CART_CTX
    CART_CTX --> DISPATCH
    CART_CTX --> APPLIED
    
    APPLIED --> CAN_APPLY
    APPLIED --> CAN_REMOVE
    
    APPLY_ACTION --> DISPATCH
    REMOVE_ACTION --> DISPATCH
    CLEAR_ERROR --> DISPATCH
    
    DISPATCH --> APPLY_ENDPOINT
    DISPATCH --> REMOVE_ENDPOINT
    
    APPLY_ENDPOINT --> VALIDATE
    VALIDATE --> CALCULATE
```

**Sources:** [packages/evershop/src/components/frontStore/Coupon.tsx:1-132]()

### Coupon Component Usage

The `Coupon` component exposes state and actions through a render prop pattern:

```typescript
// From Coupon.tsx:8-28
export interface CouponState {
  isLoading: boolean;
  error: string | null;
  appliedCoupon: string | null;
  canApplyCoupon: boolean;
  canRemoveCoupon: boolean;
  hasActiveCoupon: boolean;
}

export interface CouponActions {
  applyCoupon: (code: string) => Promise<void>;
  removeCoupon: () => Promise<void>;
  clearError: () => void;
}

export interface CouponProps {
  onApplySuccess?: (couponCode: string) => void;
  onRemoveSuccess?: () => void;
  onError?: (error: string) => void;
  children: (state: CouponState, actions: CouponActions) => React.ReactNode;
}
```

The component validates state before dispatching actions:

```typescript
// From Coupon.tsx:54-88
const applyCoupon = useCallback(
  async (code: string) => {
    if (!canApplyCoupon || !code.trim()) {
      const errorMsg = !cartState.data
        ? _('Cart is not initialized')
        : hasActiveCoupon
        ? _('A coupon is already applied')
        : _('Please enter a coupon code');
      
      setLocalError(errorMsg);
      onError?.(errorMsg);
      return;
    }
    
    try {
      setLocalError(null);
      cartDispatch.clearError();
      await cartDispatch.applyCoupon(code.trim());
      onApplySuccess?.(code.trim());
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : _('Failed to apply coupon');
      setLocalError(errorMessage);
      onError?.(errorMessage);
    }
  },
  [canApplyCoupon, cartState.data, hasActiveCoupon, cartDispatch, onApplySuccess, onError]
);
```

**Sources:** [packages/evershop/src/components/frontStore/Coupon.tsx:54-88]()

---

## Extensibility

The promotion system supports extension through processor registration. Custom validators and calculators can be added by appending to the respective registries in an extension's bootstrap file.

### Adding a Custom Validator

```javascript
// In extension bootstrap.js
addProcessor('couponValidatorFunctions', (validators) => {
  return validators.concat([
    async function customMinimumMarginValidator(cart, coupon) {
      // Custom validation logic
      const items = cart.getItems();
      let totalMargin = 0;
      items.forEach(item => {
        const cost = item.getData('product_cost'); // Assuming field exists
        const price = item.getData('final_price');
        totalMargin += (price - cost) * item.getData('qty');
      });
      const requiredMargin = coupon.custom_condition?.minimum_margin || 0;
      return totalMargin >= requiredMargin;
    }
  ]);
});
```

### Adding a Custom Calculator

```javascript
// In extension bootstrap.js
addProcessor('discountCalculatorFunctions', (calculators) => {
  return calculators.concat([
    async function customTieredDiscountCalculator(cart, coupon) {
      if (coupon.discount_type !== 'custom_tiered_discount') {
        return false;
      }
      
      const items = cart.getItems();
      const tiers = coupon.custom_tiers || []; // [{min_qty: 5, discount: 10}, ...]
      
      await Promise.all(
        items.map(async (item) => {
          const qty = item.getData('qty');
          const applicableTier = tiers
            .filter(t => qty >= t.min_qty)
            .sort((a, b) => b.min_qty - a.min_qty)[0];
          
          if (applicableTier) {
            const discount = toPrice(
              (applicableTier.discount * item.getData('final_price') * qty) / 100
            );
            await item.setData('discount_amount', discount);
          }
        })
      );
      
      return true;
    }
  ]);
});
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:25-26]()

---

## Summary

The Promotion System implements a flexible, registry-based architecture for coupon validation and discount calculation. Validators enforce business rules through composable functions, while calculators apply discount logic and trigger cart field recalculation through the DataObject pattern. The system integrates with tax calculation, respects pricing configuration (`pricing.tax.price_including_tax`), and provides frontend components for user interaction. Extensions can add custom validators and calculators without modifying core code, maintaining the open-closed principle.

---

