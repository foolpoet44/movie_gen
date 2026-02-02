"""
메인 에이전트
전체 파이프라인을 조율하는 중앙 컨트롤러
"""

from typing import Optional
from pathlib import Path
import os
import logging

from .utils.config import load_config
from .utils.logger import setup_logger
from .analyzer import ContentAnalyzer
from .script_generator import ScriptGenerator
from .voice_synthesizer import VoiceSynthesizer
from .video_compositor import VideoCompositor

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
        self.config = config or load_config()
        self.logger = setup_logger("EVA", os.path.join(self.config.get('log_dir', './logs'), 'eva.log'))
        self._initialize_components()
    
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
            Exception: 기타 오류
        """
        if verbose:
            self._print_header()
            
        output_dir = output_dir or self.config.get('output_dir', './output')
        
        try:
            # 1. 분석
            self._log_step(1, "PPT 분석 중...")
            content = self.analyzer.parse_ppt(ppt_path)
            structure = self.analyzer.analyze_structure(content)
            self.logger.info(f"Analyzed {content.total_slides} slides.")
            
            # 2. 스크립트 생성
            self._log_step(2, "스크립트 생성 중...")
            scripts = self.script_generator.generate(content, structure)
            self.logger.info(f"Generated {len(scripts)} scripts.")
            
            # 3. 음성 합성
            self._log_step(3, "음성 합성 중...")
            audio_files = self.voice_synthesizer.synthesize(
                scripts, 
                output_dir=os.path.join(output_dir, "audio")
            )
            self.logger.info(f"Synthesized {len(audio_files)} audio files.")
            
            # 4. 영상 합성
            self._log_step(4, "영상 합성 중...")
            video_path = self.video_compositor.compose(
                slides=content.slides,
                audios=audio_files,
                output_dir=os.path.join(output_dir, "videos")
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
        
        api_keys = self.config.get('api_keys', {})
        
        self.script_generator = ScriptGenerator(
            api_key=api_keys.get('google')
        )
        
        self.voice_synthesizer = VoiceSynthesizer(
            provider_name=self.config.get('tts_provider', 'typecast'),
            api_key=api_keys.get('typecast')
        )
        
        self.video_compositor = VideoCompositor()
    
    def _log_step(self, step: int, message: str):
        """단계 로깅"""
        print(f"[{step}/4] {message}")
        self.logger.info(f"Step {step}: {message}")

    def _print_header(self):
        print("\n=== Education Video Agent (EVA) ===")
        print("Starting video generation process...\n")
        
    def _log_completion(self, path: str):
        print(f"\n✅ Video generation complete!")
        print(f"Output: {path}\n")
        self.logger.info(f"Video generation complete: {path}")
