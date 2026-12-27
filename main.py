import random
import time
import plotting
from plotting import (initialise_plot, update_plot, initialise_counters, update_counters)
import matplotlib.pyplot as plt
import numpy as np

##################################
# Simulation Objects
##################################
# for initialising each bee
class Bee:
    def __init__(self, experienced = False, colony_location = (0, 0), bee_active = False):
        self.experience = experienced
        self.colony_location = colony_location
        # memory is a dictionary that stores the coordinates of food patches that the bee has learned about through dances performed by other bees. 
        # The keys of the dictionary are the patch IDs, and the values are tuples containing the x and y coordinates of the food patch.
        self.memory = {}
        self.motivation = random.random()
        self.active = bee_active
        self.food_collected = 0
        self.target = None
        self.current_location = colony_location
        self.state = "idle" 
        self.last_state = ""
        self.dance_time = 10
        self.bee_dance_counter = 0
        self.recent_food_patch = None # for storing the most recent food patch to then pass onto other bees
        self.bee_discouragement = 0
        self.bee_forage_time = 10
        self.bee_forage_counter = 0

    def set_target(self, food_patch):
        self.target = food_patch

    def update_location(self, new_location):
        self.current_location = new_location

    def set_state(self, new_state):
        self.state = new_state

    def update_foraged_patch(self, food_patch):
        self.recent_food_patch = (food_patch.patch_id, food_patch.x, food_patch.y)
        self.memory[food_patch.patch_id] = (food_patch.x, food_patch.y, "found") # found indicates that the bee is teaching this food source to other bees in the colony as it has been found by them.

    def discourage(self, x):
        self.bee_discouragement += x
        global negative_reinforcement_count
        negative_reinforcement_count += 1

# for creating the colony
class Colony:
    def __init__(self, n_bees, x, y, experienced_proportion = 0.7, active_bee_proportion = 0.7):
        self.bees = [Bee(experienced=(random.random()< experienced_proportion), colony_location=(x, y), bee_active=(random.random()< active_bee_proportion)) for _ in range(n_bees)]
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
        global food_sources_active
        global food_sources_deactive
        if self.active:
            if self.active_counter >= self.active_time:
                self.active = False
                self.down_counter = 0
                food_sources_deactive += 1
                food_sources_active -= 1
            else:
                self.active_counter += 1
        else:
            if self.down_counter >= self.down_time:
                self.active = True
                self.active_counter = 0
                self.down_counter = 0
                food_sources_active += 1
                food_sources_deactive -= 1
            else:
                self.down_counter += 1

# for setting environment state and initialising colonies and food patches
class Environment:
    def __init__(self, num_colonies, num_food_patches, food_active_min=0, food_active_max=0, food_down_min=0, food_down_max=0):
        self.num_colonies = num_colonies
        self.num_food_patches = num_food_patches
        self.colonies = [Colony(n_bees=100, x=random.randint(0, 100), y=random.randint(0, 100)) for _ in range(num_colonies)]
        self.food_patches = [Food(patch_id=i, x=random.randint(0, 100), y=random.randint(0, 100), quantity=random.randint(10, 100), active_time=random.randint(food_active_min, food_active_max), down_time=random.randint(food_down_min, food_down_max)) for i in range(num_food_patches)]

        self.time = 0

    def update(self):
        self.time += 1

        for food_patch in self.food_patches:
            food_patch.update()

        # Reset bee state lists each simulation tick
        bees_idle.clear()
        bees_foraging.clear()
        bees_dancing.clear()
        bees_learning.clear()
        bees_returning.clear()
        bees_travelling.clear()

        # Rebuild lists based on each bee's current state
        for col in self.colonies:
            for bee in col.bees:

                if bee.state == "idle":
                    bees_idle.append(bee)

                elif bee.state == "foraging":
                    bees_foraging.append(bee)

                elif bee.state == "teaching":
                    bees_dancing.append(bee)

                elif bee.state == "learning":
                    bees_learning.append(bee)

                elif bee.state == "travelling":
                    bees_travelling.append(bee)

                elif bee.state == "returning":
                    bees_returning.append(bee)

