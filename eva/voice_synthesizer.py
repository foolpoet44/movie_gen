"""
음성 합성 모듈
TTS API를 통한 음성 파일 생성
"""

import requests
import os
from abc import ABC, abstractmethod
from typing import List, Optional
from dataclasses import dataclass
from .script_generator import Script
from gtts import gTTS
import io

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
        if not self.api_key:
             raise ValueError("Typecast API Key is missing")

        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {
            "text": text,
            "actor_id": actor_id,
            "emotion": emotion
        }
        
        try:
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            return response.content
        except Exception as e:
            print(f"TTS API Error: {e}")
            return b"" 

class GTTSProvider(TTSProvider):
    """Google TTS (Free Fallback)"""
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        try:
            # gTTS 생성
            tts = gTTS(text=text, lang='ko')
            # 메모리에 저장 후 bytes 반환
            fp = io.BytesIO()
            tts.write_to_fp(fp)
            return fp.getvalue()
        except Exception as e:
            print(f"gTTS Error: {e}")
            return b""

class MockProvider(TTSProvider):
    """Mock TTS for testing without API keys"""
    def text_to_speech(self, text: str, **kwargs) -> bytes:
        return b"" 

class VoiceSynthesizer:
    """
    음성 합성기
    
    스크립트를 음성 파일로 변환합니다.
    """
    
    def __init__(self, provider_name: str = "typecast", api_key: Optional[str] = None):
        """
        초기화
        
        Args:
            provider: TTS 제공자 ('typecast', 'elai', 'gtts')
        """
        self.provider = self._create_provider(provider_name, api_key)
    
    def synthesize(self, scripts: List[Script], output_dir: str = "./output/audio") -> List[AudioFile]:
        """
        음성 합성
        
        Args:
            scripts: 스크립트 목록
        
        Returns:
            List[AudioFile]: 생성된 음성 파일 목록
        """
        audio_files = []
        os.makedirs(output_dir, exist_ok=True)
        
        for script in scripts:
            audio_path = os.path.join(output_dir, f"slide_{script.slide_index}.mp3")
            
            # Remove previous file if empty
            if os.path.exists(audio_path) and os.path.getsize(audio_path) == 0:
                os.remove(audio_path)

            # Skip if already exists (simple caching)
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                audio_files.append(AudioFile(
                    path=audio_path,
                    duration=script.estimated_duration 
                ))
                continue

            try:
                audio_data = self.provider.text_to_speech(script.text)
                
                if not audio_data:
                    print(f"Warning: No audio data for slide {script.slide_index}")
                    # If provider failed (e.g. Typecast error), try fallback to gTTS
                    if not isinstance(self.provider, GTTSProvider):
                        print("Attempting fallback to gTTS...")
                        fallback = GTTSProvider()
                        audio_data = fallback.text_to_speech(script.text)

                if audio_data:
                    self._save_audio(audio_data, audio_path)
                    
                    audio_files.append(AudioFile(
                        path=audio_path,
                        duration=script.estimated_duration
                    ))
                else:
                    # Final fallback: create silent file to prevent crashes
                     with open(audio_path, 'wb') as f:
                         f.write(b'') 
            except Exception as e:
                print(f"Error synthesizing slide {script.slide_index}: {e}")
        
        return audio_files
    
    def _create_provider(self, provider_name: str, api_key: Optional[str]) -> TTSProvider:
        """Provider 생성"""
        if provider_name == "typecast" and api_key:
            return TypecastProvider(api_key=api_key)
        
        # Fallback to GTTS if no key provided
        print("Using GTTS (Google TTS) as fallback provider.")
        return GTTSProvider()
    
    def _save_audio(self, audio_data: bytes, path: str):
        """음성 파일 저장"""
        with open(path, 'wb') as f:
            f.write(audio_data)
