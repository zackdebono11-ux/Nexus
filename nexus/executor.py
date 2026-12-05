import os
import subprocess
import sys
import shutil
import tempfile
from pathlib import Path

from .languages.cobol import execute_cobol
from .languages.fortran import execute_fortran


INTERPRETERS = {
    "python": {
        "command": ["python", "-c"],
        "aliases": ["py"]
    },
    "perl": {
        "command": ["perl", "-e"],
        "aliases": []
    },
    "lua": {
        "command": ["lua", "-e"],
        "aliases": []
    },
    "ruby": {
        "command": ["ruby", "-e"],
        "aliases": []
    },
    "php": {
        "command": ["php", "-r"],
        "aliases": []
    },
    "r": {
        "command": ["Rscript"],
        "aliases": ["rscript"]
    },
    "powershell": {
        "command": ["powershell", "-NoProfile", "-Command"],
        "aliases": ["ps1"]
    },
    "tcl": {
        "command": ["tclsh"],
        "stdin": True,
        "aliases": ["tclsh"]
    },
    "julia": {
        "command": ["julia", "--startup-file=no", "-e"],
        "aliases": ["jl"]
    },
    "cobol": {
        "command": ["cobc"],
        "aliases": ["cob"]
    },
    "basic": {
        "command": ["fbc64"],
        "aliases": ["freebasic", "fb"]
    },
    "fortran": {
        "command": ["gfortran"],
        "aliases": ["f90", "f95", "f"]
    },
}


def get_language(name):
    name = name.lower()

    for language, config in INTERPRETERS.items():
        if name == language or name in config["aliases"]:
            return language, config

    return None, None


def find_basic_compiler():
    """Find the FreeBASIC compiler."""

    # Check PATH first.
    for name in ("fbc64.exe", "fbc64", "fbc.exe"):
        compiler = shutil.which(name)

        if compiler:
            return compiler

    # Check known installation locations.
    candidates = [
        Path(
            r"C:\FreeBASIC-1.10.1-winlibs-gcc-9.3.0"
            r"\FreeBASIC-1.10.1-winlibs-gcc-9.3.0\fbc64.exe"
        ),
        Path.home() / "OneDrive" / "Documents" /
        "FreeBASIC-1.10.1-winlibs-gcc-9.3.0" /
        "FreeBASIC-1.10.1-winlibs-gcc-9.3.0" /
        "fbc64.exe"
    ]

    for compiler in candidates:
        if compiler.exists():
            return str(compiler)

    # Check the NEXUS-managed installation directory.
    install_dir = (
        Path.home() / "AppData" / "Local" /
        "NEXUS" / "FreeBASIC"
    )

    if install_dir.exists():
        for compiler in install_dir.rglob("fbc.exe"):
            return str(compiler)

    return None


def available_languages():
    available = []

    for language, config in INTERPRETERS.items():

        if language == "basic":
            if find_basic_compiler():
                available.append(language)

        elif shutil.which(config["command"][0]):
            available.append(language)

        elif language == "cobol":
            if Path(r"C:\msys64\ucrt64\bin\cobc.exe").exists():
                available.append(language)

        elif language == "fortran":
            if Path(r"C:\msys64\ucrt64\bin\gfortran.exe").exists():
                available.append(language)

    if sys.platform == "win32":
        available.append("batch")

    return available


def prepare_shared_code(language, code, shared_file):
    """Load NEXUS shared variables into R or Julia."""

    shared_file = str(Path(shared_file).resolve())

    if language == "julia":
        loader = f'''
using JSON

shared_data = JSON.parsefile(raw"{shared_file}")

for (name, value) in shared_data
    symbol = Symbol(name)
    Core.eval(Main, Expr(:(=), symbol, QuoteNode(value)))
end
'''
        return loader + "\n" + code

    if language == "r":
        r_path = shared_file.replace("\\", "/").replace('"', '\\"')

        loader = f'''
shared_data <- jsonlite::fromJSON(
    "{r_path}",
    simplifyVector = TRUE
)

list2env(shared_data, envir = .GlobalEnv)
'''
        return loader + "\n" + code

    return code


