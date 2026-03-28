#!/usr/bin/env python3
"""watchdog_simple - Watch files for changes and run commands."""
import sys, os, time, subprocess, pathlib, hashlib

def hash_file(p):
    try: return hashlib.md5(p.read_bytes()).hexdigest()
    except: return None

def watch(directory, patterns, cmd, interval=1.0):
    root = pathlib.Path(directory)
    state = {}
    # Initial scan
    for p in root.rglob('*'):
        if not p.is_file(): continue
        if patterns and not any(p.match(pat) for pat in patterns): continue
        state[str(p)] = hash_file(p)
    print(f"Watching {len(state)} files in {root} (every {interval}s)")
    print(f"Command: {cmd}\n")
    while True:
        time.sleep(interval)
        changed = []
        current = {}
        for p in root.rglob('*'):
            if not p.is_file(): continue
            if patterns and not any(p.match(pat) for pat in patterns): continue
            h = hash_file(p)
            current[str(p)] = h
            if str(p) not in state:
                changed.append(('NEW', str(p)))
            elif state[str(p)] != h:
                changed.append(('MOD', str(p)))
        for old in state:
            if old not in current:
                changed.append(('DEL', old))
        state = current
        if changed:
            ts = time.strftime('%H:%M:%S')
            for typ, path in changed:
                print(f"[{ts}] {typ}: {path}")
            if cmd:
                print(f"[{ts}] Running: {cmd}")
                subprocess.run(cmd, shell=True)
                print()

def main():
    args = sys.argv[1:]
    if not args or '-h' in args:
        print("Usage: watchdog_simple.py DIR [--ext .py .js] [--interval 2] -- COMMAND"); return
    directory = args[0]
    interval = float(args[args.index('--interval')+1]) if '--interval' in args else 1.0
    patterns = []
    if '--ext' in args:
        i = args.index('--ext') + 1
        while i < len(args) and args[i].startswith('.'):
            patterns.append(f'*{args[i]}'); i += 1
    cmd = ' '.join(args[args.index('--')+1:]) if '--' in args else ''
    watch(directory, patterns, cmd, interval)

if __name__ == '__main__': main()
