# API 연동 가이드

## 🔌 지원 API 목록

| API | 용도 | 우선순위 | 비용 |
|-----|------|----------|------|
| Anthropic Claude | 스크립트 생성 | 필수 | $3-15 / 1M tokens |
| Typecast | 한국어 TTS | 권장 | $30-99 / 월 |
| Elai.io | 영상 생성 | 대안 | $29-99 / 월 |
| gTTS | 무료 TTS | 폴백 | 무료 (품질 낮음) |

---

## 1️⃣ Anthropic Claude API

### 개요
- **목적**: 자연스러운 나레이션 스크립트 생성
- **모델**: claude-sonnet-4-20250514
- **문서**: https://docs.anthropic.com/

### API 키 발급

1. https://console.anthropic.com/ 접속
2. 로그인/가입
3. API Keys → Create Key
4. 키 복사 (재확인 불가하므로 안전하게 저장)

### 기본 사용법

```python
import anthropic
import os

client = anthropic.Anthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY")
)

message = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    messages=[
        {
            "role": "user",
            "content": "Hello, Claude!"
        }
    ]
)

print(message.content[0].text)
```

### 스크립트 생성 예제

```python
def generate_narration_script(slide_content: str, tone: str) -> str:
    """슬라이드 내용을 나레이션 스크립트로 변환"""
    
    prompt = f"""
당신은 전문 교육 나레이터입니다.
다음 슬라이드 내용을 자연스러운 음성 스크립트로 변환하세요.

<slide_content>
{slide_content}
</slide_content>

<requirements>
- 톤: {tone}
- 길이: 30-60초 분량
- 스타일: 대화체, 존댓말
- 한 문장: 15-20단어
- 전문용어는 쉽게 풀어서 설명
</requirements>

스크립트만 출력하세요 (다른 설명 불필요):
"""
    
    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    
    return message.content[0].text
```

### 에러 핸들링

```python
from anthropic import (
    APIError,
    APIConnectionError,
    RateLimitError,
    AuthenticationError
)

try:
    response = client.messages.create(...)
    
except AuthenticationError:
    print("❌ API 키가 올바르지 않습니다")
    
except RateLimitError:
    print("⚠️  요청 한도 초과, 잠시 후 재시도")
    time.sleep(60)
    
except APIConnectionError:
    print("❌ 네트워크 연결 오류")
    
except APIError as e:
    print(f"❌ API 오류: {e}")
```

### 비용 최적화

```python
# 토큰 수 계산
def estimate_tokens(text: str) -> int:
    """대략적인 토큰 수 추정 (한국어 = 영어 * 1.5배)"""
    return int(len(text.split()) * 1.5)

# 배치 처리로 비용 절감
def generate_scripts_batch(slides: List[str]) -> List[str]:
    """여러 슬라이드를 한 번에 처리"""
    
    combined_prompt = "\n\n---\n\n".join([
        f"슬라이드 {i+1}:\n{slide}" 
        for i, slide in enumerate(slides)
    ])
    
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": f"다음 슬라이드들의 스크립트를 생성하세요:\n\n{combined_prompt}"
        }]
    )
    
    # 결과 파싱
    return response.content[0].text.split("---")
```

### 요금

| 모델 | Input | Output |
|------|-------|--------|
| Claude Sonnet 4 | $3 / 1M tokens | $15 / 1M tokens |
| Claude Haiku 4 | $0.80 / 1M tokens | $4 / 1M tokens |

**예상 비용**:
- 슬라이드 10개 = 약 5,000 토큰 = $0.03-0.08

---

## 2️⃣ Typecast API (한국어 TTS)

### 개요
- **목적**: 자연스러운 한국어 음성 합성
- **장점**: 감정 조절, 최고 품질
- **문서**: https://typecast.ai/docs

### API 키 발급

1. https://typecast.ai 접속
2. 회원가입
3. Dashboard → API Settings
4. API Key 복사

### 기본 사용법

```python
import requests

TYPECAST_API_URL = "https://typecast.ai/api/v2/speak"
TYPECAST_API_KEY = os.getenv("TYPECAST_API_KEY")

def text_to_speech_typecast(
    text: str,
    actor_id: str = "yumi",
    emotion: str = "neutral"
) -> bytes:
    """텍스트를 음성으로 변환"""
    
    headers = {
        "Authorization": f"Bearer {TYPECAST_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "text": text,
        "actor_id": actor_id,
        "emotion": emotion,
        "speed": 1.0,
        "pitch": 1.0
    }
    
    response = requests.post(
        TYPECAST_API_URL,
        headers=headers,
        json=payload
    )
    
    if response.status_code == 200:
        return response.content
    else:
        raise Exception(f"Typecast API error: {response.text}")
```

### 사용 가능한 보이스

```python
# 보이스 목록 조회
def get_available_voices() -> dict:
    """사용 가능한 보이스 목록"""
    
    response = requests.get(
        "https://typecast.ai/api/v2/actors",
        headers={"Authorization": f"Bearer {TYPECAST_API_KEY}"}
    )
    
    return response.json()

# 추천 보이스 (교육용)
RECOMMENDED_VOICES = {
    "professional_female": {
        "actor_id": "yumi",
        "description": "30대 여성, 전문적이고 신뢰감",
        "best_for": "리더십 교육, 역량 개발"
    },
    "authoritative_male": {
        "actor_id": "junhyuk",
        "description": "40대 남성, 권위 있고 차분",
        "best_for": "경영 전략, 조직 문화"
    },
    "friendly_female": {
        "actor_id": "haeun",
        "description": "20대 여성, 밝고 친근",
        "best_for": "온보딩, 신입사원 교육"
    }
}
```

### 감정 조절

```python
# 섹션별 감정 매칭
EMOTION_MAP = {
    "introduction": "bright",      # 밝고 활기차게
    "concept": "neutral",          # 중립적, 전문적
    "example": "conversational",   # 대화하듯 자연스럽게
    "conclusion": "motivating"     # 동기부여, 고양되는
}

def synthesize_with_emotion(text: str, section: str) -> bytes:
    """섹션에 맞는 감정으로 음성 생성"""
    
    emotion = EMOTION_MAP.get(section, "neutral")
    
    return text_to_speech_typecast(
        text=text,
        actor_id="yumi",
        emotion=emotion
    )
```

### 파일 저장

```python
def save_audio_file(audio_data: bytes, filename: str):
    """음성 데이터를 MP3 파일로 저장"""
    
    with open(filename, 'wb') as f:
        f.write(audio_data)
    
    print(f"✅ 저장 완료: {filename}")
```

### 크레딧 관리

```python
def check_remaining_credits() -> int:
    """남은 크레딧 확인"""
    
    response = requests.get(
        "https://typecast.ai/api/v2/credits",
        headers={"Authorization": f"Bearer {TYPECAST_API_KEY}"}
    )
    
    return response.json()["remaining_credits"]

def estimate_credits_needed(text: str) -> float:
    """필요한 크레딧 예측"""
    
    # 한국어: 약 300자 = 1 크레딧
    return len(text) / 300
```

---

## 3️⃣ Elai.io API (대안)

### 개요
- **목적**: PPT → 영상 직접 생성
- **장점**: 간단한 워크플로우
- **문서**: https://elai.io/docs

### API 키 발급

1. https://elai.io 접속
2. Settings → API
3. Generate API Key

### PPT 직접 업로드

```python
import requests

ELAI_API_URL = "https://api.elai.io/v1/videos"
ELAI_API_KEY = os.getenv("ELAI_API_KEY")

def create_video_from_ppt(ppt_path: str) -> str:
    """PPT를 Elai.io로 직접 영상 생성"""
    
    headers = {
        "Authorization": f"Bearer {ELAI_API_KEY}"
    }
    
    with open(ppt_path, 'rb') as f:
        files = {'file': f}
        
        data = {
            'language': 'ko-KR',
            'voice': 'ko-KR-Wavenet-A',
            'avatar': 'korean_business_woman',
            'auto_generate_script': True
        }
        
        response = requests.post(
            ELAI_API_URL,
            headers=headers,
            files=files,
            data=data
        )
    
    if response.status_code == 200:
        video_id = response.json()['video_id']
        return video_id
    else:
        raise Exception(f"Elai API error: {response.text}")
```

### 영상 상태 확인

```python
def check_video_status(video_id: str) -> dict:
    """영상 생성 상태 확인"""
    
    response = requests.get(
        f"{ELAI_API_URL}/{video_id}",
        headers={"Authorization": f"Bearer {ELAI_API_KEY}"}
    )
    
    return response.json()

def wait_for_completion(video_id: str) -> str:
    """영상 생성 완료까지 대기"""
    
    import time
    
    while True:
        status = check_video_status(video_id)
        
        if status['status'] == 'completed':
            return status['video_url']
        elif status['status'] == 'failed':
            raise Exception("Video generation failed")
        
        print(f"⏳ 생성 중... {status['progress']}%")
        time.sleep(10)
```

---

## 4️⃣ gTTS (무료 폴백)

### 개요
- **목적**: 비용 제로 TTS
- **단점**: 품질 낮음, 감정 표현 불가

### 기본 사용법

```python
from gtts import gTTS

def text_to_speech_gtts(text: str, output_path: str):
    """Google TTS로 음성 생성 (무료)"""
    
    tts = gTTS(text=text, lang='ko', slow=False)
    tts.save(output_path)
    
    print(f"✅ gTTS 생성: {output_path}")
```

### 언제 사용?

