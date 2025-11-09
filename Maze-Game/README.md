# Enhanced Maze Game with User Accounts

A comprehensive maze game built with Python and Pygame, featuring user authentication, database integration, and advanced scoring system.

## 🎮 Features

### Core Gameplay
- **Multiple Difficulty Levels**: Easy, Medium, Hard with different maze sizes
- **Game Modes**: Manual play, Auto-solve (BFS), Multiplayer
- **Level Progression**: Unlock levels by completing previous ones
- **Scoring System**: Time-based scoring with step efficiency bonuses

### User Account System
- **User Registration & Login**: Secure password hashing with bcrypt
- **Guest Mode**: Play without registration (limited features)
- **User Profiles**: View personal statistics and scores
- **Global Leaderboards**: Compare scores with other players
- **Database Integration**: MySQL backend for persistent data

### Enhanced Features
- **Timer & Best Times**: Track completion times and personal records
- **High Score Tracking**: Local and database-stored high scores
- **Random Maze Generation**: Unique mazes every game
- **Player Sprites**: Enhanced visual representation
- **Menu System**: Intuitive navigation with progress indicators

## 📋 Requirements

### System Requirements
- Python 3.8+
- MySQL Server 5.7+ or 8.0+
- Windows/Linux/macOS

### Python Dependencies
```
pygame==2.6.1
mysql-connector-python==8.2.0
bcrypt==4.1.2
```

## 🚀 Installation

### 1. Clone/Download the Project
```bash
git clone <repository-url>
cd Maze-Game
```

### 2. Install Python Dependencies
```bash
pip install pygame mysql-connector-python bcrypt
```

### 3. MySQL Setup

#### Install MySQL Server
- Download and install MySQL Server from [mysql.com](https://dev.mysql.com/downloads/mysql/)
- During installation, remember your root password

#### Configure Database Settings
1. Open `database_config.py`
2. Update the database configuration:
```python
DB_CONFIG = {
    'host': 'localhost',        # Your MySQL host
    'user': 'your_username',    # Your MySQL username  
    'password': 'your_password', # Your MySQL password
    'database': 'maze_game_db',
    'charset': 'utf8mb4',
    'autocommit': True
}
```

### 4. Initialize Database
Run the database setup script:
```bash
python setup_database.py
```

This will:
- Create the `maze_game_db` database
- Create the `users` and `scores` tables
- Test the connection

### 5. Run the Game
```bash
python mazeGame.py
```

## 🎯 How to Play

### First Time Setup
1. **Launch the game** - You'll see the authentication screen
2. **Register** - Create a new account or play as guest
3. **Login** - Access your profile and saved scores

### Game Controls
- **Arrow Keys** - Move player in manual mode
- **ESC** - Return to menu from any screen
- **L** - Toggle login/logout from main menu

### Game Modes
1. **Manual Mode** - Control player with arrow keys
2. **Auto Mode** - Watch BFS algorithm solve the maze
3. **Multiplayer** - Two players race to the exit

### Scoring System
- **Base Points**: 100 points for completion
- **Time Bonus**: Points for finishing quickly
- **Step Bonus**: Points for efficient movement
- **Difficulty Multiplier**: Higher points for harder levels

## 📁 Project Structure

```
Maze-Game/
├── mazeGame.py           # Main game file
├── maze.py               # Maze generation and solving
├── auth_ui.py            # Authentication UI components
├── database_manager.py   # Database operations
├── database_config.py    # Database configuration
├── setup_database.py     # Database setup utility
├── best_times.json       # Local best times storage
├── progress.json         # Level progression data
├── high_scores.json      # Local high scores
└── README.md            # This file
```

## 🗄️ Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Scores Table
```sql
CREATE TABLE scores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    level VARCHAR(20) NOT NULL,
    mode VARCHAR(10) NOT NULL,
    time_taken DECIMAL(10,2) NOT NULL,
    steps INT NOT NULL,
    bonus INT NOT NULL,
    total_score INT NOT NULL,
    date_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

## 🔧 Troubleshooting

### Database Connection Issues
1. **MySQL Server not running**
   ```bash
   # Windows
   net start mysql80
   
   # Linux/macOS
   sudo systemctl start mysql
   ```

2. **Connection denied**
   - Check username/password in `database_config.py`
   - Ensure MySQL user has proper privileges
   - Verify MySQL server is accepting connections

3. **Module not found errors**
   ```bash
   pip install pygame mysql-connector-python bcrypt
   ```

### Game Issues
1. **Maze not loading**
   - Check that `maze.py` is in the same directory
   - Verify maze files are present

2. **Score not saving**
   - Check database connection
   - Verify user is logged in (not guest mode)

## 🎉 Features Overview

### For Players
- ✅ Multiple difficulty levels with progression
- ✅ Personal best tracking and statistics
- ✅ Global leaderboards and rankings
- ✅ Secure user accounts with password protection
- ✅ Guest mode for quick play

### For Developers
- ✅ Modular code architecture
- ✅ Database abstraction layer
- ✅ Secure password hashing
- ✅ Error handling and validation
- ✅ Extensible scoring system

## 📝 Version History

- **v3.0** - User accounts and MySQL integration
- **v2.0** - Level progression and scoring system
- **v1.0** - Basic maze game with timer and menu

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests to improve the game!

## 📄 License

This project is open source and available under the MIT License.