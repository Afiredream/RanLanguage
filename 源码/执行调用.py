"""执行调用 —— 调用分派：内置函数、用户函数、成员方法"""
from 内置函数 import (索引内置函数, 运行内置函数, 取得内置对象,
                      执行内置函数, 取得标准库)

from 值类型 import 函数引用, 转真假

class 调用执行:
    """调用分派：内置函数、用户函数、模块函数、对象字段与成员方法。"""

    def 执行调用(自己, 结构名称, 参数列表):
        # 传入的是匿名函数：直接执行它
        if isinstance(结构名称, dict) and 结构名称.get("类型") == "匿名函数":
            return 自己.运行定义结构("匿名函数", 参数列表, 内置结构=结构名称)

        # 成员调用：模块别名.函数 或 值.方法
        if isinstance(结构名称, dict) and 结构名称.get("类型") == "成员":
            return 自己.执行成员调用(结构名称.get("对象"), 结构名称.get("成员"),
                                     参数列表)
        # 字面量直接调用方法，如 " ".join(...)
        if 结构名称.__class__.__name__ == "语法树":
            return 自己.执行属性调用(结构名称, 参数列表)

        结构名称 = str(结构名称) if 结构名称 is not None else ''

        # 「模块.函数」：到别名模块的导出表里找
        if '.' in 结构名称:
            模块别名, 成员 = 结构名称.split('.', 1)
            # 成员调用的左边是字面量或表达式时，先求值再取方法：
            # 如 " ".join(...)、文本.拼接(...)（左边被转成了数据字典）。
            if 模块别名.startswith('{'):
                try:
                    import ast as _ast
                    对象 = _ast.literal_eval(模块别名)
                except (ValueError, SyntaxError):
                    对象 = None
                if 对象 is not None:
                    return 自己.执行成员调用(对象, 成员, 参数列表)
            模块 = 自己.结构列表.get(模块别名)
            if isinstance(模块, dict) and 模块.get("类型") == "模块":
                if 成员 in 模块.get("函数", {}):
                    位置参数, _ = 自己.拆分参数(参数列表)
                    return 自己.运行定义结构(成员, 位置参数,
                                           内置结构=模块["函数"][成员],
                                           内部调用=True)
                print(f"模块「{模块别名}」没有导出的函数「{成员}」")
                return None
            print(f"没有名为「{模块别名}」的模块，请先导入")
            return None

        位置参数, 关键字参数 = 自己.拆分参数(参数列表)

        # 变量里存的是函数值时，直接调用它
        值 = 自己.逐层查找(结构名称)
        if isinstance(值, 函数引用):
            return 自己.运行定义结构(结构名称, 位置参数,
                                   内置结构=值.定义)
        if isinstance(值, dict) and 值.get("类型") == "匿名函数":
            return 自己.运行定义结构("匿名函数", 位置参数, 内置结构=值)

        定义 = 自己.索引定义结构(结构名称)
        if 定义:
            return 自己.运行定义结构(结构名称, 位置参数,
                                   内置结构=定义,
                                   内部调用=(结构名称 in 自己.本模块函数
                                             or bool(定义.get("所属模块函数"))))
        if 索引内置函数(结构名称):
            return 执行内置函数(结构名称, 位置参数, 关键字参数)
        print(f"未定义的函数「{结构名称}」")

    def 执行属性调用(自己, 成员节点, 参数列表):
        子节点 = 成员节点.children
        if len(子节点) < 2:
            print("成员调用写法不正确")
            return None
        对象节点 = 子节点[0]
        # 成员调用的左边如果是名称，先按模块名找：文本.拼接(...) 里的「文本」
        # 不应被当成变量去查（没有导入时会报「变量未定义」，查成 None 又会
        # 报「没有名为 {'类型': '文本', ...} 的模块」）。
        名称 = None
        if isinstance(对象节点, str):
            名称 = str(对象节点)
        elif isinstance(对象节点, dict) and 对象节点.get("类型") == "名称":
            名称 = str(对象节点.get("名称"))
        if 名称 is not None and isinstance(自己.结构列表.get(名称), dict) \
                and 自己.结构列表[名称].get("类型") == "模块":
            return 自己.执行成员调用(名称, 成员名, 参数列表) if False else \
                自己.执行成员调用(名称, str(子节点[1]), 参数列表)
        对象 = 自己.解析参数单元(对象节点)
        成员名 = str(子节点[1])
        方法 = getattr(对象, 成员名, None)
        if not callable(方法):
            print(f"值没有方法「{成员名}」")
            return None
        try:
            return 方法(*参数列表)
        except Exception as 错误:
            print(f"调用「{成员名}」失败：{错误}")
            return None

    def 调用对象函数字段(自己, 对象, 成员名, 参数列表):
        if not isinstance(对象, dict):
            return None
        定义 = 对象.get(str(成员名))
        if isinstance(定义, 函数引用):
            定义 = 定义.定义
        if not (isinstance(定义, dict) and 定义.get("语句") == "函数结构"):
            return None
        return 自己.运行定义结构(str(成员名), [对象] + list(参数列表),
                              内置结构=定义)

    def 执行成员调用(自己, 对象名, 成员名, 参数列表):
        # 左边是字面量或表达式时，先求值再取方法
        if isinstance(对象名, dict):
            对象 = 自己.解析参数单元(对象名)
            结果 = 自己.调用对象函数字段(对象, 成员名, 参数列表)
            if 结果 is not None:
                return 结果
            方法 = getattr(对象, str(成员名), None)
            if callable(方法):
                try:
                    return 方法(*参数列表)
                except Exception as 错误:
                    print(f"调用「{成员名}」失败：{错误}")
                    return None
            print(f"值没有方法「{成员名}」")
            return None

        对象节点 = 对象名
        对象名 = str(对象名) if 对象名 is not None else ''
        模块 = 自己.结构列表.get(对象名)
        if isinstance(模块, dict) and 模块.get("类型") == "模块":
            if 成员名 in 模块.get("函数", {}):
                模块函数集 = 模块["函数"].get(成员名, {}).get("所属模块函数") or set()
                内部 = (自己.本模块函数 is 模块函数集
                        or bool(模块["函数"][成员名].get("所属模块函数")))
                return 自己.运行定义结构(成员名, 参数列表,
                                       内置结构=模块["函数"][成员名],
                                       内部调用=内部)
            print(f"模块「{对象名}」没有导出的函数「{成员名}」")
            return None

        # Python 标准库，如 json.dumps(...)
        from 内置函数 import 取得标准库
        标准库 = 取得标准库(对象名)
        if 标准库 is not None:
            方法 = getattr(标准库, str(成员名), None)
            if callable(方法):
                位置参数, 关键字参数 = 自己.拆分参数(参数列表)
                try:
                    return 方法(*位置参数, **关键字参数)
                except Exception as 错误:
                    print(f"调用「{对象名}.{成员名}」失败：{错误}")
                    return None
            print(f"标准库「{对象名}」没有「{成员名}」")
            return None

        # 名称形式的左边没找到模块、也没有同名变量时，按名称求值再取方法
        if isinstance(对象节点, dict) and 对象节点.get("类型") == "名称" \
                and not 自己.有变量(对象名):
            值 = 自己.取名称值(对象名)
            if 值 is not None:
                结果 = 自己.调用对象函数字段(值, 成员名, 参数列表)
                if 结果 is not None:
                    return 结果
                方法 = getattr(值, str(成员名), None)
                if callable(方法):
                    try:
                        return 方法(*参数列表)
                    except Exception as 错误:
                        print(f"调用「{成员名}」失败：{错误}")
                        return None
            print(f"「{对象名}」没有方法「{成员名}」")
            return None

        # 当作值的方法调用，如 文本.upper()、列表.append(项)
        if 对象名 in 自己.变量列表:
            值 = 自己.变量列表[对象名]
            结果 = 自己.调用对象函数字段(值, 成员名, 参数列表)
            if 结果 is not None:
                return 结果
            方法 = getattr(值, str(成员名), None)
            if callable(方法):
                try:
                    return 方法(*参数列表)
                except Exception as 错误:
                    print(f"调用「{对象名}.{成员名}」失败：{错误}")
                    return None
            print(f"「{对象名}」没有方法「{成员名}」")
            return None

        print(f"没有名为「{对象名}」的模块或变量，请先导入或定义")
        return None
