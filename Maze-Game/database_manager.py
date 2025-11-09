# database_manager.py
# MySQL Database Manager for Maze Game User System

import mysql.connector
from mysql.connector import Error
import bcrypt
from datetime import datetime
from database_config import DB_CONFIG, CREATE_DATABASE_SQL, CREATE_USERS_TABLE_SQL, CREATE_SCORES_TABLE_SQL

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.setup_database()
    
    def setup_database(self):
        """Setup database and tables"""
        try:
            # First connect without specifying database to create it
            temp_config = DB_CONFIG.copy()
            temp_config.pop('database', None)
            
            temp_connection = mysql.connector.connect(**temp_config)
            cursor = temp_connection.cursor()
            
            # Create database if it doesn't exist
            cursor.execute(CREATE_DATABASE_SQL)
            cursor.close()
            temp_connection.close()
            
            # Now connect to the database
            self.connection = mysql.connector.connect(**DB_CONFIG)
            cursor = self.connection.cursor()
            
            # Create tables
            cursor.execute(CREATE_USERS_TABLE_SQL)
            cursor.execute(CREATE_SCORES_TABLE_SQL)
            
            cursor.close()
            print("✅ Database setup completed successfully")
            
        except Error as e:
            print(f"❌ Database setup error: {e}")
            self.connection = None
    
    def is_connected(self):
        """Check if database is connected"""
        return self.connection is not None and self.connection.is_connected()
    
    def hash_password(self, password):
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    def verify_password(self, password, hashed_password):
        """Verify password against hash"""
        # Convert to bytes if it's a string (from database)
        if isinstance(hashed_password, str):
            hashed_password = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password)
    
    def register_user(self, username, password):
        """Register a new user"""
        if not self.is_connected():
            return False, "Database connection error"
        
        try:
            cursor = self.connection.cursor()
            
            # Check if username already exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
            if cursor.fetchone():
                cursor.close()
                return False, "Username already exists"
            
            # Hash password and insert user
            hashed_password = self.hash_password(password)
            cursor.execute(
                "INSERT INTO users (username, hashed_password) VALUES (%s, %s)",
                (username, hashed_password)
            )
            
            cursor.close()
            return True, "Registration successful"
            
        except Error as e:
            return False, f"Registration error: {e}"
    
    def login_user(self, username, password):
        """Login user and return user ID if successful"""
        if not self.is_connected():
            return None, "Database connection error"
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "SELECT id, hashed_password FROM users WHERE username = %s",
                (username,)
            )
            
            result = cursor.fetchone()
            cursor.close()
            
            if not result:
                return None, "Username not found"
            
            user_id, hashed_password = result
            
            if self.verify_password(password, hashed_password):
                return user_id, "Login successful"
            else:
                return None, "Invalid password"
                
        except Error as e:
            return None, f"Login error: {e}"
    
    def save_score(self, user_id, level, mode, time_taken, steps, bonus, total_score):
        """Save user's game score"""
        if not self.is_connected():
            return False
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                INSERT INTO scores (user_id, level, mode, time_taken, steps, bonus, total_score)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (user_id, level, mode, time_taken, steps, bonus, total_score))
            
            cursor.close()
            return True
            
        except Error as e:
            print(f"Score save error: {e}")
            return False
    
    def get_user_top_scores(self, user_id, limit=10):
        """Get top scores for a specific user"""
        if not self.is_connected():
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT level, mode, time_taken, steps, bonus, total_score, date_time
                FROM scores 
                WHERE user_id = %s 
                ORDER BY total_score DESC 
                LIMIT %s
            """, (user_id, limit))
            
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            print(f"Error fetching user scores: {e}")
            return []
    
    def get_global_leaderboard(self, limit=10):
        """Get global top scores across all users with enhanced information"""
        if not self.is_connected():
            return []
        
        try:
            cursor = self.connection.cursor()
            # Enhanced query to get best score per user with additional info
            cursor.execute("""
                SELECT 
                    u.username,
                    MAX(s.total_score) AS highest_score,
                    s.level,
                    s.mode,
                    s.date_time,
                    COUNT(s.id) AS total_games,
                    AVG(s.total_score) AS avg_score
                FROM scores s
                JOIN users u ON s.user_id = u.id
                WHERE s.total_score = (
                    SELECT MAX(s2.total_score) 
                    FROM scores s2 
                    WHERE s2.user_id = s.user_id
                )
                GROUP BY u.id, u.username, s.level, s.mode, s.date_time
                ORDER BY highest_score DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            print(f"Error fetching global leaderboard: {e}")
            return []
    
    def get_player_global_rank(self, user_id):
        """Get player's global rank based on their highest score"""
        if not self.is_connected():
            return None, None, None
        
        try:
            cursor = self.connection.cursor()
            
            # Get player's best score
            cursor.execute("""
                SELECT MAX(total_score) AS best_score
                FROM scores 
                WHERE user_id = %s
            """, (user_id,))
            
            result = cursor.fetchone()
            if not result or result[0] is None:
                cursor.close()
                return None, 0, 0  # No scores yet
            
            player_best_score = result[0]
            
            # Get total number of players with scores
            cursor.execute("""
                SELECT COUNT(DISTINCT user_id) 
                FROM scores
            """)
            total_players = cursor.fetchone()[0]
            
            # Calculate rank by counting players with higher best scores
            cursor.execute("""
                SELECT COUNT(DISTINCT s1.user_id) + 1 AS rank
                FROM scores s1
                WHERE (
                    SELECT MAX(s2.total_score) 
                    FROM scores s2 
                    WHERE s2.user_id = s1.user_id
                ) > %s
            """, (player_best_score,))
            
            rank = cursor.fetchone()[0]
            cursor.close()
            
            return rank, player_best_score, total_players
            
        except Error as e:
            print(f"Error fetching player rank: {e}")
            return None, None, None
    
    def get_leaderboard_with_ranks(self, limit=10):
        """Get leaderboard with calculated ranks"""
        if not self.is_connected():
            return []
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY best_score DESC) AS rank,
                    username,
                    best_score,
                    level_achieved,
                    best_score_date,
                    total_games
                FROM (
                    SELECT 
                        u.id as user_id,
                        u.username,
                        MAX(s.total_score) AS best_score,
                        (SELECT s2.level FROM scores s2 WHERE s2.user_id = u.id AND s2.total_score = MAX(s.total_score) LIMIT 1) AS level_achieved,
                        (SELECT s2.date_time FROM scores s2 WHERE s2.user_id = u.id AND s2.total_score = MAX(s.total_score) LIMIT 1) AS best_score_date,
                        COUNT(s.id) AS total_games
                    FROM users u
                    JOIN scores s ON u.id = s.user_id
                    GROUP BY u.id, u.username
                ) AS user_stats
                ORDER BY best_score DESC
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            cursor.close()
            
            return results
            
        except Error as e:
            print(f"Error fetching ranked leaderboard: {e}")
            return []
    
    def update_player_rank_cache(self, user_id):
        """Update and cache player's current rank (optional optimization)"""
        rank, best_score, total_players = self.get_player_global_rank(user_id)
        return {
            'rank': rank,
            'best_score': best_score,
            'total_players': total_players,
            'percentile': round((total_players - rank + 1) / total_players * 100, 1) if total_players > 0 else 0
        }
    
    def get_username(self, user_id):
        """Get username by user ID"""
        if not self.is_connected():
            return "Unknown"
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
            result = cursor.fetchone()
            cursor.close()
            
            return result[0] if result else "Unknown"
            
        except Error as e:
            print(f"Error fetching username: {e}")
            return "Unknown"
    
    def close(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("✅ Database connection closed")

# Global database manager instance
db_manager = DatabaseManager()