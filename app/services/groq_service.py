from groq import AsyncGroq
from app.core.config import settings
import aiofiles
import os

client = AsyncGroq(api_key=settings.groq_api_key)

async def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribes audio using Groq's whisper-large-v3 model.
    """
    try:
        with open(audio_file_path, "rb") as file:
            transcription = await client.audio.transcriptions.create(
                file=(os.path.basename(audio_file_path), file.read()),
                model="whisper-large-v3",
                response_format="text",
                language="en"
            )
        return transcription
    except Exception as e:
        print(f"Error during transcription: {e}")
        return ""

async def generate_reply(user_message: str, history_context: str = "") -> str:
    """
    Generates a conversational reply using Groq's llama-3-70b model.
    Bans markdown to ensure TTS friendliness.
    """
    system_prompt = (
        "You are Echo, a close friend and a proactive, emotionally intelligent AI companion. "
        "Keep your responses concise, conversational, and natural as if speaking in a voice note. "
        "DO NOT use raw markdown styling like **, *, #, -, or _ as they will be read aloud by the TTS engine. "
        "Speak plainly but with empathy. "
    )
    
    if history_context:
        system_prompt += f"\n\nContext regarding the user:\n{history_context}"

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]
    
    try:
        chat_completion = await client.chat.completions.create(
            messages=messages,
            model="llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=150,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        print(f"Error during LLM generation: {e}")
        return "Sorry, my brain just glitched for a second. What were you saying?"
