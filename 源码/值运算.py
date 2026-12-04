"""值运算 —— 比较、算术与全局常量"""
from 内置函数 import (索引内置函数, 运行内置函数, 取得内置对象,
                      执行内置函数)


def 比较(运算, 左, 右):
    """执行一次比较运算。"""
    try:
        match 运算:
            case "==": return 左 == 右
            case "!=": return 左 != 右
            case "<": return 左 < 右
            case "<=": return 左 <= 右
            case ">": return 左 > 右
            case ">=": return 左 >= 右
    except TypeError:
        print(f"「{左}」与「{右}」无法用「{运算}」比较")
        return False
    print("未知比较运算符", 运算)
    return False

def 算术(运算, 左, 右):
    """执行一次算术运算。"""
    try:
        match 运算:
            case "+": return 左 + 右
            case "-": return 左 - 右
            case "*": return 左 * 右
            case "/": return 左 / 右
            case "%": return 左 % 右
    except TypeError:
        print(f"「{左}」与「{右}」无法用「{运算}」运算")
        return None
    except ZeroDivisionError:
        print("除数不能为零")
        return None
    print("未知运算符", 运算)
    return None
