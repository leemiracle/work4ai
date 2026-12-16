<!-- source: DeepWiki mcp.deepwiki.com · repo aimeos/aimeos-laravel · page 8 Facades · fetched 2026-11-17 -->

# Facades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Facades/Attribute.php](src/Facades/Attribute.php)
- [src/Facades/Basket.php](src/Facades/Basket.php)
- [src/Facades/Catalog.php](src/Facades/Catalog.php)
- [src/Facades/Cms.php](src/Facades/Cms.php)
- [src/Facades/Customer.php](src/Facades/Customer.php)
- [src/Facades/Locale.php](src/Facades/Locale.php)
- [src/Facades/Order.php](src/Facades/Order.php)
- [src/Facades/Product.php](src/Facades/Product.php)
- [src/Facades/Service.php](src/Facades/Service.php)
- [src/Facades/Stock.php](src/Facades/Stock.php)
- [src/Facades/Subscription.php](src/Facades/Subscription.php)

</details>



Facades in the Aimeos Laravel e-commerce framework provide a simplified, static interface to access the underlying frontend controllers. They serve as convenient entry points for developers to interact with core Aimeos services while maintaining Laravel's elegant syntax. This document covers all available facades, their purpose, and how to use them effectively in your application.

## Purpose and Scope

Aimeos facades are built on top of Laravel's facade system and give you access to core e-commerce functionality like product management, order processing, customer management, and more. They abstract away the complexity of obtaining and configuring controller instances, enabling a clean syntax for common operations.

