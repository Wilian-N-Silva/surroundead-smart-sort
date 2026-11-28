"""Compara declarações refletidas em headers gerados pelo UE4SS."""

import argparse
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import re


DEFAULT_CLASSES = (
    "JSIContainer", "JSI_Slot", "JigsawItem_DataAsset", "BP_JigComponent",
    "BP_MainJigInventory", "BP_Inventory", "JigContextMenuComp",
    "JigContextMenuW", "JigContextMenuCanvas", "ContainerWindowWidget",
    "BP_InspectorCanvas", "S_SubContainerInfo", "S_ContainerSlots",
    "S_ReplicatedContainerInfo", "ContainerPickupsInfo", "RepItemInfo",
    "BP_JigMPComponentSave", "JigSDragOperation", "BP_PlayerCharacter",
)

OBSERVED = "[OBSERVADO]"
THIRD_PARTY = "[TERCEIROS]"
BLOCK = re.compile(r"(?:class|struct)\s+(\w+)(?:\s*:[^{;]+)?\s*(\{)?$")
TYPE_START = re.compile(
    r"(?:(?:class|struct|enum|const|volatile|static|virtual|inline|signed|unsigned|long)"
    r"\s+)*(?:[A-Za-z_]\w*)(?:::[A-Za-z_]\w*)*"
)
TYPE_SUFFIX = re.compile(r"(?:\s*(?:[*&]|\b(?:const|volatile)\b))*")
FIELD_SUFFIX = re.compile(r"(\s*(?:\[[^\]]+\])+|\s*:\s*\d+)$")
HEADER_NAME = re.compile(r"[A-Za-z_]\w*(?:\.hpp)?")


@dataclass
class Members:
    properties: dict[str, str] = field(default_factory=dict)
    functions: dict[str, set[str]] = field(default_factory=dict)


def declaration_parts(declaration):
    """Retira o tipo inicial sem dividir o nome do Blueprint em palavras."""
    match = TYPE_START.match(declaration)
    if not match:
        raise ValueError(f"tipo inicial não reconhecido em {declaration!r}")

    end = match.end()
    template_start = len(declaration) - len(declaration[end:].lstrip())
    if declaration[template_start:template_start + 1] == "<":
        depth = 0
        for end, character in enumerate(declaration[template_start:], template_start):
            if character == "<":
                depth += 1
            elif character == ">":
                depth -= 1
                if depth == 0:
                    end += 1
                    break
        else:
            raise ValueError(f"template incompleto em {declaration!r}")

    end = TYPE_SUFFIX.match(declaration, end).end()
    name_and_suffix = declaration[end:].strip()
    if not name_and_suffix:
        raise ValueError(f"nome ausente em {declaration!r}")

    member_type = " ".join(declaration[:end].split())
    member_type = re.sub(r"\s*([<>,*&])\s*", r"\1", member_type)
    return member_type.replace(",", ", "), name_and_suffix


def read_header(path):
    """Lê o formato do dump, com uma declaração de membro por linha."""
    blocks = {}
    pending_class = None
    current = None
    for number, raw_line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = raw_line.partition("//")[0].strip()
        if not line or line.startswith("#"):
            continue

        if current is None:
            if line == "{" and pending_class:
                name = pending_class
            else:
                match = BLOCK.fullmatch(line)
                pending_class = match.group(1) if match else None
                if not match or not match.group(2):
                    continue
                name = match.group(1)
            if name in blocks:
                raise ValueError(f"{path}:{number}: bloco duplicado {name}")
            current = blocks[name] = Members()
            pending_class = None
            continue

        if line == "};":
            current = None
            continue
        if line in ("public:", "protected:", "private:"):
            continue
        try:
            if not line.endswith(";"):
                raise ValueError(f"declaração fora do formato do dump: {line!r}")
            member_type, tail = declaration_parts(line[:-1])
            name, paren, parameters = tail.partition("(")
            name = name.rstrip()
            if paren:
                if not name or ")" not in parameters:
                    raise ValueError(f"função incompleta: {line!r}")
                signature = f"{member_type} {name}{paren}{parameters.rstrip()}"
                current.functions.setdefault(name, set()).add(signature)
            else:
                suffix = FIELD_SUFFIX.search(name)
                if suffix:
                    member_type += re.sub(r"\s+", "", suffix.group())
                    name = name[:suffix.start()].rstrip()
                if name in current.properties:
                    raise ValueError(f"propriedade duplicada: {name}")
                current.properties[name] = member_type
        except ValueError as error:
            raise ValueError(f"{path}:{number}: {error}") from error

    if current is not None:
        raise ValueError(f"{path}: classe ou struct sem fechamento")
    if not blocks:
        raise ValueError(f"{path}: nenhuma classe ou struct reconhecida")
    return blocks


def read_selection(values):
    if values is None:
        return DEFAULT_CLASSES
    if len(values) == 1 and Path(values[0]).is_file():
        contents = Path(values[0]).read_text(encoding="utf-8-sig")
        values = [line.partition("#")[0] for line in contents.splitlines()]
    names = re.split(r"[\s,]+", " ".join(values).strip())
    if any(not HEADER_NAME.fullmatch(name) for name in names):
        raise ValueError("--classes aceita nomes de headers ou um arquivo de lista existente")
    return tuple(dict.fromkeys(name.removesuffix(".hpp") for name in names))

