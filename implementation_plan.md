# 단계별 구현 계획

## 🎯 전체 로드맵

```
Phase 1: MVP (Week 1-2)          ████████░░░░░░░░░░
Phase 2: 자동화 (Week 3-6)       ░░░░░░░░████████░░
Phase 3: 최적화 (Week 7-10)      ░░░░░░░░░░░░████░░
Phase 4: SaaS 준비 (Week 11-16)  ░░░░░░░░░░░░░░████
```

---

## Phase 1: MVP (최소 기능 제품)

**기간**: 1-2주  
**목표**: PPT → 영상 기본 변환 성공

### Week 1: 코어 기능 구현

#### Day 1-2: 프로젝트 셋업
```bash
# 작업 항목
□ 프로젝트 구조 생성
  └── eva/
      ├── __init__.py
      ├── agent.py
      ├── analyzer.py
      ├── script_generator.py
      ├── voice_synthesizer.py
      └── video_compositor.py

□ 의존성 설치
  - python-pptx
  - anthropic
  - requests
  - moviepy
  - python-dotenv

□ .env 파일 설정
  - ANTHROPIC_API_KEY
  - TYPECAST_API_KEY

□ 기본 테스트 작성
```

**예상 시간**: 4-6시간

---

#### Day 3-4: ContentAnalyzer 구현

```python
# eva/analyzer.py

class ContentAnalyzer:
    """PPT 내용 분석기"""
    
    def __init__(self):
        pass
    
    def parse_ppt(self, ppt_path: str) -> ParsedContent:
        """PPT 파싱"""
        # TODO: python-pptx로 슬라이드 추출
        pass
    
    def analyze_structure(self, content: ParsedContent) -> Structure:
        """구조 분석"""
        # TODO: 슬라이드 타입 분류
        pass
```

**구현 체크리스트**:
```
□ PPT 파일 열기
□ 슬라이드 제목 추출
□ 슬라이드 본문 추출
□ 스피커 노트 추출
□ 이미지 추출 (선택)
□ 슬라이드 타입 분류 (title/content/conclusion)
□ 단위 테스트 작성
```

**예상 시간**: 6-8시간

**테스트**:
```python
def test_parse_ppt():
    analyzer = ContentAnalyzer()
    content = analyzer.parse_ppt("test.pptx")
    
    assert len(content.slides) > 0
    assert content.slides[0].title is not None
```

---

#### Day 5-6: ScriptGenerator 구현

```python
# eva/script_generator.py

class ScriptGenerator:
    """스크립트 생성기"""
    
    def __init__(self, anthropic_client):
        self.client = anthropic_client
    
    def generate(self, content: ParsedContent) -> List[Script]:
        """스크립트 생성"""
        # TODO: Claude API 호출
        pass
    
    def _build_prompt(self, slide: Slide) -> str:
        """프롬프트 생성"""
        # TODO: 효과적인 프롬프트 작성
        pass
```

**구현 체크리스트**:
```
□ Claude API 연동
□ 프롬프트 템플릿 작성
□ 슬라이드별 스크립트 생성
□ 톤(tone) 자동 결정
□ 스크립트 길이 제어
□ 에러 핸들링
□ 단위 테스트
```

**예상 시간**: 8-10시간

**프롬프트 예시**:
```python
PROMPT_TEMPLATE = """
다음 슬라이드 내용을 자연스러운 음성 스크립트로 변환하세요.

<slide>
제목: {title}
내용: {content}
</slide>

<요구사항>
- 톤: {tone}
- 길이: 30-60초
- 스타일: 대화체, 존댓말
</요구사항>

스크립트만 출력:
"""
```

---

### Week 2: 영상 생성 완성

#### Day 7-8: VoiceSynthesizer 구현

