import pygame
import random
import sys
import csv
import matplotlib.pyplot as plt

# ---------------- CONFIG ----------------
WIDTH, HEIGHT = 600, 400
BLOCK = 20
FPS = 10
MAX_SCORE = 10
MEMORY_PER_SCORE_MB = 10
LOG_FILE = "memory_log.csv"
# ----------------------------------------

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("ARC Snake Game Demo")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)

snake = [(100, 100)]
direction = (BLOCK, 0)

food = (
    random.randrange(0, WIDTH, BLOCK),
    random.randrange(0, HEIGHT, BLOCK)
)

score = 0
paused = False
memory_blocks = []

# Initialize CSV log
with open(LOG_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Score", "Memory_MB"])

def allocate_memory(score):
    while len(memory_blocks) < score:
        memory_blocks.append(bytearray(MEMORY_PER_SCORE_MB * 1024 * 1024))
        print(f"[GAME] Allocated {len(memory_blocks) * MEMORY_PER_SCORE_MB} MB")

def get_memory_usage_mb():
    with open("/proc/self/status", "r") as f:
        for line in f:
            if line.startswith("VmRSS"):
                return int(line.split()[1]) // 1024
    return 0

def log_memory(score, memory):
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([score, memory])

def draw_text(text, x, y):
    img = font.render(text, True, (255, 255, 255))
    screen.blit(img, (x, y))

# ---------------- GAME LOOP ----------------
running = True
while running:
    clock.tick(FPS)
    screen.fill((0, 0, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_p:
                paused = not paused
            if not paused:
                if event.key == pygame.K_UP:
                    direction = (0, -BLOCK)
                elif event.key == pygame.K_DOWN:
                    direction = (0, BLOCK)
                elif event.key == pygame.K_LEFT:
                    direction = (-BLOCK, 0)
                elif event.key == pygame.K_RIGHT:
                    direction = (BLOCK, 0)

    if paused:
        draw_text("PAUSED (Press P to Resume)", 150, 180)
        pygame.display.flip()
        continue

    head_x, head_y = snake[0]
    new_head = (head_x + direction[0], head_y + direction[1])

    if (
        new_head[0] < 0 or new_head[0] >= WIDTH or
        new_head[1] < 0 or new_head[1] >= HEIGHT
    ):
        break

    snake.insert(0, new_head)

    if new_head == food:
        score += 1
        allocate_memory(score)

        mem_used = get_memory_usage_mb()
        log_memory(score, mem_used)

        print(f"[GAME] Score: {score} | Memory Used: {mem_used} MB")

        if score >= MAX_SCORE:
            print("[GAME] Demo complete")
            running = False
            continue

        food = (
            random.randrange(0, WIDTH, BLOCK),
            random.randrange(0, HEIGHT, BLOCK)
        )
    else:
        snake.pop()

    pygame.draw.rect(screen, (255, 0, 0), (*food, BLOCK, BLOCK))
    for part in snake:
        pygame.draw.rect(screen, (0, 255, 0), (*part, BLOCK, BLOCK))

    draw_text(f"Score: {score}/{MAX_SCORE}", 10, 10)
    draw_text(f"Allocated: {score * MEMORY_PER_SCORE_MB} MB", 10, 40)
    draw_text(f"Game Memory: {get_memory_usage_mb()} MB", 10, 70)
    draw_text("Press P to Pause", 400, 10)

    pygame.display.flip()

pygame.quit()

# ---------------- GRAPH GENERATION ----------------
scores = []
memory = []

with open(LOG_FILE, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        scores.append(int(row["Score"]))
        memory.append(int(row["Memory_MB"]))

plt.plot(scores, memory, marker="o")
plt.xlabel("Score (Workload)")
plt.ylabel("Memory Used (MB)")
plt.title("Memory Usage vs Workload")
plt.grid(True)
plt.show()
