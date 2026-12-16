<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 7 Attribute Management · fetched 2026-11-17 -->

# Attribute Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/Admin/src/Http/Requests/UserForm.php](packages/Webkul/Admin/src/Http/Requests/UserForm.php)
- [packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php)
- [packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php](packages/Webkul/AdminApi/src/ApiDataSource/Catalog/AttributeFamilyDataSource.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Category/src/Models/CategoryField.php](packages/Webkul/Category/src/Models/CategoryField.php)
- [packages/Webkul/Core/src/Config/visitor.php](packages/Webkul/Core/src/Config/visitor.php)
- [packages/Webkul/Core/src/Resources/lang/en_US/validation.php](packages/Webkul/Core/src/Resources/lang/en_US/validation.php)
- [packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php](packages/Webkul/Core/src/Rules/FileMimeExtensionMatch.php)
- [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php](packages/Webkul/Core/src/Rules/FileOrImageValidValue.php)

</details>



The Attribute Management system in UnoPim provides the foundation for defining and organizing product characteristics. Attributes are the building blocks that describe product features such as name, description, price, color, size, material, and many other properties. This page documents how attributes are structured, managed, and utilized within the UnoPim system.

For information about product management that uses these attributes, see [Product Management](#5).

## Core Concepts

Attributes in UnoPim are structured properties that define what kind of data can be stored for products. Each attribute has a specific type (text, select, boolean, etc.) and validation rules. Attributes are organized into groups, which are then assigned to attribute families. Products are created based on these attribute families.

```mermaid
graph TD
    subgraph "Attribute Management Structure"
        AF["Attribute Family"]
        AG["Attribute Group"]
        A["Attribute"]
        AO["Attribute Option"]
        
        AF -->|"contains"| AG
        AG -->|"contains"| A
        A -->|"may have"| AO
    end
    
    subgraph "Product Usage"
        P["Product"]
        PV["Product Value"]
        
        P -->|"belongs to"| AF
        P -->|"has values for"| A
        A -->|"defines"| PV
    end
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php](), [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php]()

## Attribute Model

The core of the attribute system is the `Attribute` model which defines the structure and behavior of product attributes.

```mermaid
classDiagram
    class Attribute {
        +string code
        +string type
        +boolean enable_wysiwyg
        +integer position
        +boolean is_required
        +boolean is_unique
        +string validation
        +string regex_pattern
        +boolean value_per_locale
        +boolean value_per_channel
        +attributeTypeFields
        +getValidationRules()
        +fieldTypeValidations()
        +isLocaleBasedAttribute()
        +isChannelBasedAttribute()
        +isLocaleAndChannelBasedAttribute()
    }
    class AttributeOption {
        +integer attribute_id
        +integer position
        +string admin_name
    }
    Attribute "1" -- "*" AttributeOption : has
    note for Attribute "TranslatableModel with name as translatable field"
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:20-426]()

## Attribute Types

UnoPim supports a wide range of attribute types to handle different kinds of product data. Each type maps to a specific database value field.

| Attribute Type | Database Field | Description |
|----------------|----------------|-------------|
| text | text_value | Simple text input |
| textarea | text_value | Multi-line text input |
| price | float_value | Price values with decimal validation |
| boolean | boolean_value | True/false values |
| select | integer_value | Single selection from predefined options |
| multiselect | text_value | Multiple selections from predefined options |
| datetime | datetime_value | Date and time values |
| date | date_value | Date values only |
| file | text_value | File uploads with validation |
| image | text_value | Image uploads with validation |
| checkbox | text_value | Multiple boolean values |

These mappings are defined in the `attributeTypeFields` property of the Attribute model:

