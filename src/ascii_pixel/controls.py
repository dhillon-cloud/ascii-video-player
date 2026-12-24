import pygame


def controls(paused):
    restart = False
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            return paused, False, False
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                return paused, False, False
            if e.key == pygame.K_SPACE:
                paused = not paused
            if e.key == pygame.K_r:
                restart = True
    return paused, restart, True
