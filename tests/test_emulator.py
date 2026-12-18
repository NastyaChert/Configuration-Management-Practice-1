"""Модульные тесты для эмулятора оболочки (Вариант №2)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath("src"))

from shell import ShellEmulator  # noqa: E402
from vfs import VirtualFileSystem  # noqa: E402


class TestEmulator(unittest.TestCase):
    """Набор тестов для проверки VFS, парсера и команд."""

    def setUp(self):
        """Подготовка VFS из тестовой папки deep перед каждым тестом."""
        self.vfs = VirtualFileSystem()
        self.vfs.load_from_disk("vfs_samples/deep")
        self.shell = ShellEmulator(self.vfs)

    def test_vfs_load_error(self):
        """Проверка ошибки при несуществующем пути VFS."""
        broken_vfs = VirtualFileSystem()
        with self.assertRaises(FileNotFoundError):
            broken_vfs.load_from_disk("vfs_samples/unknown_folder")

    def test_ls_and_cd(self):
        """Проверка навигации cd и вывода списка ls."""
        out, err = self.shell.execute_line("ls")
        self.assertFalse(err)
        self.assertIn("level1/", out)
        self.assertIn("root.log", out)

        _, err = self.shell.execute_line("cd level1/level2")
        self.assertFalse(err)
        self.assertEqual(self.vfs.get_pwd(), "~/level1/level2")

        out, err = self.shell.execute_line("ls")
        self.assertFalse(err)
        self.assertIn("data.txt", out)

    def test_echo_and_env_vars(self):
        """Проверка раскрытия переменных окружения и echo."""
        os.environ["TEST_SHELL_VAR"] = "MIREA_2026"
        out, err = self.shell.execute_line("echo Value: \$TEST_SHELL_VAR")
        self.assertFalse(err)
        self.assertEqual(out, "Value: MIREA_2026")

    def test_chmod_in_memory(self):
        """Проверка изменения прав доступа в памяти командой chmod."""
        _, err = self.shell.execute_line("chmod 755 root.log")
        self.assertFalse(err)
        out, _ = self.shell.execute_line("ls -l")
        self.assertIn("-rwxr-xr-x root.log", out)

        _, err_bad = self.shell.execute_line("chmod 999 root.log")
        self.assertTrue(err_bad)

    def test_comments_and_unknown_command(self):
        """Проверка игнорирования комментариев и обработки неизвестных команд."""
        out, err = self.shell.execute_line("   # Это комментарий")
        self.assertFalse(err)
        self.assertEqual(out, "")

        out, err = self.shell.execute_line("abracadabra")
        self.assertTrue(err)
        self.assertIn("команда не найдена", out)

    def test_exit_command(self):
        """Проверка завершения цикла REPL по команде exit."""
        self.assertTrue(self.shell.running)
        self.shell.execute_line("exit")
        self.assertFalse(self.shell.running)


if __name__ == "__main__":
    unittest.main()
