import unittest

from edgewatch import validate_config


class TestValidateConfig(unittest.TestCase):

    def setUp(self) -> None:
        self.config = {
            "interfaces": ["interface1", "interface2"],
            "services": [
                "service1",
                "service2",
                "service3",
                "service4",
                "service5",
            ],
            "targets": ["first", "second"],
            "check_interval": 100,
            "snapshot_interval": 100500,
            "logging": {"file_path": "file.log", "max_bytes": 100500, "backup_count": 1},
        }

    def test_valid_config(self):
        validate_config(self.config)

    def test_missing_required_key(self):
        del self.config["interfaces"]

        with self.assertRaisesRegex(ValueError, "Missing required configuration key"):
            validate_config(self.config)

    def test_empty_interfaces(self):
        self.config["interfaces"] = []

        with self.assertRaisesRegex(ValueError, "Configuration key 'interfaces' must not be empty"):
            validate_config(self.config)

    def test_invalid_interval(self):
        self.config["check_interval"] = 0

        with self.assertRaisesRegex(ValueError, "greater than zero"):
            validate_config(self.config)


if __name__ == "__main__":
    unittest.main()
