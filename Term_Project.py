import pygame
import sys
import math

pygame.init()
screen = pygame.display.set_mode((900, 700))
clock = pygame.time.Clock()

# SAT
def dot(a,b): return a[0]*b[0] + a[1]*b[1]
def sub(a,b): return (a[0]-b[0], a[1]-b[1])
def perp(v): return (-v[1], v[0])
def magnitude(v): return math.sqrt(v[0]**2 + v[1]**2)

def project_polygon(axis, poly):
    dots = [dot(axis, p) for p in poly]
    return min(dots), max(dots)

def overlap(r1, r2):
    return not (r1[1] < r2[0] or r2[1] < r1[0])

def sat_collision(A, B):
    for poly in (A, B):
        for i in range(len(poly)):
            p1, p2 = poly[i], poly[(i+1) % len(poly)]
            axis = perp(sub(p2, p1))
            L = magnitude(axis)
            if L == 0: continue
            axis = (axis[0]/L, axis[1]/L)

            rA = project_polygon(axis, A)
            rB = project_polygon(axis, B)

            if not overlap(rA, rB):
                return False
    return True

# Convex Polygon 2개
polyA = [(100,100),(200,100),(200,200),(100,200)]
polyB = [(350,200),(450,200),(450,300),(350,300)]
vx, vy = 0, 0

# ---------------- Main Loop ----------------
while True:
    dt = clock.tick(60)/1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]: vx -= 200*dt
    if keys[pygame.K_RIGHT]: vx += 200*dt
    if keys[pygame.K_UP]: vy -= 200*dt
    if keys[pygame.K_DOWN]: vy += 200*dt

    for i in range(len(polyA)):
        polyA[i] = (polyA[i][0] + vx*dt*60, polyA[i][1] + vy*dt*60)

    vx *= 0.9
    vy *= 0.9

    screen.fill((10,10,20))

    # 충돌 여부
    collided = sat_collision(polyA, polyB)
    colA = (255,0,0) if collided else (0,180,255)
    colB = (255,0,0) if collided else (0,255,100)

    pygame.draw.polygon(screen, colA, polyA)
    pygame.draw.polygon(screen, colB, polyB)

    pygame.display.flip()
