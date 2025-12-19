import argparse
import sys
import yaml

def parse_int(x) -> int:
    if isinstance(x, int):
        return x
    s = str(x).strip()
    if s.lower().startswith("0x"):
        return int(s, 16)
    return int(s, 10)

def parse_reg(x) -> int:
    if isinstance(x, int):
        return x
    s = str(x).strip().upper()
    if s.startswith("R"):
        return int(s[1:])
    return int(s)

def enc_lc(B, C):
    A = 7
    word = (A & 0x3F) | ((B & 0x7FFF) << 6) | ((C & 0x1F) << 21)
    return word.to_bytes(4, "little")

def enc_rm(B, C, D):
    A = 32
    word = (A & 0x3F) | ((B & 0x1F) << 6) | ((C & 0x1F) << 11) | ((D & 0x1F) << 16)
    return word.to_bytes(3, "little")

def enc_wm(B, C, D):
    A = 35
    word = (A & 0x3F) | ((B & 0x1F) << 6) | ((C & 0x1F) << 11) | ((D & 0x1F) << 16)
    return word.to_bytes(3, "little")

def enc_neg(B, C):
    A = 3
    word = (A & 0x3F) | ((B & 0x1F) << 6) | ((C & 0x1F) << 11)
    return word.to_bytes(2, "little")

def assemble_yaml(obj):
    program = []
    for ins in obj["instructions"]:
        op = ins["op"].upper()

        if op == "LC":
            B = parse_int(ins["value"])
            C = parse_reg(ins["reg"])
            bts = enc_lc(B, C)
            program.append({"A": 7, "B": B, "C": C, "bytes": bts})

        if op == "RM":
            B = parse_reg(ins["target"])
            C = parse_int(ins["offset"])
            D = parse_reg(ins["base"])
            bts = enc_rm(B, C, D)
            program.append({"A": 32, "B": B, "C": C, "D": D, "bytes": bts})

        if op == "WM":
            B = parse_reg(ins["base"])
            C = parse_int(ins["offset"])
            D = parse_reg(ins["source"])
            bts = enc_wm(B, C, D)
            program.append({"A": 35, "B": B, "C": C, "D": D, "bytes": bts})

        if op == "NEG":
            B = parse_reg(ins["src1"])
            C = parse_reg(ins["dst"])
            bts = enc_neg(B, C)
            program.append({"A": 3, "B": B, "C": C, "bytes": bts})

    return program

def print_bytes(program):
    for ins in program:
        hx = ", ".join(f"0x{b:02X}" for b in ins["bytes"])
        if "D" in ins:
            print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}, D={ins['D']}):")
        else:
            print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}):")
        print(hx)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source_yaml")
    ap.add_argument("output_bin")
    ap.add_argument("mode", choices=["test", "run"])
    args = ap.parse_args()

    with open(args.source_yaml, "r", encoding="utf-8") as f:
        obj = yaml.safe_load(f)

    program = assemble_yaml(obj)

    out = bytearray()
    for ins in program:
        out.extend(ins["bytes"])

    with open(args.output_bin, "wb") as f:
        f.write(out)

    print(len(program))
    if args.mode == "test":
        print_bytes(program)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
