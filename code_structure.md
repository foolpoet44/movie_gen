# 코드 구조 설명

## 📁 프로젝트 구조

```
education-video-agent/
├── eva/                          # 메인 패키지
│   ├── __init__.py
│   ├── agent.py                  # 메인 에이전트
│   ├── analyzer.py               # PPT 분석
│   ├── script_generator.py       # 스크립트 생성
│   ├── voice_synthesizer.py      # 음성 합성
│   ├── video_compositor.py       # 영상 합성
│   ├── notion_integration.py     # Notion 연동
│   ├── batch_processor.py        # 배치 처리
│   └── utils/                    # 유틸리티
│       ├── __init__.py
│       ├── logger.py
│       ├── config.py
│       └── validators.py
├── tests/                        # 테스트
│   ├── __init__.py
│   ├── test_agent.py
│   ├── test_analyzer.py
│   ├── test_script_generator.py
│   └── fixtures/
│       └── sample.pptx
├── examples/                     # 사용 예제
│   ├── simple_test.py
│   ├── batch_processing.py
│   └── notion_integration.py
├── config/                       # 설정 파일
│   ├── config.yaml
│   ├── voices.yaml
│   └── templates.yaml
├── docs/                         # 문서
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── SETUP.md
│   ├── API_INTEGRATION.md
│   ├── IMPLEMENTATION_PLAN.md
│   └── DEPLOYMENT.md
├── output/                       # 출력 디렉토리
│   ├── videos/
│   ├── audio/
│   └── temp/
├── logs/                         # 로그
│   └── eva.log
├── requirements.txt              # Python 의존성
├── requirements-dev.txt          # 개발 의존성
├── setup.py                      # 패키지 설정
├── .env.example                  # 환경 변수 예제
├── .gitignore
└── README.md
```

---

## 📦 핵심 모듈 상세

### 1. agent.py (메인 오케스트레이터)

```python
"""
메인 에이전트
전체 파이프라인을 조율하는 중앙 컨트롤러
"""

from typing import Optional
from pathlib import Path

class EducationVideoAgent:
    """
    교육 영상 생성 에이전트
    
    Attributes:
        config (dict): 설정 정보
        analyzer (ContentAnalyzer): 내용 분석기
        script_generator (ScriptGenerator): 스크립트 생성기
        voice_synthesizer (VoiceSynthesizer): 음성 합성기
        video_compositor (VideoCompositor): 영상 합성기
        logger (Logger): 로거
    """
    
    def __init__(self, config: Optional[dict] = None):
        """
        초기화
        
        Args:
            config: 설정 딕셔너리 (선택사항)
        """
        self.config = config or self._load_default_config()
        self._initialize_components()
        self._setup_logging()
    
    def run(
        self, 
        ppt_path: str,
        output_dir: Optional[str] = None,
        verbose: bool = True
    ) -> str:
        """
        PPT를 교육 영상으로 변환
        
        Args:
            ppt_path: PPT 파일 경로
            output_dir: 출력 디렉토리 (기본: ./output)
            verbose: 진행 상황 출력 여부
        
        Returns:
            str: 생성된 영상 파일 경로
        
        Raises:
            FileNotFoundError: PPT 파일이 없는 경우
            ValueError: 잘못된 파일 형식
            APIError: API 호출 실패
        
        Example:
            >>> agent = EducationVideoAgent()
            >>> video_path = agent.run("presentation.pptx")
            >>> print(f"완성: {video_path}")
        """
        if verbose:
            self._print_header()
        
        try:
            # 1. 분석
            self._log_step(1, "PPT 분석 중...")
            content = self.analyzer.parse_ppt(ppt_path)
            structure = self.analyzer.analyze_structure(content)
            
            # 2. 스크립트 생성
            self._log_step(2, "스크립트 생성 중...")
            scripts = self.script_generator.generate(content, structure)
            
            # 3. 음성 합성
            self._log_step(3, "음성 합성 중...")
            audio_files = self.voice_synthesizer.synthesize(scripts)
            
            # 4. 영상 합성
            self._log_step(4, "영상 합성 중...")
            video_path = self.video_compositor.compose(
                slides=content.slides,
                audios=audio_files,
                output_dir=output_dir
            )
            
            # 5. 완료
            self._log_completion(video_path)
            return video_path
            
        except Exception as e:
            self.logger.error(f"영상 생성 실패: {e}")
            raise
    
    def _initialize_components(self):
        """컴포넌트 초기화"""
        self.analyzer = ContentAnalyzer()
        self.script_generator = ScriptGenerator(self.config['claude_api_key'])
        self.voice_synthesizer = VoiceSynthesizer(self.config['tts_provider'])
        self.video_compositor = VideoCompositor()
    
    def _log_step(self, step: int, message: str):
        """단계 로깅"""
        print(f"[{step}/4] {message}")
        self.logger.info(f"Step {step}: {message}")
```

