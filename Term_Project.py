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
# concave_shape = [(0,0),(180,0),(180,40),(100,40),(100,120),(0,120)]
# tris = ear_clipping(concave_shape)
# colors = [(random.randint(80,255),random.randint(80,255),random.randint(80,255))
#           for _ in tris]

# Player Concave Shapes (Q/W/E/R/T/Y)
def concave_player_shapes():
    return {
        "Q": [ (0,0),(120,0),(120,40),(60,40),(60,120),(0,120) ],
        "W": [ (0,0),(160,0),(160,40),(40,40),(40,80),(160,80),(160,120),(0,120) ],
        "E": [ (0,0),(140,0),(140,60),(80,60),(80,140),(0,140) ],
        "R": [ (0,0),(180,0),(180,40),(120,40),(120,80),(180,80),(180,140),(0,140) ],
        "T": [ (0,0),(200,0),(200,40),(120,40),(120,80),(200,80),(200,120),(0,120) ],
        "Y": [ (0,0),(160,0),(160,40),(80,40),(80,80),(160,80),(160,120),(80,120),(80,160),(0,160) ]
    }

# Player Object
class PlayerObject:
    def __init__(self, polys, pos):
        self.polys = polys
        self.x, self.y = pos
        self.vx = 0
        self.vy = 0

    def update(self, dt):
        keys = pygame.key.get_pressed()
        acc = 50

        if keys[pygame.K_LEFT]:  self.vx -= acc * dt
        if keys[pygame.K_RIGHT]: self.vx += acc * dt
        if keys[pygame.K_UP]:    self.vy -= acc * dt
        if keys[pygame.K_DOWN]:  self.vy += acc * dt

        self.vx *= 0.90
        self.vy *= 0.90

        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60

        # 화면 밖으로 안 나가게 클램프
        world_polys = self.world_polys()
        all_pts = [p for poly in world_polys for p in poly]

        min_x = min(p[0] for p in all_pts)
        max_x = max(p[0] for p in all_pts)
        min_y = min(p[1] for p in all_pts)
        max_y = max(p[1] for p in all_pts)

        if min_x < 0: self.x += (0 - min_x)
        if max_x > 900: self.x -= (max_x - 900)
        if min_y < 0: self.y += (0 - min_y)
        if max_y > 700: self.y -= (max_y - 700)

    def world_polys(self):
        return [[(p[0]+self.x, p[1]+self.y) for p in poly] for poly in self.polys]
    

# Background Concave Shapes (1~5)
def get_bg_shape(n):
    if n == 1:
        return [(0,0),(300,0),(300,70),(120,70),(120,250),(0,250)]
    if n == 2:
        return [(0,0),(300,0),(300,40),(200,40),(200,200),(100,200),(100,40),(0,40)]
    if n == 3:
        return [(0,0),(200,0),(200,80),(120,80),(120,200),(200,200),(200,280),(0,280)]
    if n == 4:
        return [(0,100),(80,80),(100,0),(120,80),(200,100),(140,120),(160,200),
                (100,150),(40,200),(60,120)]
    if n == 5:
        return [(0,0),(200,0),(200,50),(50,50),(50,120),(200,120),(200,170),(0,170)]
    
# Initialize objects
current_bg = 1
concave = get_bg_shape(current_bg)
parts = ear_clipping(concave)
colors = [(random.randint(50,255),random.randint(50,255),random.randint(50,255)) for _ in parts]
BG_X, BG_Y = 380, 220

shape_dict = concave_player_shapes()
current_player_shape = "Q"
player_parts = ear_clipping(shape_dict[current_player_shape])
player = PlayerObject(player_parts, (150,150))

player_colors = [(random.randint(80,255),random.randint(80,255),random.randint(80,255)) 
                 for _ in player_parts]

while True:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

        if event.type == pygame.KEYDOWN:

            # 배경 concave (1~5)
            if event.key == pygame.K_1: current_bg = 1
            if event.key == pygame.K_2: current_bg = 2
            if event.key == pygame.K_3: current_bg = 3
            if event.key == pygame.K_4: current_bg = 4
            if event.key == pygame.K_5: current_bg = 5

            if event.key in (pygame.K_1,pygame.K_2,pygame.K_3,pygame.K_4,pygame.K_5):
                concave = get_bg_shape(current_bg)
                parts = ear_clipping(concave)
                colors = [(random.randint(50,255),random.randint(50,255),random.randint(50,255)) for _ in parts]

            # 플레이어 concave (QWERTY)
            if event.key in (pygame.K_q, pygame.K_w, pygame.K_e, pygame.K_r, pygame.K_t, pygame.K_y):
                keymap = {
                    pygame.K_q:"Q",
                    pygame.K_w:"W",
                    pygame.K_e:"E",
                    pygame.K_r:"R",
                    pygame.K_t:"T",
                    pygame.K_y:"Y"
                }
                current_player_shape = keymap[event.key]
                player_parts = ear_clipping(shape_dict[current_player_shape])
                player = PlayerObject(player_parts, (player.x, player.y))
                player_colors = [(random.randint(80,255),random.randint(80,255),random.randint(80,255)) 
                                 for _ in player_parts]

    # update player
    player.update(dt)

    screen.fill((15,15,15))

    # Draw background
    world_bg_polys = []
    for poly, c in zip(parts, colors):
        moved = [(p[0]+BG_X, p[1]+BG_Y) for p in poly]
        world_bg_polys.append(moved)
        pygame.draw.polygon(screen, c, moved)

    # Draw player (each part different color)
    player_world = player.world_polys()
    for poly, c in zip(player_world, player_colors):
        pygame.draw.polygon(screen, c, poly)

    # Collision highlight (both sides)
    for bg in world_bg_polys:
        for i, pp in enumerate(player_world):
            if sat_collision(pp, bg):
                pygame.draw.polygon(screen, (255,0,0), bg)
                pygame.draw.polygon(screen, (255,0,0), pp)

    pygame.display.flip()


# while True:
#     screen.fill((10,10,20))
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             sys.exit()

#     ox, oy = 300, 200

#     # triangulated 결과 시각화
#     for poly, c in zip(tris, colors):
#         moved = [(p[0]+ox, p[1]+oy) for p in poly]
#         pygame.draw.polygon(screen, c, moved)

#     pygame.display.flip()
#     clock.tick(60)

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
