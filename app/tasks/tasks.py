import os
import asyncio
from loguru import logger
from app.core.celery_app import celery_app
from app.services import groq_service, tts_service, mem0_service
from telegram import Bot
from app.core.config import settings

async def _get_bot():
    return Bot(token=settings.bot_token)

from app.db.database import SessionLocal
from app.models.user import User

def _get_user_id_by_chat_id(chat_id: str) -> str:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.telegram_id == chat_id).first()
        return str(user.id) if user else chat_id
    finally:
        db.close()

async def _process_voice_logic(chat_id: str, voice_file_id: str):
    bot = await _get_bot()
    try:
        # 1. Download voice note
        voice_file = await bot.get_file(voice_file_id)
        input_audio_path = os.path.join(tts_service.TEMP_DIR, f"{voice_file_id}.ogg")
        await voice_file.download_to_drive(custom_path=input_audio_path)
        
        # 2. Transcribe
        transcript = await groq_service.transcribe_audio(input_audio_path)
        
        if not transcript:
            await bot.send_message(chat_id=chat_id, text="Sorry, I couldn't hear that properly.")
            return

        # Retrieve Memory & Generate Reply
        memory_user_id = _get_user_id_by_chat_id(chat_id)
        history_context = await mem0_service.mem0_service.get_memories(user_id=memory_user_id, query=transcript)
        reply_text = await groq_service.generate_reply(user_message=transcript, history_context=history_context)
        
        # Save memory
        await mem0_service.mem0_service.add_memory(memory_user_id, f"User said: {transcript}\nAI replied: {reply_text}")
        
        # 4. Generate TTS Audio
        await bot.send_chat_action(chat_id=chat_id, action='record_voice')
        output_audio_path = await tts_service.generate_audio(reply_text)
        
        if output_audio_path:
            with open(output_audio_path, 'rb') as audio:
                await bot.send_voice(chat_id=chat_id, voice=audio)
            os.remove(output_audio_path)
        else:
            await bot.send_message(chat_id=chat_id, text=reply_text)
            
        os.remove(input_audio_path)
    except Exception as e:
        logger.error(f"Error in voice task: {e}")
        try:
            await bot.send_message(chat_id=chat_id, text="I ran into a small issue processing that, sorry!")
        except Exception as inner_e:
            logger.error(f"Failed to send error message to user: {inner_e}")

async def _process_text_logic(chat_id: str, text: str):
    bot = await _get_bot()
    try:
        await bot.send_chat_action(chat_id=chat_id, action='typing')
        # Retrieve Memory
        memory_user_id = _get_user_id_by_chat_id(chat_id)
        history_context = await mem0_service.mem0_service.get_memories(user_id=memory_user_id, query=text)
        reply_text = await groq_service.generate_reply(user_message=text, history_context=history_context)
        
        # Save memory
        await mem0_service.mem0_service.add_memory(memory_user_id, f"User said: {text}\nAI replied: {reply_text}")
        
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        keyboard = [
            [
                InlineKeyboardButton("📝 Summarize Chat", callback_data='summarize'),
                InlineKeyboardButton("💡 Fun Fact", callback_data='fun_fact'),
            ],
            [InlineKeyboardButton("❓ Help", callback_data='help')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await bot.send_message(chat_id=chat_id, text=reply_text, reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Error in text task: {e}")
        try:
            await bot.send_message(chat_id=chat_id, text="Something went wrong while thinking...")
        except Exception as inner_e:
            logger.error(f"Failed to send error message to user: {inner_e}")

@celery_app.task(name="app.tasks.tasks.process_voice_task")
def process_voice_task(chat_id: str, voice_file_id: str):
    asyncio.run(_process_voice_logic(chat_id, voice_file_id))

@celery_app.task(name="app.tasks.tasks.process_text_task")
def process_text_task(chat_id: str, text: str):
    asyncio.run(_process_text_logic(chat_id, text))
