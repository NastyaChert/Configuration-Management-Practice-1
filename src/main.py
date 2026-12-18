"""Точка входа в эмулятор командной строки (Вариант №2)."""

import argparse
import sys
from shell import ShellEmulator
from vfs import VirtualFileSystem


def parse_args(argv=None):
    """Разбор аргументов командной строки --vfs и --script."""
    parser = argparse.ArgumentParser(
        description="Эмулятор командной строки UNIX-подобной ОС"
    )
    parser.add_argument(
        "--vfs",
        type=str,
        default=None,
        help="Путь к физической директории VFS",
    )
    parser.add_argument(
        "--script",
        type=str,
        default=None,
        help="Путь к стартовому скрипту эмулятора",
    )
    return parser.parse_args(argv)


def main():
    """Запуск эмулятора с отладочным выводом параметров."""
    args = parse_args()
    print("[DEBUG] Параметры запуска:")
    print(f"  --vfs    = {args.vfs}")
    print(f"  --script = {args.script}")

    vfs = VirtualFileSystem()
    try:
        vfs.load_from_disk(args.vfs)
    except (FileNotFoundError, ValueError) as err:
        print(f"[Ошибка загрузки VFS] {err}")
        sys.exit(1)

    emulator = ShellEmulator(vfs)
    if args.script:
        emulator.run_script(args.script)
    if emulator.running:
        emulator.run_interactive()


if __name__ == "__main__":
    main()
