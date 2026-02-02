"""
PPT 내용 분석 모듈
슬라이드 파싱 및 구조 분석
"""

from dataclasses import dataclass
from typing import List
from pptx import Presentation
import os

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
            title=slides[0].title if slides and slides[0].title else "Untitled"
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
        
    def _validate_file(self, ppt_path: str):
        if not os.path.exists(ppt_path):
            raise FileNotFoundError(f"PPT not found: {ppt_path}")
        # Simplistic validation
        if not ppt_path.lower().endswith(('.pptx', '.ppt')):
            raise ValueError("Invalid file format. Must be .pptx or .ppt")

    def _extract_title(self, slide) -> str:
        """슬라이드 제목 추출"""
        if slide.shapes.title and slide.shapes.title.text:
            return slide.shapes.title.text.strip()
        return ""
    
    def _extract_content(self, slide) -> str:
        """슬라이드 본문 추출"""
        text_parts = []
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.has_text_frame:
                 if slide.shapes.title and shape == slide.shapes.title:
                     continue
                 if shape.text.strip():
                     text_parts.append(shape.text.strip())
        return "\n".join(text_parts)
    
    def _extract_notes(self, slide) -> str:
        """스피커 노트 추출"""
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
            return slide.notes_slide.notes_text_frame.text
        return ""
        
    def _extract_images(self, slide) -> List[str]:
        """이미지 추출 (Placeholder)"""
        # In a real implementation, we would extract image blobs and save them.
        # For now, this returns a list of image filenames if we were to save them.
        return []

    def _classify_slide(self, slide, index: int, total: int) -> str:
        """슬라이드 타입 분류"""
        if index == 0:
            return "title"
        elif index == total - 1:
            return "conclusion"
        else:
            return "content"
    
    def _check_title_slide(self, content: ParsedContent) -> bool:
        return len(content.slides) > 0 and content.slides[0].slide_type == "title"

    def _check_conclusion(self, content: ParsedContent) -> bool:
        return len(content.slides) > 0 and content.slides[-1].slide_type == "conclusion"

    def _estimate_duration(self, content: ParsedContent) -> float:
        """예상 소요 시간 계산 (분)"""
        # 슬라이드당 평균 45초 (0.75분)
        return content.total_slides * 0.75
