#!/bin/bash

# 检查是否传入了版本号参数
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <version> <name>"
    exit 1
fi

# 获取传入的版本号
version=$1
name=$2

# 定义源目录和目标目录
src_dir="/mnt/data/xzc/d4jpros/Lang"
dest_dir="/mnt/data/xzc/Spectrum/Lang"

# 构造源文件夹路径和目标文件夹路径
src_folder="${src_dir}/Lang-${version}b/sfl"
dest_folder="${dest_dir}/Lang-${version}b/${name}"

# 检查源文件夹是否存在
if [ -d "$src_folder" ]; then
    # 创建目标目录（如果不存在）
    mkdir -p "$(dirname "$dest_folder")"
    
    # 重命名并移动文件夹
    mv "$src_folder" "$dest_folder"
    echo "Moved and renamed: $src_folder -> $dest_folder"
else
	echo 
    echo "Source folder does not exist: $src_folder"
fi