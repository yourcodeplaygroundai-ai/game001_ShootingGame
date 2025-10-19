import pygame
import sys
import time
import random
import math

# Initialize pygame
pygame.init()

# Create window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shooting Game with Enemies")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)

# Player object properties
player_x, player_y = 200, 450
player_speed = 5

# Player object dimensions
player_width = 100
player_height = 150

# Larger square coordinates (relative to player position)
larger_square = [
    (0, 150), 
    (100, 150), 
    (100, 50), 
    (0, 50)
]

# Smaller square coordinates (relative to player position)
smaller_square = [
    (25, 50), 
    (75, 50), 
    (75, 0), 
    (25, 0)
]

# Calculate center of player object
player_center_x = player_x + player_width // 2
player_center_y = player_y + player_height // 2

# Additional spot position
spot_x, spot_y = 400, 550

# Bullet properties
bullets = []
bullet_speed = 7
bullet_radius = 5

# Enemy properties
circle_enemies = []
rect_enemies = []
enemy_speed = 3
circle_radius = 20  # Updated to 20 pixels
rect_width, rect_height = 40, 20  # Updated to 40x20 pixels

# Game state
score = 0
game_over = False
start_time = time.time()
font = pygame.font.SysFont(None, 36)

# Convert relative coordinates to absolute screen coordinates
def get_absolute_coords(relative_coords, base_x, base_y):
    return [(base_x + x, base_y + y) for x, y in relative_coords]

# Check collision between circle and rectangle
def circle_rect_collision(circle_x, circle_y, circle_radius, rect_x, rect_y, rect_width, rect_height):
    # Find the closest point on the rectangle to the circle
    closest_x = max(rect_x, min(circle_x, rect_x + rect_width))
    closest_y = max(rect_y, min(circle_y, rect_y + rect_height))
    
    # Calculate distance between circle center and closest point
    distance_x = circle_x - closest_x
    distance_y = circle_y - closest_y
    
    # Check if distance is less than circle radius
    return (distance_x * distance_x + distance_y * distance_y) <= (circle_radius * circle_radius)

# Check collision between two circles
def circle_circle_collision(circle1_x, circle1_y, circle1_radius, circle2_x, circle2_y, circle2_radius):
    distance_x = circle1_x - circle2_x
    distance_y = circle1_y - circle2_y
    distance = (distance_x * distance_x + distance_y * distance_y) ** 0.5
    return distance <= (circle1_radius + circle2_radius)

# Check collision between circle and rotated rectangle
def circle_rotated_rect_collision(circle_x, circle_y, circle_radius, rect_x, rect_y, rect_width, rect_height, angle):
    # Translate circle to rectangle's local coordinates
    dx = circle_x - rect_x
    dy = circle_y - rect_y
    
    # Rotate circle position by negative angle to align with rectangle's rotation
    cos_angle = math.cos(-angle)
    sin_angle = math.sin(-angle)
    local_x = dx * cos_angle - dy * sin_angle
    local_y = dx * sin_angle + dy * cos_angle
    
    # Find the closest point on the rectangle to the circle in local coordinates
    closest_x = max(-rect_width/2, min(local_x, rect_width/2))
    closest_y = max(-rect_height/2, min(local_y, rect_height/2))
    
    # Calculate distance in local coordinates
    distance_x = local_x - closest_x
    distance_y = local_y - closest_y
    
    # Check if distance is less than circle radius
    return (distance_x * distance_x + distance_y * distance_y) <= (circle_radius * circle_radius)

# Create a new circle enemy
def create_circle_enemy():
    return {
        'x': random.randint(circle_radius, WIDTH - circle_radius),
        'y': -circle_radius,
        'angle': 0
    }

# Create a new rectangle enemy
def create_rect_enemy():
    return {
        'x': random.randint(rect_width, WIDTH - rect_width),
        'y': -rect_height,
        'angle': 0,
        'rotation_speed': random.uniform(0.02, 0.05)
    }

# Reset enemy position
def reset_enemy(enemy, is_circle=True):
    if is_circle:
        enemy['x'] = random.randint(circle_radius, WIDTH - circle_radius)
        enemy['y'] = -circle_radius
    else:
        enemy['x'] = random.randint(rect_width, WIDTH - rect_width)
        enemy['y'] = -rect_height
        enemy['angle'] = 0

# Initialize enemies
for _ in range(2):
    circle_enemies.append(create_circle_enemy())
    rect_enemies.append(create_rect_enemy())

