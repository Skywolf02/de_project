from backend.database import get_db_connection
from backend.utils import hash_password
import logging

logger = logging.getLogger(__name__)

class PasswordManager:
    def add_password(self, user_id: int, website: str, username: str, password: str) -> bool:
        """Adds a new password entry for a user."""
        hashed_password = hash_password(password)
        if not hashed_password:
            logger.error("Failed to hash password for new entry.")
            return False

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO passwords (user_id, website, username, password_hash) VALUES (?, ?, ?, ?)",
                (user_id, website, username, hashed_password)
            )
            conn.commit()
            logger.info(f"Password added for user {user_id} for website {website}.")
            return True
        except Exception as e:
            logger.error(f"Error adding password for user {user_id}, website {website}: {e}")
            return False
        finally:
            conn.close()

    def get_passwords(self, user_id: int) -> list:
        """Retrieves all password entries for a given user."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id, website, username, password_hash FROM passwords WHERE user_id = ?",
                (user_id,)
            )
            passwords = cursor.fetchall()
            # Convert Row objects to dictionaries for easier JSON serialization
            return [dict(row) for row in passwords]
        except Exception as e:
            logger.error(f"Error retrieving passwords for user {user_id}: {e}")
            return []
        finally:
            conn.close()

    def delete_password(self, user_id: int, password_id: int) -> bool:
        """Deletes a password entry for a given user and password ID."""
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "DELETE FROM passwords WHERE id = ? AND user_id = ?",
                (password_id, user_id)
            )
            conn.commit()
            if cursor.rowcount > 0:
                logger.info(f"Password ID {password_id} deleted for user {user_id}.")
                return True
            else:
                logger.warning(f"Password ID {password_id} not found or not owned by user {user_id}.")
                return False
        except Exception as e:
            logger.error(f"Error deleting password ID {password_id} for user {user_id}: {e}")
            return False
        finally:
            conn.close()

