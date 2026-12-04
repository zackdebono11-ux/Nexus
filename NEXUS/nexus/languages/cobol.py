
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def find_cobc():
    """Find the GnuCOBOL compiler."""

    compiler = shutil.which("cobc")

    # Default MSYS2 UCRT64 installation location.
    if compiler is None:
        default_compiler = Path(
            r"C:\msys64\ucrt64\bin\cobc.exe"
        )

        if default_compiler.exists():
            compiler = str(default_compiler)

    if compiler is None:
        raise RuntimeError(
            "GnuCOBOL compiler not found. "
            "Install GnuCOBOL or add its bin directory to PATH."
        )

    return Path(compiler).resolve()


def execute_cobol(code):
    """Compile and execute a COBOL program."""

    compiler = find_cobc()
    compiler_directory = compiler.parent
    msys_root = compiler.parent.parent

    environment = os.environ.copy()

    # Make sure GCC and the other MSYS2 tools can be found.
    environment["PATH"] = (
        str(compiler_directory)
        + os.pathsep
        + environment.get("PATH", "")
    )

    # Configure GnuCOBOL automatically.
    config_directory = (
        msys_root / "share" / "gnucobol" / "config"
    )

    if config_directory.exists():
        environment["COB_CONFIG_DIR"] = str(config_directory)

    with tempfile.TemporaryDirectory(prefix="nexus_cobol_") as folder:
        folder_path = Path(folder)

        source_file = folder_path / "program.cob"
        executable = folder_path / (
            "program.exe" if os.name == "nt" else "program"
        )

        source_file.write_text(
            code.rstrip() + "\n",
            encoding="utf-8"
        )

        # Compile the COBOL source.
        compile_result = subprocess.run(
            [
                str(compiler),
                "-x",
                "-free",
                "-o",
                str(executable),
                str(source_file),
            ],
            cwd=folder,
            env=environment,
            capture_output=True,
            text=True,
        )

        if compile_result.stdout:
            print(compile_result.stdout, end="")

        if compile_result.stderr:
            print(compile_result.stderr, end="")

        if compile_result.returncode != 0:
            raise RuntimeError(
                f"COBOL compilation failed "
                f"(exit code {compile_result.returncode})"
            )

        # Run the compiled program.
        run_result = subprocess.run(
            [str(executable)],
            cwd=folder,
            env=environment,
            check=False,
        )

        if run_result.returncode != 0:
            raise RuntimeError(
                f"COBOL program exited with code "
                f"{run_result.returncode}"
            )
