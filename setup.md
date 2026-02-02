# 설치 및 설정 가이드

## 📋 시스템 요구사항

### 최소 사양
- **OS**: Ubuntu 20.04+ / macOS 11+ / Windows 10+
- **Python**: 3.9 이상
- **RAM**: 4GB 이상
- **디스크**: 10GB 여유 공간

### 권장 사양
- **OS**: Ubuntu 22.04 / macOS 13+
- **Python**: 3.11
- **RAM**: 8GB 이상
- **디스크**: 20GB 여유 공간
- **GPU**: 선택사항 (영상 처리 가속)

---

## 🚀 빠른 시작 (5분)

### 1. 프로젝트 다운로드

```bash
git clone https://github.com/your-username/education-video-agent.git
cd education-video-agent
```

### 2. 가상환경 생성

```bash
# Python 가상환경 생성
python3 -m venv venv

# 활성화
# Linux/Mac:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. 의존성 설치

```bash
pip install -r requirements.txt
```

### 4. 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집
nano .env
```

```.env
# 필수
ANTHROPIC_API_KEY=your_anthropic_key_here

# TTS 선택 (하나만 설정)
TYPECAST_API_KEY=your_typecast_key_here
# 또는
ELAI_API_KEY=your_elai_key_here
```

### 5. 테스트 실행

```bash
python examples/simple_test.py
```

성공 메시지가 나오면 설치 완료!

---

## 📦 상세 설치 가이드

### Step 1: Python 설치

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv python3-pip
```

#### macOS (Homebrew)
```bash
brew install python@3.11
```

#### Windows
[Python 공식 사이트](https://www.python.org/downloads/)에서 다운로드

### Step 2: 시스템 의존성 설치

#### Ubuntu/Debian
```bash
# LibreOffice (PPT → 이미지 변환용)
sudo apt install libreoffice

# ImageMagick (이미지 처리)
sudo apt install imagemagick

# FFmpeg (영상 처리)
sudo apt install ffmpeg

# 추가 라이브러리
sudo apt install python3-dev build-essential
```

#### macOS
```bash
brew install libreoffice imagemagick ffmpeg
```

#### Windows
1. [LibreOffice 다운로드](https://www.libreoffice.org/download/download/)
2. [ImageMagick 다운로드](https://imagemagick.org/script/download.php)
3. [FFmpeg 다운로드](https://ffmpeg.org/download.html)

### Step 3: Python 패키지 설치

```bash
# 기본 설치
pip install -r requirements.txt

# 개발 모드 설치 (수정 즉시 반영)
pip install -e .

# 개발 도구 포함
pip install -r requirements-dev.txt
```

---

## 🔑 API 키 발급 가이드

### 1. Anthropic (Claude AI)

#### 가입
1. [Anthropic Console](https://console.anthropic.com/) 접속
2. 회원가입 / 로그인
3. API Keys 메뉴 클릭
4. "Create Key" 버튼 클릭

#### 요금
- **무료**: 없음 (사용한만큼 과금)
- **Claude Sonnet 4**: 
  - Input: $3 / 1M tokens
  - Output: $15 / 1M tokens
- **예상 비용**: 슬라이드 10개 당 약 $0.05

#### 설정
```bash
export ANTHROPIC_API_KEY="sk-ant-api03-xxxxx"
```

---

### 2. Typecast (한국어 TTS)

#### 가입
1. [Typecast](https://typecast.ai) 접속
2. 회원가입
3. 대시보드 → API Keys

#### 요금
- **Basic**: $30/월 (50 크레딧)
- **Pro**: $99/월 (무제한)
- **Enterprise**: 문의

#### 크레딧 계산
- 1 크레딧 = 약 300자 (한국어)
- 슬라이드 1개 = 평균 150자 = 0.5 크레딧

#### 설정
```bash
export TYPECAST_API_KEY="your_typecast_key"
```

---

### 3. Elai.io (대안 TTS + 영상)

#### 가입
1. [Elai.io](https://elai.io) 접속
2. 회원가입
3. Settings → API

#### 요금
- **Basic**: $29/월 (15 크레딧)
- **Advanced**: $99/월 (무제한)

#### 설정
```bash
export ELAI_API_KEY="your_elai_key"
```

---

## ⚙️ 설정 파일

### config.yaml

```yaml
# 기본 설정
output_dir: ./output
temp_dir: ./temp
log_level: INFO

