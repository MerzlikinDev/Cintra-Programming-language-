# Cintra GPL python interpreter
# I had known that my language interpreter - transpiler (13.10.2026)
import importlib
import sys
import warnings as _warnings
from pathlib import Path
stack = {}
skip = 0 
taken = 0
is_module = False
if_last = False
is_python = False


class _CintraReference:
    def __init__(self, name: str):
        self.name = name

    def __repr__(self):
        return f"CintraReference({self.name!r})"


def _cintra_address(name: str):
    return _CintraReference(name)


def _cintra_deref(reference):
    while isinstance(reference, _CintraReference):
        reference = stack[reference.name]
    return reference


def _cintra_set(reference, value):
    if not isinstance(reference, _CintraReference):
        raise TypeError("dereference target is not a Cintra reference")
    stack[reference.name] = value
    return value


def _cintra_compound_set(reference, operator: str, value):
    current = _cintra_deref(reference)
    operations = {
        "=": value,
        "+=": current + value,
        "-=": current - value,
        "*=": current * value,
        "/=": current / value,
        "//=": current // value,
        "%=": current % value,
        "**=": current ** value,
    }
    return _cintra_set(reference, operations[operator])

# goal : make something that can parse line without split, cuz now "i=1" != "i = 1" (i will fix it mb) FIXED

def better_than_split(line: str) -> list[str]:
    char = 0
    result = []
    operators = ("==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "//",
                 "%=", "**=", "&&", "||")
    while char < len(line):
        if line[char].isspace():
            char += 1
            continue
        if char + 1 < len(line) and line[char:char + 2] == "//":
            break
        if line[char] in ('"', "'"):
            quote = line[char]
            token = quote
            char += 1
            while char < len(line):
                token += line[char]
                if line[char] == "\\" and char + 1 < len(line):
                    char += 1
                    token += line[char]
                elif line[char] == quote:
                    char += 1
                    break
                char += 1
            result.append(token)
            continue
        if char + 1 < len(line) and line[char:char + 2] in operators:
            result.append(line[char:char + 2])
            char += 2
            continue
        if line[char].isalpha() or line[char] == "_":
            start = char
            char += 1
            while char < len(line) and (line[char].isalnum() or line[char] == "_"):
                char += 1
            result.append(line[start:char])
            continue
        if line[char].isdigit():
            start = char
            char += 1
            if char < len(line) and line[char] == ".":
                char += 1
                while char < len(line) and line[char].isdigit():
                    char += 1
            else:
                while char < len(line) and line[char].isdigit():
                    char += 1
            result.append(line[start:char])
            continue
        result.append(line[char])
        char += 1
    return result


def _transform_expression(tokens: list[str]) -> str:
    result = []
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token == "&&":
            result.append("and")
            i += 1
            continue
        if token == "||":
            result.append("or")
            i += 1
            continue
        if token == "&" and i + 1 < len(tokens) and tokens[i + 1] == "&":
            result.append("and")
            i += 2
            continue
        if token == "|" and i + 1 < len(tokens) and tokens[i + 1] == "|":
            result.append("or")
            i += 2
            continue
        if token == "&" and i + 1 < len(tokens):
            name = tokens[i + 1].strip()
            if name and (name[0].isalpha() or name[0] == "_"):
                result.append(f'_cintra_address("{name}")')
                i += 2
                continue

        if token == "*":
            previous = tokens[i - 1] if i > 0 else None
            dereference = previous is None or previous in (
                "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||",
                "+", "-", "*", "/", "//", "%", "**", "(", "[", "{",
                ",", ":",
            )
            if dereference and i + 1 < len(tokens):
                name = tokens[i + 1].strip()
                if name and (name[0].isalpha() or name[0] == "_"):
                    result.append(f"_cintra_deref({name})")
                    i += 2
                    continue

        result.append(token)
        i += 1

    expr = " ".join(result).replace("& &", "and").replace("&", "")
    return expr


def _is_dereference_assignment(tokens: list[str]) -> tuple[bool, str, str, list[str]] | tuple[bool, None, None, list[str]]:
    if len(tokens) >= 3 and tokens[0] == "*" and tokens[2] in (
        "=", "+=", "-=", "*=", "/=", "//=", "%=", "**="
    ):
        name = tokens[1]
        operator = tokens[2]
        return True, name, operator, tokens[3:]
    return False, None, None, tokens


def _cintra_input(name: str):
    value = input()
    if name in stack:
        try:
            return type(stack[name])(value)
        except Exception:
            return value
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value


