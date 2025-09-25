import pygame
import sys
from settings import *
from simulation import Simulation

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Evolution Simulator")
    clock = pygame.time.Clock()
    
    simulation = Simulation()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Update simulation state
        simulation.update()

        # Draw everything
        simulation.draw(screen)
        
        pygame.display.flip()
        
        # Cap the frame rate
        clock.tick(FPS)

        # FPS Safeguard
        if simulation.frame_count > 100 and clock.get_fps() < 10:
            print(f"CRITICAL: FPS dropped to {clock.get_fps():.2f}. Shutting down.")
            running = False

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
