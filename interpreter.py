import argparse
import sys
import xml.etree.ElementTree as ET

def u24(b0, b1, b2):
    return b0 | (b1 << 8) | (b2 << 16)

def decode_lc(mem, ip):
    w = mem[ip] | (mem[ip + 1] << 8) | (mem[ip + 2] << 16) | (mem[ip + 3] << 24)
    A = w & 0x3F
    B = (w >> 6) & 0x7FFF
    C = (w >> 21) & 0x1F
    return {"A": A, "B": B, "C": C, "size": 4}

def decode_rm_wm(mem, ip):
    w = u24(mem[ip], mem[ip + 1], mem[ip + 2])
    A = w & 0x3F
    B = (w >> 6) & 0x1F
    C = (w >> 11) & 0x1F
    D = (w >> 16) & 0x1F
    return {"A": A, "B": B, "C": C, "D": D, "size": 3}

def decode_neg(mem, ip):
    w = mem[ip] | (mem[ip + 1] << 8)
    A = w & 0x3F
    B = (w >> 6) & 0x1F
    C = (w >> 11) & 0x1F
    return {"A": A, "B": B, "C": C, "size": 2}

def dump_xml(mem, start, end, out_path):
    root = ET.Element("memory")
    root.set("start", str(start))
    root.set("end", str(end))
    for addr in range(start, end + 1):
        cell = ET.SubElement(root, "cell")
        cell.set("addr", str(addr))
        cell.set("value", str(mem[addr]))
    tree = ET.ElementTree(root)
    tree.write(out_path, encoding="utf-8", xml_declaration=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("program_bin")
    ap.add_argument("dump_xml")
    ap.add_argument("start", type=int)
    ap.add_argument("end", type=int)
    ap.add_argument("mode", nargs="?", default="run", choices=["run", "test"])
    args = ap.parse_args()

    prog = open(args.program_bin, "rb").read()
    mem_size = max(65536, len(prog) + 1024, args.end + 1)
    mem = [0] * mem_size
    for i, b in enumerate(prog):
        mem[i] = b

    regs = [0] * 32
    ip = 0
    prog_len = len(prog)

    while ip < prog_len:
        A = mem[ip] & 0x3F

        if A == 7:
            ins = decode_lc(mem, ip)
            if args.mode == "test":
                print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}):")
            regs[ins["C"]] = ins["B"]
            ip += ins["size"]
            continue

        if A == 32:
            ins = decode_rm_wm(mem, ip)
            if args.mode == "test":
                print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}, D={ins['D']}):")
            addr = regs[ins["D"]] + ins["C"]
            regs[ins["B"]] = mem[addr]
            ip += ins["size"]
            continue

        if A == 35:
            ins = decode_rm_wm(mem, ip)
            if args.mode == "test":
                print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}, D={ins['D']}):")
            addr = regs[ins["B"]] + ins["C"]
            mem[addr] = regs[ins["D"]]
            ip += ins["size"]
            continue

        if A == 3:
            ins = decode_neg(mem, ip)
            if args.mode == "test":
                print(f"Тест (A={ins['A']}, B={ins['B']}, C={ins['C']}):")
            regs[ins["C"]] = -regs[ins["B"]]
            ip += ins["size"]
            continue

        break

    dump_xml(mem, args.start, args.end, args.dump_xml)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
