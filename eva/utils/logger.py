"""로깅 유틸리티"""

import logging
from pathlib import Path

def setup_logger(name: str, log_file: str = "./logs/eva.log") -> logging.Logger:
    """로거 설정"""
    
    # 로그 디렉토리 생성
    try:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass # Ignore if already exists or permission issues (fallback to console)
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # 핸들러가 이미 있다면 추가하지 않음 (중복 방지)
    if logger.handlers:
        return logger
    
    # 파일 핸들러
    try:
        fh = logging.FileHandler(log_file, encoding='utf-8')
        fh.setLevel(logging.INFO)
        
        # 포맷
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        logger.addHandler(fh)
    except Exception as e:
        print(f"Warning: Could not setup file logging: {e}")
        
    # 콘솔 핸들러 추가
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    logger.addHandler(ch)
    
    return logger
