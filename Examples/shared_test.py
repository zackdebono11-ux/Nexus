import sys
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from nexus.shared import SharedVariables

shared = SharedVariables()

numbers = [10, 20, 30, 40, 50]

shared.share("numbers", numbers)

print()
print("Shared variables:")
print(shared.export_json())

print()
print("Retrieved numbers:")
print(shared.get("numbers"))