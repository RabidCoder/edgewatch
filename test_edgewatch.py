import logging
from pathlib import Path
import tempfile
import unittest

from edgewatch import validate_config, setup_logging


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


class TestSetupLogging(unittest.TestCase):
    def setUp(self) -> None:
        tmpdir = tempfile.TemporaryDirectory()

        self.addCleanup(tmpdir.cleanup)

        self.log_path = Path(tmpdir.name) / "logs/edgewatch.log"

        self.config = {
            "file_path": str(self.log_path),
            "max_bytes": 100500,
            "backup_count": 1,
        }

    def tearDown(self) -> None:
        logger = logging.getLogger("edgewatch")

        for handler in list(logger.handlers):
            logger.removeHandler(handler)
            handler.close()

    def test_creates_log_directory(self):
        setup_logging(self.config)

        test_file = self.log_path.is_file()
        test_dir = self.log_path.parent.is_dir()

        self.assertTrue(test_file)
        self.assertTrue(test_dir)

    def test_writes_log_message(self):
        logger = setup_logging(self.config)
        logger.info("EdgeWatch started")

        log_content = self.log_path.read_text(encoding="utf-8")

        self.assertIn("EdgeWatch started", log_content)

    def test_rotates_log_files(self):
        self.config.update({"max_bytes": 200, "backup_count": 2})

        logger = setup_logging(self.config)

        for _ in range(15):
            logger.info("EdgeWatch started")

        self.assertEqual(len(list(self.log_path.parent.iterdir())), 3)

    def test_invalid_log_path(self):
        self.log_path.parent.write_text("something", encoding="utf-8")

        with self.assertRaises(OSError):
            setup_logging(self.config)


if __name__ == "__main__":
    unittest.main()