#############################
# Probabilities
#############################
# Adjust these to affect behaviours. Changing them may allow to bring results closer to real empiricle investigations

prob_dance = 0.8
prob_follow_dance = 0.6
prob_recieve_location = 0.7
prob_forage = 0.9
prob_leave_hive = 0.6
prob_use_private_info = 0.7
prob_use_social_info = 0.3

##############################
# Behaviour Functions
##############################
# forager bee performs a dance to communicate the location of a food patch to other bees in the colony. 
# The dance encodes the coordinates of the food patch in the bee's memory, allowing other bees to follow the dance and find the food source.
def perform_dance(bee, env):
    if bee.current_location != bee.colony_location:
        return
    if bee.food_collected > 0 and random.random() < prob_dance:
        bee.experience = True
        bee.motivation -= 0.1 # lower motivation to simulate fatigue
        bee.set_state("teaching") # set the state of the bee to teaching

# active bee follows the dance of another bee to learn about the location of a food patch. 
# The bee retrieves the coordinates of the food patch from the memory of the dancing bee and uses that information to navigate to the food source.
def follow_dance(bee, env):
    if random.random() < prob_follow_dance:
        dancing_bees = [b for b in env.colonies[0].bees if b.state == "teaching"]
        dancing_bee = random.choice(dancing_bees) if dancing_bees else False
        if bee.active == False and random.random() < prob_recieve_location and dancing_bee != False and dancing_bee.recent_food_patch is not None:
            current_bee = reactivate_bee(bee, env)
            current_bee.memory.update({dancing_bee.recent_food_patch[0]: (dancing_bee.recent_food_patch[1], dancing_bee.recent_food_patch[2], "learnt")}) # Update the bees memory to show they have learnt the new food patch
            current_bee.set_state("learning") # set the state of the bee to learning
        else:
            reactivate_bee(bee, env)

# active bee that has previously foraged and collected food from a specific patch can reactivate its motivation to forage again by increasing its motivation level. 
# The reactivation is based on the bee's previous motivation level, with an additional boost of 0.5 added to it.
def reactivate_bee(bee, env):
    if bee.motivation > bee_motivation_threshold: # 0.5 is the threshold for motivation
        bee.active = True
    else:
        bee.motivation += 0.1 # bring the bee closer to the threshold for motivation for next social interaction
        bee.active = False
    return bee

def choose_food_source(bee, env):
    global Private_choice_count
    global Social_choice_count
    bee.target = None
    actual_private_prob = max(0, min(1, prob_use_private_info - bee.bee_discouragement)) # this takes into account the bees experience finding non-blooming food sources from its own private information
    if bee.active == True and random.random() < actual_private_prob:
        bee_targets = [x for x in bee.memory.values() if x[2] == "found"] # Select only the food sources that the bee has found themselves
        
        if bee_targets:
            Private_choice_count += 1
            bee_target = random.choice(bee_targets)[:2] 
            bee.set_target((bee_target[0], bee_target[1]))
    else:
        bee_targets = [x for x in bee.memory.values() if x[2] == "learnt"] # Select only the food sources that are being learned by other bees
        
        if bee_targets:
            Social_choice_count += 1
            bee_target = random.choice(bee_targets)[:2]
            bee.set_target((bee_target[0], bee_target[1]))

# Bee forages for food from a specific food patch. The bee checks if it is active and if the food patch is active. 
# If both conditions are met, the bee collects one unit of food from the patch, reducing the quantity of food in the patch by one and increasing the bee's food collected count by one. 
# If the food patch has no remaining quantity, the function returns False, indicating that the bee was unable to forage from that patch.
def forage(bee, env):
    is_current_found = False
    food_patches = [patch for patch in env.food_patches if (patch.x, patch.y) == bee.target]
    if not food_patches: return
    food_patch = food_patches[0]
    bee_memory_found = [p for p in bee.memory.values() if p[2] == "found"]
    if bee_memory_found:
        for mem in bee_memory_found:
            if (mem[0],mem[1]) == (food_patch.x, food_patch.y):
                is_current_found = True
    if bee.current_location == (food_patch.x, food_patch.y): # check if the bee is not at the correct location to prevent instant foraging. 
        if bee.active and food_patch.active and random.random() < prob_forage:
            bee.food_collected += 1
            bee.update_foraged_patch(food_patch) # update the bee's recent food patch to the current food patch it is foraging from
        elif food_patch.active == False and is_current_found:
            bee.discourage(0.1) # discourages the bee if it found the food patch was no longer viable when using its own private information
        bee.set_state("foraging") # set the state of the bee to foraging

