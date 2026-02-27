# SansSkript (S#) - Features List

This document tracks the features natively implemented and supported in **SansSkript (S#)** across different version lifecycles.

---

## Version 1.0 (Current)

### Language Architecture & Compilation Pipeline
*   **Lexical Lexer System (`lexer.py`)**: A fully deterministic tokenization layer tracking explicit line and column coordinates. Safely catches and handles multi-character logical operators (`==`, `!=`, `>=`, `<=`, `&&`, `||`) without ambiguous bleeding.
*   **Abstract Syntax Tree (`ast_nodes.py`)**: Generates structured logic routing for `FunctionDecl`, `Block`, `WhileStmt`, `ForStmt`, `BinaryExpr`, `UnaryExpr`, `PrintStmt`, etc., prior to compilation to organize syntax flow programmatically.
*   **Pratt Parsing Engine (`parser.py`)**: Implements strict C-like operator precedence climbing algorithms. This ensures that a mathematical or logical statement like `3 + 4 * 2 && true` evaluates flawlessly as `(3 + (4 * 2)) && true` on the tree structure natively.
*   **Two-Pass Semantic Analysis (`semantic_analyzer.py`)**: Scans all global function signatures before evaluating their nested local scopes. This allows recursion (`function A calling A`) and out-of-order declarations (`function A calling B before B is defined`) safely.
*   **Scope Isolation Engine**: Safely manages layered block scopes to prevent redeclaration or "use before assignment" crashes. Variables isolated in an `if` block disappear upon exiting back to the main local flow.
*   **Static Type Checking Checkers**: Enforces strict deterministic types on initializations preventing invalid implicit conversions (`sankhya = "hello"` will be thrown accurately before execution reaches C transpilation).

### SansSkript Vocabulary & Mechanics
*   **Sanskrit/Hinglish Lexical Definitions**: Replaces rigid English terms with culturally robust vocabulary commands.
    *   `karya` (function creation)
    *   `yadi` / `anyatha` (if/else control flow)
    *   `punar` / `yavat` (for/while loops)
    *   `vaktum` (print)
    *   `pratyarpan` (return statement for functions)
*   **Explicit Data Primitives**: Enforces five explicit core typed arrays internally mapping perfectly to standard C bytes strings:
    *   `sankhya` -> `int` (Integer values)
    *   `ansh` -> `float` (Floating point numbers)
    *   `satya` -> `bool` (Boolean true/false)
    *   `varna` -> `char` (Single textual character)
    *   `vakya` -> `char*` (Extended string literals)
*   **Polymorphic vaktum execution**: Natively converts the user's S# parameter input within `vaktum()` to the safe underlying C `printf` format identifier behind the scenes (`%d`, `%f`, `%s`, etc.) flawlessly.

### C Backend & User Workflow
*   **Automated Cross-Transpilation (`codegen.py`)**: Transforms the processed S# AST into cleanly validated, standardized `#include <stdio.h>` C language architecture.
*   **CLI Orchestrator (`Scc.bat` & `main.py`)**: A lightning-fast custom CLI wrapper named `Scc` that executes the AST validation, transpiles to `.c` files, automatically fires off to a C compiler, and directly executes the resulting binary program seamlessly into the user's terminal window.

### Tooling & Automation
*   **Dynamic OS Portability Structure**: The compiler operates via 100% path-relative resolving via native Python logic—meaning no hardcoded developer paths or user profile locks exist anywhere in the abstraction structure. Send the project zip anywhere, it will run.
*   **Dynamic GCC Autoloader (`download_gcc.py`)**: The pipeline detects if the host Windows machine lacks a C Compiler array. If missing, it immediately reaches out to GitHub and silently fetches, isolates, and unpacks a lightweight `w64devkit` locally inside the workspace—completely side-stepping Windows Environment `PATH` configurations for new users.
*   **Cleanup Destruction Routing**: The executor intelligently tracks transpiled `.c` and generated `.exe` binaries inside the executing directory and instantly trashes them using `os.remove()` the moment S# runtime logic finishes printing, leaving your filesystem completely uncluttered!
