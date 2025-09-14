"""
  以Chart1为例
  1. 输入Chart 1后应该先执行获取getFailTest --> 获取到错误信息
  2. 根据该错误信息获取到coverage
"""
import argparse
import os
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


# 找到代码片段 --> 即为focalMethod
# 这里是生成测试用例
def run(pro, version, round):
    failTests = s1.load_fail_info(pro, version)  # 这里是获取失败测试用例及轨迹
    # print(f"failTests+{failTests}")
    # print("bbb" )
    print(failTests.keys())

    processed_methods = set()
    for failclass in failTests.keys():
        test_snippets = s1.load_fail_snippet2(pro, version, failclass)
        print(f"hello ={test_snippets}")

        print("----------------------------")
        """
        {'org.jfree.chart.renderer.category.junit.AbstractCategoryItemRendererTests.test2947660()': {'error_message': 'junit.framework.AssertionFailedError: expected:<1> but was:<0>\n', 'stack_trace': '\tat junit.framework.Assert.fail(Assert.java:57)\n\tat junit.framework.Assert.failNotEquals(Assert.java:329)\n\tat junit.framework.Assert.assertEquals(Assert.java:78)\n\tat junit.framework.Assert.assertEquals(Assert.java:234)\n\tat junit.framework.Assert.assertEquals(Assert.java:241)\n\tat junit.framework.TestCase.assertEquals(TestCase.java:409)\n\tat org.jfree.chart.renderer.category.junit.AbstractCategoryItemRendererTests.test2947660(AbstractCategoryItemRendererTests.java:409)\n\tat sun.reflect.NativeMethodAccessorImpl.invoke0(Native Method)\n\tat sun.reflect.NativeMethodAccessorImpl.invoke(NativeMethodAccessorImpl.java:62)\n\tat sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)\n\tat java.lang.reflect.Method.invoke(Method.java:498)\n\tat junit.framework.TestCase.runTest(TestCase.java:176)\n\tat junit.framework.TestCase.runBare(TestCase.java:141)\n\tat junit.framework.TestResult$1.protect(TestResult.java:122)\n\tat junit.framework.TestResult.runProtected(TestResult.java:142)\n\tat junit.framework.TestResult.run(TestResult.java:125)\n\tat junit.framework.TestCase.run(TestCase.java:129)\n\tat junit.framework.TestSuite.runTest(TestSuite.java:255)\n\tat junit.framework.TestSuite.run(TestSuite.java:250)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTestRunner.run(JUnitTestRunner.java:520)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTask.executeInVM(JUnitTask.java:1484)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTask.execute(JUnitTask.java:872)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTask.executeOrQueue(JUnitTask.java:1972)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTask.execute1(JUnitTask.java:824)\n\tat org.apache.tools.ant.taskdefs.optional.junit.JUnitTask.execute(JUnitTask.java:2277)\n\tat org.apache.tools.ant.UnknownElement.execute(UnknownElement.java:291)\n\tat sun.reflect.GeneratedMethodAccessor4.invoke(Unknown Source)\n\tat sun.reflect.DelegatingMethodAccessorImpl.invoke(DelegatingMethodAccessorImpl.java:43)\n\tat java.lang.reflect.Method.invoke(Method.java:498)\n\tat org.apache.tools.ant.dispatch.DispatchUtils.execute(DispatchUtils.java:106)\n\tat org.apache.tools.ant.Task.perform(Task.java:348)\n\tat org.apache.tools.ant.Target.execute(Target.java:392)\n\tat org.apache.tools.ant.Target.performTasks(Target.java:413)\n\tat org.apache.tools.ant.Project.executeSortedTargets(Project.java:1399)\n\tat org.apache.tools.ant.Project.executeTarget(Project.java:1368)\n\tat org.apache.tools.ant.helper.DefaultExecutor.executeTargets(DefaultExecutor.java:41)\n\tat org.apache.tools.ant.Project.executeTargets(Project.java:1251)\n\tat org.apache.tools.ant.Main.runBuild(Main.java:811)\n\tat org.apache.tools.ant.Main.startAnt(Main.java:217)\n\tat org.apache.tools.ant.launch.Launcher.run(Launcher.java:280)\n\tat org.apache.tools.ant.launch.Launcher.main(Launcher.java:109)\n'}}
        """
        # 通过脚本执行
        coverageInfo = pcx.parse_xml_and_extract_info(f"../data/{pro}_{version}/coverage.xml")
        # coverageInfo = pcx.parse_xml_and_extract_info(f"/home/xzc/new/{pro}/{pro}-{version}b/coverage.xml")
        coverageInfo_format = pcx.transform_init_method(coverageInfo)
        # print(coverageInfo_format)
        """
        ['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #249', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #250', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #251', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #252', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #253', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #255', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #256', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #257', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1791', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1792', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1793', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1795', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1796', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1797', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1798', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #293', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #296', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #297']
        """

        # 提取方法名并去重
        coverage_methods = set()
        for method in coverageInfo_format:
            # 以 '#' 分隔，取第一部分作为方法名
            method_name = method.split('#')[0].strip()
            coverage_methods.add(method_name)

        coverage_methods_list = list(set(coverage_methods))
        # print(f"hhh2{coverage_methods_list}")
        """
        ['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer()', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems()', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot)']
        """

        for cover_method in coverage_methods_list:
            if cover_method in processed_methods:
                print(f"Skipping already processed method: {cover_method}")
                continue
            method_snippet = s1.get_methods_snippet(pro, version, cover_method)
            if 'error_message' in method_snippet:
                continue
            # todo 测试用例生成
            """
            prompt1  Write diverse unit tests for a Java class by covering a wide range of scenarios, including normal cases, edge cases, failure cases, and boundary cases to ensure high test coverage ...
            prompt2  新增：Specifically, please follow the following rules when generating test cases: 1. Ensure that all necessary classes are imported at the beginning of the test file to prevent errors ...
            prompt3  新增：2. Ensure that classes have constructors that match the required parameter types and consider...
            prompt4  新增：3. Cover as many branches and lines of the method as possible by mimicking the failing test case I've given you, paying particular attention to the fact that you'll need to change the values associated with the assert instead of keeping them the same as in the original test case ...
            """

            # 利用大模型生成测试用例
            opt_instruction = "Write diverse unit tests for a Java class by covering a wide range of scenarios, including normal cases, edge cases, failure cases, and boundary cases to ensure high test coverage ..."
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
            message2 = [
                {"role": "system",
                 "content": "You are a software developer and now you will help to write unit test cases,each unit test cannot have the same name. Please follow the instructions and make each test case in one individual code block (```java ```). Please make sure that each individual test case is complete. Please reply with 10 test cases."},
                {"role": "user",
                 "content": "prompt:" + opt_instruction + induced_rules1 + induced_rules2 + induced_rules3 + "failed test case : " + test_snippets + "\nmethod" + method_snippet},
            ]

            response = llm.get_LLM_response(model="gpt-3.5-turbo", messages=message2, temperature=0)
            # response = llm.get_LLM_response(model="qwen2.5-32b-instruct", messages=message, temperature=0)
            # response = llm.get_LLM_response(model="deepseek-r1:32b", messages=message, temperature=0)

            ut, import_statements = post_process(response.choices[0].message.content.strip())
            answer = {'project': pro, 'id': version, 'prompt': opt_instruction + induced_rules,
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
    # parser = argparse.ArgumentParser(description="传入项目名称和版本号")
    # # 添加参数
    # parser.add_argument("-p", "--pro", type=str, help="项目", required=True)
    # parser.add_argument("-v", "--version", type=int, help="版本号", required=True)
    # parser.add_argument("-r", "--round", type=str, help="轮次", required=True)
    # # 解析命令行参数
    # args = parser.parse_args()
    #
    # print(args.pro)
    # print(args.version)
    # print(args.round)
    #
    # file_path = f'../tmp/{args.pro}/{args.round}/{args.pro}_{args.version}/ut.jsonl'
    # print()
    # if os.path.exists(file_path):
    #     print(f"File {file_path} already exists. Skipping run.")
    # else:
    #     print(f"File {file_path} does not exist. Running the process.")
    #
    #     run(args.pro, args.version, args.round)

    run("Chart","1","r10")
