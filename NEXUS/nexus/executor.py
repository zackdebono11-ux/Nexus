
import subprocess
import sys
import shutil
from pathlib import Path

from .languages.cobol import execute_cobol
from .languages.fortran import execute_fortran


# NEXUS language interpreter registry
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
        "command": ["Rscript", "-e"],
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


def available_languages():
    available = []

    for language, config in INTERPRETERS.items():
        executable = config["command"][0]

        if shutil.which(executable):
            available.append(language)

        elif language == "cobol":
            if Path(
                r"C:\msys64\ucrt64\bin\cobc.exe"
            ).exists():
                available.append(language)

        elif language == "fortran":
            if Path(
                r"C:\msys64\ucrt64\bin\gfortran.exe"
            ).exists():
                available.append(language)

    if sys.platform == "win32":
        available.append("batch")

    return available


def execute_language(language, code):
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

        if language == "cobol":
            execute_cobol(code)
            return

        if language == "fortran":
            execute_fortran(code)
            return

        executable = config["command"][0]

        if not shutil.which(executable):
            raise RuntimeError(
                f"{language} interpreter is not installed "
                f"or is missing from PATH."
            )

        if config.get("stdin"):
            result = subprocess.run(
                config["command"],
                input=code,
                text=True,
                check=False
            )
        else:
            result = subprocess.run(
                config["command"] + [code],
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
