import os
import logging
from datetime import datetime, date
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Supabase configuration
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# Initialize Supabase client
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("✅ Supabase client initialized successfully")
except Exception as e:
    logger.error(f"❌ Failed to initialize Supabase client: {e}")
    supabase = None


def init_database():
    """Initialize database tables if they don't exist"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return False
    
    try:
        result = supabase.table('uzbek_europe_users').select('id').limit(1).execute()
        logger.info("✅ Database connection validated")
        return True
    except Exception as e:
        logger.error(f"❌ Database validation failed: {e}")
        logger.info("📋 Please create the following tables in Supabase:")
        return False


async def save_user(user_id: int, username: str = None, first_name: str = None, last_name: str = None) -> bool:
    """Save or update user information"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return False
    
    try:
        # Check if user exists
        existing_user = supabase.table('uzbek_europe_users').select('*').eq('user_id', user_id).execute()
        
        user_data = {
            'user_id': user_id,
            'username': username,
            'first_name': first_name,
            'last_name': last_name,
            'updated_at': datetime.now().isoformat()
        }
        
        if existing_user.data:
            # Update existing user
            supabase.table('uzbek_europe_users').update(user_data).eq('user_id', user_id).execute()
            logger.info(f"✅ Updated user {user_id}")
        else:
            # Insert new user
            user_data['created_at'] = datetime.now().isoformat()
            supabase.table('uzbek_europe_users').insert(user_data).execute()
            logger.info(f"✅ Inserted new user {user_id}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Error saving user {user_id}: {e}")
        return False


async def save_question(user_id: int, username: str = None, question: str = "") -> int:
    """Save user question to database"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return 0
    
    try:
        question_data = {
            'user_id': user_id,
            'username': username,
            'question': question,
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        result = supabase.table('questions').insert(question_data).execute()
        
        if result.data:
            question_id = result.data[0]['id']
            logger.info(f"✅ Saved question #{question_id} from user {user_id}")
            return question_id
        else:
            logger.error(f"❌ Failed to save question from user {user_id}")
            return 0
    except Exception as e:
        logger.error(f"❌ Error saving question from user {user_id}: {e}")
        return 0


async def get_user_stats() -> dict:
    """Get user and question statistics"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return {}
    
    try:
        # Total users
        total_users = supabase.table('uzbek_europe_users').select('id', count='exact').execute()
        total_users_count = total_users.count if total_users.count else 0
        
        # Users today
        today = date.today().isoformat()
        today_users = supabase.table('uzbek_europe_users').select('id', count='exact').gte('created_at', today).execute()
        today_users_count = today_users.count if today_users.count else 0
        
        # Total questions
        total_questions = supabase.table('questions').select('id', count='exact').execute()
        total_questions_count = total_questions.count if total_questions.count else 0
        
        # Questions today
        today_questions = supabase.table('questions').select('id', count='exact').gte('created_at', today).execute()
        today_questions_count = today_questions.count if today_questions.count else 0
        
        stats = {
            'total_users': total_users_count,
            'today_users': today_users_count,
            'total_questions': total_questions_count,
            'today_questions': today_questions_count
        }
        
        logger.info(f"📊 Retrieved stats: {stats}")
        return stats
    except Exception as e:
        logger.error(f"❌ Error retrieving stats: {e}")
        return {
            'total_users': 0,
            'today_users': 0,
            'total_questions': 0,
            'today_questions': 0
        }


async def update_question_status(question_id: int, status: str) -> bool:
    """Update question status (pending, answered, archived)"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return False
    
    try:
        supabase.table('questions').update({'status': status}).eq('id', question_id).execute()
        logger.info(f"✅ Updated question #{question_id} status to {status}")
        return True
    except Exception as e:
        logger.error(f"❌ Error updating question #{question_id}: {e}")
        return False


async def get_pending_questions(limit: int = 50) -> list:
    """Get all pending questions"""
    if not supabase:
        logger.error("❌ Supabase client not initialized")
        return []
    
    try:
        result = supabase.table('questions').select('*').eq('status', 'pending').order('created_at', desc=True).limit(limit).execute()
        return result.data if result.data else []
    except Exception as e:
        logger.error(f"❌ Error retrieving pending questions: {e}")
        return []