# -*- coding: utf-8 -*-
"""Minimal PDF text extractor (Type0/Identity-H with ToUnicode, simple TrueType)."""
import re, zlib, sys

def load_objects(path):
    b = open(path, "rb").read()
    objs = {}
    for m in re.finditer(rb"(\d+)\s+0\s+obj\b(.*?)endobj", b, re.S):
        objs[int(m.group(1))] = m.group(2)
    # expand object streams
    for num, body in list(objs.items()):
        if b"/ObjStm" in body:
            s = re.search(rb"stream\r?\n(.*?)endstream", body, re.S)
            if not s:
                continue
            try:
                d = zlib.decompress(s.group(1))
            except Exception:
                continue
            mN = re.search(rb"/N\s+(\d+)", body)
            mF = re.search(rb"/First\s+(\d+)", body)
            N = int(mN.group(1)); First = int(mF.group(1))
            hdr = d[:First].split()
            pairs = [(int(hdr[i]), int(hdr[i+1])) for i in range(0, min(len(hdr), 2*N), 2)]
            for i, (onum, off) in enumerate(pairs):
                start = First + off
                end = First + pairs[i+1][1] if i+1 < len(pairs) else len(d)
                seg = d[start:end]
                # strip trailing endobj if any
                objs[onum] = seg
    return objs

def get_stream(body):
    s = re.search(rb"stream\r?\n?(.*?)\s*endstream", body, re.S)
    if not s:
        return None
    data = s.group(1)
    if b"/FlateDecode" in body:
        try:
            data = zlib.decompress(data)
        except Exception:
            try:
                data = zlib.decompressobj().decompress(data)
            except Exception:
                return None
    return data

def refs_in(body, key):
    m = re.search(key + rb"\s*<<(.*?)>>", body, re.S)
    if not m:
        return {}
    out = {}
    for mm in re.finditer(rb"/(\w+)\s+(\d+)\s+0\s+R", m.group(1)):
        out[mm.group(1).decode("latin-1")] = int(mm.group(2))
    return out

