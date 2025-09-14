"""
 step4: 预处理，将snippet文件转换成csv ，目的是获取改行具体的代码信息

 input : ../data/Chart_1/snippet.json
 output :output.csv
"""
import json
import csv


def json_to_csv(json_file, csv_file):
    # 读取 JSON 文件
    with open(json_file, 'r') as f:
        data_list = json.load(f)

    # 打开 CSV 文件
    with open(csv_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        # 写入表头
        writer.writerow(['lineNumber', 'signature', 'snippet'])

        # 遍历每个 JSON 对象
        for data in data_list:
            # 获取行号范围
            begin_line = data['begin_line']
            end_line = data['end_line']

            # 获取 snippet 并按换行符分割
            snippet_lines = data['snippet'].split('\n')

            # 当前行号
            current_line = begin_line

            for line in snippet_lines:
                if current_line > end_line:
                    break
                writer.writerow([current_line, data['signature'], line.strip()])
                current_line += 1
    print("parseSnippet2CSV done")


# 示例用法
json_file = '../data/Chart_1/snippet.json'  # 替换为你的 JSON 文件路径
csv_file = '../data/Chart_1/snippet_format.csv'  # 输出的 CSV 文件路径
json_to_csv(json_file, csv_file)
