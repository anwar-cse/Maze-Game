# database_config.py
# MySQL Database Configuration

# Database connection settings
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # XAMPP default MySQL user
    'password': '',  # XAMPP default MySQL password (blank)
    'database': 'maze_game_db',
    'autocommit': True
}

# SQL Schema
CREATE_DATABASE_SQL = "CREATE DATABASE IF NOT EXISTS maze_game_db"

CREATE_USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

CREATE_SCORES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS scores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    level VARCHAR(20) NOT NULL,
    mode VARCHAR(10) NOT NULL,
    time_taken DECIMAL(8,2) NOT NULL,
    steps INT NOT NULL,
    bonus INT DEFAULT 0,
    total_score INT NOT NULL,
    date_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_scores (user_id, total_score DESC),
    INDEX idx_global_scores (total_score DESC)
)
"""