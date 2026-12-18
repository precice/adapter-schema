import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import jsonschema
import yaml

import preciceadapterschema


class TestValidateFile(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def test_yaml_extensions(self):
        config = """\
participant_name: Fluid
precice_config_file_path: ../precice-config.xml
interfaces:
  - mesh_name: Fluid-Mesh
    is_received: false
"""
        for suffix in (".yaml", ".yml"):
            with self.subTest(suffix=suffix):
                path = self.directory / ("adapter" + suffix)
                path.write_text(config, encoding="utf-8")
                preciceadapterschema.validate_file(path)

    def test_invalid_yaml_config(self):
        path = self.directory / "adapter.yaml"
        path.write_text("interfaces: []", encoding="utf-8")
        with self.assertRaises(jsonschema.ValidationError):
            preciceadapterschema.validate_file(path)

    def test_malformed_yaml(self):
        path = self.directory / "adapter.yml"
        path.write_text("interfaces: [", encoding="utf-8")
        with self.assertRaises(yaml.YAMLError):
            preciceadapterschema.validate_file(path)

    def test_json(self):
        path = Path(__file__).parent / "configs" / "valid_config.json"
        preciceadapterschema.validate_file(str(path))

    def test_json_uses_strict_json_parser(self):
        path = self.directory / "adapter.json"
        path.write_text("interfaces: []", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            preciceadapterschema.validate_file(path)

    def test_unsupported_extension(self):
        path = self.directory / "adapter.xml"
        path.touch()
        with self.assertRaisesRegex(ValueError, ".xml"):
            preciceadapterschema.validate_file(path)