def execute_r(code):
    """Execute R code through a temporary script file."""

    script_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".R",
            encoding="utf-8",
            delete=False
        ) as script:
            script.write(code)
            script_path = Path(script.name)

        return subprocess.run(
            ["Rscript", str(script_path)],
            text=True,
            check=False
        )

    finally:
        if script_path and script_path.exists():
            script_path.unlink()


def execute_basic(code):
    """Compile and execute FreeBASIC code."""

    compiler = find_basic_compiler()

    if not compiler:
        raise RuntimeError("FreeBASIC compiler was not found.")

    with tempfile.TemporaryDirectory(
        prefix="NEXUS_BASIC_"
    ) as temp:

        folder = Path(temp)
        source = folder / "program.bas"
        executable = folder / "program.exe"

        source.write_text(code, encoding="utf-8")

        print("[NEXUS] Compiling FreeBASIC...")

        compilation = subprocess.run(
            [compiler, str(source)],
            cwd=str(folder),
            check=False
        )

        if compilation.returncode != 0:
            raise RuntimeError("FreeBASIC compilation failed.")

        if not executable.exists():
            raise RuntimeError(
                "FreeBASIC did not produce the expected executable."
            )

        print("[NEXUS] Running BASIC program...")

        return subprocess.run(
            [str(executable)],
            cwd=str(folder),
            check=False
        )

def execute_python(code):
    """Execute Python with the NEXUS 3D runtime available."""

    project_root = Path(__file__).resolve().parent.parent

    runtime_imports = """
from nexus.three_d import (
    x, y,
    sin, cos, tan,
    sqrt, log, exp,
    launch_3d_graph
)
"""

    environment = __import__("os").environ.copy()

    existing_path = environment.get("PYTHONPATH", "")
    environment["PYTHONPATH"] = (
        str(project_root)
        + (os.pathsep + existing_path if existing_path else "")
    )

    return subprocess.run(
        [
            sys.executable,
            "-c",
            runtime_imports + "\n" + code
        ],
        cwd=str(project_root),
        env=environment,
        text=True,
        check=False,
    )


def execute_language(language, code, shared_file=None):
    requested_language = language.lower()

    if requested_language == "batch":
        if sys.platform != "win32":
            raise RuntimeError("Batch requires Windows.")

        print("\n[NEXUS] Executing batch...")

        result = subprocess.run(
            ["cmd.exe", "/c", code],
            check=False
        )

    else:
        language, config = get_language(requested_language)

        if config is None:
            raise RuntimeError(
                f"Unsupported language: {requested_language}"
            )

        print(f"\n[NEXUS] Executing {language}...")

        if language == "python":
            result = execute_python(code)

        elif language == "cobol":
            execute_cobol(code)
            return

        elif language == "fortran":
            execute_fortran(code)
            return

        elif language == "basic":
            result = execute_basic(code)

        else:
            executable = config["command"][0]

            if not shutil.which(executable):
                raise RuntimeError(
                    f"{language} interpreter is not installed "
                    f"or is missing from PATH."
                )

            if language in ("julia", "r") and shared_file:
                code = prepare_shared_code(
                    language,
                    code,
                    shared_file
                )

            if language == "r":
                result = execute_r(code)

            elif config.get("stdin"):
                result = subprocess.run(
                    config["command"],
                    input=code,
                    text=True,
                    check=False
                )

            else:
                result = subprocess.run(
                    config["command"] + [code],
                    text=True,
                    check=False
                )

    if result.returncode != 0:
        raise RuntimeError(
            f"{requested_language} exited with code "
            f"{result.returncode}"
        )



def show_languages():
    available = set(available_languages())

    print("\n=== NEXUS LANGUAGE REGISTRY ===")

    for language in INTERPRETERS:
        status = (
            "AVAILABLE"
            if language in available
            else "NOT INSTALLED"
        )

        print(f"{language:<15} {status}")

    if sys.platform == "win32":
        print(f"{'batch':<15} AVAILABLE")

    print("===============================\n")