```python
# eva/voice_synthesizer.py

class VoiceSynthesizer:
    """음성 합성기"""
    
    def __init__(self, provider: str = "typecast"):
        self.provider = provider
    
    def synthesize(self, scripts: List[Script]) -> List[AudioFile]:
        """음성 합성"""
        # TODO: TTS API 호출
        pass
    
    def _call_typecast_api(self, text: str) -> bytes:
        """Typecast API 호출"""
        # TODO: API 연동
        pass
```

**구현 체크리스트**:
```
□ Typecast API 연동
□ 음성 파일 생성
□ 음성 파일 저장
□ 음성 길이 측정
□ 에러 핸들링 및 재시도
□ gTTS 폴백 구현
□ 단위 테스트
```

**예상 시간**: 6-8시간

---

#### Day 9-10: VideoCompositor 구현

```python
# eva/video_compositor.py

class VideoCompositor:
    """영상 합성기"""
    
    def compose(self, slides, audios) -> str:
        """영상 합성"""
        # TODO: MoviePy로 영상 생성
        pass
    
    def _slides_to_images(self, slides) -> List[str]:
        """슬라이드 → 이미지"""
        # TODO: LibreOffice 변환
        pass
```

**구현 체크리스트**:
```
□ PPT → PDF 변환 (LibreOffice)
□ PDF → 이미지 변환 (ImageMagick/Pillow)
□ 이미지 + 음성 클립 생성
□ 클립 연결
□ 영상 파일 출력 (MP4)
□ 품질 설정 (1080p, 24fps)
□ 단위 테스트
```

**예상 시간**: 8-10시간

---

#### Day 11-12: EducationVideoAgent 통합

```python
# eva/agent.py

class EducationVideoAgent:
    """메인 에이전트"""
    
    def __init__(self):
        self.analyzer = ContentAnalyzer()
        self.script_generator = ScriptGenerator()
        self.voice_synthesizer = VoiceSynthesizer()
        self.video_compositor = VideoCompositor()
    
    def run(self, ppt_path: str) -> str:
        """전체 파이프라인 실행"""
        # 1. 분석
        content = self.analyzer.parse_ppt(ppt_path)
        
        # 2. 스크립트
        scripts = self.script_generator.generate(content)
        
        # 3. 음성
        audios = self.voice_synthesizer.synthesize(scripts)
        
        # 4. 영상
        video_path = self.video_compositor.compose(content.slides, audios)
        
        return video_path
```

**구현 체크리스트**:
```
□ 전체 파이프라인 연결
□ 로깅 시스템 추가
□ 진행 상황 표시
□ 에러 핸들링
□ 최종 통합 테스트
□ 샘플 PPT로 테스트
```

**예상 시간**: 6-8시간

---

#### Day 13-14: MVP 테스트 및 개선

```bash
# 테스트 시나리오
□ 샘플 PPT 1: 10 슬라이드
□ 샘플 PPT 2: 5 슬라이드
□ 샘플 PPT 3: 20 슬라이드

# 검증 항목
□ 스크립트 품질
□ 음성 자연스러움
□ 영상 싱크
□ 전체 소요 시간
□ 에러 발생 여부
```

**예상 시간**: 8-10시간

---

### Phase 1 완료 기준

```
✅ PPT → 영상 변환 성공
✅ 한국어 음성 품질 만족
✅ 에러 없이 완료
✅ 소요 시간 15분 이내 (10 슬라이드 기준)
```

---

## Phase 2: 자동화 및 확장

**기간**: 3-6주  
**목표**: Notion 연동, 배치 처리, 품질 향상

### Week 3-4: Notion 연동

#### Notion API 셋업

```python
# eva/notion_integration.py

from notion_client import Client

class NotionIntegration:
    """Notion 연동"""
    
    def __init__(self, token: str):
        self.client = Client(auth=token)
    
    def fetch_content(self, database_id: str) -> List[dict]:
        """Notion DB에서 콘텐츠 가져오기"""
        # TODO: 쿼리 및 파싱
        pass
    
    def create_ppt_from_notion(self, content: dict) -> str:
        """Notion → PPT 생성"""
        # TODO: python-pptx로 자동 생성
        pass
```

