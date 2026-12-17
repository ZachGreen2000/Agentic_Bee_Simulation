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
    food_x = [food.x for food in env.food_patches]
    food_y = [food.y for food in env.food_patches]

    food_colors = [
        'green' if food.active else 'red'
        for food in env.food_patches
    ]

    ax.food_scatter = ax.scatter(
        food_x,
        food_y,
        color=food_colors,
        marker='^',
        s=100,
        label='Food Patches'
    )

    # In initialise_plot, store the scatter plot object
    ax.bee_scatter = ax.scatter([], [], s=40, label='Bees')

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

    # Plot updated bee positions
    ax.bee_scatter.set_offsets(
        np.column_stack((bees_x, bees_y))
        if bees_x else np.empty((0, 2))
    )

    # Update food patch colours
    food_colors = [
        'green' if food.active else 'red'
        for food in env.food_patches
    ]

    ax.food_scatter.set_color(food_colors)

    ax.bee_scatter.set_color(bee_colors)

    fig = ax.figure
    fig.canvas.draw_idle()
    plt.pause(0.001)



