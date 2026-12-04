"""内置文件 —— 文件读写与路径判断等文件操作底层"""
# 文件操作底层
#
# 涉及真删真改，所有出错都返回空文本或「假」，不抛异常打断程序。

def 读取文件(路径) -> str:
    try:
        with open(str(路径), 'r', encoding='utf-8') as 文件:
            return 文件.read()
    except OSError as 错误:
        print(f"读取文件失败：{错误}")
        return ""

def 写入文件(路径, 内容) -> bool:
    try:
        with open(str(路径), 'w', encoding='utf-8') as 文件:
            文件.write(str(内容))
        return True
    except OSError as 错误:
        print(f"写入文件失败：{错误}")
        return False

def 追加文件(路径, 内容) -> bool:
    try:
        with open(str(路径), 'a', encoding='utf-8') as 文件:
            文件.write(str(内容))
        return True
    except OSError as 错误:
        print(f"追加文件失败：{错误}")
        return False

def 复制文件(来源, 目标) -> bool:
    import shutil
    try:
        shutil.copy2(str(来源), str(目标))
        return True
    except OSError as 错误:
        print(f"复制文件失败：{错误}")
        return False

def 移动文件(来源, 目标) -> bool:
    import shutil
    try:
        shutil.move(str(来源), str(目标))
        return True
    except OSError as 错误:
        print(f"移动文件失败：{错误}")
        return False

def 删除文件(路径) -> bool:
    import os
    try:
        os.remove(str(路径))
        return True
    except OSError as 错误:
        print(f"删除文件失败：{错误}")
        return False
