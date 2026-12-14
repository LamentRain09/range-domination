"""Optional independent SMT solver for each exported formula."""
import cvc5
from pathlib import Path
import sys
def validate(file):
    tm=cvc5.TermManager();s=cvc5.Solver(tm)
    parser=cvc5.InputParser(s)
    parser.setFileInput(cvc5.InputLanguage.SMT_LIB_2_6,str(file))
    sm=parser.getSymbolManager()
    results=[]
    while True:
        op=parser.nextCommand()
        if op.isNull():break
        v=op.invoke(s,sm).strip()
        if v:results.append(v)
    print(file.name,*results,flush=True)
    if results!=['unsat']:raise RuntimeError(file.name)
if __name__=='__main__':
    for file in sorted(Path('SMT').glob('*.smt2')) if len(sys.argv)==1 else map(Path,sys.argv[1:]):
        validate(file)
