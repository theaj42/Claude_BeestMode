import os
import unittest
from unittest.mock import patch

from engine.utils.dependency_manager import AUTO_INSTALL_ENV, DependencyManager


class DependencyManagerTests(unittest.TestCase):
    def setUp(self):
        self._old_env = os.environ.pop(AUTO_INSTALL_ENV, None)

    def tearDown(self):
        if self._old_env is not None:
            os.environ[AUTO_INSTALL_ENV] = self._old_env
        else:
            os.environ.pop(AUTO_INSTALL_ENV, None)

    def test_does_not_install_missing_dependencies_by_default(self):
        manager = DependencyManager("test")

        with patch("engine.utils.dependency_manager.importlib.import_module", side_effect=ImportError), \
             patch.object(manager, "_install_package") as install:
            result = manager.check_and_install_requirements(["missing-package"])

        self.assertEqual(result, {"missing-package": False})
        install.assert_not_called()

    def test_installs_missing_dependencies_when_explicitly_enabled(self):
        os.environ[AUTO_INSTALL_ENV] = "true"
        manager = DependencyManager("test")

        with patch("engine.utils.dependency_manager.importlib.import_module", side_effect=ImportError), \
             patch.object(manager, "_install_package", return_value=True) as install:
            result = manager.check_and_install_requirements(["missing-package"])

        self.assertEqual(result, {"missing-package": True})
        install.assert_called_once_with("missing-package")

    def test_maps_pip_package_names_to_import_names(self):
        manager = DependencyManager("test")

        with patch("engine.utils.dependency_manager.importlib.import_module") as import_module:
            result = manager.check_and_install_requirements(["pyyaml", "python-dotenv"])

        self.assertEqual(result, {"pyyaml": True, "python-dotenv": True})
        import_module.assert_any_call("yaml")
        import_module.assert_any_call("dotenv")


if __name__ == "__main__":
    unittest.main()
