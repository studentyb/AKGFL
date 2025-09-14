"""
step3: 解析coverageXML 获取到覆盖的方法，行号以及comment
input : coerageXML路径
output : 覆盖的方法和行号

example :
    input ../data/Chart_1/coverage.xml
    output ['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #249', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #250', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #251', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #252', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #253', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #255', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #256', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #257', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1791', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1792', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1793', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1795', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1796', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1797', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1798', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #293', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #296', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #297']
['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #249', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #250', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #251', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #252', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #253', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #255', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #256', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.AbstractCategoryItemRenderer() #257', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1791', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1792', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1793', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1795', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1796', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1797', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1798', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #293', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #296', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #297']

"""
import xml.etree.ElementTree as ET


# 处理字符串
def process_signature(signature):
    # 提取括号中的内容
    start = signature.find('(')
    end = signature.find(')')
    if start != -1 and end != -1:
        signature = signature[start + 1:end]  # 只保留括号内的内容
        signature = signature.replace('/', '.')  # 将 / 替换为 .
        if signature.startswith('L'):
            signature = signature[1:]  # 去掉第一个字符 L
        if signature.endswith(';'):
            signature = signature[:-1]  # 去掉最后一个字符 ;
        # 重新组合签名
        signature = f"({signature})"
    return signature


def parse_xml_and_extract_info(xml_file):
    # 加载 XML 文件
    tree = ET.parse(xml_file)
    root = tree.getroot()

    # 遍历 XML 文件中的 <class> 和 <method> 节点
    results = []
    for package in root.findall('.//package'):
        package_name = package.get('name')
        for class_ in package.findall('.//class'):
            class_name = class_.get('name')
            for method in class_.findall('.//method'):
                method_name = method.get('name')
                method_signature = method.get('signature')
                full_method_name = f"{class_name}.{method_name}{process_signature(method_signature)}"

                # 遍历 <line> 节点，查找 hits > 0 的行
                for line in method.findall('.//line'):
                    hits = int(line.get('hits'))
                    if hits > 0:
                        line_number = line.get('number')
                        results.append(f"{full_method_name} #{line_number}")

    return results


# results = parse_xml_and_extract_info("../data/Chart_1/coverage.xml")
# print(results)
# ''' 输出结果demo
# ['org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #249', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #250', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #251', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #252', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #253', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #255', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #256', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.<init>() #257', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1791', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1792', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1793', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1795', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1796', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1797', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.getLegendItems() #1798', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #293', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #296', 'org.jfree.chart.renderer.category.AbstractCategoryItemRenderer.setPlot(org.jfree.chart.plot.CategoryPlot) #297']
# '''


# ifneed 格式处理 : 这一步是将<init>()修改格式，以便能够找到对应的代码
def transform_init_method(method_list):
    transformed_list = []
    for method in method_list:
        if "<init>" in method:
            # 提取类名
            class_name = method.split("<init>")[0].strip()
            # 获取类名的最后一部分
            last_part = class_name.split(".")[-2]
            # 替换 <init> 为类名的最后一部分
            transformed_method = method.replace("<init>()", last_part + "()")
            transformed_list.append(transformed_method)
        else:
            transformed_list.append(method)
    return transformed_list



# format_result = transform_init_method(results)
# print(format_result)

