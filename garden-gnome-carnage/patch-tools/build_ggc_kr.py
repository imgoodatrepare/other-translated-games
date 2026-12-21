import json, struct, zlib, io, re, os
from PIL import Image, ImageDraw, ImageFont

EXE_PATH = '/mnt/e/ggc/ggc.exe'
OUT_EXE = '/mnt/e/ggc/ggc_kr.exe'
GGC_DIR = '/mnt/e/ggc'
TRANS_JSON = '/mnt/c/Users/안현욱/.gemini/antigravity/scratch/ggc-kr/translatable.json'

with open(TRANS_JSON, encoding='utf-8') as f:
    items = json.load(f)

TR = {
    # Pro tips (scr_mainsabotcreate)
    'GGC_0005': 'A와 D 키로 바람 방향을 조종할 수 있다',
    'GGC_0006': '벽돌이 부족하면 고양이를 굴뚝까지 올려보내자',
    'GGC_0007': '고양이를 집에서 두 번 받으면 반짝이기 시작한다',
    'GGC_0008': '반짝이는 고양이가 굴뚝에 닿으면 황금 벽돌을 채워준다',
    'GGC_0009': '집이 전부 황금일 때 황금 리필을 받으면 다이아 정원요정이 된다',
    'GGC_0010': '다이아 정원요정 상태에서 황금 리필을 받으면...?',
    'GGC_0011': '공습이 없다면 고양이를 화면 밖으로 튕겨 공주를 부르자',
    'GGC_0012': '공습이 없을 때 고양이를 두 번 튕기면 공주가 즉시 등장한다',
    'GGC_0013': '우피 게이지를 채우고 공습을 쓰면 미니게임이 열린다',
    'GGC_0014': '미니게임에서 승리하면 굴뚝 공주가 등장한다',
    'GGC_0015': '미니게임에서 황금 고양이를 모으면 궁극의 굴뚝 공주 등장!',
    'GGC_0016': '건물을 흔들어 달라붙은 엘프들을 떨어뜨리자',
    'GGC_0017': '변덕스러운 바람은 낙하산 선물을 하늘 밖으로 날려버린다',
    'GGC_0018': '80,000점과 500,000점에 지원군이 도착한다',
    'GGC_0019': '위 방향키를 누르면 레벨을 최대 25까지 올릴 수 있다',
    'GGC_0020': '아래 방향키를 꾹 누르면 브릭포칼립스가 충전된다',

    # Main menu (scr_mainsabotcreate)
    'GGC_0031': '게임 시작',
    'GGC_0032': '게임 정보',
    'GGC_0033': '전체 화면',
    'GGC_0034': '음악',
    'GGC_0035': '종료',
    'GGC_0036': '음악: Magnus',
    'GGC_0037': '음악: Jacob',

    # Objects
    'GGC_0038': '프로팁 ',
    'GGC_0039': '스페이스 키를 눌러 건물에서 벽돌을 뽑아 던지세요',
    'GGC_0040': '계속하기',
    'GGC_0041': '다시 시작',
    'GGC_0042': '메인 메뉴',
    'GGC_0043': '종료',
    'GGC_0044': '프로팁 ',
}

# Collect unique Korean characters
chars_set = set()
for v in TR.values():
    v.encode('cp949')
    for ch in v:
        if ord(ch) >= 128:
            chars_set.add(ch)
chars = sorted(chars_set)
print(f"GGC translations: {len(TR)}, Unique Korean chars: {len(chars)}")

# Generate 3 font strips: small 12x12 white, large 18x18 white, large 18x18 gold
font_s = ImageFont.truetype('/mnt/c/Windows/Fonts/gulim.ttc', 11, index=0)
font_l = ImageFont.truetype('/mnt/c/Windows/Fonts/gulim.ttc', 16, index=0)

def make_strip(fname, size, font, fg, shadow):
    img = Image.new('RGB', (size * len(chars), size), (255, 0, 255))
    draw = ImageDraw.Draw(img)
    for i, c in enumerate(chars):
        ox = i * size
        draw.text((ox + 1, 1), c, font=font, fill=shadow)
        draw.text((ox, 0), c, font=font, fill=fg)
    p_out = os.path.join(GGC_DIR, fname)
    img.save(p_out)
    print(f"Saved {p_out} ({img.size[0]}x{img.size[1]})")

