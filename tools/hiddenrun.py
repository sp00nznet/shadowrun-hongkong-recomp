r"""hiddenrun.py - run the game on a private, invisible desktop, muted, and screenshot it.

    py -3 tools\hiddenrun.py --prefs "Harebrained Schemes\SRHK" --pref Settings.IsFullScreen=0 --pref Settings.ResolutionFullScreen=0 --secs 300 --shot 60 --out work\run -- game\steam-3.1.2\SRHK.exe -force-d3d11 -screen-width 1280 -screen-height 720

Nothing appears on the real screens and focus is never taken. The game gets
NR_MUTE=1 (netrecomp mutes its own audio session) and NR_INPUT (append commands
to that file while it runs: click X Y, key VK, wait MS, shot PATH). Screenshots
are taken by the game itself (`shot`): <out>_<T>.png for each --shot T, and
<out>_last.png every --every seconds. A GDI grab of a window on a hidden
desktop returns whatever is on the real screen, so it is never used.
--pref sets a PlayerPrefs int for the run (the games keep their own fullscreen
setting, and a hidden desktop can't go fullscreen) and puts the old value back.
The process tree is killed at --secs. Adapted from johnny-recomp's hiddenrun.py.
"""
import argparse, ctypes, ctypes.wintypes as W, os, subprocess, time, winreg

u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
u32.CreateDesktopW.restype = W.HANDLE


class STARTUPINFO(ctypes.Structure):
    _fields_ = [('cb', W.DWORD), ('lpReserved', W.LPWSTR), ('lpDesktop', W.LPWSTR), ('lpTitle', W.LPWSTR),
                ('x', W.DWORD), ('y', W.DWORD), ('cx', W.DWORD), ('cy', W.DWORD), ('cxc', W.DWORD),
                ('cyc', W.DWORD), ('fill', W.DWORD), ('dwFlags', W.DWORD), ('wShow', W.WORD),
                ('cb2', W.WORD), ('r2', ctypes.c_void_p), ('hIn', W.HANDLE), ('hOut', W.HANDLE), ('hErr', W.HANDLE)]


class PI(ctypes.Structure):
    _fields_ = [('hProcess', W.HANDLE), ('hThread', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]


def launch(cmd, desktop, logpath, env):
    import msvcrt
    log = open(logpath, 'w')
    h = msvcrt.get_osfhandle(log.fileno())
    os.set_handle_inheritable(h, True)
    si = STARTUPINFO(); si.cb = ctypes.sizeof(si); si.lpDesktop = desktop
    si.dwFlags = 0x100; si.hOut = si.hErr = h
    pi = PI()
    block = ctypes.create_unicode_buffer(''.join(f'{k}={v}\0' for k, v in env.items()) + '\0')
    if not k32.CreateProcessW(None, ctypes.create_unicode_buffer(subprocess.list2cmdline(cmd)), None, None, True,
                              0x400, block, os.path.dirname(cmd[0]), ctypes.byref(si), ctypes.byref(pi)):
        raise OSError(ctypes.GetLastError())
    return pi


def exit_code(pi):
    c = W.DWORD(); k32.GetExitCodeProcess(pi.hProcess, ctypes.byref(c))
    return None if c.value == 259 else c.value


def request(inp, png):
    with open(inp, 'a') as f:
        f.write('shot ' + os.path.abspath(png) + '\n')


def set_prefs(key, pairs):
    """Unity keeps PlayerPrefs as registry values named NAME_h<djb2-xor hash>."""
    def hashed(n):
        x = 5381
        for c in n.encode():
            x = ((x * 33) ^ c) & 0xFFFFFFFF
        return f'{n}_h{x}'
    k = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, 'Software\\' + key, 0, winreg.KEY_ALL_ACCESS)
    old = {}
    for kv in pairs:
        n, v = kv.split('=', 1); n = hashed(n)
        try:
            old[n] = winreg.QueryValueEx(k, n)[0]
        except OSError:
            old[n] = None
        winreg.SetValueEx(k, n, 0, winreg.REG_DWORD, int(v) & 0xFFFFFFFF)
    def restore():
        for n, v in old.items():
            if v is None:
                winreg.DeleteValue(k, n)
            else:
                winreg.SetValueEx(k, n, 0, winreg.REG_DWORD, v)
    return restore


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--secs', type=float, default=120)
    ap.add_argument('--every', type=float, default=0, help='save <out>_last.png this often (seconds)')
    ap.add_argument('--shot', type=float, action='append', default=[])
    ap.add_argument('--out', default='work/run')
    ap.add_argument('--input', help='NR_INPUT file, emptied at start (default <out>_input.txt); append to it while the game runs')
    ap.add_argument('--env', action='append', default=[], help='K=V for the game')
    ap.add_argument('--prefs', metavar='KEY', help=r'HKCU\Software\KEY, where the game keeps its PlayerPrefs')
    ap.add_argument('--pref', action='append', default=[], metavar='NAME=INT')
    ap.add_argument('cmd', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    cmd = a.cmd[1:] if a.cmd[:1] == ['--'] else a.cmd
    cmd[0] = os.path.abspath(cmd[0])
    inp = os.path.abspath(a.input or a.out + '_input.txt')
    open(inp, 'w').close()
    env = dict(os.environ, NR_MUTE='1', NR_INPUT=inp, NR_NO_STEAM='1',   # Steam API off: no Steam Cloud writes
               NR_DATA_DIR=os.path.abspath('work/userdata'))           # saves and per-user folders stay in work/
    env.update(kv.split('=', 1) for kv in a.env)
    restore = set_prefs(a.prefs, a.pref) if a.pref else None
    name = f'netrecomp_hidden_{os.getpid()}'   # unique per run
    desk = u32.CreateDesktopW(name, None, None, 0, 0x10000000, None)
    try:
        pi = launch(cmd, name, a.out + '.log', env)
        t0 = time.time(); last = 0; todo = sorted(a.shot)
        while time.time() - t0 < a.secs and exit_code(pi) is None:
            t = time.time() - t0
            if a.every and t - last >= a.every:
                last = t; request(inp, a.out + '_last.png')
            while todo and t >= todo[0]:
                p = f'{a.out}_{int(todo.pop(0))}.png'; request(inp, p); print(p, flush=True)
            time.sleep(0.2)
        c = exit_code(pi)
        print('exit', 'still running' if c is None else c, f'after {time.time() - t0:.1f}s', flush=True)
        subprocess.run(['taskkill', '/F', '/T', '/PID', str(pi.pid)], capture_output=True)
    finally:
        if restore:
            restore()
        u32.CloseDesktop(desk)


if __name__ == '__main__':
    main()
