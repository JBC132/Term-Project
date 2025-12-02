import pygame
import sys
import math
import random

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

# Ear Clipping 
def polygon_area(poly):
    area = 0
    for i in range(len(poly)):
        x1,y1 = poly[i]
        x2,y2 = poly[(i+1)%len(poly)]
        area += x1*y2 - x2*y1
    return area/2

def make_ccw(poly):
    return poly if polygon_area(poly)>=0 else list(reversed(poly))

def is_convex(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0]) > 0

def point_in_triangle(pt,a,b,c):
    def s(p1,p2,p3):
        return (p1[0]-p3[0])*(p2[1]-p3[1])-(p2[0]-p3[0])*(p1[1]-p3[1])
    b1 = s(pt,a,b) < 0
    b2 = s(pt,b,c) < 0
    b3 = s(pt,c,a) < 0
    return b1 == b2 == b3

def ear_clipping(poly):
    poly = make_ccw(poly[:])
    tris = []

    while len(poly) > 3:
        found = False
        for i in range(len(poly)):
            prev,curr,nxt = poly[i-1], poly[i], poly[(i+1)%len(poly)]
            if is_convex(prev,curr,nxt):
                ear = True
                for p in poly:
                    if p not in (prev,curr,nxt):
                        if point_in_triangle(p,prev,curr,nxt):
                            ear=False
                            break
                if ear:
                    tris.append([prev,curr,nxt])
                    del poly[i]
                    found=True
                    break
        if not found: break

    if len(poly)==3:
        tris.append(poly)

    return tris

# Convex Polygon 2개
# polyA = [(100,100),(200,100),(200,200),(100,200)]
# polyB = [(350,200),(450,200),(450,300),(350,300)]
# vx, vy = 0, 0

# 테스트용 Concave polygon 
concave_shape = [(0,0),(180,0),(180,40),(100,40),(100,120),(0,120)]
tris = ear_clipping(concave_shape)
colors = [(random.randint(80,255),random.randint(80,255),random.randint(80,255))
          for _ in tris]

while True:
    screen.fill((10,10,20))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

    ox, oy = 300, 200

    # triangulated 결과 시각화
    for poly, c in zip(tris, colors):
        moved = [(p[0]+ox, p[1]+oy) for p in poly]
        pygame.draw.polygon(screen, c, moved)

    pygame.display.flip()
    clock.tick(60)

# while True:
#     dt = clock.tick(60)/1000
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             sys.exit()

#     keys = pygame.key.get_pressed()
#     if keys[pygame.K_LEFT]: vx -= 200*dt
#     if keys[pygame.K_RIGHT]: vx += 200*dt
#     if keys[pygame.K_UP]: vy -= 200*dt
#     if keys[pygame.K_DOWN]: vy += 200*dt

#     for i in range(len(polyA)):
#         polyA[i] = (polyA[i][0] + vx*dt*60, polyA[i][1] + vy*dt*60)

#     vx *= 0.9
#     vy *= 0.9

#     screen.fill((10,10,20))

#     # 충돌 여부
#     collided = sat_collision(polyA, polyB)
#     colA = (255,0,0) if collided else (0,180,255)
#     colB = (255,0,0) if collided else (0,255,100)

#     pygame.draw.polygon(screen, colA, polyA)
#     pygame.draw.polygon(screen, colB, polyB)

#     pygame.display.flip()
