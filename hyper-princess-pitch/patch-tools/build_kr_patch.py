import json, struct, zlib, io, re, os
from PIL import Image, ImageDraw, ImageFont

EXE_PATH = '/mnt/e/pitch/pitch gm7.exe'
OUT_EXE = '/mnt/e/pitch/pitch_kr.exe'
PITCH_DIR = '/mnt/e/pitch'
TRANS_JSON = '/mnt/c/Users/안현욱/.gemini/antigravity/scratch/pitch-kr/translatable.json'
TR_JSON = '/mnt/c/Users/안현욱/.gemini/antigravity/scratch/pitch-kr/translations_kr.json'

with open(TRANS_JSON, encoding='utf-8') as f:
    items = json.load(f)
with open(TR_JSON, encoding='utf-8') as f:
    tr = json.load(f)

# 1. Verify all translations encode cleanly to CP949 & collect unique non-ASCII chars
chars_set = set()
for k, v in tr.items():
    b = v.encode('cp949') # raises if unencodable
    for ch in v:
        if ord(ch) >= 128:
            chars_set.add(ch)

chars = sorted(chars_set)
print(f"Verified CP949 for {len(tr)} strings. Unique Hangul/extended chars: {len(chars)}")

# 2. Generate 12x12 pixel font strips (white/lavender & gold)
cw, ch = 12, 12
font = ImageFont.truetype('/mnt/c/Windows/Fonts/gulim.ttc', 11, index=0)

def make_strip(filename, fg_color, shadow_color):
    img = Image.new('RGB', (cw * len(chars), ch), (255, 0, 255))
    draw = ImageDraw.Draw(img)
    for i, c in enumerate(chars):
        ox = i * cw
        draw.text((ox + 1, 1), c, font=font, fill=shadow_color)
        draw.text((ox, 0), c, font=font, fill=fg_color)
    out_p = os.path.join(PITCH_DIR, filename)
    img.save(out_p)
    print(f"Saved font strip: {out_p} ({img.size[0]}x{img.size[1]})")

make_strip('kr_font_w.png', (248, 240, 255), (24, 12, 36))
make_strip('kr_font_g.png', (255, 228, 64), (48, 20, 8))

# Build ds_map init lines
map_lines = ['global.kr_map = ds_map_create();']
for i, c in enumerate(chars):
    b = c.encode('cp949')
    key = b[0] * 256 + b[1]
    map_lines.append(f'ds_map_add(global.kr_map,{key},{i});')
map_init_gml = '\r\n'.join(map_lines)

# 3. Load & decrypt EXE payload
def make_tables(seed):
    t = list(range(256))
    a, b = 6 + (seed % 250), seed // 250
    for i in range(1, 10001):
        j = 1 + ((i * a + b) % 254)
        t[j], t[j + 1] = t[j + 1], t[j]
    inv = [0] * 256
    for idx, val in enumerate(t):
        inv[val] = idx
    return t, inv

with open(EXE_PATH, 'rb') as f:
    exe = f.read()

pos = 0x1e3660 + 0x41aef
l = struct.unpack_from('<I', exe, pos)[0]
gd = zlib.decompress(exe[pos + 4 : pos + 4 + l])
s1, s2 = struct.unpack_from('<II', gd, 0)
p = 8 + s1 * 4
seed = struct.unpack_from('<I', gd, p)[0]
p += 4 + s2 * 4
mt, mi = make_tables(seed)
dec = bytearray((mi[gd[p + i]] - (p + i)) & 0xFF for i in range(len(gd) - p))
st, si = make_tables(12345)

def dec_code(comp_bytes):
    dc = bytes(si[b] for b in zlib.decompress(comp_bytes))
    sl = struct.unpack_from('<I', dc, 0)[0]
    return dc[4 : 4 + sl].decode('latin1')

def enc_code(code_str):
    nb = code_str.encode('latin1')
    nstream = struct.pack('<I', len(nb)) + nb
    nenc = bytes(st[b] for b in nstream)
    return zlib.compress(nenc, 9)

# Group translations by location
by_loc = {}
for it in items:
    loc = it['location']
    orig = it['original']
    trans = tr[it['id']]
    if trans == orig:
        continue
    by_loc.setdefault(loc, []).append(it)

def apply_translations_to_code(loc, code):
    if loc not in by_loc:
        return code
    lines = code.split('\r\n')
    for it in by_loc[loc]:
        orig = it['original']
        trans = tr[it['id']]
        trans_cp = trans.encode('cp949').decode('latin1')
        ln_idx = it['line'] - 1
        replaced = False
        # Try exact line first, then search nearby/all
        search_order = [ln_idx] + [i for i in range(len(lines)) if i != ln_idx]
        for idx in search_order:
            if idx < 0 or idx >= len(lines):
                continue
            line = lines[idx]
            if line.strip().startswith('//'):
                continue
            for q in ('"', "'"):
                old_tok = q + orig + q
                if old_tok in line:
                    # Handle case where trans_cp contains double quotes
                    if q == '"' and '"' in trans_cp:
                        new_tok = "'" + trans_cp + "'"
                    else:
                        new_tok = q + trans_cp + q
                    lines[idx] = line.replace(old_tok, new_tok, 1)
                    replaced = True
                    break
            if replaced:
                break
        if not replaced:
            print(f"WARNING: could not replace in {loc} L{it['line']}: {orig!r}")
    return '\r\n'.join(lines)