**구현 항목**:
```
□ Notion API 연동
□ 데이터베이스 쿼리
□ 콘텐츠 구조 파싱
□ PPT 자동 생성
□ 메타데이터 저장
□ 통합 테스트
```

**예상 시간**: 2주 (40시간)

---

### Week 5-6: 배치 처리

```python
# eva/batch_processor.py

class BatchProcessor:
    """배치 처리기"""
    
    def __init__(self, agent: EducationVideoAgent):
        self.agent = agent
    
    def process_multiple(self, ppt_files: List[str]) -> List[str]:
        """여러 PPT 동시 처리"""
        # TODO: 병렬 처리
        pass
```

**구현 항목**:
```
□ 병렬 처리 구현 (ThreadPoolExecutor)
□ 진행 상황 추적
□ 실패 시 재시도
□ 결과 리포트 생성
□ 이메일 알림 (선택)
```

**예상 시간**: 2주 (40시간)

---

## Phase 3: 최적화

**기간**: 7-10주  
**목표**: 성능, 품질, 사용성 향상

### Week 7-8: 성능 최적화

```python
# 캐싱
from functools import lru_cache

@lru_cache(maxsize=100)
def generate_script(content: str) -> str:
    # 같은 콘텐츠는 재사용
    pass

# 배치 API 호출
def generate_scripts_batch(slides: List[str]) -> List[str]:
    # 한 번에 여러 슬라이드 처리
    pass
```

**최적화 항목**:
```
□ API 호출 최소화
□ 병렬 처리 개선
□ 캐싱 시스템
□ 메모리 사용 최적화
□ 디스크 I/O 최적화
```

**목표**:
- 처리 속도 50% 향상
- API 비용 30% 절감

**예상 시간**: 2주 (40시간)

---

### Week 9-10: 품질 향상

```python
# 품질 분석기
class QualityAnalyzer:
    def analyze_script(self, script: str) -> dict:
        """스크립트 품질 분석"""
        return {
            "readability": self._check_readability(script),
            "length": self._check_length(script),
            "tone_consistency": self._check_tone(script)
        }
    
    def analyze_video(self, video_path: str) -> dict:
        """영상 품질 분석"""
        return {
            "audio_sync": self._check_sync(video_path),
            "resolution": self._check_resolution(video_path),
            "file_size": self._check_size(video_path)
        }
```

**품질 개선 항목**:
```
□ 스크립트 품질 자동 검증
□ 음성-영상 싱크 개선
□ 자막 자동 생성
□ 전환 효과 추가
□ 인트로/아웃트로 추가
```

**예상 시간**: 2주 (40시간)

---

## Phase 4: SaaS 준비

**기간**: 11-16주  
**목표**: 웹 서비스화, 멀티 테넌시

### Week 11-13: 웹 API 개발

```python
# api/main.py

from fastapi import FastAPI, UploadFile

app = FastAPI()

@app.post("/api/v1/videos/create")
async def create_video(file: UploadFile):
    """PPT 업로드 → 영상 생성"""
    
    # 1. 파일 저장
    ppt_path = await save_upload(file)
    
    # 2. 에이전트 실행
    agent = EducationVideoAgent()
    video_path = agent.run(ppt_path)
    
    # 3. 결과 반환
    return {"video_url": video_path}

@app.get("/api/v1/videos/{video_id}/status")
async def get_status(video_id: str):
    """영상 생성 상태 확인"""
    # TODO: 상태 조회
    pass
```

**API 개발 항목**:
```
□ FastAPI 셋업
□ 파일 업로드 엔드포인트
□ 비동기 처리 (Celery)
□ 상태 추적
□ 웹훅 알림
□ API 문서 (Swagger)
```

**예상 시간**: 3주 (60시간)

---

### Week 14-15: 웹 UI 개발

```javascript
// frontend/src/App.jsx

function VideoCreator() {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState('idle');
  
  const handleUpload = async () => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('/api/v1/videos/create', {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    pollStatus(data.video_id);
  };
  
  return (
    <div>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={handleUpload}>영상 생성</button>
      {status === 'processing' && <Progress />}
    </div>
  );
}
```

