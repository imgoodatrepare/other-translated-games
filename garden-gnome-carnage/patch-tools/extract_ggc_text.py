import struct, io, re, json, os

GMK_PATH = '/mnt/e/ggc/source code/ggc.gmk'
OUT_DIR = '/mnt/c/Users/안현욱/.gemini/antigravity/scratch/ggc-kr'
os.makedirs(OUT_DIR, exist_ok=True)

with open(GMK_PATH, 'rb') as f:
    raw = f.read()

s1, s2 = struct.unpack_from('<II', raw, 8)
pos = 16 + s1 * 4
seed = struct.unpack_from('<I', raw, pos)[0]
pos += 4 + s2 * 4
table = list(range(256))
a, b = 6 + (seed % 250), seed // 250
for i in range(1, 10001):
    j = 1 + ((i * a + b) % 254)
    table[j], table[j + 1] = table[j + 1], table[j]
inv = [0] * 256
for idx, val in enumerate(table):
    inv[val] = idx
dec = bytes((inv[raw[pos + i]] - (pos + i)) & 0xFF for i in range(len(raw) - pos))

class Reader:
    def __init__(self, data, offset=0):
        self.b = io.BytesIO(data)
        self.b.seek(offset)
    def u32(self): return struct.unpack('<I', self.b.read(4))[0]
    def i32(self): return struct.unpack('<i', self.b.read(4))[0]
    def bool(self): return self.u32() != 0
    def bytes(self, n): return self.b.read(n)
    def str(self):
        l = self.u32()
        return self.b.read(l).decode('latin1', errors='replace') if l else ''

# Find first script name in dec
# Look for section header 400 (0x190) before first scr_
m = re.search(rb'\x90\x01\x00\x00.{4}\x01\x00\x00\x00.{4}scr_', dec, re.S)
assert m, "Scripts section not found"
scr_start = m.start()
r = Reader(dec, scr_start)

# 1. Scripts
r.u32(); scr_cnt = r.u32()
scripts = []
for i in range(scr_cnt):
    if r.bool():
        name = r.str(); r.u32(); code = r.str()
        scripts.append((i, name, code))

# 2. Fonts & Timelines
r.u32(); fnt_cnt = r.u32()
for _ in range(fnt_cnt):
    if r.bool():
        r.str(); r.u32(); r.str(); r.u32(); r.u32(); r.u32(); r.u32(); r.u32()
r.u32(); tl_cnt = r.u32()
for _ in range(tl_cnt):
    if r.bool():
        raise RuntimeError("Unexpected timeline")

# 3. Objects
def read_actions(r):
    r.u32(); cnt = r.u32()
    codes = []
    for _ in range(cnt):
        r.u32(); lib_id = r.u32(); act_id = r.u32(); act_kind = r.u32()
        r.bool(); r.bool(); r.bool()
        exec_type = r.u32()
        fn_name = r.str(); fn_code = r.str()
        arg_cnt = r.u32()
        types_len = r.u32()
        arg_types = [r.u32() for _ in range(types_len)]
        r.i32(); r.bool()
        vals_len = r.u32()
        arg_vals = [r.str() for _ in range(vals_len)]
        r.bool()
        if exec_type == 2 and arg_vals[0]:
            codes.append(('GML', arg_vals[0]))
        elif fn_code:
            codes.append(('FN', fn_code))
    return codes

r.u32(); obj_cnt = r.u32()
EV_NAMES = {
    0: 'Create', 1: 'Destroy', 2: 'Alarm', 3: 'Step',
    4: 'Collision', 5: 'Keyboard', 6: 'Mouse', 7: 'Other',
    8: 'Draw', 9: 'KeyPress', 10: 'KeyRelease', 11: 'Trigger'
}
objects = []
for i in range(obj_cnt):
    if r.bool():
        name = r.str(); r.u32(); r.bytes(28)
        ev_types = r.u32()
        ev_codes = []
        for ev_t in range(ev_types + 1):
            while True:
                ev_num = r.i32()
                if ev_num == -1: break
                for kind, c in read_actions(r):
                    ev_codes.append((EV_NAMES.get(ev_t, str(ev_t)), ev_num, kind, c))
        objects.append((i, name, ev_codes))

print(f"Parsed GGC: {len(scripts)} scripts, {len(objects)} objects")

def is_tech(s, ctx):
    if not s or s.strip() == '' or len(s) <= 1:
        return True
    if re.search(r'\.(mp3|wav|ogg|sav|txt|ini|dll|exe|png|bmp)$', s, re.I):
        return True
    if 'highscorename' in ctx or 'external_define' in ctx:
        return True
    if re.search(r'\b(tier|state|menu|kind|type|song)\s*={1,2}\s*["\']' + re.escape(s), ctx):
        return True
    if 'tier!=' in ctx or 'tier==' in ctx:
        return True
    return False

entries = []
def scan(stype, loc, code):
    for ln, line in enumerate(code.splitlines(), 1):
        st = line.strip()
        if st.startswith('//'):
            continue
        for m in re.finditer(r'"([^"\r\n]*)"|\'([^\'\r\n]*)\'', line):
            s = m.group(1) if m.group(1) is not None else m.group(2)
            if is_tech(s, line):
                continue
            entries.append({
                'id': f'GGC_{len(entries)+1:04d}',
                'source_type': stype,
                'location': loc,
                'line': ln,
                'original': s,
                'context': st[:100]
            })

for _, name, code in scripts:
    scan('script', name, code)
for _, oname, evs in objects:
    for ev_n, ev_num, kind, code in evs:
        scan('object', f"{oname} ({ev_n}:{ev_num})", code)

with open(os.path.join(OUT_DIR, 'translatable.json'), 'w', encoding='utf-8') as f:
    json.dump(entries, f, ensure_ascii=False, indent=2)

with open(os.path.join(OUT_DIR, 'ggc_strings.txt'), 'w', encoding='utf-8') as f:
    cur = None
    for e in entries:
        if e['location'] != cur:
            cur = e['location']
            f.write(f"\n=== {cur} ===\n")
        f.write(f"{e['id']} | {e['original']} || CTX: {e['context']}\n")

print(f"Total translatable strings in GGC: {len(entries)}")
# Also check scr_drawtext & string_length*4
for _, name, code in scripts:
    if name == 'scr_drawtext':
        print("\n=== scr_drawtext ===")
        print(code)
    sl = re.findall(r'.*string_length\(.*(?:\*4|\*8).*', code)
    if sl:
        print(f"[{name}] string_length*4/*8 ({len(sl)}):", sl[:3])
for _, oname, evs in objects:
    for ev_n, ev_num, kind, code in evs:
        sl = re.findall(r'.*string_length\(.*(?:\*4|\*8).*', code)
        if sl:
            print(f"[{oname} ({ev_n}:{ev_num})] string_length*4/*8 ({len(sl)}):", sl[:3])
