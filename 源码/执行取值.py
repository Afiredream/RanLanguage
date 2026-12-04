"""取值执行 —— 名称查找、字符串插值与参数单元求值"""
from 值类型 import 参数队列, 全局常量, 转真假, 无
from 值运算 import 算术


class 取值执行:
    """名称查找、对象键、字符串插值与参数单元的求值。"""

    def 解析参数单元(自己, 参数单元):
        # 直接给出名称或裸值时（例如 返回 当前文本），按名称查变量
        if not isinstance(参数单元, dict):
            if isinstance(参数单元, str):
                名称 = str(参数单元)
                if 名称 in ("真", "True"):
                    return True
                if 名称 in ("假", "False"):
                    return False
                if 名称 == "None":
                    return None
                if 名称 == "无":
                    return 无
                # Python 类型名与内置函数可直接作为值，如 optionxform = str
                return 自己.取名称值(名称)
            return 参数单元

        # 直接给出调用结构时（如比较的左右两侧）
        if 参数单元.get("语句") == "调用结构":
            return 自己.解释调用结构(参数单元)

        参数类型 = 参数单元.get("类型")
        match 参数类型:
            case "结构":
                return 自己.解释调用结构(参数单元)
            case "文本":
                return 自己.展开插值(参数单元.get("数值"))
            case "数字":
                文本 = str(参数单元.get("数值"))
                # 带小数点的是小数，否则是整数
                return float(文本) if '.' in 文本 else int(文本)
            case "名称":
                名称 = str(参数单元.get("名称"))
                # 真 / 假 是状态字面量，不是变量
                if 名称 in ("真", "True"):
                    return True
                if 名称 in ("假", "False"):
                    return False
                if 名称 == "None":
                    return None
                if 名称 == "无":
                    return 无
                # Python 类型名与内置函数可直接作为值，如 optionxform = str
                return 自己.取名称值(名称)
            case "列表":
                return [自己.解析参数单元(项) for 项 in (参数单元.get("量值") or [])]
            case "对象":
                # 键是字面量，不做变量查找；只有引号键需要取出引号里的内容
                return {自己.对象键(对.get("键")): 自己.解析参数单元(对.get("量值"))
                        for 对 in (参数单元.get("量值") or [])}
            case "切片":
                对象 = 自己.解析参数单元(参数单元.get("对象"))
                起点 = 参数单元.get("起点")
                终点 = 参数单元.get("终点")
                起点 = None if 起点 is None else 自己.解析参数单元(起点)
                终点 = None if 终点 is None else 自己.解析参数单元(终点)
                try:
                    return 对象[起点:终点]
                except TypeError as 错误:
                    print(f"切片失败：{错误}")
                    return None
            case "成员":
                # 对象的字段读取，如 自己.名字；方法调用走「执行调用」
                对象 = 自己.解析参数单元(参数单元.get("对象"))
                成员 = str(参数单元.get("成员"))
                if isinstance(对象, dict):
                    return 对象.get(成员, "")
                属性 = getattr(对象, 成员, None)
                return 属性 if callable(属性) else 属性
            case "下标":
                对象 = 自己.解析参数单元(参数单元.get("对象"))
                位置 = 自己.解析参数单元(参数单元.get("位置"))
                # 程序参数列表：访问 [0] 表示取出第一个参数并删除
                if isinstance(对象, 参数队列) and isinstance(位置, int) \
                        and not isinstance(位置, bool) and 位置 == 0:
                    return 对象.取出首个()
                # 字典按键取值；文本与列表按位置取值，位置从 1 开始数
                键 = 位置
                if isinstance(对象, (list, tuple, str)):
                    键 = 位置
                    # 位置写成数字时从 1 开始数；写成变量时按语言的下标规则从 0 开始数
                    if isinstance(位置, int) and not isinstance(位置, bool) \
                            and not (isinstance(参数单元.get("位置"), dict)
                                     and 参数单元["位置"].get("类型") == "名称"):
                        键 = 位置 - 1
                elif isinstance(对象, dict) and isinstance(键, int) \
                        and not isinstance(键, bool):
                    # 对象的数字键自动当作文本，如 仓库列表[0] 取 "0"
                    键 = str(键)
                try:
                    return 对象[键]
                except KeyError:
                    # 对象取不到键时当作空值，便于「如果(表[键])」判断
                    if isinstance(对象, dict):
                        return ""
                    print("下标访问失败：缺少键")
                    return None
                except (IndexError, TypeError) as 错误:
                    print(f"下标访问失败：{错误}")
                    return None
            case "运算":
                return 算术(参数单元.get("运算"),
                            自己.解析参数单元(参数单元.get("左")),
                            自己.解析参数单元(参数单元.get("右")))
            case "空值":
                return None
            case "展开":
                # 收集参数展开：单独取值时得到收集参数本身
                收集 = 自己.逐层查找(参数单元.get("名称"))
                return 收集
            case "函数值":
                return {"类型": "匿名函数",
                        "参数": 参数单元.get("参数") or [],
                        "代码": 参数单元.get("代码") or []}
            case "取反":
                return not bool(自己.解析参数单元(参数单元.get("量值")))
            case "逻辑运算":
                运算 = str(参数单元.get("运算"))
                左 = 自己.解析参数单元(参数单元.get("左"))
                # and / && 短路：左边为假就不再算右边
                if 运算 in ("and", "&&"):
                    return 自己.解析参数单元(参数单元.get("右")) if 转真假(左) else 左
                # or / || 短路：左边为真就不再算右边
                return 左 if 转真假(左) else 自己.解析参数单元(参数单元.get("右"))
            case "成员运算":
                左 = 自己.解析参数单元(参数单元.get("左"))
                右 = 自己.解析参数单元(参数单元.get("右"))
                返回 = 左 in 右
                if 参数单元.get("运算") == "not in":
                    返回 = not 返回
                return 返回
            case "比较":
                return 自己.求条件(参数单元)
            case _:
                print("未知参数类型", 参数类型)

    def 逐层查找(自己, 名称):
        if 名称 in 全局常量:
            return 全局常量[名称]
        作用域 = 自己
        while 作用域 is not None:
            if 名称 in 作用域.变量列表:
                return 作用域.变量列表[名称]
            作用域 = 作用域.父作用域
        return None

    def 查找变量(自己, 名称):
        # 全局常量优先，任何作用域都覆盖不了它
        if 名称 in 全局常量:
            return 全局常量[名称]
        作用域 = 自己
        while 作用域 is not None:
            if 名称 in 作用域.变量列表:
                return 作用域.变量列表[名称]
            作用域 = 作用域.父作用域
        print(f"变量「{名称}」未定义")
        return None

    def 求值(自己, 项):
        if isinstance(项, dict):
            类型 = 项.get("类型")
            数值 = 项.get("数值")
            if 类型 == "文本":
                return str(数值)
            if 类型 == "数字":
                return int(数值) -1
            return 数值

        # 字符串形态：可能是变量名，也可能是字面量
        if isinstance(项, str):
            if 项 in 自己.变量表:
                return 自己.变量表[项]
            # 尝试当数字
            try:
                return int(项)
            except ValueError:
                return 项

        return 项
