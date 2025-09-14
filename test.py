import re
str = "@Test\npublic void  testWeekWithDefaultLocale() {\n    // Setup"


def process_ut_content(ut_content, num):
    # 去除首尾空格
    ut_content = ut_content.strip()

    # 如果以 @Test 开头，移除 @Test
    if ut_content.startswith('@Test'):
        ut_content = ut_content.replace('@Test', '', 1).strip()

    # 找到第一个 () 并在其前面插入 _num
    match = re.search(r'\(\)', ut_content)
    if match:
        start, end = match.span()
        ut_content = ut_content[:start] + f"_{num}" + ut_content[start:]

    return ut_content



# 提取 ut 内容
num = 1  # 假设这是循环中的第一个数字
processed_ut_content = process_ut_content(str, num)
print(processed_ut_content)