**주요 메서드**:
- `run()`: 전체 파이프라인 실행
- `_initialize_components()`: 하위 컴포넌트 초기화
- `_log_step()`: 진행 상황 로깅

**의존성**:
- ContentAnalyzer
- ScriptGenerator
- VoiceSynthesizer
- VideoCompositor

---

### 2. analyzer.py (내용 분석기)

```python
"""
PPT 내용 분석 모듈
슬라이드 파싱 및 구조 분석
"""

from dataclasses import dataclass
from typing import List
from pptx import Presentation

@dataclass
class Slide:
    """슬라이드 데이터 클래스"""
    index: int
    title: str
    content: str
    notes: str
    images: List[str]
    slide_type: str  # 'title', 'content', 'conclusion'

@dataclass
class ParsedContent:
    """파싱된 PPT 내용"""
    slides: List[Slide]
    total_slides: int
    title: str
    
@dataclass
class Structure:
    """분석된 구조"""
    has_title_slide: bool
    has_conclusion: bool
    estimated_duration: float  # 분
    slide_types: List[str]


class ContentAnalyzer:
    """
    PPT 내용 분석기
    
    PPT 파일을 파싱하고 구조를 분석하여
    후속 처리에 필요한 정보를 추출합니다.
    """
    
    def parse_ppt(self, ppt_path: str) -> ParsedContent:
        """
        PPT 파일 파싱
        
        Args:
            ppt_path: PPT 파일 경로
        
        Returns:
            ParsedContent: 파싱된 내용
        
        Raises:
            FileNotFoundError: 파일이 없는 경우
            ValueError: PPT 형식이 아닌 경우
        """
        self._validate_file(ppt_path)
        
        prs = Presentation(ppt_path)
        slides = []
        
        for idx, slide in enumerate(prs.slides):
            slides.append(Slide(
                index=idx,
                title=self._extract_title(slide),
                content=self._extract_content(slide),
                notes=self._extract_notes(slide),
                images=self._extract_images(slide),
                slide_type=self._classify_slide(slide, idx, len(prs.slides))
            ))
        
        return ParsedContent(
            slides=slides,
            total_slides=len(slides),
            title=slides[0].title if slides else "Untitled"
        )
    
    def analyze_structure(self, content: ParsedContent) -> Structure:
        """
        콘텐츠 구조 분석
        
        Args:
            content: 파싱된 내용
        
        Returns:
            Structure: 분석된 구조
        """
        return Structure(
            has_title_slide=self._check_title_slide(content),
            has_conclusion=self._check_conclusion(content),
            estimated_duration=self._estimate_duration(content),
            slide_types=[s.slide_type for s in content.slides]
        )
    
    def _extract_title(self, slide) -> str:
        """슬라이드 제목 추출"""
        if slide.shapes.title:
            return slide.shapes.title.text
        return ""
    
    def _extract_content(self, slide) -> str:
        """슬라이드 본문 추출"""
        text_parts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape != slide.shapes.title:
                text_parts.append(shape.text)
        return "\n".join(text_parts)
    
    def _extract_notes(self, slide) -> str:
        """스피커 노트 추출"""
        if slide.has_notes_slide:
            return slide.notes_slide.notes_text_frame.text
        return ""
    
    def _classify_slide(self, slide, index: int, total: int) -> str:
        """슬라이드 타입 분류"""
        if index == 0:
            return "title"
        elif index == total - 1:
            return "conclusion"
        else:
            return "content"
    
    def _estimate_duration(self, content: ParsedContent) -> float:
        """예상 소요 시간 계산 (분)"""
        # 슬라이드당 평균 45초
        return content.total_slides * 0.75
```

**주요 기능**:
- PPT 파일 파싱
- 텍스트 추출
- 구조 분석
- 타입 분류

---

### 3. script_generator.py (스크립트 생성기)

