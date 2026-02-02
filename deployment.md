# 배포 가이드

## 🚀 배포 옵션

| 방식 | 난이도 | 비용 | 확장성 | 추천 |
|------|--------|------|--------|------|
| 로컬 실행 | ⭐ | 무료 | 낮음 | 개발/테스트 |
| Docker | ⭐⭐ | 무료 | 중간 | 팀 내부 |
| AWS EC2 | ⭐⭐⭐ | $50/월~ | 높음 | 스타트업 |
| AWS Lambda | ⭐⭐⭐⭐ | 사용량 | 매우 높음 | 엔터프라이즈 |
| Kubernetes | ⭐⭐⭐⭐⭐ | $200/월~ | 최고 | 대규모 |

---

## 1️⃣ 로컬 실행 (개발/테스트)

### 셋업

```bash
# 클론
git clone https://github.com/your-username/education-video-agent.git
cd education-video-agent

# 가상환경
python3 -m venv venv
source venv/bin/activate

# 설치
pip install -r requirements.txt

# 환경 변수
cp .env.example .env
# .env 편집

# 실행
python examples/simple_test.py
```

### 장점
- ✅ 빠른 시작
- ✅ 디버깅 용이
- ✅ 비용 없음

### 단점
- ❌ 확장성 없음
- ❌ 24/7 운영 불가
- ❌ 다중 사용자 지원 안 됨

---

## 2️⃣ Docker 배포

### Dockerfile

```dockerfile
# Base image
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

# 환경 변수
ENV PYTHONPATH=/app

# 실행
CMD ["python", "api/main.py"]
```

### 빌드 및 실행

```bash
# 이미지 빌드
docker build -t eva-agent:latest .

# 컨테이너 실행
docker run -d \
  --name eva-agent \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY} \
  -e TYPECAST_API_KEY=${TYPECAST_API_KEY} \
  -v $(pwd)/output:/app/output \
  -v $(pwd)/logs:/app/logs \
  eva-agent:latest

# 로그 확인
docker logs -f eva-agent

# 중지
docker stop eva-agent
```

### Docker Compose

```yaml
# docker-compose.yml

version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - TYPECAST_API_KEY=${TYPECAST_API_KEY}
      - REDIS_URL=redis://redis:6379
    volumes:
      - ./output:/app/output
      - ./logs:/app/logs
    depends_on:
      - redis
  
  worker:
    build: .
    command: celery -A tasks worker --loglevel=info
    environment:
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
      - TYPECAST_API_KEY=${TYPECAST_API_KEY}
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis
  
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

```bash
# 실행
docker-compose up -d

# 스케일 아웃
docker-compose up -d --scale worker=3

# 중지
docker-compose down
```

---

## 3️⃣ AWS EC2 배포

### EC2 인스턴스 생성

```bash
# 1. EC2 인스턴스 선택
- AMI: Ubuntu 22.04 LTS
- 타입: t3.medium (2 vCPU, 4GB RAM)
- 스토리지: 30GB SSD

# 2. 보안 그룹
- SSH (22): 내 IP
- HTTP (80): 0.0.0.0/0
- HTTPS (443): 0.0.0.0/0
- Custom (8000): 0.0.0.0/0  # API
```

### 서버 셋업

```bash
# SSH 접속
ssh -i your-key.pem ubuntu@your-ec2-ip

# 시스템 업데이트
sudo apt update && sudo apt upgrade -y

# Docker 설치
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Docker Compose 설치
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# 프로젝트 클론
git clone https://github.com/your-username/education-video-agent.git
cd education-video-agent

# 환경 변수 설정
nano .env
# API 키 입력

# 실행
docker-compose up -d

# 상태 확인
docker-compose ps
```

### Nginx 리버스 프록시

```nginx
# /etc/nginx/sites-available/eva

server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # 큰 파일 업로드
        client_max_body_size 100M;
    }
}
```

```bash
# Nginx 설치
sudo apt install nginx

# 설정 활성화
sudo ln -s /etc/nginx/sites-available/eva /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# SSL (Let's Encrypt)
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 자동 시작 설정

```bash
# systemd 서비스 생성
sudo nano /etc/systemd/system/eva.service
```

```ini
[Unit]
Description=Education Video Agent
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ubuntu/education-video-agent
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
User=ubuntu

[Install]
WantedBy=multi-user.target
```

