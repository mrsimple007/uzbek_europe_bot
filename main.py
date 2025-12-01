import os
import logging
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from dotenv import load_dotenv

# Import subscription module
from subscribe import (
    force_subscription_check,
    setup_subscription_handlers,
    validate_bot_configuration,
)
from database import (
    init_database,
    save_user,
    save_question,
    get_user_stats,
)

# Import content
from content import *

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_USER_ID = int(os.environ.get("ADMIN_USER_ID", "0"))
ADMIN_USER_ID_EU = int(os.environ.get("ADMIN_USER_ID_EU", "0"))


# Keyboard layouts
def get_main_keyboard():
    """Main menu keyboard"""
    keyboard = [
        [KeyboardButton("📚 Umumiy Ma'lumot")],
        [KeyboardButton("🎓 Vebinarlar"), KeyboardButton("💼 Konsultatsiya")],
        [KeyboardButton("📖 Ko'rsatmalar")],
        [KeyboardButton("❓ Savol Berish")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)


def get_instructions_keyboard():
    """Instructions submenu keyboard with new structure"""
    keyboard = [
        # Education section
        [KeyboardButton("🎓 Bakalavr"), KeyboardButton("🎓 Magistratura")],
        [KeyboardButton("🎓 PhD"), KeyboardButton("🏫 Ausbildung")],
        
        # Opportunities section
        [KeyboardButton("💼 Work & Travel"), KeyboardButton("👶 Au-Pair")],
        [KeyboardButton("💼 Talaba Ishlari")],
        
        # General info section
        [KeyboardButton("1️⃣ Viza Turlari"), KeyboardButton("2️⃣ Ish Topish")],
        [KeyboardButton("5️⃣ ПМЖ"), KeyboardButton("6️⃣ Sug'urta")],
        [KeyboardButton("7️⃣ Til Sertifikatlari"), KeyboardButton("8️⃣ Til Kurslari")],
        [KeyboardButton("9️⃣ Bloklangan Hisob")],
        
        [KeyboardButton("🔙 Asosiy Menyu")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)

async def send_work_travel_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send Work & Travel information"""
    await update.message.reply_text(
        WORK_TRAVEL_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )

async def send_phd_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send PhD information"""
    await update.message.reply_text(
        PHD_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_masters_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send Master's information"""
    await update.message.reply_text(
        MASTERS_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_bachelor_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send Bachelor's information"""
    await update.message.reply_text(
        BACHELOR_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_au_pair_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send Au-Pair information"""
    await update.message.reply_text(
        AU_PAIR_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_student_jobs_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send student jobs information"""
    await update.message.reply_text(
        STUDENT_JOBS_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )



# Command handlers
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    # Check subscription first
    if not await force_subscription_check(update, context):
        return
    
    user = update.effective_user
    
    # Save user to database
    await save_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    await update.message.reply_text(
        WELCOME_MESSAGE,
        reply_markup=get_main_keyboard(),
        parse_mode='Markdown'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    if not await force_subscription_check(update, context):
        return
    
    await update.message.reply_text(
        HELP_TEXT,
        parse_mode='Markdown',
        reply_markup=get_main_keyboard()
    )


async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /ask command"""
    if not await force_subscription_check(update, context):
        return
    
    context.user_data['awaiting_question'] = True
    await update.message.reply_text(
        ASK_QUESTION_PROMPT,
        parse_mode='Markdown'
    )


# Message handlers
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all text messages"""
    if not await force_subscription_check(update, context):
        return
    
    text = update.message.text
    user = update.effective_user
    
    # Check if user is submitting a question
    if context.user_data.get('awaiting_question', False):
        await handle_user_question(update, context)
        return
    
    # Main menu options
    if text == "📚 Umumiy Ma'lumot":
        await update.message.reply_text(
            OVERALL_INFO,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    elif text == "🎓 Vebinarlar":
        await update.message.reply_text(
            WEBINAR_INFO,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    elif text == "💼 Konsultatsiya":
        await update.message.reply_text(
            CONSULTATION_INFO,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    elif text == "📖 Ko'rsatmalar":
        await update.message.reply_text(
            INSTRUCTIONS_MENU,
            parse_mode='Markdown',
            reply_markup=get_instructions_keyboard()
        )
    
    elif text == "❓ Savol Berish":
        context.user_data['awaiting_question'] = True
        await update.message.reply_text(
            ASK_QUESTION_PROMPT,
            parse_mode='Markdown'
        )
    
    # Instructions submenu
    elif text == "1️⃣ Viza Turlari":
        await send_visa_info(update, context)
    
    elif text == "2️⃣ Ish Topish":
        await send_work_info(update, context)
    
    elif text == "3️⃣ Ta'lim":
        await send_education_info(update, context)
    
    elif text == "4️⃣ Kollejlar":
        await send_college_info(update, context)
    
    elif text == "5️⃣ ПМЖ":
        await send_residence_info(update, context)
    
    elif text == "6️⃣ Sug'urta":
        await send_insurance_info(update, context)
    
    elif text == "7️⃣ Til Sertifikatlari":
        await send_language_certificates_info(update, context)
    
    elif text == "8️⃣ Til Kurslari":
        await send_language_courses_info(update, context)
    
    elif text == "9️⃣ Bloklangan Hisob":
        await send_blocked_account_info(update, context)
    elif text == "🎓 Bakalavr":
        await send_bachelor_info(update, context)
    
    elif text == "🎓 Magistratura":
        await send_masters_info(update, context)
    
    elif text == "🎓 PhD":
        await send_phd_info(update, context)
    
    elif text == "🏫 Ausbildung":
        await send_college_info(update, context)  # Use existing function
    
    # Opportunities
    elif text == "💼 Work & Travel":
        await send_work_travel_info(update, context)
    
    elif text == "👶 Au-Pair":
        await send_au_pair_info(update, context)
    
    elif text == "💼 Talaba Ishlari":
        await send_student_jobs_info(update, context)
    
    elif text == "🔙 Asosiy Menyu":
        await update.message.reply_text(
            BACK_TO_MAIN,
            reply_markup=get_main_keyboard()
        )
    
    else:
        await update.message.reply_text(
            INVALID_CHOICE,
            reply_markup=get_main_keyboard()
        )


async def handle_user_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle user questions and forward to admins"""
    user = update.effective_user
    question = update.message.text
    
    # Save question to database
    question_id = await save_question(
        user_id=user.id,
        username=user.username,
        question=question
    )
    
    # Format timestamp
    timestamp = datetime.now().strftime('%d.%m.%Y %H:%M')
    
    # Format message for admins using the content function
    admin_message = format_admin_question(
        question_id=question_id,
        user_id=user.id,
        first_name=user.first_name,
        username=user.username,
        question=question,
        timestamp=timestamp
    )
    
    # Send to both admins
    success_count = 0
    for admin_id in [ADMIN_USER_ID, ADMIN_USER_ID_EU]:
        if admin_id != 0:
            try:
                await context.bot.send_message(
                    chat_id=admin_id,
                    text=admin_message,
                    parse_mode='Markdown'
                )
                success_count += 1
            except Exception as e:
                logger.error(f"Failed to send question to admin {admin_id}: {e}")
    
    # Confirm to user
    if success_count > 0:
        await update.message.reply_text(
            QUESTION_SUBMITTED,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    else:
        await update.message.reply_text(
            QUESTION_ERROR,
            parse_mode='Markdown',
            reply_markup=get_main_keyboard()
        )
    
    # Reset state
    context.user_data['awaiting_question'] = False


# Information senders
async def send_visa_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send visa information"""
    await update.message.reply_text(
        VISA_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_work_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send work information"""
    await update.message.reply_text(
        WORK_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_education_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send education information"""
    await update.message.reply_text(
        EDUCATION_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_college_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send college information"""
    await update.message.reply_text(
        COLLEGE_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_residence_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send permanent residence information"""
    await update.message.reply_text(
        RESIDENCE_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_insurance_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send insurance information"""
    await update.message.reply_text(
        INSURANCE_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard()
    )


async def send_language_certificates_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send language certificates information"""
    await update.message.reply_text(
        LANGUAGE_CERTIFICATES_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_language_courses_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send language courses information"""
    await update.message.reply_text(
        LANGUAGE_COURSES_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


async def send_blocked_account_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send blocked account (Sperrkonto) information"""
    await update.message.reply_text(
        BLOCKED_ACCOUNT_INFO,
        parse_mode='Markdown',
        reply_markup=get_instructions_keyboard(),
        disable_web_page_preview=True
    )


# Admin command to get stats
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /stats command - admin only"""
    user = update.effective_user
    
    if user.id not in [ADMIN_USER_ID, ADMIN_USER_ID_EU]:
        await update.message.reply_text(ADMIN_ONLY)
        return
    
    stats = await get_user_stats()
    stats_text = format_stats_message(stats)
    
    await update.message.reply_text(
        stats_text,
        parse_mode='Markdown'
    )


# Error handler
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            ERROR_MESSAGE,
            reply_markup=get_main_keyboard()
        )


def main():
    """Main function to run the bot"""
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN not found in environment variables!")
        return
    
    # Initialize database
    init_database()
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Setup subscription handlers
    setup_subscription_handlers(application)
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ask", ask_command))
    application.add_handler(CommandHandler("stats", stats_command))
    
    # Add message handler
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Validate configuration on startup
    async def post_init(application: Application):
        await validate_bot_configuration(application.bot)
        logger.info("✅ Bot initialized successfully!")
    
    application.post_init = post_init
    
    # Start bot
    logger.info("🚀 Bot ishga tushmoqda...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()