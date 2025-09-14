"""
 取出交集部分
 /mnt/data/xzc/d4jpros/coverage/Lang/Lang-1b
 读取/mnt/data/xzc/d4jpros/coverage/Lang/Lang-1b目录下的coverage_开头的文件
 coverage_org.apache.commons.lang3.math.NumberUtilsTest::TestLang747.xml
 取出testClassName和methodName , 做交集
"""
import argparse
import os
import xml.etree.ElementTree as ET
import re
from time import sleep

import jsonlines

import step1_getFailTest as s1
import step3_parseCoverageXML as pcx
import step6_callLLM as llm


# 处理生成提示词后的格式
def post_process(string):
    string.replace('``` java', '```java')
    string.replace('```Java', '```java')
    string.replace('``` Java', '```java')
    methods = string.split('```java')
    ut = []
    import_statements = ''
    for method in methods:
        if '```' in method:
            if 'import' not in method.strip():
                java_code = method.split('```')[0]
                parts = java_code.split("@Test")
                for part in parts[1:]:
                    test_method = "@Test" + part
                    ut.append(test_method.strip())
            else:
                lines = method.split('```')[0].splitlines()
                filtered_lines = [line for line in lines if
                                  line.strip().startswith('import ') and 'jupiter' not in line]
                import_statements = import_statements + ('\n'.join(filtered_lines)) + '\n'
                other_lines = '/n'.join([line for line in lines if (not line.strip().startswith('import '))])
                if len(other_lines.strip()) > 0:
                    ut.append(other_lines)
    return ut, import_statements


# 定义处理类名的函数
def process_className(class_name):
    class_name = re.sub(r'\$\d+', '', class_name)  # 删除 $ 后面的数字
    class_name = class_name.replace('$', '.')  # 将 $ 替换为 .
    return class_name


# 处理类字符串
# org.apache.commons.lang3.time.FastDateFormat_ParserTest-org.apache.commons.lang3.time.FastDateParser.TextStrategy.<init>()
def process_method(method):
    transformed_method = method
    if "<init>" in method:
        # 提取类名
        class_name = method.split("<init>")[0].strip()
        # 获取类名的最后一部分
        last_part = class_name.split(".")[-2]
        # 替换 <init> 为类名的最后一部分
        transformed_method = method.replace("<init>()", last_part + "()")

    return transformed_method


# 处理参数字符串
def process_signature(signature):
    # 提取括号中的内容
    start = signature.find('(')
    end = signature.find(')')
    if start != -1 and end != -1:

        signature = signature[start + 1:end]  # 只保留括号内的内容
        # 如果是对象数组，去掉前缀 'L' 和后缀 ';'
        if signature.startswith('L'):
            signature = signature[1:]  # 去掉第一个字符 L
        if signature.endswith(';'):
            signature = signature[:-1]  # 去掉最后一个字符 ;
        signature = signature.replace('/', '.')  # 将 / 替换为 .

        # 处理数组类型
        if signature.startswith('['):
            # 去掉数组前缀 '['
            signature = signature[1:]

            # 添加数组后缀 "[]"
            signature += "[]"

        # if signature.startswith('L'):
        #     signature = signature[1:]  # 去掉第一个字符 L
        # if signature.endswith(';'):
        #     signature = signature[:-1]  # 去掉最后一个字符 ;
        # 重新组合签名
        # 替换 Ljava 为 java，去掉 L 和 ;
        signature = signature.replace('Ljava', 'java').replace(';', ', ')
        signature = signature.replace("Z", "boolean")
        signature = f"({signature})"
    return signature


