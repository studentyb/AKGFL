#!/bin/bash

#usage 
# ./process_project.sh Chart 1b ochiai deepseek
#./process_project.sh Chart 1b jaccard

# 检查是否提供了足够的参数
if [ "$#" -ne 4 ]; then
    echo "Usage: $0 <project_name> <version> <method>"
    echo "Example: $0 Chart 1b ochiai"
    exit 1
fi

# 获取命令行参数
PROJECT_NAME=$1
NUMBER=$2
METHOD=$3
NAME=$4
version="${NUMBER}b"

# 构造项目目录
proj_dir="/mnt/data/xzc/d4jpros/Lang/${PROJECT_NAME}-$version"
echo "Processing project: $proj_dir"

rm -rf "$proj_dir"
"defects4j" checkout -p ${PROJECT_NAME} -v "$version" -w "$proj_dir"