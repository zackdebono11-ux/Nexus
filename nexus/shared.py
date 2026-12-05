
import json
from pathlib import Path


class SharedVariables:

    def get_file_path(self):
        """Return the shared variables JSON file path."""
        return self.data_directory / "variables.json"

    def __init__(self):
        self.variables = {}
        self.shared_names = set()

        self.data_directory = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "shared"
        )

        self.data_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def share(self, name, value):
        """Make a NEXUS variable available to external languages."""

        self.variables[name] = value
        self.shared_names.add(name)

        self._save()

        print(f"[NEXUS] Shared variable: {name}")

    def get(self, name):
        """Retrieve a shared variable."""

        if name not in self.shared_names:
            raise NameError(
                f"Variable '{name}' is not shared."
            )

        return self.variables[name]

    def update(self, name, value):
        """Update an existing shared variable."""

        if name not in self.shared_names:
            raise NameError(
                f"Variable '{name}' is not shared."
            )

        self.variables[name] = value
        self._save()

    def export_json(self):
        """Export shared variables as JSON."""

        return json.dumps({
            name: self.variables[name]
            for name in self.shared_names
        })

    def _save(self):
        """Save shared variables to a JSON file."""

        data = {
            name: self.variables[name]
            for name in self.shared_names
        }

        output = self.data_directory / "variables.json"

        output.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )
