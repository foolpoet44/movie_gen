# 시스템 아키텍처

## 🏛️ 전체 구조

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface Layer                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  CLI Tool    │  │  Python API  │  │  Web UI      │      │
│  │              │  │              │  │  (Future)    │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
└─────────┼──────────────────┼──────────────────┼─────────────┘
          │                  │                  │
          └──────────────────┼──────────────────┘
                             │
┌─────────────────────────────┼─────────────────────────────────┐
│                    Core Agent Layer                           │
│                             │                                 │
│  ┌──────────────────────────▼──────────────────────────────┐ │
│  │         EducationVideoAgent (Main Orchestrator)         │ │
│  └──────────────────────────┬──────────────────────────────┘ │
│                             │                                 │
│         ┌───────────────────┼───────────────────┐            │
│         │                   │                   │            │
│    ┌────▼─────┐      ┌─────▼──────┐     ┌─────▼──────┐     │
│    │ Content  │      │  Script    │     │   Video    │     │
│    │ Analyzer │      │ Generator  │     │ Compositor │     │
│    └────┬─────┘      └─────┬──────┘     └─────┬──────┘     │
│         │                   │                   │            │
└─────────┼───────────────────┼───────────────────┼────────────┘
          │                   │                   │
┌─────────┼───────────────────┼───────────────────┼────────────┐
│      External Services Layer│                   │            │
│         │                   │                   │            │
│    ┌────▼─────┐      ┌─────▼──────┐     ┌─────▼──────┐     │
│    │  Claude  │      │ Typecast/  │     │  MoviePy   │     │
│    │   API    │      │  Elai API  │     │  (Local)   │     │
│    └──────────┘      └────────────┘     └────────────┘     │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## 🔧 컴포넌트 설계

### 1. EducationVideoAgent (메인 오케스트레이터)

**역할**: 전체 파이프라인 조율

```python
class EducationVideoAgent:
    def __init__(self, config: Config):
        self.analyzer = ContentAnalyzer()
        self.script_generator = ScriptGenerator()
        self.voice_synthesizer = VoiceSynthesizer()
        self.video_compositor = VideoCompositor()
    
    def run(self, ppt_path: str) -> str:
        # 1. 분석
        content = self.analyzer.parse_ppt(ppt_path)
        structure = self.analyzer.analyze_structure(content)
        
        # 2. 스크립트 생성
        scripts = self.script_generator.generate(content, structure)
        
        # 3. 음성 합성
        audio_files = self.voice_synthesizer.synthesize(scripts)
        
        # 4. 영상 합성
        video_path = self.video_compositor.compose(
            slides=content.slides,
            audios=audio_files
        )
        
        return video_path
```

**책임**:
- 컴포넌트 초기화 및 설정
- 파이프라인 실행 순서 관리
- 에러 핸들링 및 로깅
- 결과물 반환

---

### 2. ContentAnalyzer (내용 분석기)

**역할**: PPT 파싱 및 구조 분석

```python
class ContentAnalyzer:
    def parse_ppt(self, ppt_path: str) -> ParsedContent:
        """PPT 파일을 파싱하여 구조화된 데이터로 변환"""
        prs = Presentation(ppt_path)
        
        slides = []
        for slide in prs.slides:
            slides.append({
                'title': self._extract_title(slide),
                'content': self._extract_content(slide),
                'notes': self._extract_notes(slide),
                'images': self._extract_images(slide)
            })
        
        return ParsedContent(slides=slides)
    
    def analyze_structure(self, content: ParsedContent) -> Structure:
        """콘텐츠 구조 분석"""
        return Structure(
            total_slides=len(content.slides),
            has_title_slide=self._check_title_slide(content),
            slide_types=self._classify_slides(content),
            estimated_duration=self._estimate_duration(content)
        )
```

**입력**: 
- PPT 파일 경로

**출력**: 
```python
{
    "slides": [
        {
            "index": 0,
            "title": "리더십의 본질",
            "content": "• 리더십은 영향력\n• 자발적 행동 유도",
            "notes": "스피커 노트 내용",
            "images": ["image1.png"],
            "type": "title|content|conclusion"
        }
    ],
    "metadata": {
        "total_slides": 10,
        "estimated_duration": 8.5  # 분
    }
}
```

---

### 3. ScriptGenerator (스크립트 생성기)

**역할**: Claude AI를 활용한 나레이션 스크립트 생성

```python
class ScriptGenerator:
    def __init__(self, client: Anthropic):
        self.client = client
        self.tone_map = {
            "title": "welcoming",
            "content": "professional",
            "conclusion": "motivating"
        }
    
    def generate(
        self, 
        content: ParsedContent,
        structure: Structure
    ) -> List[Script]:
        """각 슬라이드의 나레이션 스크립트 생성"""
        
        scripts = []
        for slide in content.slides:
            tone = self._determine_tone(slide, structure)
            
            prompt = self._build_prompt(slide, tone)
            
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
            
            script_text = response.content[0].text
            
            scripts.append(Script(
                slide_index=slide.index,
                text=script_text,
                tone=tone,
                estimated_duration=self._estimate_time(script_text)
            ))
        
        return scripts
```

**프롬프트 전략**:
```python
def _build_prompt(self, slide, tone):
    return f"""
다음 슬라이드 내용을 자연스러운 음성 스크립트로 변환하세요.

<slide>
제목: {slide.title}
내용: {slide.content}
</slide>

<요구사항>
- 톤: {tone}
- 길이: 30-60초
- 스타일: 대화체, 존댓말
- 한 문장: 15-20단어
</요구사항>

스크립트만 출력하세요:
"""
```

**출력**:
```python
[
    {
        "slide_index": 0,
        "text": "안녕하세요. 오늘은 리더십의 본질에 대해 알아보겠습니다.",
        "tone": "welcoming",
        "estimated_duration": 3.2  # 초
    }
]
```

---

### 4. VoiceSynthesizer (음성 합성기)

**역할**: TTS API를 통한 음성 파일 생성

```python
class VoiceSynthesizer:
    def __init__(self, provider: str = "typecast"):
        self.provider = provider
        if provider == "typecast":
            self.api = TypecastAPI()
        elif provider == "elai":
            self.api = ElaiAPI()
        else:
            self.api = GTTSFallback()
    
    def synthesize(self, scripts: List[Script]) -> List[AudioFile]:
        """스크립트를 음성 파일로 변환"""
        
        audio_files = []
        
        for script in scripts:
            # API 호출
            audio_data = self.api.text_to_speech(
                text=script.text,
                voice_id=self._select_voice(script.tone),
                speed=1.0
            )
            
            # 파일 저장
            audio_path = f"./output/audio_{script.slide_index}.mp3"
            self._save_audio(audio_data, audio_path)
            
            audio_files.append(AudioFile(
                path=audio_path,
                duration=self._get_duration(audio_path)
            ))
        
        return audio_files
```

**API 추상화**:
```python
class TTSProvider(ABC):
    @abstractmethod
    def text_to_speech(self, text: str, voice_id: str) -> bytes:
        pass

class TypecastAPI(TTSProvider):
    def text_to_speech(self, text: str, voice_id: str) -> bytes:
        response = requests.post(
            "https://typecast.ai/api/v2/speak",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "text": text,
                "actor_id": voice_id,
                "emotion": "neutral"
            }
        )
        return response.content
```

---

### 5. VideoCompositor (영상 합성기)

**역할**: 슬라이드 이미지 + 음성 → 영상

```python
class VideoCompositor:
    def compose(
        self,
        slides: List[Slide],
        audios: List[AudioFile]
    ) -> str:
        """슬라이드와 음성을 합성하여 영상 생성"""
        
        # 1. 슬라이드를 이미지로 변환
        images = self._slides_to_images(slides)
        
        # 2. 각 슬라이드-음성 쌍을 클립으로 변환
        clips = []
        for image, audio in zip(images, audios):
            # 이미지 클립 생성
            image_clip = ImageClip(image).set_duration(audio.duration)
            
            # 음성 추가
            audio_clip = AudioFileClip(audio.path)
            video_clip = image_clip.set_audio(audio_clip)
            
            clips.append(video_clip)
        
        # 3. 모든 클립 연결
        final_video = concatenate_videoclips(clips, method="compose")
        
        # 4. 영상 저장
        output_path = "./output/final_video.mp4"
        final_video.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            audio_codec='aac'
        )
        
        return output_path
    
    def _slides_to_images(self, slides: List[Slide]) -> List[str]:
        """PPT 슬라이드를 PNG 이미지로 변환"""
        # LibreOffice 커맨드라인 사용
        # 또는 python-pptx + Pillow 조합
        pass
```

**영상 설정**:
```python
VIDEO_CONFIG = {
    "resolution": (1920, 1080),  # Full HD
    "fps": 24,
    "codec": "libx264",
    "audio_codec": "aac",
    "bitrate": "5000k"
}
```

---

## 🔄 데이터 플로우

### 1. 기본 플로우

```
[PPT File]
    │
    ▼
[ContentAnalyzer]
    │ ParsedContent
    ▼
[ScriptGenerator] ──► Claude API
    │ Scripts
    ▼
[VoiceSynthesizer] ──► Typecast/Elai API
    │ Audio Files
    ▼
[VideoCompositor] ──► MoviePy
    │
    ▼
[MP4 Video]
```

### 2. 에러 핸들링 플로우

```
[Component Error]
    │
    ▼
[Error Handler]
    │
    ├─► Retry (일시적 오류)
    │
    ├─► Fallback (API 장애)
    │   └─► gTTS 사용
    │
    └─► Fail (치명적 오류)
        └─► 상세 로그 + 사용자 알림
```

---

