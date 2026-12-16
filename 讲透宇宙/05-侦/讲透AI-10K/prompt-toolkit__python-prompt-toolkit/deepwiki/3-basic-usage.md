<!-- source: DeepWiki mcp.deepwiki.com · repo prompt-toolkit/python-prompt-toolkit · page 3 Basic Usage · fetched 2026-11-19 -->

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [docs/index.rst](docs/index.rst)
- [docs/pages/asking_for_input.rst](docs/pages/asking_for_input.rst)
- [docs/pages/full_screen_apps.rst](docs/pages/full_screen_apps.rst)
- [docs/pages/getting_started.rst](docs/pages/getting_started.rst)
- [docs/pages/printing_text.rst](docs/pages/printing_text.rst)
- [docs/pages/reference.rst](docs/pages/reference.rst)
- [docs/pages/related_projects.rst](docs/pages/related_projects.rst)
- [docs/pages/tutorials/repl.rst](docs/pages/tutorials/repl.rst)
- [examples/print-text/pygments-tokens.py](examples/print-text/pygments-tokens.py)

</details>



This document provides a guide to the common, everyday uses of `prompt_toolkit`. It focuses on getting user input through prompts and displaying formatted text in the terminal. For more advanced use cases such as full-screen applications, see [Full Screen Applications](#4.1).

## Simple Prompts

The most basic way to use `prompt_toolkit` is through the `prompt()` function, which asks the user for input and returns the entered text:

```python
from prompt_toolkit import prompt

text = prompt('Give me some input: ')
print(f'You said: {text}')
```

This creates a simple prompt that supports Emacs key bindings (like readline), with no special features.

Sources: [README.rst:87-95](), [docs/pages/asking_for_input.rst:16-37]()

## Using PromptSession for Multiple Inputs

For multiple input calls, it's recommended to use a `PromptSession` instance. This has two main advantages:
1. Input history is preserved between prompt calls
2. Common configuration options can be specified once at session creation

```python
from prompt_toolkit import PromptSession

# Create session
session = PromptSession()

# Multiple input calls with shared history
text1 = session.prompt('> ')
text2 = session.prompt('> ')
```

To handle keyboard interrupts and exit conditions properly:

```python
while True:
    try:
        text = session.prompt('> ')
    except KeyboardInterrupt:
        continue
    except EOFError:
        break
    else:
        print(f'You said: {text}')
print('GoodBye!')
```

Sources: [docs/pages/asking_for_input.rst:38-71](), [docs/pages/tutorials/repl.rst:54-75]()

## Prompt Architecture

The following diagram shows the basic flow of data when using `prompt_toolkit` for user input:

```mermaid
flowchart TD
    subgraph "Core Components"
        prompt["prompt()"]
        PromptSession["PromptSession"]
        Application["Application class"]
        Buffer["Buffer"]
    end
    
    subgraph "Customization Components"
        Lexer["Lexer (syntax highlighting)"]
        Completer["Completer (auto-completion)"]
        Validator["Validator (input validation)"]
        History["History"]
        style["Style (colors)"]
        KeyBindings["KeyBindings"]
    end
    
    subgraph "I/O Components"
        Input["Input (stdin)"]
        Output["Output (stdout)"]
    end
    
    User(["User"]) -- "types" --> Input
    Input --> Application
    Application --> Buffer
    Buffer --> Application
    Application --> Output
    Output --> User

    prompt --> PromptSession
    PromptSession --> Application
    
    Lexer --> PromptSession
    Completer --> PromptSession
    Validator --> PromptSession
    History --> PromptSession
    style --> PromptSession
    KeyBindings --> PromptSession
```

Sources: [docs/pages/asking_for_input.rst](), [docs/pages/full_screen_apps.rst:52-89]()

## Syntax Highlighting

Adding syntax highlighting is done by passing a lexer to the `prompt()` function. You can use any of the Pygments lexers after wrapping them in a `PygmentsLexer`:

```python
from pygments.lexers.html import HtmlLexer
from prompt_toolkit import prompt
from prompt_toolkit.lexers import PygmentsLexer

text = prompt('Enter HTML: ', lexer=PygmentsLexer(HtmlLexer))
```

To use a custom Pygments style:

```python
from pygments.styles import get_style_by_name
from prompt_toolkit.styles.pygments import style_from_pygments_cls

style = style_from_pygments_cls(get_style_by_name('monokai'))
text = prompt(
    'Enter HTML: ',
    lexer=PygmentsLexer(HtmlLexer),
    style=style,
    include_default_pygments_style=False
)
```

Sources: [docs/pages/asking_for_input.rst:73-117]()

## Auto-completion

Auto-completion shows suggestions while the user is typing. The simplest way to add this is with `WordCompleter`:

```python
from prompt_toolkit import prompt
from prompt_toolkit.completion import WordCompleter

html_completer = WordCompleter(['<html>', '<body>', '<head>', '<title>'])
text = prompt('Enter HTML: ', completer=html_completer)
```

For nested command structures, use `NestedCompleter`:

```python
from prompt_toolkit.completion import NestedCompleter

completer = NestedCompleter.from_nested_dict({
    'show': {
        'version': None,
        'clock': None,
        'ip': {
            'interface': {'brief'}
        }
    },
    'exit': None,
})

text = prompt('# ', completer=completer)
```

For custom completion logic, create a class that implements the `Completer` interface:

```python
from prompt_toolkit.completion import Completer, Completion

class MyCustomCompleter(Completer):
    def get_completions(self, document, complete_event):
        yield Completion('completion', start_position=0)

text = prompt('> ', completer=MyCustomCompleter())
```

By default, completions are shown when the tab key is pressed. To show completions while typing, set `complete_while_typing=True`:

```python
text = prompt('> ', completer=my_completer, complete_while_typing=True)
```

Sources: [docs/pages/asking_for_input.rst:266-452]()

## Input Validation

Validators check if input is acceptable and can display error messages if not. Create a validator by implementing the `Validator` abstract base class:

```python
from prompt_toolkit.validation import Validator, ValidationError

class NumberValidator(Validator):
    def validate(self, document):
        text = document.text
        
        if text and not text.isdigit():
            i = 0
            
            # Get index of first non-numeric character
            for i, c in enumerate(text):
                if not c.isdigit():
                    break
                    
            raise ValidationError(
                message='This input contains non-numeric characters',
                cursor_position=i
            )

number = int(prompt('Give a number: ', validator=NumberValidator()))
```

For simpler validators, use `Validator.from_callable`:

```python
from prompt_toolkit.validation import Validator

def is_number(text):
    return text.isdigit()

validator = Validator.from_callable(
    is_number,
    error_message='This input contains non-numeric characters',
    move_cursor_to_end=True
)

number = int(prompt('Give a number: ', validator=validator))
```

To validate only after the user presses Enter (not while typing):

```python
prompt(
    'Give a number: ',
    validator=NumberValidator(),
    validate_while_typing=False
)
```

Sources: [docs/pages/asking_for_input.rst:470-557]()

## History

History allows users to recall previous inputs using arrow keys. When using `PromptSession`, history is managed automatically in memory:

```python
from prompt_toolkit import PromptSession

session = PromptSession()
while True:
    text = session.prompt('> ')
    # Process text...
```

To persist history to disk, use `FileHistory`:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory

session = PromptSession(history=FileHistory('~/.myhistory'))
while True:
    text = session.prompt('> ')
    # Process text...
```

Sources: [docs/pages/asking_for_input.rst:559-595]()

## Auto-suggestion

Auto-suggestion displays a proposed completion in gray text, similar to the fish shell. Usually, suggestions are based on history:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory

session = PromptSession()

while True:
    text = session.prompt('> ', auto_suggest=AutoSuggestFromHistory())
    # Process text...
```

Press the right arrow key or `Ctrl+E` to accept the suggestion, or `Alt+F` to accept just the first word.

Sources: [docs/pages/asking_for_input.rst:597-634]()

## Input and Output Flow

This diagram shows how user input flows through the system and how output is rendered:

```mermaid
sequenceDiagram
    participant User
    participant Input as "Input"
    participant KeyProcessor as "KeyProcessor"
    participant KeyBindings as "KeyBindings"
    participant Buffer as "Buffer"
    participant Application as "Application"
    participant Renderer as "Renderer"
    participant Output as "Output"
    participant Terminal as "Terminal"

    User->>Input: Type keys
    Input->>KeyProcessor: Process key presses
    KeyProcessor->>KeyBindings: Check for bindings
    
    alt Has key binding
        KeyBindings->>Buffer: Modify buffer
    else Default handling
        KeyProcessor->>Buffer: Default action
    end
    
    Buffer->>Application: Buffer changed
    Application->>Renderer: Request render
    Renderer->>Output: Format with styles
    Output->>Terminal: Terminal sequences
    Terminal->>User: Visual feedback
```

Sources: [docs/pages/full_screen_apps.rst:30-42]()

## Styling and Colors

Styles can be applied to prompts and output. Create styles using the `Style.from_dict` method:

```python
from prompt_toolkit import prompt
from prompt_toolkit.styles import Style

style = Style.from_dict({
    # User input (default text)
    '': '#ff0066',
    
    # Prompt
    'username': '#884444',
    'at': '#00aa00',
    'colon': '#0000aa',
    'pound': '#00aa00',
    'host': '#00ffff bg:#444400',
    'path': 'ansicyan underline',
})

message = [
    ('class:username', 'john'),
    ('class:at', '@'),
    ('class:host', 'localhost'),
    ('class:colon', ':'),
    ('class:path', '/user/john'),
    ('class:pound', '# '),
]

text = prompt(message, style=style)
```

For 24-bit true color (instead of the default 256 color palette):

```python
from prompt_toolkit.output import ColorDepth

text = prompt(message, style=style, color_depth=ColorDepth.TRUE_COLOR)
```

Sources: [docs/pages/asking_for_input.rst:118-264]()

## Adding UI Elements

You can add UI elements like bottom toolbars and right prompts:

### Bottom Toolbar

```python
from prompt_toolkit import prompt
from prompt_toolkit.formatted_text import HTML

def bottom_toolbar():
    return HTML('This is a <b><style bg="ansired">Toolbar</style></b>!')

text = prompt('> ', bottom_toolbar=bottom_toolbar)
```

Or using style/text tuples:

```python
from prompt_toolkit.styles import Style

def bottom_toolbar():
    return [('class:bottom-toolbar', ' This is a toolbar. ')]

style = Style.from_dict({
    'bottom-toolbar': '#ffffff bg:#333333',
})

text = prompt('> ', bottom_toolbar=bottom_toolbar, style=style)
```

### Right Prompt

```python
from prompt_toolkit.styles import Style

example_style = Style.from_dict({
    'rprompt': 'bg:#ff0066 #ffffff',
})

def get_rprompt():
    return '<rprompt>'

answer = prompt('> ', rprompt=get_rprompt, style=example_style)
```

Sources: [docs/pages/asking_for_input.rst:636-719]()

## Custom Key Bindings

Add custom key bindings by creating a `KeyBindings` instance:

```python
from prompt_toolkit import prompt
from prompt_toolkit.application import run_in_terminal
from prompt_toolkit.key_binding import KeyBindings

bindings = KeyBindings()

@bindings.add('c-t')
def _(event):
    """Say "hello" when Ctrl-T is pressed."""
    def print_hello():
        print('hello world')
    run_in_terminal(print_hello)

@bindings.add('c-x')
def _(event):
    """Exit when Ctrl-X is pressed."""
    event.app.exit()

text = prompt('> ', key_bindings=bindings)
```

Use a conditional filter to enable/disable key bindings based on conditions:

```python
from prompt_toolkit.filters import Condition
import datetime

@Condition
def is_active():
    """Only activate key binding on the second half of each minute."""
    return datetime.datetime.now().second > 30

@bindings.add('c-t', filter=is_active)
def _(event):
    # ...
    pass
```

Sources: [docs/pages/asking_for_input.rst:721-812]()

## Input Mode Switching

Switch between Emacs and Vi input modes:

```python
from prompt_toolkit import prompt
from prompt_toolkit.application.current import get_app
from prompt_toolkit.enums import EditingMode
from prompt_toolkit.key_binding import KeyBindings

def run():
    bindings = KeyBindings()
    
    @bindings.add('f4')
    def _(event):
        """Toggle between Emacs and Vi mode."""
        app = event.app
        
        if app.editing_mode == EditingMode.VI:
            app.editing_mode = EditingMode.EMACS
        else:
            app.editing_mode = EditingMode.VI
    
    def bottom_toolbar():
        """Display the current input mode."""
        text = "Vi" if get_app().editing_mode == EditingMode.VI else "Emacs"
        return [
            ('class:toolbar', f' [F4] {text} ')
        ]
    
    prompt('> ', key_bindings=bindings, bottom_toolbar=bottom_toolbar)

run()
```

Or simply enable Vi mode at prompt creation:

```python
prompt('> ', vi_mode=True)
```

Sources: [docs/pages/asking_for_input.rst:721-854]()

## Other Prompt Options

### Multiline Input

Enable multiline input with `multiline=True`:

```python
prompt('> ', multiline=True)
```

With a custom continuation prompt:

```python
def prompt_continuation(width, line_number, is_soft_wrap):
    return '.' * width

prompt(
    'multiline input> ',
    multiline=True,
    prompt_continuation=prompt_continuation
)
```

### Default Values

Provide a default value to pre-fill the prompt:

```python
import getpass

prompt('What is your name: ', default=f'{getpass.getuser()}')
```

### Mouse Support

Enable mouse support for cursor positioning and scrolling:

```python
prompt('What is your name: ', mouse_support=True)
```

### Password Input

Hide input by displaying asterisks:

```python
prompt('Enter password: ', is_password=True)
```

Sources: [docs/pages/asking_for_input.rst:878-974]()

## Printing Formatted Text

The `print_formatted_text` function allows printing styled text to the terminal:

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import HTML

print_formatted_text(HTML('<b>This is bold</b>'))
print_formatted_text(HTML('<i>This is italic</i>'))
print_formatted_text(HTML('<u>This is underlined</u>'))

# Colors
print_formatted_text(HTML('<ansired>This is red</ansired>'))
print_formatted_text(HTML('<skyblue>This is sky blue</skyblue>'))
```

### Formatted Text Types

The following diagram shows the different formatted text types and how they're processed:

```mermaid
flowchart LR
    subgraph "Input Formats"
        string["Plain String"]
        html["HTML"]
        ansi["ANSI Escape Sequences"]
        tuples["(style, text) Tuples"]
        pygments["Pygments Tokens"]
    end
    
    subgraph "Processing"
        to_formatted_text["to_formatted_text()"]
        FormattedText["FormattedText"]
    end
    
    subgraph "Output"
        print_formatted_text["print_formatted_text()"]
        Terminal["Terminal Display"]
    end
    
    string --> to_formatted_text
    html --> to_formatted_text
    ansi --> to_formatted_text
    tuples --> to_formatted_text
    pygments --> to_formatted_text
    
    to_formatted_text --> FormattedText
    FormattedText --> print_formatted_text
    print_formatted_text --> Terminal
```

#### HTML Format

```python
from prompt_toolkit import print_formatted_text, HTML
from prompt_toolkit.styles import Style

style = Style.from_dict({
    'aaa': '#ff0066',
    'bbb': '#44ff00 italic',
})

print_formatted_text(HTML('<aaa>Hello</aaa> <bbb>world</bbb>!'), style=style)
```

#### ANSI Format

```python
from prompt_toolkit import print_formatted_text, ANSI

print_formatted_text(ANSI('\x1b[31mhello \x1b[32mworld'))
```

#### Style-Text Tuples

```python
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import FormattedText

text = FormattedText([
    ('#ff0066', 'Hello'),
    ('', ' '),
    ('#44ff00 italic', 'World'),
])

print_formatted_text(text)
```

#### Pygments Tokens

```python
from pygments.token import Token
from prompt_toolkit import print_formatted_text
from prompt_toolkit.formatted_text import PygmentsTokens

text = [
    (Token.Keyword, 'print'),
    (Token.Punctuation, '('),
    (Token.Literal.String.Double, '"hello"'),
    (Token.Punctuation, ')'),
]

print_formatted_text(PygmentsTokens(text))
```

Sources: [docs/pages/printing_text.rst](), [examples/print-text/pygments-tokens.py]()

## Using in Asyncio Applications

For asyncio applications, use `prompt_async` to avoid blocking the event loop:

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

async def my_coroutine():
    session = PromptSession()
    while True:
        with patch_stdout():
            result = await session.prompt_async('Say something: ')
        print(f'You said: {result}')
```

The `patch_stdout` context manager ensures that output from other coroutines doesn't interfere with the prompt.

Sources: [docs/pages/asking_for_input.rst:1000-1035]()

## Reading Keys Without a Prompt

To read keys one at a time without displaying a prompt:

```python
import asyncio
from prompt_toolkit.input import create_input
from prompt_toolkit.keys import Keys

async def main():
    done = asyncio.Event()
    input = create_input()
    
    def keys_ready():
        for key_press in input.read_keys():
            print(key_press)
            
            if key_press.key == Keys.ControlC:
                done.set()
    
    with input.raw_mode():
        with input.attach(keys_ready):
            await done.wait()

if __name__ == "__main__":
    asyncio.run(main())
```

Sources: [docs/pages/asking_for_input.rst:1037-1070]()

---

