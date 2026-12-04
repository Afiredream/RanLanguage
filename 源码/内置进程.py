"""内置进程 —— 进程启动、等待、读取与结束的底层实现

语言层的「进程」模块（模块/进程.燃）把这里的函数包装成对外接口；
本文件只负责与 Python subprocess 打交道，出错时不抛异常，
而是把结果写进进程对象里，让语言代码自己判断。

进程对象是一个普通字典，字段：

    编号     进程号
    命令     命令行文本
    开始     启动时刻（秒，保留三位小数）
    结束     结束时刻，未结束时为空文本
    状态     运行中 / 已结束 / 超时 / 失败
    退出码   正常结束时的退出码；启动失败或超时为 None
    错误     启动失败或异常时的原因
    标准输出 已收集的标准输出
    标准错误 已收集的标准错误
    标准输入 用来继续写入的标准输入
    对象     subprocess.Popen 实例（供本文件内部使用）
"""

# 正在运行的进程：进程号 → 进程对象
# 语言层用进程号引用进程，因此需要一张表把两边对上。
_进程表 = {}


def _现在():
    import time
    return round(time.time(), 3)


def _没给(值) -> bool:
    """语言里的「无」传进来可能是 None、「无值」对象，也可能是它的文本 "None"。"""
    if 值 is None or 值.__class__.__name__ == '无值':
        return True
    return str(值) in ('None', '无')


def _有值(值) -> bool:
    """有没有给值：与「无」相对；空文本算给了值。"""
    return not _没给(值)


def _取超时(超时):
    """语言传进来的超时：没给时返回 None，给了就转成秒数。"""
    if _没给(超时):
        return None
    try:
        return float(超时)
    except (TypeError, ValueError):
        return None


def _编码(文本) -> bytes:
    """语言里的文本与数字都按 UTF-8 编码后写进管道。"""
    return str(文本).encode('utf-8')


def 执行进程(命令, 工作目录=None, 环境=None, 输入=None, 等待=False,
             超时=None, 标准输出=True, 标准错误=True) -> dict:
    """启动一个进程，返回进程对象。

    等待 为真时同步等待，最多等 超时 秒（超时为 None 表示一直等）。
    等待 为假时立即返回，进程在后台运行。
    """
    import subprocess

    超时 = _取超时(超时)
    进程 = {
        '编号': None,
        '命令': 命令 if isinstance(命令, str) else ' '.join(str(项) for 项 in 命令),
        '开始': _现在(),
        '结束': '',
        '状态': '运行中',
        '退出码': None,
        '错误': '',
        '标准输出': '',
        '标准错误': '',
        '标准输入': None,
        '对象': None,
    }
    # 语言里的「无」传到这里是它转成的 "None" 文本，要当成没给
    参数表 = {
        'cwd': str(工作目录) if not _没给(工作目录) else None,
        'env': dict(环境) if isinstance(环境, dict) and 环境 else None,
        # 输入按「给没给」判断：空文本也算给
        # 同步等待时总要接管道；后台进程只有给了输入才接管道
        'stdin': (subprocess.PIPE if not _没给(输入) or (等待 and _有值(等待))
                  else subprocess.DEVNULL),
        'stdout': subprocess.PIPE if 标准输出 else None,
        'stderr': subprocess.PIPE if 标准错误 else None,
    }
    try:
        if isinstance(命令, str):
            子进程 = subprocess.Popen(命令, shell=True, **参数表)
        else:
            子进程 = subprocess.Popen([str(项) for 项 in 命令], **参数表)
    except (OSError, ValueError) as 错误:
        进程['状态'] = '失败'
        进程['错误'] = str(错误)
        进程['结束'] = _现在()
        return 进程

    进程['对象'] = 子进程
    进程['编号'] = 子进程.pid
    进程['标准输入'] = 子进程.stdin
    _进程表[子进程.pid] = 进程

    # 同步等待：给了输入就起线程先写，避免输入很大时管道写满卡住
    if 等待:
        起线程 = None
        if not _没给(输入):
            import threading

            def 写输入():
                try:
                    子进程.stdin.write(_编码(输入))
                    子进程.stdin.close()
                except OSError:
                    pass

            起线程 = threading.Thread(target=写输入, daemon=True)
            起线程.start()
        elif 等待 and 子进程.stdin is not None:
            子进程.stdin.close()

        try:
            输出, 错误 = 子进程.communicate(timeout=超时)
        except subprocess.TimeoutExpired:
            子进程.kill()
            输出, 错误 = 子进程.communicate()
            进程['状态'] = '超时'
            进程['错误'] = f'等待超过 {超时} 秒，已强制结束'
        if 起线程 is not None:
            起线程.join()
        进程['标准输出'] = (输出 or b'').decode('utf-8', errors='replace')
        进程['标准错误'] = (错误 or b'').decode('utf-8', errors='replace')
        进程['标准输入'] = None
        _记录结束(进程)
        return 进程

    # 不等待：给了输入就直接写进去，输出留到之后「等待」或「刷新」时收集
    if not _没给(输入):
        try:
            子进程.stdin.write(_编码(输入))
            子进程.stdin.flush()
        except (BrokenPipeError, OSError, ValueError):
            pass
    return 进程


def _记录结束(进程) -> None:
    """进程已经结束时，补上结束时刻与退出码，并把状态从运行中改掉。"""
    子进程 = 进程.get('对象')
    if 进程['状态'] != '运行中' or 子进程 is None or 子进程.poll() is None:
        return
    进程['退出码'] = 子进程.returncode
    if not 进程.get('结束'):
        进程['结束'] = _现在()
    if 进程['状态'] == '运行中':
        进程['状态'] = '已结束'


