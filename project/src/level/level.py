import pygame
from settings import TILE_SIZE, Z_LAYERS
from sprites.tile import Tile, CollisionTile, BackgroundTile
from sprites.player import Player
from sprites.enemy import Enemy
from sprites.attack import AttackHitbox


class Level:
    def __init__(self, layout):
        self.display_surface = pygame.display.get_surface()

        self.collision_sprites = pygame.sprite.Group()
        self.terrain_sprites = pygame.sprite.LayeredUpdates()
        self.background_sprites = pygame.sprite.LayeredUpdates()

        self.enemies = pygame.sprite.Group()
        self.player = None
        self.attack_sprites = pygame.sprite.Group()
        self.collision_tile_lookup = {}

        self.build_level(layout)

    def build_level(self, layout):
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                x = col_index * TILE_SIZE
                y = row_index * TILE_SIZE

                if cell == "#":
                    tile = CollisionTile((x, y))

                    self.collision_sprites.add(tile)
                    self.collision_tile_lookup[(col_index, row_index)] = tile

                    self.terrain_sprites.add(
                        Tile((x, y), cell), layer=Z_LAYERS["terrain"]
                    )

                elif cell == "G":
                    tile = CollisionTile((x, y))

                    self.collision_sprites.add(tile)
                    self.collision_tile_lookup[(col_index, row_index)] = tile

                    self.terrain_sprites.add(
                        Tile((x, y), cell), layer=Z_LAYERS["terrain"]
                    )

                elif cell == "P":
                    self.player = Player((x, y))

                elif cell == "E":
                    self.enemies.add(Enemy((x, y)))

                elif cell == "M":
                    self.background_sprites.add(
                        BackgroundTile((x, y), "gray"), layer=Z_LAYERS["bg"]
                    )

    def run(self):
        self.background_sprites.draw(self.display_surface)
        self.terrain_sprites.draw(self.display_surface)

        # player
        if self.player:
            # horizontal
            self.player.get_input()
            self.player.move_x()
            self.horizontal_collision()

            # vertical
            self.player.on_ground = False
            self.player.apply_gravity()
            self.vertical_collision()

            # trajectory
            if self.player.record_trajectory:
                self.player.trajectory.append(self.player.rect.center)

                if self.player.on_ground:
                    self.player.record_trajectory = False

            self.player.update_attack()
            self.handle_player_attack()
            self.display_surface.blit(self.player.image, self.player.rect)

        # enemies
        for enemy in self.enemies:
            # edge detection and turning
            if enemy.on_ground and not self.enemy_has_ground_ahead(enemy):
                enemy.direction.x *= -1

            # horizontal
            enemy.move()
            self.enemy_horizontal_collision(enemy)

            # vertical
            enemy.on_ground = False
            enemy.apply_gravity()
            self.enemy_vertical_collision(enemy)

        # player hits enemy
        for hitbox in self.attack_sprites:
            for enemy in self.enemies:
                if hitbox.rect.colliderect(enemy.rect):
                    print("Enemy hit!!!")
                    hitbox.kill()
                    break

        self.attack_sprites.update()
        self.attack_sprites.draw(self.display_surface)

        self.enemies.draw(self.display_surface)

    def get_collision_tiles(self, rect):
        min_x = rect.left // TILE_SIZE
        max_x = (rect.right - 1) // TILE_SIZE

        min_y = rect.top // TILE_SIZE
        max_y = (rect.bottom - 1) // TILE_SIZE

        tiles = []

        for tile_y in range(min_y, max_y + 1):
            for tile_x in range(min_x, max_x + 1):

                tile = self.collision_tile_lookup.get((tile_x, tile_y))

                if tile:
                    tiles.append(tile)

        return tiles

    def vertical_collision(self):
        player = self.player

        for tile in self.get_collision_tiles(player.rect):
            if tile.rect.colliderect(player.rect):

                # landing
                if player.direction.y > 0:
                    player.rect.bottom = tile.rect.top
                    player.direction.y = 0
                    player.on_ground = True

                # hitting ceiling
                elif player.direction.y < 0:
                    player.rect.top = tile.rect.bottom
                    player.direction.y = 0

    # def vertical_collision(self):
    #     player = self.player

    #     for tile in self.collision_sprites:
    #         if tile.rect.colliderect(player.rect):

    #             # landing
    #             if player.direction.y > 0:
    #                 player.rect.bottom = tile.rect.top
    #                 player.direction.y = 0
    #                 self.player.on_ground = True

    #             # hitting ceiling
    #             elif player.direction.y < 0:
    #                 player.rect.top = tile.rect.bottom
    #                 player.direction.y = 0

    def horizontal_collision(self):
        player = self.player

        for tile in self.get_collision_tiles(player.rect):
            if tile.rect.colliderect(player.rect):

                # moving right
                if player.direction.x > 0:
                    player.rect.right = tile.rect.left

                # moving left
                elif player.direction.x < 0:
                    player.rect.left = tile.rect.right

    def enemy_horizontal_collision(self, enemy):
        for tile in self.get_collision_tiles(enemy.rect):
            if tile.rect.colliderect(enemy.rect):

                # wall on right
                if enemy.direction.x > 0:
                    enemy.rect.right = tile.rect.left
                    enemy.direction.x *= -1

                # wall on left
                elif enemy.direction.x < 0:
                    enemy.rect.left = tile.rect.right
                    enemy.direction.x *= -1

    def enemy_vertical_collision(self, enemy):
        for tile in self.get_collision_tiles(enemy.rect):
            if tile.rect.colliderect(enemy.rect):

                # landing
                if enemy.direction.y > 0:
                    enemy.rect.bottom = tile.rect.top
                    enemy.direction.y = 0
                    enemy.on_ground = True

    def enemy_has_ground_ahead(self, enemy):
        check_x, check_y = enemy.get_ahead_position()

        tile_x = check_x // TILE_SIZE
        tile_y = check_y // TILE_SIZE

        return (tile_x, tile_y) in self.collision_tile_lookup

    def handle_player_attack(self):
        player = self.player

        if player.attacking:
            pos, size = player.create_attack_hitbox()
            hitbox = AttackHitbox(pos, size)
            self.attack_sprites.add(hitbox)
            player.attacking = False
