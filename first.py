from pathlib import Path
from random import choice
import pygame

pygame.init()
W, H = 500, 650
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Desert Bike Rush")
clock = pygame.time.Clock()

font_sm = pygame.font.SysFont(None, 24)
font_lg = pygame.font.SysFont(None, 52)

HIGHSCORE_FILE = Path(__file__).with_name("highscore.txt")


def load_highscore() -> int:
    if HIGHSCORE_FILE.exists():
        try:
            return max(0, int(HIGHSCORE_FILE.read_text().strip()))
        except ValueError:
            return 0
    return 0


def save_highscore(value: int) -> None:
    HIGHSCORE_FILE.write_text(str(int(value)))


def draw_cactus(surf: pygame.Surface, x: int, y: int, scale: float) -> None:
    g = (18, 128, 68)
    g_dark = (12, 92, 48)
    w = max(4, int(14 * scale))
    h = max(12, int(68 * scale))
    pygame.draw.rect(surf, g, (x - w // 2, y - h, w, h), border_radius=max(2, w // 3))
    pygame.draw.rect(
        surf, g_dark, (x - w // 2, y - h, max(2, w // 3), h), border_radius=max(2, w // 3)
    )
    arm_w = max(3, int(9 * scale))
    arm_h = max(6, int(24 * scale))
    pygame.draw.rect(
        surf, g, (x - w // 2 - arm_w, y - int(0.72 * h), arm_w, arm_h), border_radius=2
    )
    pygame.draw.rect(
        surf,
        g,
        (x - w // 2 - arm_w, y - int(0.72 * h), arm_w + 3, max(3, int(8 * scale))),
        border_radius=2,
    )
    pygame.draw.rect(
        surf, g, (x + w // 2, y - int(0.58 * h), arm_w, arm_h), border_radius=2
    )
    pygame.draw.rect(
        surf,
        g,
        (x + w // 2 - 3, y - int(0.58 * h), arm_w + 3, max(3, int(8 * scale))),
        border_radius=2,
    )


def draw_bike(surf: pygame.Surface, x: int, y: int) -> None:
    glow = pygame.Surface((90, 28), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (220, 50, 40, 110), (0, 0, 90, 28))
    surf.blit(glow, (x - 45, y + 36))
    pygame.draw.rect(surf, (25, 25, 30), (x - 10, y + 12, 20, 34), border_radius=6)
    pygame.draw.line(surf, (180, 185, 195), (x - 14, y - 6), (x + 14, y - 6), 4)
    pygame.draw.rect(surf, (235, 95, 25), (x - 11, y - 4, 22, 24), border_radius=6)
    pygame.draw.rect(surf, (40, 42, 48), (x - 8, y + 16, 16, 18), border_radius=4)
    pygame.draw.rect(surf, (45, 52, 66), (x - 14, y - 26, 28, 24), border_radius=7)
    pygame.draw.circle(surf, (245, 245, 250), (x, y - 36), 11)
    pygame.draw.rect(surf, (35, 38, 45), (x - 9, y - 39, 18, 7), border_radius=3)


def reset_state() -> dict:
    return {
        "bike_x": W // 2,
        "bike_y": 510,
        "road_scroll": 0.0,
        "score": 0.0,
        "lives": 3,
        "invuln_frames": 0,
        "game_over": False,
        "paused": False,
        "cactuses": [[-1, 0.2], [1, 0.45], [-1, 0.72], [1, 0.92]],
        "obstacles": [
            [choice([-1, 0, 1]), 0.15, False],
            [choice([-1, 0, 1]), 0.65, False],
        ],
    }


highscore = load_highscore()
state = reset_state()
horizon_y = 225
top_w, bot_w = 54, 310

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            if state["score"] > highscore:
                save_highscore(state["score"])
            raise SystemExit
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_p and not state["game_over"]:
                state["paused"] = not state["paused"]
            elif e.key == pygame.K_r and state["game_over"]:
                if state["score"] > highscore:
                    highscore = int(state["score"])
                    save_highscore(highscore)
                state = reset_state()

    keys = pygame.key.get_pressed()

    if not state["paused"] and not state["game_over"]:
        steer = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        state["bike_x"] = max(95, min(W - 95, state["bike_x"] + steer * 6.5))

        boosting = bool(keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w])
        difficulty = 1.0 + min(1.5, state["score"] / 800.0)
        speed_mult = difficulty * (1.45 if boosting else 1.0)

        state["road_scroll"] = (state["road_scroll"] + 0.025 * speed_mult) % 1.0
        state["score"] += (0.25 if boosting else 0.12) * difficulty

        if state["invuln_frames"] > 0:
            state["invuln_frames"] -= 1

        bike_hitbox = pygame.Rect(int(state["bike_x"]) - 14, state["bike_y"] - 22, 28, 56)

        for c in state["cactuses"]:
            c[1] += 0.015 * speed_mult
            if c[1] > 1.05:
                c[1] = 0.05
                c[0] = choice([-1, 1])

        for ob in state["obstacles"]:
            ob[1] += 0.014 * speed_mult
            if ob[1] > 1.05:
                if not ob[2]:
                    state["score"] += 15
                ob[1] = 0.05
                ob[0] = choice([-1, 0, 1])
                ob[2] = False

            d = ob[1] ** 1.5
            oy = horizon_y + (H - horizon_y) * d
            rw = top_w + (bot_w - top_w) * d
            ox = W // 2 + ob[0] * (rw / 3)
            ow = max(8, int(36 * d))
            oh = max(6, int(24 * d))
            ob_rect = pygame.Rect(int(ox - ow // 2), int(oy - oh), ow, oh)

            if (
                not ob[2]
                and state["invuln_frames"] == 0
                and bike_hitbox.colliderect(ob_rect)
            ):
                ob[2] = True
                state["lives"] -= 1
                state["invuln_frames"] = 75  # ~1.25s grace period at 60 FPS
                if state["lives"] <= 0:
                    state["game_over"] = True
                    if state["score"] > highscore:
                        highscore = int(state["score"])
                        save_highscore(highscore)

    # Sky & mountains
    for i in range(horizon_y):
        t = i / horizon_y
        r = int(78 + (228 - 78) * t)
        g = int(52 + (135 - 52) * t)
        b = int(112 + (95 - 112) * t)
        pygame.draw.line(screen, (r, g, b), (0, i), (W, i))

    pygame.draw.circle(screen, (250, 215, 130), (W // 2, horizon_y - 18), 46)
    pygame.draw.polygon(
        screen,
        (95, 48, 86),
        [
            (0, horizon_y),
            (70, horizon_y - 34),
            (155, horizon_y - 14),
            (250, horizon_y - 42),
            (355, horizon_y - 18),
            (440, horizon_y - 36),
            (W, horizon_y),
        ],
    )

    # Desert sand & perspective road
    pygame.draw.rect(screen, (216, 166, 104), (0, horizon_y, W, H - horizon_y))
    road_poly = [
        (W // 2 - top_w // 2, horizon_y),
        (W // 2 + top_w // 2, horizon_y),
        (W // 2 + bot_w // 2, H),
        (W // 2 - bot_w // 2, H),
    ]
    pygame.draw.polygon(screen, (72, 74, 82), road_poly)

    for seg in range(12):
        d1 = ((seg + state["road_scroll"]) / 12) ** 1.5
        d2 = ((seg + 1 + state["road_scroll"]) / 12) ** 1.5
        y1 = horizon_y + (H - horizon_y) * d1
        y2 = horizon_y + (H - horizon_y) * d2
        w1 = top_w + (bot_w - top_w) * d1
        w2 = top_w + (bot_w - top_w) * d2
        col = (210, 45, 45) if seg % 2 == 0 else (245, 245, 245)
        thick1 = max(2, int(8 * d1))
        thick2 = max(2, int(8 * d2))
        pygame.draw.polygon(
            screen,
            col,
            [
                (W // 2 - w1 // 2 - thick1, y1),
                (W // 2 - w1 // 2, y1),
                (W // 2 - w2 // 2, y2),
                (W // 2 - w2 // 2 - thick2, y2),
            ],
        )
        pygame.draw.polygon(
            screen,
            col,
            [
                (W // 2 + w1 // 2, y1),
                (W // 2 + w1 // 2 + thick1, y1),
                (W // 2 + w2 // 2 + thick2, y2),
                (W // 2 + w2 // 2, y2),
            ],
        )

    for seg in range(8):
        d1 = ((seg + state["road_scroll"]) / 8) ** 1.6
        d2 = ((seg + 0.55 + state["road_scroll"]) / 8) ** 1.6
        y1 = horizon_y + (H - horizon_y) * d1
        y2 = horizon_y + (H - horizon_y) * d2
        w1 = top_w + (bot_w - top_w) * d1
        w2 = top_w + (bot_w - top_w) * d2
        lw = max(1, int(4 * d2))
        for lane_offset in (-1 / 6, 1 / 6):
            pygame.draw.line(
                screen,
                (235, 235, 235),
                (W // 2 + w1 * lane_offset, y1),
                (W // 2 + w2 * lane_offset, y2),
                lw,
            )

    for c in state["cactuses"]:
        d = c[1] ** 1.4
        cy = horizon_y + (H - horizon_y) * d
        rw = top_w + (bot_w - top_w) * d
        cx = W // 2 + c[0] * (rw * 0.5 + 22 + 55 * d)
        draw_cactus(screen, int(cx), int(cy), 0.25 + 1.15 * d)

    for ob in state["obstacles"]:
        d = ob[1] ** 1.5
        oy = horizon_y + (H - horizon_y) * d
        rw = top_w + (bot_w - top_w) * d
        ox = W // 2 + ob[0] * (rw / 3)
        ow = max(8, int(36 * d))
        oh = max(6, int(24 * d))
        pygame.draw.rect(
            screen, (120, 120, 130), (int(ox - ow // 2), int(oy - oh), ow, oh), border_radius=3
        )

    if state["invuln_frames"] == 0 or (state["invuln_frames"] // 6) % 2 == 0:
        draw_bike(screen, int(state["bike_x"]), state["bike_y"])

    # HUD
    hud_bg = pygame.Surface((W - 24, 38), pygame.SRCALPHA)
    hud_bg.fill((15, 18, 28, 155))
    screen.blit(hud_bg, (12, 12))
    hud_text = font_sm.render(
        f"Score: {int(state['score'])}   Best: {max(highscore, int(state['score']))}   Lives: {state['lives']}   [Space: Boost | P: Pause]",
        True,
        (250, 250, 252),
    )
    screen.blit(hud_text, (22, 22))

    if state["paused"]:
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        screen.blit(overlay, (0, 0))
        msg = font_lg.render("PAUSED", True, (255, 255, 255))
        sub = font_sm.render("Press P to resume", True, (220, 220, 220))
        screen.blit(msg, msg.get_rect(center=(W // 2, H // 2 - 15)))
        screen.blit(sub, sub.get_rect(center=(W // 2, H // 2 + 25)))

    if state["game_over"]:
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((20, 10, 12, 175))
        screen.blit(overlay, (0, 0))
        msg = font_lg.render("GAME OVER", True, (255, 110, 90))
        sub = font_sm.render(
            f"Final Score: {int(state['score'])} — Press R to play again",
            True,
            (245, 245, 245),
        )
        screen.blit(msg, msg.get_rect(center=(W // 2, H // 2 - 20)))
        screen.blit(sub, sub.get_rect(center=(W // 2, H // 2 + 22)))

    pygame.display.flip()
    clock.tick(60)
