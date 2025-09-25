# Screen settings
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
FPS = 600

# Grid settings
CELL_SIZE = 3
GRID_WIDTH = SCREEN_WIDTH // CELL_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // CELL_SIZE

# Colors
BACKGROUND = (0, 0, 0)
GRID_COLOR = (40, 40, 40)
FOOD_COLOR = (34, 139, 34) # Forest Green

# Food settings
FOOD_DENSITY = 0.01  # 1% of tiles will have food initially
FOOD_SPAWN_COUNT = 2 # Number of food particles to spawn each frame

# Organism settings
INITIAL_ORGANISMS = 20
ORGANISM_LIFECYCLE_LENGTH = 250

# Economy Settings
# The food required for an organism to survive, grow, or reproduce is based on a simple linear formula:
# quota = organism.size * COST_PER_CELL

# At the end of a lifecycle, if food_eaten < size * SURVIVAL_COST_PER_CELL, the organism shrinks/dies.
SURVIVAL_COST_PER_CELL = 0.5

# At the end of a lifecycle, if food_eaten > size * GROWTH_COST_PER_CELL, the organism grows.
GROWTH_COST_PER_CELL = 1.5

# To be eligible to reproduce, an organism must have food_eaten >= size * REPRODUCTION_COST_PER_CELL.
REPRODUCTION_COST_PER_CELL = 1.5

# The reward for eating a smaller organism.
PREDATION_REWARD_MULTIPLIER = 3.0 # food_eaten += prey.size * multiplier


# AI Heuristics
PREY_FLEE_RADIUS = 10
SIZE_SPEED_PENALTY_EXPONENT = 0.5 # e.g., 0.5 for sqrt scaling, 1.0 for linear

# Social Dynamics
REPRODUCTION_COOLDOWN = 150
SPONTANEOUS_GENERATION_RATE = 0.005

# Behavior settings

# Gene Defaults
DEFAULT_RANDOMNESS = 0.05 # 5% random movement
DEFAULT_MOVE_SPEED = 3.0 # Multiplier on size for move cooldown

# Mutation Settings
MUTATION_CHANCE = 0.2 # 20% chance for each gene to mutate
MUTATION_FACTOR = 0.1 # Mutates gene by +/- 10%

