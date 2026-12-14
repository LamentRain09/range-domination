"""Exact checks for the paper. No downloads or permanent build products."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent / 'checks'
ODD = BASE / 'odd'
SHORT = BASE / 'short'
FINITE = BASE / 'finite'


def python(cwd, script, *args):
    return subprocess.check_output(
        [sys.executable, '-B', str(script), *map(str, args)], cwd=cwd, text=True)


def check_text(test):
    folder, script, expected = test
    result = python(folder, script)
    if result.split() != (folder/expected).read_text(encoding='utf-8').split():
        raise ValueError(f'Unexpected output of {script}:\n{result}')
    return script + ' OK\n' + result.strip()


def solve(task):
    script, file = task
    result = python(ODD, script, file)
    if result.split() != [file.name, 'unsat']:
        raise ValueError(f'{script}: {result}')
    return script + ' ' + result.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--jobs', default=2, type=int, help='maximum concurrent worker processes')
    ap.add_argument('--solvers', action='store_true', help='also export 17 problems and run Z3 and cvc5')
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--full', action='store_true', help='also recompile and recompute every row of all three tables')
    mode.add_argument('--python-only', action='store_true', help='omit C++ recomputation and auxiliary graph enumeration')
    args = ap.parse_args()
    if args.jobs < 1:
        ap.error('--jobs must be positive')
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise SystemExit('Please enable assertions and unset PYTHONOPTIMIZE.')
    tests = [(ODD, p+'.py', p+'.log') for p in ('cones', 'endpoint', 'narrow', 'direct')]
    tests += [(SHORT, 'check_odd.py', 'odd.log'), (SHORT, 'check_even.py', 'even.log')]
    if args.python_only:
        tests += [(FINITE, p+'.py', f) for p,f in [('audit','audit.txt'),('local_checks','local.txt')]]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for message in pool.map(check_text, tests):
            print(message, flush=True)
        if args.solvers:
            with TemporaryDirectory() as tmp:
                python(tmp, ODD / 'export_checks.py')
                files = sorted((Path(tmp)/'SMT').glob('*.smt2'))
                if len(files) != 17 or [f.name for f in files] != sorted(f.name for f in (ODD/'SMT').glob('*.smt2')):
                    raise ValueError('Expected 17 problems matching the list in checks/odd/SMT')
                for f in files:
                    if f.read_bytes() != (ODD/'SMT'/f.name).read_bytes():
                        raise ValueError(f'Different SMT export in {f.name}. Check the z3-solver version.')
                for message in pool.map(solve, [(p,f) for f in files for p in ('z3_check.py','second.py')]):
                    print(message, flush=True)
    if args.python_only:
        print('Python checks passed. The finite C++ tables have NOT been regenerated.')
        return
    flags = [] if args.full else ['--short']
    subprocess.run([sys.executable,'-B','reproduce.py','--graphs','--jobs',str(args.jobs),*flags],
                   cwd=FINITE, check=True)
    print('All selected checks passed. Mode:', 'full' if args.full else 'short + Appendix A')


if __name__=='__main__':
    main()
