import os
import asyncio
from fastapi import APIRouter, Request, BackgroundTasks
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters
from loguru import logger
from .core.config import settings
from .services import groq_service, tts_service, mem0_service
from sqlalchemy.sql import func
from .models.user import User
from .db.database import SessionLocal

router = APIRouter(prefix="/webhook")

class EchoBot:
    def __init__(self):
        self.app = ApplicationBuilder().token(settings.bot_token).build()
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(MessageHandler(filters.VOICE, self.handle_voice))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        from telegram.ext import CallbackQueryHandler
        self.app.add_handler(CallbackQueryHandler(self.handle_callback))
        
    async def handle_callback(self, update: Update, context):
        query = update.callback_query
        await query.answer()
        chat_id = update.effective_chat.id
        
        if query.data == 'summarize':
            await context.bot.send_chat_action(chat_id=chat_id, action='typing')
            
            db = SessionLocal()
            try:
                db_user = db.query(User).filter(User.telegram_id == str(chat_id)).first()
                memory_user_id = str(db_user.id) if db_user else str(chat_id)
            finally:
                db.close()
                
            memories = await mem0_service.mem0_service.get_memories(user_id=memory_user_id, query="recent conversation summary")
            prompt = f"Based on these memories: '{memories}', provide a VERY SHORT summary of our recent chat. 1-2 sentences max."
            summary = await groq_service.generate_reply(prompt)
            await query.edit_message_text(text=f"📝 **Summary:**\n{summary}")
        
        elif query.data == 'fun_fact':
            await context.bot.send_chat_action(chat_id=chat_id, action='typing')
            prompt = "Tell me a random fun fact that is interesting and short."
            fact = await groq_service.generate_reply(prompt)
            await query.message.reply_text(text=f"💡 **Fun Fact:**\n{fact}")
            
        elif query.data == 'help':
            await query.message.reply_text(
                text="🤖 **Help Menu:**\n- Just text me or send a voice note to chat!\n- I remember what we talk about using AI Memory.\n- I'll check in on you if you're away for a while!"
            )
        
    async def initialize(self):
        await self.app.initialize()
        await self.app.start()
        
        # If no webhook URL is set (or it's local), fallback to polling
        if not settings.webhook_url or "your-deployment-url" in settings.webhook_url:
            logger.info("No valid WEBHOOK_URL found. Starting in POLLING mode...")
            await self.app.updater.start_polling()
        else:
            logger.info(f"Setting webhook to {settings.webhook_url}")
            await self.app.bot.set_webhook(url=settings.webhook_url)
        
    async def process_update(self, update: Update):
        await self.app.process_update(update)

    async def start_command(self, update: Update, context):
        chat_id = update.effective_chat.id
        # Parse the deep link token if present (e.g. /start user_1)
        args = context.args
        if args and args[0].startswith("user_"):
            user_id_str = args[0].split("_")[1]
            try:
                user_id = int(user_id_str)
                # Link this telegram ID to the DB user
                db = SessionLocal()
                db_user = db.query(User).filter(User.id == user_id).first()
                if db_user:
                    if not db_user.is_active:
                        await context.bot.send_message(
                            chat_id=chat_id,
                            text="⚠️ Your account is not yet verified. Please verify your email on the dashboard first!"
                        )
                        db.close()
                        return
                        
                    db_user.telegram_id = str(chat_id)
                    db.commit()
                    db.close()
                    await context.bot.send_message(
                        chat_id=chat_id,
                        text="🎉 Success! Your Echo account is now linked to Telegram.\n\nTo personalize your experience, tell me a little bit about yourself. What are your main interests and goals?"
                    )
                    return
                db.close()
            except ValueError:
                pass

        await context.bot.send_message(
            chat_id=chat_id,
            text="Hi, I am Echo! Send me a voice note or text to chat. To get the most out of me, please create an account on our website first."
        )

    async def handle_voice(self, update, context):
        chat_id = update.effective_chat.id
        # Update last_interaction
        db = SessionLocal()
        db_user = db.query(User).filter(User.telegram_id == str(chat_id)).first()
        if db_user:
            db_user.last_interaction = func.now()
            db.commit()
        db.close()
        
        await context.bot.send_chat_action(chat_id=chat_id, action='record_voice')
        from app.tasks.tasks import process_voice_task
        process_voice_task.delay(str(chat_id), update.message.voice.file_id)

    async def handle_text(self, update, context):
        chat_id = update.effective_chat.id
        # Update last_interaction
        db = SessionLocal()
        db_user = db.query(User).filter(User.telegram_id == str(chat_id)).first()
        if db_user:
            db_user.last_interaction = func.now()
            db.commit()
        db.close()

        await context.bot.send_chat_action(chat_id=chat_id, action='typing')
        from app.tasks.tasks import process_text_task
        process_text_task.delay(str(chat_id), update.message.text)

bot_instance = EchoBot()

@router.post("/telegram")
async def telegram_webhook(request: Request, background_tasks: BackgroundTasks):
    data = await request.json()
    update = Update.de_json(data, bot_instance.app.bot)
    background_tasks.add_task(bot_instance.process_update, update)
    return {"status": "ok"}
