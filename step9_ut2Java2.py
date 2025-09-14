import argparse
import json
import os
import re


def transChart(pro, version, round):
    # 定义 JSON 文件路径和 Java 文件路径
    jsonl_file_path = f'/mnt/data/xzc/LLM_FL_Lang/tmp/{pro}/{round}/{pro}_{version}/processed_prediction.jsonl'
    # java_file_path = 'AbstractCategoryItemRendererTests.java'
    # 36 39
    if version >= 36:
        root_dir = f'/mnt/data/xzc/d4jpros/{pro}/{pro}-{version}b/src/test'  # 直到org
    else:
        root_dir = f'/mnt/data/xzc/d4jpros/{pro}/{pro}-{version}b/src/test/java'  # 直到org
    num = 0
    # 逐行读取 JSON Lines 文件
    with open(jsonl_file_path, 'r', encoding='utf-8') as json_file:
        for line in json_file:
            # 解析每一行的 JSON 数据
            data = json.loads(line)
            num = num + 1
            # 筛选条件：test_fail 为 true 或 num_pass 为 true
            if data.get('test_fail', False) or data.get('num_pass', False):
                class_name = data.get('class', '')
                print("ClassName")
                print(class_name)
                if not class_name:
                    print("警告：未找到 'class' 信息，跳过当前数据。")
                    continue
                class_path = class_name.split('.')[:-1]  # 去掉最后的方法名
                # new_java_file_path = '/'.join(class_path) + '_new.java'  # 转换为路径格式
                # new_java_file_path = os.path.join(root_dir, new_java_file_path)

                ori_class_path = '/'.join(class_path) + '.java'  # 转换为路径格式
                java_file_path = os.path.join(root_dir, ori_class_path)

                # 检查文件是否存在
                if not os.path.exists(java_file_path):
                    print(f"警告：文件 {java_file_path} 不存在，跳过当前数据。")
                    continue

                # 读取现有的 Java 文件内容
                with open(java_file_path, 'r', encoding='utf-8') as java_file:
                    java_content = java_file.read()
                insert_position = java_content.rfind('}')

                # 提取 ut 内容
                ut_content = data['ut'].strip()
                expected_exception = "(expected = IllegalArgumentException.class)"
                if expected_exception in ut_content:
                    ut_content = ut_content.replace(expected_exception, "").strip()
                if "assertNull" in ut_content:
                    print("Skipping content due to 'assertNull' presence.")
                    continue
                if "assertNotEquals" in ut_content:
                    print("Skipping content due to 'assertNotEquals' presence.")
                    continue
                if ut_content.startswith('@Test'):
                    ut_content = ut_content.replace('@Test', '', 1).strip()

                # 找到第一个 () 并在其前面插入 _num
                match = re.search(r'\(\)', ut_content)
                if match:
                    start, end = match.span()
                    ut_content = ut_content[:start] + f"_{num}" + ut_content[start:]

                # 插入新的测试方法
                java_content = java_content[:insert_position] + '\n\n' + ut_content + '\n\n' + java_content[
                                                                                               insert_position:]
                with open(java_file_path, 'w', encoding='utf-8') as java_file:
                    java_file.write('\n\n' + java_content)
                print(f"新的测试方法已成功追加到 {java_file_path}。")

                # # 保存修改后的 Java 文件
                # # 判断文件是否存在，不存在则创建，存在则追加
                # if not os.path.exists(new_java_file_path):
                #     # 文件不存在，创建并写入内容
                #     with open(new_java_file_path, 'w', encoding='utf-8') as java_file:
                #         java_file.write(java_content)
                #     print(f"新的测试方法已成功插入到 {new_java_file_path}。")
                # else:
                #     # 文件已存在，追加内容
                #     with open(new_java_file_path, 'a', encoding='utf-8') as java_file:
                #         java_file.write('\n\n' + ut_content)
                #     print(f"新的测试方法已成功追加到 {new_java_file_path}。")
            else:
                continue


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="传入项目名称和版本号")
    # 添加参数
    parser.add_argument("-p", "--pro", type=str, help="项目", required=True)
    parser.add_argument("-v", "--version", type=int, help="版本号", required=True)
    parser.add_argument("-r", "--round", type=str, help="轮次", required=True)

    # 解析命令行参数
    args = parser.parse_args()

    print(args.pro)
    print(args.version)
    transChart(args.pro, args.version, args.round)
