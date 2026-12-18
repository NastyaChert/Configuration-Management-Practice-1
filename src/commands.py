"""Модуль реализации команд оболочки."""

import os


def cmd_ls(vfs, args):
    """Вывод содержимого директории VFS (поддержка -l и пути)."""
    show_long = "-l" in args
    paths = [arg for arg in args if not arg.startswith("-")]
    if len(paths) > 1:
        return "ls: слишком много аргументов", True

    target = paths[0] if paths else "."
    node, _ = vfs.resolve_path(target)
    if node is None:
        return f"ls: невозможно получить доступ к '{target}': Нет файла", True
    if not node.is_dir:
        return _format_entry(node, show_long), False

    lines = [
        _format_entry(child, show_long)
        for child in node.children.values()
    ]
    return "\n".join(lines), False


def _format_entry(node, show_long):
    """Форматирование элемента для вывода команды ls."""
    suffix = "/" if node.is_dir else ""
    if not show_long:
        return f"{node.name}{suffix}"
    kind = "d" if node.is_dir else "-"
    perms = _mode_to_str(node.mode)
    return f"{kind}{perms} {node.name}{suffix}"


def _mode_to_str(mode):
    """Преобразование восьмеричных прав доступа в строку rwx."""
    chars = ["r", "w", "x"]
    result = []
    for shift in (6, 3, 0):
        triplet = (mode >> shift) & 7
        for idx, bit in enumerate((4, 2, 1)):
            result.append(chars[idx] if (triplet & bit) else "-")
    return "".join(result)


def cmd_cd(vfs, args):
    """Смена текущей директории в VFS."""
    if len(args) > 1:
        return "cd: слишком много аргументов", True
    target = args[0] if args else "/"
    node, norm_path = vfs.resolve_path(target)
    if node is None:
        return f"cd: {target}: Нет такого файла или каталога", True
    if not node.is_dir:
        return f"cd: {target}: Это не каталог", True

    parts = [p for p in norm_path.split("/") if p]
    vfs.cwd = ["/"] + parts
    return "", False


def cmd_echo(vfs, args):
    """Вывод переданных аргументов в консоль."""
    _ = vfs
    return " ".join(args), False


def cmd_clear(vfs, args):
    """Очистка экрана терминала."""
    _ = vfs
    if args:
        return "clear: команда не принимает аргументы", True
    os.system("cls" if os.name == "nt" else "clear")
    return "", False


def cmd_chmod(vfs, args):
    """Изменение прав доступа узла VFS в памяти."""
    if len(args) != 2:
        return "chmod: ожидается 2 аргумента: <права> <путь>", True
    mode_str, target = args[0], args[1]
    if not _is_valid_octal(mode_str):
        return f"chmod: неверный формат прав '{mode_str}'", True

    node, _ = vfs.resolve_path(target)
    if node is None:
        return f"chmod: невозможно получить доступ к '{target}'", True

    node.mode = int(mode_str, 8)
    return "", False


def _is_valid_octal(value):
    """Проверка корректности восьмеричного кода прав (например, 755)."""
    if len(value) not in (3, 4):
        return False
    return all(ch in "01234567" for ch in value)


COMMAND_MAP = {
    "ls": cmd_ls,
    "cd": cmd_cd,
    "echo": cmd_echo,
    "clear": cmd_clear,
    "chmod": cmd_chmod,
}
