"""Модуль цикла REPL и интерпретации стартовых скриптов."""

import getpass
import os
import shlex
import socket
from commands import COMMAND_MAP


class ShellEmulator:
    """Эмулятор командной строки UNIX-подобной ОС."""

    def __init__(self, vfs):
        """Инициализация эмулятора с подключённой VFS."""
        self.vfs = vfs
        self.username = getpass.getuser()
        self.hostname = socket.gethostname()
        self.running = True

    def get_prompt(self):
        """Формирование приглашения к вводу username@hostname:cwd$."""
        pwd = self.vfs.get_pwd()
        return f"{self.username}@{self.hostname}:{pwd}$ "

    def execute_line(self, raw_line):
        """Разбор и выполнение одной строки команды."""
        cleaned = self._strip_comment(raw_line).strip()
        if not cleaned:
            return "", False

        expanded = os.path.expandvars(cleaned)
        try:
            tokens = shlex.split(expanded)
        except ValueError as err:
            return f"Ошибка парсинга: {err}", True

        if not tokens:
            return "", False

        cmd_name, args = tokens[0], tokens[1:]
        if cmd_name == "exit":
            self.running = False
            return "Выход из эмулятора.", False

        handler = COMMAND_MAP.get(cmd_name)
        if handler is None:
            return f"{cmd_name}: команда не найдена", True
        return handler(self.vfs, args)

    def _strip_comment(self, line):
        """Удаление комментариев Python-синтаксиса (#) вне кавычек."""
        in_quotes = False
        for idx, char in enumerate(line):
            if char in ('"', "'"):
                in_quotes = not in_quotes
            elif char == "#" and not in_quotes:
                return line[:idx]
        return line

    def run_script(self, script_path):
        """Последовательное выполнение команд из стартового скрипта."""
        if not os.path.isfile(script_path):
            print(f"[Ошибка скрипта] Файл не найден: {script_path}")
            return

        with open(script_path, "r", encoding="utf-8") as file_obj:
            for line_num, line in enumerate(file_obj, start=1):
                if not self._strip_comment(line).strip():
                    continue
                print(f"{self.get_prompt()}{line.rstrip()}")
                output, is_err = self.execute_line(line)
                if is_err:
                    print(f"[Ошибка в строке {line_num}]: {output}")
                elif output:
                    print(output)
                if not self.running:
                    break

    def run_interactive(self):
        """Запуск интерактивного диалога REPL с пользователем."""
        while self.running:
            try:
                user_input = input(self.get_prompt())
            except (EOFError, KeyboardInterrupt):
                print("\nВыход из эмулятора.")
                break
            output, _ = self.execute_line(user_input)
            if output:
                print(output)
