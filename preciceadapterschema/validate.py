"""
preCICE Adapter Schema Validation Package

This package provides validation functionality for preCICE adapter configurations.
"""

import json
from functools import cache
from importlib.resources import files
from pathlib import Path

import jsonschema
import yaml


@cache
def _load_schema():
    """Load and cache the JSON schema."""
    schema_text = files("preciceadapterschema").joinpath("precice_adapter_config.schema.json").read_text()
    return json.loads(schema_text)


def validate_file(path: str | Path) -> None:
    """Read a JSON or YAML adapter configuration and validate it.

    Parsing errors propagate from the corresponding parser. Files with
    unsupported extensions raise ValueError.
    """
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".json":
        loader = json.load
    elif suffix in (".yaml", ".yml"):
        loader = yaml.safe_load
    else:
        raise ValueError(f"Unsupported configuration file extension: {suffix!r}")

    with path.open(encoding="utf-8") as stream:
        instance = loader(stream)
    validate(instance)


def validate(instance: dict) -> None:
    """
    Validate instance data against the preCICE adapter configuration schema.

    Args:
        instance: The configuration data to validate (dict or JSON-compatible object)

    Raises:
        jsonschema.exceptions.ValidationError: If the instance is invalid
        jsonschema.exceptions.SchemaError: If the schema itself is invalid
    """
    schema = _load_schema()
    jsonschema.validate(instance=instance, schema=schema)


__all__ = ['validate', 'validate_file']
