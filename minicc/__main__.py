import argparse
import re
from pathlib import Path


def compile_c(source: str) -> str:
    match = re.fullmatch(
        r"\s*int\s+main\s*\(\s*void\s*\)\s*\{\s*"
        r"return\s+(0|[1-9][0-9]{0,9})\s*;\s*\}\s*",
        source, re.ASCII,
    )
    if not match:
        raise ValueError("expected: int main(void) { return DECIMAL; }")
    value = int(match[1])
    if value > 2147483647:
        raise ValueError("integer exceeds INT_MAX")
    return f".text\n.globl main\nmain:\n    movl ${value}, %eax\n    ret\n"


def main():
    parser = argparse.ArgumentParser(description="Emit MinGW x64 assembly")
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.o.suffix != ".s" or args.source.resolve() == args.o.resolve():
            parser.error("use a separate .s output file")
        assembly = compile_c(args.source.read_text(encoding="utf-8-sig"))
        args.o.parent.mkdir(parents=True, exist_ok=True)
        args.o.write_text(assembly, encoding="ascii")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
