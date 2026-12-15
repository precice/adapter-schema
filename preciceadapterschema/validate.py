"""
preCICE Adapter Schema Validation Package

This package provides validation functionality for preCICE adapter configurations.
"""

import json
import jsonschema
from functools import cache
from importlib.resources import files


@cache
def _load_schema():
    """Load and cache the JSON schema."""
    schema_text = files("preciceadapterschema").joinpath("precice_adapter_config.schema.json").read_text()
    return json.loads(schema_text)


def validate(instance: dict) -> None:
    """
    Validate the adapter configuration and check data names for duplicates.

    Args:
        instance: The configuration data to validate (dict or JSON-compatible object)

    Raises:
        jsonschema.exceptions.ValidationError: If the instance is invalid or a
            data name occurs twice in the same read_data or write_data list.
        jsonschema.exceptions.SchemaError: If the schema itself is invalid
    """
    schema = _load_schema()
    jsonschema.validate(instance=instance, schema=schema)

    # JSON Schema's uniqueItems compares whole objects, not just their names.
    for index, interface in enumerate(instance["interfaces"]):
        for field in ("read_data", "write_data"):
            seen = set()
            for position, data in enumerate(interface.get(field, [])):
                name = data["name"]
                if name in seen:
                    raise jsonschema.exceptions.ValidationError(
                        f"Duplicate data name {name!r} in {field} on mesh "
                        f"{interface['mesh_name']!r}",
                        path=["interfaces", index, field, position, "name"],
                        instance=name,
                    )
                seen.add(name)


__all__ = ['validate']