# TTS 설정
tts:
  provider: typecast  # typecast | elai | gtts
  voice_id: korean_professional_female
  speed: 1.0
  pitch: 1.0

# 영상 설정
video:
  resolution: [1920, 1080]
  fps: 24
  codec: libx264
  bitrate: 5000k

# 스크립트 생성 설정
script:
  model: claude-sonnet-4-20250514
  max_tokens: 1024
  tone_mapping:
    introduction: welcoming
    content: professional
    conclusion: motivating

# 슬라이드 타이밍
timing:
  min_duration: 3  # 초
  max_duration: 60  # 초
  auto_adjust: true
```

### 설정 로드

```python
import yaml

with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

agent = EducationVideoAgent(config=config)
```

---

## 🔧 고급 설정

### 1. 커스텀 음성 설정

```python
# voices.yaml
voices:
  professional_female:
    provider: typecast
    actor_id: "yumi"
    emotion: neutral
  
  friendly_male:
    provider: typecast
    actor_id: "junhyuk"
    emotion: bright
  
  serious_narrator:
    provider: typecast
    actor_id: "narrator_01"
    emotion: serious
```

```python
# 사용
agent = EducationVideoAgent()
agent.run("presentation.pptx", voice="professional_female")
```

### 2. 템플릿 설정

```python
# templates.yaml
templates:
  leadership_training:
    intro_tone: welcoming
    body_tone: professional
    outro_tone: motivating
    background_music: true
    transitions: fade
  
  technical_training:
    intro_tone: professional
    body_tone: serious
    outro_tone: professional
    background_music: false
    transitions: cut
```

### 3. 배치 처리 설정

```python
# batch_config.yaml
batch:
  max_concurrent: 3
  retry_on_failure: true
  max_retries: 3
  notification:
    enabled: true
    email: your@email.com
```

---

## 🐳 Docker 설치 (선택사항)

### Dockerfile

```dockerfile
FROM python:3.11-slim

# 시스템 의존성
RUN apt-get update && apt-get install -y \
    libreoffice \
    imagemagick \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 작업 디렉토리
WORKDIR /app

# Python 의존성
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 애플리케이션 코드
COPY . .

# 실행
CMD ["python", "examples/simple_test.py"]
```

### 빌드 및 실행

```bash
# 이미지 빌드
docker build -t education-video-agent .

# 컨테이너 실행
docker run -it \
  -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
  -e TYPECAST_API_KEY=$TYPECAST_API_KEY \
  -v $(pwd)/input:/app/input \
  -v $(pwd)/output:/app/output \
  education-video-agent
```

### Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  eva-agent:
    build: .
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - TYPECAST_API_KEY=${TYPECAST_API_KEY}
    volumes:
      - ./input:/app/input
      - ./output:/app/output
      - ./config:/app/config
```

```bash
# 실행
docker-compose up
```

---

## 🧪 설치 확인

### 1. 기본 테스트

```bash
python -c "from eva import EducationVideoAgent; print('✅ 설치 성공!')"
```

### 2. 의존성 확인

```bash
python tests/check_dependencies.py
```

출력 예시:
```
✅ Python 3.11.0
✅ anthropic 0.18.1
✅ python-pptx 0.6.23
✅ moviepy 1.0.3
✅ LibreOffice 7.5
✅ FFmpeg 5.1.2
```

### 3. API 연결 테스트

```bash
python tests/test_api_connections.py
```

