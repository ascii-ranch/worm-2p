import pygame
import random
import sys

pygame.init()

# --- Constants ---
WIDTH, HEIGHT = 800, 620
CELL = 20
COLS = WIDTH // CELL
ROWS = (HEIGHT - 40) // CELL   # 40px HUD bar at top
HUD_H = 40

FPS = 10

BLACK  = (0, 0, 0)
DGRAY  = (25, 25, 25)
GRAY   = (45, 45, 45)
WHITE  = (255, 255, 255)
YELLOW = (255, 220, 0)
RED    = (220, 40, 40)
ORANGE = (255, 140, 0)

P1_HEAD  = (180, 255, 100)
P1_BODY  = (0, 200, 50)
P1_INNER = (0, 140, 30)

P2_HEAD  = (120, 200, 255)
P2_BODY  = (30, 100, 220)
P2_INNER = (20, 60, 160)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Worm — 2 Player")
clock = pygame.time.Clock()

font_big   = pygame.font.SysFont("monospace", 48, bold=True)
font_med   = pygame.font.SysFont("monospace", 26, bold=True)
font_small = pygame.font.SysFont("monospace", 19)


# --- Helpers ---

def cell_rect(col, row):
    return pygame.Rect(col * CELL, HUD_H + row * CELL, CELL, CELL)


def draw_cell(col, row, color, inner=None):
    r = cell_rect(col, row)
    pygame.draw.rect(screen, color, r)
    if inner:
        pygame.draw.rect(screen, inner, r.inflate(-4, -4))


def draw_eyes(col, row, dx, dy, eye_color=BLACK):
    cx = col * CELL + CELL // 2
    cy = HUD_H + row * CELL + CELL // 2
    e1 = (cx + dy * 4 - dx * 2, cy - dx * 4 - dy * 2)
    e2 = (cx - dy * 4 - dx * 2, cy + dx * 4 - dy * 2)
    pygame.draw.circle(screen, eye_color, e1, 3)
    pygame.draw.circle(screen, eye_color, e2, 3)


def draw_grid():
    for x in range(0, WIDTH, CELL):
        pygame.draw.line(screen, GRAY, (x, HUD_H), (x, HEIGHT))
    for y in range(HUD_H, HEIGHT, CELL):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))


def random_food(blocked):
    while True:
        pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if pos not in blocked:
            return pos


def wait_for_key(*keys):
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in keys:
                    return event.key


def show_title(title, lines):
    screen.fill(BLACK)
    t = font_big.render(title, True, YELLOW)
    screen.blit(t, t.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80)))
    for i, (text, color) in enumerate(lines):
        s = font_med.render(text, True, color)
        screen.blit(s, s.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 10 + i * 36)))
    pygame.display.flip()


def deflect(cur_dir, head, body, other_body):
    """Return the best safe direction after a bounce (reverse, then try turns)."""
    rev   = (-cur_dir[0], -cur_dir[1])
    left  = (-cur_dir[1],  cur_dir[0])
    right = ( cur_dir[1], -cur_dir[0])
    for d in (rev, left, right, cur_dir):
        nx, ny = head[0] + d[0], head[1] + d[1]
        if (0 <= nx < COLS and 0 <= ny < ROWS
                and (nx, ny) not in body[1:]
                and (nx, ny) not in other_body):
            return d
    return rev  # last resort — may still die next tick


# --- Game ---

