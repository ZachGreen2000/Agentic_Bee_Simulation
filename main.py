import random
import time

##################################
# Simulation Objects
##################################
# for initialising each bee
class Bee:
    def __init__(self, experienced = False):
        self.experience = experienced
        # memory is a dictionary that stores the coordinates of food patches that the bee has learned about through dances performed by other bees. 
        # The keys of the dictionary are the patch IDs, and the values are tuples containing the x and y coordinates of the food patch.
        self.memory = {}
        self.motivation = random.random()
        self.active = False
        self.food_collected = 0

    def set_target(self, food_patch):
        self.target = food_patch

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
    def __init__(self, food_active_time, num_colonies, num_food_patches):
        self.food_active_time = food_active_time
        self.num_colonies = num_colonies
        self.num_food_patches = num_food_patches
        self.colonies = [Colony(n_bees=100, x=random.randint(0, 100), y=random.randint(0, 100)) for _ in range(num_colonies)]
        self.food_patches = [Food(patch_id=i, x=random.randint(0, 100), y=random.randint(0, 100), quantity=random.randint(10, 100)) for i in range(num_food_patches)]

        self.time = 0

    def update(self):
        self.time += 1

#############################
# Probabilities
#############################
prob_dance = 0.8
prob_follow_dance = 0.6
prob_recieve_location = 0.7
prob_forage = 0.9
prob_leave_hive = 0.5
prob_use_private_info = 0.7
prob_use_social_info = 0.3

# additive variables
environment_stability = 0.5
bee_motivation = 0.5

##############################
# Behaviour Functions
##############################
# forager bee performs a dance to communicate the location of a food patch to other bees in the colony. 
# The dance encodes the coordinates of the food patch in the bee's memory, allowing other bees to follow the dance and find the food source.
def perform_dance(bee, food_patch):
    if bee.food_collected > 0 and random.random() < prob_dance:
        bee.memory[food_patch.patch_id] = (food_patch.x, food_patch.y, 1) # 1 indicates that the bee is teaching this food source to other bees in the colony as it has been found by them.
        return bee.memory.get(food_patch.patch_id)

# active bee follows the dance of another bee to learn about the location of a food patch. 
# The bee retrieves the coordinates of the food patch from the memory of the dancing bee and uses that information to navigate to the food source.
def follow_dance(bee, dancing_bee):
    if random.random() < prob_follow_dance:
        if bee.active == False:
            current_bee = reactivate_bee(bee)
        if bee.active == True or current_bee == True and random.random() < prob_recieve_location:
            bee.memory[dancing_bee]
            bee.memory.update({dancing_bee: (dancing_bee[0][0], dancing_bee[0][1], 0)}) # 0 indicates that the bee is learning about this food source from another bee in the colony as it has not been found by them.
            return 
        else:
            return None

# active bee that has previously foraged and collected food from a specific patch can reactivate its motivation to forage again by increasing its motivation level. 
# The reactivation is based on the bee's previous motivation level, with an additional boost of 0.5 added to it.
def reactivate_bee(bee):
    if bee.motivation + (bee.motivation + bee_motivation) > 1.0: # 1.0 is the threshold for motivation
        return bee.active == True
    else:
        bee.motivation += 0.1 # bring the bee closer to the threshold for motivation for next social interaction
        return bee.active == False

def choose_food_source(bee):
    if bee.active == True and random.random() < prob_use_private_info:
        bee_target = [x for x in bee.memory.values() if x[0][2] == 1] # Select only the food sources that are being taught by other bees
        return bee_target
    elif bee.active == True and random.random() < prob_use_social_info:
        bee_target = [x for x in bee.memory.values() if x[0][2] == 0] # Select only the food sources that are being learned by other bees
        return bee_target

# Bee forages for food from a specific food patch. The bee checks if it is active and if the food patch is active. 
# If both conditions are met, the bee collects one unit of food from the patch, reducing the quantity of food in the patch by one and increasing the bee's food collected count by one. 
# If the food patch has no remaining quantity, the function returns False, indicating that the bee was unable to forage from that patch.
def forage(bee, food_patch):
    if bee.active and food_patch.active and random.random() < prob_forage:
        if food_patch.quantity > 0:
            food_patch.quantity -= 1
            bee.food_collected += 1
            return True
        return False

def leave_hive(bee):
    if bee.active == True and random.random() < prob_leave_hive:
        return True
        

def update_environment(environment):
    environment.update()


##################################    
# Simulation
##################################
# variables to control simulation runtime
playing = False
frames = 20
frame_duration = 1 / frames
playtime = 1000

## Simulation Loop
while playing:
    env = Environment(food_active_time=environment_stability, num_colonies=1, num_food_patches=3) # initialise environment
    for bee in range(len(env.colonies[0].bees)):
        if bee.experience == True:
            food_memory = random.choice(env.food_patches)
            # assign random food patch to the memory of experienced bees
            bee.memory = {food_memory.patch_id: (food_memory.x, food_memory.y, 1)} 
    if env.time < playtime: # while the environment living time is less than playtime the simulation will continue to run
        
        frame_start_time = time.perf_counter() # record the start time of the frame

        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]
        update_environment(env) # update the environment at each time step

        elapsed_time = time.perf_counter() - frame_start_time # calculate the elapsed time for the frame
        sleep_time = frame_duration - elapsed_time # calculate the remaining time
        if sleep_time > 0:
            time.sleep(sleep_time)
