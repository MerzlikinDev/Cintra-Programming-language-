import builtins
import io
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
    original_open = builtins.open
    original_input = builtins.input

    def open_with_config(path, *args, **kwargs):
        try:
            is_config = Path(path) == Path("interpreter/cintra.conf")
        except TypeError:
            is_config = False
        if is_config:
            candidates = (
                Path.cwd() / "interpreter" / "cintra.conf",
                Path.cwd() / "cintra.conf",
                Path(sys.prefix) / "share" / "cintra" / "cintra.conf",
            )
            config_path = next(
                (candidate for candidate in candidates if candidate.is_file()), None
            )
            if config_path is None:
                return io.StringIO("")
            return original_open(config_path, *args, **kwargs)
        return original_open(path, *args, **kwargs)

    builtins.open = open_with_config
    if source_file is not None:
        def input_source(prompt=""):
            builtins.input = original_input
            print(prompt, end="", flush=True)
            return source_file

        builtins.input = input_source

    try:
        runpy.run_path(str(interpreter_path), run_name="__main__")
    finally:
        builtins.open = original_open
        builtins.input = original_input
    return 0