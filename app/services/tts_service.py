import edge_tts
import uuid
import os

# Create temporary directory for audio files if it doesn't exist
TEMP_DIR = os.path.join(os.getcwd(), "temp_audio")
os.makedirs(TEMP_DIR, exist_ok=True)

async def generate_audio(text: str) -> str:
    """
    Generates an MP3 audio file from text using edge-tts.
    Returns the file path of the generated audio.
    """
    # Use an expressive, natural sounding English voice
    voice = "en-US-ChristopherNeural"  # Or en-US-JennyNeural
    output_path = os.path.join(TEMP_DIR, f"{uuid.uuid4()}.mp3")
    
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_path)
        return output_path
    except Exception as e:
        print(f"Error during TTS generation: {e}")
        return ""
