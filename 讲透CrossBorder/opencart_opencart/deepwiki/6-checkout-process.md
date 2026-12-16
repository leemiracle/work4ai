<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 6 Checkout Process · fetched 2026-11-17 -->

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/header.php](upload/admin/controller/common/header.php)
- [upload/admin/view/javascript/common.js](upload/admin/view/javascript/common.js)
- [upload/admin/view/stylesheet/stylesheet.css](upload/admin/view/stylesheet/stylesheet.css)
- [upload/admin/view/template/common/header.twig](upload/admin/view/template/common/header.twig)
- [upload/catalog/controller/account/address.php](upload/catalog/controller/account/address.php)
- [upload/catalog/controller/account/affiliate.php](upload/catalog/controller/account/affiliate.php)
- [upload/catalog/controller/account/edit.php](upload/catalog/controller/account/edit.php)
- [upload/catalog/controller/account/register.php](upload/catalog/controller/account/register.php)
- [upload/catalog/controller/account/wishlist.php](upload/catalog/controller/account/wishlist.php)
- [upload/catalog/controller/checkout/cart.php](upload/catalog/controller/checkout/cart.php)
- [upload/catalog/controller/checkout/checkout.php](upload/catalog/controller/checkout/checkout.php)
- [upload/catalog/controller/checkout/confirm.php](upload/catalog/controller/checkout/confirm.php)
- [upload/catalog/controller/checkout/payment_address.php](upload/catalog/controller/checkout/payment_address.php)
- [upload/catalog/controller/checkout/payment_method.php](upload/catalog/controller/checkout/payment_method.php)
- [upload/catalog/controller/checkout/register.php](upload/catalog/controller/checkout/register.php)
- [upload/catalog/controller/checkout/shipping_address.php](upload/catalog/controller/checkout/shipping_address.php)
- [upload/catalog/controller/checkout/shipping_method.php](upload/catalog/controller/checkout/shipping_method.php)
- [upload/catalog/controller/common/cart.php](upload/catalog/controller/common/cart.php)
- [upload/catalog/controller/common/header.php](upload/catalog/controller/common/header.php)
- [upload/catalog/model/checkout/cart.php](upload/catalog/model/checkout/cart.php)
- [upload/catalog/model/cms/antispam.php](upload/catalog/model/cms/antispam.php)
- [upload/catalog/model/cms/topic.php](upload/catalog/model/cms/topic.php)
- [upload/catalog/model/design/banner.php](upload/catalog/model/design/banner.php)
- [upload/catalog/model/design/layout.php](upload/catalog/model/design/layout.php)
- [upload/catalog/model/design/theme.php](upload/catalog/model/design/theme.php)
- [upload/catalog/model/design/translation.php](upload/catalog/model/design/translation.php)
- [upload/catalog/view/javascript/common.js](upload/catalog/view/javascript/common.js)
- [upload/catalog/view/template/checkout/cart.twig](upload/catalog/view/template/checkout/cart.twig)
- [upload/catalog/view/template/checkout/cart_list.twig](upload/catalog/view/template/checkout/cart_list.twig)
- [upload/catalog/view/template/checkout/checkout.twig](upload/catalog/view/template/checkout/checkout.twig)
- [upload/catalog/view/template/checkout/confirm.twig](upload/catalog/view/template/checkout/confirm.twig)
- [upload/catalog/view/template/checkout/payment_address.twig](upload/catalog/view/template/checkout/payment_address.twig)
- [upload/catalog/view/template/checkout/payment_method.twig](upload/catalog/view/template/checkout/payment_method.twig)
- [upload/catalog/view/template/checkout/register.twig](upload/catalog/view/template/checkout/register.twig)
- [upload/catalog/view/template/checkout/shipping_address.twig](upload/catalog/view/template/checkout/shipping_address.twig)
- [upload/catalog/view/template/checkout/shipping_method.twig](upload/catalog/view/template/checkout/shipping_method.twig)
- [upload/extension/opencart/catalog/controller/payment/bank_transfer.php](upload/extension/opencart/catalog/controller/payment/bank_transfer.php)
- [upload/extension/opencart/catalog/controller/payment/cheque.php](upload/extension/opencart/catalog/controller/payment/cheque.php)
- [upload/extension/opencart/catalog/controller/payment/cod.php](upload/extension/opencart/catalog/controller/payment/cod.php)
- [upload/extension/opencart/catalog/controller/payment/free_checkout.php](upload/extension/opencart/catalog/controller/payment/free_checkout.php)
- [upload/extension/opencart/catalog/model/payment/bank_transfer.php](upload/extension/opencart/catalog/model/payment/bank_transfer.php)
- [upload/extension/opencart/catalog/model/payment/cheque.php](upload/extension/opencart/catalog/model/payment/cheque.php)
- [upload/extension/opencart/catalog/model/payment/cod.php](upload/extension/opencart/catalog/model/payment/cod.php)
- [upload/extension/opencart/catalog/model/payment/free_checkout.php](upload/extension/opencart/catalog/model/payment/free_checkout.php)
- [upload/extension/opencart/catalog/model/total/coupon.php](upload/extension/opencart/catalog/model/total/coupon.php)
- [upload/extension/opencart/catalog/model/total/credit.php](upload/extension/opencart/catalog/model/total/credit.php)
- [upload/extension/opencart/catalog/model/total/handling.php](upload/extension/opencart/catalog/model/total/handling.php)
- [upload/extension/opencart/catalog/model/total/low_order_fee.php](upload/extension/opencart/catalog/model/total/low_order_fee.php)
- [upload/extension/opencart/catalog/model/total/reward.php](upload/extension/opencart/catalog/model/total/reward.php)
- [upload/extension/opencart/catalog/model/total/shipping.php](upload/extension/opencart/catalog/model/total/shipping.php)
- [upload/extension/opencart/catalog/model/total/sub_total.php](upload/extension/opencart/catalog/model/total/sub_total.php)
- [upload/extension/opencart/catalog/model/total/tax.php](upload/extension/opencart/catalog/model/total/tax.php)
- [upload/extension/opencart/catalog/model/total/total.php](upload/extension/opencart/catalog/model/total/total.php)
- [upload/system/vendor.php](upload/system/vendor.php)

