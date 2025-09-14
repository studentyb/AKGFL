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



# 设置环境变量
export GZOLTAR_AGENT_JAR="/home/xzc/new/gzoltar/com.gzoltar.agent.rt/target/com.gzoltar.agent.rt-1.7.4-SNAPSHOT-all.jar"
export GZOLTAR_CLI_JAR="/home/xzc/new/gzoltar/com.gzoltar.cli/target/com.gzoltar.cli-1.7.4-SNAPSHOT-jar-with-dependencies.jar"
export TZ='America/Los_Angeles'
export LC_ALL=en_US.UTF-8
export LANG=en_US.UTF-8
export LANGUAGE=en_US.UTF-8
export D4J_HOME="/home/xzc/defects4j/defects4j-2.0.1"

# 构造项目目录
proj_dir="/mnt/data/xzc/d4jpros/Lang/${PROJECT_NAME}-$version"
echo "Processing project: $proj_dir"


cd "$proj_dir"
"defects4j" compile
test_classpath=$($D4J_HOME/framework/bin/defects4j export -p cp.test)
src_classes_dir=$($D4J_HOME/framework/bin/defects4j export -p dir.bin.classes)
src_classes_dir="$proj_dir/$src_classes_dir"
test_classes_dir=$($D4J_HOME/framework/bin/defects4j export -p dir.bin.tests)
test_classes_dir="$proj_dir/$test_classes_dir"
echo "${PROJECT_NAME}_${version}_buggy's classpath: $test_classpath" >&2
echo "${PROJECT_NAME}_${version}_buggy's bin dir: $src_classes_dir" >&2
echo "${PROJECT_NAME}_${version}_buggy's test bin dir: $test_classes_dir" >&2

# 获取测试方法列表
unit_tests_file="$proj_dir/unit_tests.txt"
relevant_tests="*"

java -cp "$D4J_HOME/framework/projects/lib/junit-4.11.jar:$test_classpath:$test_classes_dir:$GZOLTAR_CLI_JAR" \
    com.gzoltar.cli.Main listTestMethods \
    "$test_classes_dir" \
    --outputFile "$unit_tests_file"
#    --includes "$relevant_tests"

echo ">>>>> Unit Test File!"
head "$unit_tests_file"

# 获取加载的类
loaded_classes_file="$D4J_HOME/framework/projects/${PROJECT_NAME}/loaded_classes/${NUMBER}.src"
normal_classes=$(cat "$loaded_classes_file" | sed 's/$/:/' | sed ':a;N;$!ba;s/\\n//g')
inner_classes=$(cat "$loaded_classes_file" | sed 's/$/$*:/' | sed ':a;N;$!ba;s/\\n//g')
classes_to_debug="$normal_classes$inner_classes"
echo "Likely faulty classes: $classes_to_debug" >&2

# 生成 ser 文件
ser_file="$proj_dir/${NAME}_gzoltar.ser"
java -XX:MaxPermSize=4096M -javaagent:$GZOLTAR_AGENT_JAR=destfile=$ser_file,buildlocation=$src_classes_dir,inclnolocationclasses=false,output="FILE" \
    -cp "$src_classes_dir:$D4J_HOME/framework/projects/lib/junit-4.11.jar:$test_classpath:$GZOLTAR_CLI_JAR" \
    com.gzoltar.cli.Main runTestMethods \
    --testMethods "$unit_tests_file" \
    --collectCoverage



java -cp "$src_classes_dir:$D4J_HOME/framework/projects/lib/junit-4.11.jar:$test_classpath:$GZOLTAR_CLI_JAR" \
    com.gzoltar.cli.Main faultLocalizationReport \
    --buildLocation "$src_classes_dir" \
    --granularity "line" \
    --inclPublicMethods \
    --inclStaticConstructors \
    --inclDeprecatedMethods \
    --dataFile "$ser_file" \
    --outputDirectory "$proj_dir" \
    --family "sfl" \
    --formula "$METHOD" \
    --metric "entropy" \
    --formatter "txt"

java -cp "$src_classes_dir:$D4J_HOME/framework/projects/lib/junit-4.11.jar:$test_classpath:$GZOLTAR_CLI_JAR" \
    com.gzoltar.cli.Main faultLocalizationReport \
    --buildLocation "$src_classes_dir" \
    --granularity "line" \
    --inclPublicMethods \
    --inclStaticConstructors \
    --inclDeprecatedMethods \
    --dataFile "$ser_file" \
    --outputDirectory "$proj_dir" \
    --family "sfl" \
    --formula  "jaccard"\
    --metric "entropy" \
    --formatter "txt"

java -cp "$src_classes_dir:$D4J_HOME/framework/projects/lib/junit-4.11.jar:$test_classpath:$GZOLTAR_CLI_JAR" \
    com.gzoltar.cli.Main faultLocalizationReport \
    --buildLocation "$src_classes_dir" \
    --granularity "line" \
    --inclPublicMethods \
    --inclStaticConstructors \
    --inclDeprecatedMethods \
    --dataFile "$ser_file" \
    --outputDirectory "$proj_dir" \
    --family "sfl" \
    --formula  "dstar"\
    --metric "entropy" \
    --formatter "txt"

## 生成故障定位报告
#output_dir="$proj_dir/sfl"
#if [ -d "$output_dir" ]; then
#    # 如果 sfl 文件夹已存在，重命名为 sfl-ori-<method>
#    new_output_dir="${output_dir}-${NAME}-${METHOD}"
#    mv "$output_dir" "$new_output_dir"
#    echo "Existing directory $output_dir renamed to $new_output_dir"
#    output_dir="$new_output_dir"
#fi

echo "Processing completed for ${PROJECT_NAME}-$version using method $METHOD. Output directory: $output_dir"