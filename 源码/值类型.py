"""值类型 —— 语言运行期的值对象与实参类型检查"""
# 类型名 → 判断函数。用于检查实参与形参的类型标注是否相符。
类型判断 = {
    "文本": lambda 值: isinstance(值, str),
    "数字": lambda 值: isinstance(值, (int, float)) and not isinstance(值, bool),
    "状态": lambda 值: isinstance(值, bool),
    "大小": lambda 值: isinstance(值, (int, float)) and not isinstance(值, bool),
    "列表": lambda 值: isinstance(值, (list, tuple)),   # 元素任意类型
    # 「数组」不在这里定义：它要求元素同类型，由 类型相符 单独处理
    "对象": lambda 值: isinstance(值, dict),
    "空白": lambda 值: True,      # 不限制
    "任意": lambda 值: True,      # 不限制
}


def 转真假(值):
    """把语言里的真假值统一转成布尔。

    「真」「假」是文本，直接 bool() 会得到 True，必须先识别。
    """
    if isinstance(值, str):
        if 值 in ("真", "True"):
            return True
        if 值 in ("假", "False", ""):
            return False
        return True
    # 「无」表示没有值，按假处理：if 无 / 假 or 无 都不应进入分支
    if 值 is None or 值.__class__.__name__ == '无值':
        return False
    return bool(值)


def 元素类型一致(值):
    """数组要求所有元素同类型；空数组或只有一个元素时视为一致。"""
    if not isinstance(值, (list, tuple)):
        return False
    类型集合 = {值类型名(项) for 项 in 值}
    return len(类型集合) <= 1


def 类型相符(类型名, 值):
    """判断值是否符合类型标注；未知类型名一律放行。

    数组：元素必须全部同类型，但具体是哪种类型不限。
    列表：元素可以是任意类型。
    """
    if not 类型名:
        return True

    类型名 = str(类型名)
    if 类型名 == "数组":
        return 元素类型一致(值)

    判断 = 类型判断.get(类型名)
    if 判断 is None:
        return True
    return 判断(值)


def 类型说明(类型名, 值):
    """给出不匹配时的具体原因，便于提示。"""
    if str(类型名) == "数组" and isinstance(值, (list, tuple)) \
            and not 元素类型一致(值):
        种类 = []
        for 项 in 值:
            名 = 值类型名(项)
            if 名 not in 种类:
                种类.append(名)
        return f"元素类型不一致（出现了{'、'.join(种类)}）"
    return 值类型名(值)


def 值类型名(值):
    """给出值的大致类型名，用于错误提示。"""
    if isinstance(值, bool):
        return "状态"
    if isinstance(值, (int, float)):
        return "数字"
    if isinstance(值, str):
        return "文本"
    if isinstance(值, (list, tuple)):
        return "列表"
    if isinstance(值, dict):
        return "对象"
    return type(值).__name__


# 全局常量：名字 → 值。这些名字不允许被重新定义或赋值。
全局常量 = {
    "操作系统": None,   # 运行时填入实际系统名
    # 正负无穷大：正无穷大于一切数，负无穷小于一切数
    "正无穷大": float('inf'),
    "负无穷大": float('-inf'),
    # 空文本，用作判断「没有内容」时的默认值
    "空白文本": "",
}


def 初始化全局常量():
    from 内置函数 import 取得操作系统名称
    全局常量["操作系统"] = 取得操作系统名称()


初始化全局常量()


class 程序退出(Exception):
    """执行「退出」语句时抛出，用来结束整个程序。"""


class 循环继续(Exception):
    """执行「继续」语句时抛出，由最内层循环接住。"""


class 循环跳出(Exception):
    """执行「跳出」语句时抛出，由最内层循环接住。"""


class 无值:
    """语言里的「无」：把它赋给变量或键就表示删除。"""

    def __repr__(自己):
        return "无"


无 = 无值()


class 函数引用:
    """命名函数作为值时的轻引用，避免把整个作用域表带进对象。"""
    def __init__(自己, 定义):
        自己.定义 = 定义

    def __repr__(自己):
        return "<函数 " + str(自己.定义.get("名称") or "") + ">"


class 模块引用:
    """模块命名空间作为值时的轻引用，打印时不会展开内部函数。"""
    def __init__(自己, 名称):
        自己.名称 = 名称

    def __repr__(自己):
        return "<模块 " + str(自己.名称) + ">"


class 参数队列(list):
    """程序参数列表：访问 [0] 表示取出第一个参数并删除它。"""

    def 取出首个(自己):
        return 自己.pop(0) if 自己 else ""


class 可变文本(str):
    """文本变量的运行时引用：保留 str 行为，同时允许文本函数写回原变量。"""

    def __new__(类, 值, 修改回调):
        实例 = super().__new__(类, 值)
        实例.修改回调 = 修改回调
        return 实例

    def 修改(自己, 新值):
        新值 = str(新值)
        自己.修改回调(新值)
        return 新值