</details>



This document details the checkout process in OpenCart, covering the complete flow from shopping cart to order confirmation. The checkout process is a critical component of the e-commerce platform that handles customer registration/login, address collection, shipping and payment method selection, and order creation.

## 1. Checkout Process Overview

The OpenCart checkout process consists of a series of steps that customers must complete to place an order. The system is designed to be flexible and can be configured to accommodate different business requirements.

```mermaid
flowchart TD
    A["Cart Page (checkout/cart)"] --> B{"Customer Logged In?"}
    B -- "No" --> C["Customer Login or Registration (checkout/register)"]
    B -- "Yes" --> D["Payment Address (checkout/payment_address)"]
    C --> D
    D --> E{"Shipping Required?"}
    E -- "Yes" --> F["Shipping Address (checkout/shipping_address)"]
    E -- "No" --> H
    F --> G["Shipping Method Selection (checkout/shipping_method)"]
    G --> H["Payment Method Selection (checkout/payment_method)"]
    H --> I["Order Confirmation (checkout/confirm)"]
    I --> J["Order Success"]
```

The checkout flow is controlled by the main checkout controller which loads different components based on the user's progress through the checkout process.

Sources:
- [upload/catalog/controller/checkout/checkout.php:1-78]()
- [upload/catalog/view/template/checkout/checkout.twig:1-39]()

## 2. Checkout Entry Point

The main controller that orchestrates the checkout process is `Opencart\Catalog\Controller\Checkout\Checkout`. This controller validates the cart and loads the appropriate components for each step.

### Code Entity Space Mapping

| Component | Controller Class | Key Function |
| :--- | :--- | :--- |
| **Registration** | `Opencart\Catalog\Controller\Checkout\Register` | `index()`, `save()` |
| **Payment Address** | `Opencart\Catalog\Controller\Checkout\PaymentAddress` | `index()`, `save()` |
| **Shipping Address** | `Opencart\Catalog\Controller\Checkout\ShippingAddress` | `index()`, `save()` |
| **Shipping Method** | `Opencart\Catalog\Controller\Checkout\ShippingMethod` | `getMethods()`, `save()` |
| **Payment Method** | `Opencart\Catalog\Controller\Checkout\PaymentMethod` | `getMethods()`, `save()` |
| **Confirm** | `Opencart\Catalog\Controller\Checkout\Confirm` | `index()`, `confirm()` |

The checkout controller performs key validations before allowing checkout:
- Verifies that the cart has products via `$this->cart->hasProducts()` [upload/catalog/controller/checkout/checkout.php:40]().
- Checks product stock availability via `$this->cart->hasStock()` [upload/catalog/controller/checkout/checkout.php:44]().
- Ensures minimum quantity requirements are met via `$this->cart->hasMinimum()` [upload/catalog/controller/checkout/checkout.php:48]().

Sources:
- [upload/catalog/controller/checkout/checkout.php:40-66]()
- [upload/catalog/controller/checkout/register.php:10-16]()
- [upload/catalog/controller/checkout/confirm.php:10-16]()

## 3. Customer Authentication and Registration

### 3.1 Registration and Guest Checkout
The `checkout/register` controller handles both account creation and guest checkout. It checks if guest checkout is allowed based on `config_checkout_guest` and whether the cart contains downloads or subscriptions [upload/catalog/controller/checkout/register.php:26]().

```mermaid
flowchart LR
    subgraph "checkout/register.php"
    Save["save()"]
    Validate["Validation Logic"]
    end
    
    subgraph "Session & DB"
    Sess["$this->session->data['customer']"]
    DBCust["Table: oc_customer"]
    end

    Save -->|Validate| Validate
    Validate -->|Success| Sess
    Validate -->|If Register| DBCust
```