# this function has the bee leave the hive based on a probability to then go and forage food
def leave_hive(bee, env):
    if bee.active and bee.target is not None:
        if random.random() < prob_leave_hive:
            bee.set_state("travelling")
        else:
            bee.set_target(bee.colony_location)
            bee.set_state("idle")

# bees can return home at any point when not at the hive
def return_home(bee, env):
    if bee.current_location != bee.colony_location:
        bee.set_state("returning")
        bee.set_target(bee.colony_location)

# bees will stop foraging and return home 
def stop_foraging(bee, env):
    if bee.current_location != bee.colony_location:
        bee.set_state("returning")
        bee.set_target(bee.colony_location)

# bees will go idle when their motivation falls below the threshold to simulate fatigue
def idle(bee, env):
    if bee.current_location != bee.colony_location: return
    if bee.motivation < bee_motivation_threshold:
        bee.active = False
        bee.set_state("idle")

def update_environment(environment):
    environment.update()

# list of behaviours for selection purposes
behaviours = (perform_dance, follow_dance, reactivate_bee, choose_food_source, forage, leave_hive, return_home, stop_foraging, idle)

# reusable function for choosing bee behaviour using normalised probability distribution. 
def select_behaviour(bee, matrix, env):

    weights = matrix.flatten()

    # Check that there is at least one available behaviour
    if np.sum(weights) == 0:
        return

    # Select one behaviour using normalised weights
    behaviour_index = random.choices(
        range(len(weights)),
        weights=weights,
        k=1
    )[0]

    # Execute selected behaviour
    behaviours[behaviour_index](bee, env)

##################################    
# Simulation
##################################
##################################
# Change these variables to adjust environment stability to investigate how this affects bees using private verses social information for food sources

# Variable to set simulation to observable or skip to results
Observe_simulation = False

# variables to control simulation runtime
playing = True
frames = 20
if Observe_simulation:
    frame_duration = 1 / frames
else:
    frame_duration = 0
playtime = 1000
first_run = True
runs_per_sim = 10 # if wanting to do multiple runs it is recommended to turn observation off

# variables for bees
bee_motivation_threshold = 0.5
num_colonies = 1

##########################
# This section is for variables that store data to for each investigation in the simmulation. Such as bee choosing social vs private information
# Bees
Private_choice_count = 0
Social_choice_count = 0

bees_foraging = []
bees_dancing = []
bees_learning = []
bees_idle = []
bees_travelling = []
bees_returning = []

negative_reinforcement_count = 0

# Environment
food_sources_active = 0
food_sources_deactive = 0

#########################################

if Observe_simulation:
    # setup for plotting
    fig = plt.figure(figsize=(15, 8))
    ax = fig.add_subplot(121)
    counter_ax, counter_texts = initialise_counters(fig)
    plt.tight_layout()

# Matricies of weights for each behaviour based on the bees current state
# order of functions
# [ [dance, follow, reactivate], [choose_food, forage, leave_hive], [return_home, stop_foraging, idle] ]
bee_foraging = np.array([[0, 0, 0],[0, 0, 0],[0.5, 0.5, 0]]) # bee is foraging at food source

bee_teaching = np.array([[0.03, 0.05, 0.02],[0.6, 0, 0.1],[0, 0, 0.2]]) # bee is waggle dancing

bee_learning = np.array([[0, 0.4, 0.02],[0.5, 0, 0.05],[0, 0, 0.03]]) # bee is following waggle dance

bee_idle = np.array([[0.05, 0.5, 0.4],[0.05, 0, 0],[0, 0, 0]]) # bee is not active. In hive not engaged in food sourcing