def apply_centering_fix(code):
    # Replace scr_drawtext(<X>-string_length(<VAR>)*4, <Y>, <VAR>, <SEP>, <W>, <SPR>, <FC> [, <ARG7>]);
    pattern = re.compile(
        r'scr_drawtext\(([^,\r\n]+)-string_length\(([^)]+)\)\*4,([^,\r\n]+),([^,\r\n]+),([^,\r\n]+),([^,\r\n]+),([^,\r\n]+),([^,\r\n\)]+)(?:,([^,\r\n\)]+))?\)'
    )
    def repl(m):
        xexpr, var1, yexpr, var2, sep, w, spr, fc, arg7 = m.groups()
        # Pass 999 as 8th arg to signal center alignment around xexpr
        return f'scr_drawtext({xexpr},{yexpr},{var2},{sep},{w},{spr},{fc},999)'
    return pattern.sub(repl, code)

# New scr_drawtext supporting CP949 12x12 sprite font + center align (argument7 == 999)
NEW_SCR_DRAWTEXT = '''//scr_drawtext(x,y,string,sep,w,sprite,firstchar[,center_flag])
drstr=argument2;
if (drstr="")
    return 0;
var px, lines, drti, len, ch, ch2, o, key, kidx, kspr, lw, i2, o2, startx;
len=string_length(drstr);
if (argument5==spr_text2)
    kspr=global.spr_kr_g;
else
    kspr=global.spr_kr_w;

lines=0;
drti=0;
while (drti<len){
    // Compute current line width if center-aligned (argument7==999)
    if (argument7==999){
        lw=0;
        i2=drti;
        while (i2<len){
            if (string_char_at(drstr,i2+1)=="#")
                break;
            o2=ord(string_char_at(drstr,i2+1));
            if (o2>=128 && i2+1<len){
                lw+=12;
                i2+=2;
            } else {
                lw+=8;
                i2+=1;
            }
        }
        startx=argument0-floor(lw*0.5);
    } else {
        startx=argument0;
    }
    px=0;
    while (drti<len){
        ch=string_char_at(drstr,drti+1);
        if (ch="#"){
            lines+=1;
            drti+=1;
            break;
        }
        o=ord(ch);
        if (o>=128 && drti+1<len){
            ch2=string_char_at(drstr,drti+2);
            key=o*256+ord(ch2);
            if (ds_map_exists(global.kr_map,key)){
                kidx=ds_map_find_value(global.kr_map,key);
                draw_sprite(kspr,kidx,startx+px,argument1+(lines*argument3));
            }
            px+=12;
            drti+=2;
        } else {
            draw_sprite(argument5,o-argument6,startx+px,argument1+(lines*argument3));
            px+=8;
            drti+=1;
        }
    }
}
'''

# 4. Walk Scripts and Objects in dec and rebuild patched sections
class Reader:
    def __init__(self, data, offset=0):
        self.b = io.BytesIO(data)
        self.b.seek(offset)
    def tell(self): return self.b.tell()
    def u32(self): return struct.unpack('<I', self.b.read(4))[0]
    def i32(self): return struct.unpack('<i', self.b.read(4))[0]
    def bool(self): return self.u32() != 0
    def bytes(self, n): return self.b.read(n)
    def str(self):
        l = self.u32()
        return self.b.read(l).decode('latin1') if l else ''

# Locate Scripts section start
scr_start = dec.find(b'scr_pitchstep') - 16
r = Reader(dec, scr_start)

out_buf = io.BytesIO()
out_buf.write(dec[:scr_start])

# Scripts section
sec_ver = r.u32()
scr_cnt = r.u32()
out_buf.write(struct.pack('<II', sec_ver, scr_cnt))

patched_scripts = 0
for i in range(scr_cnt):
    exists = r.bool()
    out_buf.write(struct.pack('<I', 1 if exists else 0))
    if exists:
        name = r.str()
        ver = r.u32()
        cl = r.u32()
        comp = r.bytes(cl)
        code = dec_code(comp)
        new_code = code
        if name == 'scr_drawtext':
            new_code = NEW_SCR_DRAWTEXT.replace('\n', '\r\n')
        else:
            new_code = apply_translations_to_code(name, new_code)
            new_code = apply_centering_fix(new_code)
            if name == 'scr_titlesabotcreate':
                init_hdr = (
                    f'global.spr_kr_w = sprite_add("kr_font_w.png", {len(chars)}, 0, 1, 0, 1, 0, 0);\r\n'
                    f'global.spr_kr_g = sprite_add("kr_font_g.png", {len(chars)}, 0, 1, 0, 1, 0, 0);\r\n'
                    + map_init_gml + '\r\n'
                )
                new_code = init_hdr + new_code
        if new_code != code:
            comp = enc_code(new_code)
            patched_scripts += 1
        nb = name.encode('latin1')
        out_buf.write(struct.pack('<I', len(nb)) + nb + struct.pack('<II', ver, len(comp)) + comp)