Sources:
- [upload/catalog/controller/checkout/register.php:26-31]()
- [upload/catalog/controller/checkout/register.php:126-140]()
- [upload/catalog/view/template/checkout/register.twig:6-17]()

## 4. Address Management

OpenCart separates payment and shipping addresses. For physical products, both are required; for digital products, only payment is needed.

- **Payment Address**: Managed by `Opencart\Catalog\Controller\Checkout\PaymentAddress`. It allows selecting an existing address from the address book or adding a new one [upload/catalog/controller/checkout/payment_address.php:14-20]().
- **Shipping Address**: Managed by `Opencart\Catalog\Controller\Checkout\ShippingAddress`. It is only invoked if `$this->cart->hasShipping()` returns true [upload/catalog/controller/checkout/confirm.php:42]().

Sources:
- [upload/catalog/controller/checkout/payment_address.php:14-62]()
- [upload/catalog/controller/checkout/shipping_address.php:14-71]()

## 5. Shipping and Payment Methods

### 5.1 Shipping Method Selection
The `ShippingMethod` controller retrieves quotes from enabled shipping extensions.
1. `getMethods()` calls the `quote` method of each enabled shipping extension [upload/catalog/controller/checkout/shipping_method.php:66]().
2. `save()` stores the selected `shipping_method` in `$this->session->data` [upload/catalog/controller/checkout/shipping_method.php:126]().

### 5.2 Payment Method Selection
Similarly, `PaymentMethod` controller:
1. `getMethods()` filters available payment methods based on the payment address [upload/catalog/controller/checkout/payment_method.php:104]().
2. `save()` stores the selected `payment_method` and handles the "Agree to Terms" validation [upload/catalog/controller/checkout/payment_method.php:147]().

Sources:
- [upload/catalog/controller/checkout/shipping_method.php:35-77]()
- [upload/catalog/controller/checkout/payment_method.php:58-115]()
- [upload/catalog/view/template/checkout/payment_method.twig:1-20]()

## 6. Order Confirmation

The `Opencart\Catalog\Controller\Checkout\Confirm` controller is the final gate. It performs a comprehensive validation of the entire session state.

### 6.1 Final Validation Logic
The controller verifies:
- Customer session data [upload/catalog/controller/checkout/confirm.php:32]().
- Cart products, stock, and minimums [upload/catalog/controller/checkout/confirm.php:37]().
- Shipping address/method if shipping is required [upload/catalog/controller/checkout/confirm.php:42-51]().
- Payment address and method [upload/catalog/controller/checkout/confirm.php:60-67]().
- Agreement to store terms [upload/catalog/controller/checkout/confirm.php:70]().

### 6.2 Order Creation
If valid, the controller populates `$order_data` and interacts with `Opencart\Catalog\Model\Checkout\Order`.

```mermaid
sequenceDiagram
    participant C as checkout/confirm
    participant M as model/checkout/order
    participant DB as Database (oc_order)
    
    C->>C: Prepare $order_data (totals, products, addresses)
    C->>M: addOrder($order_data)
    M->>DB: INSERT INTO oc_order
    M-->>C: Returns order_id
    C->>C: Store order_id in Session
```

Sources:
- [upload/catalog/controller/checkout/confirm.php:16-88]()
- [upload/catalog/controller/checkout/confirm.php:91-283]()

## 7. Cart and Total Calculations

The checkout process relies on the `Cart` library and `checkout/cart` model to calculate totals.

- **Product Retrieval**: `Opencart\Catalog\Model\Checkout\Cart::getProducts()` handles the complex logic of fetching products, options, and applying discounts/specials [upload/catalog/model/checkout/cart.php:22-189]().
- **Totals Pipeline**: Order totals (subtotal, tax, shipping, total) are calculated by iterating through enabled "total" extensions [upload/catalog/controller/checkout/cart.php:185-195]().

Sources:
- [upload/catalog/model/checkout/cart.php:22-189]()
- [upload/catalog/system/library/cart/cart.php:75-150]()
- [upload/catalog/controller/checkout/cart.php:167-181]()

## 8. Subscription Handling

If the cart contains subscription products, the checkout enforces specific rules:
- **Registration**: Guest checkout is disabled if a subscription is present [upload/catalog/controller/checkout/register.php:26]().
- **Display**: Subscription trial and duration text is generated using the language system [upload/catalog/controller/checkout/cart.php:143-153]().
- **Order Data**: Subscription details are mapped into the order product data during the confirm step [upload/catalog/controller/checkout/confirm.php:263-270]().

Sources:
- [upload/catalog/controller/checkout/cart.php:143-153]()
- [upload/catalog/controller/checkout/register.php:26]()
- [upload/catalog/controller/checkout/confirm.php:263-270]()

---