```python
"""
스크립트 생성 모듈
Claude AI를 활용한 나레이션 스크립트 자동 생성
"""

import anthropic
from typing import List
from dataclasses import dataclass

@dataclass
class Script:
    """스크립트 데이터"""
    slide_index: int
    text: str
    tone: str
    estimated_duration: float  # 초

class ScriptGenerator:
    """
    스크립트 생성기
    
    Claude AI를 사용하여 각 슬라이드의
    자연스러운 나레이션 스크립트를 생성합니다.
    """
    
    # 톤 매핑
    TONE_MAP = {
        "title": "welcoming",       # 환영하는
        "content": "professional",   # 전문적인
        "conclusion": "motivating"   # 동기부여하는
    }
    
    # 프롬프트 템플릿
    PROMPT_TEMPLATE = """
당신은 전문 교육 나레이터입니다.
다음 슬라이드 내용을 자연스러운 음성 스크립트로 변환하세요.

<slide>
제목: {title}
내용: {content}
</slide>

<요구사항>
- 톤: {tone}
- 길이: 30-60초
- 스타일: 대화체, 존댓말
- 한 문장: 15-20단어
- 전문용어는 쉽게 풀어서
</요구사항>

스크립트만 출력하세요:
"""
    
    def __init__(self, api_key: str):
        """
        초기화
        
        Args:
            api_key: Anthropic API 키
        """
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def generate(
        self, 
        content: ParsedContent,
        structure: Structure
    ) -> List[Script]:
        """
        스크립트 생성
        
        Args:
            content: 파싱된 내용
            structure: 분석된 구조
        
        Returns:
            List[Script]: 생성된 스크립트 목록
        """
        scripts = []
        
        for slide in content.slides:
            tone = self._determine_tone(slide.slide_type)
            prompt = self._build_prompt(slide, tone)
            
            script_text = self._call_claude_api(prompt)
            
            scripts.append(Script(
                slide_index=slide.index,
                text=script_text,
                tone=tone,
                estimated_duration=self._estimate_time(script_text)
            ))
        
        return scripts
    
    def _determine_tone(self, slide_type: str) -> str:
        """슬라이드 타입에 맞는 톤 결정"""
        return self.TONE_MAP.get(slide_type, "professional")
    
    def _build_prompt(self, slide: Slide, tone: str) -> str:
        """프롬프트 생성"""
        return self.PROMPT_TEMPLATE.format(
            title=slide.title,
            content=slide.content,
            tone=tone
        )
    
    def _call_claude_api(self, prompt: str) -> str:
        """Claude API 호출"""
        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    
    def _estimate_time(self, text: str) -> float:
        """예상 소요 시간 계산 (초)"""
        # 한국어: 약 150단어/분
        word_count = len(text.split())
        return (word_count / 150) * 60
```

---

### 4. voice_synthesizer.py (음성 합성기)

```python
"""
음성 합성 모듈
TTS API를 통한 음성 파일 생성
"""

import requests
from abc import ABC, abstractmethod
from typing import List
from dataclasses import dataclass

@dataclass
class AudioFile:
    """음성 파일 데이터"""
    path: str
    duration: float
    format: str = "mp3"


class TTSProvider(ABC):
    """TTS Provider 인터페이스"""
    
    @abstractmethod
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        """텍스트를 음성으로 변환"""
        pass


class TypecastProvider(TTSProvider):
    """Typecast TTS"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://typecast.ai/api/v2/speak"
    
    def text_to_speech(
        self, 
        text: str,
        actor_id: str = "yumi",
        emotion: str = "neutral"
    ) -> bytes:
        """음성 생성"""
        response = requests.post(
            self.api_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "text": text,
                "actor_id": actor_id,
                "emotion": emotion
            }
        )
        return response.content


class VoiceSynthesizer:
    """
    음성 합성기
    
    스크립트를 음성 파일로 변환합니다.
    """
    
    def __init__(self, provider: str = "typecast"):
        """
        초기화
        
        Args:
            provider: TTS 제공자 ('typecast', 'elai', 'gtts')
        """
        self.provider = self._create_provider(provider)
    
    def synthesize(self, scripts: List[Script]) -> List[AudioFile]:
        """
        음성 합성
        
        Args:
            scripts: 스크립트 목록
        
        Returns:
            List[AudioFile]: 생성된 음성 파일 목록
        """
        audio_files = []
        
        for script in scripts:
            audio_data = self.provider.text_to_speech(script.text)
            audio_path = f"./output/audio/slide_{script.slide_index}.mp3"
            
            self._save_audio(audio_data, audio_path)
            
            audio_files.append(AudioFile(
                path=audio_path,
                duration=script.estimated_duration
            ))
        
        return audio_files
    
    def _create_provider(self, provider_name: str) -> TTSProvider:
        """Provider 생성"""
        if provider_name == "typecast":
            return TypecastProvider(api_key=os.getenv("TYPECAST_API_KEY"))
        # 다른 provider 추가
    
    def _save_audio(self, audio_data: bytes, path: str):
        """음성 파일 저장"""
        with open(path, 'wb') as f:
            f.write(audio_data)
```

---

### 5. video_compositor.py (영상 합성기)

