
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from eva import EducationVideoAgent

def main():
    ppt_path = "c:\\download\\2026\\slide-agent2\\2026_AX_Education_Strategy_260202.pptx"
    
    if not os.path.exists(ppt_path):
        print(f"Error: File not found: {ppt_path}")
        return

    print(f"Starting video generation for: {ppt_path}")
    
    try:
        agent = EducationVideoAgent()
        video_path = agent.run(ppt_path)
        print(f"✅ Video generation successful!")
        print(f"Output: {video_path}")
    except Exception as e:
        print(f"❌ Error during generation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
