#!/usr/bin/env python3
"""把语法文档渲染成 GitHub Pages 页面。

用法：python3 生成文档.py
输入：文档/语法文档.md
输出：docs/index.html

生成 HTML 需要 Python Markdown（仅文档构建使用）：
    python3 -m pip install markdown
"""

import html
import os
import re

try:
    import markdown
    from markdown.extensions.toc import slugify_unicode
except ImportError:
    raise SystemExit('生成文档需要 Python Markdown：python3 -m pip install markdown')

脚本目录 = os.path.dirname(os.path.abspath(__file__))
项目目录 = os.path.dirname(脚本目录)
输入文件 = os.path.join(项目目录, '文档', '语法文档.md')
输出目录 = os.path.join(项目目录, 'docs')
输出文件 = os.path.join(输出目录, 'index.html')

# 侧边栏分组：章节号 → 分组名
分组 = {1: '入门', 4: '语法', 10: '参考', 13: '附录'}


def 读取文档():
    with open(输入文件, encoding='utf-8') as 文件:
        文本 = 文件.read()

    # 页面头部已显示标题，去掉 Markdown 的一级标题
    文本 = re.sub(r'\A# .*\n+', '', 文本, count=1)
    # 侧边栏由标题自动生成，去掉手写目录
    文本 = re.sub(r'\n## 目录\n.*?\n(?=---\n)', '\n', 文本, count=1, flags=re.S)
    # 表格里为了避开列分隔符而写的 \|，在代码中应显示为 |
    文本 = 文本.replace('\\|', '|')
    return 文本


def 生成导航(目录项):
    片段 = []
    for 项 in 目录项:
        if 项['level'] != 2:
            continue
        匹配 = re.match(r'(\d+)\.\s*(.*)', 项['name'])
        if 匹配:
            序号, 标题 = 匹配.groups()
        else:
            序号, 标题 = '', 项['name']

        if 序号 and int(序号) in 分组:
            片段.append(f'  <div class="group">{分组[int(序号)]}</div>')

        编号 = f'<span class="num">{序号}</span>' if 序号 else ''
        片段.append(
            f'  <a href="#{项["id"]}">{编号}{html.escape(标题)}</a>'
        )
    return '\n'.join(片段)


def 生成():
    转换器 = markdown.Markdown(
        extensions=['extra', 'toc', 'sane_lists'],
        extension_configs={
            'toc': {'slugify': slugify_unicode, 'toc_depth': '2-2'},
        },
    )
    正文 = 转换器.convert(读取文档())
    导航 = 生成导航(转换器.toc_tokens)

    页面 = 模板.replace('{{导航}}', 导航).replace('{{正文}}', 正文)

    os.makedirs(输出目录, exist_ok=True)
    with open(输出文件, 'w', encoding='utf-8') as 文件:
        文件.write(页面)
    return 输出文件


