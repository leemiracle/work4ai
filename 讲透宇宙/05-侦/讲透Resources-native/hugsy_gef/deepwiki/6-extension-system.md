<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 6 Extension System · fetched 2026-11-16 -->

# Extending GEF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [gef.py](gef.py)
- [scripts/gef-extras.sh](scripts/gef-extras.sh)
- [scripts/generate-api-docs.sh](scripts/generate-api-docs.sh)

</details>



GEF (GDB Enhanced Features) provides a framework for extending GDB's debugging capabilities through custom commands, context panes, and architecture support. This document explains how developers can create extensions for GEF, leveraging its API to build powerful debugging tools.

## Overview of Extension Mechanisms

GEF offers multiple extension points that allow developers to enhance its functionality. These extension mechanisms enable you to create custom commands, add new context panes to the interface, and even add support for additional architectures.

```mermaid
graph TD
    subgraph "GEF Extension System"
        ExtensionMech["Extension Mechanism"]
        CmdSystem["Command System"]
        CtxSystem["Context System"]
        APIUtils["API Utilities"]
    end
    
    ExtensionMech --> CmdSystem
    ExtensionMech --> CtxSystem
    ExtensionMech --> APIUtils
    
    CmdSystem --> GenCmd["GenericCommand Base Class"]
    CmdSystem --> Register["@register Decorator"]
    CmdSystem --> CmdRegistry["Command Registry"]
    
    CtxSystem --> CtxPane["Context Panes"]
    CtxSystem --> CtxLayout["Context Layout"]
    
    APIUtils --> MemAccess["Memory Access API"]
    APIUtils --> RegAccess["Register Access API"]
    APIUtils --> ArchAPI["Architecture API"]
    APIUtils --> Helpers["Helper Functions"]
```

Sources: [docs/api.md:2-12]()

## Creating Custom Commands

The most common way to extend GEF is by creating custom commands. Each command in GEF is implemented as a Python class that inherits from `GenericCommand` and is registered using the `@register` decorator.

### Command Structure and Registration

```mermaid
graph TD
    subgraph "Command Registration Process"
        Developer["Developer"] -->|"Creates"| CommandClass["Command Class"]
        CommandClass -->|"Inherits from"| GenericCommand["GenericCommand"]
        CommandClass -->|"Decorated with"| RegisterDecorator["@register"]
        RegisterDecorator -->|"Registers in"| CommandRegistry["Command Registry"]
        CommandRegistry -->|"Makes available in"| GDB["GDB Prompt"]
    end
    
    subgraph "Command Class Structure"
        GenericCommand -->|"requires"| cmdline["_cmdline_: command name"]
        GenericCommand -->|"requires"| syntax["_syntax_: usage format"]
        GenericCommand -->|"requires"| do_invoke["do_invoke(argv): implementation"]
        GenericCommand -->|"optional"| examples["_examples_: usage examples"]
        GenericCommand -->|"optional"| aliases["_aliases_: command aliases"]
    end
```

A basic command requires:
- Inheritance from `GenericCommand`
- A `_cmdline_` attribute (the command to type at the GDB prompt)
- A `_syntax_` attribute (for help menu generation)
- A `do_invoke(self, argv)` method containing the command's implementation

Sources: [docs/api.md:15-34](), [docs/api.md:55-65]()

### Quick Start Example

Here is a minimal example of a custom GEF command:

```python
@register
class NewCommand(GenericCommand):
    """Dummy new command."""
    _cmdline_ = "newcmd"
    _syntax_  = f"{_cmdline_}"
    # optionally
    # _examples_ = [f"{_cmdline_} arg1 ...", ]
    # _aliases_ = ["alias_to_cmdline", ]

    @only_if_gdb_running         # ensures that the debug session is started
    def do_invoke(self, argv):
        # let's say we want to print some info about the architecture of the current binary
        print(f"gef.arch={gef.arch}")
        # or showing the current $pc
        print(f"gef.arch.pc={gef.arch.pc:#x}")
```