def parse_xml_and_extract_info(xml_file_path):
    """
    解析 XML 文件并提取覆盖的方法名称。
    返回格式为字典：{methodName: className}
    """
    # 从文件名中提取 className
    file_name = os.path.basename(xml_file_path)
    class_name = file_name.replace("coverage_", "").replace(".xml", "").rsplit('.', 1)[0]

    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    methods = {}
    for package in root.findall('.//package'):
        package_name = package.get('name')
        for class_ in package.findall('.//class'):
            class2_name = class_.get('name')
            for method in class_.findall('.//method'):
                method_name = method.get('name')
                method_signature = method.get('signature')
                full_method_name = f"{process_className(class2_name)}.{method_name}{process_signature(method_signature)}"

                # 遍历 <line> 节点，查找 hits > 0 的行
                for line in method.findall('.//line'):
                    hits = int(line.get('hits'))
                    if hits > 0:
                        line_number = line.get('number')

                        methods[full_method_name] = class_name  # 以 methodName 为键，className 为值
                    continue

    # for package in root.findall('.//package'):
    #     package_name = package.get('name')
    #     for class_ in root.findall('.//class'):
    #
    #         for elem in root.findall('.//method'):  # 假设方法信息在 <method> 标签中
    #             for line in elem.findall('.//line'):
    #                 hits = int(line.get('hits'))
    #                 if hits > 0:
    #                     class2_name = class_.get('name')
    #                     class2_name = process_className(class2_name)
    #                     method_name = elem.get('name')
    #                     method_signature = elem.get('signature')
    #                     full_method_name = f"{class2_name}.{method_name}{process_signature(method_signature)}"
    #                     full_method_name = process_method(full_method_name)
    #                     if method_name:
    #                         methods[full_method_name] = class_name  # 以 methodName 为键，className 为值
    #                     continue

    return methods


def find_method_intersection(directory):
    """
    遍历指定目录下的所有以 'coverage_' 开头的 XML 文件，
    提取覆盖的方法名称，并计算这些方法的交集。
    """
    # 获取目录下所有符合条件的 XML 文件
    xml_files = [f for f in os.listdir(directory) if f.startswith('coverage_') and f.endswith('.xml')]

    if not xml_files:
        print("No XML files found in the directory.")
        return {}

    # 初始化交集为第一个文件的方法集合
    intersection = parse_xml_and_extract_info(os.path.join(directory, xml_files[0]))

    # 遍历后续文件，更新交集
    for xml_file in xml_files[1:]:
        file_path = os.path.join(directory, xml_file)
        current_methods = parse_xml_and_extract_info(file_path)

        # 更新交集：保留共同的方法名，但只保留一个 className
        intersection = {method: intersection[method] for method in intersection if method in current_methods}

    # 将结果转换为所需的格式：{className-methodName}
    result = {f"{class_name}-{method}" for method, class_name in intersection.items()}
    return result