출력 예시:
```
Testing API connections...
✅ Anthropic API: Connected
✅ Typecast API: Connected
⚠️  Elai API: Not configured (optional)
```

### 4. 전체 파이프라인 테스트

```bash
python tests/test_full_pipeline.py
```

샘플 PPT로 전체 프로세스 실행:
```
[1/5] ✅ PPT 파싱 완료
[2/5] ✅ 스크립트 생성 완료
[3/5] ✅ 음성 합성 완료
[4/5] ✅ 영상 합성 완료
[5/5] ✅ 최종 영상 생성 완료

📹 결과: ./output/test_video.mp4
```

---

## 🔍 문제 해결

### Q1: ModuleNotFoundError: No module named 'eva'

```bash
# 해결 방법 1: 개발 모드 설치
pip install -e .

# 해결 방법 2: PYTHONPATH 설정
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Q2: LibreOffice 실행 오류

```bash
# Ubuntu
sudo apt install --reinstall libreoffice

# macOS
brew reinstall libreoffice

# 권한 확인
which libreoffice
libreoffice --version
```

### Q3: FFmpeg not found

```bash
# Ubuntu
sudo apt install ffmpeg

# macOS
brew install ffmpeg

# 확인
ffmpeg -version
```

### Q4: Anthropic API 오류

```python
# API 키 확인
import os
print(os.getenv("ANTHROPIC_API_KEY"))

# API 연결 테스트
import anthropic
client = anthropic.Anthropic(api_key="your-key")
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=10,
    messages=[{"role": "user", "content": "test"}]
)
print(response.content[0].text)
```

### Q5: Memory Error (RAM 부족)

```python
# config.yaml에서 동시 처리 수 줄이기
batch:
  max_concurrent: 1  # 기본 3 → 1로 변경
```

### Q6: 한글 폰트 깨짐

```bash
# Ubuntu
sudo apt install fonts-nanum fonts-nanum-coding

# macOS
brew tap homebrew/cask-fonts
brew install font-nanum
```

---

## 📊 성능 최적화

### 1. SSD 사용
```bash
# 임시 파일을 SSD에 저장
config:
  temp_dir: /path/to/ssd/temp
```

### 2. GPU 가속 (선택사항)
```bash
# CUDA 지원 FFmpeg 설치
pip install imageio-ffmpeg
```

### 3. 메모리 캐싱
```python
# config.yaml
cache:
  enabled: true
  max_size: 1000  # MB
  ttl: 3600  # 초
```

---

## 🔄 업데이트

### 최신 버전으로 업데이트

```bash
# Git pull
git pull origin main

# 의존성 업데이트
pip install --upgrade -r requirements.txt
```

### 특정 버전 설치

```bash
# 특정 태그 체크아웃
git checkout v1.0.0

# 해당 버전 의존성 설치
pip install -r requirements.txt
```

---

## 🆘 지원

### 문제 발생 시

1. **로그 확인**
   ```bash
   cat ./logs/eva.log
   ```

2. **이슈 제보**
   - GitHub Issues: https://github.com/your-username/eva/issues
   - 로그 파일 첨부
   - 재현 방법 상세 기술

3. **커뮤니티**
   - Discord: [링크]
   - Slack: [링크]

---

## ✅ 설치 체크리스트

설치 완료 확인:

- [ ] Python 3.9+ 설치
- [ ] 가상환경 생성 및 활성화
- [ ] requirements.txt 설치
- [ ] LibreOffice 설치
- [ ] FFmpeg 설치
- [ ] .env 파일 설정
- [ ] API 키 발급 및 설정
- [ ] 기본 테스트 통과
- [ ] API 연결 테스트 통과
- [ ] 전체 파이프라인 테스트 통과

모두 체크되면 준비 완료! 🎉

---

**다음 문서**: [API_INTEGRATION.md](./API_INTEGRATION.md) - API 연동 가이드