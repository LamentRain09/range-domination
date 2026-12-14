"""Compile the manuscript using the Typst Python package, from any directory."""
from pathlib import Path
import typst

ROOT = Path(__file__).resolve().parent


def main():
    pdf, warnings = typst.compile_with_warnings(
        str(ROOT / 'paper' / 'main.typ'), root=str(ROOT))
    if warnings:
        for warning in warnings:
            print(warning.diagnostic)
        raise SystemExit('Resolve the warnings above before replacing the PDF.')
    path = ROOT / 'BHM-range.pdf'
    path.write_bytes(pdf)
    print(f'Built {path.name}, {len(pdf):,} bytes')


if __name__ == '__main__':
    main()