```python
class VoiceSynthesizer:
    def __init__(self, provider: str = "typecast"):
        self.provider = provider
    
    def synthesize(self, text: str) -> bytes:
        try:
            if self.provider == "typecast":
                return text_to_speech_typecast(text)
            elif self.provider == "elai":
                return text_to_speech_elai(text)
        except Exception as e:
            print(f"⚠️  {self.provider} 실패, gTTS로 폴백: {e}")
            # 폴백: 무료 gTTS 사용
            return text_to_speech_gtts(text)
```

---

## 🔄 API 추상화 레이어

### Provider 인터페이스

```python
from abc import ABC, abstractmethod

class TTSProvider(ABC):
    """TTS Provider 추상 클래스"""
    
    @abstractmethod
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        """텍스트를 음성으로 변환"""
        pass
    
    @abstractmethod
    def get_available_voices(self) -> dict:
        """사용 가능한 보이스 목록"""
        pass
    
    @abstractmethod
    def estimate_cost(self, text: str) -> float:
        """예상 비용 계산"""
        pass


class TypecastProvider(TTSProvider):
    """Typecast 구현"""
    
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        return text_to_speech_typecast(text, **kwargs)
    
    def get_available_voices(self) -> dict:
        return RECOMMENDED_VOICES
    
    def estimate_cost(self, text: str) -> float:
        return len(text) / 300 * 0.6  # $0.6 per credit


class ElaiProvider(TTSProvider):
    """Elai 구현"""
    
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        # Elai는 PPT 직접 업로드 방식
        pass


class GTTSProvider(TTSProvider):
    """gTTS 구현"""
    
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        tts = gTTS(text=text, lang='ko')
        # bytes로 변환
        pass
    
    def estimate_cost(self, text: str) -> float:
        return 0.0  # 무료
```

### Provider Factory

```python
class TTSProviderFactory:
    """Provider 생성 팩토리"""
    
    @staticmethod
    def create(provider_name: str) -> TTSProvider:
        if provider_name == "typecast":
            return TypecastProvider()
        elif provider_name == "elai":
            return ElaiProvider()
        elif provider_name == "gtts":
            return GTTSProvider()
        else:
            raise ValueError(f"Unknown provider: {provider_name}")


# 사용
provider = TTSProviderFactory.create("typecast")
audio = provider.text_to_speech("안녕하세요")
```

---

## 🔐 API 키 보안

### 환경 변수 사용

```python
import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
TYPECAST_API_KEY = os.getenv("TYPECAST_API_KEY")

if not ANTHROPIC_API_KEY:
    raise ValueError("ANTHROPIC_API_KEY not found in environment")
```

### 키 검증

```python
def validate_api_keys():
    """API 키 유효성 검증"""
    
    errors = []
    
    # Anthropic
    try:
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=10,
            messages=[{"role": "user", "content": "test"}]
        )
        print("✅ Anthropic API: Valid")
    except Exception as e:
        errors.append(f"❌ Anthropic API: {e}")
    
    # Typecast
    try:
        response = requests.get(
            "https://typecast.ai/api/v2/credits",
            headers={"Authorization": f"Bearer {TYPECAST_API_KEY}"}
        )
        if response.status_code == 200:
            print("✅ Typecast API: Valid")
        else:
            errors.append(f"❌ Typecast API: Invalid key")
    except Exception as e:
        errors.append(f"❌ Typecast API: {e}")
    
    if errors:
        raise Exception("\n".join(errors))
```

---

## 📊 비용 모니터링

### 사용량 추적

```python
class CostTracker:
    """API 비용 추적"""
    
    def __init__(self):
        self.costs = {
            "anthropic": 0.0,
            "typecast": 0.0,
            "elai": 0.0
        }
    
    def track_anthropic(self, input_tokens: int, output_tokens: int):
        """Claude API 비용 기록"""
        cost = (input_tokens / 1_000_000 * 3) + (output_tokens / 1_000_000 * 15)
        self.costs["anthropic"] += cost
    
    def track_typecast(self, text_length: int):
        """Typecast 비용 기록"""
        credits = text_length / 300
        cost = credits * 0.6  # $0.6 per credit
        self.costs["typecast"] += cost
    
    def get_total_cost(self) -> float:
        return sum(self.costs.values())
    
    def print_report(self):
        print("\n💰 API 비용 리포트")
        print("=" * 40)
        for service, cost in self.costs.items():
            print(f"{service:15s}: ${cost:.4f}")
        print("-" * 40)
        print(f"{'Total':15s}: ${self.get_total_cost():.4f}")
```

---

## 🧪 API 테스트

### 단위 테스트

```python
def test_anthropic_api():
    """Claude API 테스트"""
    script = generate_narration_script(
        slide_content="리더십은 영향력입니다.",
        tone="professional"
    )
    assert len(script) > 0
    assert isinstance(script, str)

def test_typecast_api():
    """Typecast API 테스트"""
    audio = text_to_speech_typecast(
        text="테스트 음성입니다.",
        actor_id="yumi"
    )
    assert len(audio) > 0
    assert isinstance(audio, bytes)
```

---

**다음 문서**: [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) - 단계별 구현 계획