def 取进程(编号) -> dict:
    """按进程号取表里的原始条目（带内部字段）；找不到返回 None。

    语言层拿到的进程对象是它的副本，内部字段会在副本里被删掉，
    所以内部操作一律按编号回到表里取，不要依赖调用方手里的副本。
    """
    try:
        return _进程表.get(int(编号))
    except (TypeError, ValueError):
        return None


def 等待进程(编号, 超时=None) -> dict:
    """等待进程结束，收集输出；超时则强制结束。返回进程对象。"""
    import subprocess

    超时 = _取超时(超时)
    进程 = 取进程(编号)
    if 进程 is None:
        return {'状态': '失败', '错误': f'找不到进程「{编号}」'}
    子进程 = 进程.get('对象')
    if 子进程 is None:
        return 进程
    if 子进程.poll() is None:
        if 进程.get('标准输入') is not None:
            # 不给输入时关掉标准输入，命令才不会一直等着读
            try:
                进程['标准输入'].close()
            except (OSError, ValueError):
                pass
            进程['标准输入'] = None
        try:
            输出, 错误 = 子进程.communicate(timeout=超时)
        except subprocess.TimeoutExpired:
            子进程.kill()
            输出, 错误 = 子进程.communicate()
            进程['状态'] = '超时'
            进程['错误'] = f'等待超过 {超时} 秒，已强制结束'
        进程['标准输出'] += (输出 or b'').decode('utf-8', errors='replace')
        进程['标准错误'] += (错误 or b'').decode('utf-8', errors='replace')
    _记录结束(进程)
    return 进程


def 写入进程(编号, 文本) -> bool:
    """向还在运行的标准输入写入文本并刷新。"""
    进程 = 取进程(编号)
    if 进程 is None:
        print(f'找不到进程「{编号}」')
        return False
    管道 = 进程.get('标准输入')
    if 管道 is None:
        # 启动时没要求写输入，就没有可写的管道
        return False
    try:
        管道.write(_编码(文本))
        管道.flush()
        return True
    except (BrokenPipeError, OSError, ValueError) as 错误:
        print(f'写入进程「{编号}」失败：{错误}')
        return False


def 关闭输入(编号) -> bool:
    """关闭进程的标准输入，让命令收到文件结束。"""
    进程 = 取进程(编号)
    if 进程 is None:
        return False
    管道 = 进程.get('标准输入')
    if 管道 is None:
        return True
    try:
        管道.close()
        进程['标准输入'] = None
        return True
    except (OSError, ValueError):
        return False


def 进程是否运行(编号) -> bool:
    进程 = 取进程(编号)
    if 进程 is None:
        return False
    _记录结束(进程)
    return 进程['状态'] == '运行中'


def 结束进程(编号, 信号=None) -> bool:
    """结束进程：给信号时按信号发，否则先礼貌结束，不行再强制结束。"""
    if _没给(信号):
        信号 = None
    进程 = 取进程(编号)
    if 进程 is None:
        return False
    子进程 = 进程.get('对象')
    if 子进程 is None:
        return False
    if 子进程.poll() is not None:
        _记录结束(进程)
        return True
    try:
        if 信号 is not None:
            子进程.send_signal(int(信号))
        else:
            子进程.terminate()
    except OSError as 错误:
        进程['错误'] = str(错误)
        return False
    try:
        子进程.wait(timeout=3)
    except Exception:
        try:
            子进程.kill()
        except OSError:
            pass
    _记录结束(进程)
    return True


def 强制结束进程(编号) -> bool:
    """直接强制结束进程（SIGKILL）。"""
    进程 = 取进程(编号)
    if 进程 is None or 进程.get('对象') is None:
        return False
    子进程 = 进程['对象']
    try:
        子进程.kill()
    except OSError:
        pass
    try:
        子进程.wait(timeout=3)
    except Exception:
        pass
    _记录结束(进程)
    return 进程['状态'] != '运行中'


def 刷新进程(编号) -> dict:
    """检查运行中的进程是否已经结束，并尽量收集已经产生的输出。"""
    进程 = 取进程(编号)
    if 进程 is None:
        return {'状态': '失败', '错误': f'找不到进程「{编号}」'}
    子进程 = 进程.get('对象')
    if 子进程 is None:
        return 进程
    if 子进程.poll() is None:
        return 进程
    # 已结束：把管道里剩下的输出读干
    try:
        输出, 错误 = 子进程.communicate()
        进程['标准输出'] += (输出 or b'').decode('utf-8', errors='replace')
        进程['标准错误'] += (错误 or b'').decode('utf-8', errors='replace')
    except (OSError, ValueError):
        pass
    _记录结束(进程)
    return 进程


def 列出进程() -> list:
    """返回全部仍在运行的进程对象。"""
    return [进程 for 进程 in _进程表.values() if 进程是否运行(进程['编号'])]


def 清理进程(编号) -> bool:
    """把已经结束的进程从登记表里删掉，释放句柄。"""
    进程 = 取进程(编号)
    if 进程 is None:
        return False
    if 进程是否运行(编号):
        return False
    _进程表.pop(进程['编号'], None)
    子进程 = 进程.get('对象')
    if 子进程 is not None:
        for 管道 in (子进程.stdin, 子进程.stdout, 子进程.stderr):
            try:
                if 管道 is not None:
                    管道.close()
            except (OSError, ValueError):
                pass
    return True


def 当前进程号() -> int:
    import os
    return os.getpid()
