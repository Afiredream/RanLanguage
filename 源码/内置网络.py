"""内置网络 —— HTTP/HTTPS 请求与下载底层（标准库 urllib）"""


def _是无(值) -> bool:
    return 值 is None or type(值).__name__ == '无值'


def _真假(值) -> bool:
    if _是无(值):
        return False
    if isinstance(值, str):
        return 值 not in ('假', 'False', '')
    return bool(值)


def _超时值(值):
    if _是无(值):
        return None
    try:
        秒 = float(值)
    except (TypeError, ValueError):
        return None
    return 秒 if 秒 > 0 else None


def _头字典(头):
    if _是无(头):
        return {}
    if isinstance(头, dict):
        return {str(键): str(值) for 键, 值 in 头.items()}
    try:
        return {str(键): str(值) for 键, 值 in 头}
    except (TypeError, ValueError):
        return {}


def _取头(头, 名称):
    for 键, 值 in (头 or {}).items():
        if str(键).lower() == str(名称).lower():
            return str(值)
    return ''


def _查询文本(参数):
    """把查询参数整理成 a=1&b=2 的形式。"""
    if _是无(参数):
        return ''
    if isinstance(参数, str):
        return 参数.lstrip('?&')
    from urllib.parse import urlencode

    def 单项(值):
        if isinstance(值, (list, tuple)):
            return ['' if _是无(项) else str(项) for 项 in 值]
        return '' if _是无(值) else str(值)

    if isinstance(参数, dict):
        return urlencode({str(键): 单项(值) for 键, 值 in 参数.items()},
                         doseq=True)
    if isinstance(参数, (list, tuple)):
        return urlencode(参数, doseq=True)
    return str(参数)


def 编码网络参数(参数) -> str:
    """把对象或键值对编码成查询文本，供表单与 URL 使用。"""
    return _查询文本(参数)


def _拼接网址(网址, 参数):
    查询 = _查询文本(参数)
    if not 查询:
        return 网址
    片段 = ''
    if '#' in 网址:
        网址, 片段 = 网址.split('#', 1)
        片段 = '#' + 片段
    if '?' not in 网址:
        结果 = 网址 + '?' + 查询
    elif 网址.endswith('?') or 网址.endswith('&'):
        结果 = 网址 + 查询
    else:
        结果 = 网址 + '&' + 查询
    return 结果 + 片段


def _请求体(内容, 头):
    if _是无(内容):
        return None
    if isinstance(内容, (dict, list, tuple)):
        import json
        if not _取头(头, 'Content-Type'):
            头['Content-Type'] = 'application/json; charset=utf-8'
        return json.dumps(内容, ensure_ascii=False).encode('utf-8')
    if isinstance(内容, (bytes, bytearray)):
        return bytes(内容)
    if not _取头(头, 'Content-Type'):
        头['Content-Type'] = 'text/plain; charset=utf-8'
    return str(内容).encode('utf-8')


def _SSL上下文(校验证书):
    if _真假(校验证书):
        return None
    import ssl
    上下文 = ssl.create_default_context()
    上下文.check_hostname = False
    上下文.verify_mode = ssl.CERT_NONE
    return 上下文


def _解压(原始, 头):
    if not 原始:
        return 原始
    编码 = _取头(头, 'Content-Encoding').lower()
    try:
        if 'gzip' in 编码:
            import gzip
            return gzip.decompress(原始)
        if 'deflate' in 编码:
            import zlib
            try:
                return zlib.decompress(原始)
            except zlib.error:
                return zlib.decompress(原始, -zlib.MAX_WBITS)
    except Exception:
        return 原始
    return 原始


def _解码(原始, 头):
    import re
    类型 = _取头(头, 'Content-Type')
    匹配 = re.search(r'charset=([^\s;]+)', 类型, re.I)
    编码 = 匹配.group(1).strip('"\'') if 匹配 else 'utf-8'
    try:
        return 原始.decode(编码, 'replace')
    except LookupError:
        return 原始.decode('utf-8', 'replace')


def _响应(网址, 方法, 状态码, 原因, 头, 内容, 错误, 耗时,
          最终网址, 大小=0, 路径=None):
    结果 = {
        '网址': 网址,
        '方法': 方法,
        '状态码': 状态码,
        '原因': 原因,
        '成功': 0 < 状态码 < 400 and not 错误,
        '头': 头 or {},
        '内容': 内容,
        '大小': 大小,
        '错误': 错误,
        '耗时': 耗时,
        '最终网址': 最终网址 or 网址,
    }
    if 路径 is not None:
        结果['路径'] = 路径
    return 结果