模板 = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>燃语言 · 语法文档</title>
<meta name="description" content="燃语言语法文档：一套用中文书写全部代码的编程语言。">
<style>
  :root {
    --bg: #0d1218; --panel: #151c25; --panel2: #1c2530;
    --border: #28323f; --text: #d8e0ea; --dim: #8b9aab;
    --accent: #5ec8f0; --accent2: #f0b45e; --green: #7ddc9a;
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    margin: 0; background: var(--bg); color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Noto Sans CJK SC", "Microsoft YaHei", sans-serif;
    line-height: 1.8; font-size: 15px;
  }
  code, pre { font-family: "JetBrains Mono", "Cascadia Code", Consolas, "Noto Sans Mono CJK SC", monospace; }
  .wrap { display: flex; max-width: 1320px; margin: 0 auto; }

  /* 侧边栏 */
  nav {
    position: sticky; top: 0; height: 100vh; width: 248px; flex-shrink: 0;
    padding: 26px 16px 32px; overflow-y: auto; border-right: 1px solid var(--border);
  }
  nav .brand { font-size: 18px; font-weight: 700; color: var(--accent); letter-spacing: .5px; }
  nav .ver { font-size: 12px; color: var(--dim); margin: 2px 0 22px; }
  nav .group { margin: 20px 0 6px; font-size: 11px; color: #5e6d7e; letter-spacing: 2px; }
  nav a {
    display: flex; align-items: baseline; gap: 8px; padding: 6px 10px;
    color: var(--dim); text-decoration: none; border-radius: 6px; font-size: 13.5px;
  }
  nav a:hover { background: var(--panel2); color: var(--accent); }
  nav a .num { color: #5e6d7e; font-size: 11px; min-width: 14px; }
  nav .related { margin-top: 28px; padding-top: 14px; border-top: 1px solid var(--border); }

  /* 正文 */
  main { flex: 1; min-width: 0; padding: 48px 56px 100px; }
  .content { max-width: 920px; }
  header { margin-bottom: 36px; }
  header h1 { font-size: 36px; line-height: 1.2; margin: 0 0 8px; letter-spacing: 1px; }
  header p { color: var(--dim); margin: 0; }

  h2 {
    font-size: 24px; margin: 56px 0 18px; padding-bottom: 10px;
    border-bottom: 2px solid var(--border); scroll-margin-top: 24px;
  }
  h3 { font-size: 18px; margin: 32px 0 10px; color: var(--accent); scroll-margin-top: 24px; }
  p { margin: 0 0 14px; }
  a { color: var(--accent); text-decoration: none; }
  a:hover { text-decoration: underline; }
  strong { color: #fff; font-weight: 600; }
  ul, ol { margin: 0 0 16px; padding-left: 1.7em; }
  li { margin: 4px 0; }
  li > p { margin: 0; }
  hr { border: 0; border-top: 1px solid var(--border); margin: 34px 0; }
  blockquote {
    margin: 18px 0; padding: 12px 16px; border-left: 3px solid var(--accent);
    background: rgba(94, 200, 240, .07); border-radius: 0 8px 8px 0; color: var(--dim);
  }
  blockquote p { margin: 0; }

  code {
    background: var(--panel2); padding: 2px 6px; border-radius: 4px;
    font-size: .88em; color: var(--accent2);
  }
  pre {
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px;
    padding: 16px 18px; overflow-x: auto; margin: 14px 0 22px; font-size: 13.5px;
    line-height: 1.7;
  }
  pre code { background: none; padding: 0; color: var(--text); font-size: inherit; }

  table { width: 100%; border-collapse: collapse; margin: 14px 0 24px; font-size: 14px; }
  th, td {
    text-align: left; padding: 9px 12px; border-bottom: 1px solid var(--border);
    vertical-align: top; overflow-wrap: anywhere;
  }
  th { color: var(--dim); font-weight: 500; font-size: 13px; }
  tbody tr:hover { background: rgba(255, 255, 255, .02); }

  footer {
    margin-top: 64px; padding-top: 20px; border-top: 1px solid var(--border);
    color: var(--dim); font-size: 13px;
  }
  footer a { color: var(--dim); }

  @media (max-width: 900px) {
    nav { display: none; }
    main { padding: 28px 20px 72px; }
    header h1 { font-size: 30px; }
    h2 { font-size: 21px; }
  }
</style>
</head>
<body>
<div class="wrap">

<nav>
  <div class="brand">燃语言</div>
  <div class="ver">用中文写程序 · 语法文档</div>
{{导航}}

  <div class="group related">相关</div>
  <a href="https://github.com/Afiredream/RanLanguage">GitHub 仓库</a>
  <a href="https://github.com/Afiredream/RanLanguage/blob/main/文档/开发文档.md">开发文档</a>
</nav>

<main>
<div class="content">

<header>
  <h1>燃语言</h1>
  <p>一套用中文书写全部代码的编程语言</p>
</header>

{{正文}}

<footer>
  <p>燃语言 · GPL-3.0-or-later · <a href="https://github.com/Afiredream/RanLanguage">GitHub</a> · 本页由 <a href="https://github.com/Afiredream/RanLanguage/blob/main/文档/语法文档.md">语法文档.md</a> 生成</p>
</footer>

</div>
</main>
</div>
</body>
</html>
'''


if __name__ == '__main__':
    print(f'已生成：{生成()}')
