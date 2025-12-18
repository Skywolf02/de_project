from backend.database import get_db_connection
from backend.utils import hash_password, check_password
import logging

logger = logging.getLogger(__name__)

class AuthManager:
    def register_user(self, name, email, username, password) -> bool:
        """Registers a new user."""
        hashed_password = hash_password(password)
        if not hashed_password:
            logger.error("Failed to hash password during registration.")
            return False

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO user (name, email, username, password) VALUES (?, ?, ?, ?)",
                (name, email, username, hashed_password)
            )
            conn.commit()
            logger.info(f"User {username} registered successfully.")
            return True
        except Exception as e:
            logger.error(f"Error registering user {username}: {e}")
            return False
        finally:
            conn.close()

    def login_user(self, username, password) -> Optional[dict]:
        """Authenticates a user."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, username, password FROM user WHERE username = ?", (username,))
            user = cursor.fetchone()
            if user and check_password(password, user['password']):
                logger.info(f"User {username} logged in successfully.")
                return {'id': user['id'], 'username': user['username']}
            else:
                logger.warning(f"Failed login attempt for user {username}.")
                return None
        except Exception as e:
            logger.error(f"Error during login for user {username}: {e}")
            return None
        finally:
            conn.close()

