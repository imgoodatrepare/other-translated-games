import os
from PIL import Image, ImageDraw, ImageFont

ORIG_DIR = '/mnt/c/Users/안현욱/.gemini/antigravity/scratch/ggc-kr/orig_bgs'
OUT_DIR = '/mnt/e/ggc'

font_reg = ImageFont.truetype('/mnt/c/Windows/Fonts/malgun.ttf', 15)
font_bold = ImageFont.truetype('/mnt/c/Windows/Fonts/malgunbd.ttf', 16)
font_inst = ImageFont.truetype('/mnt/c/Windows/Fonts/malgunbd.ttf', 20)
font_inst_sm = ImageFont.truetype('/mnt/c/Windows/Fonts/malgunbd.ttf', 18)

# 1. bg_instructions.png (533x413)
im = Image.open(os.path.join(ORIG_DIR, 'bg_instructions.png')).convert('RGB')
d = ImageDraw.Draw(im)
# Erase English text regions (pure black)
d.rectangle([0, 175, 145, 225], fill=(0, 0, 0))       # "Grab bricks"
d.rectangle([360, 92, 533, 130], fill=(0, 0, 0))      # "Call airstrike"
d.rectangle([350, 180, 533, 290], fill=(0, 0, 0))     # "Don't let the elves reach the chimney!"
d.rectangle([175, 355, 260, 413], fill=(0, 0, 0))     # "Steer house"

