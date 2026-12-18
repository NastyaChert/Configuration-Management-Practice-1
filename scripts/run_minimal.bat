@echo off
chcp 65001 > nul
echo Запуск с минимальной VFS...
python src/main.py --vfs vfs_samples/minimal --script scripts/demo_all.txt
