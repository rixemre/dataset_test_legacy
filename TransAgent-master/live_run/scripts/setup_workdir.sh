#!/bin/bash
# Builds ~/transagent/ so the repo's hardcoded relative paths resolve:
#   ./CodeTranslation/CodeTranslation/  -> copy of Code-CodeTranslation (without the saved results in manually/)
#   ./CodeTranslation/JavaEnv/          -> JDK, gson, tree-sitter parsers, nlohmann headers
set -e
SRC="/mnt/c/Users/urald/OneDrive/Desktop/masaüstü/7. dönem ders notları/Software Engineering/TransAgent-master/Code-CodeTranslation"
W=~/transagent
cd "$W"
rm -rf CodeTranslation
mkdir -p CodeTranslation/CodeTranslation
( cd "$SRC" && tar --exclude='./manually' --exclude='__pycache__' -cf - . ) | tar -xf - -C CodeTranslation/CodeTranslation
mkdir -p CodeTranslation/CodeTranslation/manually

# JavaEnv
mkdir -p CodeTranslation/JavaEnv/cpp_nlohmann/json
ln -sfn /usr/lib/jvm/java-17-openjdk-amd64 CodeTranslation/JavaEnv/jdk-17.0.11
ln -sfn /usr/include CodeTranslation/JavaEnv/cpp_nlohmann/json/include
for f in JavaEnv/*; do ln -sfn "$W/$f" "CodeTranslation/JavaEnv/$(basename "$f")"; done
mkdir -p .conda/envs/zqc_py38/bin && ln -sfn "$W/venv/bin/black" .conda/envs/zqc_py38/bin/black

# Patch (copy only): Java runner chdirs into the class dir, which breaks the relative JDK/gson
# paths; java -cp already includes the class dir, so the chdir is unnecessary.
C=CodeTranslation/CodeTranslation/Compile_and_Run_testInputs.py
sed -i 's|^\(\s*\)os.chdir(os.path.dirname(file_path))|\1pass  # [WSL patch] chdir removed|' "$C"
sed -i 's|^current_dir = os.path.dirname(__file__)|current_dir = os.getcwd()  # [WSL patch]|' "$C"
# Patch (copy only): published file has a stray ")" line after find_common_keys -> SyntaxError on import.
sed -i '651{/^)$/d}' "$C"
grep -n "WSL patch" "$C"
CodeTranslation/../venv/bin/python -m py_compile "$C" 2>/dev/null || "$W/venv/bin/python" -m py_compile "$C" && echo "compile OK"
ls -la CodeTranslation/JavaEnv
