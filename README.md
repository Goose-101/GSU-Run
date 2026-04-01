# GSU Run

GSU Run is a Georgia State University themed endless runner built with Python and Pygame. Inspired by Subway Surfers, the game features a Panther mascot dodging obstacles and collecting coins through a pseudo-3D campus environment.

## Features

- Endless runner mechanics with increasing difficulty.
- Three-lane movement system.
- Score multipliers for consecutive coin collections.
- High score persistence via JSON storage.
- Custom stylized menus and splash screens.

## Prerequisites

- Python 3.x
- Pygame library

Install Pygame:
```bash
pip install pygame
```

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/GSU-Run.git
   cd GSU-Run
   ```

2. Run the game:
   ```bash
   python main.py
   ```

## Controls

| Action | Key |
| :--- | :--- |
| Move Left | Left Arrow / A |
| Move Right | Right Arrow / D |
| Jump | Up Arrow / W / Space |
| Start/Restart | Space / Enter |

## Project Structure

- main.py: Entry point and game loop management.
- world.py: Track and environment rendering.
- player.py: Character movement and animation.
- obstacle.py: Obstacle spawning and collision.
- coin.py: Collectible item logic.
- save_system.py: High score management.
- assets/: Image and sound resources.
