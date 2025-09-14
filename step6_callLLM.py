"""
step5: 调用大语言模型做提示词

"""

import os
import sys
from datetime import time

import httpx
from openai import OpenAI

# 获取当前脚本的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
# 获取上级目录的路径（LLM_FL目录）
parent_dir = os.path.dirname(current_dir)

# 将上级目录添加到sys.path
sys.path.append(parent_dir)
import step1_getFailTest as ft
import step3_parseCoverageXML as pcx
import step5_getCutInfo as ci


# import LLM_FL.step_1_getFailingTest as ft
# import LLM_FL.step_2_getCovergeInfo as ci


def read_file_content(file_path):
    """
    从指定文件路径读取内容。

    :param file_path: 文件路径
    :return: 文件内容（字符串）
    """
    try:
        # 打开文件并读取内容
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()  # 读取整个文件内容为一个字符串
            # 或者使用 file.readlines() 读取为行列表
            # content = file.readlines()
        return content
    except FileNotFoundError:
        print(f"文件未找到: {file_path}")
        return None
    except Exception as e:
        print(f"读取文件时发生错误: {e}")
        return None


def get_LLM_response(**kwargs):

#    client = OpenAI(
#        base_url='https://xiaoai.plus/v1',
#        api_key='sk-LSeDmoSItYdggSB1uogDnoJwobHnZUZ5nGiOFc2qeZc17rgF',
#
#        http_client=httpx.Client(
#            base_url="https://api.xiaoai.plus/v1",
#            follow_redirects=True,
#        ),
#    )
#    client = OpenAI(
#        base_url="http://localhost:11434/v1/",
#        api_key='ollama'
#    )
    # client = OpenAI(
    #     base_url="http://localhost:11434/v1/",
    #     api_key='ollama'
    # )
    # client = OpenAI(api_key="sk-480c9530ed30404d9db5d2a5a5e0a88c", base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
    client = OpenAI(api_key="sk-e393e64f099d4787a9e9034dd26c1532", base_url="https://api.deepseek.com")
    for _ in range(5):
        try:
            # response = openai.ChatCompletion.create(**kwargs)
            response = client.chat.completions.create(**kwargs, timeout=200)
            return response  # If the above succeeds, we return here
        except Exception as e:
            save_err = e
            # if isinstance(e, openai.error.ServiceUnavailableError):
            #     time.sleep(1_bak)
            if "The server had an error processing your request." in str(e):
                time.sleep(1)
            else:
                break
    raise save_err


prompt = []


# 传入基础提示词
def step1(pro, version):
    # 文件路径
    file_path = "../prompts/generate_testcases.txt"

    # 读取文件内容
    content = read_file_content(file_path)

    # 检查内容是否读取成功
    if content is not None:
        print("文件内容读取成功：")
        print(content)
    else:
        print("未能成功读取文件内容。")

    prompt.append({'role': 'system', 'content': f"{content}"})

    # 告知大模型单元测试错误，给到错误信息 -- 这里调用step1中的内容
    fail_test_info = ft.load_fail_info(pro, version)
    # fail_test_info = ft.load_fail_info({pro}_{version})
    fail_test_signatures = list(fail_test_info.keys())

    user_message = f"The test `{fail_test_signatures}` failed.\n"
    test_snippets = ft.load_fail_snippet(pro, version, fail_test_info.keys())

    # 这里是获取测试用例
    user_message += f"The test looks like:\n\n```Java\n{test_snippets}\n```\n\n"
    user_message += "We need you to generate more test cases based on the failing test case to help in better error localization, and I will give you the method fragments covered by the test case. You need to understand the code snippet and generate the corresponding unit test file (in the format given above)"

    # todo 这里可以是是获取切片的不同信息
    # 先解析xml获取到覆盖的行号列号,在映射得到list
    coverageInfo = pcx.parse_xml_and_extract_info(f"../data/{pro}_{version}/coverage.xml")
    coverageInfo_format = pcx.transform_init_method(coverageInfo)
    coverageSnippets = ci.find_snippets(pro, version, coverageInfo_format)
    user_message += f"The method code snippets covered by this test case are as follows:\n\n\n ```java{coverageSnippets}\n```\n\n"

    prompt.append({
        'role': 'user',
        'content': user_message,
    })

    response = get_LLM_response(
        model='gpt-3.5-turbo-0613',
        messages=prompt,
    )

    rsp = response.choices[0].message.content
    print(rsp)
    # todo 定义目标路径
    directory = f'../testcase/testcase_noCut_1'
    file_path = os.path.join(directory, f"{pro}_{version}_testcase_noCut.java")  # 修改为 .java 文件

    print("gen_testcase successful !!! ")
    # 检查文件夹是否存在，如果不存在则创建
    if not os.path.exists(directory):
        os.makedirs(directory)

    # 将数据保存到 .java 文件
    with open(file_path, 'w') as java_file:
        java_file.write(rsp)  # 写入内容

# if __name__ == '__main__':
#     # todo 定义参数范围
#     pros = ["Chart"]
#     for pro in pros:
#         # todo 根据第一个参数的值动态调整第二个参数的范围
#         if pro == "Chart":
#             versions = range(17, 27)  # 1 到 26 16token太长
#         elif pro == "Lang":
#             versions = range(1, 66)  # 1 到 65
#         else:
#             print(f"Invalid first parameter: {pro}")
#             continue  # 跳过无效的第一个参数
#
#         for version in versions:
#             print(f"#######{pro}_{version}##########")
#             step1(f"{pro}_{version}")

# step1("Chart", "1")
