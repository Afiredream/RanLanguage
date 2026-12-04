"""内置核心 —— 终端、文本、路径与环境变量等语言内置函数"""
# 终端

def _含对象(值) -> bool:
    """值里是否含有对象（字典），用于决定要不要格式化输出。"""
    if isinstance(值, dict):
        return True
    if isinstance(值, (list, tuple)):
        return any(_含对象(项) for 项 in 值)
    return False


def _显示值(值) -> str:
    """对象按缩进两格的 JSON 形式显示，其余保持原样。"""
    if _含对象(值):
        import json
        try:
            return json.dumps(值, ensure_ascii=False, indent=2, default=str)
        except (TypeError, ValueError):
            return str(值)
    return str(值)


def 终端输出(*参数) -> None:
    print(' '.join(_显示值(项) for 项 in 参数))

def 终端输入(文本: str) -> str:
    return input()

# 文本

def 文本长度(文本: str) -> int:
    return len(文本)

def 文本索引(文本: str, 索引: int) -> str:
    # 本语言从 1 开始数，第 1 个字符即文本首位
    return 文本[索引 - 1]

def 文本拼接(*参数) -> str:
    return ''.join(map(str, 参数))

# 文本处理底层
#
# 语言里暂时不能写「文本.方法()」，所以把需要用到的字符串操作
# 在这里实现成可调用的函数，供模块代码使用。

def 编码长度(文本) -> int:
    """文本按 UTF-8 编码后的字节数。"""
    return len(str(文本).encode('utf-8'))

def 字符数量(文本) -> int:
    """文本的字符个数；传入列表时返回元素个数。"""
    if isinstance(文本, (list, tuple, dict, set)):
        return len(文本)
    return len(str(文本))

def 取子文本(文本, 起始, 长度) -> str:
    """从 1 开始数，从 起始 处取 长度 个字符。"""
    文本 = str(文本)
    起始 = int(起始) - 1
    if 起始 < 0:
        起始 = 0
    return 文本[起始:起始 + int(长度)]

def 查找子文本(文本, 子文本):
    """返回子文本第一次出现的序号（从 1 开始），找不到返回 0。"""
    位置 = str(文本).find(str(子文本))
    return 位置 + 1

def 是否包含(文本, 子文本) -> bool:
    return str(子文本) in str(文本)

def 按分隔符分割(文本, 分隔符):
    结果 = str(文本).split(str(分隔符))
    return 结果

def 按分隔符连接(列表, 分隔符) -> str:
    return str(分隔符).join(str(项) for 项 in 列表)

def 修剪空白(文本) -> str:
    return str(文本).strip()

def 去除左端空白(文本) -> str:
    return str(文本).lstrip()

def 去除右端空白(文本) -> str:
    return str(文本).rstrip()

def 转大写(文本) -> str:
    return str(文本).upper()

def 转小写(文本) -> str:
    return str(文本).lower()

def 首字母大写(文本) -> str:
    文本 = str(文本)
    return 文本[:1].upper() + 文本[1:]

def 替换文本(文本, 旧文本, 新文本) -> str:
    return str(文本).replace(str(旧文本), str(新文本))

def 开头是否(文本, 前缀) -> bool:
    return str(文本).startswith(str(前缀))

def 结尾是否(文本, 后缀) -> bool:
    return str(文本).endswith(str(后缀))

def 反转文本(文本) -> str:
    return str(文本)[::-1]

def 是否为数字(文本) -> bool:
    return str(文本).isdigit()

def 正则查找(文本, 格式):
    """找出所有匹配的片段，返回列表。"""
    import re
    return re.findall(str(格式), str(文本))

def 规范文本(文本) -> str:
    """规范化文本：
    统一换行、把连续空白压成一个、去掉两端空白，
    并把常见的全角标点换成半角。
    """
    文本 = str(文本).replace('\r\n', '\n').replace('\r', '\n')
    文本 = ' '.join(文本.split())
    标点对照 = {
        '，': ',', '。': '.', '：': ':', '；': ';',
        '！': '!', '？': '?', '（': '(', '）': ')',
        '【': '[', '】': ']', '“': '"', '”': '"',
        '‘': "'", '’': "'", '、': ',',
    }
    for 全角, 半角 in 标点对照.items():
        文本 = 文本.replace(全角, 半角)
    return 文本

def 正则替换(文本, 格式, 新文本) -> str:
    import re
    return re.sub(str(格式), str(新文本), str(文本))


# 路径处理底层
#
# 路径一律用正斜杠 / 表示，与语言里写的一致。

def 路径拼接(*片段) -> str:
    """把若干段路径拼起来，自动补上合适的斜杠。"""
    import posixpath
    片段 = [str(项) for 项 in 片段 if str(项) != '']
    if not 片段:
        return ''
    return posixpath.join(*片段)

def 路径目录(路径) -> str:
    """取出目录部分，如 a/b/c.txt → a/b。"""
    import posixpath
    return posixpath.dirname(str(路径))

def 路径名称(路径) -> str:
    """取出最后一段，如 a/b/c.txt → c.txt。"""
    import posixpath
    return posixpath.basename(str(路径).rstrip('/'))

def 路径文件名(路径) -> str:
    """取出不含扩展名的文件名，如 a/b/c.txt → c。"""
    import posixpath
    return posixpath.splitext(posixpath.basename(str(路径).rstrip('/')))[0]