bee_travelling = np.array([[0, 0, 0],[0, 1, 0],[0, 0, 0]]) # bee is on way to chosen food source

bee_returning = np.array([[0.7, 0.1, 0],[0, 0, 0],[0, 0, 0.2]]) # bee is returning from food source 

########################
# variables to control environment stability
# HIGH ENVIRONMENTAL STABILITY
high_food_active_min = 200
high_food_active_max = 400

high_food_down_min = 10
high_food_down_max = 50

high_food_patch_amount = 15


# MEDIUM ENVIRONMENTAL STABILITY
medium_food_active_min = 50
medium_food_active_max = 200

medium_food_down_min = 50
medium_food_down_max = 100

medium_food_patch_amount = 10


# LOW ENVIRONMENTAL STABILITY
low_food_active_min = 10
low_food_active_max = 50

low_food_down_min = 200
low_food_down_max = 400

low_food_patch_amount = 5

food_stabilities = ["high", "medium", "low"]
#########################

###############################
# Store combined results for each environmental stability
stability_results = {
    "high": {"private": 0, "social": 0},
    "medium": {"private": 0, "social": 0},
    "low": {"private": 0, "social": 0}
}

def run_simulation(stability):

    global Private_choice_count
    global Social_choice_count
    global negative_reinforcement_count
    global food_sources_active
    global food_sources_deactive

    # Reset counters at the start of EVERY simulation run
    Private_choice_count = 0
    Social_choice_count = 0
    negative_reinforcement_count = 0
    food_sources_active = 0
    food_sources_deactive = 0

    match stability:
        case "high":
            food_patch_amount = high_food_patch_amount
            food_active_min = high_food_active_min
            food_active_max = high_food_active_max
            food_down_min = high_food_down_min
            food_down_max = high_food_down_max
        case "medium":
            food_patch_amount = medium_food_patch_amount
            food_active_min = medium_food_active_min
            food_active_max = medium_food_active_max
            food_down_min = medium_food_down_min
            food_down_max = medium_food_down_max
        case "low":
            food_patch_amount = low_food_patch_amount
            food_active_min = low_food_active_min
            food_active_max = low_food_active_max
            food_down_min = low_food_down_min
            food_down_max = low_food_down_max
    ## Simulation Loop
        #####################
    env = Environment(num_colonies=num_colonies, num_food_patches=food_patch_amount, food_active_min=food_active_min, food_active_max=food_active_max, food_down_min=food_down_min, food_down_max=food_down_max) # initialise environment
    for bee in env.colonies[0].bees:
        if bee.experience == True:
            food_memory = random.choice(env.food_patches)
            # assign random food patch to the memory of experienced bees
            bee.memory[food_memory.patch_id] = (food_memory.x, food_memory.y, "found")

    if Observe_simulation:
        # Initialise static environment
        plotting.initialise_plot(env, ax)
        plt.ion()
        plt.show(block=False)
        plt.pause(0.1)
    #####################

    while env.time < playtime: # while the environment living time is less than playtime the simulation will continue to run
        if Observe_simulation == False: 
            frames = 1 # change frames so that simulation runs instantly
        frame_start_time = time.perf_counter() # record the start time of the frame

        #####################
        # iterate through each bee, get their current state and have them make a behavioural decision based on this.
        for bee in env.colonies[0].bees:
            match bee.state:
                case "idle":
                    select_behaviour(bee, bee_idle, env)
                    if bee.active and bee.state == "idle":
                        choose_food_source(bee, env)
                        if bee.target is not None:
                            leave_hive(bee, env)
                        else:
                            bee.set_state("learning" if not bee.experience else "teaching")

                case "teaching":
                    if bee.bee_dance_counter >= bee.dance_time:
                        bee.bee_dance_counter = 0
                        select_behaviour(bee, bee_teaching, env)
                    else:
                        bee.bee_dance_counter += 1

                case "learning":
                    select_behaviour(bee, bee_learning, env)

                case "foraging":
                    if bee.bee_forage_counter >= bee.bee_forage_time:
                        bee.bee_forage_counter = 0
                        select_behaviour(bee, bee_foraging, env)
                    else: 
                        bee.bee_forage_counter += 1

                case "travelling":
                    select_behaviour(bee, bee_travelling, env)

                case "returning":
                    select_behaviour(bee, bee_returning, env)
            
        #####################

        #####################            
        # simulate gradual movement in the environment for each bee in the colony

        movement_speed = 0.5  # distance a bee travels per frame

        for bee in range(len(env.colonies[0].bees)):
            current_bee = env.colonies[0].bees[bee]

            if current_bee.active == True and current_bee.state in ("travelling", "returning"):
                if current_bee.target == None: continue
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
            # adding food that has been forages to the bees colony
            if current_bee.current_location == current_bee.colony_location and current_bee.food_collected >=1:
                current_bee.food_collected -= 1 
                for bee_colony in env.colonies:
                    if (bee_colony.x, bee_colony.y) == current_bee.colony_location:
                        bee_colony.total_food += 1
        #####################

        update_environment(env) # update the environment at each time step
        if Observe_simulation:
            plotting.update_plot(env, ax) # update the plot with the current state of the environment and bees
            plotting.update_counters(
                counter_texts,
                Private_choice_count,
                Social_choice_count,
                bees_foraging,
                bees_dancing,
                bees_learning,
                bees_idle,
                bees_returning,
                bees_travelling,
                negative_reinforcement_count,
                food_sources_active,
                food_sources_deactive
            )

        if Observe_simulation:
            elapsed_time = time.perf_counter() - frame_start_time # calculate the elapsed time for the frame
            sleep_time = frame_duration - elapsed_time # calculate the remaining time
            if sleep_time > 0:
                time.sleep(sleep_time)

    # Return results from this individual simulation run
    return Private_choice_count, Social_choice_count