make_strip('kr_font_s.png', 12, font_s, (255, 255, 255), (20, 20, 30))
make_strip('kr_font_l.png', 18, font_l, (255, 255, 255), (20, 20, 30))
make_strip('kr_font_g.png', 18, font_l, (255, 224, 50), (60, 20, 10))

map_lines = ['global.kr_map = ds_map_create();']
for i, c in enumerate(chars):
    b = c.encode('cp949')
    map_lines.append(f'ds_map_add(global.kr_map,{b[0]*256+b[1]},{i});')
map_init_gml = '\r\n'.join(map_lines)

# Load & decrypt ggc.exe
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

pos = 0x1e5478 + 4 + 267324
l = struct.unpack_from('<I', exe, pos)[0]
gd = zlib.decompress(exe[pos + 4 : pos + 4 + l])
s1, s2 = struct.unpack_from('<II', gd, 0)
p = 8 + s1 * 4
seed = struct.unpack_from('<I', gd, p)[0]
p += 4 + s2 * 4
mt, mi = make_tables(seed)
dec = bytes((mi[gd[p + i]] - (p + i)) & 0xFF for i in range(len(gd) - p))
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

by_loc = {}
for it in items:
    if it['id'] in TR:
        by_loc.setdefault(it['location'], []).append(it)

def apply_translations(loc, code):
    if loc not in by_loc:
        return code
    lines = code.split('\r\n')
    for it in by_loc[loc]:
        orig = it['original']
        trans_cp = TR[it['id']].encode('cp949').decode('latin1')
        ln_idx = it['line'] - 1
        replaced = False
        for idx in [ln_idx] + [i for i in range(len(lines)) if i != ln_idx]:
            if idx < 0 or idx >= len(lines): continue
            line = lines[idx]
            if line.strip().startswith('//'): continue
            for q in ('"', "'"):
                tok = q + orig + q
                if tok in line:
                    lines[idx] = line.replace(tok, q + trans_cp + q, 1)
                    replaced = True
                    break
            if replaced: break
        if not replaced:
            print(f"WARNING: failed in {loc}: {orig!r}")
    return '\r\n'.join(lines)

def apply_centering(code):
    pat = re.compile(r'scr_drawtext\(([^,\r\n]+)-string_length\(([^)]+)\)\*(4|6)([^,\r\n]*),([^,\r\n]+),([^,\r\n]+),([^,\r\n\)]+)\)')
    def repl(m):
        xbase, var1, mul, xtail, yexpr, szexpr, varexpr = m.groups()
        return f'scr_drawtext({xbase}{xtail},{yexpr},{szexpr},{varexpr},999)'
    return pat.sub(repl, code)

