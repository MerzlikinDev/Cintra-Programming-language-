import builtins
import runpy
import sys
from pathlib import Path


def main(argv=None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) > 1:
        print("Usage: cintra [source.cintra]", file=sys.stderr)
        return 2

    source_file = arguments[0] if arguments else None
    interpreter_path = Path(__file__).with_name("cintra.py")
    original_input = builtins.input

    if source_file is not None:
        def input_source(prompt=""):
            builtins.input = original_input
            print(prompt, end="", flush=True)
            return source_file

        builtins.input = input_source

    try:
        runpy.run_path(str(interpreter_path), run_name="__main__")
    finally:
        builtins.input = original_input
    return 0