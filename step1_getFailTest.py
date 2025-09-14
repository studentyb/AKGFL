"""
1. 获取失败测试用例
    input: pro version
    output :fail_test

example
    input:Chart 1
    output : ['org.jfree.chart.renderer.category.junit.AbstractCategoryItemRendererTests.test2947660()']
"""
import json
import os
import sys

# 获取当前脚本的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
# 获取上级目录的路径（LLM_FL目录）
parent_dir = os.path.dirname(current_dir)

# 将上级目录添加到sys.path
sys.path.append(parent_dir)

import d4jutils as d4jutils


# 传入项目名：Chart_1
# 获取错误测试用例className、errorMessage、stack_trace
def load_fail_info(pro, version):
    fail_info = dict()
    with open(os.path.join(f"../data/{pro}_{version}/failing_tests"), encoding='utf-8') as f:
        for l in f:
            if l.startswith("--- "):
                tc_name = l.split()[-1]
                tc_signature = tc_name.replace("::", ".") + "()"
                fail_info[tc_signature] = {"error_message": "", "stack_trace": ""}
            else:
                fail_info[tc_signature][
                    "stack_trace" if l.startswith("\tat") else "error_message"] += l
    return fail_info


def load_fail_snippet(pro, version, signatures):
    d4j = d4jutils.D4JRepositoryInterface(f"{pro}_{version}")
    # 将 dict_keys 转换为列表
    signatures = list(signatures)

    # 获取每个签名的测试片段，并过滤掉 None 值
    snippets = [d4j.get_test_snippet(signature) for signature in signatures if
                d4j.get_test_snippet(signature) is not None]

    # 使用 "\n\n" 连接所有片段
    fail_snippet = "\n\n".join(snippets)
    return fail_snippet


# 找到指定的代码片段signatures
def load_fail_snippet2(pro, version, signatures):
    # 如果 json_data 是字符串，先将其解析为 Python 对象
    with open(f"../data/{pro}_{version}/test_snippet.json", "r") as file:
        json_data = json.load(file)

    if isinstance(json_data, str):
        json_data = json.loads(json_data)

    # 遍历 JSON 数据
    for item in json_data:
        if item.get("signature") == signatures:
            return item.get("snippet")

    # 如果未找到，返回 None
    return None


# 基于名称获取到详细的代码片段
def extract_covered_methods_snippet(pro, methods):
    d4j = d4jutils.D4JRepositoryInterface(pro)
    function_to_call = d4j.fname2func['get_code_snippet']  # 此处是看调用哪个函数，根据resp判断

    # 遍历方法列表，获取每个方法的代码片段
    combined_snippets = []
    for method in methods:
        # print(method)
        if "init" in method:
            continue
        else:
            function_args = {
                'signature': method
            }
            # function_args = json.loads()
            function_response = function_to_call(**function_args)
            if function_response:
                combined_snippets.append(function_response)


# 基于名称获取到详细的代码片段
def get_methods_snippet(pro, version, method):
    d4j = d4jutils.D4JRepositoryInterface(f"{pro}_{version}")
    function_to_call = d4j.fname2func['get_code_snippet']  # 此处是看调用哪个函数，根据resp判断

    # 遍历方法列表，获取每个方法的代码片段

    method_snippets = ""
    if "init" not in method:
        function_args = {
            'signature': method
        }
        function_response = function_to_call(**function_args)
        if function_response:
            method_snippets = function_response

    return method_snippets

# fail_tests_list = load_fail_info("Chart", "1")
# fail_test = list(fail_tests_list.keys())
# print(fail_test)

# str = load_fail_snippet2("Chart", "1",
#                    'org.jfree.chart.renderer.category.junit.AbstractCategoryItemRendererTests.test2947660()')
# print(str)
