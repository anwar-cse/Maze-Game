# auth_ui.py
# Authentication UI Components for Maze Game

import pygame
import sys
from database_manager import db_manager

class InputBox:
    """Enhanced text input box for username/password with better visual design"""
    def __init__(self, x, y, w, h, font, placeholder=""):
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = (60, 60, 80)
        self.color_active = (245, 245, 250)  # Off-white color when active
        self.color_border = (100, 100, 120)
        self.color_active_border = (200, 200, 220)  # Light gray border when active
        self.color = self.color_inactive
        self.border_color = self.color_border
        self.text = ''
        self.font = font
        self.txt_surface = self.font.render(self.text, True, (255, 255, 255))
        self.active = False
        self.is_password = False
        self.placeholder = placeholder
        self.show_password = False
        self.cursor_visible = True
        self.cursor_timer = 0
        
        # Eye button for password visibility toggle
        self.eye_button = None
        if self.is_password:
            self.setup_eye_button()
    
    def setup_eye_button(self):
        """Setup the eye button for password visibility toggle"""
        eye_size = 20
        self.eye_button = pygame.Rect(
            self.rect.right - eye_size - 10, 
            self.rect.y + (self.rect.height - eye_size) // 2,
            eye_size, eye_size
        )
    
    def set_as_password(self, is_password=True):
        """Set this input box as a password field"""
        self.is_password = is_password
        if is_password:
            self.setup_eye_button()
        else:
            self.eye_button = None
    
    def handle_event(self, event):
        """Handle input events with improved interaction"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Check if clicking on eye button (password visibility toggle)
            if self.eye_button and self.eye_button.collidepoint(event.pos):
                self.show_password = not self.show_password
                self.update_display()
                return False
            
            # Check if clicking on input box
            clicked_on_box = self.rect.collidepoint(event.pos)
            self.active = clicked_on_box
            self.color = self.color_active if self.active else self.color_inactive
            self.border_color = self.color_active_border if self.active else self.color_border
            
            # Update text color when field state changes
            self.update_display()
        
        if event.type == pygame.KEYDOWN:
            if self.active:
                if event.key == pygame.K_RETURN:
                    return True  # Enter pressed
                elif event.key == pygame.K_BACKSPACE:
                    self.text = self.text[:-1]
                elif event.key == pygame.K_TAB:
                    return "tab"  # Tab to next field
                else:
                    # Add character if it's printable
                    if event.unicode.isprintable():
                        self.text += event.unicode
                
                self.update_display()
        
        return False
    
    def update_display(self):
        """Update the display text based on password visibility"""
        if self.is_password and not self.show_password:
            display_text = '•' * len(self.text)  # Use bullet points instead of asterisks
        else:
            display_text = self.text
        
        # Use black text when active (off-white background), white text when inactive
        text_color = (0, 0, 0) if self.active else (255, 255, 255)
        self.txt_surface = self.font.render(display_text, True, text_color)
    
    def update(self, dt):
        """Update input box state (for cursor blinking)"""
        self.cursor_timer += dt
        if self.cursor_timer >= 500:  # Blink every 500ms
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
        
        # Update width based on text, but maintain minimum width
        min_width = 300
        text_width = self.txt_surface.get_width() + 40  # Add padding
        self.rect.w = max(min_width, text_width)
        
        # Update eye button position if it exists
        if self.eye_button:
            eye_size = 20
            self.eye_button.x = self.rect.right - eye_size - 10
    
    def draw(self, screen):
        """Draw the enhanced input box with modern styling"""
        # Draw main input box with rounded corners effect
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, self.border_color, self.rect, 2)
        
        # Draw inner shadow effect
        inner_rect = pygame.Rect(self.rect.x + 2, self.rect.y + 2, 
                                self.rect.width - 4, self.rect.height - 4)
        pygame.draw.rect(screen, (40, 40, 60), inner_rect, 1)
        
        # Draw text
        text_x = self.rect.x + 10
        text_y = self.rect.y + (self.rect.height - self.txt_surface.get_height()) // 2
        screen.blit(self.txt_surface, (text_x, text_y))
        
        # Draw placeholder text if empty
        if not self.text and self.placeholder:
            # Use gray placeholder text that contrasts with both backgrounds
            placeholder_color = (120, 120, 140) if not self.active else (100, 100, 120)
            placeholder_surface = self.font.render(self.placeholder, True, placeholder_color)
            screen.blit(placeholder_surface, (text_x, text_y))
        
        # Draw cursor if active and visible
        if self.active and self.cursor_visible:
            cursor_x = text_x + self.txt_surface.get_width() + 2
            cursor_y = self.rect.y + 8
            # Use black cursor on off-white background
            cursor_color = (0, 0, 0) if self.active else (255, 255, 255)
            pygame.draw.line(screen, cursor_color, 
                           (cursor_x, cursor_y), (cursor_x, cursor_y + self.rect.height - 16), 2)
        
        # Draw eye button for password fields
        if self.eye_button:
            # Eye button background - adapt to field state
            if self.active:
                eye_bg_color = (220, 220, 230)  # Slightly darker than off-white background
                eye_border_color = (180, 180, 200)
            else:
                eye_bg_color = (80, 80, 100)
                eye_border_color = (120, 120, 140)
            
            pygame.draw.rect(screen, eye_bg_color, self.eye_button)
            pygame.draw.rect(screen, eye_border_color, self.eye_button, 1)
            
            # Eye icon (simple representation)
            center_x = self.eye_button.centerx
            center_y = self.eye_button.centery
            
            # Icon color - adapt to background
            icon_color = (60, 60, 80) if self.active else (200, 200, 220)
            
            if self.show_password:
                # Open eye
                pygame.draw.ellipse(screen, icon_color, 
                                  (center_x - 6, center_y - 3, 12, 6))
                pygame.draw.circle(screen, (0, 0, 0) if self.active else (255, 255, 255), 
                                 (center_x, center_y), 2)
            else:
                # Closed eye (line)
                pygame.draw.line(screen, icon_color, 
                               (center_x - 6, center_y), (center_x + 6, center_y), 2)

class AuthScreen:
    """Enhanced authentication screen with modern UI design"""
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 56)
        self.small_font = pygame.font.Font(None, 24)
        self.label_font = pygame.font.Font(None, 28)
        
        # Colors
        self.bg_color = (25, 25, 45)
        self.card_color = (40, 40, 70)
        self.accent_color = (100, 150, 255)
        self.text_color = (255, 255, 255)
        self.label_color = (200, 200, 220)
        
        # Card dimensions and positioning
        self.card_width = 420
        self.card_height = 550
        self.card_x = (self.width - self.card_width) // 2
        self.card_y = (self.height - self.card_height) // 2
        
        # Input boxes with improved positioning
        input_x = self.card_x + 40
        input_width = self.card_width - 80
        input_height = 45
        
        self.username_box = InputBox(
            input_x, self.card_y + 180, input_width, input_height, 
            self.font, "Enter your username"
        )
        self.password_box = InputBox(
            input_x, self.card_y + 280, input_width, input_height, 
            self.font, "Enter your password"
        )
        self.password_box.set_as_password(True)
        
        # Buttons with improved styling
        button_width = 160
        button_height = 45
        button_y = self.card_y + 360
        button_spacing = 20
        
        total_button_width = 2 * button_width + button_spacing
        start_x = self.card_x + (self.card_width - total_button_width) // 2
        
        self.login_button = pygame.Rect(start_x, button_y, button_width, button_height)
        self.register_button = pygame.Rect(start_x + button_width + button_spacing, button_y, button_width, button_height)
        self.guest_button = pygame.Rect(self.card_x + 40, button_y + 70, self.card_width - 80, button_height)
        
        # Toggle between login and register
        self.toggle_button = pygame.Rect(self.card_x + 40, self.card_y + 480, self.card_width - 80, 30)
        
        # State
        self.is_register_mode = False
        self.message = ""
        self.message_color = (255, 100, 100)  # Red for errors
        self.message_timer = 0  # Timer for auto-hiding messages
        self.message_duration = 2000  # 2 seconds in milliseconds
        self.current_user_id = None
        self.current_username = ""
        
        # Animation
        self.card_scale = 0.8
        self.target_scale = 1.0
        self.animation_speed = 0.05
    
    def handle_event(self, event):
        """Handle authentication screen events with improved interaction"""
        # Handle input boxes with tab navigation
        username_result = self.username_box.handle_event(event)
        password_result = self.password_box.handle_event(event)
        
        # Tab navigation
        if username_result == "tab":
            self.username_box.active = False
            self.password_box.active = True
            self.username_box.color = self.username_box.color_inactive
            self.username_box.border_color = self.username_box.color_border
            self.password_box.color = self.password_box.color_active
            self.password_box.border_color = self.password_box.color_active_border
            # Update text colors for both fields
            self.username_box.update_display()
            self.password_box.update_display()
            return None
        elif password_result == "tab":
            self.password_box.active = False
            self.username_box.active = True
            self.password_box.color = self.password_box.color_inactive
            self.password_box.border_color = self.password_box.color_border
            self.username_box.color = self.username_box.color_active
            self.username_box.border_color = self.username_box.color_active_border
            # Update text colors for both fields
            self.username_box.update_display()
            self.password_box.update_display()
            return None
        
        # Enter key handling
        if username_result or password_result:
            return self.attempt_auth()
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            
            # Login button
            if self.login_button.collidepoint(mouse_x, mouse_y):
                self.is_register_mode = False
                return self.attempt_auth()
            
            # Register button
            elif self.register_button.collidepoint(mouse_x, mouse_y):
                self.is_register_mode = True
                return self.attempt_auth()
            
            # Guest mode button
            elif self.guest_button.collidepoint(mouse_x, mouse_y):
                self.current_user_id = None
                self.current_username = "Guest"
                return "guest_mode"
            
            # Toggle button
            elif self.toggle_button.collidepoint(mouse_x, mouse_y):
                self.is_register_mode = not self.is_register_mode
                self.message = ""  # Clear any existing messages
        
        return None
    
    def get_password_strength(self, password):
        """Calculate password strength (0-3)"""
        score = 0
        
        # Length check
        if len(password) >= 6:
            score += 1
        
        # Character variety checks
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(not c.isalnum() for c in password)
        
        variety_count = sum([has_upper, has_lower, has_digit, has_special])
        
        if variety_count >= 2:
            score += 1
        if variety_count >= 3:
            score += 1
            
        return min(score, 3)
    
    def attempt_auth(self):
        """Attempt login or registration"""
        username = self.username_box.text.strip()
        password = self.password_box.text.strip()
        
        if not username or not password:
            self.message = "Please enter username and password"
            self.message_color = (255, 0, 0)
            self.message_timer = 0  # Reset timer for new message
            return None
        
        if len(username) < 3:
            self.message = "Username must be at least 3 characters"
            self.message_color = (255, 0, 0)
            self.message_timer = 0  # Reset timer for new message
            return None
        
        if len(password) < 4:
            self.message = "Password must be at least 4 characters"
            self.message_color = (255, 0, 0)
            self.message_timer = 0  # Reset timer for new message
            return None
        
        if self.is_register_mode:
            # Registration
            success, message = db_manager.register_user(username, password)
            self.message = message
            self.message_timer = 0  # Reset timer for new message
            if success:
                self.message_color = (0, 255, 0)  # Green for success
                self.is_register_mode = False  # Switch to login mode
                self.password_box.text = ""  # Clear password
                self.password_box.txt_surface = self.font.render("", True, (0, 0, 0))
            else:
                self.message_color = (255, 0, 0)  # Red for error
        else:
            # Login
            user_id, message = db_manager.login_user(username, password)
            self.message = message
            self.message_timer = 0  # Reset timer for new message
            if user_id:
                self.current_user_id = user_id
                self.current_username = username
                self.message_color = (0, 255, 0)  # Green for success
                return "login_success"
            else:
                self.message_color = (255, 0, 0)  # Red for error
        
        return None
    
    def update(self, dt):
        """Update animation and input boxes"""
        # Smooth card animation
        if abs(self.card_scale - self.target_scale) > 0.01:
            self.card_scale += (self.target_scale - self.card_scale) * self.animation_speed
        
        # Update input boxes
        self.username_box.update(dt)
        self.password_box.update(dt)
        
        # Auto-hide success messages after 2 seconds
        if self.message and self.message_color == (0, 255, 0):  # Success message
            self.message_timer += dt
            if self.message_timer >= self.message_duration:
                self.message = ""
                self.message_timer = 0
    
    def draw(self, screen):
        """Draw the enhanced authentication screen"""
        # Background gradient effect
        screen.fill(self.bg_color)
        
        # Draw subtle background pattern
        for i in range(0, self.width, 50):
            for j in range(0, self.height, 50):
                alpha = 20 + (i + j) % 30
                color = (self.bg_color[0] + alpha//3, self.bg_color[1] + alpha//3, self.bg_color[2] + alpha//3)
                pygame.draw.circle(screen, color, (i, j), 2)
        
        # Calculate scaled card dimensions
        scaled_width = int(self.card_width * self.card_scale)
        scaled_height = int(self.card_height * self.card_scale)
        scaled_x = (self.width - scaled_width) // 2
        scaled_y = (self.height - scaled_height) // 2
        
        # Draw main card with shadow
        shadow_offset = 8
        shadow_rect = pygame.Rect(scaled_x + shadow_offset, scaled_y + shadow_offset, scaled_width, scaled_height)
        pygame.draw.rect(screen, (10, 10, 20), shadow_rect, border_radius=15)
        
        card_rect = pygame.Rect(scaled_x, scaled_y, scaled_width, scaled_height)
        pygame.draw.rect(screen, self.card_color, card_rect, border_radius=15)
        pygame.draw.rect(screen, self.accent_color, card_rect, 3, border_radius=15)
        
        # Title with modern styling
        title_text = "🎮 MAZE GAME"
        title_surface = self.title_font.render(title_text, True, self.accent_color)
        title_rect = title_surface.get_rect(center=(self.width // 2, self.card_y + 60))
        screen.blit(title_surface, title_rect)
        
        # Subtitle
        mode_text = "CREATE ACCOUNT" if self.is_register_mode else "WELCOME BACK"
        subtitle_surface = self.label_font.render(mode_text, True, self.label_color)
        subtitle_rect = subtitle_surface.get_rect(center=(self.width // 2, self.card_y + 100))
        screen.blit(subtitle_surface, subtitle_rect)
        
        # Field labels with modern styling
        username_label = self.label_font.render("Username", True, self.label_color)
        screen.blit(username_label, (self.username_box.rect.x, self.username_box.rect.y - 30))
        
        password_label = self.label_font.render("Password", True, self.label_color)
        screen.blit(password_label, (self.password_box.rect.x, self.password_box.rect.y - 30))
        
        # Input boxes
        self.username_box.draw(screen)
        self.password_box.draw(screen)
        
        # Action buttons with modern styling
        self.draw_modern_button(screen, self.login_button, "LOGIN", 
                               (100, 180, 255) if not self.is_register_mode else (80, 80, 100))
        self.draw_modern_button(screen, self.register_button, "REGISTER", 
                               (255, 140, 0) if self.is_register_mode else (80, 80, 100))
        
        # Guest button
        self.draw_modern_button(screen, self.guest_button, "🎭 CONTINUE AS GUEST", (150, 150, 170), True)
        
        # Toggle link
        toggle_text = "Already have an account? Login" if self.is_register_mode else "Need an account? Register"
        toggle_surface = self.small_font.render(toggle_text, True, self.accent_color)
        toggle_rect = toggle_surface.get_rect(center=self.toggle_button.center)
        screen.blit(toggle_surface, toggle_rect)
        
        # Draw underline for toggle
        underline_start = (toggle_rect.left, toggle_rect.bottom + 2)
        underline_end = (toggle_rect.right, toggle_rect.bottom + 2)
        pygame.draw.line(screen, self.accent_color, underline_start, underline_end, 1)
        
        # Draw password strength indicator (only in register mode)
        if self.is_register_mode and self.password_box.text:
            strength = self.get_password_strength(self.password_box.text)
            strength_colors = {
                0: (255, 100, 100),  # Weak - Red
                1: (255, 200, 100),  # Fair - Orange  
                2: (255, 255, 100),  # Good - Yellow
                3: (100, 255, 100)   # Strong - Green
            }
            
            strength_texts = ["Weak", "Fair", "Good", "Strong"]
            strength_color = strength_colors.get(strength, (255, 100, 100))
            
            # Strength bar
            bar_width = self.password_box.rect.width
            bar_height = 4
            bar_x = self.password_box.rect.x
            bar_y = self.password_box.rect.bottom + 8
            
            # Background bar
            pygame.draw.rect(screen, (60, 60, 80), (bar_x, bar_y, bar_width, bar_height))
            
            # Strength bar fill
            fill_width = int(bar_width * (strength + 1) / 4)
            pygame.draw.rect(screen, strength_color, (bar_x, bar_y, fill_width, bar_height))
            
            # Strength text
            strength_text = f"Password Strength: {strength_texts[strength]}"
            strength_surface = self.small_font.render(strength_text, True, strength_color)
            screen.blit(strength_surface, (bar_x, bar_y + 12))
        
        # Message display with better styling
        if self.message:
            # Message background
            message_surface = self.small_font.render(self.message, True, self.message_color)
            message_rect = message_surface.get_rect(center=(self.width // 2, self.card_y + 430))
            
            # Message background box
            padding = 10
            bg_rect = pygame.Rect(message_rect.x - padding, message_rect.y - padding//2,
                                 message_rect.width + 2*padding, message_rect.height + padding)
            
            if self.message_color == (100, 255, 100):  # Success message
                pygame.draw.rect(screen, (20, 60, 20), bg_rect, border_radius=5)
                pygame.draw.rect(screen, (100, 255, 100), bg_rect, 2, border_radius=5)
            else:  # Error message
                pygame.draw.rect(screen, (60, 20, 20), bg_rect, border_radius=5)
                pygame.draw.rect(screen, (255, 100, 100), bg_rect, 2, border_radius=5)
            
            screen.blit(message_surface, message_rect)
    
    def draw_modern_button(self, screen, rect, text, color, is_wide=False):
        """Draw a modern styled button"""
        # Button shadow
        shadow_rect = pygame.Rect(rect.x + 2, rect.y + 2, rect.width, rect.height)
        pygame.draw.rect(screen, (20, 20, 30), shadow_rect, border_radius=8)
        
        # Button background
        pygame.draw.rect(screen, color, rect, border_radius=8)
        
        # Button border
        border_color = tuple(min(255, c + 40) for c in color)
        pygame.draw.rect(screen, border_color, rect, 2, border_radius=8)
        
        # Button text
        font_to_use = self.small_font if is_wide else self.font
        text_surface = font_to_use.render(text, True, self.text_color)
        text_rect = text_surface.get_rect(center=rect.center)
        screen.blit(text_surface, text_rect)

class UserProfileScreen:
    """User profile and scores screen"""
    def __init__(self, screen_width, screen_height, user_id, username):
        self.width = screen_width
        self.height = screen_height
        self.user_id = user_id
        self.username = username
        self.font = pygame.font.Font(None, 32)
        self.title_font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 24)
        
        # Buttons
        self.back_button = pygame.Rect(50, 50, 100, 40)
        self.logout_button = pygame.Rect(self.width - 150, 50, 100, 40)
        self.leaderboard_button = pygame.Rect(self.width // 2 - 100, 50, 200, 40)
        
        # Load user data
        self.user_scores = db_manager.get_user_top_scores(user_id, 10)
        self.global_scores = db_manager.get_global_leaderboard(10)
        
        self.showing_global = False
        self.toggle_button = pygame.Rect(self.width // 2 - 100, 120, 200, 40)
    
    def handle_event(self, event):
        """Handle profile screen events"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            
            if self.back_button.collidepoint(mouse_x, mouse_y):
                return "back_to_menu"
            elif self.logout_button.collidepoint(mouse_x, mouse_y):
                return "logout"
            elif self.leaderboard_button.collidepoint(mouse_x, mouse_y):
                return "view_leaderboard"
            elif self.toggle_button.collidepoint(mouse_x, mouse_y):
                self.showing_global = not self.showing_global
        
        return None
    
    def draw(self, screen):
        """Draw the profile screen"""
        screen.fill((30, 30, 50))
        
        # Back button
        pygame.draw.rect(screen, (100, 100, 255), self.back_button)
        back_text = self.font.render("Back", True, (255, 255, 255))
        back_rect = back_text.get_rect(center=self.back_button.center)
        screen.blit(back_text, back_rect)
        
        # Logout button
        pygame.draw.rect(screen, (255, 100, 100), self.logout_button)
        logout_text = self.font.render("Logout", True, (255, 255, 255))
        logout_rect = logout_text.get_rect(center=self.logout_button.center)
        screen.blit(logout_text, logout_rect)
        
        # Leaderboard button
        pygame.draw.rect(screen, (255, 150, 0), self.leaderboard_button)
        leaderboard_text = self.font.render("View Leaderboard", True, (255, 255, 255))
        leaderboard_rect = leaderboard_text.get_rect(center=self.leaderboard_button.center)
        screen.blit(leaderboard_text, leaderboard_rect)
        
        # Title (positioned below buttons to avoid overlap)
        title_text = f"Profile: {self.username}"
        title_surface = self.title_font.render(title_text, True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(self.width // 2, 20))
        screen.blit(title_surface, title_rect)
        
        # Toggle button
        button_color = (100, 255, 100) if self.showing_global else (100, 100, 255)
        pygame.draw.rect(screen, button_color, self.toggle_button)
        toggle_text = self.font.render(
            "Global Scores" if not self.showing_global else "My Scores", 
            True, (255, 255, 255)
        )
        toggle_rect = toggle_text.get_rect(center=self.toggle_button.center)
        screen.blit(toggle_text, toggle_rect)
        
        # Scores display
        y_start = 180
        scores_to_show = self.global_scores if self.showing_global else self.user_scores
        
        if self.showing_global:
            # Global leaderboard header
            header_text = "Global Leaderboard (Top 10)"
            header_surface = self.font.render(header_text, True, (255, 255, 100))
            header_rect = header_surface.get_rect(center=(self.width // 2, y_start))
            screen.blit(header_surface, header_rect)
            y_start += 40
            
            # Column headers for global
            headers = ["#", "Player", "Level", "Mode", "Score", "Date"]
            x_positions = [50, 150, 300, 400, 500, 600]
            for i, header in enumerate(headers):
                if i < len(x_positions):
                    header_surface = self.small_font.render(header, True, (200, 200, 200))
                    screen.blit(header_surface, (x_positions[i], y_start))
            y_start += 30
            
            # Display global scores
            for i, score in enumerate(scores_to_show[:8]):  # Show top 8 to fit screen
                username, level, mode, time_taken, steps, total_score, date_time = score
                
                # Rank
                rank_text = self.small_font.render(f"{i+1}", True, (255, 255, 255))
                screen.blit(rank_text, (x_positions[0], y_start + i * 25))
                
                # Username
                user_text = self.small_font.render(username[:12], True, (255, 255, 255))
                screen.blit(user_text, (x_positions[1], y_start + i * 25))
                
                # Level
                level_text = self.small_font.render(level, True, (255, 255, 255))
                screen.blit(level_text, (x_positions[2], y_start + i * 25))
                
                # Mode
                mode_text = self.small_font.render(mode, True, (255, 255, 255))
                screen.blit(mode_text, (x_positions[3], y_start + i * 25))
                
                # Score
                score_text = self.small_font.render(f"{total_score:,}", True, (100, 255, 100))
                screen.blit(score_text, (x_positions[4], y_start + i * 25))
                
                # Date
                date_str = date_time.strftime("%m/%d")
                date_text = self.small_font.render(date_str, True, (200, 200, 200))
                screen.blit(date_text, (x_positions[5], y_start + i * 25))
        
        else:
            # Personal scores header
            header_text = f"{self.username}'s Top Scores"
            header_surface = self.font.render(header_text, True, (255, 255, 100))
            header_rect = header_surface.get_rect(center=(self.width // 2, y_start))
            screen.blit(header_surface, header_rect)
            y_start += 40
            
            if not scores_to_show:
                no_scores_text = "No scores yet - play some games!"
                no_scores_surface = self.font.render(no_scores_text, True, (200, 200, 200))
                no_scores_rect = no_scores_surface.get_rect(center=(self.width // 2, y_start + 50))
                screen.blit(no_scores_surface, no_scores_rect)
            else:
                # Column headers for personal
                headers = ["#", "Level", "Mode", "Time", "Steps", "Score", "Date"]
                x_positions = [50, 120, 220, 320, 420, 520, 620]
                for i, header in enumerate(headers):
                    if i < len(x_positions):
                        header_surface = self.small_font.render(header, True, (200, 200, 200))
                        screen.blit(header_surface, (x_positions[i], y_start))
                y_start += 30
                
                # Display personal scores
                for i, score in enumerate(scores_to_show[:8]):  # Show top 8 to fit screen
                    level, mode, time_taken, steps, bonus, total_score, date_time = score
                    
                    # Rank
                    rank_text = self.small_font.render(f"{i+1}", True, (255, 255, 255))
                    screen.blit(rank_text, (x_positions[0], y_start + i * 25))
                    
                    # Level
                    level_text = self.small_font.render(level, True, (255, 255, 255))
                    screen.blit(level_text, (x_positions[1], y_start + i * 25))
                    
                    # Mode
                    mode_text = self.small_font.render(mode, True, (255, 255, 255))
                    screen.blit(mode_text, (x_positions[2], y_start + i * 25))
                    
                    # Time
                    time_text = self.small_font.render(f"{time_taken:.1f}s", True, (255, 255, 255))
                    screen.blit(time_text, (x_positions[3], y_start + i * 25))
                    
                    # Steps
                    steps_text = self.small_font.render(str(steps), True, (255, 255, 255))
                    screen.blit(steps_text, (x_positions[4], y_start + i * 25))
                    
                    # Score
                    score_text = self.small_font.render(f"{total_score:,}", True, (100, 255, 100))
                    screen.blit(score_text, (x_positions[5], y_start + i * 25))
                    
                    # Date
                    date_str = date_time.strftime("%m/%d")
                    date_text = self.small_font.render(date_str, True, (200, 200, 200))
                    screen.blit(date_text, (x_positions[6], y_start + i * 25))