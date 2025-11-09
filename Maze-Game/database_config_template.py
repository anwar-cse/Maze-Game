# database_config.py - UPDATE THIS FILE
# MySQL Database Configuration

# IMPORTANT: Update these settings with your MySQL credentials

DB_CONFIG = {
    'host': 'localhost',                    # MySQL server host
    'user': 'root',                         # YOUR MySQL username (change this!)
    'password': '',      # YOUR MySQL password (change this!)
    'database': 'maze_game_db',             # Database name
    'autocommit': True
}

# SQL Schema - DO NOT CHANGE THESE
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