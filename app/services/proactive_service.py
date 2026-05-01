from loguru import logger
from app.core.celery_app import celery_app
from sqlalchemy.sql import func
from app.db.database import SessionLocal
from app.models.user import User
from app.services.mem0_service import mem0_service
from app.services.groq_service import generate_reply
from telegram import Bot
from app.core.config import settings

@celery_app.task(name="app.services.proactive_service.evaluate_proactive_engagement")
def evaluate_proactive_engagement():
    """
    Celery task that evaluate users for proactive engagement.
    Check for users inactive for > 1 hour and send a context-aware nudge.
    """
    logger.info("Running proactive engagement evaluation task")
    db = SessionLocal()
    now = datetime.datetime.now(datetime.timezone.utc)
    one_hour_ago = now - datetime.timedelta(hours=1)
    twenty_four_hours_ago = now - datetime.timedelta(hours=24)

    # Find users who:
    # 1. Have a telegram_id
    # 2. Last interaction was > 1 hour ago
    # 3. Last proactive check was > 24 hours ago (or None)
    users_to_nudge = db.query(User).filter(
        User.telegram_id.isnot(None),
        User.last_interaction < one_hour_ago,
        (User.last_proactive_check == None) | (User.last_proactive_check < twenty_four_hours_ago)
    ).all()

    if not users_to_nudge:
        logger.info("No users to nudge at this time.")
        db.close()
        return

    logger.info(f"Found {len(users_to_nudge)} users to potentially nudge.")
    
    # We'll use a local bot instance to avoid connection pool issues
    bot = Bot(token=settings.bot_token)

    for user in users_to_nudge:
        try:
            # 1. Get recent memories
            memories = celery_app.loop.run_until_complete(mem0_service.get_memories(user.telegram_id, "recent conversation and user mood"))
            
            # 2. Generate a nudge message via Groq
            prompt = f"You are Echo, a friendly and supportive AI companion. The user has been quiet for an hour. Based on these recent memories: '{memories}', write a SHORT, non-intrusive, and very friendly check-in message. Focus on something you discussed recently. If there are no clear memories, just ask how their day is going in a warm way. Keep it under 2 sentences."
            
            nudge_text = celery_app.loop.run_until_complete(groq_service.generate_reply(prompt))
            
            if nudge_text:
                # 3. Send via Telegram
                celery_app.loop.run_until_complete(bot.send_message(chat_id=user.telegram_id, text=nudge_text))
                logger.info(f"Sent proactive nudge to user {user.telegram_id}")
                
                # 4. Update last_proactive_check
                user.last_proactive_check = func.now()
                db.commit()
        except Exception as e:
            logger.error(f"Error nudging user {user.telegram_id}: {e}")

    db.close()
