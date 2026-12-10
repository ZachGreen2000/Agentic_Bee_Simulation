
import matplotlib.pyplot as plt
import numpy as np


def initialise_plot(env, ax):
    ax.clear()
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)

    # Plot colonies
    for i, colony in enumerate(env.colonies):
        ax.scatter(
            colony.x, colony.y,
            color='blue',
            marker='s',
            s=150,
            label='Colony' if i == 0 else ""
        )

    # Plot food patches
    for i, food in enumerate(env.food_patches):
        color = 'green' if food.active else 'red'

        ax.scatter(
            food.x, food.y,
            color=color,
            marker='^',
            s=100,
            label='Food Patches' if i == 0 else ""
        )

    ax.legend()
    ax.set_title("Bee Foraging Simulation")
    ax.set_xlabel("X Position")
    ax.set_ylabel("Y Position")


def update_plot(env, ax):

    bees_x = []
    bees_y = []
    bee_colors = []

    # Bee colour mapping
    colour_map = {
        'travelling': 'yellow',
        'returning': 'red',
        'foraging': 'green'
    }

    # Collect bee positions and states
    for colony in env.colonies:
        for bee in colony.bees:

            # Hide bees once they enter the colony
            if bee.state == 'idle':
                continue

            bees_x.append(bee.current_location[0])
            bees_y.append(bee.current_location[1])

            bee_colors.append(
                colour_map.get(bee.state, 'black')
            )

    # Remove previous bee markers
    for collection in list(ax.collections):
        if collection.get_label() == 'Bees':
            collection.remove()

    # Plot updated bee positions
    ax.scatter(
        bees_x,
        bees_y,
        c=bee_colors,
        s=40,
        label='Bees'
    )

    ax.legend()
    plt.draw()
