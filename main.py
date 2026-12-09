import random

# for initialising each bee
class Bee:
    def __init__(self, experienced = False):
        self.experience = experienced
        # memory is a dictionary that stores the coordinates of food patches that the bee has learned about through dances performed by other bees. The keys of the dictionary are the patch IDs, and the values are tuples containing the x and y coordinates of the food patch.
        self.memory = {}
        self.motivation = random.random()
        self.active = False
        self.food_collected = 0

# for creating the colony
class Colony:
    def __init__(self, n_bees, x, y, experienced_proportion = 0.7):
        self.bees = (Bee(experienced=(random.random()< experienced_proportion)) for _ in range(n_bees))
        self.total_food = 0
        self.x = x
        self.y = y

# food patch object
class Food:
    def __init__(self, patch_id, x, y, quantity):
        self.patch_id = patch_id
        self.x = x
        self.y = y
        self.quantity = quantity 
        self.initial_quantity = quantity
        self.active = True

# for setting environment stability
class Environment:
    def __init__(self, food_patches, food_active_time, num_colonies):
        self.food_patches = food_patches
        self.food_active_time = food_active_time
        self.num_colonies = num_colonies

        self.time = 0

    def update(self):
        self.time += 1


# probabilities
prob_dance = 0.8
prob_follow_dance = 0.6
prob_forage = 0.9
prob_leave_hive = 0.5
prob_use_private_info = 0.7
prob_use_social_info = 0.3

# forager bee performs a dance to communicate the location of a food patch to other bees in the colony. The dance encodes the coordinates of the food patch in the bee's memory, allowing other bees to follow the dance and find the food source.
def perform_dance(bee, food_patch):
    bee.memory[food_patch.patch_id] = (food_patch.x, food_patch.y)
    return bee.memory[food_patch.patch_id]

# active bee follows the dance of another bee to learn about the location of a food patch. The bee retrieves the coordinates of the food patch from the memory of the dancing bee and uses that information to navigate to the food source.
def follow_dance(bee, dancing_bee):
    if bee.active == False:
        current_bee = reactivate_bee(bee)
    if bee.active == True or current_bee == True:
        return bee.memory[dancing_bee]
    else:
        return None

# active bee that has previously foraged and collected food from a specific patch can reactivate its motivation to forage again by increasing its motivation level. The reactivation is based on the bee's previous motivation level, with an additional boost of 0.5 added to it.
def reactivate_bee(bee):
    if bee.motivation + (bee.motivation + 0.5) > 1.0: # 1.0 is the threshold for maximum motivation
        return bee.active == True

def choose_food_source(bee, environment):
    
    pass

# Bee forages for food from a specific food patch. The bee checks if it is active and if the food patch is active. If both conditions are met, the bee collects one unit of food from the patch, reducing the quantity of food in the patch by one and increasing the bee's food collected count by one. If the food patch has no remaining quantity, the function returns False, indicating that the bee was unable to forage from that patch.
def forage(bee, food_patch):
    if bee.active and food_patch.active:
        if food_patch.quantity > 0:
            food_patch.quantity -= 1
            bee.food_collected += 1
            return True
        return False

def leave_hive(bee):
    pass

def update_environment(environment):
    pass

    
# simulation
for t in range(1000):
    pass