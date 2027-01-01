import sys

from cintra import run_code


def main(argv=None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if len(arguments) > 1:
        print("Usage: cintra [source.cintra]", file=sys.stderr)
        return 2

    source_file = arguments[0] if arguments else input("Enter file name: ")
    return run_code(source_file)


if __name__ == "__main__":
    raise SystemExit(main())