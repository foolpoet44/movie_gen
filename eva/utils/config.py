"""설정 관리"""

import yaml
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

def load_config(config_path: str = "./config/config.yaml") -> dict:
    """설정 파일 로드"""
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
            
        # API Key Overrides from Environment
        if os.getenv("GOOGLE_API_KEY"):
            config.setdefault('api_keys', {})['google'] = os.getenv("GOOGLE_API_KEY")
        if os.getenv("TYPECAST_API_KEY"):
            config.setdefault('api_keys', {})['typecast'] = os.getenv("TYPECAST_API_KEY")
            
        return config
    except FileNotFoundError:
        return get_default_config()

def get_default_config() -> dict:
    """기본 설정 반환"""
    return {
        "output_dir": "./output",
        "temp_dir": "./output/temp",
        "log_level": "INFO",
        "tts_provider": "typecast",
        "video_resolution": [1920, 1080],
        "video_fps": 24,
        "api_keys": {
            "google": os.getenv("GOOGLE_API_KEY", ""),
            "typecast": os.getenv("TYPECAST_API_KEY", "")
        }
    }
