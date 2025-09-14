"""
 step5: 基于项目和版本获取你想要的错误信息
    5.1 根据pro version 方法名 查找到comment
    5.2 根据pro version 方法#行号（格式化） 查询到覆盖源代码


"""
import csv
import json
import re


def find_comment(pro, version, signature):
    json_file = f'../data/{pro}_{version}/snippet.json'
    # 读取 JSON 文件
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 查找对应的 comment
    for item in data:
        if item['signature'] == signature:
            comment = re.sub(r'\s+', ' ', item['comment']).strip()
            return comment

    # 如果没有找到对应的 signature
    return "no find comment"


# comment = find_comment("Chart", "1",
#                        "org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer()")
# print(comment)


def find_snippets(pro, version, method_list):
    csv_file = f"../data/{pro}_{version}/snippet_format.csv"
    # 从 CSV 文件中读取数据
    with open(csv_file, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        csv_data = list(reader)

    # 创建一个字典，用于快速查找 signature 和 lineNumber 的匹配项
    snippet_dict = {}
    for row in csv_data:
        key = f"{row['signature']} #{row['lineNumber']}"
        snippet_dict[key] = row['snippet']

    # 生成输出内容
    output_content = []
    current_signature = None
    for method in method_list:
        if method in snippet_dict:
            # 提取方法名
            signature = method.split(" #")[0]
            if signature != current_signature:
                # 如果签名不同，添加分隔符和方法名
                output_content.append(f"-------- {signature} --------")
                current_signature = signature
                output_content.append(f"the coverage snippets are below:\n")

            # 添加 snippet
            output_content.append(snippet_dict[method].strip())
        else:
            output_content.append("Snippet not found")  # 如果未找到，添加提示信息

    # 将所有内容合并为一个字符串
    return "\n".join(output_content)


# methodList = ['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #249',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #250',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #251',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #252',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #253',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #255',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #256',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #257',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1791',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1792',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1793',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1795',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1796',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1797',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1798',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #293',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #296',
#               'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #297']
#
# snippets = find_snippets("Chart", "1", methodList)
# print(snippets)