def code(value):
    return f"`{value}`"


def member_differences(local, sdo):
    for name in sorted(local.properties.keys() | sdo.properties.keys()):
        local_type = local.properties.get(name)
        sdo_type = sdo.properties.get(name)
        if local_type == sdo_type:
            continue
        label = f"Propriedade {code(name)}"
        if sdo_type is None:
            yield f"- {OBSERVED} {label} adicionada · {code(local_type)}"
        elif local_type is None:
            yield f"- {THIRD_PARTY} {label} removida do comparativo local · {code(sdo_type)}"
        else:
            yield (
                f"- {label} com tipo alterado · "
                f"{THIRD_PARTY} SDO {code(sdo_type)} → {OBSERVED} local {code(local_type)}"
            )

    for name in sorted(local.functions.keys() | sdo.functions.keys()):
        local_signatures = local.functions.get(name, set())
        sdo_signatures = sdo.functions.get(name, set())
        added = local_signatures - sdo_signatures
        removed = sdo_signatures - local_signatures
        if len(added) == len(removed) == 1:
            yield (
                f"- Função {code(name)} com assinatura alterada · "
                f"{THIRD_PARTY} SDO {code(next(iter(removed)))} → "
                f"{OBSERVED} local {code(next(iter(added)))}"
            )
        else:
            for signature in sorted(added):
                yield f"- {OBSERVED} Função adicionada · {code(signature)}"
            for signature in sorted(removed):
                yield f"- {THIRD_PARTY} Função removida do comparativo local · {code(signature)}"


def compare_header(local_path, sdo_path):
    yield f"## {local_path.name}"
    yield ""
    local_exists = local_path.is_file()
    sdo_exists = sdo_path.is_file()
    if not local_exists and not sdo_exists:
        yield "Arquivo ausente nos dois dumps."
        yield ""
        return
    if not local_exists:
        yield f"{THIRD_PARTY} Arquivo ausente no dump local. Presente no SDO."
        yield ""
    if not sdo_exists:
        yield f"{OBSERVED} Arquivo ausente no SDO. Presente no dump local."
        yield ""

    local = read_header(local_path) if local_exists else {}
    sdo = read_header(sdo_path) if sdo_exists else {}
    for name in sorted(local.keys() | sdo.keys()):
        yield f"### {code(name)}"
        yield ""
        if name not in local:
            yield f"{THIRD_PARTY} Classe/struct ausente no dump local."
            yield ""
        if name not in sdo:
            yield f"{OBSERVED} Classe/struct ausente no SDO."
            yield ""
        differences = list(member_differences(local.get(name, Members()), sdo.get(name, Members())))
        if differences:
            yield from differences
        elif name in local and name in sdo:
            yield f"{OBSERVED} Mesmas propriedades e funções nos dois dumps."
        yield ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dir_nosso", type=Path, help="Pasta CXXHeaderDump local")
    parser.add_argument("dir_sdo", type=Path, help="Pasta CXXHeaderDump de referência do SDO")
    parser.add_argument(
        "--classes", nargs="+", metavar="LISTA_OU_ARQUIVO",
        help="Nomes com ou sem .hpp, separados por espaços ou vírgulas, ou arquivo UTF-8 "
             "com a lista (aceita comentários com #). Padrão: 19 headers do inventário.",
    )
    parser.add_argument("--out", required=True, type=Path, help="Arquivo Markdown a gravar")
    args = parser.parse_args()

    try:
        local_dir = args.dir_nosso.resolve()
        sdo_dir = args.dir_sdo.resolve()
        for directory in (local_dir, sdo_dir):
            if not directory.is_dir():
                raise ValueError(f"pasta de dump não encontrada: {directory}")

        date = datetime.now().astimezone().isoformat(timespec="seconds")
        report = [
            "# Comparação de headers do inventário",
            "",
            f"- Dump local: {code(local_dir)}",
            f"- Dump SDO: {code(sdo_dir)}",
            f"- Data da comparação: {code(date)}",
            "",
            f"- {OBSERVED} Declaração presente no dump fornecido como local.",
            f"- {THIRD_PARTY} Declaração do SDO, não confirmada no dump local nessa forma.",
            "",
            "Adições e remoções são relativas ao SDO. Uma renomeação aparece como remoção e "
            "adição. Se várias sobrecargas do mesmo nome mudarem, as variantes sem par inequívoco "
            "são listadas individualmente. Os comentários com offsets e tamanhos são ignorados.",
            "",
        ]

        output = args.out.resolve()
        for name in read_selection(args.classes):
            local_path = local_dir / f"{name}.hpp"
            sdo_path = sdo_dir / f"{name}.hpp"
            if output in (local_path.resolve(), sdo_path.resolve()):
                raise ValueError("--out precisa apontar para um arquivo distinto dos headers")
            report.extend(compare_header(local_path, sdo_path))
        output.write_text("\n".join(report), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