#######################################

#####################################
## this section calls the main simulation and iterates through the different environment stabilities while also ensuring each stability is simulated more than once
for stable in food_stabilities:
    for run in range(runs_per_sim):
        private, social = run_simulation(stable)

        # Add this run's results to the stability totals
        stability_results[stable]["private"] += private
        stability_results[stable]["social"] += social

####################################
# This section is the plot the final data on a combined graph
plt.ioff()

stabilities = ["High", "Medium", "Low"]

private_counts = [
    stability_results["high"]["private"],
    stability_results["medium"]["private"],
    stability_results["low"]["private"]
]

social_counts = [
    stability_results["high"]["social"],
    stability_results["medium"]["social"],
    stability_results["low"]["social"]
]

# Calculate percentages for each stability
percentages_private = []
percentages_social = []

for private, social in zip(private_counts, social_counts):

    total = private + social

    if total > 0:
        percentages_private.append((private / total) * 100)
        percentages_social.append((social / total) * 100)
    else:
        percentages_private.append(0)
        percentages_social.append(0)

# Create grouped bar chart
x = np.arange(len(stabilities))
width = 0.35

fig_results, ax_results = plt.subplots(figsize=(10, 7))

bars_private = ax_results.bar(
    x - width/2,
    private_counts,
    width,
    label="Private Choices"
)

bars_social = ax_results.bar(
    x + width/2,
    social_counts,
    width,
    label="Social Choices"
)

# Add count and percentage labels
for bars, percentages in [
    (bars_private, percentages_private),
    (bars_social, percentages_social)
]:

    for bar, percentage in zip(bars, percentages):

        ax_results.text(
            bar.get_x() + bar.get_width()/2,
            bar.get_height(),
            f"{int(bar.get_height())}\n({percentage:.1f}%)",
            ha="center",
            va="bottom"
        )

# Chart formatting
ax_results.set_title(
    "Bee Information Source Choices Across Environmental Stabilities"
)

ax_results.set_ylabel("Total Number of Choices (10 Runs)")
ax_results.set_xlabel("Environmental Stability")

ax_results.set_xticks(x)
ax_results.set_xticklabels(stabilities)

ax_results.legend()

max_count = max(private_counts + social_counts)

ax_results.set_ylim(0, max_count * 1.2 if max_count > 0 else 1)

plt.tight_layout()
plt.show()