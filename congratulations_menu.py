#  filename: congratulations_menu.py
#  author: Enhanced by Assistant  
#  date: 2024
#  Congratulations screen for level completion

import pygame

def run_congratulations(screen, level_completed=1, coins_collected=0, total_coins=0, new_avatar_unlocked=None):
    """
    Display congratulations screen when level is completed
    
    Args:
        screen: pygame screen object
        level_completed: which level was just completed
        coins_collected: coins collected in this level
        total_coins: total coins collected across all levels
    
    Returns:
        dict with action: 'next_level', 'retry', or 'home'
    """
    pygame.font.init()
    
    # Colors
    GOLD = (255, 215, 0)
    YELLOW = (255, 255, 0)
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (100, 150, 255)
    DARK_BLUE = (50, 100, 200)
    LIGHT_GRAY = (200, 200, 200)
    
    # Fonts
    title_font = pygame.font.Font(None, 64)
    subtitle_font = pygame.font.Font(None, 42)
    text_font = pygame.font.Font(None, 32)
    button_font = pygame.font.Font(None, 36)
    
    # Animation variables
    celebration_timer = 0
    star_particles = []
    
    # Generate celebration particles
    import random
    for _ in range(30):
        star_particles.append({
            'x': random.randint(100, 700),
            'y': random.randint(100, 500),
            'dx': random.uniform(-2, 2),
            'dy': random.uniform(-2, 2),
            'life': random.randint(60, 120),
            'max_life': random.randint(60, 120)
        })
    
    clock = pygame.time.Clock()
    
    while True:
        dt = clock.tick(60)
        celebration_timer += dt
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return {'action': 'quit'}
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return {'action': 'home'}
                elif event.key == pygame.K_SPACE:
                    return {'action': 'next_level'}
                elif event.key == pygame.K_r:
                    return {'action': 'retry'}
                elif event.key == pygame.K_h:
                    return {'action': 'home'}
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # Next level button
                if 250 <= mouse_x <= 550 and 380 <= mouse_y <= 430:
                    return {'action': 'next_level'}
                # Retry button  
                elif 250 <= mouse_x <= 550 and 440 <= mouse_y <= 490:
                    return {'action': 'retry'}
                # Home button
                elif 250 <= mouse_x <= 550 and 500 <= mouse_y <= 550:
                    return {'action': 'home'}
        
        # Clear screen with gradient effect
        screen.fill(DARK_BLUE)
        for i in range(600):
            color_value = max(0, DARK_BLUE[0] - i // 10)
            pygame.draw.line(screen, (color_value, color_value // 2, min(255, DARK_BLUE[2] + i // 5)), 
                           (0, i), (800, i))
        
        # Update and draw particles
        for particle in star_particles[:]:
            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                star_particles.remove(particle)
                # Respawn particle
                star_particles.append({
                    'x': random.randint(100, 700),
                    'y': random.randint(100, 500),
                    'dx': random.uniform(-2, 2),
                    'dy': random.uniform(-2, 2),
                    'life': random.randint(60, 120),
                    'max_life': random.randint(60, 120)
                })
            else:
                # Draw particle with fade effect
                alpha = particle['life'] / particle['max_life']
                size = max(1, int(4 * alpha))
                # Ensure color values are within valid range [0, 255]
                r = max(0, min(255, int(255 * alpha)))
                g = max(0, min(255, int(255 * alpha)))
                b = max(0, min(255, int(100 + 155 * alpha)))
                color = (r, g, b)
                pygame.draw.circle(screen, color, 
                                 (int(particle['x']), int(particle['y'])), size)
        
        # Main congratulations text with bounce effect
        bounce = int(10 * abs(pygame.math.Vector2(0, 1).rotate(celebration_timer * 0.1).y))
        title_surface = title_font.render("🎉 LEVEL COMPLETE! 🎉", True, GOLD)
        title_rect = title_surface.get_rect(center=(400, 120 + bounce))
        screen.blit(title_surface, title_rect)
        
        # Level info
        level_text = subtitle_font.render(f"Level {level_completed} Conquered!", True, WHITE)
        level_rect = level_text.get_rect(center=(400, 180))
        screen.blit(level_text, level_rect)
        
        # Coin statistics with icons
        coin_y = 240
        if coins_collected > 0:
            coin_text = text_font.render(f"💰 Coins This Level: {coins_collected}", True, YELLOW)
            coin_rect = coin_text.get_rect(center=(400, coin_y))
            screen.blit(coin_text, coin_rect)
            coin_y += 40
        
        total_coin_text = text_font.render(f"🏆 Total Coins: {total_coins}", True, GOLD)
        total_coin_rect = total_coin_text.get_rect(center=(400, coin_y))
        screen.blit(total_coin_text, total_coin_rect)
        
        # Progress towards avatar unlock or new avatar notification
        if new_avatar_unlocked:
            unlock_text = text_font.render(f"🎁 NEW AVATAR UNLOCKED: {new_avatar_unlocked}! 🎁", True, GOLD)
            unlock_rect = unlock_text.get_rect(center=(400, coin_y + 40))
            screen.blit(unlock_text, unlock_rect)
        else:
            coins_needed = 15 - total_coins
            if coins_needed > 0:
                progress_text = text_font.render(f"🔓 {coins_needed} more coins for avatar unlock!", True, LIGHT_GRAY)
            else:
                progress_text = text_font.render("✨ Avatar unlock available! ✨", True, GREEN)
            progress_rect = progress_text.get_rect(center=(400, coin_y + 40))
            screen.blit(progress_text, progress_rect)
        
        # Buttons with hover effects
        mouse_pos = pygame.mouse.get_pos()
        
        # Next Level button
        next_hover = 250 <= mouse_pos[0] <= 550 and 380 <= mouse_pos[1] <= 430
        next_color = GREEN if next_hover else BLUE
        pygame.draw.rect(screen, next_color, (250, 380, 300, 50), border_radius=10)
        pygame.draw.rect(screen, WHITE, (250, 380, 300, 50), 3, border_radius=10)
        next_text = button_font.render("SPACE - Next Level", True, WHITE)
        next_rect = next_text.get_rect(center=(400, 405))
        screen.blit(next_text, next_rect)
        
        # Retry button
        retry_hover = 250 <= mouse_pos[0] <= 550 and 440 <= mouse_pos[1] <= 490
        retry_color = YELLOW if retry_hover else BLUE
        pygame.draw.rect(screen, retry_color, (250, 440, 300, 50), border_radius=10)
        pygame.draw.rect(screen, WHITE, (250, 440, 300, 50), 3, border_radius=10)
        retry_text = button_font.render("R - Retry Level", True, BLACK if retry_hover else WHITE)
        retry_rect = retry_text.get_rect(center=(400, 465))
        screen.blit(retry_text, retry_rect)
        
        # Home button
        home_hover = 250 <= mouse_pos[0] <= 550 and 500 <= mouse_pos[1] <= 550
        home_color = LIGHT_GRAY if home_hover else BLUE
        pygame.draw.rect(screen, home_color, (250, 500, 300, 50), border_radius=10)
        pygame.draw.rect(screen, WHITE, (250, 500, 300, 50), 3, border_radius=10)
        home_text = button_font.render("H - Home Menu", True, BLACK if home_hover else WHITE)
        home_rect = home_text.get_rect(center=(400, 525))
        screen.blit(home_text, home_rect)
        
        pygame.display.flip()