```bash
# 서비스 활성화
sudo systemctl enable eva
sudo systemctl start eva
sudo systemctl status eva
```

### 모니터링

```bash
# CloudWatch 에이전트 설치
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
sudo dpkg -i amazon-cloudwatch-agent.deb

# 설정
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-config-wizard

# 시작
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -s \
  -c file:/opt/aws/amazon-cloudwatch-agent/config.json
```

---

## 4️⃣ AWS Lambda (서버리스)

### 아키텍처

```
API Gateway → Lambda Function → S3 (저장)
                ↓
            SQS Queue → Lambda Worker → CloudWatch
```

### Lambda 함수 준비

```python
# lambda_function.py

import json
import boto3
from eva import EducationVideoAgent

s3 = boto3.client('s3')
agent = EducationVideoAgent()

def lambda_handler(event, context):
    """Lambda 핸들러"""
    
    # 1. S3에서 PPT 다운로드
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    local_path = f"/tmp/{key}"
    s3.download_file(bucket, key, local_path)
    
    # 2. 영상 생성
    video_path = agent.run(local_path)
    
    # 3. S3에 업로드
    s3.upload_file(
        video_path,
        bucket,
        f"videos/{key.replace('.pptx', '.mp4')}"
    )
    
    return {
        'statusCode': 200,
        'body': json.dumps('Video created successfully')
    }
```

### Docker 이미지 빌드 (Lambda용)

```dockerfile
# Dockerfile.lambda

FROM public.ecr.aws/lambda/python:3.11

# 시스템 의존성
RUN yum install -y \
    libreoffice \
    imagemagick \
    ffmpeg

# Python 의존성
COPY requirements.txt .
RUN pip install -r requirements.txt

# 코드
COPY eva/ ${LAMBDA_TASK_ROOT}/eva/
COPY lambda_function.py ${LAMBDA_TASK_ROOT}/

CMD ["lambda_function.lambda_handler"]
```

```bash
# ECR에 푸시
aws ecr create-repository --repository-name eva-lambda
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -t eva-lambda -f Dockerfile.lambda .
docker tag eva-lambda:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/eva-lambda:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/eva-lambda:latest
```

### Lambda 함수 생성

```bash
# AWS CLI
aws lambda create-function \
  --function-name eva-video-generator \
  --package-type Image \
  --code ImageUri=<account-id>.dkr.ecr.us-east-1.amazonaws.com/eva-lambda:latest \
  --role arn:aws:iam::<account-id>:role/lambda-execution-role \
  --timeout 900 \
  --memory-size 3008 \
  --environment Variables={ANTHROPIC_API_KEY=xxx,TYPECAST_API_KEY=yyy}
```

### API Gateway 설정

```bash
# REST API 생성
aws apigateway create-rest-api --name eva-api

# 리소스 생성
aws apigateway create-resource \
  --rest-api-id <api-id> \
  --parent-id <root-id> \
  --path-part videos

# POST 메서드
aws apigateway put-method \
  --rest-api-id <api-id> \
  --resource-id <resource-id> \
  --http-method POST \
  --authorization-type NONE

# Lambda 통합
aws apigateway put-integration \
  --rest-api-id <api-id> \
  --resource-id <resource-id> \
  --http-method POST \
  --type AWS_PROXY \
  --integration-http-method POST \
  --uri arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:<account-id>:function:eva-video-generator/invocations
```

---

## 5️⃣ Kubernetes (K8s)

### Deployment

```yaml
# k8s/deployment.yaml

apiVersion: apps/v1
kind: Deployment
metadata:
  name: eva-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: eva-api
  template:
    metadata:
      labels:
        app: eva-api
    spec:
      containers:
      - name: eva-api
        image: your-registry/eva-agent:latest
        ports:
        - containerPort: 8000
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: eva-secrets
              key: anthropic-api-key
        - name: TYPECAST_API_KEY
          valueFrom:
            secretKeyRef:
              name: eva-secrets
              key: typecast-api-key
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
        volumeMounts:
        - name: output
          mountPath: /app/output
      volumes:
      - name: output
        persistentVolumeClaim:
          claimName: eva-output-pvc
```

### Service