To load the command, save it to a file and use:

```
gef➤ source /path/to/newcmd.py
[+] Loading 'NewCommand'
```

Sources: [docs/api.md:15-49]()

### Command Argument Parsing

GEF provides a decorator for parsing command arguments that leverages Python's `argparse` module:

```python
@register
class MyCommand(GenericCommand):
    _cmdline_ = "mycommand"
    _syntax_  = f"{_cmdline_}"

    @parse_arguments({"foo": [1,]}, {"--bleh": "", ("--blah", "-l"): False})
    def do_invoke(self, argv, *args, **kwargs):
      args = kwargs["arguments"]
      if args.foo == 1: ...
      if args.blah == True: ...
```

When using this command with arguments:
```
gef➤ mycommand --blah 3 14 159 2653
```

The `args` object will contain:
- `args.foo` as `[3, 14, 159, 2653]` (a list of integers from user input)
- `args.bleh` as `""` (the default value)
- `args.blah` as `True` (set to True because the flag was provided)

The `parse_arguments` decorator accepts two dictionaries:
- Required arguments with their default values
- Optional arguments with their default values (prefixed with `--`)

Sources: [docs/api.md:208-260]()

## Customizing Context Panes

GEF's context display can be extended with custom panes that show information when the debugged program breaks.

```mermaid
graph TD
    subgraph "Context Pane System"
        register_pane["register_external_context_pane()"]
        display_func["display_pane_function()"]
        title_func["pane_title_function()"]
        condition_func["condition_function()"]
        
        register_pane -->|"requires"| display_func
        register_pane -->|"requires"| title_func
        register_pane -->|"optional"| condition_func
        
        display_func -->|"uses"| gef_print["gef_print()"]
        title_func -->|"returns"| title_str["Title String or None"]
        condition_func -->|"returns"| boolean["Boolean (show/hide)"]
    end
    
    subgraph "Context Layout"
        config["gef.config['context.layout']"]
        panes["Ordered List of Panes"]
        
        config --> panes
        register_pane -->|"adds to"| panes
    end
```

### Creating a Context Pane

```python
__start_time__ = int(time.time())

def wasted_time_debugging():
    gef_print("You have wasted {} seconds!".format(int(time.time()) - __start_time__))

def wasted_time_debugging_title():
    return "wasted:time:debugging:{}".format(int(time.time()) - __start_time__)

register_external_context_pane("wasted_time_debugging", wasted_time_debugging, wasted_time_debugging_title)
```

The context pane API has three components:
1. `pane_name`: String identifier used in settings
2. `display_pane_function`: Function that uses `gef_print()` to output content
3. `pane_title_function`: Function that returns the pane title or None
4. `condition` (optional): Function that determines whether to show the pane

Sources: [docs/api.md:77-103](), [docs/api.md:106-123]()

### Context Layout Mapping

GEF also supports registering new mappings for existing panes in the context layout:

```python
register_external_context_layout_mapping(
    current_pane_name,    # Name of existing pane in the layout
    display_pane_function, # Function that prints pane content
    pane_title_function,   # Function that returns title
    condition              # Optional condition function
)
```

This allows you to override the display of a pane that's already part of the layout configuration.

Sources: [docs/api.md:125-147]()

## Adding Architecture Support

GEF supports extending its architecture system to handle new processor types or specialized versions of existing architectures.

```mermaid
graph TD
    subgraph "Architecture Extension System"
        ArchBase["Architecture Base Class"]
        CustomArch["Your Custom Architecture Class"]
        
        ArchBase -->|"inherited by"| CustomArch
        CustomArch -->|"implements"| supports_gdb_arch["supports_gdb_arch(gdb_arch: str) -> Optional[bool]"]
        CustomArch -->|"overrides"| register["register(name: str) -> int"]
        CustomArch -->|"overrides"| flag_register["flag_register_to_human(val: Optional[int]) -> str"]
        CustomArch -->|"defines"| pc["pc property"]
        CustomArch -->|"defines"| sp["sp property"]
        CustomArch -->|"defines"| fp["fp property"]
        CustomArch -->|"implements"| insn_methods["instruction analysis methods"]
    end
    
    subgraph "Architecture Selection"
        GEF["GEF"]
        GDB["GDB"]
        
        GDB -->|"reports architecture"| GEF
        GEF -->|"selects appropriate"| CustomArch
    end
```

