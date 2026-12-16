<!-- source: DeepWiki mcp.deepwiki.com · repo jeremycole/innodb_ruby · page 6 Development and Usage · fetched 2026-11-16 -->

# Development and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rspec.yml](.github/workflows/rspec.yml)
- [.github/workflows/rubocop.yml](.github/workflows/rubocop.yml)
- [examples/describer/.rubocop.yml](examples/describer/.rubocop.yml)
- [examples/describer/employees_db.rb](examples/describer/employees_db.rb)
- [examples/describer/hello_world.rb](examples/describer/hello_world.rb)
- [examples/describer/simple_describer.rb](examples/describer/simple_describer.rb)
- [spec/data/hello_world.ibd](spec/data/hello_world.ibd)

</details>



This page provides detailed information for developers who want to use the innodb_ruby library in their own projects or contribute to its development. It covers usage patterns, how to create record describers, development workflows, and contribution guidelines. For specific information about command-line tools, see [Command-Line Tools](#3).

## Installation and Basic Usage

To use innodb_ruby in your project, you need to add it to your Gemfile or install it manually:

```ruby
# In your Gemfile
gem 'innodb_ruby'

# Or install manually
gem install innodb_ruby
```

After installation, you can use the library to analyze InnoDB files in your Ruby code:

```ruby
require 'innodb'

# Open an InnoDB tablespace file
space = Innodb::Space.new("path/to/your/table.ibd")

# Access pages
page = space.page(0)

# Analyze indexes
index = space.index(3) # Primary index is usually index 3
```

The main workflow for using innodb_ruby involves:

```mermaid
flowchart TD
    A["Require innodb_ruby"] --> B["Open Space/LogGroup"]
    B --> C["Access Pages/Logs"]
    C --> D["Read/Parse Data"]
    D --> E["Access Records"]
    
    subgraph "Optional"
        F["Create Custom Record Describers"]
        F --> E
    end
```

Sources: `examples/describer/hello_world.rb`, `examples/describer/simple_describer.rb`

## Creating Record Describers

Record describers are classes that tell innodb_ruby how to interpret the data in InnoDB tables. They define the structure of keys and rows in your database schema.

### Basic Record Describer Structure

A record describer is a Ruby class that inherits from `Innodb::RecordDescriber`. It specifies:
- Index type (clustered or secondary)
- Key fields (columns in the index)
- Row fields (additional stored columns)

Here's a simple example:

```ruby
class SimpleDescriber < Innodb::RecordDescriber
  type :clustered
  key "i", :INT, :NOT_NULL
  row "s", "VARCHAR(100)", :NOT_NULL
end
```

The relationship between MySQL tables, InnoDB structures, and record describers is illustrated below:

```mermaid
flowchart TD
    A["MySQL Table"] --> B["InnoDB Storage Files"]
    B --> C["Pages"]
    C --> D["Records"]
    
    E["Record Describer"] --> |"Interprets"| D
    
    subgraph "Record Describer Components"
        F["type declaration"] 
        G["key fields"]
        H["row fields"]
    end
    
    E --- F
    E --- G
    E --- H
```

### Record Describer Example

For a table with the following schema:

```sql
CREATE TABLE hello_world (
  id          INT             NOT NULL,
  message     VARCHAR(100)    NOT NULL,
  author      VARCHAR(100)    NOT NULL,
  PRIMARY KEY (id),
  KEY message (message)
);
```

You would create two record describers:

```ruby
class HelloWorld_PRIMARY < Innodb::RecordDescriber
  type :clustered
  key "id",             :INT, :NOT_NULL
  row "message",        "VARCHAR(100)", :NOT_NULL
  row "author",         "VARCHAR(100)", :NOT_NULL
end

class HelloWorld_message < Innodb::RecordDescriber
  type :secondary
  key "message",        "VARCHAR(100)", :NOT_NULL
  row "id",             :INT, :NOT_NULL
end
```

The naming convention for record describers is `TableName_IndexName`.

### Field Types and Modifiers

Record describers support various field types and modifiers:

| Type | Description | Example Usage |
|------|-------------|--------------|
| INT | Integer | `:INT, :NOT_NULL` |
| CHAR | Fixed-length character | `"CHAR(4)", :NOT_NULL` |
| VARCHAR | Variable-length character | `"VARCHAR(100)", :NOT_NULL` |
| MEDIUMINT | Medium-sized integer | `:MEDIUMINT, :NOT_NULL` |
| TINYINT | 1-byte integer | `:TINYINT, :UNSIGNED, :NOT_NULL` |

See the Employees example for a comprehensive demonstration of complex schemas.

Sources: `examples/describer/hello_world.rb`, `examples/describer/simple_describer.rb`, `examples/describer/employees_db.rb`

## Development Workflow

If you want to contribute to innodb_ruby or develop your own features, this section covers the development workflow.

### Setting Up Development Environment

1. Clone the repository
2. Install dependencies with `bundle install`
3. Run tests with `bundle exec rspec`
4. Check code style with `bundle exec rubocop`

### Testing Framework

The project uses RSpec for testing. Tests can be found in the `spec` directory and are automatically run via GitHub Actions when changes are pushed.

```mermaid
flowchart LR
    A["Code Changes"] --> B["Local Tests"]
    B --> C["Push to GitHub"]
    C --> D["GitHub Actions"]
    D --> E["RSpec Tests"]
    D --> F["Rubocop Style Check"]
    
    E --> |"Pass/Fail"| G["Build Status"]
    F --> |"Pass/Fail"| G
```

### Continuous Integration

The project has CI set up through GitHub Actions, which runs:

1. RSpec tests on multiple Ruby versions (3.0-3.3)
2. Rubocop style checks on multiple Ruby versions (3.0-3.3)

The workflow configurations define what happens when code is pushed or pull requests are made.

Sources: `.github/workflows/rspec.yml`, `.github/workflows/rubocop.yml`

## Contributing Guidelines

If you'd like to contribute to innodb_ruby, here are some guidelines:

### Code Style

The project follows Ruby community style guidelines, enforced by Rubocop. Some exceptions are defined in `.rubocop.yml` files.

Notable style guidelines:
- Use double quotes for strings
- Use frozen_string_literal comment
- Some special naming conventions are allowed for record describers (see `.rubocop.yml` in the examples directory)

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for your changes
5. Ensure all tests pass
6. Submit a pull request

### Documentation

When contributing new features or changes, consider:
- Updating docstrings in the code
- Adding examples to show usage
- Updating wiki pages if necessary

Sources: `.github/workflows/rubocop.yml`, `examples/describer/.rubocop.yml`

## Advanced Usage

### Working with Complex Schemas

For complex database schemas with multiple related tables (like the Employees example), you'll need to create multiple record describers for:
- Each table's primary key
- Each secondary index

The `examples/describer/employees_db.rb` file demonstrates this approach with a complete set of related tables.

### Using Record Describers with CLI Tools

Record describers can be used with the CLI tools by specifying them when examining tables:

```bash
# Using innodb_space with a record describer
innodb_space -f table.ibd -r MyTableDescriber index records
```

This allows for more meaningful interpretation of the data than raw parsing.

Sources: `examples/describer/employees_db.rb`

## Troubleshooting

### Common Issues

1. **Incorrect record parsing**: Usually caused by mismatched record describers. Ensure your record describer matches the exact table schema.

2. **Ruby version compatibility**: The library is tested on Ruby 3.0-3.3. If you encounter issues, check your Ruby version.

3. **InnoDB version differences**: Different MySQL/InnoDB versions may have subtle differences in file formats. Be aware of the InnoDB version your files were created with.

### Debugging Tips

- Use the `-d` or `--debug` flag with CLI tools for verbose output
- Examine page dumps to verify file structures
- Compare record describers with actual `SHOW CREATE TABLE` output

---

