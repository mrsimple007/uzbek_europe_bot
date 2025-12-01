import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatMember
from telegram.ext import ContextTypes
from telegram.error import TelegramError, Forbidden, BadRequest

logger = logging.getLogger(__name__)

# Required channels - Add your channel here
REQUIRED_CHANNELS = [
    {
        'id': '@uzbek_europe',  # Your channel username
        'name': 'Germaniya | Evropa',
        'url': 'https://t.me/uzbek_europe'
    },
]

SUBSCRIPTION_REQUIRED_MSG = """🔒 **Botdan foydalanish uchun kanalimizga obuna bo'ling!**
━━━━━━━━━━━━━━━━━━━━━━━━

🇩🇪 Germaniyaga ko'chish, ishlash va o'qish bo'yicha barcha yangiliklar va foydali ma'lumotlarni kanalimizdan oling!

📢 **Nima olasiz:**
✅ Germaniya vizalari haqida
✅ Ish va ta'lim imkoniyatlari
✅ Ausbildung dasturlari
✅ Bepul konsultatsiyalar
✅ Vebinarlar va trening dashlar

👇 **Avval kanalga obuna bo'ling:**"""

SUCCESS_MSG = """🎉 **Rahmat! Obuna bo'lganingiz uchun!**
━━━━━━━━━━━━━━━━━━━━━━━━

✅ **Obuna tasdiqlandi!**

Ajoyib! Endi siz botning barcha imkoniyatlaridan foydalanishingiz mumkin!

🚀 **Boshlash uchun /start tugmasini bosing!**

📚 Germaniya haqida barcha ma'lumotlar sizning ixtiyoringizda!"""

STILL_NOT_SUBSCRIBED_MSG = """❌ **Avval kanalga obuna bo'ling!**
━━━━━━━━━━━━━━━━━━━━━━━━

⚠️ **Siz hali kanalga obuna bo'lmadingiz!**

Iltimos, avval kanalga obuna bo'lib, keyin "✅ Obunani Tekshirish" tugmasini bosing.

👇 **Quyidagi kanalga obuna bo'ling:**"""

CHECKING_MSG = """🔍 **Obuna tekshirilmoqda...**

⏳ Iltimos, kuting..."""

ERROR_MSG = """❌ **Xatolik yuz berdi!**
━━━━━━━━━━━━━━━━━━━━━━━━

🔧 **Texnik muammo yuz berdi.**

Iltimos, bir necha daqiqa o'tib qayta urinib ko'ring.

🔄 **Agar muammo davom etsa, admin bilan bog'laning.**"""

CHECK_SUBSCRIPTION_BTN = "✅ Obunani Tekshirish"
SUBSCRIBE_BTN = "📢 Obuna Bo'lish"


def format_user_info(user):
    """Format user information for logging"""
    if not user:
        return "unknown user"
    
    user_info = f"ID:{user.id}"
    if user.first_name:
        user_info += f" Name:{user.first_name}"
    if user.username:
        user_info += f" @{user.username}"
    
    return user_info


async def check_user_subscriptions(user_id: int, context: ContextTypes.DEFAULT_TYPE, user=None) -> dict:
    """Check if user is subscribed to all required channels"""
    unsubscribed_channels = []
    user_info = format_user_info(user) if user else f"ID:{user_id}"
    
    for channel in REQUIRED_CHANNELS:
        try:
            chat_member = await context.bot.get_chat_member(
                chat_id=channel['id'],
                user_id=user_id
            )
            
            if chat_member.status in [ChatMember.LEFT, ChatMember.BANNED]:
                unsubscribed_channels.append(channel)
                logger.info(f"❌ User {user_info} NOT subscribed to {channel['name']} (status: {chat_member.status})")
            else:
                logger.info(f"✅ User {user_info} subscribed to {channel['name']} (status: {chat_member.status})")
                
        except Forbidden as e:
            logger.error(f"❌ Bot forbidden to access channel {channel['id']}: {e}")
            unsubscribed_channels.append(channel)
            
        except BadRequest as e:
            if "user not found" in str(e).lower() or "chat not found" in str(e).lower():
                logger.info(f"❌ User {user_info} not found in channel {channel['id']}")
                unsubscribed_channels.append(channel)
            else:
                logger.error(f"❌ BadRequest error: {e}")
                unsubscribed_channels.append(channel)
                
        except TelegramError as e:
            logger.error(f"❌ Telegram error: {e}")
            unsubscribed_channels.append(channel)
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            unsubscribed_channels.append(channel)
    
    is_fully_subscribed = len(unsubscribed_channels) == 0
    logger.info(f"📊 Subscription check for {user_info}: {'✅ SUBSCRIBED' if is_fully_subscribed else '❌ NOT SUBSCRIBED'}")
    
    return {
        'is_subscribed': is_fully_subscribed,
        'unsubscribed_channels': unsubscribed_channels
    }


async def create_subscription_keyboard(unsubscribed_channels: list) -> InlineKeyboardMarkup:
    """Create keyboard with subscription buttons"""
    keyboard = []
    
    for channel in unsubscribed_channels:
        keyboard.append([
            InlineKeyboardButton(
                f"{SUBSCRIBE_BTN} {channel['name']}", 
                url=channel['url']
            )
        ])
    
    keyboard.append([
        InlineKeyboardButton(
            CHECK_SUBSCRIPTION_BTN,
            callback_data="check_subscription"
        )
    ])
    
    return InlineKeyboardMarkup(keyboard)


