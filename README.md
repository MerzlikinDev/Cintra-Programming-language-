# Cintra GPL

<p align="center">
  <img src="assets/cintra-logo.jpg" alt="Cintra logo" width="240">
  <br>
  <em>Logo created by Platon Afanasiev</em>
</p>

![Python](https://img.shields.io/badge/Python-3-blue)
![License](https://img.shields.io/badge/License-GPLv3-green)
![Release](https://img.shields.io/github/v/release/MerzlikinDev/Cintra-Programming-language-)

**Cintra GPL** is a small, line-oriented educational programming language with a Python interpreter. It uses English and Russian keywords, translates Cintra source into Python, and executes the result.

> [Documentation](learn/guide.html) · [Language reference](learn/doc.txt) · [Examples](learn/) · [Releases](https://github.com/MerzlikinDev/Cintra-Programming-language-/releases) · [Issues](https://github.com/MerzlikinDev/Cintra-Programming-language-/issues)

## Contents

- [Quick start](#quick-start)
- [Interpreter configuration](#interpreter-configuration)
- [Hello, world](#hello-world)
- [Language basics](#language-basics)
- [Control flow](#control-flow)
- [Functions](#functions)
- [Classes](#classes)
- [Lists](#lists)
- [References](#references)
- [Modules and Python](#modules-and-python)
- [Keyword reference](#keyword-reference)
- [Complete example](#complete-example)
- [Project structure](#project-structure)
- [Limitations](#limitations)

## Quick start

Install the published package with Python 3.10 or newer:

```bash
python -m pip install cintra
cintra my_program.cintra
```

From a repository checkout, run an included example with `cintra learn/example1.cintra`.

Start the interactive REPL with:

```bash
cintra repl
```

The REPL executes one Cintra statement per line and keeps variables between
commands. Single-line lambda definitions work, and can be called with
`out double(4)`; multi-line blocks are not supported. Enter `exit` or `quit`
to leave, or press Ctrl-D (Ctrl-Z on Windows). An error in a command is
reported without closing the REPL.

```text
>>> var x = 10
>>> out x
10
>>> lambda double n : n * 2
>>> out double(4)
8
>>> exit
```

To run directly from a checkout without installing it:

```bash
git clone https://github.com/MerzlikinDev/Cintra-Programming-language-.git
cd Cintra-Programming-language-
python interpreter/cintra_cli.py learn/example1.cintra
```

Start the REPL or run a `.cintra` file by passing its path:

```text
python interpreter/cintra_cli.py repl
python interpreter/cintra_cli.py learn/example1.cintra
```

The interpreter reads `cintra.conf` from its own `interpreter` directory, so it can also be launched while the terminal is in another directory. The generated `.py` file is not saved by default; enable `emit_python = true` in the configuration to save it next to the input file.

## Publishing

PyPI publishing runs automatically when a version tag is pushed. Before the first release, configure a PyPI Trusted Publisher for this GitHub repository with workflow filename `publish-pypi.yml` and environment `pypi`. Then update the version in `pyproject.toml` and push the matching tag, for example `v0.1.2`. GitHub Actions builds and validates the distributions before publishing them using OIDC; no PyPI token is stored in GitHub secrets.

## Interpreter configuration

`cintra.conf` uses sections and `key = value` settings. Spaces around `=` are optional. Blank lines and lines beginning with `#` or `//` are ignored. The file can be empty; defaults are used for unspecified settings. Unknown sections or settings and invalid values are reported as configuration errors.

```conf
[general]
encoding = utf-8
warnings = normal

[compile]
emit_python = false

[debug]
print_python = false
print_stack = false
```

The available settings are:

| Section | Setting | Values / default | Effect |
|---|---|---|---|
| `general` | `encoding` | `utf-8` | Encoding used to read the Cintra source and write generated Python. |
| `general` | `warnings` | `none`, `normal` (default), `strict` | Ignore Python warnings, use the normal warning behavior, or turn warnings into errors. |
| `compile` | `emit_python` | `true` / `false` (default `false`) | Save translated Python beside the source file. |
| `debug` | `print_python` | `true` / `false` (default `false`) | Print the translated Python before execution. |
| `debug` | `print_stack` | `true` / `false` (default `false`) | Print the execution namespace after success or failure. |

The checked-in `cintra.conf` contains only comments, so the interpreter uses the defaults above.

## Hello, world

```cintra
out "Hello, world!"
```

```text
$ python interpreter/cintra_cli.py hello.cintra
print("Hello, world!")
Hello, world!
Program have been done with exit code 0.
```

English and Russian keywords are interchangeable:

```cintra
вывести "Привет, мир!"
```

## Language basics

Cintra is line-oriented. Statements normally occupy one line, and whitespace is not significant around the `=` operator in the newer translator.

### Variables

```cintra
var x = 10
let name = "Alice"
переменная pi = 3.14

x = 20
```

`var`, `let`, and `переменная` declare or assign a variable. Plain assignment also works.

### Assignment operators

| Operator | Meaning |
|---|---|
| `=` | assign |
| `+=` | add and assign |
| `-=` | subtract and assign |
| `*=` | multiply and assign |
| `/=` | divide and assign |
| `//=` | floor divide and assign |
| `%=` | modulo and assign |
| `**=` | power and assign |

```cintra
var n = 5
n += 3
n *= 2
out n
```

All variables are stored in a shared global Python dictionary.

### Comments

A comment is a line beginning with `//`:

```cintra
// this is ignored
out "this runs"
```

### Operators

| Type | Operators |
|---|---|
| Logical | `&&`, `\|\|` |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` |
| Arithmetic | `+`, `-`, `*`, `/`, `//`, `%`, `**` |

`&&` and `||` are translated to Python `and` and `or`.

### Input and output

```cintra
out "Enter your age:"
in age
out "Next year:"
out age + 1
```

Declare an existing variable first when its input should be converted to a number:

```cintra
var age = 0
in age
out age + 1
```

Print a value's Python type:

```cintra
out_type 42
вывести_тип "hello"
```

## Control flow

### Conditionals

```cintra
if x > 10
    out "big"
elif x > 5
    out "medium"
else
    out "small"
endif
```

Use `elif` (or Russian `в другом случае`) for additional conditions.

Russian form:

```cintra
если x > 10
    вывести "большое"
в другом случае x > 5
    вывести "среднее"
иначе
    вывести "маленькое"
конецесли
```

The trailing `:` after `if` or `while` is optional.

### While loops

```cintra
var i = 0
while i < 5
    out i
    i += 1
whileend
```

```cintra
пока i < 5
    вывести i
    i += 1
покаконец
```

### For loops

```cintra
for item in items
    out item
forend
```

Russian forms:

```cintra
для item в items
    вывести item
конецдля
```

The syntax is translated to `for item in items`.

### Continue and break

```cintra
continue
break
```

Russian forms:

```cintra
продолжить
выйти
```

### Exception handling

Use `try` with optional `except` clauses and an optional `finally` clause,
then close the block with `endtry`. An exception type is optional; `except`
without a type catches any exception. An exception target can be bound with
`as`.

```cintra
try
    out 10 / 0
except ZeroDivisionError as error
    out "Cannot divide by zero"
finally
    out "This always runs"
endtry
```

Russian keywords are `попробуй`, `ошибка`, `наконец`, and `конецпробы`.

## Standard library

Load the experimental standard library with:

```cintra
lib stdlib
```

It provides Fibonnaci and list helpers, random and time helpers, and utility
functions for numbers, strings, and collections:

```text
Numbers: abs, floor, ceil, round, clamp, is_even, is_odd, average
Strings: string_length, trim, upper, lower, contains, starts_with,
         ends_with, replace, join_strings, split_string
Lists: first, last, reversed, sorted_values
Random/time: randint, god_choice, rand_float, rand_range, shuffle,
             unix_time, time_ms, sleep
```

Example:

```cintra
lib stdlib
out clamp(150, 0, 100)
out upper("cintra")
out average([10, 20, 30])
```

## Functions

```cintra
func greet(name)
    out "Hello, " + name
funcend

call greet("Alice")
вызвать greet("Bob")
```

Call arguments may use Cintra/Python-style expressions. Parentheses are supported in function headers.

Russian form:

```cintra
функция add(a, b)
    вернуть a + b
конецфункции

вызвать add(2, 3)
```

### Lambdas

```cintra
lambda double x : x * 2
call double(5)
```

A lambda body is a Python expression. In the current translator, prefix the expression with `return` when necessary:

```cintra
lambda triple x : return x * 3
call triple(5)
```

## Classes

```cintra
class Animal
    func speak()
        out "..."
    funcend
classend

class Dog Animal
    func speak()
        out "Woof"
    funcend
classend

var dog = Dog()
out dog.speak()
```

Alternative English and Russian declarations:

```cintra
struct Point
    func describe()
        out "A point"
    funcend
structend
```

`класс`, `структура`, `конецкласса`, and `конецструктуры` are also accepted.

## Lists

```cintra
var items = []
push items 10
push items 20
out items

delete items 0
clear items
```

`push` appends a value, `delete` removes `items[index]`, and `clear` replaces the list with `[]`.

## References

Cintra supports C++-inspired address and dereference syntax:

```cintra
var x = 10
var p = &x

out *p       // 10
*p = 25      // changes x
out x        // 25

*p += 5
out x        // 30
```

- `&x` creates a reference to the variable named `x`.
- `*p` reads the value stored by the reference.
- `*p = value` writes through the reference.
- `*p += value`, `*=`, `/=`, `//=`, `%=`, and `**=` are also supported.
- A reference continues to point to the original variable even if the pointer variable is reassigned.

References can be used in expressions and conditions:

```cintra
var y = 2
var q = &y

var z = *p + *q
if *p > 20
    out z
endif
```

## Modules and Python

### Python modules

```cintra
include math
include random
pythonblock
print(math.sqrt(9))
pythonend
```

### Cintra modules

```cintra
lib learn/example1.cintra
```

Cintra modules are transpiled and inserted into the current generated Python program.

### Raw Python blocks

```cintra
pythonblock
print("raw Python")
pythonend
```

Python blocks pass their contents directly to the generated Python source.

> **Security:** Cintra expressions and Python blocks can execute Python code. Only run source you trust.

## Keyword reference

| Concept | English | Russian |
|---|---|---|
| Variable | `var`, `let` | `переменная` |
| Print | `out` | `вывести` |
| Input | `in` | `ввести` |
| Print type | `out_type` | `вывести_тип` |
| If | `if` | `если` |
| Else if | `elif` | `в другом случае` |
| Else | `else` | `иначе` |
| End if | `endif` | `конецесли` |
| While | `while` | `пока` |
| End while | `whileend` | `покаконец` |
| For | `for` | `для` |
| End for | `forend` | `конецдля` |
| Continue | `continue` | `продолжить` |
| Break | `break` | `выйти` |
| Try | `try` | `попробуй` |
| Except | `except` | `ошибка` |
| Finally | `finally` | `наконец` |
| End try | `endtry` | `конецпробы` |
| Function | `func` | `функция` |
| End function | `funcend` | `конецфункции` |
| Return | `return` | `вернуть` |
| Lambda | `lambda` | `лямбда` |
| Call | `call` | `вызвать` |
| Push | `push` | `добавить` |
| Delete | `delete` | `удалить` |
| Clear | `clear` | `очистить` |
| Address | `&name` | `&name` |
| Dereference | `*reference` | `*reference` |
| Include module | `include` | `подключить` |
| Include Cintra module | `lib` | `библиотека` |
| Python block | `pythonblock` | `блокпитона` |
| End Python block | `pythonend` | `конецпитона` |
| Class | `class` / `struct` | `класс` / `структура` |
| End class | `classend` / `structend` | `конецкласса` / `конецструктуры` |

## Complete example

```cintra
// FizzBuzz
var i = 1
while i <= 20
    if i % 15 == 0
        out "FizzBuzz"
    else
        if i % 3 == 0
            out "Fizz"
        else
            if i % 5 == 0
                out "Buzz"
            else
                out i
            endif
        endif
    endif
    i += 1
whileend
```

More programs:

- [learn/example1.cintra](learn/example1.cintra)
- [learn/example2.cintra](learn/example2.cintra)
- [learn/example3.cintra](learn/example3.cintra)
- [interpreter/stdlib](interpreter/stdlib)
- [Standard library](#standard-library)

## Project structure

```text
interpreter/cintra.py      — interpreter and source-to-Python translator
interpreter/cintra_cli.py  — installed command-line launcher
interpreter/stdlib         — experimental Cintra standard library
learn/                 — documentation and example programs
indev/                 — experimental C++ implementation
O'S RULES/             — project rule documents
```

## Limitations

- The project is educational and experimental.
- The implementation is line-oriented and has limited syntax diagnostics.
- Cintra is transpiled to Python, so Python syntax and semantics apply to expressions.
- Variables share a global namespace; block-local scoping is not provided.
- Indentation is used for readability and is not a parser delimiter.
- The C++ implementation in `indev/` is not an implementation of the complete Python interpreter.
- The standard library is experimental.

## Contributing

Bug reports, feature ideas, and pull requests are welcome:

- [Open an issue](https://github.com/MerzlikinDev/Cintra-Programming-language-/issues)
- [View releases](https://github.com/MerzlikinDev/Cintra-Programming-language-/releases)
- [Read the source](https://github.com/MerzlikinDev/Cintra-Programming-language-/blob/main/interpreter/cintra.py)
- [GPL-3.0 license](LICENSE)
