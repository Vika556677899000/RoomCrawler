import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()

from src.core.game import Game, SCENE_PLAY, SCENE_MODIFIER, SCENE_GAME_OVER, SCENE_SHOP


def main():
    g = Game()

    g._open_shop()
    assert g.scene == SCENE_SHOP
    g.save_data.meta_coins = 999
    g._try_buy(0)
    g._try_buy(1)
    assert g.save_data.level("hp") == 1
    assert g.save_data.level("ammo") == 1

    g._start_new_game()
    pl = g.world.player
    assert pl.max_hp == 120
    assert pl.inventory.current.ammo > 60
    print(f"after upgrades: hp={pl.max_hp}, ammo={pl.inventory.current.ammo}")

    for _ in range(60):
        g._tick(1 / 60.0)

    pl.inventory.current.ammo = 0
    assert pl.using_knife()
    print("knife mode active")

    enemy = next((e for e in g.world.enemies if e.alive), None)
    if enemy:
        pl.x = enemy.x - 30
        pl.y = enemy.y
        pl.aim = (1.0, 0.0)
        before_hp = enemy.hp
        pl.attack(g.world, g.rng)
        print(f"knife hit: enemy hp {before_hp} -> {enemy.hp}")
        assert enemy.hp < before_hp

    pl.sappuku(g.world)
    assert pl.is_dying
    for _ in range(120):
        g._tick(1 / 60.0)
        if g.scene == SCENE_GAME_OVER:
            break
    print(f"after sappuku: scene={g.scene}, alive={pl.alive}")
    assert g.scene == SCENE_GAME_OVER

    pygame.quit()
    print("SMOKE OK")


if __name__ == "__main__":
    main()
