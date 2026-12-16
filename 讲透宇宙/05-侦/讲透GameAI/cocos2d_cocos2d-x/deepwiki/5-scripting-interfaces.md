<!-- source: DeepWiki mcp.deepwiki.com · repo cocos2d/cocos2d-x · page 5 Scripting Interfaces · fetched 2026-11-12 -->

# Scripting Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_3d_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.cpp
- cocos/scripting/lua-bindings/auto/lua_cocos2dx_backend_auto.hpp
- cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp
- cocos/scripting/lua-bindings/manual/CCLuaBridge.cpp
- cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp
- cocos/scripting/lua-bindings/manual/LuaBasicConversions.h
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_deprecated.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_manual.cpp
- cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_physics_manual.cpp
- cocos/scripting/lua-bindings/manual/cocostudio/lua_cocos2dx_coco_studio_manual.cpp
- cocos/scripting/lua-bindings/manual/extension/lua_cocos2dx_extension_manual.cpp
- cocos/scripting/lua-bindings/manual/navmesh/lua_cocos2dx_navmesh_conversions.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.cpp
- cocos/scripting/lua-bindings/manual/network/Lua_web_socket.h
- cocos/scripting/lua-bindings/manual/network/lua_cocos2dx_network_manual.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.cpp
- cocos/scripting/lua-bindings/manual/network/lua_downloader.h
- cocos/scripting/lua-bindings/manual/network/lua_extensions.h
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.cpp
- cocos/scripting/lua-bindings/manual/network/lua_xml_http_request.h
- cocos/scripting/lua-bindings/manual/physics3d/lua_cocos2dx_physics3d_manual.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.cpp
- cocos/scripting/lua-bindings/manual/spine/LuaSkeletonAnimation.h
- cocos/scripting/lua-bindings/manual/spine/lua_cocos2dx_spine_manual.cpp
- cocos/scripting/lua-bindings/manual/ui/lua_cocos2dx_ui_manual.cpp
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2d.lua
- cocos/scripting/lua-bindings/script/cocos2d/Cocos2dConstants.lua
- cocos/scripting/lua-bindings/script/spine/SpineConstants.lua
- tests/cpp-tests/Classes/Scene3DTest/Scene3DTest.cpp
- tests/cpp-tests/Resources/ActionTimeline/DemoPlayer_skeleton.json
- tests/lua-tests/project/Classes/lua_test_bindings.cpp
- tests/lua-tests/src/Camera3DTest/Camera3DTest.lua
- tests/lua-tests/src/NavMeshTest/NavMeshTest.lua
- tests/lua-tests/src/Physics3DTest/Physics3DTest.lua
- tests/lua-tests/src/Scene3DTest/Scene3DTest.lua
- tests/lua-tests/src/SpineTest/SpineTest.lua
- tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua
- tests/lua-tests/src/TerrainTest/TerrainTest.lua
- tests/lua-tests/src/mainMenu.lua
- tests/lua-tests/src/testResource.lua
- tools/tolua/cocos2dx.ini
- tools/tolua/cocos2dx_3d.ini
- tools/tolua/cocos2dx_backend.ini
- tools/tolua/cocos2dx_controller.ini
- tools/tolua/cocos2dx_extension.ini
- tools/tolua/cocos2dx_physics.ini
- tools/tolua/cocos2dx_spine.ini
- tools/tolua/cocos2dx_studio.ini
- tools/tolua/cocos2dx_ui.ini

</details>



The Scripting Interfaces in Cocos2d-x enable developers to write games using Lua or JavaScript instead of C++. This system provides bindings between the engine's C++ core and scripting languages, allowing access to engine features through higher-level languages while maintaining performance.

For detailed information about specific language implementations, see [Lua Bindings](#5.1) or [JavaScript Bindings](#5.2).

## Architecture Overview

The scripting support in Cocos2d-x follows a binding architecture where C++ classes and functions are exposed to scripting languages through a combination of auto-generated and manually written binding code.

```mermaid
graph TD
    subgraph Engine["Core Engine Components"]
        Director["Director"]
        Scene["Scene Graph"]
        Renderer["Renderer"]
        UI["UI System"]
    end
    
    subgraph BindingSystem["Binding System"]
        BindingGen["Binding Generator"]
        Config["Configuration Files"]
        AutoBindings["Auto-Generated Bindings"]
        ManualBindings["Manual Bindings"]
        TypeConversion["Type Conversion System"]
    end
    
    subgraph ScriptRuntime["Script Runtimes"]
        LuaEngine["LuaEngine"]
        JSEngine["JSBindings"]
    end
    
    Config --> BindingGen
    BindingGen --> AutoBindings
    AutoBindings --> LuaEngine
    AutoBindings --> JSEngine
    ManualBindings --> LuaEngine
    ManualBindings --> JSEngine
    
    LuaEngine --> TypeConversion
    JSEngine --> TypeConversion
    
    TypeConversion --> Engine
```

Sources: 
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.h]()
- [tools/tolua/cocos2dx.ini]()

