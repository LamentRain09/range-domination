"""Regenerate and compare the exact outputs of the finite checks."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
import sys
import argparse
import os

HERE=Path(__file__).resolve().parent
REF={'trees':'counts.txt','cut':'cuts.txt','even':'even.txt'}

def command(argv, data=None):
    return sp.run(argv, input=data, cwd=HERE, text=True, stdout=sp.PIPE,
                  check=True).stdout

def verify_text(prog,file):
    out=command([sys.executable,prog+'.py'])
    if out.split()!=(HERE/file).read_text().split():
        raise ValueError('Output discrepancy in '+prog+'\n'+out)
    print(prog,'OK',flush=True)

def check_entry(folder,prog,line):
    k,m=line.split()[:2]
    if prog=='even':
        sin=command([sys.executable,'bounds.py',k+','+m])
        out=command([folder/prog],sin)
    else:
        out=command([folder/prog,k,m])
    if out.split()!=line.split():
        raise ValueError('Expected '+line+' but got '+out)
    return prog,int(k)

def main():
    if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
        raise RuntimeError('Turn off Python optimizations for this verification.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--jobs',type=int,default=1,help='maximum number of simultaneous table jobs')
    ap.add_argument('--quick',action='store_true',help='recompute only the first row of each table')
    ap.add_argument('--short', action='store_true',help='only rows needed with Appendix A. Run verify.py for all other checks.')
    ap.add_argument('--graphs',action='store_true',help='also do auxiliary exhaustive graph checks')
    opt=ap.parse_args()
    verify_text('audit','audit.txt')
    verify_text('local_checks','local.txt')
    verify_text('tail_checks','tail.txt')
    if opt.graphs:
        verify_text('check_split','split.log')
        verify_text('marktest','marks.log')
    with TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for prog in REF:
            if opt.short and prog=='trees':continue
            command([os.environ.get('CXX','g++'),'-O3','-std=c++17',prog+'.cpp',
                     '-lgmpxx','-lgmp','-o',folder/prog])
        tasks=[]
        for prog,ref in REF.items():
            rows=(HERE/ref).read_text().splitlines()
            for line in (rows[:1] if opt.quick else rows):
                if opt.short:
                    k=int(line.split()[0])
                    if prog=='trees' or (prog=='cut' and k>13) or (prog=='even' and k>=20):
                        continue
                tasks.append((folder,prog,line))
        with ThreadPoolExecutor(max_workers=opt.jobs) as pool:
            futures=[pool.submit(check_entry,*t) for t in tasks]
            for j,fut in enumerate(as_completed(futures),1):
                prog,k=fut.result()
                print(f'{j}/{len(tasks)}  {prog}  k={k} OK',flush=True)
    print('Quick check complete (only one row per table).' if opt.quick else
          'Regenerated the 14 rows needed with Appendix A.' if opt.short else
          'Every row of all three tables was regenerated and matched.')
if __name__=='__main__':main()