NEW_SCR_DRAWTEXT = '''//scr_drawtext(x,y,size,text[,center_flag])
pfx=floor(argument0);
pfy=floor(argument1);
pfsize=argument2;
pftext=argument3;
pflen=string_length(pftext);

if (pfsize==2){
    gradient2x+=1;
    if (gradient2x==24)
        gradient2x=0;
    pfrot+=20;
    if (pfrot>=360)
        pfrot-=360;
}

if (pflen>0){
    if (argument4==999){
        var lw, i2, o2;
        lw=0; i2=0;
        while (i2<pflen){
            o2=ord(string_char_at(pftext,i2+1));
            if (o2>=128 && i2+1<pflen){
                if (pfsize==0) lw+=12; else lw+=18;
                i2+=2;
            } else {
                if (pfsize==0) lw+=8; else lw+=12;
                i2+=1;
            }
        }
        pfx=pfx-floor(lw*0.5);
    }
    pfx2=pfx;
    pfi=0;
    var ch, ch2, o, key, kidx, pfyoff;
    while (pfi<pflen){
        ch=string_char_at(pftext,pfi+1);
        o=ord(ch);
        if (o>=128 && pfi+1<pflen){
            ch2=string_char_at(pftext,pfi+2);
            key=o*256+ord(ch2);
            if (ds_map_exists(global.kr_map,key)){
                kidx=ds_map_find_value(global.kr_map,key);
                if (pfsize==0){
                    draw_sprite(global.spr_kr_s,kidx,pfx2,pfy);
                } else if (pfsize==1){
                    draw_sprite(global.spr_kr_l,kidx,pfx2,pfy);
                } else if (pfsize==2){
                    pfyoff=round(sin(degtorad(pfrot-pfi*60)));
                    draw_sprite(global.spr_kr_g,kidx,pfx2,pfy+pfyoff);
                }
            }
            if (pfsize==0) pfx2+=12; else pfx2+=18;
            pfi+=2;
        } else {
            pfchar=o-32;
            if (pfsize==0){
                draw_sprite(spr_alphabet,pfchar,pfx2,pfy);
                pfx2+=8;
            } else if (pfsize==1){
                draw_sprite(spr_textbig,pfchar,pfx2,pfy);
                pfx2+=12;
            } else if (pfsize==2){
                pfyoff=round(sin(degtorad(pfrot-pfi*60)));
                draw_sprite(spr_gradient2,gradient2x+(pfi mod 2)*12,pfx2,pfy+pfyoff);
                draw_sprite(spr_textbiggold,pfchar,pfx2,pfy+pfyoff);
                pfx2+=12;
            }
            pfi+=1;
        }
    }
}
'''

class Reader:
    def __init__(self, data, offset=0):
        self.b = io.BytesIO(data); self.b.seek(offset)
    def tell(self): return self.b.tell()
    def u32(self): return struct.unpack('<I', self.b.read(4))[0]
    def i32(self): return struct.unpack('<i', self.b.read(4))[0]
    def bool(self): return self.u32() != 0
    def bytes(self, n): return self.b.read(n)
    def str(self):
        l = self.u32()
        return self.b.read(l).decode('latin1') if l else ''

m = re.search(rb'\x90\x01\x00\x00.{4}\x01\x00\x00\x00.{4}scr_', dec, re.S)
scr_start = m.start()
r = Reader(dec, scr_start)
out_buf = io.BytesIO()
out_buf.write(dec[:scr_start])

# Scripts
sec_ver = r.u32(); scr_cnt = r.u32()
out_buf.write(struct.pack('<II', sec_ver, scr_cnt))
p_scr = 0
for _ in range(scr_cnt):
    ex = r.bool()
    out_buf.write(struct.pack('<I', 1 if ex else 0))
    if ex:
        name = r.str(); ver = r.u32(); cl = r.u32(); comp = r.bytes(cl)
        code = dec_code(comp)
        new_code = code
        if name == 'scr_drawtext':
            new_code = NEW_SCR_DRAWTEXT.replace('\n', '\r\n')
        else:
            new_code = apply_translations(name, new_code)
            new_code = apply_centering(new_code)
            if name == 'scr_firstsabotcreate':
                hdr = (
                    f'global.spr_kr_s = sprite_add("kr_font_s.png", {len(chars)}, 0, 1, 0, 1, 0, 0);\r\n'
                    f'global.spr_kr_l = sprite_add("kr_font_l.png", {len(chars)}, 0, 1, 0, 1, 0, 0);\r\n'
                    f'global.spr_kr_g = sprite_add("kr_font_g.png", {len(chars)}, 0, 1, 0, 1, 0, 0);\r\n'
                    'background_replace(bg_instructions, "kr_bg_instructions.png", 0, 0, 1);\r\n'
                    'background_replace(bg_info, "kr_bg_info.png", 0, 0, 1);\r\n'
                    'background_replace(bg_info2, "kr_bg_info2.png", 0, 0, 1);\r\n'
                    'background_replace(bg_info3, "kr_bg_info3.png", 0, 0, 1);\r\n'
                    + map_init_gml + '\r\n'
                )
                new_code = hdr + new_code
        if new_code != code:
            comp = enc_code(new_code)
            p_scr += 1
        nb = name.encode('latin1')
        out_buf.write(struct.pack('<I', len(nb)) + nb + struct.pack('<II', ver, len(comp)) + comp)