def translate_block(lines: list, in_class: bool = False) -> str:
    result = []
    indent = 0
    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.strip().rstrip(";").rstrip()
        if not line or line.startswith("//"):
            i += 1
            continue
        tokens = better_than_split(line)
        tokens = [i for i in tokens if i != ";"]
        if not tokens:
            i += 1
            continue
        kw = tokens[0]

        dereference_assignment, pointer_name, pointer_operator, pointer_rest = _is_dereference_assignment(tokens)
        if dereference_assignment:
            value = _transform_expression(pointer_rest)
            if pointer_operator == "=":
                result.append(
                    "    " * indent
                    + f"_cintra_set({pointer_name}, {value})"
                )
            else:
                result.append(
                    "    " * indent
                    + f'_cintra_compound_set({pointer_name}, "{pointer_operator}", {value})'
                )
            i += 1
            continue

        if kw in ("if", "если"):
            cond = _transform_expression(tokens[1:]).rstrip(":").rstrip("then").replace("||", "or")
            result.append("    " * indent + f"if {cond}:")
            indent += 1

        elif (
            kw in ("elif", "вдругомслучае")
            or tokens[:3] == ["в", "другом", "случае"]
        ):
            if kw in ("elif", "вдругомслучае"):
                condition_tokens = tokens[1:]
            else:
                condition_tokens = tokens[3:]
            cond = _transform_expression(condition_tokens).rstrip(":")
            indent -= 1
            result.append("    " * indent + f"elif {cond}:")
            indent += 1

        elif kw.rstrip(":") in ("else", "иначе"):
            indent -= 1
            result.append("    " * indent + "else:")
            indent += 1

        elif kw in ("endif", "конецесли"):
            indent -= 1

        elif kw in ("while", "пока"):
            cond = _transform_expression(tokens[1:]).rstrip(":").replace("||", "or")
            result.append("    " * indent + f"while {cond}:")
            indent += 1

        elif kw in ("whileend", "покаконец"):
            indent -= 1
        elif kw in ("try", "попробуй"):
            result.append("    " * indent +  "try:")
            indent += 1
        elif kw in ("except", "ошибка"):
            indent-=1
            if len(" ".join(tokens).rstrip(":").split()) >= 2:
                result.append("    " * indent + "except" +" " + " ".join(tokens[1:]).rstrip(":") + ":")
            else:
                result.append("    " * indent + "except:")
            indent+=1
        elif kw.rstrip(":") in ("finally", "наконец"):
            indent -= 1
            result.append("    " * indent + "finally:")
            indent += 1
        elif kw in ("endtry", "конецпробы"):
            indent -= 1
        elif kw in ("func", "функция"):
            header = " ".join(tokens[1:]).rstrip(":").strip()
            if "(" in header:
                name = header.split("(")[0].strip()
                inner = header[header.index("(") + 1:header.rindex(")")]
                args = [a.strip() for a in inner.split(",") if a.strip()]
            else:
                parts = header.split()
                name = parts[0] if parts else ""
                args = parts[1:]
            body_lines = []
            depth = 0
            j = i + 1
            while j < len(lines):
                t2 = better_than_split(lines[j].strip().rstrip(";").rstrip())
                if t2:
                    if t2[0] in ("func", "функция"):
                        depth += 1
                    elif t2[0] in ("funcend", "конецфункции"):
                        if depth == 0:
                            break
                        depth -= 1
                body_lines.append(lines[j])
                j += 1

            if in_class and not (args and args[0] == "self"):
                all_args = ["self"] + args
            else:
                all_args = args
            result.append("    " * indent + f'def {name}({", ".join(all_args)}):')
            indent += 1
            inner_code = translate_block(body_lines)
            if inner_code.strip():
                for bl in inner_code.splitlines():
                    result.append("    " * indent + bl)
            else:
                result.append("    " * indent + "pass")
            indent -= 1
            i = j

        elif kw in ("funcend", "конецфункции"):
            pass
        elif kw in ("struct", "class", "класс", "структура"):
            header = " ".join(tokens[1:]).rstrip(":").strip()
            parts = header.split()
            name = parts[0] if parts else ""
            parent = parts[1] if len(parts) > 1 else ""
            body_lines = []
            depth = 0
            j = i + 1
            end_kws = ("structend", "classend", "конецструктуры", "конецкласса")
            while j < len(lines):
                t2 = better_than_split(lines[j].strip().rstrip(";").rstrip())
                if t2:
                    if t2[0] in ("struct", "class", "класс", "структура"):
                        depth += 1
                    elif t2[0] in end_kws:
                        if depth == 0:
                            break
                        depth -= 1
                body_lines.append(lines[j])
                j += 1

            base = f"({parent})" if parent else ""
            result.append("    " * indent + f"class {name}{base}:")
            indent += 1
            inner_code = translate_block(body_lines, in_class=True)
            if inner_code.strip():
                for bl in inner_code.splitlines():
                    result.append("    " * indent + bl)
            else:
                result.append("    " * indent + "pass")
            indent -= 1
            i = j

        elif kw in ("structend", "classend", "конецструктуры", "конецкласса"):
            pass

        elif kw in ("out", "вывести"):
            rest = tokens[1:]
            if rest and rest[0] in ("call", "вызвать"):
                expr = f'{rest[1]}({_transform_expression(rest[2:])})'
            else:
                expr = _transform_expression(rest)
            result.append("    " * indent + f"print({expr})")

        elif kw in ("in", "ввести"):
            name = tokens[1]
            result.append("    " * indent + f'{name} = _cintra_input("{name}")')

        elif kw in ("out_type", "вывести_тип"):
            expr = _transform_expression(tokens[1:])
            result.append("    " * indent + f"print(type({expr}))")

        elif kw in ("call", "вызвать"):
            name = tokens[1]
            args = ", ".join(
                _transform_expression([token])
                for token in tokens[2:]
                if token not in (";", ",")
            )
            result.append("    " * indent + f"{name}({args})")

        elif kw in ("return", "вернуть"):
            rest = tokens[1:]
            if rest and rest[0] in ("call", "вызвать"):
                expr = f'{rest[1]}({_transform_expression(rest[2:])})'
            else:
                expr = _transform_expression(rest)
            result.append("    " * indent + f"return {expr}")

        elif kw in ("var", "let", "переменная"):
            name = tokens[1]
            # tokens[2] is "="
            rest = tokens[3:]
            if rest and rest[0] in ("call", "вызвать"):
                value = f'{rest[1]}({_transform_expression(rest[2:])})'
            else:
                value = _transform_expression(rest)
            result.append("    " * indent + f"{name} = {value}")

        elif kw in ("push", "добавить"):
            name = tokens[1]
            rest = tokens[2:]
            if rest and rest[0] in ("call", "вызвать"):
                value = f'{rest[1]}({_transform_expression(rest[2:])})'
            else:
                value = _transform_expression(rest)
            result.append("    " * indent + f"{name}.append({value})")
        elif kw in ("delete", "удалить"):
            index = _transform_expression(tokens[2:])
            result.append("    " * indent + f"del {tokens[1]}[{index}]")
        elif kw in ("clear", "очистить"):
            result.append("    " * indent + f'{tokens[1]} = []')
        elif kw in ("continue", "продолжить"):
            result.append("    " * indent + f'continue')
        elif kw in ("break", "выйти"):
            result.append("    " * indent + f'break')
        elif kw in ("for", "для"):
            iterable = _transform_expression(tokens[3:])
            result.append("    " * indent + f'for {tokens[1]} in {iterable}:')
            indent += 1
        elif kw in ("forend", "конецдля"):
            indent-=1
        elif kw in ("lambda", "лямбда"):
            all_string = " ".join(tokens[1:])
            if ":" not in all_string:
                result.append("    " * indent + f"# bad lambda: {all_string}")
            else:
                head, expr = all_string.split(":", 1)
                parts = head.split()
                lname = parts[0] if parts else "_lambda"
                largs = parts[1:] if len(parts) > 1 else []
                expr = expr.strip()
                if not expr.startswith("return"):
                    expr = "return " + expr
                expr_tokens = better_than_split(expr)
                expr = _transform_expression(expr_tokens)
                if not expr.startswith("return "):
                    expr = "return " + expr
                else:
                    expr = expr
                result.append("    " * indent + f"def {lname}({', '.join(largs)}): {expr}")

        elif kw in ("include", "подключить"):
            result.append("    " * indent + f"import {tokens[1]}")

        elif kw in ("lib", "библиотека"):
            path = tokens[1]
            if path == "stdlib":
                candidates = (
                    Path(__file__).resolve().with_name("stdlib"),
                    Path.cwd() / "interpreter" / "stdlib",
                    Path.cwd() / "stdlib",
                    Path(sys.prefix) / "share" / "cintra" / "stdlib",
                )
                path = next(
                    (candidate for candidate in candidates if candidate.is_file()),
                    "stdlib",
                )
            with open(path, encoding="utf-8") as f:
                included = translate_block(f.readlines())
            for il in included.splitlines():
                result.append("    " * indent + il)
            result.append("    " * indent + 'print("module on cintra included")')
        elif kw in ("pythonblock", "блокпитона"):
            j = i + 1
            while j < len(lines):
                t = better_than_split(lines[j].strip())
                if t and t[0] in ("pythonend", "конецпитона"):
                    break
                result.append("    " * indent + lines[j].rstrip())
                j += 1
            i = j

        elif kw in ("pythonend", "конецпитона"):
            pass
        else:
            result.append("    " * indent + _transform_expression(tokens))

        i += 1

    return "\n".join(result)


