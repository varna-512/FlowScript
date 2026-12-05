# FlowScript Mini Compiler

FlowScript Mini Compiler is a small educational compiler and flowchart generator for a Python-inspired language. It accepts explicit `START`/`END` blocks, compiles source into an AST and intermediate instructions, checks names and control-flow rules, then draws a Mermaid flowchart. A small interpreter is also exposed through the API for compiler exercises.

## Purpose

This project demonstrates the main stages of a mini compiler in code that is suitable for a first compiler-design project. The web interface keeps the workflow to three areas: Source, Flowchart, and Console Results.

## Compiler architecture

```text
Source → Lexer → Parser → AST → Semantic Analysis → Symbol Table
       → Intermediate Representation → Flowchart Generator → Mermaid Renderer
```

The lexer creates tokens with line and column positions. A hand-written recursive-descent parser builds AST nodes without relying on Python's parser. Semantic analysis checks variable/function names, argument counts, condition types, and loop/function control statements. The intermediate generator emits simple three-address instructions and labels. The flowchart generator creates nodes and directed edges from the AST. The browser renders Mermaid and only reports compilation success after rendering completes.

## Keywords and syntax words

The 14 reserved language keywords are:

| Keyword | Meaning |
| --- | --- |
| `START` | Begin a program |
| `END` | Close a program or one explicit block |
| `INPUT` | Read a named input value |
| `PRINT` | Display one or more expressions |
| `IF` | Begin a conditional branch |
| `ELIF` | Add another conditional branch |
| `ELSE` | Add the remaining false branch |
| `WHILE` | Repeat while a condition is true |
| `FOR` | Repeat over a range of integers |
| `FUNCTION` | Define a named function at program level |
| `RETURN` | Leave the current function and optionally return a value |
| `BREAK` | Exit the nearest loop |
| `CONTINUE` | Continue at the nearest loop's next check |

`IN` and `RANGE` are contextual syntax words in the required `FOR` form. `AND`, `OR`, and `NOT` are logical operators. `TRUE` and `FALSE` are boolean literals. They are recognized by the parser but are not reserved statement keywords.

## Complete syntax

Each statement and expression must fit on one source line. Indentation is ignored and has no effect on blocks. Blocks close with a standalone `END`; an IF/ELIF/ELSE chain shares one closing `END`. A program has its own final `END`. Blank lines and `#` line comments are allowed. Names start with a letter or underscore and may then contain letters, digits, or underscores. Function definitions are at program level.

### Assignment

An assignment creates a variable the first time and updates it thereafter. Compound assignment operators are not supported.

```text
total = 10
total = total + 1
twice = total * 2
```

### Input

`INPUT` names a variable whose value is provided in the API's `inputs` object. The compile-only web interface validates and draws the program but does not execute it.

```text
INPUT age
```

### Print

`PRINT` accepts one expression or a comma-separated list of expressions. Multiple values are separated by a space when executed.

```text
PRINT "Hello World"
PRINT "Result:", total
```

Strings may use single or double quotes. Newline, tab, quote, and backslash escapes are supported.

### IF, ELIF, and ELSE

Conditions use a boolean expression, typically a comparison. The branch chain has one closing `END`.

```text
IF age >= 18
    PRINT "Eligible"
ELIF age == 17
    PRINT "Almost eligible"
ELSE
    PRINT "Not eligible"
END
```

Any number of `ELIF` branches is accepted. IF blocks can be nested.

### WHILE

```text
WHILE count < 5
    PRINT count
    count = count + 1
END
```

### FOR

`RANGE(start, stop)` uses integer bounds, an inclusive start and exclusive stop, increments by one, and has no custom step syntax.

```text
FOR i IN RANGE(1, 6)
    PRINT i
END
```

### FUNCTION and parameters

Function definitions appear at program level. Parameters are comma-separated names. Functions can be called in expressions and in `PRINT`.

```text
FUNCTION add(a, b)
    result = a + b
    RETURN result
END
```

### RETURN

`RETURN expression` ends the current function path and supplies a value. Bare `RETURN` ends the function with no value. Return outside a function is a semantic error.

### BREAK and CONTINUE

`BREAK` exits the nearest enclosing loop. `CONTINUE` proceeds to the next `WHILE` condition or the `FOR` increment. Both must occur inside a loop. They may appear inside nested conditionals.

## Operators

Supported operators are:

- Arithmetic: `+`, `-`, `*`, `/`, `%`; unary `-`.
- Comparisons: `==`, `!=`, `<`, `<=`, `>`, `>=`.
- Boolean: `AND`, `OR`, `NOT`.
- Parentheses group expressions; arithmetic and boolean expressions follow conventional precedence (`NOT`/unary minus, multiplication, addition, comparisons, `AND`, then `OR`).
- `+` also concatenates two strings.

The language has integer and decimal numeric literals, strings, booleans, variables, and function calls. It has no explicit type declarations. Semantic checking rejects undefined names and incompatible basic operations.

## Complete example program

```text
START
FUNCTION add(a, b)
    result = a + b
    RETURN result
END

INPUT value
sum = add(value, 20)
IF sum >= 30
    PRINT "Result:", sum
ELIF sum >= 20
    PRINT "Small result:", sum
ELSE
    PRINT "Below 20"
END
END
```

## Flowchart symbols

| Construct | Symbol |
| --- | --- |
| Start and end | Oval |
| Assignment and control-flow markers | Rectangle |
| Input and print | Parallelogram |
| IF, ELIF, WHILE, and FOR condition | Diamond with YES/NO edges |
| Function definition | Double-bordered rectangle |
| Return | Return rectangle connected to that function's end |
| FOR | Initialization rectangle, decision diamond, and increment rectangle |
| BREAK / CONTINUE | Rectangle connected to the nearest loop exit / continuation target |

Conditional paths merge after branches. Loop bodies return to their condition; `FOR CONTINUE` goes through the increment. Functions are drawn in separate flowchart regions. The flowchart panel supports Zoom In, Zoom Out, Fit to Screen, and scrolling while zoomed.

## Installation

Requires Python 3.12 or newer.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

From the project directory, start Flask:

```powershell
python -m backend.app
```

Open <http://127.0.0.1:5000/>. The browser loads Mermaid 11 from jsDelivr to render flowcharts, so rendering requires network access. The API provides `GET /api/health`, `POST /api/compile`, and `POST /api/execute`.

Example compile request:

```json
{"source_code":"START\nINPUT value\nPRINT value * 2\nEND"}
```

Example execution request:

```json
{"source_code":"START\nINPUT value\nPRINT value * 2\nEND", "inputs":{"value":5}}
```

## Tests

Run the automated compiler and API suite from the project directory:

```powershell
python -m unittest discover -s tests -v
```

The suite covers language constructs, semantic diagnostics, interpreter behavior, API integration, flowchart shapes and edges, unique node identifiers, and rendering graph input. Zoom sizing is implemented in the browser UI.

## Limitations

- Expressions and statements are single-line; indentation and Python syntax are not used.
- FOR supports only integer-like unit steps and an exclusive stop value.
- There are no arrays, imports, user-defined types, global declarations, or explicit type declarations.
- Function return types are not inferred or statically enforced; runtime execution has a step limit.
- The API interpreter is for small demonstrations. The web dashboard compiles programs and displays flowcharts but does not execute them.
- Flowchart rendering uses the Mermaid library served by jsDelivr.
