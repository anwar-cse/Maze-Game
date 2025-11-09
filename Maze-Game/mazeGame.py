# mazeGame.py
# Enhanced maze game with complete gameplay polish features
# Features: Timer & Score, Win Screen, Menu System, Player Sprites, User Accounts, Global Rankings

import pygame
import sys
import time
import json
import os
import maze as mz
from auth_ui import AuthScreen, UserProfileScreen
from database_manager import db_manager
from leaderboard_ui import LeaderboardScreen, RankNotification

# ----------------------------
# -------- CONFIG -------------
# ----------------------------
BLOCK_SIZE = 20
FPS = 60
AUTO_SPEED = 4
BEST_TIMES_FILE = "best_times.json"
PROGRESS_FILE = "progress.json"
HIGH_SCORES_FILE = "high_scores.json"

# Scoring constants
POINTS_PER_SECOND_SAVED = 10
POINTS_PER_STEP_SAVED = 5
BASE_COMPLETION_POINTS = 100

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 0, 180)
PURPLE = (128, 0, 128)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
LIGHT_GREEN = (173, 255, 47)
LIGHT_BLUE = (135, 206, 250)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
GOLD = (255, 215, 0)

# Modern colors
MODERN_SLATE = (71, 85, 105)  # Modern dark slate blue
MODERN_TEAL = (45, 67, 89)    # Modern dark teal

# Player colors
PLAYER1_COLOR = (0, 255, 0)  # Bright Green
PLAYER2_COLOR = (255, 100, 100)  # Light Red

# ----------------------------
# -------- GAME STATE --------
# ----------------------------
class GameState:
    AUTH = "auth"  # Authentication screen
    MENU = "menu"
    PLAYING = "playing"
    WIN = "win"
    PAUSED = "paused"
    PROFILE = "profile"  # User profile screen
    LEADERBOARD = "leaderboard"  # Global leaderboard screen

# ----------------------------
# -------- PROGRESS SYSTEM ---
# ----------------------------
def load_progress():
    """Load player progress from file"""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {"unlocked_levels": [1]}  # Start with level 1 unlocked
    return {"unlocked_levels": [1]}

def save_progress(progress):
    """Save player progress to file"""
    try:
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(progress, f, indent=2)
    except Exception as e:
        print(f"Failed to save progress: {e}")

def unlock_next_level(current_level):
    """Unlock the next level after completing current level"""
    progress = load_progress()
    next_level = current_level + 1
    if next_level <= 3 and next_level not in progress["unlocked_levels"]:
        progress["unlocked_levels"].append(next_level)
        progress["unlocked_levels"].sort()
        save_progress(progress)
        return True  # New level unlocked
    return False  # No new level to unlock