def draw_center(draw, cx, y, text, font, fill):
    bb = draw.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0]
    draw.text((cx - tw // 2, y), text, font=font, fill=fill)

draw_center(d, 72, 182, "벽돌 집기", font_inst, (255, 255, 255))
draw_center(d, 448, 98, "공습 호출", font_inst, (255, 255, 255))
draw_center(d, 442, 195, "엘프들이 굴뚝에", font_inst_sm, (255, 255, 255))
draw_center(d, 442, 220, "닿지 않게 막으세요!", font_inst_sm, (255, 255, 255))
draw_center(d, 217, 362, "건물", font_inst_sm, (255, 255, 255))
draw_center(d, 217, 384, "조종", font_inst_sm, (255, 255, 255))
im.save(os.path.join(OUT_DIR, 'kr_bg_instructions.png'))
print("Saved kr_bg_instructions.png")

# Helper: restore horizontal striped background in a rectangle by sampling x=2 of each row
def clear_striped_rect(img, x0, y0, x1, y1, sample_x=2):
    px = img.load()
    for y in range(y0, y1):
        col = px[sample_x, y]
        for x in range(x0, x1):
            px[x, y] = col

# 2. bg_info.png (640x480)
im1 = Image.open(os.path.join(ORIG_DIR, 'bg_info.png')).convert('RGB')
clear_striped_rect(im1, 15, 58, 632, 422, sample_x=4)
d1 = ImageDraw.Draw(im1)

# Colors matching original
c_bg_hdr = (60, 210, 90)
c_bg_txt = (45, 190, 75)
c_gp_hdr = (210, 220, 60)
c_gp_txt = (195, 200, 50)
c_gp_hi  = (60, 230, 230)
c_sc_hdr = (60, 215, 215)
c_sc_txt = (50, 195, 200)

y = 62
d1.text((20, y), "배경 이야기", font=font_bold, fill=c_bg_hdr); y += 22
for line in [
    "정원 요정들은 연말 휴일을 싫어합니다. 대도시의 정원 요정인 당신은",
    "굴뚝으로 선물을 넣으려고 고층 빌딩을 기어오르는 얄미운 엘프들에게",
    "질려버렸습니다. 당신은 빌딩에 무선 조종 바퀴를 달고 굴뚝에 번지 로프를",
    "묶었습니다. 이번 연말엔 엘프들이 날아다닐 겁니다. 당신이 정원 요정입니다."
]:
    d1.text((20, y), line, font=font_reg, fill=c_bg_txt); y += 20

y = 186
d1.text((20, y), "게임 방법", font=font_bold, fill=c_gp_hdr); y += 22
d1.text((20, y), "번지 로프로 매달린 고층 빌딩을 좌우 방향키로 조종합니다. 건물을", font=font_reg, fill=c_gp_txt); y += 20
d1.text((20, y), "좌우로 움직여 요정을 흔들어 엘프들이 굴뚝에 닿기 전에 날려버리세요.", font=font_reg, fill=c_gp_txt); y += 20
d1.text((20, y), "스페이스바로 건물에서 벽돌을 뜯어 던지거나, Shift 또는 Enter 키로", font=font_reg, fill=c_gp_txt); y += 20
d1.text((20, y), "공습을 호출할 수도 있습니다. 날아오는 썰매를 조심하세요. 지붕에 착지하면", font=font_reg, fill=c_gp_txt); y += 20
d1.text((20, y), "엘프들이 뛰어내려 로프를 풀어버립니다.", font=font_reg, fill=c_gp_txt); y += 20

y = 320
d1.text((20, y), "점수 획득", font=font_bold, fill=c_sc_hdr); y += 22
for line in [
    "어떤 수단으로든 엘프나 썰매를 더 빠르게 날려 보낼수록 더 많은 점수를",
    "얻습니다. 선물 보따리를 멘 엘프를 화면 밖으로 날리면 250점의 보너스를",
    "받습니다. 날아간 엘프가 썰매에 부딪히거나(또는 그 반대), 썰매끼리",
    "부딪히면 콤보가 시작되어 훨씬 더 높은 점수를 획득할 수 있습니다."
]:
    d1.text((20, y), line, font=font_reg, fill=c_sc_txt); y += 20

im1.save(os.path.join(OUT_DIR, 'kr_bg_info.png'))
print("Saved kr_bg_info.png")

# 3. bg_info2.png (640x480)
im2 = Image.open(os.path.join(ORIG_DIR, 'bg_info2.png')).convert('RGB')
clear_striped_rect(im2, 50, 58, 250, 86, sample_x=4)
d2 = ImageDraw.Draw(im2)
d2.text((58, 60), "해금된 프로팁", font=font_bold, fill=(210, 220, 60))
im2.save(os.path.join(OUT_DIR, 'kr_bg_info2.png'))
print("Saved kr_bg_info2.png")

# 4. bg_info3.png (640x480)
im3 = Image.open(os.path.join(ORIG_DIR, 'bg_info3.png')).convert('RGB')
clear_striped_rect(im3, 40, 44, 600, 68, sample_x=4)    # "RATHER CREDITS"
clear_striped_rect(im3, 80, 96, 560, 198, sample_x=4)   # Top credits
clear_striped_rect(im3, 60, 222, 580, 360, sample_x=4)  # Voice talent
clear_striped_rect(im3, 140, 392, 475, 462, sample_x=4) # Thanks to (avoid candy cane at x>=475)
d3 = ImageDraw.Draw(im3)

c_gold = (210, 200, 90)
c_teal = (60, 210, 190)

draw_center(d3, 320, 44, "제작진", font_bold, c_gold)
draw_center(d3, 320, 100, "기획, 코드, 일부 음악, 그래픽 & 효과음 편집: Daniel Remar", font_reg, c_gold)
draw_center(d3, 320, 124, "어쩌다 프로듀서: Joel Nyström", font_reg, c_gold)
draw_center(d3, 320, 148, '음악: Magnus "SoulEye" Pålsson, Jacob Wallén', font_reg, c_gold)

draw_center(d3, 320, 226, '목소리 "재능" 기부:', font_bold, c_gold)
draw_center(d3, 320, 250, "고양이 & 각종 단역: Joel Nyström", font_reg, c_teal)
draw_center(d3, 320, 272, "낙하산 선물 요원들: Linus Sjöholm", font_reg, c_teal)
draw_center(d3, 320, 294, "크록, 사이보네이터 & 고텐클리스: Johannes Helgesson", font_reg, c_teal)
draw_center(d3, 320, 316, "프린세스 피치: Camila Dalence", font_reg, c_teal)
draw_center(d3, 320, 338, "어퍼커트: Eric Thelander", font_reg, c_teal)

draw_center(d3, 310, 398, "감사한 분들:", font_bold, c_gold)
draw_center(d3, 310, 422, "Jesper Bylund, Mattias Manilla, Eo,", font_reg, c_teal)
draw_center(d3, 310, 442, "Unnar Freyr Hlynsson", font_reg, c_teal)

im3.save(os.path.join(OUT_DIR, 'kr_bg_info3.png'))
print("Saved kr_bg_info3.png")
