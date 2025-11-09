# leaderboard_ui.py
# Global Leaderboard and Ranking System UI Components

import pygame
from database_manager import db_manager

class LeaderboardScreen:
    """Global leaderboard screen showing top players"""
    
    def __init__(self, screen_width, screen_height, current_user_id=None):
        self.width = screen_width
        self.height = screen_height
        self.current_user_id = current_user_id
        self.font = pygame.font.Font(None, 28)
        self.title_font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 22)
        self.header_font = pygame.font.Font(None, 32)
        
        # Colors
        self.bg_color = (20, 20, 40)
        self.header_color = (255, 215, 0)  # Gold
        self.text_color = (255, 255, 255)
        self.highlight_color = (100, 255, 100)  # Green for current user
        self.row_alt_color = (40, 40, 60)  # Alternate row color
        
        # Buttons
        self.back_button = pygame.Rect(50, 50, 100, 40)
        self.refresh_button = pygame.Rect(self.width - 150, 50, 100, 40)
        
        # Scroll settings
        self.scroll_y = 0
        self.max_scroll = 0
        self.scroll_speed = 30
        
        # Load leaderboard data
        self.leaderboard_data = []
        self.current_user_rank = None
        self.load_leaderboard_data()
    
    def load_leaderboard_data(self):
        """Load leaderboard data from database"""
        self.leaderboard_data = db_manager.get_leaderboard_with_ranks(50)  # Get top 50
        
        # Get current user's rank if logged in
        if self.current_user_id:
            rank_info = db_manager.get_player_global_rank(self.current_user_id)
            if rank_info[0] is not None:
                self.current_user_rank = {
                    'rank': rank_info[0],
                    'best_score': rank_info[1],
                    'total_players': rank_info[2]
                }
    
    def handle_event(self, event):
        """Handle leaderboard screen events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            
            # Back button
            if self.back_button.collidepoint(mouse_x, mouse_y):
                return "back_to_menu"
            
            # Refresh button
            elif self.refresh_button.collidepoint(mouse_x, mouse_y):
                self.load_leaderboard_data()
                return "refreshed"
        
        # Scroll handling
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.scroll_y = max(0, self.scroll_y - self.scroll_speed)
            elif event.key == pygame.K_DOWN:
                self.scroll_y = min(self.max_scroll, self.scroll_y + self.scroll_speed)
        
        elif event.type == pygame.MOUSEWHEEL:
            # Mouse wheel scrolling
            self.scroll_y = max(0, min(self.max_scroll, self.scroll_y - event.y * self.scroll_speed))
        
        return None
    
    def draw(self, screen):
        """Draw the leaderboard screen"""
        screen.fill(self.bg_color)
        
        # Title
        title_text = "🏆 GLOBAL LEADERBOARD 🏆"
        title_surface = self.title_font.render(title_text, True, self.header_color)
        title_rect = title_surface.get_rect(center=(self.width // 2, 80))
        screen.blit(title_surface, title_rect)
        
        # Back button
        pygame.draw.rect(screen, (100, 100, 255), self.back_button)
        back_text = self.font.render("Back", True, self.text_color)
        back_rect = back_text.get_rect(center=self.back_button.center)
        screen.blit(back_text, back_rect)
        
        # Refresh button
        pygame.draw.rect(screen, (100, 255, 100), self.refresh_button)
        refresh_text = self.font.render("Refresh", True, self.text_color)
        refresh_rect = refresh_text.get_rect(center=self.refresh_button.center)
        screen.blit(refresh_text, refresh_rect)
        
        # Current user rank display (if logged in)
        if self.current_user_rank:
            rank_text = f"Your Rank: #{self.current_user_rank['rank']} out of {self.current_user_rank['total_players']} players"
            rank_surface = self.font.render(rank_text, True, self.highlight_color)
            rank_rect = rank_surface.get_rect(center=(self.width // 2, 120))
            screen.blit(rank_surface, rank_rect)
            
            # Best score
            score_text = f"Your Best Score: {self.current_user_rank['best_score']:,}"
            score_surface = self.small_font.render(score_text, True, self.highlight_color)
            score_rect = score_surface.get_rect(center=(self.width // 2, 140))
            screen.blit(score_surface, score_rect)
        
        # Table headers
        header_y = 180
        headers = ["Rank", "Player", "Best Score", "Level", "Date", "Games"]
        header_positions = [80, 200, 350, 480, 580, 680]
        
        for i, header in enumerate(headers):
            if i < len(header_positions):
                header_surface = self.header_font.render(header, True, self.header_color)
                screen.blit(header_surface, (header_positions[i], header_y))
        
        # Header underline
        pygame.draw.line(screen, self.header_color, (50, header_y + 35), (self.width - 50, header_y + 35), 2)
        
        # Leaderboard entries
        start_y = header_y + 50
        row_height = 35
        visible_rows = (self.height - start_y - 50) // row_height
        
        # Calculate max scroll
        total_rows = len(self.leaderboard_data)
        self.max_scroll = max(0, (total_rows - visible_rows) * row_height)
        
        # Get current user's username for highlighting
        current_username = db_manager.get_username(self.current_user_id) if self.current_user_id else None
        
        for i, row in enumerate(self.leaderboard_data):
            row_y = start_y + (i * row_height) - self.scroll_y
            
            # Skip rows that are not visible
            if row_y < start_y - row_height or row_y > self.height:
                continue
            
            rank, username, best_score, level_achieved, best_score_date, total_games = row
            
            # Highlight current user's row
            is_current_user = (username == current_username)
            row_color = self.highlight_color if is_current_user else self.text_color
            
            # Alternate row background
            if i % 2 == 0:
                pygame.draw.rect(screen, self.row_alt_color, 
                               (50, row_y - 5, self.width - 100, row_height))
            
            # Special highlighting for top 3
            if rank <= 3:
                medal_colors = {1: (255, 215, 0), 2: (192, 192, 192), 3: (205, 127, 50)}  # Gold, Silver, Bronze
                row_color = medal_colors.get(rank, row_color)
            
            # Draw rank with medal emoji for top 3
            rank_text = f"🥇" if rank == 1 else f"🥈" if rank == 2 else f"🥉" if rank == 3 else f"#{rank}"
            rank_surface = self.font.render(rank_text, True, row_color)
            screen.blit(rank_surface, (header_positions[0], row_y))
            
            # Draw username (truncate if too long)
            display_username = username[:12] + "..." if len(username) > 12 else username
            username_surface = self.font.render(display_username, True, row_color)
            screen.blit(username_surface, (header_positions[1], row_y))
            
            # Draw best score with formatting
            score_text = f"{best_score:,}"
            score_surface = self.font.render(score_text, True, row_color)
            screen.blit(score_surface, (header_positions[2], row_y))
            
            # Draw level achieved
            level_surface = self.font.render(str(level_achieved), True, row_color)
            screen.blit(level_surface, (header_positions[3], row_y))
            
            # Draw date (formatted)
            date_str = best_score_date.strftime("%m/%d/%y") if best_score_date else "N/A"
            date_surface = self.small_font.render(date_str, True, row_color)
            screen.blit(date_surface, (header_positions[4], row_y))
            
            # Draw total games
            games_surface = self.small_font.render(str(total_games), True, row_color)
            screen.blit(games_surface, (header_positions[5], row_y))
        
        # Scroll indicator
        if self.max_scroll > 0:
            scroll_height = max(20, int((visible_rows / total_rows) * (self.height - 200)))
            scroll_y = 200 + int((self.scroll_y / self.max_scroll) * (self.height - 200 - scroll_height))
            pygame.draw.rect(screen, (100, 100, 100), (self.width - 20, scroll_y, 10, scroll_height))
        
        # Instructions
        if len(self.leaderboard_data) > visible_rows:
            instruction_text = "Use arrow keys or mouse wheel to scroll"
            instruction_surface = self.small_font.render(instruction_text, True, (150, 150, 150))
            screen.blit(instruction_surface, (50, self.height - 30))
        
        # No data message
        if not self.leaderboard_data:
            no_data_text = "No scores recorded yet. Be the first to play!"
            no_data_surface = self.font.render(no_data_text, True, self.text_color)
            no_data_rect = no_data_surface.get_rect(center=(self.width // 2, self.height // 2))
            screen.blit(no_data_surface, no_data_rect)

class RankNotification:
    """Small notification showing rank changes after games"""
    
    def __init__(self, x, y, rank_info, duration=3000):
        self.x = x
        self.y = y
        self.rank_info = rank_info
        self.duration = duration
        self.start_time = pygame.time.get_ticks()
        self.font = pygame.font.Font(None, 24)
        self.active = True
    
    def update(self):
        """Update notification state"""
        current_time = pygame.time.get_ticks()
        if current_time - self.start_time > self.duration:
            self.active = False
    
    def draw(self, screen):
        """Draw the rank notification"""
        if not self.active:
            return
        
        # Calculate fade effect
        elapsed = pygame.time.get_ticks() - self.start_time
        fade_start = self.duration - 1000  # Start fading 1 second before end
        
        if elapsed > fade_start:
            alpha = int(255 * (1 - (elapsed - fade_start) / 1000))
        else:
            alpha = 255
        
        # Create notification surface
        notification_text = f"Global Rank: #{self.rank_info['rank']}/{self.rank_info['total_players']}"
        text_surface = self.font.render(notification_text, True, (100, 255, 100))
        
        # Add background
        padding = 10
        bg_rect = pygame.Rect(self.x - padding, self.y - padding, 
                             text_surface.get_width() + 2 * padding, 
                             text_surface.get_height() + 2 * padding)
        
        # Apply fade effect
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
        bg_surface.set_alpha(min(200, alpha))
        bg_surface.fill((40, 40, 40))
        
        text_surface.set_alpha(alpha)
        
        screen.blit(bg_surface, bg_rect)
        screen.blit(text_surface, (self.x, self.y))