# ----------------------------
# -------- SCORING SYSTEM ----
# ----------------------------
def load_high_scores():
    """Load high scores from file"""
    if os.path.exists(HIGH_SCORES_FILE):
        try:
            with open(HIGH_SCORES_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_high_scores(scores):
    """Save high scores to file"""
    try:
        with open(HIGH_SCORES_FILE, 'w') as f:
            json.dump(scores, f, indent=2)
    except Exception as e:
        print(f"Failed to save high scores: {e}")

def calculate_score(time_taken, steps_taken, difficulty_level):
    """Calculate score based on time, steps, and difficulty"""
    # Base points for completion
    score = BASE_COMPLETION_POINTS
    
    # Difficulty multiplier
    difficulty_multiplier = {"Easy": 1.0, "Medium": 1.5, "Hard": 2.0}
    multiplier = difficulty_multiplier.get(difficulty_level.split()[0], 1.0)
    
    # Bonus for speed (assume target times: Easy=60s, Medium=90s, Hard=120s)
    target_times = {"Easy": 60, "Medium": 90, "Hard": 120}
    target_time = target_times.get(difficulty_level.split()[0], 90)
    time_bonus = max(0, (target_time - time_taken) * POINTS_PER_SECOND_SAVED)
    
    # Bonus for efficiency (assume target steps based on maze size)
    target_steps = {"Easy": 50, "Medium": 80, "Hard": 120}
    target_step = target_steps.get(difficulty_level.split()[0], 80)
    step_bonus = max(0, (target_step - steps_taken) * POINTS_PER_STEP_SAVED)
    
    # Calculate final score
    final_score = int((score + time_bonus + step_bonus) * multiplier)
    return max(final_score, 10)  # Minimum score of 10

def update_high_score(level, mode, score, time_taken, steps_taken, user_id=None):
    """Update high score for a level/mode combination and save to database if user is logged in"""
    # Always save to local file for backwards compatibility and guest mode
    high_scores = load_high_scores()
    key = f"{level}_{mode}"
    is_new_high_score = False
    
    if key not in high_scores or score > high_scores[key]["score"]:
        high_scores[key] = {
            "score": score,
            "time": time_taken,
            "steps": steps_taken
        }
        save_high_scores(high_scores)
        is_new_high_score = True
    
    # Save to database if user is logged in
    if user_id is not None:
        # Calculate bonus for database storage
        bonus = score - calculate_score(time_taken, steps_taken, level)
        bonus = max(0, bonus)  # Ensure bonus is not negative
        
        # Save to database
        db_manager.save_score(
            user_id=user_id,
            level=level,
            mode=mode,
            time_taken=time_taken,
            steps=steps_taken,
            bonus=bonus,
            total_score=score
        )
    
    return is_new_high_score
def load_best_times():
    """Load best times from file"""
    if os.path.exists(BEST_TIMES_FILE):
        try:
            with open(BEST_TIMES_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_best_times(times):
    """Save best times to file"""
    try:
        with open(BEST_TIMES_FILE, 'w') as f:
            json.dump(times, f, indent=2)
    except Exception as e:
        print(f"Failed to save best times: {e}")

def update_best_time(level_key, time_taken):
    """Update best time for a level"""
    best_times = load_best_times()
    if level_key not in best_times or time_taken < best_times[level_key]:
        best_times[level_key] = time_taken
        save_best_times(best_times)
        return True  # New record
    return False

# ----------------------------
# -------- BUTTON CLASS ------
# ----------------------------
class Button:
    def __init__(self, x, y, width, height, text, color=GRAY, text_color=WHITE, font_size=24):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.text_color = text_color
        self.font = pygame.font.SysFont(None, font_size)
        self.hovered = False
        
    def draw(self, screen):
        # Modern button styling with shadows and gradients
        shadow_rect = pygame.Rect(self.rect.x + 3, self.rect.y + 3, self.rect.width, self.rect.height)
        pygame.draw.rect(screen, (20, 20, 30), shadow_rect, border_radius=8)
        
        # Button color with hover effect
        if self.hovered:
            button_color = tuple(min(255, c + 40) for c in self.color)
        else:
            button_color = self.color
            
        pygame.draw.rect(screen, button_color, self.rect, border_radius=8)
        
        # Subtle border
        border_color = tuple(min(255, c + 60) for c in self.color)
        pygame.draw.rect(screen, border_color, self.rect, 2, border_radius=8)
        
        # Text with better centering
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False
# ----------------------------
# -------- MAZE GAME CLASS ---
# ----------------------------
class MazeGame:
    def __init__(self):
        pygame.init()
        self.clock = pygame.time.Clock()
        
        # Display setup
        self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT = 1000, 700
        self.screen = pygame.display.set_mode((self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption('Maze Runner - Modern Puzzle Adventure')
        
        # Try to load icon
        try:
            icon = pygame.image.load('mazeGameIcon.ico')
            pygame.display.set_icon(icon)
        except Exception:
            pass
            
        # Authentication UI
        self.auth_screen = AuthScreen(self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT)
        self.profile_screen = None
        self.leaderboard_screen = None
        
        # Ranking system
        self.rank_notification = None
        self.player_rank_info = None
        
        # User account state
        self.current_user_id = None
        self.current_username = "Guest"
        self.is_guest_mode = False
        
        # Game state
        self.state = GameState.AUTH  # Start with authentication
        self.maze = None
        self.level = None
        self.mode = None
        self.running = True
        
        # Timer variables
        self.start_time = None
        self.end_time = None
        self.game_time = 0
        
        # Scoring variables
        self.steps_taken = 0
        self.final_score = 0
        self.is_new_high_score = False
        self.level_unlocked = False
        
        # Player variables
        self.player = None
        self.player1 = None
        self.player2 = None
        self.player_path = []
        self.player1_path = []
        self.player2_path = []
        self.winner = None
        
        # Auto mode variables
        self.solution_steps = []
        self.auto_count = 0
        self.moving = False
        self.target_pos = None
        
        # Fonts
        self.font_small = pygame.font.SysFont(None, 24)
        self.font_medium = pygame.font.SysFont(None, 36)
        self.font_large = pygame.font.SysFont(None, 48)
        self.font_title = pygame.font.SysFont(None, 72)
        
        # Initialize menu
        self.init_menu()
        
    def init_menu(self):
        """Initialize menu buttons"""
        center_x = self.DISPLAY_WIDTH // 2
        button_width = 280
        button_height = 50
        spacing = 60
        start_y = 220
        
        self.menu_buttons = [
            Button(center_x - button_width//2, start_y + 0*spacing, button_width, button_height, "🎮 Manual Mode", (70, 130, 180)),
            Button(center_x - button_width//2, start_y + 1*spacing, button_width, button_height, "🤖 Auto Solver", (120, 80, 170)),
            Button(center_x - button_width//2, start_y + 2*spacing, button_width, button_height, "👥 Multiplayer", (180, 70, 130)),
            Button(center_x - button_width//2, start_y + 3*spacing, button_width, button_height, "🏆 Leaderboard", (255, 140, 0)),
            Button(center_x - button_width//2, start_y + 4*spacing, button_width, button_height, "👤 Profile", (100, 150, 255)),
            Button(center_x - button_width//2, start_y + 5*spacing, button_width, button_height, "❌ Exit", (200, 60, 60))
        ]
        
        # Level selection buttons
        level_button_width = 90
        level_start_x = center_x - (3 * level_button_width + 2 * 25) // 2
        level_y = start_y - 60
        
        self.level_buttons = [
            Button(level_start_x + 0*(level_button_width + 25), level_y, level_button_width, 40, "🟢 Easy", (60, 179, 113)),
            Button(level_start_x + 1*(level_button_width + 25), level_y, level_button_width, 40, "🟡 Medium", (255, 165, 0)),
            Button(level_start_x + 2*(level_button_width + 25), level_y, level_button_width, 40, "🔴 Hard", (220, 20, 60))
        ]
        
        # Load progress to determine unlocked levels
        self.progress = load_progress()
        self.unlocked_levels = self.progress["unlocked_levels"]
        
        self.selected_level = "1"  # Default to easy
        
        # Win screen buttons
        win_button_width = 200
        win_spacing = 60
        win_start_y = 350
        
        self.win_buttons = [
            Button(center_x - win_button_width//2, win_start_y + 0*win_spacing, win_button_width, button_height, "Restart Level", GREEN),
            Button(center_x - win_button_width//2, win_start_y + 1*win_spacing, win_button_width, button_height, "Next Level", BLUE),
            Button(center_x - win_button_width//2, win_start_y + 2*win_spacing, win_button_width, button_height, "Main Menu", GRAY),
            Button(center_x - win_button_width//2, win_start_y + 3*win_spacing, win_button_width, button_height, "Quit", (180, 0, 0))
        ]
    
    def load_maze(self, level_choice, mode="M"):
        """Load maze based on level choice and mode with multi-path support"""
        # Multi-path configuration - can be adjusted for different gameplay experiences
        enable_multipath = True  # Set to False for classic single-path mazes
        
        # Difficulty-based multi-path settings
        multipath_settings = {
            "1": {"path_density": 0.2, "difficulty": "easy"},    # Easy: More paths
            "2": {"path_density": 0.15, "difficulty": "medium"}, # Medium: Balanced
            "3": {"path_density": 0.1, "difficulty": "hard"}     # Hard: Fewer paths, more strategic
        }
        
        settings = multipath_settings.get(level_choice, multipath_settings["2"])
        
        # All modes now use random mazes with different sizes based on difficulty
        if level_choice == "1":  # Easy
            self.maze = mz.Maze(filename=None, width=21, height=21, 
                               multi_path=enable_multipath, 
                               path_density=settings["path_density"],
                               difficulty=settings["difficulty"])
            self.level = "Easy (Multi-Path)" if enable_multipath else "Easy (Random)"
        elif level_choice == "2":  # Medium
            self.maze = mz.Maze(filename=None, width=31, height=31,
                               multi_path=enable_multipath,
                               path_density=settings["path_density"],
                               difficulty=settings["difficulty"])
            self.level = "Medium (Multi-Path)" if enable_multipath else "Medium (Random)"
        elif level_choice == "3":  # Hard
            self.maze = mz.Maze(filename=None, width=41, height=41,
                               multi_path=enable_multipath,
                               path_density=settings["path_density"],
                               difficulty=settings["difficulty"])
            self.level = "Hard (Multi-Path)" if enable_multipath else "Hard (Random)"
        else:
            self.maze = mz.Maze(filename=None, width=31, height=31,
                               multi_path=enable_multipath,
                               path_density=0.15,
                               difficulty="medium")
            self.level = "Multi-Path" if enable_multipath else "Random"
    
    def init_game(self, mode):
        """Initialize game with selected mode"""
        self.mode = mode
        self.state = GameState.PLAYING
        self.start_time = time.time()
        self.winner = None
        self.steps_taken = 0  # Reset step counter
        self.final_score = 0
        self.is_new_high_score = False
        self.level_unlocked = False
        
        # Create maze surface
        self.maze_surface = pygame.Surface((BLOCK_SIZE * self.maze.width, BLOCK_SIZE * self.maze.height))
        
        # Initialize player positions
        start_r, start_c = self.maze.start
        goal_r, goal_c = self.maze.goal
        
        if mode == "MP":
            self.player1 = pygame.Rect(start_c * BLOCK_SIZE, start_r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
            self.player2 = pygame.Rect(start_c * BLOCK_SIZE, start_r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
            # Try to place player2 in adjacent cell
            if start_c + 1 < self.maze.width and not self.maze.walls[start_r][start_c + 1]:
                self.player2.x += BLOCK_SIZE
            self.player1_path = []
            self.player2_path = []
        else:
            self.player = pygame.Rect(start_c * BLOCK_SIZE, start_r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
            self.player_path = []
        
        # Auto mode setup
        if mode == "A":
            try:
                steps = self.maze.solve()
                self.solution_steps = [self.maze.start] + steps
                self.auto_count = 0
                self.moving = False
            except Exception as e:
                print("Auto solve failed:", e)
                self.mode = "M"  # Fallback to manual
    
    def draw_maze(self):
        """Draw the maze on the maze surface"""
        self.maze_surface.fill(BLACK)
        
        # Draw walls
        for i in range(self.maze.height):
            for j in range(self.maze.width):
                if self.maze.walls[i][j]:
                    pygame.draw.rect(self.maze_surface, MODERN_SLATE, 
                                   (j * BLOCK_SIZE, i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        
        # Draw start and goal
        start_r, start_c = self.maze.start
        goal_r, goal_c = self.maze.goal
        pygame.draw.rect(self.maze_surface, PURPLE, 
                        (start_c * BLOCK_SIZE, start_r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        pygame.draw.rect(self.maze_surface, RED, 
                        (goal_c * BLOCK_SIZE, goal_r * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        
        # Draw paths and players
        if self.mode == "MP":
            # Draw paths
            for cell in self.player1_path:
                pygame.draw.rect(self.maze_surface, LIGHT_GREEN, 
                               (cell[1] * BLOCK_SIZE, cell[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            for cell in self.player2_path:
                pygame.draw.rect(self.maze_surface, LIGHT_BLUE, 
                               (cell[1] * BLOCK_SIZE, cell[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            
            # Draw players with enhanced sprites
            self.draw_player_sprite(self.maze_surface, self.player1, PLAYER1_COLOR, "1")
            self.draw_player_sprite(self.maze_surface, self.player2, PLAYER2_COLOR, "2")
        else:
            # Draw path
            for cell in self.player_path:
                pygame.draw.rect(self.maze_surface, (144, 238, 144), 
                               (cell[1] * BLOCK_SIZE, cell[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            
            # Draw player
            self.draw_player_sprite(self.maze_surface, self.player, PLAYER1_COLOR, "P")
    
    def draw_player_sprite(self, surface, player_rect, color, label):
        """Draw an enhanced player sprite"""
        # Main circle
        center_x = player_rect.x + BLOCK_SIZE // 2
        center_y = player_rect.y + BLOCK_SIZE // 2
        radius = BLOCK_SIZE // 3
        
        pygame.draw.circle(surface, color, (center_x, center_y), radius)
        pygame.draw.circle(surface, WHITE, (center_x, center_y), radius, 2)
        
    def test_multiple_paths(self):
        """
        Test and display information about multiple paths in the maze
        Useful for debugging and verification
        """
        if hasattr(self.maze, 'multi_path') and self.maze.multi_path:
            print(f"\n=== MULTI-PATH MAZE ANALYSIS ===")
            print(f"Maze Size: {self.maze.width}x{self.maze.height}")
            print(f"Difficulty: {self.maze.difficulty}")
            print(f"Path Density: {self.maze.path_density}")
            
            # Find multiple paths
            paths = self.maze.get_all_paths(max_paths=5)
            print(f"Found {len(paths)} different paths:")
            
            for i, path in enumerate(paths):
                print(f"  Path {i+1}: {len(path)} steps")
            
            if len(paths) > 1:
                shortest = min(paths, key=len)
                longest = max(paths, key=len)
                print(f"Shortest path: {len(shortest)} steps")
                print(f"Longest path: {len(longest)} steps")
                print(f"Path variety: {len(longest) - len(shortest)} step difference")
            
            return paths
        else:
            print("Single-path maze - no alternative routes")
            return [self.maze.solve()] if self.maze.solve() else []
    
    
    def handle_movement(self, event):
        """Handle player movement"""
        if self.mode == "MP" and event.type == pygame.KEYDOWN:
            # Player1 (Arrow keys)
            new_pos1 = list(self.player1.topleft)
            if event.key == pygame.K_UP: new_pos1[1] -= BLOCK_SIZE
            elif event.key == pygame.K_DOWN: new_pos1[1] += BLOCK_SIZE
            elif event.key == pygame.K_LEFT: new_pos1[0] -= BLOCK_SIZE
            elif event.key == pygame.K_RIGHT: new_pos1[0] += BLOCK_SIZE
            
            row1, col1 = new_pos1[1] // BLOCK_SIZE, new_pos1[0] // BLOCK_SIZE
            if (0 <= row1 < self.maze.height and 0 <= col1 < self.maze.width and 
                not self.maze.walls[row1][col1]):
                self.player1.topleft = new_pos1
                self.player1_path.append((row1, col1))
                self.steps_taken += 1  # Count step for Player 1
            
            # Player2 (WASD)
            new_pos2 = list(self.player2.topleft)
            if event.key == pygame.K_w: new_pos2[1] -= BLOCK_SIZE
            elif event.key == pygame.K_s: new_pos2[1] += BLOCK_SIZE
            elif event.key == pygame.K_a: new_pos2[0] -= BLOCK_SIZE
            elif event.key == pygame.K_d: new_pos2[0] += BLOCK_SIZE
            
            row2, col2 = new_pos2[1] // BLOCK_SIZE, new_pos2[0] // BLOCK_SIZE
            if (0 <= row2 < self.maze.height and 0 <= col2 < self.maze.width and 
                not self.maze.walls[row2][col2]):
                self.player2.topleft = new_pos2
                self.player2_path.append((row2, col2))
                # Note: In multiplayer, we don't count steps for scoring
            
            # Reset key
            if event.key == pygame.K_r:
                self.reset_game()
                
        elif self.mode == "M" and event.type == pygame.KEYDOWN:
            new_pos = list(self.player.topleft)
            if event.key == pygame.K_UP: new_pos[1] -= BLOCK_SIZE
            elif event.key == pygame.K_DOWN: new_pos[1] += BLOCK_SIZE
            elif event.key == pygame.K_LEFT: new_pos[0] -= BLOCK_SIZE
            elif event.key == pygame.K_RIGHT: new_pos[0] += BLOCK_SIZE
            
            row, col = new_pos[1] // BLOCK_SIZE, new_pos[0] // BLOCK_SIZE
            if (0 <= row < self.maze.height and 0 <= col < self.maze.width and 
                not self.maze.walls[row][col]):
                self.player.topleft = new_pos
                self.player_path.append((row, col))
                self.steps_taken += 1  # Count step for single player
            
            # Reset key
            if event.key == pygame.K_r:
                self.reset_game()
            
            # Debug key to test multiple paths (T key)
            elif event.key == pygame.K_t:
                self.test_multiple_paths()
    
    def update_auto_mode(self):
        """Update auto mode movement"""
        if self.mode == "A" and self.solution_steps:
            if self.auto_count < len(self.solution_steps):
                if not self.moving:
                    next_cell = self.solution_steps[self.auto_count]
                    self.target_pos = (next_cell[1] * BLOCK_SIZE, next_cell[0] * BLOCK_SIZE)
                    self.moving = True
                    self.auto_count += 1
                    self.player_path.append(next_cell)
                    self.steps_taken += 1  # Count step for auto mode
                
                # Smooth movement
                dx = self.target_pos[0] - self.player.x
                dy = self.target_pos[1] - self.player.y
                if abs(dx) <= AUTO_SPEED and abs(dy) <= AUTO_SPEED:
                    self.player.topleft = self.target_pos
                    self.moving = False
                else:
                    self.player.x += AUTO_SPEED if dx > 0 else -AUTO_SPEED if dx < 0 else 0
                    self.player.y += AUTO_SPEED if dy > 0 else -AUTO_SPEED if dy < 0 else 0
    
    def check_win_condition(self):
        """Check if any player has won"""
        goal_pos = self.maze.goal
        
        if self.mode == "MP":
            pos1 = (self.player1.y // BLOCK_SIZE, self.player1.x // BLOCK_SIZE)
            pos2 = (self.player2.y // BLOCK_SIZE, self.player2.x // BLOCK_SIZE)
            
            if pos1 == goal_pos:
                self.winner = "Player 1 (Arrow Keys)"
                self.end_game()
            elif pos2 == goal_pos:
                self.winner = "Player 2 (WASD)"
                self.end_game()
        else:
            pos = (self.player.y // BLOCK_SIZE, self.player.x // BLOCK_SIZE)
            if pos == goal_pos:
                self.winner = "You"
                self.end_game()
    
    def end_game(self):
        """End the game and show win screen"""
        self.end_time = time.time()
        self.game_time = self.end_time - self.start_time
        self.state = GameState.WIN
        
        # Calculate score for single player modes
        if self.mode in ["M", "A"]:
            # Calculate score
            self.final_score = calculate_score(self.game_time, self.steps_taken, self.level)
            
            # Check for new high score
            level_num = int(self.selected_level)
            self.is_new_high_score = update_high_score(
                self.level.split()[0], self.mode, self.final_score, 
                self.game_time, self.steps_taken, self.current_user_id
            )
            
            # Update best time
            level_key = f"{self.level}_{self.mode}"
            if update_best_time(level_key, self.game_time):
                print(f"🏆 New best time for {self.level} ({self.mode})!")
            
            # Handle level progression
            self.level_unlocked = unlock_next_level(level_num)
            if self.level_unlocked:
                # Reload progress to update unlocked levels
                self.progress = load_progress()
                self.unlocked_levels = self.progress["unlocked_levels"]
            
            # Update player rank after game completion
            if not self.is_guest_mode and self.current_user_id:
                self.update_player_rank()
                self.show_rank_notification()
    
    def update_player_rank(self):
        """Update player's current global rank"""
        if not self.is_guest_mode and self.current_user_id:
            rank_info = db_manager.get_player_global_rank(self.current_user_id)
            if rank_info[0] is not None:
                self.player_rank_info = {
                    'rank': rank_info[0],
                    'best_score': rank_info[1],
                    'total_players': rank_info[2]
                }
    
    def show_rank_notification(self):
        """Show rank notification after game completion"""
        if self.player_rank_info:
            # Position notification in the center-right of screen
            x = self.DISPLAY_WIDTH - 300
            y = 100
            self.rank_notification = RankNotification(x, y, self.player_rank_info, duration=4000)
    
    def reset_game(self):
        """Reset the current game"""
        # All modes now generate new random mazes on reset
        self.load_maze(self.selected_level, self.mode)
        self.steps_taken = 0  # Reset step counter
        self.init_game(self.mode)
    
    def draw_timer_and_hud(self):
        """Draw timer and game HUD"""
        if self.state == GameState.PLAYING:
            current_time = time.time() - self.start_time
        else:
            current_time = self.game_time
        
        # Format time
        minutes = int(current_time // 60)
        seconds = int(current_time % 60)
        milliseconds = int((current_time * 100) % 100)
        time_text = f"Time: {minutes:02d}:{seconds:02d}.{milliseconds:02d}"
        
        # Draw timer
        timer_surf = self.font_medium.render(time_text, True, WHITE)
        self.screen.blit(timer_surf, (10, 10))
        
        # Draw mode and controls
        mode_text = f"Mode: {self.mode} | Level: {self.level} | Steps: {self.steps_taken}"
        mode_surf = self.font_small.render(mode_text, True, WHITE)
        self.screen.blit(mode_surf, (10, 50))
        
        if self.mode == "MP":
            controls_text = "Player 1: Arrow Keys | Player 2: WASD | R: Reset"
        else:
            controls_text = "Arrow Keys: Move | R: Reset | ESC: Menu"
        controls_surf = self.font_small.render(controls_text, True, WHITE)
        self.screen.blit(controls_surf, (10, 70))
        
        # Draw best time
        best_times = load_best_times()
        level_key = f"{self.level}_{self.mode}"
        if level_key in best_times:
            best_time = best_times[level_key]
            best_minutes = int(best_time // 60)
            best_seconds = int(best_time % 60)
            best_milliseconds = int((best_time * 100) % 100)
            best_text = f"Best: {best_minutes:02d}:{best_seconds:02d}.{best_milliseconds:02d}"
            best_surf = self.font_small.render(best_text, True, GOLD)
            self.screen.blit(best_surf, (10, 90))
    
    def draw_gradient_background(self):
        """Draw a modern gradient background"""
        for y in range(self.DISPLAY_HEIGHT):
            # Create a smooth gradient from dark blue to black
            ratio = y / self.DISPLAY_HEIGHT
            r = int(5 * (1 - ratio))
            g = int(10 * (1 - ratio))
            b = int(25 * (1 - ratio))
            color = (r, g, b)
            pygame.draw.line(self.screen, color, (0, y), (self.DISPLAY_WIDTH, y))
    
    def draw_menu(self):
        """Draw the main menu with modern styling"""
        # Modern gradient background
        self.draw_gradient_background()
        
        # Title
        title_surf = self.font_title.render("MAZE RUNNER", True, WHITE)
        title_rect = title_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 80))
        self.screen.blit(title_surf, title_rect)
        
        # User info display with modern styling
        if self.is_guest_mode:
            user_text = "Guest Mode"
            user_color = (255, 200, 100)  # Amber
        else:
            user_text = f"Welcome, {self.current_username}"
            user_color = (100, 255, 150)  # Light green
        
        user_surf = self.font_small.render(user_text, True, user_color)
        user_rect = user_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 110))
        self.screen.blit(user_surf, user_rect)
        
        # Level selection label
        level_label = self.font_medium.render("Choose Difficulty", True, WHITE)
        level_rect = level_label.get_rect(center=(self.DISPLAY_WIDTH//2, 140))
        self.screen.blit(level_label, level_rect)
        
        # Draw level buttons with lock status
        for i, button in enumerate(self.level_buttons):
            level_num = i + 1
            is_unlocked = level_num in self.unlocked_levels
            
            # Store original colors
            original_colors = [(60, 179, 113), (255, 165, 0), (220, 20, 60)]
            
            if str(level_num) == self.selected_level and is_unlocked:
                # Brighten the original color for selection
                base_color = original_colors[i]
                button.color = tuple(min(255, c + 40) for c in base_color)
            elif is_unlocked:
                # Use original color
                button.color = original_colors[i]
            else:
                button.color = (80, 80, 80)  # Dark gray for locked
                
            button.draw(self.screen)
            
            # Draw lock icon for locked levels
            if not is_unlocked:
                lock_text = self.font_small.render("🔒", True, WHITE)
                lock_rect = lock_text.get_rect(center=(button.rect.centerx, button.rect.centery + 15))
                self.screen.blit(lock_text, lock_rect)
        
        # Draw main menu buttons
        for i, button in enumerate(self.menu_buttons):
            # Update profile button text based on user state
            if i == 4:  # Profile button
                if self.is_guest_mode:
                    button.text = "🔒 Login Required"
                    button.color = (80, 80, 80)
                else:
                    button.text = "👤 Profile"
                    button.color = (100, 150, 255)
            
            button.draw(self.screen)
        
        # Modern footer
        footer_text = "Navigate with arrow keys • Complete levels to unlock new challenges"
        footer_surface = self.font_small.render(footer_text, True, (120, 120, 120))
        footer_rect = footer_surface.get_rect(center=(self.DISPLAY_WIDTH // 2, self.DISPLAY_HEIGHT - 30))
        self.screen.blit(footer_surface, footer_rect)
    
    def draw_win_screen(self):
        """Draw the win screen"""
        self.screen.fill(BLACK)
        
        # Win message
        win_text = f"🎉 {self.winner} Won! 🎉"
        win_surf = self.font_large.render(win_text, True, GOLD)
        win_rect = win_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 120))
        self.screen.blit(win_surf, win_rect)
        
        # Time and steps display
        minutes = int(self.game_time // 60)
        seconds = int(self.game_time % 60)
        milliseconds = int((self.game_time * 100) % 100)
        time_text = f"Time: {minutes:02d}:{seconds:02d}.{milliseconds:02d}"
        time_surf = self.font_medium.render(time_text, True, WHITE)
        time_rect = time_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 160))
        self.screen.blit(time_surf, time_rect)
        
        steps_text = f"Steps: {self.steps_taken}"
        steps_surf = self.font_medium.render(steps_text, True, WHITE)
        steps_rect = steps_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 185))
        self.screen.blit(steps_surf, steps_rect)
        
        # Score display for single player modes
        if self.mode in ["M", "A"]:
            score_text = f"Score: {self.final_score}"
            score_color = GOLD if self.is_new_high_score else WHITE
            score_surf = self.font_large.render(score_text, True, score_color)
            score_rect = score_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 220))
            self.screen.blit(score_surf, score_rect)
            
            # High score indicator
            if self.is_new_high_score:
                new_high_text = "🏆 NEW HIGH SCORE! 🏆"
                new_high_surf = self.font_medium.render(new_high_text, True, GOLD)
                new_high_rect = new_high_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 250))
                self.screen.blit(new_high_surf, new_high_rect)
            
            # Level unlock notification
            if self.level_unlocked:
                unlock_text = "🔓 NEW LEVEL UNLOCKED! 🔓"
                unlock_surf = self.font_medium.render(unlock_text, True, GREEN)
                unlock_rect = unlock_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 280))
                self.screen.blit(unlock_surf, unlock_rect)
        
        # Best time and high score comparison
        if self.mode in ["M", "A"]:
            best_times = load_best_times()
            level_key = f"{self.level}_{self.mode}"
            if level_key in best_times:
                best_time = best_times[level_key]
                best_minutes = int(best_time // 60)
                best_seconds = int(best_time % 60)
                best_milliseconds = int((best_time * 100) % 100)
                best_text = f"Best Time: {best_minutes:02d}:{best_seconds:02d}.{best_milliseconds:02d}"
                best_surf = self.font_small.render(best_text, True, GOLD)
                best_rect = best_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 310))
                self.screen.blit(best_surf, best_rect)
            
            # Show previous high score
            high_scores = load_high_scores()
            score_key = f"{self.level.split()[0]}_{self.mode}"
            if score_key in high_scores and not self.is_new_high_score:
                prev_high = high_scores[score_key]["score"]
                prev_text = f"High Score: {prev_high}"
                prev_surf = self.font_small.render(prev_text, True, GOLD)
                prev_rect = prev_surf.get_rect(center=(self.DISPLAY_WIDTH//2, 335))
                self.screen.blit(prev_surf, prev_rect)
        
        # Draw buttons
        for button in self.win_buttons:
            button.draw(self.screen)
    
    def handle_menu_events(self, event):
        """Handle menu events"""
        # Level selection
        for i, button in enumerate(self.level_buttons):
            if button.handle_event(event):
                level_num = i + 1
                if level_num in self.unlocked_levels:  # Only allow unlocked levels
                    self.selected_level = str(level_num)
        
        # Main menu buttons
        for i, button in enumerate(self.menu_buttons):
            if button.handle_event(event):
                try:
                    if i == 0:  # Play Manual
                        self.load_maze(self.selected_level, "M")
                        self.init_game("M")
                    elif i == 1:  # Play Auto
                        self.load_maze(self.selected_level, "A")
                        self.init_game("A")
                    elif i == 2:  # Play Multiplayer
                        self.load_maze(self.selected_level, "MP")
                        self.init_game("MP")
                    elif i == 3:  # Global Leaderboard
                        self.leaderboard_screen = LeaderboardScreen(
                            self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT, self.current_user_id
                        )
                        self.state = GameState.LEADERBOARD
                    elif i == 4:  # User Profile
                        if not self.is_guest_mode and self.current_user_id:
                            self.profile_screen = UserProfileScreen(
                                self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT,
                                self.current_user_id, self.current_username
                            )
                            self.state = GameState.PROFILE
                        else:
                            # Show message that profile requires login
                            print("Profile access requires user login")
                    elif i == 5:  # Quit
                        self.running = False
                except Exception as e:
                    print(f"Error: {e}")
                    # Stay in menu if there's an error
                    self.state = GameState.MENU
    
    def handle_win_events(self, event):
        """Handle win screen events"""
        for i, button in enumerate(self.win_buttons):
            if button.handle_event(event):
                if i == 0:  # Restart Level
                    self.reset_game()
                elif i == 1:  # Next Level
                    # Advance to next level if available
                    if self.selected_level in ["1", "2"]:
                        next_level = str(int(self.selected_level) + 1)
                        self.selected_level = next_level
                        self.load_maze(self.selected_level, self.mode)
                        self.init_game(self.mode)
                    else:
                        self.state = GameState.MENU
                elif i == 2:  # Main Menu
                    self.state = GameState.MENU
                elif i == 3:  # Quit
                    self.running = False
    
    def run(self):
        """Main game loop"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == GameState.PLAYING:
                            self.state = GameState.MENU
                        elif self.state == GameState.WIN:
                            self.state = GameState.MENU
                        elif self.state == GameState.PROFILE:
                            self.state = GameState.MENU
                        elif self.state == GameState.LEADERBOARD:
                            self.state = GameState.MENU
                    elif event.key == pygame.K_l and self.state == GameState.MENU:
                        # Handle logout/login toggle
                        if self.is_guest_mode:
                            # Go to login screen
                            self.state = GameState.AUTH
                        else:
                            # Logout
                            self.current_user_id = None
                            self.current_username = "Guest"
                            self.is_guest_mode = True
                            self.profile_screen = None
                            self.leaderboard_screen = None
                
                # Handle events based on current state
                if self.state == GameState.AUTH:
                    auth_result = self.auth_screen.handle_event(event)
                    if auth_result == "login_success":
                        self.current_user_id = self.auth_screen.current_user_id
                        self.current_username = self.auth_screen.current_username
                        self.is_guest_mode = False
                        # Initialize player rank information
                        self.update_player_rank()
                        self.state = GameState.MENU
                    elif auth_result == "guest_mode":
                        self.current_user_id = None
                        self.current_username = "Guest"
                        self.is_guest_mode = True
                        self.state = GameState.MENU
                
                elif self.state == GameState.PROFILE:
                    if self.profile_screen:
                        profile_result = self.profile_screen.handle_event(event)
                        if profile_result == "back_to_menu":
                            self.state = GameState.MENU
                        elif profile_result == "logout":
                            self.current_user_id = None
                            self.current_username = "Guest"
                            self.is_guest_mode = True
                            self.profile_screen = None
                            self.leaderboard_screen = None
                            self.state = GameState.AUTH
                        elif profile_result == "view_leaderboard":
                            self.leaderboard_screen = LeaderboardScreen(
                                self.DISPLAY_WIDTH, self.DISPLAY_HEIGHT, self.current_user_id
                            )
                            self.state = GameState.LEADERBOARD
                
                elif self.state == GameState.LEADERBOARD:
                    if self.leaderboard_screen:
                        leaderboard_result = self.leaderboard_screen.handle_event(event)
                        if leaderboard_result == "back_to_menu":
                            self.state = GameState.MENU
                        elif leaderboard_result == "refreshed":
                            # Leaderboard was refreshed, update player rank
                            self.update_player_rank()
                
                elif self.state == GameState.MENU:
                    self.handle_menu_events(event)
                elif self.state == GameState.PLAYING:
                    self.handle_movement(event)
                elif self.state == GameState.WIN:
                    self.handle_win_events(event)
            
            # Update game state
            if self.state == GameState.PLAYING:
                self.update_auto_mode()
                self.check_win_condition()
            elif self.state == GameState.AUTH:
                # Update auth screen animation
                dt = self.clock.get_time()
                self.auth_screen.update(dt)
            
            # Draw everything
            if self.state == GameState.MENU:
                self.draw_menu()
            elif self.state == GameState.PLAYING:
                if self.maze is not None:
                    self.draw_maze()
                    
                    # Scale and draw maze
                    maze_rect = self.maze_surface.get_rect()
                    if maze_rect.width > 0 and maze_rect.height > 0:
                        scale_factor = min(
                            (self.DISPLAY_WIDTH - 20) / maze_rect.width,
                            (self.DISPLAY_HEIGHT - 120) / maze_rect.height
                        )
                        scaled_width = int(maze_rect.width * scale_factor)
                        scaled_height = int(maze_rect.height * scale_factor)
                        
                        if scaled_width > 0 and scaled_height > 0:
                            scaled_maze = pygame.transform.scale(self.maze_surface, (scaled_width, scaled_height))
                            
                            self.screen.fill(BLACK)
                            maze_x = (self.DISPLAY_WIDTH - scaled_width) // 2
                            maze_y = 110 + (self.DISPLAY_HEIGHT - 110 - scaled_height) // 2
                            self.screen.blit(scaled_maze, (maze_x, maze_y))
                            
                            self.draw_timer_and_hud()
                        else:
                            # Fallback if scaling fails
                            self.screen.fill(BLACK)
                            error_text = self.font_medium.render("Error: Invalid maze size", True, WHITE)
                            error_rect = error_text.get_rect(center=(self.DISPLAY_WIDTH//2, self.DISPLAY_HEIGHT//2))
                            self.screen.blit(error_text, error_rect)
                    else:
                        # Fallback if maze surface is invalid
                        self.screen.fill(BLACK)
                        error_text = self.font_medium.render("Error: Failed to load maze", True, WHITE)
                        error_rect = error_text.get_rect(center=(self.DISPLAY_WIDTH//2, self.DISPLAY_HEIGHT//2))
                        self.screen.blit(error_text, error_rect)
                else:
                    # Fallback if maze is None
                    self.screen.fill(BLACK)
                    error_text = self.font_medium.render("Error: No maze loaded", True, WHITE)
                    error_rect = error_text.get_rect(center=(self.DISPLAY_WIDTH//2, self.DISPLAY_HEIGHT//2))
                    self.screen.blit(error_text, error_rect)
            elif self.state == GameState.WIN:
                self.draw_win_screen()
            elif self.state == GameState.AUTH:
                self.auth_screen.draw(self.screen)
            elif self.state == GameState.PROFILE:
                if self.profile_screen:
                    self.profile_screen.draw(self.screen)
            elif self.state == GameState.LEADERBOARD:
                if self.leaderboard_screen:
                    self.leaderboard_screen.draw(self.screen)
            
            # Draw rank notification if active
            if self.rank_notification:
                self.rank_notification.update()
                if self.rank_notification.active:
                    self.rank_notification.draw(self.screen)
                else:
                    self.rank_notification = None
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        # Cleanup
        db_manager.close()
        pygame.quit()
        sys.exit()

# ----------------------------
# -------- MAIN --------------
# ----------------------------
if __name__ == "__main__":
    game = MazeGame()
    game.run()



