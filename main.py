import random
import time
import plotting
import matplotlib.pyplot as plt
import numpy as np

##################################
# Simulation Objects
##################################
# for initialising each bee
class Bee:
    def __init__(self, experienced = False, colony_location = (0, 0)):
        self.experience = experienced
        self.colony_location = colony_location
        # memory is a dictionary that stores the coordinates of food patches that the bee has learned about through dances performed by other bees. 
        # The keys of the dictionary are the patch IDs, and the values are tuples containing the x and y coordinates of the food patch.
        self.memory = {}
        self.motivation = random.random()
        self.active = False
        self.food_collected = 0
        self.target = (0, 0)
        self.current_location = colony_location
        self.state = "idle"
        self.foraging_time = 5
        self.dance_time = 5
        self.forage_counter = 0
        self.recent_food_patch = (0, 0) # for storing the most recent food patch to then pass onto other bees

    def set_target(self, food_patch):
        self.target = food_patch

    def update_location(self, new_location):
        self.current_location = new_location

    def set_state(self, new_state):
        self.state = new_state

    def update_forage_counter(self, x):
        self.forage_counter += x

    def update_foraged_patch(self, food_patch):
        self.recent_food_patch = food_patch

# for creating the colony
class Colony:
    def __init__(self, n_bees, x, y, experienced_proportion = 0.7):
        self.bees = [Bee(experienced=(random.random()< experienced_proportion), colony_location=(x, y)) for _ in range(n_bees)]
        self.total_food = 0
        self.x = x
        self.y = y

# food patch object
class Food:
    def __init__(self, patch_id, x, y, quantity, active_time, down_time):
        self.patch_id = patch_id
        self.x = x
        self.y = y
        self.quantity = quantity 
        self.initial_quantity = quantity
        self.active = True
        self.active_counter = 0
        self.down_counter = 0
        self.active_time = active_time
        self.down_time = down_time

    def update(self):
        if self.active:
            if self.active_counter >= self.active_time:
                self.active = False
                self.down_counter = 0
            else:
                self.active_counter += 1
        else:
            if self.down_counter >= self.down_time:
                self.active = True
                self.active_counter = 0
                self.down_counter = 0
            else:
                self.down_counter += 1

# for setting environment state and initialising colonies and food patches
class Environment:
    def __init__(self, food_active_time, food_down_time, num_colonies, num_food_patches):
        self.food_active_time = food_active_time
        self.food_down_time = food_down_time
        self.num_colonies = num_colonies
        self.num_food_patches = num_food_patches
        self.colonies = [Colony(n_bees=100, x=random.randint(0, 100), y=random.randint(0, 100)) for _ in range(num_colonies)]
        self.food_patches = [Food(patch_id=i, x=random.randint(0, 100), y=random.randint(0, 100), quantity=random.randint(10, 100), active_time=self.food_active_time, down_time=self.food_down_time) for i in range(num_food_patches)]

        self.time = 0

    def update(self):
        self.time += 1
        for food_patch in self.food_patches:
            food_patch.update()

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
bee_motivation = 0.5

##############################
# Behaviour Functions
##############################
# forager bee performs a dance to communicate the location of a food patch to other bees in the colony. 
# The dance encodes the coordinates of the food patch in the bee's memory, allowing other bees to follow the dance and find the food source.
def perform_dance(bee, food_patch):
    if bee.current_location != bee.colony_location:
        return
    if bee.food_collected > 0 and random.random() < prob_dance:
        bee.memory["found"] = (food_patch.x, food_patch.y) # 1 indicates that the bee is teaching this food source to other bees in the colony as it has been found by them.
        bee.experience = True
        bee.set_state("teaching") # set the state of the bee to teaching

# active bee follows the dance of another bee to learn about the location of a food patch. 
# The bee retrieves the coordinates of the food patch from the memory of the dancing bee and uses that information to navigate to the food source.
def follow_dance(bee, dancing_bee):
    if random.random() < prob_follow_dance:
        if bee.active == False and random.random() < prob_recieve_location:
            current_bee = reactivate_bee(bee)
            current_bee.memory.update({"Learnt": (dancing_bee.recent_food_patch[0], dancing_bee.recent_food_patch[1])}) # Update the bees memory to show they have learnt the new food patch
            current_bee.set_state("learning") # set the state of the bee to learning
            return 
    return None

