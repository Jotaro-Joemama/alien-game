# Starbase Defender

Starbase Defender is a customized Pygame arcade shooter developed as the final project for the Alien Invasion assignment.

The project expands the original Alien Invasion foundation with custom artwork, audio, an updated interface, staggered alien formations, and animated explosion effects.

## Features

- Custom player ship and alien artwork.
- Custom snowy background.
- Silkscreen fonts for the game's interface.
- Staggered alien fleet formations.
- Player movement and projectile shooting.
- Collision detection between bullets and aliens.
- Animated pixel-style explosions when aliens are destroyed.
- Laser and impact sound effects.
- Looping gameplay background music.
- Separate looping game-over music.
- Score tracking and remaining lives display.
- Game-over screen with a Play Again button.
- Increasing alien speed after clearing a fleet.

## Installation

Requirements:
- Python 3.13
- Pygame 2.6.1

Install the dependencies from the project folder:

```powershell
py -3.13 -m pip install -r requirements.txt
```

## Running the Game

Open a terminal in the project folder and run:

```powershell
py -3.13 alien_invasion.py
```

## Controls

| Key | Action |
|---|---|
| Left Arrow / A | Move left |
| Right Arrow / D | Move right |
| Space | Fire |
| R | Restart after game over |
| Q / Escape | Quit |

You can also click the Play Again button on the game-over screen.

## Project Structure

| File or Folder | Purpose |
|---|---|
| `alien_invasion.py` | Main game loop, collisions, scoring, audio, explosions, and interface |
| `settings.py` | Screen dimensions and gameplay settings |
| `ship.py` | Player ship movement and rendering |
| `bullet.py` | Bullet creation, movement, and rendering |
| `alien.py` | Alien sprite, artwork, and fleet movement |
| `Assets/images/` | Custom background and sprite artwork |
| `Assets/Fonts/Silkscreen/` | Custom interface fonts |
| `Assets/sound/` | Gameplay music, game-over music, and sound effects |

## Final Project Demonstration

Final_Project_Demo: [INSERT YOUR UNLISTED YOUTUBE VIDEO URL HERE]

The demonstration video presents the completed game, its features, and the technical decisions made during development.

## Development

This project was developed using Python and Pygame, building on the original Alien Invasion starter project.

Original starter code: https://github.com/RedBeard41/alien_Invasion_starter

Final project repository: https://github.com/Jotaro-Joemama/alien-game