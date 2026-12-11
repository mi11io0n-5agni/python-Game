import pygame
from random import randint, choice

pygame.init()
W, H = 500, 650
screen = pygame.display.set_mode((W, H))
clock = pygame.time.Clock()

bike_x = W // 2
bike_y = 510
road_scroll = 0.0

# Each cactus: [side (-1 left, 1 right), distance (0.0 far -> 1.0 near)]
cactuses = [[-1, 0.2], [1, 0.45], [-1, 0.72], [1, 0.92]]
# Each obstacle on road: [lane (-1, 0, 1), distance (0.0 far -> 1.0 near)]
obstacles = [[choice([-1, 0, 1]), 0.15], [choice([-1, 0, 1]), 0.65]]

def draw_cactus(surf, x, y, scale):
    g = (18, 128, 68)
    g_dark = (12, 92, 48)
    w = max(4, int(14 * scale))
    h = max(12, int(68 * scale))
    pygame.draw.rect(surf, g, (x - w // 2, y - h, w, h), border_radius=max(2, w // 3))
    pygame.draw.rect(surf, g_dark, (x - w // 2, y - h, max(2, w // 3), h), border_radius=max(2, w // 3))
    # Left & right arms
    arm_w = max(3, int(9 * scale))
    arm_h = max(6, int(24 * scale))
    pygame.draw.rect(surf, g, (x - w // 2 - arm_w, y - int(0.72 * h), arm_w, arm_h), border_radius=2)
    pygame.draw.rect(surf, g, (x - w // 2 - arm_w, y - int(0.72 * h), arm_w + 3, max(3, int(8 * scale))), border_radius=2)
    pygame.draw.rect(surf, g, (x + w // 2, y - int(0.58 * h), arm_w, arm_h), border_radius=2)
    pygame.draw.rect(surf, g, (x + w // 2 - 3, y - int(0.58 * h), arm_w + 3, max(3, int(8 * scale))), border_radius=2)

def draw_bike(surf, x, y):
    # Ground glow under bike
    glow = pygame.Surface((90, 28), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (220, 50, 40, 110), (0, 0, 90, 28))
    surf.blit(glow, (x - 45, y + 36))
    # Wheels & front fork
    pygame.draw.rect(surf, (25, 25, 30), (x - 10, y + 12, 20, 34), border_radius=6)
    pygame.draw.line(surf, (180, 185, 195), (x - 14, y - 6), (x + 14, y - 6), 4)
    # Fuel tank & body
    pygame.draw.rect(surf, (235, 95, 25), (x - 11, y - 4, 22, 24), border_radius=6)
    pygame.draw.rect(surf, (40, 42, 48), (x - 8, y + 16, 16, 18), border_radius=4)
    # Rider jacket & helmet
    pygame.draw.rect(surf, (45, 52, 66), (x - 14, y - 26, 28, 24), border_radius=7)
    pygame.draw.circle(surf, (245, 245, 250), (x, y - 36), 11)
    pygame.draw.rect(surf, (35, 38, 45), (x - 9, y - 39, 18, 7), border_radius=3)

horizon_y = 225

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            raise SystemExit

    keys = pygame.key.get_pressed()
    steer = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
    bike_x = max(95, min(W - 95, bike_x + steer * 6))

    road_scroll = (road_scroll + 0.025) % 1.0

    # Sky & sunset gradient bands
    for i in range(horizon_y):
        t = i / horizon_y
        r = int(78 + (228 - 78) * t)
        g = int(52 + (135 - 52) * t)
        b = int(112 + (95 - 112) * t)
        pygame.draw.line(screen, (r, g, b), (0, i), (W, i))

    # Sun & distant mountains
    pygame.draw.circle(screen, (250, 215, 130), (W // 2, horizon_y - 18), 46)
    pygame.draw.polygon(screen, (95, 48, 86), [
        (0, horizon_y), (70, horizon_y - 34), (155, horizon_y - 14),
        (250, horizon_y - 42), (355, horizon_y - 18), (440, horizon_y - 36), (W, horizon_y)
    ])

    # Desert sand ground
    pygame.draw.rect(screen, (216, 166, 104), (0, horizon_y, W, H - horizon_y))

    # Perspective road trapezoid
    top_w, bot_w = 54, 310
    road_poly = [
        (W // 2 - top_w // 2, horizon_y),
        (W // 2 + top_w // 2, horizon_y),
        (W // 2 + bot_w // 2, H),
        (W // 2 - bot_w // 2, H),
    ]
    pygame.draw.polygon(screen, (72, 74, 82), road_poly)

    # Red/white curbstones along road edges
    for seg in range(12):
        d1 = ((seg + road_scroll) / 12) ** 1.5
        d2 = ((seg + 1 + road_scroll) / 12) ** 1.5
        y1 = horizon_y + (H - horizon_y) * d1
        y2 = horizon_y + (H - horizon_y) * d2
        w1 = top_w + (bot_w - top_w) * d1
        w2 = top_w + (bot_w - top_w) * d2
        col = (210, 45, 45) if seg % 2 == 0 else (245, 245, 245)
        thick1 = max(2, int(8 * d1))
        thick2 = max(2, int(8 * d2))
        pygame.draw.polygon(screen, col, [
            (W // 2 - w1 // 2 - thick1, y1), (W // 2 - w1 // 2, y1),
            (W // 2 - w2 // 2, y2), (W // 2 - w2 // 2 - thick2, y2)
        ])
        pygame.draw.polygon(screen, col, [
            (W // 2 + w1 // 2, y1), (W // 2 + w1 // 2 + thick1, y1),
            (W // 2 + w2 // 2 + thick2, y2), (W // 2 + w2 // 2, y2)
        ])

    # Dashed lane dividers
    for seg in range(8):
        d1 = ((seg + road_scroll) / 8) ** 1.6
        d2 = ((seg + 0.55 + road_scroll) / 8) ** 1.6
        y1 = horizon_y + (H - horizon_y) * d1
        y2 = horizon_y + (H - horizon_y) * d2
        w1 = top_w + (bot_w - top_w) * d1
        w2 = top_w + (bot_w - top_w) * d2
        lw = max(1, int(4 * d2))
        for lane_offset in (-1 / 6, 1 / 6):
            pygame.draw.line(
                screen, (235, 235, 235),
                (W // 2 + w1 * lane_offset, y1),
                (W // 2 + w2 * lane_offset, y2),
                lw
            )

    # Update & draw roadside cactuses
    for c in cactuses:
        c[1] += 0.015
        if c[1] > 1.05:
            c[1] = 0.05
            c[0] = choice([-1, 1])
        d = c[1] ** 1.4
        cy = horizon_y + (H - horizon_y) * d
        rw = top_w + (bot_w - top_w) * d
        cx = W // 2 + c[0] * (rw * 0.5 + 22 + 55 * d)
        draw_cactus(screen, int(cx), int(cy), 0.25 + 1.15 * d)

    # Update & draw road obstacles
    for ob in obstacles:
        ob[1] += 0.014
        if ob[1] > 1.05:
            ob[1] = 0.05
            ob[0] = choice([-1, 0, 1])
        d = ob[1] ** 1.5
        oy = horizon_y + (H - horizon_y) * d
        rw = top_w + (bot_w - top_w) * d
        ox = W // 2 + ob[0] * (rw / 3)
        ow = max(8, int(36 * d))
        oh = max(6, int(24 * d))
        pygame.draw.rect(screen, (120, 120, 130), (int(ox - ow // 2), int(oy - oh), ow, oh), border_radius=3)

    draw_bike(screen, int(bike_x), bike_y)
    pygame.display.flip()
    clock.tick(60)
