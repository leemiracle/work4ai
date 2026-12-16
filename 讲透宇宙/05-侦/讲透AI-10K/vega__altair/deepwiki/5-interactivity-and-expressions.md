<!-- source: DeepWiki mcp.deepwiki.com · repo vega/altair · page 5 Interactivity and Expressions · fetched 2026-11-19 -->

# Interactivity and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [altair/expr/consts.py](altair/expr/consts.py)
- [altair/expr/core.py](altair/expr/core.py)
- [altair/expr/funcs.py](altair/expr/funcs.py)
- [doc/case_studies/index.rst](doc/case_studies/index.rst)
- [doc/case_studies/numpy-tooltip-images.rst](doc/case_studies/numpy-tooltip-images.rst)
- [doc/user_guide/data.rst](doc/user_guide/data.rst)
- [doc/user_guide/interactions/bindings_widgets.rst](doc/user_guide/interactions/bindings_widgets.rst)
- [doc/user_guide/interactions/expressions.rst](doc/user_guide/interactions/expressions.rst)
- [doc/user_guide/interactions/index.rst](doc/user_guide/interactions/index.rst)
- [doc/user_guide/interactions/jupyter_chart.rst](doc/user_guide/interactions/jupyter_chart.rst)
- [doc/user_guide/interactions/parameters.rst](doc/user_guide/interactions/parameters.rst)
- [doc/user_guide/marks/geoshape.rst](doc/user_guide/marks/geoshape.rst)
- [doc/user_guide/marks/index.rst](doc/user_guide/marks/index.rst)
- [doc/user_guide/marks/text.rst](doc/user_guide/marks/text.rst)
- [doc/user_guide/scale_resolve.rst](doc/user_guide/scale_resolve.rst)
- [doc/user_guide/times_and_dates.rst](doc/user_guide/times_and_dates.rst)
- [doc/user_guide/transform/pivot.rst](doc/user_guide/transform/pivot.rst)
- [tests/examples_arguments_syntax/interactive_column_selection.py](tests/examples_arguments_syntax/interactive_column_selection.py)
- [tests/examples_arguments_syntax/interval_selection_map_quakes.py](tests/examples_arguments_syntax/interval_selection_map_quakes.py)
- [tests/examples_arguments_syntax/maps_faceted_species.py](tests/examples_arguments_syntax/maps_faceted_species.py)
- [tests/examples_arguments_syntax/selection_zorder.py](tests/examples_arguments_syntax/selection_zorder.py)
- [tests/examples_methods_syntax/interactive_column_selection.py](tests/examples_methods_syntax/interactive_column_selection.py)
- [tests/examples_methods_syntax/interval_selection_map_quakes.py](tests/examples_methods_syntax/interval_selection_map_quakes.py)
- [tests/examples_methods_syntax/maps_faceted_species.py](tests/examples_methods_syntax/maps_faceted_species.py)
- [tests/expr/test_expr.py](tests/expr/test_expr.py)

</details>



This document provides a comprehensive overview of Altair's interactivity capabilities and expression system. It covers how to create interactive visualizations using parameters, conditions, filters, and expressions in Altair charts.

## 1. Overview of Interactivity Architecture

Altair offers a declarative grammar for both visualization and interaction, making it possible to create sophisticated interactive charts with minimal code. The interactivity system consists of several interconnected components:

Title: Altair Interactivity Architecture
```mermaid
flowchart TD
    subgraph InteractiveElements["Interactive Elements"]
        Parameters["Parameters"] --> |"accessed by"| Expressions["Expression System"]
        Parameters --> |"update"| VizComponents["Visualization Components"]
    end

    subgraph Parameters["Parameters"]
        VariableParams["Variable Parameters\nalt.param()"]
        SelectionParams["Selection Parameters\nalt.selection_point()\nalt.selection_interval()"]
    end

    subgraph VizComponents["Visualization Components"]
        Conditions["Conditions\nalt.when()"]
        Filters["Filters\ntransform_filter()"]
    end

    subgraph Bindings["Bindings"]
        Widgets["Widget Bindings\nalt.binding_*()"]
        Legends["Legend Bindings\nbind='legend'"]
        Scales["Scale Bindings\nbind='scales'"]
    end

    Bindings --> Parameters
    Expressions --> |"used in"| Conditions
    
    subgraph PythonAccess["Python Access"]
        JupyterChart["JupyterChart Class"]
    end
    
    JupyterChart --> |"observes"| Parameters
    JupyterChart --> |"updates"| Parameters
```

Sources:
- [doc/user_guide/interactions/index.rst:1-10]()
- [doc/user_guide/interactions/parameters.rst:8-142]()
- [doc/user_guide/interactions/expressions.rst:1-15]()

## 2. Parameter System: Variables and Selections

Parameters are the fundamental building blocks of interactivity in Altair. There are two types of parameters:

### 2.1 Variable Parameters
Variable parameters store simple values that can be reused throughout the chart and optionally bound to input elements using `alt.param` [doc/user_guide/interactions/parameters.rst:40-61]().

### 2.2 Selection Parameters
Selection parameters define data queries driven by interactive manipulation (mouse clicks, drags). There are two primary types: `selection_interval` and `selection_point` [doc/user_guide/interactions/parameters.rst:96-142]().

Title: Selection Configuration and Behavior
```mermaid
flowchart TD
    subgraph SelectionTypes["Selection Types"]
        Point["Point Selection\nalt.selection_point()"]
        Interval["Interval Selection\nalt.selection_interval()"]
    end
    
    subgraph Targeting["Selection Targeting"]
        Fields["fields=['column']"]
        Encodings["encodings=['x', 'y']"]
    end
    
    subgraph Events["Event Triggers"]
        Click["Click (default)"]
        Hover["Hover\n(on='pointerover')"]
        Drag["Drag (interval)"]
    end
    
    subgraph Behavior["Selection Behavior"]
        Empty["empty=True/False"]
        Nearest["nearest=True/False"]
        Toggle["toggleable=True/False"]
    end
    
    Point --> |"configures"| Targeting
    Interval --> |"configures"| Targeting
    Point --> |"responds to"| Events
    Interval --> |"responds to"| Events
    Point --> |"modified by"| Behavior
    Interval --> |"modified by"| Behavior
```

Sources:
- [doc/user_guide/interactions/parameters.rst:16-167]()
- [doc/user_guide/interactions/parameters.rst:343-421]()

## 3. Conditions and Filters

### 3.1 Conditions with `when()`
Conditions change chart properties based on parameter state. The `when()` function (introduced in 5.4.0) is preferred over the older `condition()` function [doc/user_guide/interactions/parameters.rst:157-161](). It follows a `when-then-otherwise` syntax [doc/user_guide/interactions/parameters.rst:183-205]().

### 3.2 Filters with `transform_filter()`
Filters remove data points that do not match a predicate or selection. For example, `chart.mark_geoshape().transform_filter(alt.datum.CONTINENT == 'Africa')` restricts the rendered map [doc/user_guide/marks/geoshape.rst:63-65]().

Sources:
- [doc/user_guide/interactions/parameters.rst:165-235]()
- [doc/user_guide/marks/geoshape.rst:59-66]()

## 4. Expression System

Altair's expression system allows for custom calculations using a JavaScript-like syntax. It builds on Vega's expression language but provides a Python interface via `altair.expr` and `altair.datum` [altair/expr/core.py:15-34]().

Title: Mapping Python Expressions to Vega-Lite
```mermaid
flowchart TD
    subgraph PythonAPI["Python Expression API"]
        Datum["datum\naltair.expr.core.DatumType"]
        ExprFuncs["expr functions\naltair.expr.funcs"]
        Ops["Operator Overloading\naltair.expr.core.OperatorMixin"]
    end

    subgraph InternalEntities["Code Entities"]
        BinaryExpr["BinaryExpression"]
        UnaryExpr["UnaryExpression"]
        FuncExpr["FunctionExpression"]
        GetAttr["GetAttrExpression"]
    end

    subgraph Output["Vega-Lite Output"]
        JSString["JS Expression String"]
    end

    Datum --> |"__getattr__"| GetAttr
    Ops --> |"__add__, __eq__, etc"| BinaryExpr
    ExprFuncs --> |"math.abs, etc"| FuncExpr
    
    GetAttr --> |"_to_expr()"| JSString
    BinaryExpr --> |"_to_expr()"| JSString
    FuncExpr --> |"_to_expr()"| JSString
```

### 4.1 The `datum` Object
The `datum` object references individual records during encoding or transformation [altair/expr/core.py:15-34]().
- `alt.datum.field_name` maps to `datum.field_name` in JS [altair/expr/core.py:21-24]().
- It supports standard Python operators like `==`, `>`, `+`, and `&` [altair/expr/core.py:100-213]().

### 4.2 Expression Functions and Constants
Altair provides a wide range of math, logic, and string functions in `altair.expr` [altair/expr/funcs.py:3-51](). For example, `alt.expr.abs(alt.datum.x)` [tests/expr/test_expr.py:102-104]().

Sources:
- [altair/expr/core.py:15-292]()
- [altair/expr/funcs.py:1-51]()
- [tests/expr/test_expr.py:56-104]()

## 5. Bindings and Widgets

Bindings connect parameters to UI elements. 

### 5.1 Widget Bindings
Widgets allow users to manipulate chart parameters via HTML inputs:
- `binding_range()`: Creates a slider [doc/user_guide/interactions/parameters.rst:79-80]().
- `binding_select()`: Creates a dropdown menu [doc/case_studies/numpy-tooltip-images.rst:169-172]().

### 5.2 Scale and Legend Bindings
- **Scales**: `selection_interval(bind='scales')` enables zooming and panning [doc/user_guide/interactions/parameters.rst:430-450]().
- **Legends**: `selection_point(bind='legend')` allows clicking legend items to filter/highlight data [doc/user_guide/scale_resolve.rst:75-78]().

For details, see [Selections and Parameters](#5.1).

Sources:
- [doc/user_guide/interactions/parameters.rst:75-91]()
- [doc/case_studies/numpy-tooltip-images.rst:169-176]()
- [doc/user_guide/scale_resolve.rst:75-102]()

## 6. Jupyter Integration

The `JupyterChart` class provides a bridge for two-way communication between the Python kernel and the rendered interactive chart in Jupyter environments. This allows Python code to "observe" changes made by the user in the browser and vice versa.

For details, see [Jupyter Integration](#6.3) on the Rendering page.

Sources:
- [doc/user_guide/interactions/jupyter_chart.rst:1-50]()

---