# Main game loop 
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s and not game_over:
                # Create a new bullet at player center
                bullets.append([player_center_x, player_center_y])
            elif event.key == pygame.K_r and game_over:
                # Reset game
                game_over = False
                score = 0
                start_time = time.time()
                player_x, player_y = 200, 450
                bullets = []
                circle_enemies = []
                rect_enemies = []
                for _ in range(2):
                    circle_enemies.append(create_circle_enemy())
                    rect_enemies.append(create_rect_enemy())
    
    if not game_over:
        # Handle keyboard input for horizontal movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player_x -= player_speed
        if keys[pygame.K_RIGHT]:
            player_x += player_speed
        
        # Keep player within screen bounds
        player_x = max(0, min(WIDTH - player_width, player_x))
        
        # Update player center position
        player_center_x = player_x + player_width // 2
        player_center_y = player_y + player_height // 2
        
        # Update bullets (move upward)
        for bullet in bullets[:]:
            bullet[1] -= bullet_speed
            # Remove bullets that go off screen
            if bullet[1] < 0:
                bullets.remove(bullet)
        
        # Update circle enemies (move downward)
        for enemy in circle_enemies:
            enemy['y'] += enemy_speed
            
            # Reset enemy if it goes beyond y=550
            if enemy['y'] > 550 + circle_radius:
                reset_enemy(enemy, True)
            
            # Check collision between enemy and player
            if circle_rect_collision(enemy['x'], enemy['y'], circle_radius, 
                                    player_x, player_y, player_width, player_height):
                game_over = True
        
        # Update rectangle enemies (move downward and rotate)
        for enemy in rect_enemies:
            enemy['y'] += enemy_speed
            enemy['angle'] += enemy['rotation_speed']
            
            # Reset enemy if it goes beyond y=550
            if enemy['y'] > 550 + rect_height:
                reset_enemy(enemy, False)
            
            # Check collision between enemy and player
            if circle_rotated_rect_collision(player_center_x, player_center_y, 
                                           max(player_width, player_height) / 2,
                                           enemy['x'], enemy['y'], 
                                           rect_width, rect_height, enemy['angle']):
                game_over = True
        
        # Check collision between bullets and circle enemies
        for bullet in bullets[:]:
            for enemy in circle_enemies[:]:
                if circle_circle_collision(bullet[0], bullet[1], bullet_radius, 
                                         enemy['x'], enemy['y'], circle_radius):
                    bullets.remove(bullet)
                    score += 1
                    reset_enemy(enemy, True)
                    break
        
        # Check collision between bullets and rectangle enemies
        for bullet in bullets[:]:
            for enemy in rect_enemies[:]:
                if circle_rotated_rect_collision(bullet[0], bullet[1], bullet_radius,
                                               enemy['x'], enemy['y'], 
                                               rect_width, rect_height, enemy['angle']):
                    bullets.remove(bullet)
                    score += 1
                    reset_enemy(enemy, False)
                    break
    
    # Clear screen
    screen.fill(WHITE)
    
    # Draw player object
    # Draw larger square (blue)
    pygame.draw.polygon(screen, BLUE, get_absolute_coords(larger_square, player_x, player_y))
    
    # Draw smaller square (red)
    pygame.draw.polygon(screen, RED, get_absolute_coords(smaller_square, player_x, player_y))
    
    # Draw center spot of player object (yellow)
    pygame.draw.circle(screen, YELLOW, (player_center_x, player_center_y), 8)
    
    # Draw additional spot (green)
    pygame.draw.circle(screen, GREEN, (spot_x, spot_y), 10)
    
    # Draw circle enemies (purple)
    for enemy in circle_enemies:
        pygame.draw.circle(screen, PURPLE, (int(enemy['x']), int(enemy['y'])), circle_radius)
    
    # Draw rectangle enemies (orange)
    for enemy in rect_enemies:
        # Create a surface for the rectangle
        rect_surface = pygame.Surface((rect_width, rect_height), pygame.SRCALPHA)
        pygame.draw.rect(rect_surface, ORANGE, (0, 0, rect_width, rect_height))
        
        # Rotate the rectangle
        rotated_rect = pygame.transform.rotate(rect_surface, math.degrees(enemy['angle']))
        rotated_rect_rect = rotated_rect.get_rect(center=(enemy['x'], enemy['y']))
        
        # Draw the rotated rectangle
        screen.blit(rotated_rect, rotated_rect_rect)
    
    # Draw bullets
    for bullet in bullets:
        pygame.draw.circle(screen, BLACK, (int(bullet[0]), int(bullet[1])), bullet_radius)
    
    # Calculate elapsed time
    elapsed_time = time.time() - start_time
    
    # Draw timer (top left)
    timer_text = font.render(f"Time: {int(elapsed_time)}s", True, BLACK)
    screen.blit(timer_text, (10, 10))
    
    # Draw score (top right)
    score_text = font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (WIDTH - score_text.get_width() - 10, 10))
    
    # Draw game over message
    if game_over:
        game_over_text = font.render("GAME OVER! Press R to restart", True, RED)
        screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2))
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
