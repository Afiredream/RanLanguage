"""执行函数 —— 函数调用、封装体注入与参数绑定"""
from 内置函数 import 取得标准库, 取得内置对象

from 值类型 import 函数引用, 参数队列, 程序退出, 循环跳出, 全局常量, 无


class 函数执行:
    """函数调用、封装体注入、参数绑定与子作用域。"""

    def 解释函数结构(自己, 单元):
        名称 = 单元.get("名称")
        # 记下定义它的模块环境，被别的模块导入后仍能找到它依赖的函数
        单元.setdefault("所属结构表", 自己.结构列表)
        单元.setdefault("所属函数表", 自己.函数列表)
        # 只有模块文件里定义的函数才算「内部函数」；
        # 主程序里定义的函数被调用时仍做类型检查
        if 自己.在模块文件:
            自己.本模块函数.add(名称)
            单元.setdefault("所属模块函数", 自己.本模块函数)
        自己.函数列表[名称] = 单元
        自己.结构列表[名称] = 单元

        # 函数体里出现「函数(...)」的就是封装函数
        if any(isinstance(语句, dict)
               and 语句.get("语句") == "注入函数体"
               for 语句 in 单元.get("代码") or []):
            单元["是封装"] = True

    def 解释注入函数体(自己, 语法单元):
        """封装体里的「函数(参数)」：在此处运行被封装函数的代码块。

        实参在封装函数的局部作用域里求值，再绑定到被封装函数的形参；
        被封装函数通过父作用域仍可访问封装函数里的局部变量。
        """
        定义 = 自己.当前注入
        if 定义 is None:
            # 直接调用封装函数本体时没有可注入的内容
            return None
        实参 = 自己.解释参数列表(语法单元.get("参数") or [])
        函数解释器, 语句列表 = 自己.建立函数解释器(
            定义.get("名称") or "注入函数", 定义, 实参, 内部调用=True)
        结果 = 函数解释器.解释列表(语句列表)
        if 函数解释器.函数返回 is not None:
            自己.函数返回 = 函数解释器.函数返回
        return 结果

    def 取封装定义(自己, 结构对象):
        封装名 = str(结构对象.get("返回") or "")
        if not 封装名 or 封装名 == 结构对象.get("名称"):
            return None
        候选 = 自己.取结构或命名空间成员(封装名)
        if not isinstance(候选, dict):
            # 类定义在模块里时，封装函数可能只在定义它的作用域里
            定义域 = 结构对象.get("所属结构表") or {}
            候选 = 定义域.get(封装名)
            if isinstance(候选, dict) and 候选.get("类型") == "模块":
                候选 = (候选.get("函数") or {}).get(封装名)
        if isinstance(候选, dict) and 候选.get("是封装"):
            return 候选
        return None

    def 取结构或命名空间成员(自己, 名字):
        候选 = 自己.索引定义结构(名字)
        if isinstance(候选, dict) and 候选.get("类型") == "模块":
            return (候选.get("函数") or {}).get(名字)
        return 候选

    def 解释常量定义(自己, 语法单元):
        名称 = 语法单元.get("名称")
        量值 = 语法单元.get("量值")
        量值 = 自己.解析参数单元(量值)

        # 声明时没写初始值，按类型给默认值
        if 量值 is None:
            类型名 = str(语法单元.get("类型") or "")
            默认值 = {"文本": "", "数字": 0, "状态": False,
                      "列表": [], "数组": [], "对象": {}}
            量值 = 默认值.get(类型名, "")

        if 名称 in 全局常量:
            print(f"「{名称}」是全局常量，不能重新定义")
            return
        if 量值 is 无:
            自己.变量列表.pop(名称, None)
            return
        自己.变量列表[名称] = 量值

    def 解释变量定义(自己, 语法单元):
        自己.解释常量定义(语法单元)

    def 解释容量定义(自己, 语法单元):
        自己.解释常量定义(语法单元)

    def 解释参数列表(自己, 单元列表):
        参数列表 = []
        for 参数单元 in 单元列表:
            # 收集参数展开：把同名收集参数里的每一项当作一个实参
            if isinstance(参数单元, dict) and 参数单元.get("类型") == "展开":
                收集 = 自己.逐层查找(参数单元.get("名称"))
                if isinstance(收集, (list, tuple)):
                    参数列表.extend(收集)
                else:
                    参数列表.append(收集)
                continue
            # 关键字参数原样交给执行调用处理
            if isinstance(参数单元, dict) and 参数单元.get("关键字"):
                参数列表.append(参数单元)
                continue
            参数量值 = 自己.解析参数单元(参数单元)
            参数列表.append(参数量值)
        return 参数列表

    def 拆分参数(自己, 参数列表):
        位置参数 = []
        关键字参数 = {}
        for 项 in 参数列表:
            if isinstance(项, dict) and 项.get("关键字"):
                关键字参数[项["关键字"]] = 自己.解析参数单元(项.get("量值"))
            else:
                位置参数.append(项)
        return 位置参数, 关键字参数


    def 对象键(自己, 键):
        if isinstance(键, dict):
            数值 = 键.get("数值")
            return str(数值) if 数值 is not None else str(键)
        return str(键)

    def 取名称值(自己, 名称):
        # 空 与 无 都是空值字面量：赋给变量表示未定义，赋给字段记为 null。
        if 名称 in ("无", "空"):
            return 无
        # 变量的值本身可能是「无」，此时逐层查找返回的也是「无」，
        # 不能拿「取到 None」来判断变量是否存在，直接按键查。
        if 自己.有变量(名称):
            return 自己.查找变量(名称)
        内置对象 = 取得内置对象(名称)
        if 内置对象 is not None:
            return 内置对象
        定义 = 自己.结构列表.get(名称) or 自己.函数列表.get(名称)
        if isinstance(定义, dict) and 定义.get("语句") == "函数结构":
            return 函数引用(定义)
        return 自己.查找变量(名称)

    def 有变量(自己, 名称):
        """在自身与外层作用域里找变量名（值可能为「无」，所以只看键）。"""
        作用域 = 自己
        while 作用域 is not None:
            if 名称 in 作用域.变量列表:
                return True
            作用域 = 作用域.父作用域
        return False

    def 展开插值(自己, 文本):
        文本 = "" if 文本 is None else str(文本)
        if "${" not in 文本:
            return 文本
        import re

        def 取值(匹配):
            名称 = 匹配.group(1).strip()
            值 = 自己.逐层查找(名称)
            return "" if 值 is None else str(值)

        return re.sub(r"\$\{([^}]+)\}", 取值, 文本)