# active bee that has previously foraged and collected food from a specific patch can reactivate its motivation to forage again by increasing its motivation level. 
# The reactivation is based on the bee's previous motivation level, with an additional boost of 0.5 added to it.
def reactivate_bee(bee):
    if bee.motivation + bee_motivation > 1.0: # 1.0 is the threshold for motivation
        bee.active = True
    else:
        bee.motivation += 0.1 # bring the bee closer to the threshold for motivation for next social interaction
        bee.active = False
    return bee

def choose_food_source(bee):
    if bee.active == True and random.random() < prob_use_private_info:
        bee_target = [x for x in bee.memory.values() if x[2] == 1] # Select only the food sources that are being taught by other bees
        return random.choice(bee_target)[:2] if bee_target else False
    elif bee.active == True and random.random() < prob_use_social_info:
        bee_target = [x for x in bee.memory.values() if x[2] == 0] # Select only the food sources that are being learned by other bees
        return random.choice(bee_target)[:2] if bee_target else False
    else:
        return False

# Bee forages for food from a specific food patch. The bee checks if it is active and if the food patch is active. 
# If both conditions are met, the bee collects one unit of food from the patch, reducing the quantity of food in the patch by one and increasing the bee's food collected count by one. 
# If the food patch has no remaining quantity, the function returns False, indicating that the bee was unable to forage from that patch.
def forage(bee, food_patch):
    if bee.state == "foraging" and bee.forage_counter >= bee.foraging_time:
        bee.set_state("returning") # set the state of the bee to idle after foraging
        bee.forage_counter = 0 # reset the forage counter after foraging
        bee.set_target(bee.colony_location) # set the target for the bee to return to the colony after foraging
        return
    if bee.active and food_patch.active and random.random() < prob_forage:
        if food_patch.quantity > 0:
            food_patch.quantity -= 1
            bee.food_collected += 1
            bee.set_state("foraging") # set the state of the bee to foraging
            bee.update_forage_counter(1)
            bee.update_foraged_patch(food_patch) # update the bee's recent food patch to the current food patch it is foraging from
            return 
        return 

def leave_hive(bee):
    if bee.active == False and random.random() < prob_leave_hive:
        bee.active = True
        bee.set_state("travelling") # set the state of the bee to leaving hive
        return True
    return False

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
first_run = True

# variables to control environment stability
food_active_min = 5
food_active_max = 20

food_down_min = 5
food_down_Max = 10

food_patch_amount = 10

# setup for plotting
fig, ax = plt.subplots()

# Matricies of weights for each behaviour based on the bees current state
# order of functions
# [ [dance, follow, reactivate], [choose_food, forage, leave_hive], [return_home, stop_foraging, idle] ]
bee_foraging = np.array([0, 0, 0],[0, 0, 0],[0.5, 0.5, 0])

bee_teaching = np.array([0.2, 0.3, 0.1],[0.9, 0, 0.4],[0, 0, 0.8])

bee_learning = np.array([0, 0.2, 0.1],[0.9, 0, 0.4],[0, 0, 0.2])

bee_idle = np.array([0.1, 0.1, 0.8],[0.1, 0, 0.1],[0, 0, 0])

bee_travelling = np.array([0, 0, 0],[0, 0.9, 0],[0.2, 0, 0])

bee_returning = np.array([0.8, 0.4, 0],[0, 0, 0],[0, 0, 0.6])