def run(pro, version, round):
    # # 示例用法
    # # directory = "/mnt/data/xzc/d4jpros/coverage/Lang/Lang-1b"
    directory = f"/mnt/data/xzc/d4jpros/coverage/{pro}/{pro}-{version}b"
    intersection = find_method_intersection(directory)
    # print(intersection)
    # print("Intersection of methods across all coverage files:")

    class_names = set()
    method_names = set()
    # 处理每个字符串
    for item in intersection:
        # 按照 '-' 分割，获取 classname 和 methodName
        class_name, method_name = item.split('-')
        # 添加到集合中
        class_names.add(class_name)
        method_names.add(method_name)

    # 输出结果
    print("Class Names:", class_names)
    print("Method Names:", method_names)

    failTests = s1.load_fail_info(pro, version)
    processed_methods = set()
    print(failTests.keys())
    for failclass in failTests.keys():
        test_snippets = s1.load_fail_snippet2(pro, version, failclass)
        test_snippets = test_snippets if test_snippets is not None else ""
        print(f"hello ={test_snippets}")
        for cover_method in method_names:
            method_snippet = s1.get_methods_snippet(pro, version, cover_method)
            if cover_method in processed_methods:
                print(f"Skipping already processed method: {cover_method}")
                continue
            if 'error_message' in method_snippet:
                continue
            if 'It looks like:' in method_snippet:
                split_text = method_snippet.split("It looks like:", 1)
                if len(split_text) > 1:
                    method_snippet = split_text[1].strip()  # 获取分割后的内容并去除首尾空格
                else:
                    continue
            if not method_snippet:
                continue
            print("------cover_method------")
            print(cover_method)
            print("------test_snippets------")
            print(test_snippets)
            print("-----method_snippet-------")
            print(method_snippet)
            """
                        prompt1  Write diverse unit tests for a Java class by covering a wide range of scenarios, including normal cases, edge cases, failure cases, and boundary cases to ensure high test coverage ...
                        prompt2  新增：Specifically, please follow the following rules when generating test cases: 1. Ensure that all necessary classes are imported at the beginning of the test file to prevent errors ...
                        prompt3  新增：2. Ensure that classes have constructors that match the required parameter types and consider...
                        prompt4  新增：3. Cover as many branches and lines of the method as possible by mimicking the failing test case I've given you, paying particular attention to the fact that you'll need to change the values associated with the assert instead of keeping them the same as in the original test case ...
                        """

            # 利用大模型生成测试用例
            opt_instruction = "Write diverse unit tests for a Java class by covering a wide range of scenarios, including normal cases, edge cases, failure cases, and boundary cases to ensure high test coverage ... Ensure that test case generation cannot use assertNull/assertNotEquals and can use assertEquals, assertTrue, and assertFalse"
            induced_rules = "Specifically, please follow the following rules when generating test cases: 1. Ensure that all necessary classes are imported at the beginning of the test file to prevent errors ... 2. Ensure that classes have constructors that match the required parameter types and consider... 3.Cover as many branches and lines of the method as possible by mimicking the failing test case I've given you, paying particular attention to the fact that you'll need to change the values associated with the assert instead of keeping them the same as in the original test case ... \n"
            induced_rules1 = "Specifically, please follow the following rules when generating test cases: 1. Ensure that all necessary classes are imported at the beginning of the test file to prevent errors ..."
            induced_rules2 = "2. Ensure that classes have constructors that match the required parameter types and consider..."
            induced_rules3 = "3. Cover as many branches and lines of the method as possible by mimicking the failing test case I've given you, paying particular attention to the fact that you'll need to change the values associated with the assert instead of keeping them the same as in the original test case ..."
            # message0 = [
            #     {"role": "system",
            #      "content": "You are a software developer and now you will help to write unit test cases,each unit test cannot have the same name. Please follow the instructions and make each test case in one individual code block (```java ```). Please make sure that each individual test case is complete. Please reply with 10 test cases."},
            #     {"role": "user",
            #      "content": "prompt:" + opt_instruction + induced_rules + "failed test case : " + test_snippets + "\nmethod" + method_snippet},
            # ]
            # message1 = [
            #     {"role": "system",
            #      "content": "You are a software developer and now you will help to write unit test cases,each unit test cannot have the same name. Please follow the instructions and make each test case in one individual code block (```java ```). Please make sure that each individual test case is complete. Please reply with 10 test cases."},
            #     {"role": "user",
            #      "content": "prompt:" + opt_instruction + "failed test case : " + test_snippets + "\nmethod" + method_snippet},
            # ]
            prompt0 = opt_instruction+induced_rules1+induced_rules2+induced_rules3
            message2 = [
                {"role": "system",
                 "content": "You are a software developer and now you will help to write unit test cases,each unit test cannot have the same name. Please follow the instructions and make each test case in one individual code block (```java ```). Please make sure that each individual test case is complete. Please reply with 10 test cases."},
                {"role": "user",
                 "content": "prompt:" + prompt0  + "failed test case : " + test_snippets + "\nmethod" + method_snippet},
            ]

            # response = llm.get_LLM_response(model="gpt-3.5-turbo", messages=message2, temperature=0)
            # response = llm.get_LLM_response(model="qwen2.5-32b-instruct", messages=message2, temperature=0)
            response = llm.get_LLM_response(model="deepseek-chat", messages=message2, temperature=0)

            ut, import_statements = post_process(response.choices[0].message.content.strip())
            answer = {'project': pro, 'id': version, 'prompt': prompt0,
                      'method': cover_method, 'ut': ut, 'import': import_statements,
                      'prediction': response.choices[0].message.content.strip(), 'class': failclass}

            processed_methods.add(cover_method)
            # 定义文件路径
            file_path = f'../tmp/{pro}/{round}/{pro}_{version}/ut.jsonl'
            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with jsonlines.open(file_path, 'a') as f:
                f.write_all([answer])
            sleep(0.5)
            print(f"{pro}{version}--{cover_method} -- done")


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
    print(args.round)

    file_path = f'../tmp/{args.pro}/{args.round}/{args.pro}_{args.version}/ut.jsonl'
    if os.path.exists(file_path):
        print(f"File {file_path} already exists. Skipping run.")
    else:
        print(f"File {file_path} does not exist. Running the process.")

        run(args.pro, args.version, args.round)
