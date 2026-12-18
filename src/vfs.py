"""Модуль виртуальной файловой системы (VFS) в памяти."""

import os


class VFSNode:
    """Узел виртуальной файловой системы (файл или директория)."""

    def __init__(self, name, is_dir=False, content="", mode=0o644):
        """Инициализация узла VFS."""
        self.name = name
        self.is_dir = is_dir
        self.content = content
        self.mode = 0o755 if is_dir else mode
        self.children = {} if is_dir else None


class VirtualFileSystem:
    """Виртуальная файловая система, загружаемая с диска в память."""

    def __init__(self):
        """Создание пустой корневой директории VFS."""
        self.root = VFSNode("/", is_dir=True)
        self.cwd = ["/"]

    def load_from_disk(self, host_path):
        """Загрузка структуры директории с диска в память."""
        if not host_path:
            return
        if not os.path.exists(host_path):
            raise FileNotFoundError(f"Путь VFS не найден: {host_path}")
        if not os.path.isdir(host_path):
            raise ValueError(f"Путь VFS не является директорией: {host_path}")
        self.root = VFSNode("/", is_dir=True)
        self.cwd = ["/"]
        self._scan_dir(host_path, self.root)

    def _scan_dir(self, current_host_path, current_node):
        """Рекурсивное чтение директории в узлы VFS."""
        for entry in sorted(os.listdir(current_host_path)):
            full_path = os.path.join(current_host_path, entry)
            if os.path.isdir(full_path):
                child = VFSNode(entry, is_dir=True)
                current_node.children[entry] = child
                self._scan_dir(full_path, child)
            else:
                text = self._read_file_safe(full_path)
                current_node.children[entry] = VFSNode(
                    entry, is_dir=False, content=text
                )

    def _read_file_safe(self, file_path):
        """Чтение текстового файла с обработкой бинарных данных."""
        try:
            with open(file_path, "r", encoding="utf-8") as file_obj:
                return file_obj.read()
        except UnicodeDecodeError:
            return "<binary data>"

    def resolve_path(self, target_path):
        """Поиск узла и нормализованного пути по относительному/абсолютному."""
        parts = self._split_target(target_path)
        node = self.root
        for part in parts:
            if not node.is_dir or part not in node.children:
                return None, None
            node = node.children[part]
        norm_path = "/" + "/".join(parts) if parts else "/"
        return node, norm_path

    def _split_target(self, target_path):
        """Преобразование пути в список сегментов от корня."""
        if not target_path or target_path == ".":
            raw_parts = self.cwd[1:]
        elif target_path.startswith("/"):
            raw_parts = target_path.split("/")
        else:
            raw_parts = self.cwd[1:] + target_path.split("/")

        stack = []
        for part in raw_parts:
            if not part or part == ".":
                continue
            if part == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(part)
        return stack

    def get_pwd(self):
        """Получение строкового представления текущей директории."""
        if len(self.cwd) == 1:
            return "~"
        return "~/" + "/".join(self.cwd[1:])