```python
"""
영상 합성 모듈
슬라이드 이미지와 음성을 결합하여 최종 영상 생성
"""

from moviepy.editor import *
from typing import List

class VideoCompositor:
    """
    영상 합성기
    
    슬라이드 이미지와 음성을 결합하여
    완성된 교육 영상을 생성합니다.
    """
    
    # 영상 설정
    VIDEO_CONFIG = {
        "resolution": (1920, 1080),
        "fps": 24,
        "codec": "libx264",
        "audio_codec": "aac",
        "bitrate": "5000k"
    }
    
    def compose(
        self,
        slides: List[Slide],
        audios: List[AudioFile],
        output_dir: str = "./output/videos"
    ) -> str:
        """
        영상 합성
        
        Args:
            slides: 슬라이드 목록
            audios: 음성 파일 목록
            output_dir: 출력 디렉토리
        
        Returns:
            str: 생성된 영상 파일 경로
        """
        # 1. 슬라이드 → 이미지
        image_files = self._slides_to_images(slides)
        
        # 2. 클립 생성
        clips = []
        for image, audio in zip(image_files, audios):
            clip = self._create_clip(image, audio)
            clips.append(clip)
        
        # 3. 클립 연결
        final_video = concatenate_videoclips(clips, method="compose")
        
        # 4. 저장
        output_path = f"{output_dir}/final_video.mp4"
        final_video.write_videofile(
            output_path,
            **self.VIDEO_CONFIG
        )
        
        return output_path
    
    def _slides_to_images(self, slides: List[Slide]) -> List[str]:
        """슬라이드를 이미지로 변환"""
        # LibreOffice 사용
        # TODO: 구현
        pass
    
    def _create_clip(self, image_path: str, audio: AudioFile) -> VideoClip:
        """이미지 + 음성 클립 생성"""
        image_clip = ImageClip(image_path).set_duration(audio.duration)
        audio_clip = AudioFileClip(audio.path)
        return image_clip.set_audio(audio_clip)
```

---

## 🔧 유틸리티 모듈

### utils/logger.py

```python
"""로깅 유틸리티"""

import logging
from pathlib import Path

def setup_logger(name: str, log_file: str = "./logs/eva.log") -> logging.Logger:
    """로거 설정"""
    
    # 로그 디렉토리 생성
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # 파일 핸들러
    fh = logging.FileHandler(log_file)
    fh.setLevel(logging.INFO)
    
    # 포맷
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    fh.setFormatter(formatter)
    
    logger.addHandler(fh)
    
    return logger
```

### utils/config.py

```python
"""설정 관리"""

import yaml
from pathlib import Path

def load_config(config_path: str = "./config/config.yaml") -> dict:
    """설정 파일 로드"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def get_default_config() -> dict:
    """기본 설정 반환"""
    return {
        "output_dir": "./output",
        "temp_dir": "./temp",
        "log_level": "INFO",
        "tts_provider": "typecast",
        "video_resolution": [1920, 1080],
        "video_fps": 24
    }
```

---

## 🧪 테스트 구조

### tests/test_agent.py

```python
"""에이전트 테스트"""

import pytest
from eva import EducationVideoAgent

def test_agent_initialization():
    """에이전트 초기화 테스트"""
    agent = EducationVideoAgent()
    assert agent is not None
    assert agent.analyzer is not None
    assert agent.script_generator is not None

def test_full_pipeline(sample_ppt):
    """전체 파이프라인 테스트"""
    agent = EducationVideoAgent()
    video_path = agent.run(sample_ppt)
    
    assert os.path.exists(video_path)
    assert video_path.endswith('.mp4')

@pytest.fixture
def sample_ppt():
    """테스트용 샘플 PPT"""
    return "./tests/fixtures/sample.pptx"
```

---

## 📝 사용 예제

### examples/simple_test.py

```python
"""간단한 사용 예제"""

from eva import EducationVideoAgent

# 1. 에이전트 생성
agent = EducationVideoAgent()

# 2. PPT → 영상 변환
video_path = agent.run("./presentation.pptx")

# 3. 결과 확인
print(f"✅ 완성: {video_path}")
```

### examples/batch_processing.py

```python
"""배치 처리 예제"""

from eva import EducationVideoAgent
from eva.batch_processor import BatchProcessor

agent = EducationVideoAgent()
processor = BatchProcessor(agent)

ppt_files = [
    "module1.pptx",
    "module2.pptx",
    "module3.pptx"
]

results = processor.process_multiple(ppt_files)

for ppt, video in results:
    print(f"{ppt} → {video}")
```

---

**다음 문서**: [DEPLOYMENT.md](./DEPLOYMENT.md) - 배포 가이드