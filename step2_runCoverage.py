"""
2. 执行错误测试用例获取到coverage_testcase.xml

输入 pro , version , failTestcase
输出：每个版本下生成coverage_testcase.xml的文件

example
    input  [Chart,1,org.jfree.chart.renderer.category.junit.AbstractCategoryItemRendererTests.test2947660()]
    output coverge_tescase.xml

"""
import argparse
import os
import subprocess
import step1_getFailTest as s1


def execute_coverage_check(pro, version, failTestcase):
    # 目标目录和文件名称
    target_dir = f"/home/xzc/defects4jpros/{pro}/{pro}_{version}/"
    original_file = "coverage.xml"
    new_file = f"coverage_{failTestcase}.xml"

    try:
        # 切换目录
        os.chdir(target_dir)
    except Exception as e:
        print(f"切换目录失败: {e}")
        exit(1)

    # 执行 defects4j coverage 命令
    command = [
        "defects4j", "coverage",
        "-w", target_dir,
        "-t", failTestcase
    ]
    try:
        subprocess.run(
            command,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
    except subprocess.CalledProcessError as e:
        print(f"命令执行失败（返回码 {e.returncode}）: {e.stderr}")
    except Exception as e:
        print(f"执行命令时发生未知错误: {e}")

    # 检查并重命名文件
    if os.path.isfile(original_file):
        try:
            os.rename(original_file, new_file)
            print(f"文件已重命名为 {new_file}")
        except Exception as e:
            print(f"重命名文件时出错: {e}")
    else:
        print(f"{original_file} 文件未生成，无需重命名")


# execute_coverage_check()


"""
'org.apache.commons.lang3.math.NumberUtilsTest.TestLang747()'
'org.apache.commons.lang3.math.NumberUtilsTest::TestLang747'
"""


def keyFormat(key):
    key = key.strip("()")
    # 替换最后一个 '.' 为 '::'
    formatted_key = key.rsplit('.', 1)[0] + "::" + key.rsplit('.', 1)[1]
    return formatted_key


"""
1. 首先先获取到该版本的失败测试用例【没有Lang2版本】
    defects4j coverage -w /mnt/data/xzc/d4jpros/Lang/Lang-1b -t org.apache.commons.lang3.math.NumberUtilsTest::TestLang747
2. 
"""


def runCoverage(pro, version):
    failTests = s1.load_fail_info(pro, version)  # 这里是获取失败测试用例及轨迹
    # print(f"failTests+{failTests}")
    # print("bbb" )
    print(failTests.keys())

    for key in failTests.keys():
        # 转换键的格式
        formatted_key = keyFormat(key)
        print(f"Processing key: {key} -> {formatted_key}")

        # 构造并执行命令
        command = f"defects4j coverage -w /mnt/data/xzc/d4jpros/{pro}/{pro}-{version}b -t {formatted_key}"
        print(f"Executing command: {command}")

        # 执行命令
        try:
            result = subprocess.run(command, shell=True, check=True, text=True, capture_output=True)
            print("Command output:", result.stdout)
        except subprocess.CalledProcessError as e:
            print("Error executing command:", e)
            continue

        # 检查 coverage.xml 文件是否存在，并重命名
        coverage_file = os.path.join(f"/mnt/data/xzc/d4jpros/{pro}/{pro}-{version}b/coverage.xml")
        if os.path.exists(coverage_file):
            new_coverage_file = os.path.join(f"/mnt/data/xzc/d4jpros/{pro}/{pro}-{version}b/coverage_{formatted_key}.xml")
            os.rename(coverage_file, new_coverage_file)
            print(f"Renamed coverage.xml to {new_coverage_file}")
        else:
            print(f"No coverage.xml file found for {formatted_key}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="传入项目名称和版本号")
    # 添加参数
    parser.add_argument("-p", "--pro", type=str, help="项目", required=True)
    parser.add_argument("-v", "--version", type=int, help="版本号", required=True)
    # 解析命令行参数
    args = parser.parse_args()

    print(args.pro)
    print(args.version)

    runCoverage(args.pro, args.version)