**UI 개발 항목**:
```
□ React 프론트엔드
□ 파일 업로드 UI
□ 진행 상황 표시
□ 결과 미리보기
□ 설정 옵션 (보이스, 톤 등)
□ 히스토리 관리
```

**예상 시간**: 2주 (40시간)

---

### Week 16: 배포 및 테스트

```yaml
# docker-compose.yml

version: '3.8'

services:
  api:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
  
  worker:
    build: ./backend
    command: celery -A tasks worker
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
  
  redis:
    image: redis:alpine
```

**배포 항목**:
```
□ Docker 컨테이너화
□ AWS/GCP 배포
□ CI/CD 파이프라인
□ 모니터링 (Sentry, Datadog)
□ 로드 테스트
□ 보안 감사
```

**예상 시간**: 1주 (20시간)

---

## 📊 개발 리소스 계획

### 인력

| Phase | 역할 | 투입 시간 |
|-------|------|----------|
| Phase 1 | 개발자 1명 | 80시간 |
| Phase 2 | 개발자 1명 | 80시간 |
| Phase 3 | 개발자 1명 | 80시간 |
| Phase 4 | 개발자 1-2명 | 120시간 |

### 비용 (API)

| 항목 | Phase 1 | Phase 2-3 | Phase 4 |
|------|---------|-----------|---------|
| Claude API | $10 | $50 | $100 |
| Typecast | $30 | $99 | $99 |
| 서버 | - | - | $50 |
| **Total** | **$40** | **$149** | **$249** |

---

## ✅ 마일스톤

### Milestone 1: MVP 완성
**기한**: Week 2  
**성공 기준**:
- [ ] PPT → 영상 변환 작동
- [ ] 10 슬라이드 15분 내 처리
- [ ] 한국어 음성 만족

### Milestone 2: 자동화 완성
**기한**: Week 6  
**성공 기준**:
- [ ] Notion 자동 연동
- [ ] 배치 처리 가능
- [ ] 100 슬라이드 처리 검증

### Milestone 3: 최적화 완성
**기한**: Week 10  
**성공 기준**:
- [ ] 처리 속도 50% 향상
- [ ] 품질 점수 90점 이상
- [ ] API 비용 30% 절감

### Milestone 4: SaaS 론칭
**기한**: Week 16  
**성공 기준**:
- [ ] 웹 UI 공개
- [ ] 10명 베타 테스터
- [ ] 배포 완료

---

## 🚨 리스크 관리

### 기술적 리스크

| 리스크 | 확률 | 영향 | 대응 방안 |
|--------|------|------|-----------|
| API 장애 | 중 | 높음 | 폴백 시스템 (gTTS) |
| 품질 불만족 | 중 | 중 | A/B 테스트, 개선 |
| 성능 문제 | 낮 | 중 | 병렬 처리, 캐싱 |
| 보안 취약점 | 낮 | 높음 | 보안 감사, HTTPS |

### 일정 리스크

| 리스크 | 확률 | 대응 방안 |
|--------|------|-----------|
| Phase 1 지연 | 낮 | 기능 축소 |
| Phase 4 지연 | 중 | 우선순위 조정 |
| 리소스 부족 | 중 | 외주 고려 |

---

## 📈 다음 단계

### Immediate (지금 바로)
1. Phase 1 Day 1-2 시작
2. 프로젝트 구조 생성
3. API 키 발급

### Short-term (1-2주)
1. MVP 완성
2. 첫 영상 생성 성공
3. 피드백 수집

### Medium-term (1-3개월)
1. Notion 연동
2. 배치 처리
3. 품질 최적화

### Long-term (3-6개월)
1. 웹 서비스화
2. 베타 론칭
3. 사용자 확보

---

**다음 문서**: [CODE_STRUCTURE.md](./CODE_STRUCTURE.md) - 코드 구조 설명