# 야쿠자 드라이빙 (ヤクザドライビング)

도쿄를 달리는 브라우저 드라이빙 게임입니다. Three.js와 GLSL로 만들었고 빌드 과정이 없습니다.

- 시부야, 스카이트리, 레인보우 브리지, 오다이바, 하코네 고갯길, 야간 서킷
- 30분에 하루가 지나는 낮과 밤, 비와 젖은 도로 반사
- Blender로 모델링한 외벽 12종, 상점가, 발코니, 옥상 설비
- 1대1 레이스, 의뢰, 프리 모드, 스카이트리 전망대

## 실행

`file://`로는 열리지 않습니다. 로컬 서버를 켜 주세요.

```bash
python3 -m http.server 8000
```

브라우저에서 http://localhost:8000 을 엽니다. Three.js는 CDN에서 불러오므로 인터넷이 필요합니다.

## 주요 조작

| 키 | 동작 |
|---|---|
| K | 시간 바꾸기 (아침·낮·노을·밤) |
| T | 휴대폰 (의뢰·설정) |
| N | 지도 |
| F | 차에서 내리기 / 타기 |
| V | 목소리 끄기 |

전체 조작법은 게임 안의 "조작법" 버튼에 있습니다.

## 레포에 없는 파일

저작권 때문에 아래 파일은 넣지 않았습니다. 없어도 게임은 실행되며 기본 차와 캐릭터가 나옵니다.

- `music/`: 음원과 커버. `music/playlist.json`에 `[{"title": "제목", "artist": "이름", "file": "song.mp3"}]` 형식으로 자기 곡을 넣을 수 있습니다.
- `video/`: 전광판 영상
- `cars/supra.glb`, `chars3d/jotaro.glb`: 외부 3D 모델

온라인 멀티플레이는 Claude 아티팩트에서만 동작합니다.

## 건물 다시 만들기

Blender 파이썬 모듈로 외벽을 굽습니다. 레포 폴더에서 실행하세요.

```bash
pip install bpy OpenEXR opencv-python numpy
python3 blend/facades.py 0 1 2 3 4 5 6 7 8 9 10 11
python3 blend/store.py
python3 blend/props.py
```
