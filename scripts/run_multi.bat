@echo off
chcp 65001 > nul
echo Запуск с VFS из нескольких файлов...
python src/main.py --vfs vfs_samples/multi --script scripts/demo_all.txt
