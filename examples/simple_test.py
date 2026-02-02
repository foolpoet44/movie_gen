"""간단한 사용 예제"""
import os
import sys

# Add parent directory to path so we can import eva
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from eva import EducationVideoAgent

def create_dummy_pptx(filename):
    """Create a dummy PPTX file for testing if it doesn't exist"""
    try:
        from pptx import Presentation
        prs = Presentation()
        
        # Title Slide
        title_slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_slide_layout)
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        title.text = "Hello, World!"
        subtitle.text = "This is a test presentation."
        
        # Content Slide
        bullet_slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(bullet_slide_layout)
        shapes = slide.shapes
        title_shape = shapes.title
        body_shape = shapes.placeholders[1]
        title_shape.text = "Content Slide"
        tf = body_shape.text_frame
        tf.text = "This is the first bullet point"
        p = tf.add_paragraph()
        p.text = "This is the second bullet point"

        prs.save(filename)
        print(f"Created dummy PPTX at {filename}")
    except ImportError:
        print("python-pptx not installed, cannot create dummy file.")
    except Exception as e:
        print(f"Failed to create dummy PPTX: {e}")

def main():
    # Setup
    ppt_path = "sample.pptx"
    if not os.path.exists(ppt_path):
        create_dummy_pptx(ppt_path)
    
    if not os.path.exists(ppt_path):
        print(f"Error: {ppt_path} not found and could not be created.")
        return

    # 1. 에이전트 생성
    print("Initializing Agent...")
    try:
        agent = EducationVideoAgent()
        
        # 2. PPT → 영상 변환
        # Note: Without valid API keys, this might fail or run in mock mode if implemented
        print(f"Running agent on {ppt_path}...")
        video_path = agent.run(ppt_path)
        
        # 3. 결과 확인
        print(f"✅ 완성: {video_path}")
    except Exception as e:
        print(f"❌ Execution failed: {e}")

if __name__ == "__main__":
    main()
