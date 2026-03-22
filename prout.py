import taichi as ti
import numpy as np
import random
import math

ti.init(arch=ti.gpu)

res = (700, 700)

img = np.zeros((res[1], res[0], 3), dtype=np.float32)

MAX_BALLS = 2000

balls_x = ti.field(dtype=ti.f32, shape=MAX_BALLS)
balls_y = ti.field(dtype=ti.f32, shape=MAX_BALLS)
balls_z = ti.field(dtype=ti.f32, shape=MAX_BALLS)
balls_r = ti.field(dtype=ti.f32, shape=MAX_BALLS)
num_balls = ti.field(dtype=ti.i32, shape=())

img_field = ti.Vector.field(3, dtype=ti.f32, shape=(res[0], res[1]))


@ti.func
def metaball_field(px: float, py: float, pz: float) -> float:
    total = 0.0
    n = num_balls[None]
    for i in range(n):
        dx = px - balls_x[i]
        dy = py - balls_y[i]
        dz = pz - balls_z[i]
        dist2 = dx*dx + dy*dy + dz*dz + 0.0001
        r = balls_r[i]
        total += (r * r) / dist2
    return total


@ti.func
def metaball_normal(px: float, py: float, pz: float):
    eps = 0.003
    nx = metaball_field(px + eps, py, pz) - metaball_field(px - eps, py, pz)
    ny = metaball_field(px, py + eps, pz) - metaball_field(px, py - eps, pz)
    nz = metaball_field(px, py, pz + eps) - metaball_field(px, py, pz - eps)
    l = ti.sqrt(nx*nx + ny*ny + nz*nz) + 0.0001
    return nx/l, ny/l, nz/l


@ti.kernel
def render():
    for screen_x, screen_y in img_field:
        ux = screen_x / res[0]
        uy = screen_y / res[1]

        ox = 0.5 + (ux - 0.5) * 0.25
        oy = 0.5 + (uy - 0.5) * 0.25
        oz = 2.2

        rx = (ux - 0.5) * 0.2
        ry = (uy - 0.5) * 0.2
        rz = -1.0
        rl = ti.sqrt(rx*rx + ry*ry + rz*rz)
        rx /= rl; ry /= rl; rz /= rl

        hit = False
        hit_x = 0.0
        hit_y = 0.0
        hit_z = 0.0

        t = 0.0
        for _step in range(250):
            px = ox + rx * t
            py = oy + ry * t
            pz = oz + rz * t

            if pz < -0.2 or t > 5.0:
                break

            fval = metaball_field(px, py, pz)
            if fval > 1.0:
                hit = True
                hit_x = px
                hit_y = py
                hit_z = pz
                break

            step_size = 0.003
            if fval < 0.05:
                step_size = 0.03
            elif fval < 0.2:
                step_size = 0.015
            elif fval < 0.6:
                step_size = 0.007

            t += step_size

        if hit:
            nx, ny, nz = metaball_normal(hit_x, hit_y, hit_z)

            lx = 0.5; ly = 0.7; lz = 0.8
            ll = ti.sqrt(lx*lx + ly*ly + lz*lz)
            lx /= ll; ly /= ll; lz /= ll
            diffuse = ti.max(0.0, nx*lx + ny*ly + nz*lz)

            l2x = -0.5; l2y = -0.4; l2z = 0.3
            l2l = ti.sqrt(l2x*l2x + l2y*l2y + l2z*l2z)
            l2x /= l2l; l2y /= l2l; l2z /= l2l
            fill = ti.max(0.0, nx*l2x + ny*l2y + nz*l2z) * 0.2

            vx = -rx; vy = -ry; vz = -rz
            hx = lx + vx; hy = ly + vy; hz = lz + vz
            hl = ti.sqrt(hx*hx + hy*hy + hz*hz) + 0.0001
            hx /= hl; hy /= hl; hz /= hl
            spec = ti.max(0.0, nx*hx + ny*hy + nz*hz) ** 48

            view_dot = ti.abs(nx * (-rx) + ny * (-ry) + nz * (-rz))
            fresnel = (1.0 - view_dot) ** 3 * 0.6

            ambient = 0.10
            lighting = ambient + diffuse * 0.8 + fill

            r = 1.0 * lighting + spec * 1.0 + fresnel * 0.9
            g = 0.38 * lighting + spec * 0.7 + fresnel * 0.3
            b = 0.02 * lighting + spec * 0.5 + fresnel * 0.1

            depth_fade = 1.0 - (hit_z - 0.1) * 0.25
            r *= depth_fade; g *= depth_fade; b *= depth_fade

            img_field[screen_x, screen_y] = ti.Vector([ti.min(1.0, r), ti.min(1.0, g), ti.min(1.0, b)])

        else:
            bg = 0.03 + uy * 0.03
            img_field[screen_x, screen_y] = ti.Vector([bg * 0.5, bg * 0.35, bg * 0.8])


def upload_balls():
    n = min(len(blob_centers), MAX_BALLS)
    num_balls[None] = n
    for i in range(n):
        balls_x[i] = blob_centers[i][0]
        balls_y[i] = blob_centers[i][1]
        balls_z[i] = blob_centers[i][2]
        balls_r[i] = blob_centers[i][3]


blob_centers = [[0.5, 0.5, 0.5, 0.012]]  # rayon de depart tres petit
frontier = [0]
cities = []
obstacles = []


def ball_too_close(bx, by, bz, br):
    for b in blob_centers:
        dx = bx - b[0]; dy = by - b[1]; dz = bz - b[2]
        if dx*dx + dy*dy + dz*dz < (br * 0.45)**2:
            return True
    return False


def step(speed):
    for _ in range(int(speed)):
        if not frontier:
            break

        if len(blob_centers) >= MAX_BALLS - 1:
            idx = random.randrange(len(blob_centers))
            if blob_centers[idx][3] < 0.02:
                blob_centers[idx][3] += 0.0001
            continue

        ridx = random.randrange(len(frontier))
        ball_idx = frontier[ridx]
        bx, by, bz, br = blob_centers[ball_idx]

        theta = random.uniform(0, 2 * math.pi)
        phi = random.uniform(0, math.pi)
        dx = math.sin(phi) * math.cos(theta)
        dy = math.sin(phi) * math.sin(theta)
        dz = math.cos(phi)

        new_r = random.uniform(0.006, 0.014)  # metaballs tres petites
        overlap = random.uniform(0.35, 0.65)
        dist = br + new_r * overlap
        nx = bx + dx * dist
        ny = by + dy * dist
        nz = bz + dz * dist

        if nx < 0.04 or nx > 0.96 or ny < 0.04 or ny > 0.96 or nz < 0.04 or nz > 0.96:
            continue
        if ball_too_close(nx, ny, nz, new_r):
            continue

        new_idx = len(blob_centers)
        blob_centers.append([nx, ny, nz, new_r])
        frontier.append(new_idx)

        if random.random() < 0.12:
            frontier.pop(ridx)

    upload_balls()
    render()

    global img
    img_np = img_field.to_numpy()
    img = np.transpose(img_np, (1, 0, 2))


def reset():
    global blob_centers, frontier, cities, obstacles, img
    blob_centers.clear()
    frontier.clear()
    cities.clear()
    obstacles.clear()
    blob_centers.append([0.5, 0.5, 0.5, 0.012])
    frontier.append(0)
    upload_balls()
    render()
    img_np = img_field.to_numpy()
    img = np.transpose(img_np, (1, 0, 2))


# init
num_balls[None] = 0
upload_balls()
render()
img_np = img_field.to_numpy()
img = np.transpose(img_np, (1, 0, 2))