## 🗄️ 데이터 모델

### ParsedContent
```python
@dataclass
class ParsedContent:
    slides: List[Slide]
    metadata: Metadata

@dataclass
class Slide:
    index: int
    title: str
    content: str
    notes: str
    images: List[str]
    slide_type: str  # title, content, conclusion
```

### Script
```python
@dataclass
class Script:
    slide_index: int
    text: str
    tone: str
    estimated_duration: float
```

### AudioFile
```python
@dataclass
class AudioFile:
    path: str
    duration: float
    format: str = "mp3"
```

---

## 🔌 외부 API 연동

### Claude API
```python
# 스크립트 생성용
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    messages=[{"role": "user", "content": prompt}]
)
```

### Typecast API
```python
# 음성 합성용
headers = {"Authorization": f"Bearer {TYPECAST_API_KEY}"}

response = requests.post(
    "https://typecast.ai/api/v2/speak",
    headers=headers,
    json={
        "text": script,
        "actor_id": "korean_professional_female",
        "emotion": "neutral"
    }
)
```

### Elai.io API (대안)
```python
# 영상 직접 생성용 (더 간단)
response = requests.post(
    "https://api.elai.io/v1/videos",
    headers={"Authorization": f"Bearer {ELAI_API_KEY}"},
    files={"file": open(ppt_path, "rb")},
    json={
        "language": "ko-KR",
        "voice": "ko-KR-Wavenet-A"
    }
)
```

---

## 🔐 보안 설계

### API 키 관리
```python
# .env 파일
ANTHROPIC_API_KEY=sk-ant-...
TYPECAST_API_KEY=...
ELAI_API_KEY=...

# 코드에서
from dotenv import load_dotenv
load_dotenv()

api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    raise ValueError("API key not found")
```

### 입력 검증
```python
def validate_ppt(file_path: str):
    # 파일 존재 확인
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PPT not found: {file_path}")
    
    # 확장자 확인
    if not file_path.endswith(('.ppt', '.pptx')):
        raise ValueError("Invalid file format")
    
    # 파일 크기 확인 (50MB 제한)
    if os.path.getsize(file_path) > 50 * 1024 * 1024:
        raise ValueError("File too large (max 50MB)")
```

---

## 📊 성능 최적화

### 1. 병렬 처리
```python
from concurrent.futures import ThreadPoolExecutor

def generate_all_audios(scripts):
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(synthesize_audio, script) 
            for script in scripts
        ]
        return [f.result() for f in futures]
```

### 2. 캐싱
```python
@lru_cache(maxsize=100)
def generate_script(slide_content: str, tone: str) -> str:
    # 같은 내용은 재사용
    pass
```

### 3. 스트리밍 처리
```python
def process_slides_streaming(slides):
    # 모든 슬라이드 완료를 기다리지 않고
    # 하나씩 처리 결과 반환
    for slide in slides:
        yield process_single_slide(slide)
```

---

## 🧪 테스트 전략

### 단위 테스트
```python
def test_content_analyzer():
    analyzer = ContentAnalyzer()
    content = analyzer.parse_ppt("test.pptx")
    
    assert len(content.slides) > 0
    assert content.slides[0].title is not None
```

### 통합 테스트
```python
def test_full_pipeline():
    agent = EducationVideoAgent()
    video_path = agent.run("test.pptx")
    
    assert os.path.exists(video_path)
    assert os.path.getsize(video_path) > 0
```

### Mock API
```python
class MockClaudeAPI:
    def messages_create(self, **kwargs):
        return MockResponse(text="테스트 스크립트")
```

---

## 🔧 확장 포인트

### 1. 다른 TTS 추가
```python
class NewTTSProvider(TTSProvider):
    def text_to_speech(self, text: str) -> bytes:
        # 새로운 TTS 구현
        pass
```

### 2. 영상 효과 추가
```python
class VideoCompositor:
    def add_transitions(self, clips):
        # 슬라이드 전환 효과
        pass
    
    def add_watermark(self, video):
        # 워터마크 추가
        pass
```

### 3. 품질 분석
```python
class QualityAnalyzer:
    def analyze_video(self, video_path):
        return {
            "video_quality": "high",
            "audio_quality": "high",
            "sync_accuracy": 0.98
        }
```

---

## 📈 확장성 고려사항

### 수평 확장 (Horizontal Scaling)
```
Load Balancer
    │
    ├─► Agent Instance 1
    ├─► Agent Instance 2
    └─► Agent Instance 3
```

### 큐 시스템
```
[Request Queue] → [Worker Pool] → [Result Storage]
     (Redis)        (Celery)         (S3/GCS)
```

### 마이크로서비스 전환
```
API Gateway
    │
    ├─► Script Service (Claude API)
    ├─► Voice Service (TTS API)
    └─► Video Service (MoviePy)
```

---

**다음 문서**: [SETUP.md](./SETUP.md) - 설치 및 설정 가이드