import cv2
import pygame
import pygame.surfarray
import numpy as np
import sys
import os

# Settings
VIDEO_PATH = "eye-h.mp4" #Input video path
COLS = 140
ASCII_CHARS = " .:-=+*#%@"

# Initialize pygame
pygame.init()

font = pygame.font.SysFont("Courier New", 10, bold=True)
CELL_W = font.size("A")[0]
CELL_H = font.get_linesize()

# Open video
cap = cv2.VideoCapture(VIDEO_PATH)

if not cap.isOpened():
    print("Error: Cannot open video!")
    sys.exit()

fps = cap.get(cv2.CAP_PROP_FPS)
if fps <= 0:
    fps = 30

# Read first frame
ret, frame = cap.read()

if not ret:
    print("No frames found!")
    sys.exit()

h, w = frame.shape[:2]
ROWS = int(COLS * h / w * CELL_W / CELL_H)

screen = pygame.display.set_mode((COLS * CELL_W, ROWS * CELL_H))

# Setup output video writer
OUTPUT_DIR = "op"
os.makedirs(OUTPUT_DIR, exist_ok=True)
base_name = os.path.splitext(os.path.basename(VIDEO_PATH))[0]
OUTPUT_PATH = os.path.join(OUTPUT_DIR, f"{base_name}_colour_ascii.mp4")

writer = cv2.VideoWriter(
    OUTPUT_PATH,
    cv2.VideoWriter_fourcc(*"mp4v"),
    fps,
    (COLS * CELL_W, ROWS * CELL_H),
)

if not writer.isOpened():
    print("Error: Cannot create output video!")
    sys.exit()

pygame.display.set_caption("Colour ASCII Video Player")

clock = pygame.time.Clock()
num_chars = len(ASCII_CHARS) - 1

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    if not ret:
        break

    # Resize color frame (BGR -> RGB for Pygame)
    color_small = cv2.resize(frame, (COLS, ROWS))
    color_rgb = cv2.cvtColor(color_small, cv2.COLOR_BGR2RGB)

    # Convert to grayscale for character density mapping
    gray = cv2.cvtColor(color_small, cv2.COLOR_BGR2GRAY)
    gray = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)

    # Render colorful ASCII characters
    screen.fill((0, 0, 0))

    for y in range(ROWS):
        for x in range(COLS):
            brightness = gray[y, x]
            index = int(brightness / 255 * num_chars)
            char = ASCII_CHARS[index]

            if char != " ":
                r, g, b = map(int, color_rgb[y, x])
                text = font.render(char, True, (r, g, b))
                screen.blit(text, (x * CELL_W, y * CELL_H))

    pygame.display.flip()

    # Save current rendered frame to MP4
    frame_to_save = pygame.surfarray.array3d(screen)
    frame_to_save = np.transpose(frame_to_save, (1, 0, 2))
    frame_to_save = cv2.cvtColor(frame_to_save, cv2.COLOR_RGB2BGR)
    writer.write(frame_to_save)

    clock.tick(fps)

    # Read next frame
    ret, frame = cap.read()

cap.release()
writer.release()
pygame.quit()
print(f"Saved colour ASCII video to {OUTPUT_PATH}")