def 发送网络请求(网址, 方法='GET', 参数=None, 头=None, 内容=None,
              超时=30, 校验证书=True):
    """发送一次 HTTP 请求，返回响应对象；网络错误也写进对象，不抛出。"""
    import socket
    import ssl
    import time
    from urllib.error import HTTPError, URLError
    from urllib.request import Request, urlopen

    网址 = str(网址)
    方法 = (str(方法) if not _是无(方法) else 'GET').upper() or 'GET'
    请求网址 = _拼接网址(网址, 参数)
    请求头 = _头字典(头)
    数据 = _请求体(内容, 请求头)
    开始 = time.monotonic()

    try:
        请求 = Request(请求网址, data=数据, headers=请求头, method=方法)
        with urlopen(请求, timeout=_超时值(超时),
                     context=_SSL上下文(校验证书)) as 响应:
            状态码 = getattr(响应, 'status', None) or 200
            原因 = getattr(响应, 'reason', '') or ''
            响应头 = dict(响应.headers.items()) if 响应.headers else {}
            原始 = 响应.read()
            大小 = len(原始)
            正文 = _解码(_解压(原始, 响应头), 响应头)
            最终 = 响应.geturl() or 请求网址
            return _响应(网址, 方法, 状态码, 原因, 响应头, 正文,
                         '', time.monotonic() - 开始, 最终, 大小)
    except HTTPError as 错误:
        try:
            响应头 = dict(错误.headers.items()) if 错误.headers else {}
            原始 = 错误.read()
            正文 = _解码(_解压(原始, 响应头), 响应头)
        except Exception:
            响应头, 原始, 正文 = {}, b'', ''
        说明 = f'HTTP {错误.code} {错误.reason}'.strip()
        return _响应(网址, 方法, 错误.code, str(错误.reason or ''), 响应头,
                     正文, 说明, time.monotonic() - 开始,
                     getattr(错误, 'url', '') or 请求网址, len(原始))
    except (URLError, TimeoutError, socket.timeout, ssl.SSLError,
            OSError) as 错误:
        return _响应(网址, 方法, 0, '', {}, '',
                     str(getattr(错误, 'reason', 错误)),
                     time.monotonic() - 开始, 请求网址)
    except Exception as 错误:
        return _响应(网址, 方法, 0, '', {}, '',
                     f'{type(错误).__name__}: {错误}',
                     time.monotonic() - 开始, 请求网址)


def 下载网络文件(网址, 路径, 头=None, 超时=60, 校验证书=True):
    """把网址的内容下载到路径；失败时保留原文件并返回带错误的响应对象。"""
    import os
    import socket
    import ssl
    import time
    from urllib.error import HTTPError, URLError
    from urllib.request import Request, urlopen

    网址 = str(网址)
    目标 = str(路径)
    临时 = 目标 + '.part'
    请求头 = _头字典(头)
    开始 = time.monotonic()

    try:
        请求 = Request(网址, headers=请求头, method='GET')
        with urlopen(请求, timeout=_超时值(超时),
                     context=_SSL上下文(校验证书)) as 响应:
            状态码 = getattr(响应, 'status', None) or 200
            原因 = getattr(响应, 'reason', '') or ''
            响应头 = dict(响应.headers.items()) if 响应.headers else {}
            最终 = 响应.geturl() or 网址
            总大小 = 0
            with open(临时, 'wb') as 文件:
                while True:
                    块 = 响应.read(65536)
                    if not 块:
                        break
                    文件.write(块)
                    总大小 += len(块)
            os.replace(临时, 目标)
            return _响应(网址, 'GET', 状态码, 原因, 响应头, '', '',
                         time.monotonic() - 开始, 最终, 总大小, 目标)
    except HTTPError as 错误:
        说明 = f'HTTP {错误.code} {错误.reason}'.strip()
        try:
            响应头 = dict(错误.headers.items()) if 错误.headers else {}
        except Exception:
            响应头 = {}
        return _响应(网址, 'GET', 错误.code, str(错误.reason or ''), 响应头,
                     '', 说明, time.monotonic() - 开始,
                     getattr(错误, 'url', '') or 网址, 0, 目标)
    except (URLError, TimeoutError, socket.timeout, ssl.SSLError,
            OSError) as 错误:
        return _响应(网址, 'GET', 0, '', {}, '',
                     str(getattr(错误, 'reason', 错误)),
                     time.monotonic() - 开始, 网址, 0, 目标)
    except Exception as 错误:
        return _响应(网址, 'GET', 0, '', {}, '',
                     f'{type(错误).__name__}: {错误}',
                     time.monotonic() - 开始, 网址, 0, 目标)
    finally:
        try:
            if os.path.exists(临时):
                os.remove(临时)
        except OSError:
            pass


__all__ = ['发送网络请求', '下载网络文件', '编码网络参数']
