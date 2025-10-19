import pygame
import sys

# Initialize pygame
pygame.init()

# Create window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Square Game")

# Colors
WHITE = (255, 255, 255)
RED = (255, 0, 0)

# Square properties
square_size = 50
square_x = 10
square_y = 10

# Main game loop
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Clear screen 
    screen.fill(WHITE)
    
    # Draw the square
    pygame.draw.rect(screen, RED, (square_x, square_y, square_size, square_size))
    
    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
	