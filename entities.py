import pygame
import random
from settings import *
from enums import AIState

class Food:
    """Represents a single piece of food in the simulation."""
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def draw(self, screen):
        """Draws the food on the screen."""
        rect = pygame.Rect(self.x * CELL_SIZE, self.y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, FOOD_COLOR, rect)

class Organism:
    """Represents a complex, shape-based organism with heritable genes."""
    def __init__(self, x, y, initial_cells=None, parent_genes=None):
        self.reproduction_cooldown = 0
        self.move_cooldown = 0
        self.food_eaten = 0
        self.countdown = ORGANISM_LIFECYCLE_LENGTH
        self.ai_state = AIState.HUNTING

        if initial_cells:
            self.cells = initial_cells
        else:
            self.cells = {(x, y)}

        # Initialize genes
        self.genes = {}
        if parent_genes:
            # Inherit and mutate genes from parent
            for gene, value in parent_genes.items():
                if random.random() < MUTATION_CHANCE:
                    # Ensure move_speed doesn't mutate to 0 or negative
                    if gene == 'move_speed':
                        self.genes[gene] = max(1, value * (1 + random.uniform(-MUTATION_FACTOR, MUTATION_FACTOR)))
                    else:
                        self.genes[gene] = value * (1 + random.uniform(-MUTATION_FACTOR, MUTATION_FACTOR))
                else:
                    self.genes[gene] = value
        else:
            # Initialize with default genes for new organisms
            self.genes['randomness'] = DEFAULT_RANDOMNESS
            self.genes['move_speed'] = DEFAULT_MOVE_SPEED
            
    @property
    def size(self):
        return len(self.cells)

    @property
    def is_ready_to_mate(self):
        reproduction_quota = self.size * REPRODUCTION_COST_PER_CELL
        return self.food_eaten >= reproduction_quota and self.reproduction_cooldown <= 0

    def get_center(self):
        """Calculates the geometric center (centroid) of the organism's cells."""
        if not self.cells:
            return (0, 0)
        sum_x = sum(c[0] for c in self.cells)
        sum_y = sum(c[1] for c in self.cells)
        return (sum_x / self.size, sum_y / self.size)

    def get_shape_hash(self):
        """Creates a hashable representation of the organism's shape."""
        if not self.cells:
            return frozenset()
        
        center_x, center_y = self.get_center()
        relative_cells = {(round(c[0] - center_x, 2), round(c[1] - center_y, 2)) for c in self.cells}
        return frozenset(relative_cells)

    def move(self, dx, dy):
        """Moves all cells of the organism by a given delta."""
        new_cells = set()
        for x, y in self.cells:
            new_x = (x + dx) % GRID_WIDTH
            new_y = (y + dy) % GRID_HEIGHT
            new_cells.add((new_x, new_y))
        self.cells = new_cells

    def shrink(self):
        """Removes a random cell from the organism."""
        if self.size > 0:
            self.cells.remove(random.choice(list(self.cells)))

    def grow(self, all_occupied_cells):
        """Adds a new cell to a random valid neighboring position."""
        possible_growth_spots = set()
        for x, y in self.cells:
            for dx in [-1, 0, 1]:
                for dy in [-1, 0, 1]:
                    if dx == 0 and dy == 0:
                        continue
                    neighbor = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
                    if neighbor not in self.cells and neighbor not in all_occupied_cells:
                        possible_growth_spots.add(neighbor)
        
        if possible_growth_spots:
            new_cell = random.choice(list(possible_growth_spots))
            self.cells.add(new_cell)

    def draw(self, screen, color):
        """Draws all cells of the organism on the screen."""
        for x, y in self.cells:
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect)