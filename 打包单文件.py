#!/usr/bin/env python3
"""把 源码/ 下的模块与入口打包成一个可直接运行的单文件 Python 脚本。

各模块以源码字符串内嵌，由自定义 import 查找器按需加载，因此原模块里的
`import 交互终端` / `from 词法分析 import ...` 等写法都无需改动。
"""

import os
import sys

根目录 = os.path.dirname(os.path.abspath(__file__))
源码目录 = os.path.join(根目录, '源码')
模块目录 = os.path.join(根目录, '模块')

# 运行时需要的全部模块（顺序无关，由 import 查找器按需加载）
模块名列表 = [
    '词法分析',
    '语法分析',
    '代码解释',
    '内置函数',
    '文件管理',
    '交互终端',
]

输出路径 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(根目录, '燃.py')


def 读取源码(名字):
    with open(os.path.join(源码目录, 名字 + '.py'), encoding='utf-8') as 文件:
        return 文件.read()


模块源码 = {名字: 读取源码(名字) for 名字 in 模块名列表}
入口源码 = 读取源码('运行软件')

# 内置模块（.模块）也一并内嵌，这样单文件放在任意目录都能导入
内置模块源码 = {}
if os.path.isdir(模块目录):
    for 文件名 in sorted(os.listdir(模块目录)):
        if 文件名.endswith('.模块'):
            with open(os.path.join(模块目录, 文件名), encoding='utf-8') as 文件:
                内置模块源码[文件名[:-len('.模块')]] = 文件.read()

前置代码 = '''import importlib.util
import sys

# 单文件发行版：各模块源码内嵌在字典里，由自定义查找器按需加载。
_内嵌源码 = ''' + repr(模块源码) + '''


class _单文件加载器:
    def create_module(self, spec):
        return None

    def exec_module(self, module):
        源码 = _内嵌源码[module.__name__]
        exec(compile(源码, '<内嵌:' + module.__name__ + '>', 'exec'), module.__dict__)


class _单文件查找器:
    def find_spec(self, fullname, path=None, target=None):
        if fullname in _内嵌源码:
            return importlib.util.spec_from_loader(fullname, _单文件加载器())
        return None


sys.meta_path.insert(0, _单文件查找器())

# 把内置模块的源码交给解释器，供「导入 模块/模型」等使用
import 代码解释 as _代码解释
_代码解释.内嵌模块 = ''' + repr(内置模块源码) + '''

'''

with open(输出路径, 'w', encoding='utf-8') as 文件:
    文件.write('#!/usr/bin/env python3\n')
    文件.write('"""燃梦中文语言 —— 单文件发行版，由 打包单文件.py 自动生成。"""\n')
    文件.write(前置代码)
    文件.write('\n# ── 入口：源码/运行软件.py ───────────────────────────────\n')
    文件.write(入口源码)
    文件.write('\n')

os.chmod(输出路径, 0o755)
print(f'已生成单文件：{输出路径}')
