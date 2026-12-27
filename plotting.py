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
    

# counters plotting
def initialise_counters(fig):

    counter_ax = fig.add_subplot(122)

    counter_ax.axis('off')
    counter_ax.set_title(
        "Simulation Statistics",
        fontsize=16,
        fontweight='bold',
        pad=20
    )

    # Counter positions and labels
    counter_labels = [
        ("Private Choices", 0.90),
        ("Social Choices", 0.82),

        ("Bees Foraging", 0.68),
        ("Bees Dancing", 0.60),
        ("Bees Learning", 0.52),
        ("Bees Idle", 0.44),
        ("Bees Travelling", 0.36),
        ("Bees Returning", 0.28),

        ("Negative Reinforcement", 0.18),

        ("Active Food Sources", 0.08),
        ("Inactive Food Sources", 0.02)
    ]

    counter_texts = {}

    for label, y_position in counter_labels:

        counter_ax.text(
            0.05,
            y_position,
            f"{label}:",
            fontsize=12,
            fontweight='bold',
            transform=counter_ax.transAxes,
            verticalalignment='center'
        )

        counter_texts[label] = counter_ax.text(
            0.95,
            y_position,
            "0",
            fontsize=12,
            color='blue',
            fontweight='bold',
            horizontalalignment='right',
            transform=counter_ax.transAxes,
            verticalalignment='center'
        )

    return counter_ax, counter_texts

def update_counters(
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
):

    # Collect current values
    counter_values = {
        "Private Choices": Private_choice_count,
        "Social Choices": Social_choice_count,

        "Bees Foraging": len(bees_foraging),
        "Bees Dancing": len(bees_dancing),
        "Bees Learning": len(bees_learning),
        "Bees Idle": len(bees_idle),
        "Bees Returning": len(bees_returning),
        "Bees Travelling": len(bees_travelling),

        "Negative Reinforcement": negative_reinforcement_count,

        "Active Food Sources": food_sources_active,
        "Inactive Food Sources": food_sources_deactive
    }

    # Update displayed numbers
    for label, value in counter_values.items():

        counter_texts[label].set_text(str(value))

    # Refresh figure
    if counter_texts:
        first_text = next(iter(counter_texts.values()))
        first_text.figure.canvas.draw_idle()

    fig = next(iter(counter_texts.values())).figure
    fig.canvas.draw_idle()
    plt.pause(0.001)