For information about helper functions that provide similar functionality, see [Helper Functions](#7).

## Available Facades

The Aimeos package provides a comprehensive set of facades that map to frontend controllers, each responsible for a specific domain in the e-commerce framework. All facades are located in the `Aimeos\Shop\Facades` namespace.

| Facade | Service Identifier | Controller Interface | Purpose |
|--------|-------------------|---------------------|---------|
| Attribute | aimeos.frontend.attribute | \Aimeos\Controller\Frontend\Attribute\Iface | Managing product attributes |
| Basket | aimeos.frontend.basket | \Aimeos\Controller\Frontend\Basket\Iface | Shopping cart operations |
| Catalog | aimeos.frontend.catalog | \Aimeos\Controller\Frontend\Catalog\Iface | Category handling |
| Cms | aimeos.frontend.cms | \Aimeos\Controller\Frontend\Product\Iface | Content management |
| Customer | aimeos.frontend.customer | \Aimeos\Controller\Frontend\Customer\Iface | Customer operations |
| Locale | aimeos.frontend.locale | \Aimeos\Controller\Frontend\Locale\Iface | Site and language handling |
| Order | aimeos.frontend.order | \Aimeos\Controller\Frontend\Order\Iface | Order processing |
| Product | aimeos.frontend.product | \Aimeos\Controller\Frontend\Product\Iface | Product operations |
| Service | aimeos.frontend.service | \Aimeos\Controller\Frontend\Service\Iface | Payment and delivery services |
| Stock | aimeos.frontend.stock | \Aimeos\Controller\Frontend\Stock\Iface | Stock level management |
| Subscription | aimeos.frontend.subscription | \Aimeos\Controller\Frontend\Subscription\Iface | Subscription handling |

Sources: [src/Facades/Attribute.php](), [src/Facades/Basket.php](), [src/Facades/Catalog.php](), [src/Facades/Cms.php](), [src/Facades/Customer.php](), [src/Facades/Locale.php](), [src/Facades/Order.php](), [src/Facades/Product.php](), [src/Facades/Service.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php]()

## How Facades Work in Aimeos

### Facade Architecture

```mermaid
classDiagram
    class IlluminateFacade {
        +static __callStatic()
        #static getFacadeAccessor()
        -static resolveFacadeInstance()
    }
    
    class AimeosFacade {
        #getFacadeAccessor(): string
    }
    
    class ProductFacade {
        #getFacadeAccessor(): string
    }
    
    class BasketFacade {
        #getFacadeAccessor(): string
    }
    
    class CustomerFacade {
        #getFacadeAccessor(): string
    }
    
    class FrontendController {
        +method1()
        +method2()
        +method3()
    }
    
    class ServiceContainer {
        +make(service: string): object
    }
    
    IlluminateFacade <|-- AimeosFacade
    AimeosFacade <|-- ProductFacade
    AimeosFacade <|-- BasketFacade
    AimeosFacade <|-- CustomerFacade
    
    IlluminateFacade ..> ServiceContainer: resolves service from
    ServiceContainer ..> FrontendController: returns instance of
```

Aimeos facades follow Laravel's facade pattern. The underlying mechanism works as follows:

1. Each facade extends Laravel's base `Illuminate\Support\Facades\Facade` class
2. The facade implements the `getFacadeAccessor()` method that returns a service identifier
3. When you call a method on the facade, Laravel resolves the service from the container
4. The method call is proxied to the resolved service instance

For example, the `Product` facade resolves to the product frontend controller registered with the service identifier `aimeos.frontend.product`.

Sources: [src/Facades/Product.php]()

### Integration with Aimeos Context

```mermaid
sequenceDiagram
    participant Developer
    participant Facade as "Aimeos Facade"
    participant Container as "Service Container"
    participant ShopServiceProvider as "ShopServiceProvider"
    participant Controller as "Frontend Controller"
    participant Context as "Aimeos Context"
    
    Developer->>Facade: Call static method
    Facade->>Container: Request service
    Container->>ShopServiceProvider: Resolve service binding
    ShopServiceProvider->>Controller: Create controller instance
    ShopServiceProvider->>Context: Get context
    Context->>Controller: Inject context
    Controller->>Facade: Return configured controller
    Facade->>Developer: Return result
```

When you use an Aimeos facade, the following process happens behind the scenes:

1. The static facade call is intercepted by Laravel's `__callStatic` method
2. The service container resolves the appropriate frontend controller
3. The controller is initialized with the Aimeos context containing configurations, database connections, and other dependencies
4. Your method call is executed on the fully configured controller
5. The result is returned to your code

This process abstracts away the complexity of manually creating and configuring controller instances.

## Using Facades in Your Code

### Basic Usage

To use Aimeos facades in your code, simply import the facade class and call methods on it:

```php
<?php
use Aimeos\Shop\Facades\Product;

// Get a list of products
$products = Product::uses(['text', 'price', 'media'])
    ->category(123)
    ->search();
```

### Product Operations Example

```php
<?php
use Aimeos\Shop\Facades\Product;

// Search for products with specific criteria
$products = Product::uses(['text', 'price', 'media'])
    ->text('search term')
    ->category(123)
    ->sort('name')
    ->slice(0, 10)
    ->search();
```

### Basket Operations Example

```php
<?php
use Aimeos\Shop\Facades\Basket;

// Add a product to the basket
$basket = Basket::get();
$basket = Basket::addProduct($basket, 123, 1);
```

### Order Retrieval Example

```php
<?php
use Aimeos\Shop\Facades\Order;

// Get list of orders for current user
$orders = Order::search();
```

## Facade Relationships

The following diagram illustrates how the different facades relate to each other and the overall Aimeos system:

```mermaid
graph TD
    subgraph "Frontend Controllers"
        Product["Product Controller"]
        Basket["Basket Controller"]
        Order["Order Controller"]
        Customer["Customer Controller"]
        Catalog["Catalog Controller"]
        Service["Service Controller"]
        Attribute["Attribute Controller"]
        Stock["Stock Controller"]
        Subscription["Subscription Controller"]
        Locale["Locale Controller"]
        Cms["CMS Controller"]
    end
    
    subgraph "Aimeos Facades"
        ProductFacade["Product Facade"]
        BasketFacade["Basket Facade"]
        OrderFacade["Order Facade"]
        CustomerFacade["Customer Facade"]
        CatalogFacade["Catalog Facade"]
        ServiceFacade["Service Facade"]
        AttributeFacade["Attribute Facade"]
        StockFacade["Stock Facade"]
        SubscriptionFacade["Subscription Facade"]
        LocaleFacade["Locale Facade"]
        CmsFacade["Cms Facade"]
    end
    
    subgraph "Application Code"
        Controllers["Laravel Controllers"]
        Commands["Artisan Commands"]
        Middleware["Middleware"]
        Views["Blade Views"]
    end
    
    ProductFacade --> Product
    BasketFacade --> Basket
    OrderFacade --> Order
    CustomerFacade --> Customer
    CatalogFacade --> Catalog
    ServiceFacade --> Service
    AttributeFacade --> Attribute
    StockFacade --> Stock
    SubscriptionFacade --> Subscription
    LocaleFacade --> Locale
    CmsFacade --> Cms
    
    Controllers --> ProductFacade
    Controllers --> BasketFacade
    Controllers --> OrderFacade
    Controllers --> CustomerFacade
    Controllers --> CatalogFacade
    
    Commands --> ProductFacade
    Commands --> CustomerFacade
    
    Views --> ProductFacade
    
    BasketFacade --> ProductFacade
    BasketFacade --> ServiceFacade
    OrderFacade --> BasketFacade
    
    Product --> Basket: "can be added to"
    Catalog --> Product: "contains"
    Service --> Basket: "is used in"
    Customer --> Order: "places"
    Order --> Subscription: "can create"
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Order.php](), [src/Facades/Customer.php](), [src/Facades/Catalog.php](), [src/Facades/Service.php](), [src/Facades/Attribute.php](), [src/Facades/Stock.php](), [src/Facades/Subscription.php](), [src/Facades/Locale.php](), [src/Facades/Cms.php]()

## Facade to Service Container Mapping

This diagram shows how facade names in your code map to service identifiers in the service container:

```mermaid
graph LR
    subgraph "Frontend Code"
        PF["Product::method()"]
        BF["Basket::method()"]
        OF["Order::method()"]
        CF["Customer::method()"]
        SF["Service::method()"]
    end
    
    subgraph "Service Container"
        PS["aimeos.frontend.product"]
        BS["aimeos.frontend.basket"]
        OS["aimeos.frontend.order"]
        CS["aimeos.frontend.customer"]
        SS["aimeos.frontend.service"]
    end
    
    subgraph "Controller Implementations"
        PI["ProductController"]
        BI["BasketController"]
        OI["OrderController"]
        CI["CustomerController"]
        SI["ServiceController"]
    end
    
    PF --> PS
    BF --> BS
    OF --> OS
    CF --> CS
    SF --> SS
    
    PS --> PI
    BS --> BI
    OS --> OI
    CS --> CI
    SS --> SI
```

Sources: [src/Facades/Product.php](), [src/Facades/Basket.php](), [src/Facades/Order.php](), [src/Facades/Customer.php](), [src/Facades/Service.php]()

## Best Practices

1. **Type Hinting**: When working with facades, use the correct return type in your docblocks to get proper IDE autocompletion:
   ```php
   /**
    * @return \Aimeos\Controller\Frontend\Product\Iface
    */
   public function getProducts()
   {
       return Product::uses(['text', 'price'])->search();
   }
   ```

2. **Dependency Injection**: Consider using dependency injection for testable code instead of facades in complex applications:
   ```php
   public function __construct(
       protected \Aimeos\Controller\Frontend\Product\Iface $productController
   ) {}
   ```

3. **Service Locator Pattern**: Facades implement the Service Locator pattern, which provides a convenient way to access services but can make dependencies less explicit. Use them judiciously.

4. **Method Chaining**: Most Aimeos controller methods support method chaining, allowing for expressive, fluent interfaces when using facades.

## Conclusion

Aimeos facades provide a convenient, static interface for accessing the core functionality of the e-commerce framework. They simplify common operations and maintain Laravel's elegant syntax while giving you access to powerful e-commerce capabilities. For more detailed information on the specific methods available for each controller, refer to the Aimeos API documentation.

For information on helper functions that provide similar functionality, see [Helper Functions](#7).
For information on using command-line tools instead of facades, see [Command Line Tools](#9).

---