# Copy Fonts & Timelines verbatim
fnt_start = r.tell()
fnt_ver = r.u32(); fnt_cnt = r.u32()
for _ in range(fnt_cnt):
    if r.bool():
        r.str(); r.u32(); r.str(); r.u32(); r.u32(); r.u32(); r.u32(); r.u32()
tl_ver = r.u32(); tl_cnt = r.u32()
for _ in range(tl_cnt):
    if r.bool(): raise RuntimeError("Unexpected timeline")
out_buf.write(dec[fnt_start:r.tell()])

# Objects section
EV_NAMES = {
    0: 'Create', 1: 'Destroy', 2: 'Alarm', 3: 'Step',
    4: 'Collision', 5: 'Keyboard', 6: 'Mouse', 7: 'Other',
    8: 'Draw', 9: 'KeyPress', 10: 'KeyRelease', 11: 'Trigger'
}
obj_ver = r.u32(); obj_cnt = r.u32()
out_buf.write(struct.pack('<II', obj_ver, obj_cnt))
patched_objs = 0

for i in range(obj_cnt):
    exists = r.bool()
    out_buf.write(struct.pack('<I', 1 if exists else 0))
    if not exists:
        continue
    name = r.str()
    ver = r.u32()
    hdr_bytes = r.bytes(28)
    ev_types = r.u32()
    nb = name.encode('latin1')
    out_buf.write(struct.pack('<I', len(nb)) + nb + struct.pack('<I', ver) + hdr_bytes + struct.pack('<I', ev_types))
    for ev_t in range(ev_types + 1):
        while True:
            ev_num = r.i32()
            out_buf.write(struct.pack('<i', ev_num))
            if ev_num == -1:
                break
            loc = f"{name} ({EV_NAMES.get(ev_t, str(ev_t))}:{ev_num})"
            act_ver = r.u32()
            act_cnt = r.u32()
            out_buf.write(struct.pack('<II', act_ver, act_cnt))
            for _ in range(act_cnt):
                aver = r.u32()
                lib_id = r.u32(); act_id = r.u32(); act_kind = r.u32()
                b1 = r.u32(); b2 = r.u32(); b3 = r.u32()
                exec_type = r.u32()
                fn_name = r.str(); fn_code = r.str()
                arg_cnt = r.u32()
                types_len = r.u32()
                arg_types = [r.u32() for _ in range(types_len)]
                applies = r.i32(); rel = r.u32()
                vals_len = r.u32()
                arg_vals_comp = []
                for vi in range(vals_len):
                    vl = r.u32()
                    vdata = r.bytes(vl)
                    arg_vals_comp.append(vdata)
                neg = r.u32()

                if exec_type == 2 and len(arg_vals_comp) > 0 and len(arg_vals_comp[0]) > 0:
                    code = arg_vals_comp[0].decode('latin1')
                    new_code = apply_translations_to_code(loc, code)
                    new_code = apply_centering_fix(new_code)
                    if new_code != code:
                        arg_vals_comp[0] = new_code.encode('latin1')
                        patched_objs += 1

                # Write action back
                out_buf.write(struct.pack('<IIIIIIII', aver, lib_id, act_id, act_kind, b1, b2, b3, exec_type))
                fnb = fn_name.encode('latin1'); fcb = fn_code.encode('latin1')
                out_buf.write(struct.pack('<I', len(fnb)) + fnb + struct.pack('<I', len(fcb)) + fcb)
                out_buf.write(struct.pack('<II', arg_cnt, types_len))
                for t in arg_types: out_buf.write(struct.pack('<I', t))
                out_buf.write(struct.pack('<iII', applies, rel, vals_len))
                for vd in arg_vals_comp:
                    out_buf.write(struct.pack('<I', len(vd)) + vd)
                out_buf.write(struct.pack('<I', neg))

# Copy remaining data (Rooms, Includes, etc.) verbatim
out_buf.write(dec[r.tell():])
new_dec = out_buf.getvalue()

print(f"Patched {patched_scripts} scripts, {patched_objs} object code blocks.")
print(f"Decrypted payload size: orig={len(dec)}, new={len(new_dec)}")

# Re-encrypt and build EXE
new_enc = bytearray(len(new_dec))
for i in range(len(new_dec)):
    new_enc[i] = mt[(new_dec[i] + (p + i)) & 0xFF]

new_gd = gd[:p] + bytes(new_enc)
new_gd_comp = zlib.compress(new_gd, 9)
new_exe = exe[:pos] + struct.pack('<I', len(new_gd_comp)) + new_gd_comp

with open(OUT_EXE, 'wb') as f:
    f.write(new_exe)
print(f"Successfully built {OUT_EXE} ({len(new_exe)} bytes)")
