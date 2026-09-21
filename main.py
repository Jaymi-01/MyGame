#!/usr/bin/env python3
"""
Pixel Odyssey - 2D Platformer Game
Launch entry point.
"""

from src.game import Game

import utils.transport
import utils.session
def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
