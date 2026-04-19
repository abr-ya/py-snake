#!/usr/bin/env python3
"""Classic Snake: Pygame, 3 lives, score, top scores in JSON."""

from __future__ import annotations

import json
import random
import sys
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

import pygame

from sounds import load_sounds

# --- Constants ---
GRID_W, GRID_H = 30, 20
CELL = 24
TOP_BAR = 44
TICK_MS = 110
INITIAL_LIVES = 3
SCORE_PER_FOOD = 10
TOP_N = 10
HIGHSCORES_FILE = Path(__file__).resolve().parent / "highscores.json"

# Colors
COLOR_BG = (18, 18, 24)
COLOR_GRID = (35, 35, 45)
COLOR_SNAKE = (80, 200, 120)
COLOR_HEAD = (120, 255, 160)
COLOR_FOOD = (220, 70, 70)
COLOR_TEXT = (230, 230, 235)
COLOR_DIM = (140, 140, 150)


def _pick_ui_font(size: int) -> pygame.font.Font:
    preferred = (
        "dejavusans",
        "liberationsans",
        "notosans",
        "freesans",
    )
    fonts_lower = {n.lower() for n in pygame.font.get_fonts()}
    for name in preferred:
        if name in fonts_lower:
            return pygame.font.SysFont(name, size)
    return pygame.font.Font(None, size)


def load_highscores(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            return [r for r in data if isinstance(r, dict) and "score" in r]
    except (json.JSONDecodeError, OSError):
        pass
    return []


def save_highscore(path: Path, score: int) -> list[dict]:
    rows = load_highscores(path)
    rows.append(
        {
            "score": int(score),
            "at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        }
    )
    rows.sort(key=lambda r: int(r.get("score", 0)), reverse=True)
    rows = rows[:TOP_N]
    try:
        with path.open("w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
    except OSError:
        pass
    return rows


def opposite(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] == -b[0] and a[1] == -b[1]


def random_food_cell(occupied: set[tuple[int, int]]) -> tuple[int, int]:
    free = []
    for x in range(GRID_W):
        for y in range(GRID_H):
            if (x, y) not in occupied:
                free.append((x, y))
    return random.choice(free)


def reset_snake() -> tuple[deque[tuple[int, int]], tuple[int, int]]:
    mid_y = GRID_H // 2
    start_x = GRID_W // 4
    body = deque(
        (
            (start_x, mid_y),
            (start_x - 1, mid_y),
            (start_x - 2, mid_y),
        )
    )
    direction = (1, 0)
    return body, direction


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Snake")
    width = GRID_W * CELL
    height = TOP_BAR + GRID_H * CELL
    screen = pygame.display.set_mode((width, height))
    clock = pygame.time.Clock()
    font = _pick_ui_font(22)
    font_small = _pick_ui_font(18)
    sound_move, sound_eat, sound_hurt = load_sounds()

    state = "PLAYING"
    score = 0
    lives = INITIAL_LIVES
    snake, direction = reset_snake()
    pending_dir: tuple[int, int] | None = None
    food = random_food_cell(set(snake))
    accumulator = 0.0
    highscores_display: list[dict] = []

    def lose_life() -> None:
        nonlocal lives, snake, direction, pending_dir, food, state, highscores_display
        if sound_hurt is not None:
            sound_hurt.play()
        lives -= 1
        if lives <= 0:
            highscores_display = save_highscore(HIGHSCORES_FILE, score)
            state = "GAME_OVER"
        else:
            snake, direction = reset_snake()
            pending_dir = None
            food = random_food_cell(set(snake))

    running = True
    while running:
        dt = clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if state == "PLAYING":
                    nd: tuple[int, int] | None = None
                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        nd = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        nd = (1, 0)
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        nd = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        nd = (0, 1)
                    if nd is not None and not opposite(nd, direction):
                        pending_dir = nd
                elif state == "GAME_OVER":
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        state = "PLAYING"
                        score = 0
                        lives = INITIAL_LIVES
                        snake, direction = reset_snake()
                        pending_dir = None
                        food = random_food_cell(set(snake))
                        accumulator = 0.0
                    elif event.key == pygame.K_ESCAPE:
                        running = False

        if state == "PLAYING":
            accumulator += dt
            while accumulator >= TICK_MS:
                accumulator -= TICK_MS
                if pending_dir is not None and not opposite(pending_dir, direction):
                    direction = pending_dir
                    pending_dir = None

                head_x, head_y = snake[0]
                dx, dy = direction
                new_head = (head_x + dx, head_y + dy)

                if not (0 <= new_head[0] < GRID_W and 0 <= new_head[1] < GRID_H):
                    lose_life()
                    break
                if new_head in snake:
                    lose_life()
                    break

                snake.appendleft(new_head)
                if new_head == food:
                    score += SCORE_PER_FOOD
                    food = random_food_cell(set(snake))
                    if sound_eat is not None:
                        sound_eat.play()
                else:
                    snake.pop()
                    if sound_move is not None:
                        sound_move.play()

        # Draw
        screen.fill(COLOR_BG)
        # Playfield
        game_top = TOP_BAR
        for gx in range(GRID_W + 1):
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (gx * CELL, game_top),
                (gx * CELL, game_top + GRID_H * CELL),
            )
        for gy in range(GRID_H + 1):
            pygame.draw.line(
                screen,
                COLOR_GRID,
                (0, game_top + gy * CELL),
                (GRID_W * CELL, game_top + gy * CELL),
            )

        fx, fy = food
        pygame.draw.rect(
            screen,
            COLOR_FOOD,
            (fx * CELL + 2, game_top + fy * CELL + 2, CELL - 4, CELL - 4),
            border_radius=4,
        )
        for i, (sx, sy) in enumerate(snake):
            color = COLOR_HEAD if i == 0 else COLOR_SNAKE
            pygame.draw.rect(
                screen,
                color,
                (sx * CELL + 1, game_top + sy * CELL + 1, CELL - 2, CELL - 2),
                border_radius=3,
            )

        hud = font.render(f"Score: {score}    Lives: {lives}", True, COLOR_TEXT)
        screen.blit(hud, (8, 8))

        if state == "GAME_OVER":
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))
            y = 40
            for text in ("Game Over", f"Score: {score}", "High scores:"):
                surf = font.render(text, True, COLOR_TEXT)
                screen.blit(surf, (width // 2 - surf.get_width() // 2, y))
                y += 32
            for i, row in enumerate(highscores_display[:TOP_N], start=1):
                s = int(row.get("score", 0))
                line = f"{i}. {s}"
                surf = font_small.render(line, True, COLOR_DIM)
                screen.blit(surf, (width // 2 - surf.get_width() // 2, y))
                y += 26
            y += 10
            hint = font_small.render(
                "Enter — new game    Esc — quit", True, COLOR_TEXT
            )
            screen.blit(hint, (width // 2 - hint.get_width() // 2, y))

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
