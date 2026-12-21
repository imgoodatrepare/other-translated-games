# Other Translated Games (Korean Patches)

개인적으로 한국어로 번역한 소규모 인디/프리웨어 게임 모음 리포지토리입니다.
간단한 게임들이라 우제트아이 만큼 자세한 검수는 하지 않았습니다. 혹시 이상한 부분 있다면 제보 바랍니다.

---

## 수록 게임 목록

### 1. Hyper Princess Pitch (v1.7)
* **경로**: [`hyper-princess-pitch/`](./hyper-princess-pitch)
* **원작자**: Daniel Remar (Remar Games, 2011 / v1.7 2022)
* **음악**: Niklas Ström
* **성우**: Camila Dalence (Princess Pitch), Fredrik Andreasson (Mecha Santa), Anastasia Matuszewski (Goddess)
* **실행 방법**: `hyper-princess-pitch/pitch_kr.exe` 실행 (`kr_font_w.png`, `kr_font_g.png`와 같은 폴더에 위치해야 합니다.)
* **패치 내용**:
  * 메뉴, 난이도, 옵션, 도움말, 프로팁, 적 도감(37종), 인트로/보스/여신 대사, 스테이지 클리어, 하이쿠, 엔딩 등 **509개 문자열** 한국어 번역
  * Game Maker 7.0 런타임(`pitch gm7.exe`)용 12×12 CP949 도트 폰트 아틀라스(`sprite_add`) 및 중앙 정렬 보정 적용

### 2. Garden Gnome Carnage (2022 Update)
* **경로**: [`garden-gnome-carnage/`](./garden-gnome-carnage)
* **원작자**: Daniel Remar (Remar Games, 2007 / 2022)
* **음악**: Magnus "SoulEye" Pålsson, Jacob Wallén
* **실행 방법**: `garden-gnome-carnage/ggc_kr.exe` 실행 (`kr_font_*.png`, `kr_bg_*.png`와 같은 폴더에 위치해야 합니다.)
* **패치 내용**:
  * 메인 메뉴, 일시정지 메뉴, 프로팁(16종), 초보자 안내 문구 등 **30개 코드 문자열** 한국어 번역
  * 시작 조작 안내(`bg_instructions`) 및 게임 정보 3페이지(`bg_info`, `bg_info2`, `bg_info3`) **배경 이미지 한국어 리터칭** 및 `background_replace` 적용
  * 12×12 / 18×18 도트 폰트 아틀라스(골드 웨이브 애니메이션 포함) 적용

---

## 라이선스 및 출처 (License & Credits)

두 게임 모두 Remar Games의 무료 프리웨어이며, 각 게임 폴더 내 `source code/LEGAL.txt` 라이선스에 따라 **비상업적 목적의 코드 수정, 하드코딩 번역 및 무료 재배포가 허용**되어 있습니다.  
원작의 모든 저작권과 IP는 **Daniel Remar (Remar Games)**에 있으며, 상업적 판매 및 광고 목적의 재배포는 금지됩니다.