```php
public $attributeTypeFields = [
    'text'        => 'text_value',
    'textarea'    => 'text_value',
    'price'       => 'float_value',
    'boolean'     => 'boolean_value',
    'select'      => 'integer_value',
    'multiselect' => 'text_value',
    'datetime'    => 'datetime_value',
    'date'        => 'date_value',
    'file'        => 'text_value',
    'image'       => 'text_value',
    'checkbox'    => 'text_value',
];
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:61-73]()

## Attribute Families and Groups

Attributes are organized into logical groups (like Basic Information, Media, Pricing, etc.) and these groups are combined into attribute families. Products are created based on attribute families, which determine what attributes a product will have.

```mermaid
graph TD
    subgraph "Attribute Organization"
        AF["AttributeFamily (e.g., Clothing)"]
        AG1["AttributeGroup (e.g., Basic Info)"]
        AG2["AttributeGroup (e.g., Media)"]
        AG3["AttributeGroup (e.g., Pricing)"]
        
        A1["Attribute: name (text)"]
        A2["Attribute: description (textarea)"]
        A3["Attribute: images (image)"]
        A4["Attribute: price (price)"]
        A5["Attribute: color (select)"]
        
        AF -->|"contains"| AG1
        AF -->|"contains"| AG2
        AF -->|"contains"| AG3
        
        AG1 -->|"contains"| A1
        AG1 -->|"contains"| A2
        AG1 -->|"contains"| A5
        AG2 -->|"contains"| A3
        AG3 -->|"contains"| A4
    end
```

Sources: [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php:65-163]()

## Validation System

UnoPim provides robust validation for attribute values based on the attribute type and configuration. The validation framework uses Laravel's validation system extended with custom rules.

### Basic Validation Rules

Validation rules are generated through the `getValidationRules()` method, which combines:

1. Type-specific validations
2. Required validation if `is_required` is true
3. Unique validation if `is_unique` is true
4. Custom validation based on the `validation` property

```php
public function getValidationRules(?string $currentChannelCode = null, ?string $currentLocaleCode = null, ?int $id = null, bool $withUniqueValidation = true)
{
    $validations = $this->fieldTypeValidations();
    
    $validations[] = $this->is_required ? 'required' : 'nullable';
    
    // Additional rules based on type and configuration...
    
    return $validations;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:152-188]()

### Type-Specific Validations

The `fieldTypeValidations()` method provides type-specific validation rules:

```mermaid
graph TD
    subgraph "Type-Specific Validation Rules"
        AT["Attribute Type"]
        
        BT["Boolean Type"]
        DT["Datetime Type"]
        DateT["Date Type"]
        ST["Select Type"]
        MST["Multiselect Type"]
        CT["Checkbox Type"]
        FT["File Type"]
        IT["Image Type"]
        GT["Gallery Type"]
        
        AT -->|"boolean"| BT["BooleanString rule"]
        AT -->|"datetime"| DT["date_format:Y-m-d H:i:s"]
        AT -->|"date"| DateT["date & date_format:Y-m-d"]
        AT -->|"select/multiselect"| ST["AttributeOptionRule"]
        AT -->|"checkbox"| CT["AttributeOptionRule"]
        AT -->|"file"| FT["FileOrImageValidValue"]
        AT -->|"image/gallery"| IT["FileOrImageValidValue with isImage=true"]
    end
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:385-425]()

### File and Image Validation

File and image attributes have specialized validation rules:

1. Size limits configurable in system settings
2. Mime type validation
3. Extension validation using `FileMimeExtensionMatch` rule
4. File existence checks for stored paths

```php
// Example of file/image validation rules generation
public function getValidationsOnlyMedia(): array
{
    $validations = [];

    if ($this->is_required) {
        $validations[] = 'required';
    }

    if ($this->type === 'file') {
        $validations[] = 'file';
        $validations[] = 'max:'.(core()->getConfigData('catalog.products.attribute.file_attribute_upload_size') ?? '2048');
    }

    if ($this->type === 'image') {
        $validations[] = 'file';
        $validations[] = 'mimes:bmp,jpeg,jpg,png';
        $retVal = core()->getConfigData('catalog.products.attribute.image_attribute_upload_size') ?? '2048';

        if ($retVal) {
            $validations[] = 'max:'.$retVal.'';
        }
    }

    $validations[] = new FileOrImageValidValue(isImage: $this->type != AttributeTypes::FILE_ATTRIBUTE_TYPE, isMultiple: $this->type === AttributeTypes::GALLERY_ATTRIBUTE_TYPE);

    return $validations;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:193-219](), [packages/Webkul/Core/src/Rules/FileOrImageValidValue.php:12-95]()

## Locale and Channel Support

Attributes can be configured to have different values based on:

1. **Locale** - Different values for different languages
2. **Channel** - Different values for different sales channels
3. **Both** - Different values for each locale-channel combination

This is controlled by the `value_per_locale` and `value_per_channel` flags in the Attribute model.

```mermaid
graph TD
    A["Attribute"]
    A -->|"value_per_locale=false<br>value_per_channel=false"| C["Common Value<br>(Same across all locales/channels)"]
    A -->|"value_per_locale=true<br>value_per_channel=false"| L["Locale-Specific Values<br>(Different per language)"]
    A -->|"value_per_locale=false<br>value_per_channel=true"| CH["Channel-Specific Values<br>(Different per channel)"]
    A -->|"value_per_locale=true<br>value_per_channel=true"| LCH["Channel-Locale Specific Values<br>(Different per channel-locale combination)"]
```

The Attribute model provides helper methods to determine attribute scope:

```php
public function isLocaleBasedAttribute(): bool
{
    return (bool) $this->value_per_locale;
}

public function isChannelBasedAttribute(): bool
{
    return (bool) $this->value_per_channel;
}

public function isLocaleAndChannelBasedAttribute(): bool
{
    return (bool) ($this->isLocaleBasedAttribute() && $this->isChannelBasedAttribute());
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:232-259]()

## Product Value Storage

Product values are stored in a structured JSON format in the database. The attribute system provides methods to access and set values in this structure based on the attribute's configuration.

### Value Storage Structure

```mermaid
graph TD
    PV["Product Values (JSON)"]
    
    C["common: {...}"]
    LS["locale_specific: {...}"]
    CS["channel_specific: {...}"]
    CLS["channel_locale_specific: {...}"]
    
    PV --> C
    PV --> LS
    PV --> CS
    PV --> CLS
    
    LS --> L1["en_US: { attr1: value, ... }"]
    LS --> L2["fr_FR: { attr1: value, ... }"]
    
    CS --> CH1["web: { attr2: value, ... }"]
    CS --> CH2["mobile: { attr2: value, ... }"]
    
    CLS --> CL1["web: { en_US: { attr3: value }, fr_FR: { attr3: value } }"]
    CLS --> CL2["mobile: { en_US: { attr3: value }, fr_FR: { attr3: value } }"]
```

### Value Access and Manipulation

The Attribute model provides helper methods for accessing and setting values:

1. `getValueFromProductValues()` - Retrieves a value from the product values structure
2. `setProductValue()` - Sets a value in the product values structure
3. `getFlatAttributeName()` - Gets the flat name for the attribute in forms
4. `getAttributeInputFieldName()` - Gets the formatted input name for forms
5. `getJsonPath()` - Gets the path used to access the value in JSON column 

```php
// Example of how attribute values are retrieved based on scope
public function getValueFromProductValues(
    array $values,
    string $currentChannelCode,
    string $currentLocaleCode
): mixed {
    if ($this->isLocaleAndChannelBasedAttribute()) {
        return $values['channel_locale_specific'][$currentChannelCode][$currentLocaleCode][$this->code] ?? null;
    }

    if ($this->isChannelBasedAttribute()) {
        return $values['channel_specific'][$currentChannelCode][$this->code] ?? null;
    }

    if ($this->isLocaleBasedAttribute()) {
        return $values['locale_specific'][$currentLocaleCode][$this->code] ?? null;
    }

    return $values['common'][$this->code] ?? null;
}
```

Sources: [packages/Webkul/Attribute/src/Models/Attribute.php:264-342]()

## Integration with Other Components

The attribute system integrates with various other components of the UnoPim system:

1. **Product Management** - Products are based on attribute families and store values for attributes
2. **Category Management** - Similar attribute concept is used for category fields
3. **ElasticSearch** - Attributes are indexed for efficient searching
4. **DataGrid** - Attributes can be configured to be usable in product data grids
5. **API** - Attributes are exposed through the API layer

The system also supports localization using the `astrotomic/laravel-translatable` package to provide multilingual capabilities for attribute names.

## Conclusion

The Attribute Management system provides a flexible and powerful foundation for defining product characteristics in UnoPim. By supporting various types of data, complex validation rules, and multi-locale/multi-channel scenarios, it enables the creation of rich product information structures that can meet diverse business requirements.

---

