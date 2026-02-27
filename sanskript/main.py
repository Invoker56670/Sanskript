import sys
import os
from lexer import Lexer, LexerError
from parser import Parser, ParserError
from semantic_analyzer import SemanticAnalyzer, SemanticError
from codegen import CodeGenerator

def compile_source(file_path: str):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        sys.exit(1)

    print(f"Compiling {file_path}...")

    # Lexical Analysis
    try:
        lexer = Lexer(source)
    except Exception as e:
        print(f"Failed to initialize Lexer: {e}")
        sys.exit(1)

    # Parsing
    try:
        parser = Parser(lexer)
        ast = parser.parse()
    except LexerError as e:
        print(f"Lexer Error: {e}")
        sys.exit(1)
    except ParserError as e:
        print(f"Parser Error: {e}")
        sys.exit(1)

    # Semantic Analysis
    try:
        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)
    except SemanticError as e:
        print(f"Semantic Error: {e}")
        sys.exit(1)

    # Code Generation
    try:
        codegen = CodeGenerator()
        c_code = codegen.generate(ast)
    except Exception as e:
        print(f"Code Generation Error: {e}")
        sys.exit(1)

    # Output C file
    base_name = os.path.splitext(file_path)[0]
    c_file_path = f"{base_name}.c"
    
    with open(c_file_path, 'w', encoding='utf-8') as f:
        f.write(c_code)
        
    
    # Attempt to compile and run
    import subprocess
    import download_gcc
    
    gcc_path = download_gcc.ensure_gcc()
    if not gcc_path:
        print("\n[Notice] Cannot compile C code into executable without GCC.")
        print(f"You can still view the generated C code in '{c_file_path}'.")
        return
        
    exe_name = f"{base_name}.exe" if os.name == 'nt' else base_name
    
    abs_gcc_path = os.path.abspath(gcc_path)
    abs_c_file = os.path.abspath(c_file_path)
    abs_exe_name = os.path.abspath(exe_name)
    
    # Inject GCC bin directory into PATH so GCC can find cc1.exe, ld.exe, etc.
    env = os.environ.copy()
    gcc_bin_dir = os.path.dirname(abs_gcc_path)
    env["PATH"] = gcc_bin_dir + os.pathsep + env.get("PATH", "")

    try:
        subprocess.run([abs_gcc_path, abs_c_file, "-o", abs_exe_name], check=True, env=env)
        print("="*40)
        
        # Run the executable
        run_cmd = [abs_exe_name]
        subprocess.run(run_cmd)
        print("="*40)
        
        # Clean up generated files
        try:
            os.remove(abs_c_file)
            os.remove(abs_exe_name)
        except OSError as e:
            print(f"[Cleanup Error] Could not remove temporary artifacts: {e}")
            
    except FileNotFoundError:
        print("\n[Notice] gcc not found on your system.")
        print("Please install gcc (e.g., via MinGW) to automatically compile S# programs.")
        print(f"You can still view the generated C code in '{c_file_path}'.")
    except subprocess.CalledProcessError:
        print("\n[Error] C Compilation failed.")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: Scc <source_file.ss>")
        sys.exit(1)
        
    compile_source(sys.argv[1])
