import pygame
import random
import math
from collections import defaultdict
from settings import *
from entities import Organism, Food
from enums import AIState
import logger

def toroidal_distance(pos1, pos2, width, height):
    """Calculates the shortest distance between two points on a toroidal grid."""
    dx = abs(pos1[0] - pos2[0])
    dy = abs(pos1[1] - pos2[1])
    if dx > width / 2: dx = width - dx
    if dy > height / 2: dy = height - dy
    return math.sqrt(dx**2 + dy**2)

class Simulation:
    """Manages the simulation with a stateful AI and dynamic species coloring."""
    def __init__(self):
        logger.init_log()
        self.organisms = []
        self.food = []
        self.frame_count = 0
        self.death_counter = 0
        self.species_color_map = {}
        self._spawn_initial_entities()

    def _get_or_create_species_color(self, shape_hash):
        if shape_hash not in self.species_color_map:
            r = random.randint(160, 240)
            g = random.randint(160, 240)
            b = random.randint(160, 240)
            components = [r, g, b]
            random.shuffle(components)
            components[0] = max(0, components[0] - 70)
            components[1] = min(255, components[1] + 20)
            self.species_color_map[shape_hash] = tuple(components)
        return self.species_color_map[shape_hash]

    def _spawn_initial_entities(self):
        for _ in range(INITIAL_ORGANISMS):
            self.organisms.append(Organism(random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)))
        for i in range(GRID_WIDTH * GRID_HEIGHT):
            if random.random() < FOOD_DENSITY:
                self.food.append(Food(i % GRID_WIDTH, i // GRID_WIDTH))

    def _spawn_food(self):
        for _ in range(FOOD_SPAWN_COUNT):
            self.food.append(Food(random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)))

    def _get_all_occupied_cells(self, exclude_org=None):
        all_cells = set()
        for org in self.organisms:
            if org is not exclude_org:
                all_cells.update(org.cells)
        return all_cells

    def update(self):
        self.frame_count += 1
        self._spawn_food()
        if random.random() < SPONTANEOUS_GENERATION_RATE:
            self.organisms.append(Organism(random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)))

        # --- Cooldowns ---
        for org in self.organisms:
            if org.reproduction_cooldown > 0: org.reproduction_cooldown -= 1
            if org.move_cooldown > 0: org.move_cooldown -= 1

        # --- AI & Movement ---
        all_occupied_cells = self._get_all_occupied_cells()
        for org in self.organisms:
            if org.move_cooldown > 0: continue
            center = org.get_center()
            target_pos = None

            # Goal Selection
            threats = []
            for other in self.organisms:
                if other.size > org.size and org.get_shape_hash() != other.get_shape_hash():
                    dist = toroidal_distance(center, other.get_center(), GRID_WIDTH, GRID_HEIGHT)
                    if dist < PREY_FLEE_RADIUS:
                        threats.append((other, dist))
            
            if threats:
                org.ai_state = AIState.FLEEING
                closest_threat, _ = min(threats, key=lambda t: t[1])
                threat_pos = closest_threat.get_center()
                target_pos = (center[0] + (center[0] - threat_pos[0]), center[1] + (center[1] - threat_pos[1]))
            elif org.is_ready_to_mate:
                org.ai_state = AIState.SEEKING_MATE
                possible_mates = [o for o in self.organisms if org is not o and org.get_shape_hash() == o.get_shape_hash() and o.is_ready_to_mate]
                if possible_mates:
                    closest_mate = min(possible_mates, key=lambda m: toroidal_distance(center, m.get_center(), GRID_WIDTH, GRID_HEIGHT))
                    target_pos = closest_mate.get_center()
            else:
                org.ai_state = AIState.HUNTING
                possible_targets = self.food + [o for o in self.organisms if org.size > o.size and org.get_shape_hash() != o.get_shape_hash()]
                if possible_targets:
                    best_target = max(possible_targets, key=lambda t: (t.size if isinstance(t, Organism) else 1) / (toroidal_distance(t.get_center() if isinstance(t, Organism) else (t.x, t.y), center, GRID_WIDTH, GRID_HEIGHT) + 1e-6))
                    target_pos = best_target.get_center() if isinstance(best_target, Organism) else (best_target.x, best_target.y)

            # 2. Execute movement towards target: "Body-Aware" Greedy Search
            best_move = (0, 0)
            if target_pos:
                # Find the distance from the closest cell in the current position
                min_dist = min(toroidal_distance(cell, target_pos, GRID_WIDTH, GRID_HEIGHT) for cell in org.cells)

                for dx in [-1, 0, 1]:
                    for dy in [-1, 0, 1]:
                        if dx == 0 and dy == 0: continue

                        next_cells = {( (c[0] + dx) % GRID_WIDTH, (c[1] + dy) % GRID_HEIGHT ) for c in org.cells}
                        if any(cell in (all_occupied_cells - org.cells) for cell in next_cells):
                            continue # Collision, invalid move

                        # Find the distance from the closest cell in the potential new position
                        dist = min(toroidal_distance(cell, target_pos, GRID_WIDTH, GRID_HEIGHT) for cell in next_cells)
                        
                        if dist < min_dist:
                            min_dist = dist
                            best_move = (dx, dy)
            
            # 3. Execute Move
            if random.random() < org.genes['randomness']:
                best_move = (random.randint(-1, 1), random.randint(-1, 1))
            
            if best_move != (0, 0):
                org.move(best_move[0], best_move[1])
            
            org.move_cooldown = int((org.size ** SIZE_SPEED_PENALTY_EXPONENT) * org.genes['move_speed'])

        # --- New "Interaction Field" Phase ---
        orgs_to_remove, babies_to_add = set(), []
        food_to_remove = set()
        
        # 1. Build interaction field map for all organisms
        interaction_map = defaultdict(list)
        for org in self.organisms:
            for x, y in org.cells:
                for dx in [-1, 0, 1]:
                    for dy in [-1, 0, 1]:
                        interaction_map[((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)].append(org)

        # 2. Handle eating via the interaction field
        for f in self.food:
            pos = (f.x, f.y)
            if pos in interaction_map:
                eaters = set(interaction_map[pos])
                for org in eaters:
                    org.food_eaten += 1
                food_to_remove.add(f)

        # 3. Handle organism interactions via the interaction field
        interaction_sites = {pos: set(occupants) for pos, occupants in interaction_map.items() if len(set(occupants)) > 1}
        processed_pairs = set()
        for pos, occupants in interaction_sites.items():
            occupant_list = list(occupants)
            for i, org_a in enumerate(occupant_list):
                for j in range(i + 1, len(occupant_list)):
                    org_b = occupant_list[j]
                    pair = tuple(sorted((id(org_a), id(org_b))))
                    if pair in processed_pairs: continue
                    processed_pairs.add(pair)
                    if org_a in orgs_to_remove or org_b in orgs_to_remove: continue

                    if org_a.get_shape_hash() == org_b.get_shape_hash(): # Reproduction
                        if org_a.is_ready_to_mate and org_b.is_ready_to_mate:
                            org_a.food_eaten, org_b.food_eaten = 0, 0
                            org_a.reproduction_cooldown, org_b.reproduction_cooldown = REPRODUCTION_COOLDOWN, REPRODUCTION_COOLDOWN
                            new_baby = Organism(pos[0]+2, pos[1]+2, parent_genes=org_a.genes)
                            new_baby.reproduction_cooldown = REPRODUCTION_COOLDOWN
                            babies_to_add.append(new_baby)
                    else: # Predation
                        if org_a.size > org_b.size: predator, prey = org_a, org_b
                        elif org_b.size > org_a.size: predator, prey = org_b, org_a
                        else: continue
                        predator.food_eaten += prey.size * PREDATION_REWARD_MULTIPLIER
                        orgs_to_remove.add(prey)

        # --- Judgment Day ---
        all_occupied_cells = self._get_all_occupied_cells()

        all_occupied_cells = self._get_all_occupied_cells()
        for org in list(self.organisms):
            if org in orgs_to_remove: continue
            org.countdown -= 1
            if org.countdown <= 0:
                survival_quota = org.size * SURVIVAL_COST_PER_CELL
                growth_quota = org.size * GROWTH_COST_PER_CELL
                if org.food_eaten < survival_quota:
                    if org.size > 1: org.shrink()
                    else: orgs_to_remove.add(org)
                elif org.food_eaten > growth_quota:
                    org.grow(all_occupied_cells)
                org.countdown = ORGANISM_LIFECYCLE_LENGTH
                org.food_eaten = 0

        deaths_this_frame = len(orgs_to_remove)
        num_to_spawn = (self.death_counter + deaths_this_frame) // 2
        self.death_counter = (self.death_counter + deaths_this_frame) % 2
        for _ in range(num_to_spawn): babies_to_add.append(Organism(random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1)))
        self.organisms.extend(babies_to_add)
        self.organisms = [org for org in self.organisms if org not in orgs_to_remove]
        self.food = [f for f in self.food if f not in food_to_remove]

        log_msg = (f"Frame: {self.frame_count}, Organisms: {len(self.organisms)}, Food: {len(self.food)}, Deaths: {deaths_this_frame}, Births: {len(babies_to_add)}")
        logger.log(log_msg)

    def draw(self, screen):
        screen.fill(BACKGROUND)
        for food_item in self.food: food_item.draw(screen)
        for org in self.organisms:
            shape_hash = org.get_shape_hash()
            color = self._get_or_create_species_color(shape_hash)
            org.draw(screen, color)