## Binding Generation System

Cocos2d-x uses a tool-based approach to generate bindings automatically from C++ code. This reduces the manual work required to expose engine functionality to scripting languages.

### Configuration Files

Binding generation is controlled by configuration files (`*.ini`) that specify which C++ classes and methods to expose:

```mermaid
graph LR
    subgraph Configuration
        Headers["C++ Headers"]
        Classes["Classes to Bind"]
        Skip["Methods to Skip"]
        Rename["Name Mappings"]
    end
    
    subgraph Generator
        ToLua["tolua Tool"]
        Templates["Binding Templates"]
    end
    
    subgraph Output
        AutoCpp["*_auto.cpp Files"]
        AutoH["*_auto.hpp Files"]
    end
    
    Headers --> ToLua
    Classes --> ToLua
    Skip --> ToLua
    Rename --> ToLua
    Templates --> ToLua
    
    ToLua --> AutoCpp
    ToLua --> AutoH
```

Example configuration from `cocos2dx.ini`:

```ini
# Target namespace in script
target_namespace = cc

# Headers to parse
headers = %(cocosdir)s/cocos/cocos2d.h %(cocosdir)s/cocos/2d/CCProtectedNode.h

# Classes to generate bindings for
classes = Sprite.* Scene Node.* Director Layer.* Menu.*

# Methods to skip
skip = Node::[setGLServerState description getUserObject]
```

Sources:
- [tools/tolua/cocos2dx.ini]()
- [tools/tolua/cocos2dx_3d.ini]()
- [tools/tolua/cocos2dx_ui.ini]()

### Generated Binding Code

The binding generator produces C++ files that register classes with the scripting engine:

| File | Purpose |
|------|---------|
| `lua_cocos2dx_auto.cpp/hpp` | Core engine bindings for Lua |
| `lua_cocos2dx_3d_auto.cpp/hpp` | 3D system bindings for Lua |
| `lua_cocos2dx_ui_auto.cpp/hpp` | UI system bindings for Lua |
| `lua_cocos2dx_physics_auto.cpp/hpp` | Physics system bindings for Lua |

Each file contains registration functions like this:

```cpp
int lua_register_cocos2dx_Sprite(lua_State* tolua_S)
{
    tolua_usertype(tolua_S, "cc.Sprite");
    tolua_cclass(tolua_S, "Sprite", "cc.Sprite", "cc.Node", nullptr);

    tolua_beginmodule(tolua_S, "Sprite");
        tolua_function(tolua_S, "create", lua_cocos2dx_Sprite_create);
        tolua_function(tolua_S, "setTexture", lua_cocos2dx_Sprite_setTexture);
        // More methods...
    tolua_endmodule(tolua_S);
    
    // Type registration for casting
    g_luaType[typeid(cocos2d::Sprite).name()] = "cc.Sprite";
    
    return 1;
}
```

Sources:
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp]()
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.hpp]()

## Type Conversion System

A critical component of the scripting interfaces is the type conversion system that translates between C++ and script types:

```mermaid
flowchart LR
    subgraph LuaTypes["Lua Types"]
        LuaNumber["Number"]
        LuaString["String"]
        LuaTable["Table"]
        LuaFunction["Function"]
        LuaUserdata["Userdata"]
    end
    
    subgraph CppTypes["C++ Types"]
        Number["int/float/double"]
        String["std::string"]
        Vector["Vec2/Vec3/Vec4"]
        Object["Cocos2d Objects"]
        Callback["Callbacks"]
    end
    
    LuaNumber <--"luaval_to_number()"--> Number
    LuaString <--"luaval_to_std_string()"--> String
    LuaTable <--"luaval_to_vec3()"--> Vector
    LuaUserdata <--"object_to_luaval()"--> Object
    LuaFunction <--"ScriptHandlerMgr"--> Callback
```

Key conversion functions include:

| Function | Purpose |
|----------|---------|
| `luaval_to_int32(L, idx, &outValue)` | Convert Lua number to C++ int |
| `luaval_to_vec3(L, idx, &outValue)` | Convert Lua table to Vec3 |
| `luaval_to_std_string(L, idx, &outValue)` | Convert Lua string to std::string |
| `object_to_luaval<T>(L, className, object)` | Convert C++ object to Lua userdata |

Sources:
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.h]()
- [cocos/scripting/lua-bindings/manual/LuaBasicConversions.cpp]()

## Lua Runtime Integration

The Lua runtime integration is handled by the `LuaEngine` class:

```mermaid
classDiagram
    class LuaEngine {
        -lua_State* _state
        -int _callFromLua()
        +executeString(code)
        +executeScriptFile(filename)
        +executeFunction(handler)
        +getLuaStack()
    }
    
    class LuaStack {
        -lua_State* _state
        +pushInt(number)
        +pushString(str)
        +pushObject(obj, type)
        +executeFunctionByHandler(handler)
    }
    
    class ScriptHandlerMgr {
        +addObjectHandler(obj, handler, type)
        +removeObjectHandler(obj, type)
        +getObjectHandler(obj, type)
    }
    
    LuaEngine --> LuaStack
    LuaEngine --> ScriptHandlerMgr
```

The `LuaEngine` provides:
- Script execution (files and strings)
- Function calling between C++ and Lua
- Error handling
- Integration with the engine's event system

Sources:
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp]()

## Manual Bindings

While most bindings are auto-generated, some functionality requires manual bindings for:
- Complex parameter handling
- Overloaded method resolution
- Custom object lifecycle management
- Performance-critical operations

Manual bindings are implemented in files like:
- `lua_cocos2dx_manual.cpp` - Core manual bindings
- `lua_cocos2dx_3d_manual.cpp` - 3D system manual bindings
- `lua_cocos2dx_ui_manual.cpp` - UI system manual bindings

For example, this manual binding for `MenuItemImage`:

```cpp
static int tolua_cocos2d_MenuItemImage_create(lua_State* tolua_S)
{
    // Parses arguments and handles different create() overloads
    if (argc == 0)
    {
        MenuItemImage* tolua_ret = MenuItemImage::create();
        object_to_luaval(tolua_S, "cc.MenuItemImage", tolua_ret);
        return 1;
    }
    else if (argc == 2) // normalImage, selectedImage
    {
        // Handle two-parameter version
    }
    // ...
}
```

Sources:
- [cocos/scripting/lua-bindings/manual/cocos2d/lua_cocos2dx_manual.cpp]()
- [cocos/scripting/lua-bindings/manual/3d/lua_cocos2dx_3d_manual.cpp]()

## JavaScript Bindings

Similar to Lua bindings, JavaScript bindings expose Cocos2d-x functionality to JavaScript. The architecture follows similar principles but uses different implementation details specific to JavaScript.

JavaScript bindings include:
- JS binding registration system
- Type conversion between JS and C++
- Script callback management
- Integration with the JavaScript runtime

Sources:
- [cocos/scripting/lua-bindings/auto/lua_cocos2dx_auto.cpp:50-60]()

## Using the Scripting Interfaces

From a developer's perspective, the scripting interfaces allow writing Cocos2d-x games in Lua or JavaScript with a similar API to the C++ version:

### Lua Example:

```lua
-- Create a sprite
local sprite = cc.Sprite:create("sprite.png")
sprite:setPosition(cc.p(100, 100))
self:addChild(sprite)

-- Register a touch event
local function onTouch(touch, event)
    sprite:setPosition(touch:getLocation())
    return true
end

local listener = cc.EventListenerTouchOneByOne:create()
listener:registerScriptHandler(onTouch, cc.Handler.EVENT_TOUCH_BEGAN)
self:getEventDispatcher():addEventListenerWithSceneGraphPriority(listener, sprite)
```

### Key Concepts for Developers

When using the scripting interfaces:

1. **Namespace**: Most Cocos2d-x classes are available under the `cc` namespace in scripts
2. **Callbacks**: Register script functions for events using the appropriate registration methods
3. **Memory Management**: Object lifecycle is usually managed automatically
4. **Type Conversion**: Complex types like vectors are represented as tables in Lua

Sources:
- [tests/lua-tests/src/Sprite3DTest/Sprite3DTest.lua]()
- [tests/lua-tests/src/Scene3DTest/Scene3DTest.lua]()

## Creating Custom Bindings

Game developers can create custom bindings for their own C++ classes:

1. **Using the Binding Generator**:
   - Create a configuration file based on existing examples
   - Add your headers and classes to the configuration
   - Run the binding generator tool
   - Register the generated bindings

2. **Writing Manual Bindings**:
   - Create binding functions following the patterns in existing manual bindings
   - Implement type conversions for your custom types
   - Register your bindings with the script engine

Sources:
- [tools/tolua/cocos2dx.ini]()
- [tests/lua-tests/project/Classes/lua_test_bindings.cpp]()

## Performance Considerations

When using scripting interfaces:

- **Complex Calculations**: Performance-critical code should remain in C++
- **Memory Management**: Be aware of object ownership between languages
- **Hot Reloading**: Scripts can be reloaded during development for faster iteration
- **Binding Overhead**: There's a small overhead for crossing the language boundary

Sources:
- [cocos/scripting/lua-bindings/manual/CCLuaEngine.cpp:150-200]()

## Conclusion

Cocos2d-x's scripting interfaces provide a powerful way to leverage the engine's capabilities using Lua or JavaScript. The binding system automatically exposes most engine functionality, while manual bindings handle special cases. This approach gives developers the flexibility to write games in higher-level languages while maintaining access to the full feature set of the engine.

---