```yaml
# k8s/service.yaml

apiVersion: v1
kind: Service
metadata:
  name: eva-api-service
spec:
  selector:
    app: eva-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Secrets

```bash
# Secret 생성
kubectl create secret generic eva-secrets \
  --from-literal=anthropic-api-key=your_key \
  --from-literal=typecast-api-key=your_key
```

### 배포

```bash
# 배포
kubectl apply -f k8s/

# 상태 확인
kubectl get pods
kubectl get services

# 로그
kubectl logs -f deployment/eva-api

# 스케일링
kubectl scale deployment eva-api --replicas=5
```

### Horizontal Pod Autoscaler

```yaml
# k8s/hpa.yaml

apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: eva-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: eva-api
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 🔐 보안 체크리스트

### API 키 보안

```bash
# ❌ 나쁜 예
export ANTHROPIC_API_KEY="sk-ant-..."

# ✅ 좋은 예
# AWS Secrets Manager
aws secretsmanager create-secret \
  --name eva/api-keys \
  --secret-string '{"ANTHROPIC_API_KEY":"sk-ant-..."}'

# 코드에서
import boto3

secrets = boto3.client('secretsmanager')
response = secrets.get_secret_value(SecretId='eva/api-keys')
keys = json.loads(response['SecretString'])
```

### HTTPS 강제

```nginx
# Nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # ...
}
```

### 방화벽 설정

```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# AWS Security Group
# 최소 권한 원칙
```

---

## 📊 모니터링 & 로깅

### Prometheus + Grafana

```yaml
# docker-compose.monitoring.yml

version: '3.8'

services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
```

### 로그 수집

```python
# Python 로깅
import logging
from pythonjsonlogger import jsonlogger

logger = logging.getLogger()

handler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
handler.setFormatter(formatter)
logger.addHandler(handler)
```

### Sentry (에러 추적)

```python
import sentry_sdk

sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=1.0
)
```

---

## 🔄 CI/CD 파이프라인

### GitHub Actions

```yaml
# .github/workflows/deploy.yml

name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Build Docker image
      run: docker build -t eva-agent .
    
    - name: Push to ECR
      env:
        AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
        AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
      run: |
        aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${{ secrets.ECR_REGISTRY }}
        docker tag eva-agent:latest ${{ secrets.ECR_REGISTRY }}/eva-agent:latest
        docker push ${{ secrets.ECR_REGISTRY }}/eva-agent:latest
    
    - name: Deploy to ECS
      run: |
        aws ecs update-service --cluster eva-cluster --service eva-service --force-new-deployment
```

---

## 💰 비용 최적화

### AWS 비용 예측

| 리소스 | 스펙 | 비용/월 |
|--------|------|---------|
| EC2 t3.medium | 2 vCPU, 4GB | $30 |
| EBS 30GB | SSD | $3 |
| S3 100GB | 스토리지 | $2 |
| CloudFront | CDN | $10 |
| **Total** | | **$45** |

### 절약 팁

```bash
# 1. 스팟 인스턴스 (70% 할인)
# 2. Reserved Instance (1년 계약)
# 3. S3 Lifecycle (오래된 파일 자동 삭제)
# 4. CloudFront 캐싱
# 5. Lambda (사용량 기반)
```

---

## ✅ 배포 체크리스트

### 배포 전

- [ ] 모든 테스트 통과
- [ ] API 키 환경 변수 설정
- [ ] 보안 그룹 설정
- [ ] 도메인 DNS 설정
- [ ] SSL 인증서 발급
- [ ] 백업 전략 수립

### 배포 후

- [ ] 헬스 체크 확인
- [ ] 모니터링 대시보드 설정
- [ ] 로그 수집 확인
- [ ] 성능 테스트
- [ ] 에러 알림 설정
- [ ] 문서 업데이트

---

## 🆘 트러블슈팅

### 일반적 문제

**Q: 컨테이너가 시작되지 않음**
```bash
# 로그 확인
docker logs eva-agent

# 환경 변수 확인
docker exec eva-agent env | grep API_KEY
```

**Q: 메모리 부족**
```bash
# Docker 메모리 제한 증가
docker run -m 4g eva-agent
```

**Q: API 타임아웃**
```bash
# Nginx 타임아웃 증가
proxy_read_timeout 600s;
```

---

**문서 끝** - 성공적인 배포를 기원합니다! 🚀