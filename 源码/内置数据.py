"""内置数据 —— 对象、INI、YAML、TOML、VDF、HTML 等数据格式处理"""
# 对象处理底层
#
# 对象在语言里就是 JSON 风格的数据：文本、数字、列表、字典。

def 转JSON文本(对象, 缩进) -> str:
    """把对象转成 JSON 文本；缩进为 0 时紧凑输出。"""
    import json
    try:
        缩进 = int(缩进)
    except (TypeError, ValueError):
        缩进 = 0
    if 缩进 <= 0:
        return json.dumps(对象, ensure_ascii=False)
    return json.dumps(对象, ensure_ascii=False, indent=缩进)

def 解析JSON文本(文本):
    """把 JSON 文本转成对象；失败返回空字典。"""
    import json
    try:
        return json.loads(str(文本))
    except (ValueError, TypeError) as 错误:
        print(f"解析 JSON 失败：{错误}")
        return {}

def 读取对象文件(路径):
    """读取 JSON 文件，返回其中的对象；失败返回空字典。"""
    import json
    try:
        with open(str(路径), 'r', encoding='utf-8') as 文件:
            return json.load(文件)
    except OSError as 错误:
        print(f"读取对象文件失败：{错误}")
        return {}
    except ValueError as 错误:
        print(f"对象文件内容不是合法 JSON：{错误}")
        return {}

def 写入对象文件(路径, 对象, 缩进) -> bool:
    """把对象写成 JSON 文件；失败返回「假」。"""
    import json
    try:
        with open(str(路径), 'w', encoding='utf-8') as 文件:
            json.dump(对象, 文件, ensure_ascii=False, indent=int(缩进 or 2))
        return True
    except (OSError, TypeError, ValueError) as 错误:
        print(f"写入对象文件失败：{错误}")
        return False

def 对象取(对象, 键):
    """按键取值，不存在时返回空文本。"""
    return 对象.get(str(键), "") if isinstance(对象, dict) else ""

def 对象设(对象, 键, 值):
    """返回设置了某一项的新对象。"""
    结果 = dict(对象) if isinstance(对象, dict) else {}
    结果[str(键)] = 值
    return 结果

def 对象有(对象, 键) -> bool:
    return isinstance(对象, dict) and str(键) in 对象

def 对象删(对象, 键):
    结果 = dict(对象) if isinstance(对象, dict) else {}
    结果.pop(str(键), None)
    return 结果

def 对象键列表(对象):
    return list(对象.keys()) if isinstance(对象, dict) else []

def 对象值列表(对象):
    return list(对象.values()) if isinstance(对象, dict) else []

def 对象项数(对象) -> int:
    return len(对象) if isinstance(对象, dict) else 0


# 配置（INI）底层
#
# 为了最大兼容，统一这样处理：
#   · 关闭 % 插值，值里的 % 原样保留
#   · 允许重复键，后出现的覆盖前面的
#   · 支持 # 与 ; 开头的注释、= 与 : 两种分隔符、多行值
#   · 段名与键名保持原样，不做大小写转换

def _新建解析器():
    import configparser
    解析器 = configparser.ConfigParser(
        interpolation=None,
        strict=False,
        allow_no_value=True,
        comment_prefixes=('#', ';'),
        inline_comment_prefixes=None,
        empty_lines_in_values=False,
        default_section='DEFAULT',
    )
    解析器.optionxform = str      # 保持键名原样
    解析器.read_dict({'DEFAULT': {}})
    return 解析器


def 解析INI文本(文本):
    """把 INI 文本解析成 {节: {键: 值}}；失败返回空字典。"""
    文本 = str(文本)
    if 文本.startswith('\ufeff'):
        文本 = 文本[1:]
    解析器 = _新建解析器()
    try:
        解析器.read_string(文本)
    except Exception as 错误:
        print(f"解析配置失败：{错误}")
        return {}
    结果 = {}
    for 节 in 解析器.sections():
        结果[节] = {键: (值 if 值 is not None else '')
                    for 键, 值 in 解析器.items(节) if 键 != 'DEFAULT'}
    return 结果


def 读取INI文件(路径):
    """读取 INI 文件；失败返回空字典。"""
    try:
        with open(str(路径), 'r', encoding='utf-8-sig') as 文件:
            return 解析INI文本(文件.read())
    except OSError as 错误:
        print(f"读取配置文件失败：{错误}")
        return {}


def 生成INI文本(配置) -> str:
    """把 {节: {键: 值}} 写成 INI 文本。"""
    if not isinstance(配置, dict):
        return ''
    行 = []
    for 节, 内容 in 配置.items():
        if not isinstance(内容, dict):
            continue
        行.append(f'[{节}]')
        for 键, 值 in 内容.items():
            行.append(f'{键} = {值}')
        行.append('')
    return '\n'.join(行)


def 写入INI文件(路径, 配置) -> bool:
    try:
        with open(str(路径), 'w', encoding='utf-8') as 文件:
            文件.write(生成INI文本(配置))
        return True
    except OSError as 错误:
        print(f"写入配置文件失败：{错误}")
        return False


def INI取段(配置, 节):
    return dict(配置.get(节, {})) if isinstance(配置, dict) else {}


def INI取(配置, 节, 键, 缺省):
    try:
        return 配置[节][键]
    except (KeyError, TypeError):
        return 缺省


def INI设(配置, 节, 键, 值):
    结果 = {段: dict(项) for 段, 项 in 配置.items()} if isinstance(配置, dict) else {}
    结果.setdefault(节, {})[键] = 值
    return 结果


def INI删(配置, 节, 键=None):
    结果 = {段: dict(项) for 段, 项 in 配置.items()} if isinstance(配置, dict) else {}
    if 键 is None:
        结果.pop(节, None)
    elif 节 in 结果:
        结果[节].pop(键, None)
    return 结果


def INI有段(配置, 节) -> bool:
    return isinstance(配置, dict) and 节 in 配置


def INI有键(配置, 节, 键) -> bool:
    return isinstance(配置, dict) and isinstance(配置.get(节), dict) and 键 in 配置[节]


def INI段列表(配置):
    return list(配置.keys()) if isinstance(配置, dict) else []


def INI键列表(配置, 节):
    return list(配置.get(节, {}).keys()) if isinstance(配置, dict) else []


def INI转数字(文本, 缺省):
    try:
        return int(str(文本).strip())
    except (TypeError, ValueError):
        return 缺省


def INI转状态(文本) -> bool:
    """把常见的真值写法统一成布尔。"""
    return str(文本).strip().lower() in ('真', '是', '1', 'true', 'yes', 'on', 'y')