def run_code(file_name: str = "to_compile", to_file=True) -> int:
    global stack

    stack["_cintra_input"] = _cintra_input
    stack["_cintra_address"] = _cintra_address
    stack["_cintra_deref"] = _cintra_deref
    stack["_cintra_set"] = _cintra_set
    stack["_cintra_compound_set"] = _cintra_compound_set
    config = {
        "general": {"encoding": "utf-8", "warnings": "normal"},
        "compile": {"emit_python": "false"},
        "debug": {"print_python": "false", "print_stack": "false"},
    }
    category_of_rule = None
    config_candidates = (
        Path(__file__).with_name("cintra.conf"),
        Path.cwd() / "interpreter" / "cintra.conf",
        Path.cwd() / "cintra.conf",
        Path(sys.prefix) / "share" / "cintra" / "cintra.conf",
    )
    config_path = next(
        (candidate for candidate in config_candidates if candidate.is_file()), None
    )
    if config_path is None:
        searched = ", ".join(str(candidate) for candidate in config_candidates)
        raise FileNotFoundError(f"Could not find cintra.conf; searched: {searched}")
    with config_path.open(encoding="utf-8") as rules:
        for line_number, raw_line in enumerate(rules, start=1):
            line = raw_line.strip()
            if not line or line.startswith(("#", "//")):
                continue
            if line.startswith("[") and line.endswith("]"):
                category_of_rule = line[1:-1].strip()
                if category_of_rule not in config:
                    raise ValueError(
                        f"Unknown cintra.conf section on line {line_number}: {line}"
                    )
                continue
            if category_of_rule is None:
                raise ValueError(
                    f"Setting outside a section in cintra.conf on line {line_number}"
                )
            key, separator, value = line.partition("=")
            if not separator:
                raise ValueError(
                    f"Expected 'key = value' in cintra.conf on line {line_number}"
                )
            key = key.strip()
            value = value.strip()
            if key not in config[category_of_rule]:
                raise ValueError(
                    f"Unknown cintra.conf setting on line {line_number}: {key}"
                )
            if not value:
                raise ValueError(
                    f"Missing value for {key} in cintra.conf on line {line_number}"
                )
            config[category_of_rule][key] = value

    general = config["general"]
    compile_options = config["compile"]
    debug = config["debug"]

    boolean_settings = {
        "emit_python": compile_options,
        "print_python": debug,
        "print_stack": debug,
    }
    for setting, section in boolean_settings.items():
        value = section[setting].lower()
        if value not in ("true", "false"):
            raise ValueError(f"{setting} must be true or false in cintra.conf")
        section[setting] = value == "true"

    warning_policy = general["warnings"].lower()
    if warning_policy not in ("none", "normal", "strict"):
        raise ValueError("warnings must be none, normal, or strict in cintra.conf")
    if file_name == "repl":
        print("Cintra REPL. Type exit or Ctrl-D to quit.")
        while True:
            try:
                line = input(">>> ")
            except EOFError:
                print()
                return 0
            except KeyboardInterrupt:
                print("\nKeyboardInterrupt")
                continue
            if line.strip() in ("exit", "quit"):
                return 0
            if not line.strip():
                continue
            try:
                with _warnings.catch_warnings():
                    if warning_policy == "none":
                        _warnings.simplefilter("ignore")
                    elif warning_policy == "strict":
                        _warnings.simplefilter("error")
                    else:
                        _warnings.simplefilter("default")
                    exec(translate_block([line]), stack)
            except Exception as e:
                print(f"ERROR: {e}")
                if debug["print_stack"]:
                    print(stack)
    with open(file_name, encoding=general["encoding"]) as f:
        lines = f.readlines()
    code = translate_block(lines)
    if debug["print_python"]:
        print(code)
    if to_file and compile_options["emit_python"]:
        with open(file_name + ".py", "w", encoding=general["encoding"]) as out:
            out.write(code)
    try:
        with _warnings.catch_warnings():
            if warning_policy == "none":
                _warnings.simplefilter("ignore")
            elif warning_policy == "strict":
                _warnings.simplefilter("error")
            else:
                _warnings.simplefilter("default")
            exec(code, stack)
    except Exception as e:
        print(f"ERROR: {e}")
        if debug["print_stack"]:
            print(stack)
        return 1
    if debug["print_stack"]:
        print(stack)
    print("Program have been done with exit code 0.")
    return 0

