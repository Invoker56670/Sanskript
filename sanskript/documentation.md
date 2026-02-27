# SansSkript (S#) - Official Documentation

Welcome to **SansSkript (S#)**! This is a modern, static-typed programming language that uses Sanskrit-inspired Hinglish keywords, designed with C-like syntax and strict semantics.

S# code is written in `.ss` files and transpiled into standard C code.

---

## 1. Writing Your First Program

Every S# program must have a main entry point called `pradhan`. 
The `karya` keyword is used to declare a function, and `shunya` means the function doesn't return anything (void).

```c
// hello.ss
karya shunya pradhan() {
    vaktum("Namaste World!");
}
```

To run this:
1. Save the file as `hello.ss`
2. Run the compiler and program using the built-in CLI:
   `.\Scc hello.ss`

*(Note: The `Scc` command will automatically transpile the code to C, compile it using `gcc`, and execute the resulting program immediately! If you don't have GCC, it'll still securely generate the `.c` file for you).*

---

## 2. Data Types

S# is strictly typed. You must declare the type of every variable.

| S# Keyword | Meaning | C Equivalent | Example |
| :--- | :--- | :--- | :--- |
| `sankhya` | Integer | `int` | `sankhya x = 10;` |
| `ansh` | Float/Decimal | `float` | `ansh pi = 3.14;` |
| `satya` | Boolean | `bool` | `satya is_valid = satya;` |
| `varna` | Character | `char` | `varna letter = 'A';` |
| `vakya` | String | `char*` | `vakya name = "Aryan";` |
| `shunya` | Void (No return) | `void` | `karya shunya myFunc() {}` |

*Note: The boolean literals are `satya` (true) and `asatya` (false).*

---

## 3. Variables

Variables must be declared with their assigned type before use. You can assign them a value immediately, or later.

```c
sankhya age = 22;      // Declared and initialized
ansh weight;           // Declared
weight = 65.5;         // Initialized later

vakya title = "King";
satya is_programmer = satya;
satya is_tired = asatya;
```

---

## 4. Control Flow (If / Else)

S# uses `yadi` for **if** and `anyatha` for **else**.
Conditions inside the parentheses `()` must evaluate to a boolean (`satya` type).

```c
sankhya marks = 85;

yadi (marks >= 80) {
    vaktum("Topper!");
} anyatha {
    vaktum("Mehnat karo.");
}
```

---

## 5. Loops

### The `yavat` (While) Loop
Runs as long as the condition evaluates to `satya` (true).

```c
sankhya i = 0;
yavat (i < 5) {
    vaktum(i);
    i = i + 1;
}
```

### The `punar` (For) Loop
C-style iteration loop.

```c
punar (sankhya i = 0; i < 10; i = i + 1) {
    vaktum(i);
}
```

---

## 6. Operators

S# supports standard C-style operators:

**Arithmetic:**
- `+` (Addition)
- `-` (Subtraction)
- `*` (Multiplication)
- `/` (Division)
- `%` (Modulo - Only for `sankhya`)

**Comparison:** (Returns `satya` or `asatya`)
- `==` (Equal)
- `!=` (Not Equal)
- `>` (Greater than)
- `<` (Less than)
- `>=` (Greater than or equal)
- `<=` (Less than or equal)

**Logical:**
- `&&` (AND)
- `||` (OR)
- `!` (NOT)

---

## 7. Functions (`karya`)

Functions are declared using `karya`, followed by the return type, the function name, arguments, and finally the block of code `{}`. 
Use `pratyarpan` to return a value.

```c
// A function that takes two numbers and returns their sum
karya sankhya jod(sankhya a, sankhya b) {
    pratyarpan a + b;
}

karya shunya pradhan() {
    sankhya result = jod(10, 5);
    vaktum(result); // Prints 15
}
```

---

## 8. Printing to Console

The `vaktum` command prints variables and literals to the screen. The compiler is smart enough to detect the type of the variable and format it properly!

```c
sankhya id = 42;
ansh price = 99.99;
vakya msg = "Hello";

vaktum(id);     // Output: 42
vaktum(price);  // Output: 99.990000
vaktum(msg);    // Output: Hello
```

---

## Full Example Code

```c
karya sankhya factorial(sankhya n) {
    yadi (n == 0 || n == 1) {
        pratyarpan 1;
    }
    pratyarpan n * factorial(n - 1);
}

karya shunya pradhan() {
    sankhya num = 5;
    sankhya result = factorial(num);
    
    vaktum("Factorial of 5 is:");
    vaktum(result);
}
```

Save this as `math.ss`, run `.\Scc math.ss`, and you're good to go! Happy Coding in S#!
