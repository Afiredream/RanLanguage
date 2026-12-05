"""模块加载 —— 把「导入」的 .燃 文件加载成导出函数表"""
from 解释执行 import 代码解释, 程序退出


# ══════════════════════════════════════════════════════════════════
# 模块加载
# ══════════════════════════════════════════════════════════════════

# 模块缓存：模块路径 → 该模块导出的函数表
模块缓存 = {}

# 内嵌模块：模块名 → 源码文本。单文件发行版把内置模块的源码放在这里，
# 这样脚本放在任何目录都能「导入 模块/模型」。
内嵌模块 = {}


# 源文件后缀。模块与脚本没有本质区别，都是 .燃 文件。
源码后缀 = '.燃'

# 兼容旧版文件后缀
旧源码后缀 = ('.模块', '.象', '.燃梦')


def 程序家目录():
    """程序的家目录。

    优先使用环境变量 RAN_HOME；没有设置时，源码运行取项目根目录，
    单文件运行取可执行文件所在目录。
    """
    import os
    import sys
    from os import path as 路径工具

    设置值 = os.environ.get('RAN_HOME', '').strip()
    if 设置值:
        return 路径工具.abspath(路径工具.expanduser(设置值))

    源文件 = globals().get('__file__', '')
    if 源文件 and not str(源文件).startswith('<'):
        try:
            根目录 = 路径工具.dirname(路径工具.dirname(
                路径工具.abspath(源文件)))
            if 路径工具.isdir(路径工具.join(根目录, '模块')):
                return 根目录
        except (NameError, OSError):
            pass

    可执行文件 = sys.argv[0] if sys.argv else ''
    if 可执行文件:
        return 路径工具.dirname(
            路径工具.realpath(路径工具.abspath(可执行文件)))
    return os.getcwd()


def 初始化程序家目录():
    """把最终确定的家目录写回环境变量，供脚本与子进程读取。"""
    import os
    家目录 = 程序家目录()
    os.environ['RAN_HOME'] = 家目录
    return 家目录


程序家目录值 = 初始化程序家目录()


def 模块索引目录():
    """$RAN_HOME/模块：存在时作为额外的模块索引目录。"""
    from os import path as 路径工具
    候选 = 路径工具.join(程序家目录值, '模块')
    return 候选 if 路径工具.isdir(候选) else ''


def _内置模块目录():
    """源码运行时，内置模块放在上一层目录的「模块」文件夹里。"""
    from os import path as 路径工具
    try:
        源目录 = 路径工具.dirname(路径工具.abspath(__file__))
    except NameError:
        return ''
    候选 = 路径工具.join(路径工具.dirname(源目录), '模块')
    return 候选 if 路径工具.isdir(候选) else ''


内置模块目录 = _内置模块目录()


def 查找模块文件(模块名, 当前目录):
    """把模块名或相对路径解析成实际文件路径，找不到返回 None。

    查找顺序：
      1. 原名 + .燃（导入时省略了后缀）
      2. 原名（导入时已经写了后缀）
      3. 原名 + .模块 / .象 / .燃梦（兼容旧文件）
    """
    from os import path as 路径工具

    模块名 = str(模块名).strip()
    基准目录 = 当前目录 or '.'

    原名 = 路径工具.join(基准目录, 模块名)
    # 省略后缀时自动补上，并优先于同名无后缀的文件
    if not 模块名.endswith((源码后缀, *旧源码后缀)):
        候选文件 = [原名 + 源码后缀, 原名]
    else:
        候选文件 = [原名]

    # 兼容旧版文件后缀
    for 旧后缀 in 旧源码后缀:
        if not 模块名.endswith(旧后缀):
            候选文件.append(路径工具.join(基准目录, 模块名 + 旧后缀))

    for 候选 in 候选文件:
        候选 = 路径工具.normpath(候选)
        if 路径工具.isfile(候选):
            return 候选
    return None


def 模块名取名字(模块名):
    """从模块路径里取出模块名：模块/数组.燃 → 数组，../模块/数组 → 数组。"""
    模块名 = str(模块名).strip().strip('"\'')
    # 去掉源文件后缀
    for 后缀 in (源码后缀, *旧源码后缀):
        if 模块名.endswith(后缀):
            模块名 = 模块名[:-len(后缀)]
            break
    片段 = [项 for 项 in 模块名.replace('\\', '/').split('/') if 项]
    return 片段[-1] if 片段 else 模块名


def 载入模块(模块名, 当前目录):
    """加载一个模块，返回它导出的函数表；失败返回 None。

    查找顺序：脚本目录 → $RAN_HOME/模块 → 内置模块目录 → 内嵌模块。
    """
    from os import path as 路径工具

    文件路径 = None
    已查目录 = set()
    for 目录 in (当前目录, 模块索引目录(), 内置模块目录):
        if not 目录:
            continue
        标记 = 路径工具.normcase(路径工具.abspath(目录))
        if 标记 in 已查目录:
            continue
        已查目录.add(标记)
        文件路径 = 查找模块文件(模块名, 目录)
        if 文件路径 is not None:
            break
    内嵌源码 = None
    名字 = 模块名取名字(模块名)
    if 文件路径 is None:
        内嵌源码 = 内嵌模块.get(名字) or 内嵌模块.get(名字 + 源码后缀)
    if 文件路径 is None and 内嵌源码 is None:
        print(f"找不到模块「{模块名}」")
        return None

    真实路径 = (路径工具.abspath(文件路径) if 文件路径 is not None
                else '<内嵌:' + 名字 + '>')
    if 真实路径 in 模块缓存:
        return 模块缓存[真实路径]
    if 真实路径 in 模块缓存.get('__加载中__', set()):
        print(f"模块「{模块名}」存在循环导入")
        return None

    # 先占位，避免同一模块被重复解析
    模块缓存['__加载中__'] = 模块缓存.get('__加载中__', set()) | {真实路径}

    from 词法分析 import 语言词法分析, 词法错误
    from 语法分析 import 语言语法分析

    try:
        if 文件路径 is not None:
            from 文件管理 import 读取文本文件
            代码文本 = 读取文本文件(文件路径)
        else:
            代码文本 = 内嵌源码
        语法列表 = 语言语法分析(语言词法分析(代码文本, 语法分析=True)[1])
    except 词法错误 as 错误:
        print(f"加载模块「{模块名}」失败：{错误}")
        模块缓存.pop(真实路径, None)
        return None

    if 文件路径 is not None:
        基准目录 = 路径工具.dirname(真实路径)
    else:
        # 内嵌模块里的相对导入继续按模块名解析，不走文件路径
        基准目录 = 当前目录
    解释器 = 代码解释(文件目录=基准目录)
    解释器.在模块文件 = True
    解释器.解释列表(语法列表)
    解释器.检查选择导出()

    导出函数 = dict(解释器.导出表)
    模块缓存[真实路径] = 导出函数
    模块缓存['__加载中__'] = 模块缓存.get('__加载中__', set()) - {真实路径}
    return 导出函数
