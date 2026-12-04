
import sys

from nexus.executor import show_languages
from nexus.parser import parse
from nexus.runtime import NexusRuntime


VERSION = "0.1.0"


def main():
    if len(sys.argv) < 2:
        print(f"NEXUS {VERSION}")
        print("Usage: python main.py <file.nex>")
        print("       python main.py --languages")
        return

    if len(sys.argv) == 2 and sys.argv[1] == "--languages":
        show_languages()
        return

    filename = sys.argv[1]

    if not filename.endswith(".nex"):
        print("[NEXUS ERROR] Expected a .nex file.")
        sys.exit(1)

    try:
        with open(filename, "r", encoding="utf-8") as file:
            source = file.read()

        statements = parse(source)

        runtime = NexusRuntime()
        runtime.execute(statements)

    except (SyntaxError, NameError, RuntimeError) as error:
        print(f"\n[NEXUS ERROR] {error}")
        sys.exit(1)

    except FileNotFoundError:
        print(f"[NEXUS ERROR] File not found: {filename}")
        sys.exit(1)


if __name__ == "__main__":
    main()
