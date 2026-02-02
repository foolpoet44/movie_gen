# Education Video Agent (EVA)

> PPT를 전문가급 교육 영상으로 자동 변환하는 지능형 에이전트

## 🎯 프로젝트 목표

**"Do it once, automate it forever"**

- PPT 업로드 한 번으로 완성된 교육 영상 생성
- 수동 작업 제로, 클릭 제로
- 한국어 최적화 음성 나레이션
- API 기반 완전 자동화

## ✨ 핵심 기능

### 1. 자동 분석
```
PPT 업로드
  ↓
내용 구조 자동 파악
  ↓
슬라이드별 스크립트 생성
```

### 2. 스마트 나레이션
- 슬라이드 위치별 톤 자동 조절
  - 도입: 밝고 친근하게
  - 본문: 명확하고 전문적으로
  - 마무리: 동기부여 톤
- 자연스러운 쉼과 강조

### 3. 자동 영상 합성
- 슬라이드 + 음성 자동 결합
- 최적 타이밍 조절
- MP4 출력

## 🏗️ 시스템 구성

```
┌─────────────┐
│   Notion    │ (선택사항)
│  Content DB │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│     PPT     │
│   Upload    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│  Education Video Agent  │
│  ─────────────────────  │
│  • Content Analyzer     │
│  • Script Generator     │
│  • Voice Synthesizer    │
│  • Video Compositor     │
└──────┬──────────────────┘
       │
       ▼
┌─────────────┐
│  MP4 Video  │
│   Output    │
└─────────────┘
```

## 🚀 빠른 시작

### 설치
```bash
pip install -r requirements.txt
```

### 설정
```bash
# .env 파일 생성
ANTHROPIC_API_KEY=your_key_here
TYPECAST_API_KEY=your_key_here  # 또는 ELAI_API_KEY
```

### 실행
```python
from eva import EducationVideoAgent

agent = EducationVideoAgent()
video_url = agent.run("./my_presentation.pptx")

print(f"완성: {video_url}")
```

## 📊 지원 기능

| 기능 | 상태 | 설명 |
|------|------|------|
| PPT 파싱 | ✅ | python-pptx 기반 |
| 스크립트 생성 | ✅ | Claude AI 활용 |
| 한국어 TTS | ✅ | Typecast/Elai 지원 |
| 영상 합성 | ✅ | MoviePy 기반 |
| Notion 연동 | 🔄 | 개발 예정 |
| 배치 처리 | 🔄 | 개발 예정 |
| 웹 UI | 📋 | 계획 중 |

## 🎨 사용 사례

### Case 1: 단일 영상 생성
```python
agent = EducationVideoAgent()
agent.run("리더십교육.pptx", output="typecast")
```

### Case 2: 배치 생성
```python
ppt_files = ["module1.pptx", "module2.pptx", "module3.pptx"]

for ppt in ppt_files:
    agent.run(ppt)
```

### Case 3: Notion 자동화
```python
# Notion DB에서 자동으로 PPT 생성 후 영상화
agent.run_from_notion(database_id="your_db_id")
```

## 📈 성능

| 항목 | 수치 |
|------|------|
| 처리 속도 | 슬라이드 1개당 ~30초 |
| 영상 품질 | 1080p (설정 가능) |
| 음성 품질 | 전문가급 (Typecast) |
| 지원 언어 | 한국어 (확장 가능) |

## 🛠️ 기술 스택

### Core
- **Python 3.9+**
- **Claude AI (Anthropic)**: 스크립트 생성
- **python-pptx**: PPT 파싱
- **MoviePy**: 영상 합성

### TTS Options
- **Typecast API**: 한국어 최고 품질
- **Elai.io API**: 빠른 처리
- **gTTS**: 무료 옵션 (품질 낮음)

### Optional
- **Notion API**: 콘텐츠 관리
- **FastAPI**: 웹 서비스화
- **Docker**: 배포

## 📁 프로젝트 구조

```
education-video-agent/
├── eva/
│   ├── __init__.py
│   ├── agent.py              # 메인 에이전트
│   ├── analyzer.py           # 내용 분석
│   ├── script_generator.py   # 스크립트 생성
│   ├── voice_synthesizer.py  # 음성 합성
│   └── video_compositor.py   # 영상 합성
├── tests/
│   └── test_agent.py
├── examples/
│   └── sample.pptx
├── docs/
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   └── API_INTEGRATION.md
├── requirements.txt
├── .env.example
└── README.md
```

## 🎯 로드맵

### Phase 1: MVP (현재)
- [x] 기본 PPT → 영상 변환
- [x] Claude 기반 스크립트 생성
- [x] Typecast 연동

### Phase 2: 자동화 (1-2개월)
- [ ] Notion 자동 연동
- [ ] 배치 처리 기능
- [ ] 품질 자동 검증

### Phase 3: 확장 (3-6개월)
- [ ] 웹 UI 개발
- [ ] 다국어 지원
- [ ] 템플릿 시스템

### Phase 4: SaaS (6-12개월)
- [ ] 멀티 테넌시
- [ ] API 서비스화
- [ ] 마켓플레이스

## 💡 설계 철학

### 1. 단순성
```python
# 이것만 하면 됨
agent.run("file.pptx")
```

### 2. 확장성
```python
# 원하면 커스터마이징 가능
agent.run("file.pptx", config={
    "voice": "professional_female",
    "tone": "serious",
    "speed": 1.1
})
```

### 3. 투명성
```python
# 모든 단계를 볼 수 있음
agent.run("file.pptx", verbose=True)
```

## 🤝 기여 방법

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

## 📄 라이선스

MIT License - 자유롭게 사용하세요!

## 📞 문의

- **개발자**: CSP (Creative Solution Provider)
- **이메일**: [your-email]
- **GitHub**: [your-github]

## 🙏 감사의 말

- Anthropic (Claude AI)
- Typecast (한국어 TTS)
- python-pptx community
- MoviePy developers

---

**"사람에 대한 이해를 시스템으로 구현한다"**

Made with ❤️ by CSP