#!/bin/bash

# 定义项目名称
PROJECT_NAME="Lang"

# 循环执行 1 到 26
for i in {1..20}; do
# 跳过版本号为 11 的情况
    if [ "$i" -eq 11 ]; then
        echo "Skipping Lang version 11..."
        continue
    fi
    echo "-------Processing Lang version $i...-----------"

    # 执行 Python 脚本
    python step0_new.py -p "$PROJECT_NAME" -v "$i" -r r8
    python step8_runUT2.py -p "$PROJECT_NAME" -v "$i" -r r8
    ./clear.sh "$PROJECT_NAME" "${i}" "ochiai"  r8
    python step9_ut2Java2.py -p "$PROJECT_NAME" -v "$i" -r r8
	
    # 执行 Shell 脚本
    ./step10_recover.sh "$PROJECT_NAME" "${i}" "ochiai"  r8

    # 转移重命名
    ./step11_renameAndMove.sh "${i}" r8
    echo "------- Chart version $i done !!!-----------"
done

echo "All versions processed successfully."