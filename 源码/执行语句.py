"""执行语句 —— 循环、条件、短路、返回与赋值"""
from 值类型 import 循环跳出, 循环继续, 无, 全局常量, 转真假
from 值运算 import 比较, 算术
from 内置函数 import 执行内置函数


class 语句执行:
    """循环、条件、短路、返回与赋值、自增等语句。"""

    def 解释对于语句(自己, 语法单元):
        集合 = 自己.解析参数单元(语法单元.get("集合"))
        if 集合 is None:
            return None
        键名 = 语法单元.get("键")
        值名 = 语法单元.get("值")
        代码 = 语法单元.get("代码") or []

        if isinstance(集合, dict):
            项目列表 = list(集合.items())
        else:
            项目列表 = list(enumerate(集合, 1))

        for 键, 值 in 项目列表:
            自己.变量列表[键名] = 键
            自己.变量列表[值名] = 值
            try:
                自己.解释列表(代码)
            except 循环继续:
                continue
            except 循环跳出:
                break
        return None

    def 解释循环语句(自己, 语法单元):
        while 自己.求条件(语法单元.get("条件")):
            try:
                自己.解释列表(语法单元.get("代码") or [])
            except 循环继续:
                continue
            except 循环跳出:
                break
            if 自己.函数返回 is not None:
                return 自己.函数返回

    def 解释条件语句(自己, 语法单元):
        # 按顺序判断每个分支，「否则」分支的条件恒为真
        for 分支 in 语法单元.get("分支") or []:
            if 自己.求条件(分支.get("条件")):
                return 自己.解释列表(分支.get("代码") or [])
        return None

    def 解释短路语句(自己, 语法单元):
        if not 自己.求条件(语法单元.get("条件")):
            return None
        动作 = 语法单元.get("动作")
        if isinstance(动作, dict):
            自己.解释单元(动作)
        return None

    def 解释短路返回(自己, 语法单元):
        """条件 && 返回 值：条件成立时立刻返回。

        && 与 || 效果相同：只要条件成立就返回，
        写成 || 只是读起来更顺（如「为空 || 返回 真」），语义一致。
        """
        if not 自己.求条件(语法单元.get("条件")):
            return None

        自己.函数返回 = 自己.解析参数单元(语法单元.get("量值"))
        return 自己.函数返回

    def 解释返回语句(自己, 语法单元):
        自己.函数返回 = 自己.解析参数单元(语法单元.get("量值"))
        return 自己.函数返回

    def 解释赋值语句(自己, 语法单元):
        名称 = 语法单元.get("名称")
        if 名称 in 全局常量:
            print(f"「{名称}」是全局常量，不能赋值")
            return
        值 = 自己.解析参数单元(语法单元.get("量值"))
        if 值 is 无:
            自己.变量列表.pop(名称, None)
            return
        自己.变量列表[名称] = 值

    def 解释复合赋值(自己, 语法单元):
        名称 = 语法单元.get("名称")
        当前 = 自己.查找变量(名称)
        值 = 自己.解析参数单元(语法单元.get("量值"))
        自己.变量列表[名称] = 算术("+", 当前, 值)

    def 解释成员下标赋值(自己, 语法单元):
        """自己.字段[键] = 值：先取「自己」，再按字段找容器，最后按键写值。"""
        名称 = 语法单元.get("名称")
        键 = 自己.解析参数单元(语法单元.get("键"))
        路径 = 语法单元.get("成员路径") or []
        值 = 自己.解析参数单元(语法单元.get("量值"))
        对象 = 自己.查找变量(名称)
        if isinstance(对象, dict) and isinstance(键, int) \
                and not isinstance(键, bool):
            键 = str(键)

        # 逐层沿成员路径往下找容器（自己.参数 → 参数对象）
        for 成员 in 路径[:-1]:
            if isinstance(对象, dict):
                子对象 = 对象.get(成员)
                if not isinstance(子对象, dict):
                    子对象 = {}
                    对象[成员] = 子对象
                对象 = 子对象
            else:
                对象 = getattr(对象, 成员, None)
                break
        末成员 = str(路径[-1]) if 路径 else ""
        if isinstance(对象, dict) and 末成员:
            if 值 is 无:
                对象.pop(末成员, None)
            else:
                对象[末成员] = 值
            return 值
        print(f"成员赋值失败：找不到「{名称}.{末成员}[{键}]」")
        return None

    def 解释成员赋值(自己, 语法单元):
        路径 = 语法单元.get("路径") or [
            str(语法单元.get("对象")), str(语法单元.get("成员"))]
        值 = 自己.解析参数单元(语法单元.get("量值"))
        对象 = 自己.查找变量(路径[0])
        for 成员 in 路径[1:-1]:
            if isinstance(对象, dict):
                对象 = 对象.get(成员)
            else:
                对象 = getattr(对象, 成员, None)
        末成员 = str(路径[-1])
        if isinstance(对象, dict):
            if 值 is 无:
                对象.pop(末成员, None)
            else:
                对象[末成员] = 值
            return 值
        try:
            setattr(对象, 末成员, 值)
            return 值
        except Exception as 错误:
            print(f"成员赋值失败：{错误}")
            return None

    def 解释下标赋值(自己, 语法单元):
        名称 = 语法单元.get("名称")
        键列表 = 自己.解释参数列表(语法单元.get("键列表") or [])
        值 = 自己.解析参数单元(语法单元.get("量值"))
        容器 = 自己.查找变量(名称)
        try:
            # 逐层深入到最后一级容器再赋值；对象的数字键自动转文本
            目标 = 容器
            for 键 in 键列表[:-1]:
                if isinstance(目标, dict) and isinstance(键, int) \
                        and not isinstance(键, bool):
                    键 = str(键)
                目标 = 目标[键]
            if 键列表:
                末键 = 键列表[-1]
                if isinstance(目标, dict) and isinstance(末键, int) \
                        and not isinstance(末键, bool):
                    末键 = str(末键)
                if 值 is 无:
                    if isinstance(目标, dict):
                        目标.pop(末键, None)
                    else:
                        目标.pop(末键)
                else:
                    目标[末键] = 值
            return 值
        except (IndexError, TypeError, KeyError) as 错误:
            print(f"下标赋值失败：{错误}")
            return None

    def 解释自增语句(自己, 语法单元):
        名称 = 语法单元.get("名称")
        if 名称 in 全局常量:
            print(f"「{名称}」是全局常量，不能自增")
            return
        运算 = 语法单元.get("运算")
        当前值 = 自己.查找变量(名称)
        if not isinstance(当前值, int):
            print(f"「{名称}」不是数字，无法自增")
            return
        自己.变量列表[名称] = 当前值 + (1 if 运算 == "++" else -1)

    def 求条件(自己, 项):
        if not isinstance(项, dict):
            # 裸字符串可能是变量名，先按变量求值
            if isinstance(项, str):
                值 = 自己.逐层查找(项)
                if 值 is not None:
                    return 转真假(值)
            return 转真假(项)
        if 项.get("类型") == "比较":
            左 = 自己.解析参数单元(项.get("左"))
            右 = 自己.解析参数单元(项.get("右"))
            return 比较(项.get("运算"), 左, 右)
        return 转真假(自己.解析参数单元(项))
