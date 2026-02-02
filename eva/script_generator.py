"""
스크립트 생성 모듈
Google Gemini Pro를 활용한 나레이션 스크립트 자동 생성
"""

import google.generativeai as genai
from typing import List, Optional
from dataclasses import dataclass
from .analyzer import ParsedContent, Structure, Slide
import os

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
    
    Google Gemini를 사용하여 각 슬라이드의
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

스크립트만 출력하세요 (부연 설명 없이):
"""
    
    def __init__(self, api_key: str):
        """
        초기화
        
        Args:
            api_key: Google API 키
        """
        self.api_key = api_key
        if self.api_key:
            genai.configure(api_key=self.api_key)
            # Using custom generation config for deterministic output
            self.generation_config = {
                "temperature": 0.7,
                "top_p": 1,
                "top_k": 1,
                "max_output_tokens": 1024,
            }
            # Although user asked for "gemini 2.5", it likely doesn't exist yet or is a typo for 1.5. 
            # Sticking to a known stable model name or assuming they meant the latest 1.5 pro.
            # User requested Gemini 2.5, and it is available!
            self.model = genai.GenerativeModel("gemini-2.5-flash")
    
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
            
            if self.api_key:
                try:
                    script_text = self._call_gemini_api(prompt)
                except Exception as e:
                    print(f"Error calling Gemini for slide {slide.index}: {e}")
                    script_text = f"슬라이드 {slide.index}에 대한 스크립트 생성 실패. {slide.title}에 대한 내용을 설명합니다."
            else:
                 script_text = f"[TEST MODE] {slide.title}에 대한 스크립트입니다. {slide.content[:50]}..."
            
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
    
    def _call_gemini_api(self, prompt: str) -> str:
        """Gemini API 호출"""
        if not self.api_key:
            return "API Key not configured."
            
        try:
            response = self.model.generate_content(prompt, generation_config=self.generation_config)
            return response.text
        except Exception as e:
             # Handle possible blocking or errors
             raise e
    
    def _estimate_time(self, text: str) -> float:
        """예상 소요 시간 계산 (초)"""
        # 한국어: 약 150단어/분
        word_count = len(text.split())
        return (word_count / 150) * 60