New architectures are created by inheriting from the `Architecture` class and implementing the required methods and properties. Architecture support can be found in GEF-extras.

The `supports_gdb_arch()` static method can be implemented to help GEF determine if the custom architecture should be used for a particular target:

```python
@staticmethod
def supports_gdb_arch(gdb_arch: str) -> Optional[bool]:
    return bool(re.search("^armv.*-m$", gdb_arch))
```

Sources: [docs/api.md:263-286]()

## Using GEF's API

GEF provides a comprehensive API for accessing memory, registers, and other debugging information.

### Memory Access

```python
# Read memory
data = gef.memory.read(parse_address("$pc"), length=0x20)

# Print hexdump
print(hexdump(data))

# Access memory layout
for section in gef.memory.maps:
    print(f"{section.page_start:#x} -> {section.page_end:#x}")
```

### Architecture Information

```python
# Current instruction pointer
pc = gef.arch.pc

# Register value
reg_value = gef.arch.register("rax")

# Disassemble current instruction
insn = gef_current_instruction(gef.arch.pc)
```

Other useful functions include:

- `gef_disassemble(addr, nb_insn, nb_prev)`: Disassemble instructions around an address
- `hexdump(source, length, separator, show_raw, show_symbol, base)`: Generate a hexdump of memory
- `parse_address(address)`: Convert various address formats to integers
- `only_if_gdb_running`: Decorator to ensure GDB is debugging a process
- `only_if_gdb_target_local`: Decorator to ensure debugging a local target

Sources: [docs/api.md:169-203](), [docs/api.md:313-334](), [docs/api.md:806-822]()

## API Reference and Decorators

GEF includes several decorators that enhance command functionality:

- `@only_if_gdb_running`: Execute only if a debugging session is active
- `@only_if_gdb_target_local`: Execute only if debugging a local target
- `@experimental_feature`: Mark a feature as experimental
- `@deprecated`: Mark a function as deprecated

For a complete reference of the API offered by GEF, you can access the documentation from the GDB prompt:

```
gef➤ pi help(Architecture)
```

Or from outside GDB:

```
gdb -q -ex 'pi help(hexdump)' -ex quit
```

Sources: [docs/api.md:151-165](), [docs/api.md:313-361]()

## Distribution Through GEF-Extras

For sharing your extensions with the broader community, GEF maintains a dedicated repository called [gef-extras](https://github.com/hugsy/gef-extras) which hosts external scripts.

```mermaid
graph LR
    subgraph "Extension Distribution"
        Dev["Developer"] -->|"Creates"| Extension["GEF Extension"]
        Extension -->|"Shared via"| GEFExtras["gef-extras Repository"]
        GEFExtras -->|"Installed by"| Users["GEF Users"]
        Users -->|"Configure with"| GEFConfig["gef config gef.extra_plugins_dir"]
    end
```

Valuable extensions may eventually be integrated into the main GEF codebase. The gef-extras repository can be installed using the provided installation script.

Sources: [docs/api.md:10-12](), [scripts/gef-extras.sh:1-51]()

## Conclusion

Extending GEF allows you to enhance your debugging workflow with custom functionality. By leveraging GEF's API and extension mechanisms, you can create commands tailored to your specific needs, customize the context display, and even add support for new architectures.

For more detailed documentation, refer to the complete [API Reference](api/gef.md) and explore the examples in the [gef-extras repository](https://github.com/hugsy/gef-extras).

---

