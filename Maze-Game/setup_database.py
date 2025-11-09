# setup_database.py
# Database setup script for Maze Game
# Run this script to create the database and tables

import mysql.connector
from mysql.connector import Error
from database_config import DB_CONFIG, CREATE_DATABASE_SQL, CREATE_USERS_TABLE_SQL, CREATE_SCORES_TABLE_SQL

def setup_database():
    """Setup the MySQL database and tables"""
    print("🎮 Maze Game Database Setup")
    print("=" * 40)
    
    try:
        # Connect without specifying database first
        temp_config = DB_CONFIG.copy()
        database_name = temp_config.pop('database', 'maze_game_db')
        
        print(f"📡 Connecting to MySQL server at {temp_config['host']}...")
        connection = mysql.connector.connect(**temp_config)
        cursor = connection.cursor()
        
        # Create database
        print(f"🗄️  Creating database '{database_name}'...")
        cursor.execute(CREATE_DATABASE_SQL)
        print("✅ Database created successfully!")
        
        cursor.close()
        connection.close()
        
        # Now connect to the specific database
        print(f"📡 Connecting to database '{database_name}'...")
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Create users table
        print("👥 Creating users table...")
        cursor.execute(CREATE_USERS_TABLE_SQL)
        print("✅ Users table created successfully!")
        
        # Create scores table
        print("🏆 Creating scores table...")
        cursor.execute(CREATE_SCORES_TABLE_SQL)
        print("✅ Scores table created successfully!")
        
        cursor.close()
        connection.close()
        
        print("\n🎉 Database setup completed successfully!")
        print("\n📋 Setup Summary:")
        print(f"   • Database: {database_name}")
        print(f"   • Host: {DB_CONFIG['host']}")
        print(f"   • User: {DB_CONFIG['user']}")
        print("   • Tables: users, scores")
        print("\n🚀 You can now run the maze game!")
        
    except Error as e:
        print(f"\n❌ Database setup failed: {e}")
        print("\n🔧 Troubleshooting:")
        print("   • Make sure MySQL server is running")
        print("   • Check your database credentials in database_config.py")
        print("   • Ensure your MySQL user has CREATE privileges")
        print("   • Verify the MySQL server is accessible")
        
        return False
    
    return True

def test_connection():
    """Test database connection"""
    print("\n🧪 Testing database connection...")
    
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        # Test queries
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM scores")
        score_count = cursor.fetchone()[0]
        
        print(f"✅ Connection successful!")
        print(f"   • Users in database: {user_count}")
        print(f"   • Scores in database: {score_count}")
        
        cursor.close()
        connection.close()
        
        return True
        
    except Error as e:
        print(f"❌ Connection test failed: {e}")
        return False

if __name__ == "__main__":
    print("🎮 Maze Game Database Setup Utility")
    print("=" * 50)
    
    # Check if user wants to proceed
    choice = input("\n❓ Do you want to setup the database? (y/n): ").lower().strip()
    
    if choice in ['y', 'yes']:
        success = setup_database()
        
        if success:
            # Test the connection
            test_choice = input("\n❓ Do you want to test the connection? (y/n): ").lower().strip()
            if test_choice in ['y', 'yes']:
                test_connection()
        
    else:
        print("👋 Setup cancelled by user.")
    
    input("\n⏎ Press Enter to exit...")