def 路径拓展(路径) -> str:
    """取出扩展名（不带点），如 a/b/c.txt → txt；没有则返回空文本。"""
    import posixpath
    扩展名 = posixpath.splitext(posixpath.basename(str(路径).rstrip('/')))[1]
    return 扩展名[1:] if 扩展名.startswith('.') else 扩展名

def 路径规范(路径) -> str:
    """规范化路径：去掉多余的斜杠、处理 . 与 ..。"""
    import posixpath
    结果 = posixpath.normpath(str(路径))
    return 结果

def 是否为绝对路径(路径) -> bool:
    import posixpath
    return posixpath.isabs(str(路径))

def 路径段(路径):
    """把路径按斜杠拆成各段。"""
    路径 = str(路径).strip('/')
    return [] if not 路径 else 路径.split('/')

def 路径段前(路径, 数量):
    """取路径的前若干段，如 数量=2 时 a/b/c.txt → [a, b]。"""
    段 = 路径段(路径)
    return 段[:int(数量)]

def 追加列表(列表, 项):
    """返回追加了一项的新列表。"""
    结果 = list(列表)
    结果.append(项)
    return 结果

def 前几项(列表, 数量):
    return list(列表)[:int(数量)]

def 路径层级(路径) -> int:
    """路径的深度，如 a/b/c.txt → 3。"""
    return len(路径段(路径))

def 路径存在(路径) -> bool:
    import os
    return os.path.exists(str(路径))

def 是否为文件(路径) -> bool:
    import os
    return os.path.isfile(str(路径))

def 是否为目录(路径) -> bool:
    import os
    return os.path.isdir(str(路径))

def 绝对路径(路径) -> str:
    import os
    return os.path.abspath(str(路径))

def 删除路径(路径) -> bool:
    """删除一个文件。"""
    import os
    try:
        os.remove(str(路径))
        return True
    except OSError as 错误:
        print(f"删除文件失败：{错误}")
        return False


def 路径大小(路径) -> int:
    """文件大小（字节）；不是文件时返回 0。"""
    import os
    try:
        return os.path.getsize(str(路径))
    except OSError:
        return 0


# 函数

import builtins

# 允许语言代码直接调用的 Python 内置对象。
# 只开放常用的纯计算函数，像 open、eval、exec、exit 这类不在此列。
开放的Python内置 = frozenset({
    'abs', 'round', 'min', 'max', 'sum', 'pow', 'divmod',
    'len', 'repr', 'ord', 'chr', 'format', 'bin', 'oct', 'hex',
    'list', 'sorted', 'reversed', 'enumerate', 'zip', 'range',
    'any', 'all', 'map', 'filter',
    # 文件读写
    'open',
    'print',
})

# 这些是 Python 标准库模块，供模块代码直接使用，如 json.dumps(...)
开放的标准库 = frozenset({'json', 'os', 're', 'html', 'posixpath',
                            'configparser', 'math'})

# 这些名字对应 Python 的类型，用于类型转换，如 int("12")、float("1.5")
开放的Python类型 = frozenset({
    'int', 'float', 'bool', 'str', 'list', 'tuple', 'dict', 'set',
})


_内置函数表 = {}


def 取得内置对象(函数名称: str):
    """按名字取出可调用的对象：先找内置函数表，再找 Python 内置。"""
    # 内置函数表由「内置函数.py」汇总各子模块后登记在这里
    函数对象 = _内置函数表.get(函数名称)
    if callable(函数对象):
        return 函数对象

    if 函数名称 in 开放的Python内置 or 函数名称 in 开放的Python类型:
        候选 = getattr(builtins, 函数名称, None)
        if callable(候选):
            return 候选

    if 函数名称 in 开放的标准库:
        import importlib
        try:
            return importlib.import_module(函数名称)
        except ImportError:
            return None
    return None


def 登记内置函数(函数表) -> None:
    """登记语言可直接调用的内置函数：名字 → 函数对象。"""
    _内置函数表.update(函数表)


def 取得标准库(名称):
    """按名字取出允许使用的标准库模块。"""
    if 名称 not in 开放的标准库:
        return None
    import importlib
    try:
        return importlib.import_module(名称)
    except ImportError:
        return None


def 索引内置函数(函数名称: str) -> bool:
    return 取得内置对象(函数名称) is not None


def 执行内置函数(函数名称: str, 参数列表: list, 关键字参数=None):
    """带关键字参数调用内置函数。"""
    函数对象 = 取得内置对象(函数名称)
    if 函数对象 is None:
        print(f"没有名为「{函数名称}」的内置函数")
        return None
    try:
        return 函数对象(*参数列表, **(关键字参数 or {}))
    except Exception as 错误:
        print(f"调用「{函数名称}」失败：{错误}")
        return None


def 运行内置函数(函数名称: str, 参数列表: list):
    函数对象 = 取得内置对象(函数名称)
    if 函数对象 is None:
        print(f"没有名为「{函数名称}」的内置函数")
        return None
    return 函数对象(*参数列表)


__all__ = ["索引内置函数", "运行内置函数", "取得内置对象",
           "开放的Python内置", "开放的Python类型"]


# 全局常量
#
# 这些名字在语言里可以直接使用，且不允许被重新定义。

def 取得操作系统名称() -> str:
    """当前操作系统的名称：Linux / Windows / Darwin。"""
    import platform
    return platform.system()


def 取程序参数() -> list:
    """获取脚本运行时的全部参数（不含解释器选项与脚本路径）。"""
    from 代码解释 import 程序参数列表
    return list(程序参数列表)


def 取环境变量() -> dict:
    """获取当前进程的环境变量对象。"""
    import os
    return dict(os.environ)
