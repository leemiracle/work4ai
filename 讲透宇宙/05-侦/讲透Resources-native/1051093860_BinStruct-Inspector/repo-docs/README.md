# BinStruct Inspector

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/PySide6-6.0%2B-green.svg)](https://pypi.org/project/PySide6/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A powerful cross-platform GUI tool for analyzing, parsing, and monitoring binary files with customizable data structures. Perfect for reverse engineering, file format analysis, and debugging.

## ✨ Features

### Core Functionality
- **🎨 Visual Structure Editor**: Build and edit binary data structures using an intuitive tree-based interface
- **⚡ Live Parsing**: Parse binary files in real-time as you modify the structure definition
- **🔍 Smart Filtering**: View data by hierarchy level - select any node to see its fields
- **📊 Multiple Views**: Parsed table, JSON preview, and synchronized hex viewer

### Advanced Features
- **📈 Binary Diff Monitoring**: Track file changes with detailed diff history (insert/delete/replace operations)
- **🔢 Enum Support**: Define enumerations with bit-flags mode for combined values
- **🎯 Parameter Binding**: Use `$ref:fieldname` to dynamically reference other field values
- **📦 DataBlock Detection**: Automatic file type detection (PNG, JPG, WAV, MP3, etc.) with export capability
- **🔌 Plugin System**: Extend with custom data types via simple Python plugins
- **💾 Recent Files**: Quick access to recently used binary files, structures, and enums
- **🔄 Auto-Reload**: Automatic refresh when files change on disk

### Data Types
Built-in support for: UInt8, UInt16, UInt32, Int8, Int16, Int32, String, Time, VariantInt, DataBlock, Padding, and more

## 🚀 Installation

### Requirements
- Python 3.8 or higher
- PySide6

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/binstruct-inspector.git
cd binstruct-inspector

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

## 📖 Usage

### Basic Workflow

1. **Open a Binary File**: File → Open Binary (or use Recent Files)
2. **Define Structure**: 
   - Right-click in the structure tree to add fields
   - Select a field to edit its properties (type, parameters, enum)
3. **View Results**:
   - Parsed table shows field values by hierarchy level
   - JSON preview displays the complete parsed structure
   - Hex view highlights selected fields
4. **Monitor Changes**: 
   - Enable Binary Diff monitoring to track file modifications
   - View detailed insert/delete/replace operations

### Binary Diff Features

- **Real-time Monitoring**: Automatically detects file changes
- **Change History**: Browse all modifications with timestamps
- **Detailed View**: See exact byte-level changes with hex display
- **Visual Indicators**: 
  - 🆕 Insert (new data added)
  - 🗑️ Delete (data removed)
  - 🔄 Replace (data modified)

### DataBlock Export

When a field contains binary data (DataBlock type):
1. Right-click on the field in the results table
2. Select "Export DataBlock..."
3. File extension is auto-detected (PNG, JPG, WAV, MP3, etc.)

## 📁 Project Structure

```
binstruct-inspector/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── plugins/               # Plugin directory for custom types
│   ├── magic.py          # Magic number example
│   └── string_fixed.py   # Fixed-length string example
└── src/
    ├── core/              # Core parsing engine
    │   ├── datatypes.py   # Built-in data types
    │   ├── param_ref.py   # Parameter reference system
    │   ├── registry.py    # Type registry
    │   ├── plugin_loader.py # Plugin loading
    │   ├── parser.py      # Binary parser
    │   └── differ.py      # Binary diff engine
    ├── models/            # Data models
    │   ├── field_node.py  # Structure tree node
    │   └── parsed_row.py  # Parsed result row
    └── gui/               # GUI components
        ├── main_window.py # Main application window
        ├── field_tree.py  # Structure tree editor
        ├── property_editor.py # Field property editor
        ├── parsed_table.py # Results table with export
        ├── hex_view.py    # Hexadecimal viewer
        ├── enum_editor.py # Enum management dialog
        ├── diff_view.py   # Binary diff viewer
        └── helpers.py     # GUI helper functions
```

## Built-in Data Types

- **Integers**: `UInt8`, `UInt16`, `UInt32`, `SInt8`, `SInt16`, `SInt32`
- **Floating Point**: `Float32`
- **Variable Length**: `VariantInt` (1 or 3 bytes)
- **Strings**: `String` (UTF-16 with variant-int length)
- **Binary Data**: `DataBlock` (with variant-int length)
- **Containers**: `DataStructure`, `VariantDataStructure`
- **Special**: `Padding`, `Time` (7-byte timestamp)

## Creating Custom Data Types

Create a Python file in the `plugins/` directory:

```python
# plugins/my_custom_type.py
from typing import BinaryIO, List, Any

class MyCustomType:
    """Custom data type example."""
    
    def __init__(self, *params):
        self._params = list(params)
        self._name = ""
        self._value = b""
    
    @classmethod
    def get_type_name(cls):
        return cls.__name__
    
    def read_from_io(self, reader: BinaryIO, param_values: List[Any] | None = None):
        # Read your custom format
        self._value = reader.read(4)
    
    def represent(self) -> str:
        return f"<MyCustomType: {len(self._value)} bytes>"
    
    def export(self) -> Any:
        return self._value

# Optional: Register explicitly
def register(api):
    api.register('MyCustomType', MyCustomType)
```

## Parameter References

Use `$ref:fieldname` to bind parameters to other field values:

```json
{
  "nodes": [
    {"name": "count", "type": "UInt32", "params": []},
    {"name": "items", "type": "VariantDataStructure", "params": ["$ref:count"],
     "children": [
       {"name": "item", "type": "UInt32", "params": []}
     ]}
  ]
}
```

## Enum Usage

1. Go to **Enums → Manage** to create enum definitions
2. In the property editor, select an enum for numeric fields
3. Values will display as "EnumName (value / 0xHEX)"

## Keyboard Shortcuts

- **Ctrl+O**: Open binary file
- **Ctrl+S**: Save structure
- **Ctrl+L**: Load structure

## License

MIT License

## Author

Binary Structure Inspector - Modular Edition
