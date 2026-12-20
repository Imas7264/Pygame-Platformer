import sys
import pygame
from settings import *

from level.level_data import LEVEL_0, LEVEL_1
from level.level import Level
from level.level_generator import (
    generate_level_random,
    generate_level_path,
    generate_level_network,
    generate_level_arena,
    generate_level_full,
)

from level.container_generator import (
    populate_container,
)

from level.debug import (
    draw_graph_nodes,
    draw_edges,
    draw_edge_ids,
    draw_ellipse,
    draw_ellipses,
    draw_candidate_tiles,
    draw_all_classified_tiles,
    draw_debug_grid,
)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Testing Environment")
        self.clock = pygame.time.Clock()

        # self.level = Level(generate_level_random())
        # self.level = Level(generate_level_path())
        # self.level = Level(generate_level_network())
        # self.level = Level(generate_level_arena())
        # self.level = Level(generate_level_full())

        layout, graph, ellipses = populate_container()
        self.layout = layout
        self.level = Level(layout)
        self.graph = graph
        self.ellipses = ellipses

        # Static Levels
        # self.level = Level(LEVEL_0)
        # self.level = Level(LEVEL_1)

    def run(self):
        while True:

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_n:
                        self.regenerate_level()

            self.screen.fill("black")
            self.level.run()

            # Debugging and testing stuff
            # draw_debug_grid(self.screen, self.layout)
            draw_graph_nodes(self.screen, self.graph)
            draw_edges(self.screen, self.graph)
            # draw_edge_ids(self.screen, self.graph)
            # draw_ellipse(self.screen, center=(400, 300), width=210, height=270)
            # draw_ellipse(
            #     self.screen, center=(400, 300), width=180, height=240, color="white"
            # )
            draw_all_classified_tiles(self.screen, self.ellipses)
            # draw_ellipses(self.screen, self.ellipses)
            self.level.player.draw_trajectory(self.screen)

            pygame.display.update()
            self.clock.tick(FPS)

    def regenerate_level(self):
        layout, graph, ellipses = populate_container()
        self.level = Level(layout)
        self.graph = graph
        self.ellipses = ellipses


if __name__ == "__main__":
    game = Game()
    game.run()
