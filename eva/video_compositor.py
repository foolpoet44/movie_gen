"""
영상 합성 모듈
슬라이드 이미지와 음성을 결합하여 최종 영상 생성
"""

from moviepy.editor import *
from typing import List, Tuple
import os
from .analyzer import Slide
from .voice_synthesizer import AudioFile
from PIL import Image, ImageDraw, ImageFont
import math

class VideoCompositor:
    """
    영상 합성기 (Premium Design Edition)
    """
    
    # 영상 설정
    VIDEO_CONFIG = {
        "codec": "libx264",
        "audio_codec": "aac",
        "bitrate": "8000k", # Bitrate increased for quality
        "fps": 30 # Increased FPS
    }
    
    def compose(
        self,
        slides: List[Slide],
        audios: List[AudioFile],
        output_dir: str = "./output/videos"
    ) -> str:
        os.makedirs(output_dir, exist_ok=True)
        temp_img_dir = os.path.join(output_dir, "temp_images")
        os.makedirs(temp_img_dir, exist_ok=True)
        
        # 1. 슬라이드 → 프리미엄 이미지
        image_files = self._slides_to_images(slides, temp_img_dir)
        
        # 2. 클립 생성
        clips = []
        min_len = min(len(image_files), len(audios))
        
        for i in range(min_len):
            image = image_files[i]
            audio = audios[i]
            clip = self._create_clip(image, audio)
            if clip:
                clips.append(clip)
        
        if not clips:
            raise ValueError("No clips were created.")

        # 3. 클립 연결 (Crossfade transition)
        # Apply simple fadein/out or crossfade for premium feel
        clips_with_trans = []
        for i, clip in enumerate(clips):
            # Fade in first clip, fade out last
            c = clip.fadein(0.5).fadeout(0.5)
            clips_with_trans.append(c)
            
        final_video = concatenate_videoclips(clips_with_trans, method="compose")
        
        # 4. 저장
        output_path = os.path.join(output_dir, "final_video.mp4")
        final_video.write_videofile(output_path, **self.VIDEO_CONFIG)
        
        return output_path
    
    def _slides_to_images(self, slides: List[Slide], output_dir: str) -> List[str]:
        """슬라이드를 고품질 이미지로 렌더링"""
        images = []
        for i, slide in enumerate(slides):
            img_path = os.path.join(output_dir, f"slide_{i}.png")
            self._render_premium_slide(slide, i, len(slides), img_path)
            images.append(img_path)
        return images
    
    def _render_premium_slide(self, slide: Slide, index: int, total: int, output_path: str):
        """GenSpark 스타일의 프리미엄 슬라이드 렌더링"""
        width, height = 1920, 1080
        
        # 1. Background: Modern Deep Blue Gradient
        img = self._create_gradient_background(width, height, (15, 23, 42), (30, 41, 59)) # Slate-900 style
        d = ImageDraw.Draw(img, 'RGBA') # Use RGBA for transparency
        
        # Fonts
        title_font = self._load_font(80, bold=True)
        body_font = self._load_font(45, bold=False)
        footer_font = self._load_font(30, bold=False)
        
        # 2. Layout Elements
        
        # Top Bar (Accent)
        d.rectangle([(0, 0), (width, 15)], fill=(56, 189, 248)) # Sky-400 cyan accent
        
        # Slide Number / Progress
        progress_width = (index + 1) / total * width
        d.rectangle([(0, height-10), (progress_width, height)], fill=(56, 189, 248))
        
        # 3. Title Area
        # Title Background Glow (Subtle)
        # d.ellipse([(100, 50), (1000, 300)], fill=(255, 255, 255, 10))
        
        title_text = slide.title
        # Draw Title with Shadow
        d.text((104, 124), title_text, font=title_font, fill=(0, 0, 0, 100)) # Shadow
        d.text((100, 120), title_text, font=title_font, fill=(255, 255, 255)) # Text
        
        # Divider
        d.line([(100, 230), (1820, 230)], fill=(148, 163, 184), width=2)
        
        # 4. Content Area (Glassmorphism Card)
        card_margin = 100
        card_top = 280
        card_bottom = 900
        
        # Semantic background for content
        # We simulate a "Glass" card: white with low opacity
        overlay = Image.new('RGBA', img.size, (0,0,0,0))
        draw_ov = ImageDraw.Draw(overlay)
        draw_ov.rectangle([(card_margin, card_top), (width-card_margin, card_bottom)], 
                          fill=(255, 255, 255, 15), outline=(255,255,255, 30), width=1)
        img = Image.alpha_composite(img.convert('RGBA'), overlay)
        d = ImageDraw.Draw(img) # Re-get draw object
        
        # Draw Content Text
        content_text = slide.content
        lines = self._wrap_text(content_text, body_font, width - (card_margin*2) - 100)
        
        y_text = card_top + 60
        for line in lines:
            if y_text > card_bottom - 60:
                break
            # Bullet point style
            if line.strip().startswith("-") or line.strip().startswith("•"):
                d.text((card_margin + 60, y_text), "•", font=body_font, fill=(56, 189, 248))
                d.text((card_margin + 100, y_text), line.lstrip("-• "), font=body_font, fill=(226, 232, 240))
            else:
                d.text((card_margin + 60, y_text), line, font=body_font, fill=(226, 232, 240))
                
            y_text += 70 # Line spacing
            
        # 5. Footer
        d.text((width - 300, height - 60), f"Generated by EVA | Page {index+1}", font=footer_font, fill=(148, 163, 184))
        
        img.convert('RGB').save(output_path)
        
    def _create_gradient_background(self, width, height, start_color, end_color):
        base = Image.new('RGB', (width, height), start_color)
        top = Image.new('RGB', (width, height), end_color)
        mask = Image.new('L', (width, height))
        mask_data = []
        for y in range(height):
            mask_data.extend([int(255 * (y / height))] * width)
        mask.putdata(mask_data)
        base.paste(top, (0, 0), mask)
        return base

    def _load_font(self, size, bold=False):
        # Try to find a good font
        fonts = [
             "C:\\Windows\\Fonts\\malgunbd.ttf" if bold else "C:\\Windows\\Fonts\\malgun.ttf",
             "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
             "arial.ttf"
        ]
        for f in fonts:
            try:
                return ImageFont.truetype(f, size)
            except:
                continue
        return ImageFont.load_default()

    def _wrap_text(self, text, font, max_width):
        """Simple word wrap"""
        lines = []
        # Split by newlines first
        for paragraph in text.split('\n'):
            words = paragraph.split()
            if not words:
                lines.append("")
                continue
                
            current_line = words[0]
            for word in words[1:]:
                # Check width
                # Note: getsize is deprecated in newer Pillows, use getbbox or getlength
                # We use a rough estimate if getlength not available or simply try-except
                try:
                    w = font.getlength(current_line + " " + word)
                except AttributeError:
                    w = font.getsize(current_line + " " + word)[0]
                    
                if w < max_width:
                    current_line += " " + word
                else:
                    lines.append(current_line)
                    current_line = word
            lines.append(current_line)
        return lines

    def _create_clip(self, image_path: str, audio: AudioFile) -> VideoClip:
        # Same as before
        duration = audio.duration if hasattr(audio, 'duration') and audio.duration else 5.0
        
        if os.path.exists(image_path):
            clip = ImageClip(image_path).set_duration(duration)
        else:
             clip = ColorClip(size=(1920, 1080), color=(50, 50, 50)).set_duration(duration)
        
        try:
            if os.path.exists(audio.path) and os.path.getsize(audio.path) > 100:
                audio_clip = AudioFileClip(audio.path)
                clip = clip.set_duration(audio_clip.duration)
                clip = clip.set_audio(audio_clip)
        except Exception as e:
            print(f"Warning: Could not attach audio {audio.path}: {e}")
            
        return clip
