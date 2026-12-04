
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def find_gfortran():
    """Find the GNU Fortran compiler."""

    compiler = shutil.which("gfortran")

    if compiler is None:
        default_compiler = Path(
            r"C:\msys64\ucrt64\bin\gfortran.exe"
        )

        if default_compiler.exists():
            compiler = str(default_compiler)

    if compiler is None:
        raise RuntimeError(
            "GNU Fortran compiler not found. "
            "Install gfortran or add its bin directory to PATH."
        )

    return Path(compiler).resolve()


def execute_fortran(code):
    """Compile and execute a Fortran program."""

    compiler = find_gfortran()
    compiler_directory = compiler.parent

    environment = os.environ.copy()
    environment["PATH"] = (
        str(compiler_directory)
        + os.pathsep
        + environment.get("PATH", "")
    )

    with tempfile.TemporaryDirectory(
        prefix="nexus_fortran_"
    ) as folder:

        folder_path = Path(folder)

        source_file = folder_path / "program.f90"
        executable = folder_path / (
            "program.exe" if os.name == "nt" else "program"
        )

        source_file.write_text(
            code.rstrip() + "\n",
            encoding="utf-8"
        )

        compile_result = subprocess.run(
            [
                str(compiler),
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
                "Fortran compilation failed "
                f"(exit code {compile_result.returncode})"
            )

        run_result = subprocess.run(
            [str(executable)],
            cwd=folder,
            env=environment,
            check=False,
        )

        if run_result.returncode != 0:
            raise RuntimeError(
                "Fortran program exited with code "
                f"{run_result.returncode}"
            )