## Simulation Loop
while playing:
    #####################
    if first_run == True:
        env = Environment(food_active_time=random.randint(food_active_min, food_active_max), food_down_time=random.randint(food_down_min, food_down_Max), num_colonies=1, num_food_patches=food_patch_amount) # initialise environment
        for bee in env.colonies[0].bees:
            if bee.experience == True:
                food_memory = random.choice(env.food_patches)
                # assign random food patch to the memory of experienced bees
                bee.memory = {food_memory.patch_id: (food_memory.x, food_memory.y, 1)} 
        # Initialise static environment
        plotting.initialise_plot(env, ax)

        plt.ion()
        plt.show()
    #####################

    if env.time < playtime: # while the environment living time is less than playtime the simulation will continue to run
        
        frame_start_time = time.perf_counter() # record the start time of the frame

        # order of operations in the simulation loop, all of these steps happen every frame of the simulation loop
        # choose food
        # leave hive
        # forage
        # perform dance
        # follow dance
        # reactivate bee
        # update movement
        # update environment

        #####################
        # choose food source for each bee in the colony based on their memory and experience
        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]
            if current_bee.memory != {} and current_bee.active == True: # Check if there the bee has no memory of any food sources
                food_source = choose_food_source(current_bee)
                if food_source:
                    current_bee.set_target(food_source) # set the target food patch for the bee based on its memory and experience
        #####################

        #####################
        # leave hive for each bee in the colony based on their motivation and probability of leaving the hive
        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]
            if current_bee.active == False:
                leave_hive(current_bee) # update the bee's active status based on its motivation and probability of leaving the hive
        #####################

        #####################
        # forage for food from the target food patch for each bee in the colony based on their active status and probability of foraging and proximity to food patch
        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]
            if current_bee.active == True and current_bee.target != current_bee.colony_location: # Check if the bee is active and has a target food patch
                for food_patch in env.food_patches:
                    if food_patch.active and ((current_bee.current_location[0] - food_patch.x)**2 +(current_bee.current_location[1] - food_patch.y)**2) <= 0.5**2: # Check if the bee is within 0.5 units of the target food patch
                        forage(current_bee, food_patch) # update the bee's food collected count and the food patch's quantity based on the bee's foraging behavior
        #####################

        #####################
        # this section is the process of bees performing dances to communicate the location of food patches to other bees in the colony. Those bees following the dance and whether the bees reactivate.
        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]
            if current_bee.active == True and current_bee.food_collected > 0: # Check if the bee is active and has collected food
                perform_dance(current_bee, current_bee.recent_food_patch) # update the bee's memory with the location of the food patch it has collected food from
                for other_bee in range(len(env.colonies[0].bees)):
                    if other_bee != bee and other_bee.active == False: # Check if the other bee is not the same as the current bee and is not active
                        follow_dance(env.colonies[0].bees[other_bee], current_bee.memory) # update the other bee's memory with the location of the food patch it has learned about from the current bee's dance
                        reactivate_bee(env.colonies[0].bees[other_bee]) # update the other bee's active status based on its motivation and probability of reactivation
        ####################

        #####################            
        # simulate gradual movement in the environment for each bee in the colony

        movement_speed = 0.5  # distance a bee travels per frame

        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]

            if current_bee.active == True:

                # Calculate the distance between the bee and its target
                dx = current_bee.target[0] - current_bee.current_location[0]
                dy = current_bee.target[1] - current_bee.current_location[1]

                distance = (dx**2 + dy**2)**0.5

                # Move the bee towards its target
                if distance > movement_speed:
                    step_x = (dx / distance) * movement_speed
                    step_y = (dy / distance) * movement_speed

                    current_bee.update_location((
                        current_bee.current_location[0] + step_x,
                        current_bee.current_location[1] + step_y
                    ))

                else:
                    # Move directly to target if it is within one movement step
                    current_bee.update_location(current_bee.target)

                # Check whether the bee has reached its target
                if current_bee.current_location == current_bee.target:

                    if current_bee.state == "returning":
                        current_bee.active = False
                        current_bee.set_state("idle")

        #####################

        update_environment(env) # update the environment at each time step
        plotting.update_plot(env, ax) # update the plot with the current state of the environment and bees

        elapsed_time = time.perf_counter() - frame_start_time # calculate the elapsed time for the frame
        sleep_time = frame_duration - elapsed_time # calculate the remaining time
        if sleep_time > 0:
            time.sleep(sleep_time)
    else:
        playing = False
    first_run = False
