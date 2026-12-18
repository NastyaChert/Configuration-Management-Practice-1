@echo off
chcp 65001 > nul
echo Проверка ошибки несуществующей VFS:
python src/main.py --vfs vfs_samples/not_exists
echo.
echo Запуск с глубокой VFS (3 уровня вложенности):
python src/main.py --vfs vfs_samples/deep --script scripts/demo_all.txt