def game_loop():
    # P1 starts on left side heading right
    p1_start = (COLS // 4, ROWS // 2)
    s1 = [p1_start, (p1_start[0]-1, p1_start[1]), (p1_start[0]-2, p1_start[1])]
    d1 = (1, 0)
    nd1 = (1, 0)
    score1 = 0

    # P2 starts on right side heading left
    p2_start = (3 * COLS // 4, ROWS // 2)
    s2 = [p2_start, (p2_start[0]+1, p2_start[1]), (p2_start[0]+2, p2_start[1])]
    d2 = (-1, 0)
    nd2 = (-1, 0)
    score2 = 0

    food = random_food(set(s1) | set(s2))
    speed = FPS

    alive1 = True
    alive2 = True

    # Flash effect when a ram happens  { player: ticks_remaining }
    ram_flash = {1: 0, 2: 0}

    while True:
        clock.tick(speed)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                # P1 — arrow keys
                if   event.key == pygame.K_UP    and d1 != (0,  1): nd1 = (0, -1)
                elif event.key == pygame.K_DOWN  and d1 != (0, -1): nd1 = (0,  1)
                elif event.key == pygame.K_LEFT  and d1 != (1,  0): nd1 = (-1, 0)
                elif event.key == pygame.K_RIGHT and d1 != (-1, 0): nd1 = (1,  0)
                # P2 — WASD
                elif event.key == pygame.K_w and d2 != (0,  1): nd2 = (0, -1)
                elif event.key == pygame.K_s and d2 != (0, -1): nd2 = (0,  1)
                elif event.key == pygame.K_a and d2 != (1,  0): nd2 = (-1, 0)
                elif event.key == pygame.K_d and d2 != (-1, 0): nd2 = (1,  0)
                elif event.key == pygame.K_ESCAPE:
                    return score1, score2, "quit"

        # Tick down flash timers
        for k in ram_flash:
            if ram_flash[k] > 0:
                ram_flash[k] -= 1

        # ---- Collision resolution ----
        # Compute tentative directions & heads
        td1 = nd1
        td2 = nd2
        h1 = (s1[0][0] + td1[0], s1[0][1] + td1[1]) if alive1 else None
        h2 = (s2[0][0] + td2[0], s2[0][1] + td2[1]) if alive2 else None

        if alive1 and alive2:
            p1_hits_p2 = h1 in s2        # P1 head entering P2's space
            p2_hits_p1 = h2 in s1        # P2 head entering P1's space
            head_on    = (h1 == h2)      # simultaneous head-to-head

            if head_on:
                # Both bounce off each other — no movement this tick
                nd1 = deflect(td1, s1[0], s1, s2)
                nd2 = deflect(td2, s2[0], s2, s1)
                ram_flash[1] = 3
                ram_flash[2] = 3
                # Skip movement this tick
                h1 = h2 = None

            elif p1_hits_p2 and not p2_hits_p1:
                # P1 rams P2:  P1 bounces,  P2 gets pushed in P1's direction
                nd1 = deflect(td1, s1[0], s1, s2)
                nd2 = td1          # P2 shoved in the direction P1 was going
                ram_flash[1] = 3
                ram_flash[2] = 3
                h1 = None          # P1 doesn't advance this tick (bounced)
                # h2 will be recalculated below with the new nd2

            elif p2_hits_p1 and not p1_hits_p2:
                # P2 rams P1:  P2 bounces,  P1 gets pushed in P2's direction
                nd2 = deflect(td2, s2[0], s2, s1)
                nd1 = td2          # P1 shoved in the direction P2 was going
                ram_flash[1] = 3
                ram_flash[2] = 3
                h2 = None          # P2 doesn't advance this tick (bounced)

            elif p1_hits_p2 and p2_hits_p1:
                # Both hit each other simultaneously — both bounce
                nd1 = deflect(td1, s1[0], s1, s2)
                nd2 = deflect(td2, s2[0], s2, s1)
                ram_flash[1] = 3
                ram_flash[2] = 3
                h1 = h2 = None

        # Recalculate heads after direction changes
        if alive1 and h1 is None:
            h1 = (s1[0][0] + nd1[0], s1[0][1] + nd1[1])
        if alive2 and h2 is None:
            h2 = (s2[0][0] + nd2[0], s2[0][1] + nd2[1])

        # ---- Apply movement (wall & self collisions are still lethal) ----
        if alive1:
            d1 = nd1
            if not (0 <= h1[0] < COLS and 0 <= h1[1] < ROWS) or h1 in s1[1:]:
                alive1 = False
            else:
                s1.insert(0, h1)
                if h1 == food:
                    score1 += 10
                    food = None
                else:
                    s1.pop()

        if alive2:
            d2 = nd2
            if not (0 <= h2[0] < COLS and 0 <= h2[1] < ROWS) or h2 in s2[1:]:
                alive2 = False
            else:
                s2.insert(0, h2)
                if h2 == food:
                    score2 += 10
                    food = None
                else:
                    s2.pop()

        # Spawn new food
        if food is None:
            food = random_food(set(s1) | set(s2))
            total = score1 + score2
            speed = min(FPS + total // 100, 22)

        # ---- Draw ----
        screen.fill(DGRAY)
        draw_grid()

        # Food
        pygame.draw.rect(screen, RED,
            pygame.Rect(food[0]*CELL+2, HUD_H + food[1]*CELL+2, CELL-4, CELL-4),
            border_radius=4)

        # P1 worm (flash orange on ram)
        p1_flash = ram_flash[1] > 0
        for i, seg in enumerate(s1):
            if p1_flash:
                col = ORANGE if i == 0 else (200, 100, 0)
                inn = (160, 60, 0)
            else:
                col = P1_HEAD if i == 0 else P1_BODY
                inn = P1_INNER
            draw_cell(seg[0], seg[1], col, inn)
        if alive1:
            draw_eyes(s1[0][0], s1[0][1], d1[0], d1[1])

        # P2 worm (flash orange on ram)
        p2_flash = ram_flash[2] > 0
        for i, seg in enumerate(s2):
            if p2_flash:
                col = ORANGE if i == 0 else (200, 100, 0)
                inn = (160, 60, 0)
            else:
                col = P2_HEAD if i == 0 else P2_BODY
                inn = P2_INNER
            draw_cell(seg[0], seg[1], col, inn)
        if alive2:
            draw_eyes(s2[0][0], s2[0][1], d2[0], d2[1])

        # Dim dead worms
        for snake, a in ((s1, alive1), (s2, alive2)):
            if not a:
                for seg in snake:
                    r = cell_rect(seg[0], seg[1])
                    surf = pygame.Surface(r.size, pygame.SRCALPHA)
                    surf.fill((0, 0, 0, 140))
                    screen.blit(surf, r.topleft)

        # HUD bar
        pygame.draw.rect(screen, BLACK, (0, 0, WIDTH, HUD_H))
        p1_label = font_small.render(f"P1 (Arrows): {score1}", True,
                                     P1_HEAD if alive1 else GRAY)
        p2_label = font_small.render(f"P2 (WASD): {score2}", True,
                                     P2_HEAD if alive2 else GRAY)
        spd_label = font_small.render(f"Speed: {speed}", True, WHITE)
        screen.blit(p1_label, (10, 10))
        screen.blit(p2_label, (WIDTH - p2_label.get_width() - 10, 10))
        screen.blit(spd_label, (WIDTH//2 - spd_label.get_width()//2, 10))

        pygame.display.flip()

        if not alive1 or not alive2:
            pygame.time.wait(600)
            return score1, score2, "over"


def main():
    show_title("WORM 2P", [
        ("P1: Arrow Keys    P2: WASD", WHITE),
        ("Ram each other — no death on collision!", ORANGE),
        ("Walls & self-biting still kill", GRAY),
        ("Press SPACE to start", YELLOW),
    ])
    wait_for_key(pygame.K_SPACE)

    wins1 = wins2 = 0

    while True:
        score1, score2, reason = game_loop()

        if reason == "quit":
            pygame.quit(); sys.exit()

        if score1 > score2:
            wins1 += 1
            winner = "P1 WINS!"
            wcolor = P1_HEAD
        elif score2 > score1:
            wins2 += 1
            winner = "P2 WINS!"
            wcolor = P2_HEAD
        else:
            winner = "DRAW!"
            wcolor = YELLOW

        screen.fill(BLACK)
        wt = font_big.render(winner, True, wcolor)
        screen.blit(wt, wt.get_rect(center=(WIDTH//2, HEIGHT//2 - 100)))

        lines = [
            (f"P1: {score1} pts     P2: {score2} pts", WHITE),
            (f"Overall Wins — P1: {wins1}   P2: {wins2}", GRAY),
            ("SPACE to play again   ESC to quit", YELLOW),
        ]
        for i, (text, color) in enumerate(lines):
            s = font_med.render(text, True, color)
            screen.blit(s, s.get_rect(center=(WIDTH//2, HEIGHT//2 - 30 + i*38)))
        pygame.display.flip()

        key = wait_for_key(pygame.K_SPACE, pygame.K_ESCAPE)
        if key == pygame.K_ESCAPE:
            pygame.quit(); sys.exit()


if __name__ == "__main__":
    main()