def parse_tounicode(data):
    cmap = {}
    for m in re.finditer(rb"beginbfchar(.*?)endbfchar", data, re.S):
        for mm in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", m.group(1)):
            src = int(mm.group(1), 16)
            tgt = bytes.fromhex(mm.group(2).decode())
            try:
                cmap[src] = tgt.decode("utf-16-be", "ignore")
            except Exception:
                pass
    for m in re.finditer(rb"beginbfrange(.*?)endbfrange", data, re.S):
        blk = m.group(1)
        for mm in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", blk):
            lo = int(mm.group(1), 16); hi = int(mm.group(2), 16); st = int(mm.group(3), 16)
            for c in range(lo, min(hi, lo + 65535) + 1):
                try:
                    cmap[c] = chr(st + (c - lo))
                except Exception:
                    pass
        for mm in re.finditer(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*\[(.*?)\]", blk, re.S):
            lo = int(mm.group(1), 16)
            items = re.findall(rb"<([0-9A-Fa-f]+)>", mm.group(3))
            for i, it in enumerate(items):
                try:
                    cmap[lo+i] = bytes.fromhex(it.decode()).decode("utf-16-be", "ignore")
                except Exception:
                    pass
    return cmap

ESCAPES = {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f",
           b"(": b"(", b")": b")", b"\\": b"\\"}

def decode_literal(s, i):
    """s is bytes, i points after '(' . returns (bytes, next_index)"""
    out = bytearray()
    depth = 1
    n = len(s)
    while i < n:
        c = s[i:i+1]
        if c == b"\\":
            nxt = s[i+1:i+2]
            if nxt in ESCAPES:
                out += ESCAPES[nxt]; i += 2; continue
            if nxt.isdigit():
                oct_digits = b""
                j = i+1
                while j < n and len(oct_digits) < 3 and s[j:j+1].isdigit():
                    oct_digits += s[j:j+1]; j += 1
                out.append(int(oct_digits, 8) & 0xFF); i = j; continue
            if nxt in (b"\n", b"\r"):
                i += 2; continue
            out += nxt; i += 2; continue
        if c == b"(":
            depth += 1; out += c; i += 1; continue
        if c == b")":
            depth -= 1
            if depth == 0:
                return bytes(out), i+1
            out += c; i += 1; continue
        out += c; i += 1
    return bytes(out), i

def extract_page_text(objs, page_body):
    res = re.search(rb"/Resources\s*(<<.*?>>)\s*(/|>>)", page_body, re.S)
    # Font resources may be indirect; handle direct dict first
    fontmap = {}
    mres = re.search(rb"/Resources\s*(\d+)\s+0\s+R", page_body)
    resbody = b""
    if mres:
        resbody = objs.get(int(mres.group(1)), b"")
    else:
        m = re.search(rb"/Resources\s*<<", page_body)
        if m:
            resbody = page_body[m.start():]
    if resbody:
        objs_refs = refs_in(resbody, rb"/Font")
        fontmap = objs_refs

    # contents
    cont_refs = []
    m = re.search(rb"/Contents\s*\[(.*?)\]", page_body, re.S)
    if m:
        cont_refs = [int(x) for x in re.findall(rb"(\d+)\s+0\s+R", m.group(1))]
    else:
        m = re.search(rb"/Contents\s+(\d+)\s+0\s+R", page_body)
        if m:
            cont_refs = [int(m.group(1))]
    content = b""
    for r in cont_refs:
        st = get_stream(objs.get(r, b""))
        if st:
            content += st + b"\n"
    if not content:
        return ""

    # build cmaps
    cmaps = {}
    twobyte = {}
    for name, onum in fontmap.items():
        fbody = objs.get(onum, b"")
        tu = re.search(rb"/ToUnicode\s+(\d+)\s+0\s+R", fbody)
        is_t0 = b"/Type0" in fbody
        twobyte[name] = is_t0
        if tu:
            st = get_stream(objs.get(int(tu.group(1)), b""))
            if st:
                cmaps[name] = parse_tounicode(st)
    return render(content, cmaps, twobyte)

def render(content, cmaps, twobyte):
    out = []
    cur = None
    i = 0
    n = len(content)
    while i < n:
        c = content[i:i+1]
        if c == b"%":
            j = content.find(b"\n", i)
            i = n if j == -1 else j+1
            continue
        if c == b"(":
            s, i = decode_literal(content, i+1)
            out.append(decode_str(s, cur, cmaps, twobyte))
            continue
        if c == b"<" and content[i:i+2] != b"<<":
            j = content.find(b">", i)
            if j == -1:
                break
            hx = re.sub(rb"\s", b"", content[i+1:j])
            if len(hx) % 2:
                hx += b"0"
            try:
                s = bytes.fromhex(hx.decode())
            except Exception:
                s = b""
            out.append(decode_str(s, cur, cmaps, twobyte))
            i = j+1
            continue
        m = re.match(rb"/([^\s/\[\]<>(){}]+)\s+[\d.]+\s+Tf", content[i:i+80])
        if m:
            cur = m.group(1).decode("latin-1")
            i += m.end(); continue
        if re.match(rb"(Td|TD|T\*|ET)", content[i:i+3]):
            out.append("\n")
            m = re.match(rb"(Td|TD|T\*|ET)", content[i:i+3])
            i += m.end(); continue
        i += 1
    return "".join(out)

def decode_str(s, font, cmaps, twobyte):
    cm = cmaps.get(font)
    if font and twobyte.get(font):
        codes = [int.from_bytes(s[k:k+2], "big") for k in range(0, len(s)-1, 2)]
    else:
        codes = list(s)
    if not cm:
        return "".join(chr(c) for c in codes)
    return "".join(cm.get(c, "") for c in codes)

def main():
    path = sys.argv[1]
    out = sys.argv[2]
    objs = load_objects(path)
    pages = [(num, body) for num, body in objs.items()
             if re.search(rb"/Type\s*/Page\b", body) and b"/Contents" in body]
    pages.sort()
    sys.stderr.write("pages: %d\n" % len(pages))
    chunks = []
    for idx, (num, body) in enumerate(pages, 1):
        try:
            t = extract_page_text(objs, body)
        except Exception as e:
            t = "[ERR %s]" % e
        chunks.append("\n\n===== PAGE %d (obj %d) =====\n%s" % (idx, num, t))
    open(out, "w", encoding="utf-8").write("\n".join(chunks))
    sys.stderr.write("done\n")

if __name__ == "__main__":
    main()