# Fonts & Timelines
fnt_start = r.tell()
r.u32(); fc = r.u32()
for _ in range(fc):
    if r.bool(): r.str(); r.u32(); r.str(); r.u32(); r.u32(); r.u32(); r.u32(); r.u32()
r.u32(); tc = r.u32()
for _ in range(tc):
    if r.bool(): raise RuntimeError("Unexpected timeline")
out_buf.write(dec[fnt_start:r.tell()])

# Objects
EV_NAMES = {0:'Create',1:'Destroy',2:'Alarm',3:'Step',4:'Collision',5:'Keyboard',6:'Mouse',7:'Other',8:'Draw',9:'KeyPress',10:'KeyRelease',11:'Trigger'}
obj_ver = r.u32(); obj_cnt = r.u32()
out_buf.write(struct.pack('<II', obj_ver, obj_cnt))
p_obj = 0
for _ in range(obj_cnt):
    ex = r.bool()
    out_buf.write(struct.pack('<I', 1 if ex else 0))
    if not ex: continue
    name = r.str(); ver = r.u32(); hdr = r.bytes(28); ev_types = r.u32()
    nb = name.encode('latin1')
    out_buf.write(struct.pack('<I', len(nb)) + nb + struct.pack('<I', ver) + hdr + struct.pack('<I', ev_types))
    for ev_t in range(ev_types + 1):
        while True:
            ev_num = r.i32()
            out_buf.write(struct.pack('<i', ev_num))
            if ev_num == -1: break
            loc = f"{name} ({EV_NAMES.get(ev_t, str(ev_t))}:{ev_num})"
            act_ver = r.u32(); act_cnt = r.u32()
            out_buf.write(struct.pack('<II', act_ver, act_cnt))
            for _ in range(act_cnt):
                aver = r.u32(); lib_id = r.u32(); act_id = r.u32(); act_kind = r.u32()
                b1 = r.u32(); b2 = r.u32(); b3 = r.u32(); exec_type = r.u32()
                fn_name = r.str(); fn_code = r.str()
                arg_cnt = r.u32(); types_len = r.u32()
                arg_types = [r.u32() for _ in range(types_len)]
                applies = r.i32(); rel = r.u32(); vals_len = r.u32()
                arg_vals = [r.bytes(r.u32()) for _ in range(vals_len)]
                neg = r.u32()
                if exec_type == 2 and len(arg_vals) > 0 and len(arg_vals[0]) > 0:
                    code = arg_vals[0].decode('latin1')
                    nc = apply_translations(loc, code)
                    nc = apply_centering(nc)
                    if nc != code:
                        arg_vals[0] = nc.encode('latin1')
                        p_obj += 1
                out_buf.write(struct.pack('<IIIIIIII', aver, lib_id, act_id, act_kind, b1, b2, b3, exec_type))
                fnb = fn_name.encode('latin1'); fcb = fn_code.encode('latin1')
                out_buf.write(struct.pack('<I', len(fnb)) + fnb + struct.pack('<I', len(fcb)) + fcb)
                out_buf.write(struct.pack('<II', arg_cnt, types_len))
                for t in arg_types: out_buf.write(struct.pack('<I', t))
                out_buf.write(struct.pack('<iII', applies, rel, vals_len))
                for vd in arg_vals: out_buf.write(struct.pack('<I', len(vd)) + vd)
                out_buf.write(struct.pack('<I', neg))

out_buf.write(dec[r.tell():])
new_dec = out_buf.getvalue()
print(f"Patched {p_scr} scripts, {p_obj} object blocks.")

new_enc = bytearray(len(new_dec))
for i in range(len(new_dec)):
    new_enc[i] = mt[(new_dec[i] + (p + i)) & 0xFF]

new_gd = gd[:p] + bytes(new_enc)
new_gd_comp = zlib.compress(new_gd, 9)
new_exe = exe[:pos] + struct.pack('<I', len(new_gd_comp)) + new_gd_comp
with open(OUT_EXE, 'wb') as f:
    f.write(new_exe)
print(f"Successfully built {OUT_EXE} ({len(new_exe)} bytes)")