async def handle_unsubscribed_user(update: Update, context: ContextTypes.DEFAULT_TYPE, unsubscribed_channels: list):
    """Handle user who is not subscribed to required channels"""
    user = update.effective_user
    user_info = format_user_info(user)
    
    keyboard = await create_subscription_keyboard(unsubscribed_channels)
    
    try:
        if update.message:
            await update.message.reply_text(
                SUBSCRIPTION_REQUIRED_MSG,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            logger.info(f"✅ Sent subscription message to user {user_info}")
        elif update.callback_query:
            await update.callback_query.edit_message_text(
                SUBSCRIPTION_REQUIRED_MSG,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
            logger.info(f"✅ Sent subscription callback to user {user_info}")
    except Exception as e:
        logger.error(f"❌ Error sending subscription message: {e}")


async def handle_subscription_check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle subscription check callback"""
    query = update.callback_query
    if not query:
        logger.error("❌ No callback query found")
        return
    
    user = query.from_user
    if not user:
        logger.error("❌ No user found in callback query")
        return
    
    user_info = format_user_info(user)
    
    try:
        await query.answer(CHECKING_MSG, show_alert=False)
        
        await query.edit_message_text(
            CHECKING_MSG,
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"❌ Error showing checking message: {e}")
        return
    
    try:
        subscription_status = await check_user_subscriptions(user.id, context, user)
        
        if subscription_status['is_subscribed']:
            logger.info(f"🎉 User {user_info} subscribed to all channels!")
            
            try:
                await query.edit_message_text(
                    SUCCESS_MSG,
                    parse_mode='Markdown'
                )
                await query.message.reply_text(
                    "🚀 /start buyrug'ini bosing!",
                    parse_mode='Markdown'
                )
                logger.info(f"✅ Sent success message to user {user_info}")
            except Exception as e:
                logger.error(f"❌ Error editing message: {e}")
            
        else:
            logger.info(f"❌ User {user_info} still not subscribed")
            
            keyboard = await create_subscription_keyboard(subscription_status['unsubscribed_channels'])
            
            try:
                await query.edit_message_text(
                    STILL_NOT_SUBSCRIBED_MSG,
                    reply_markup=keyboard,
                    parse_mode='Markdown'
                )
                logger.info(f"✅ Sent 'not subscribed' message to user {user_info}")
            except Exception as e:
                logger.error(f"❌ Error editing message: {e}")
    
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        try:
            await query.edit_message_text(
                ERROR_MSG,
                parse_mode='Markdown'
            )
        except Exception as e2:
            logger.error(f"❌ Could not send error message: {e2}")


async def subscription_required_decorator(func):
    """Decorator to check subscription before executing function"""
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE, *args, **kwargs):
        user = update.effective_user
        if not user:
            logger.error("❌ No user found in decorator")
            return
        
        subscription_status = await check_user_subscriptions(user.id, context, user)
        
        if not subscription_status['is_subscribed']:
            await handle_unsubscribed_user(update, context, subscription_status['unsubscribed_channels'])
            return
        
        return await func(update, context, *args, **kwargs)
    
    return wrapper


async def force_subscription_check(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Force check subscription and block if not subscribed"""
    user = update.effective_user
    if not user:
        logger.error("❌ No user found")
        return False
    
    user_info = format_user_info(user)
    logger.info(f"🔒 Checking subscription for user {user_info}")
    subscription_status = await check_user_subscriptions(user.id, context, user)
    
    if not subscription_status['is_subscribed']:
        await handle_unsubscribed_user(update, context, subscription_status['unsubscribed_channels'])
        return False
    
    return True


def setup_subscription_handlers(application):
    """Setup subscription check handlers"""
    from telegram.ext import CallbackQueryHandler
    
    subscription_handler = CallbackQueryHandler(
        handle_subscription_check,
        pattern="^check_subscription$"
    )
    
    application.add_handler(subscription_handler)
    logger.info("✅ Subscription handlers registered")


async def validate_bot_configuration(context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Validate bot has access to required channels"""
    logger.info("🔍 Validating bot configuration...")
    
    for channel in REQUIRED_CHANNELS:
        try:
            chat = await context.bot.get_chat(channel['id'])
            
            try:
                bot_member = await context.bot.get_chat_member(channel['id'], context.bot.id)
                if bot_member.status in [ChatMember.ADMINISTRATOR, ChatMember.OWNER]:
                    logger.info(f"✅ Bot is admin in: {chat.title}")
                else:
                    logger.warning(f"⚠️ Bot is not admin in: {chat.title}")
            except Exception as e:
                logger.warning(f"⚠️ Could not check bot admin status: {e}")
                
        except Exception as e:
            logger.error(f"❌ Bot cannot access channel {channel['id']}: {e}")
            logger.error(f"⚠️ Make sure bot is added as admin to the channel!")
            return False
    
    logger.info("✅ Bot configuration validated!")
    return True