import pygame
import random
import math

# 初始化
pygame.init()
W, H = 1200, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("流星雨 — Meteor Shower")
clock = pygame.time.Clock()

BLACK = (0, 0, 0)


class Star:
    """背景星星，带闪烁效果"""

    def __init__(self):
        self.x = random.randint(0, W)
        self.y = random.randint(0, H)
        self.size = random.uniform(0.5, 2.5)
        self.twinkle_speed = random.uniform(0.02, 0.08)
        self.phase = random.uniform(0, 2 * math.pi)

    def draw(self, surface, frame):
        alpha = int(128 + 127 * math.sin(frame * self.twinkle_speed + self.phase))
        # 从白到淡蓝变化
        b = min(255, alpha + 30)
        color = (alpha, alpha, b)
        r = max(0, self.size + 0.3 * math.sin(frame * self.twinkle_speed + self.phase))
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), max(1, int(r)))


class Meteor:
    """流星"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.x = random.randint(0, W)
        self.y = random.randint(-200, -20)
        angle = math.radians(random.randint(20, 50))
        base_speed = random.uniform(6, 14)
        self.vx = base_speed * math.cos(angle)
        self.vy = base_speed * math.sin(angle)
        self.tail_length = random.randint(60, 160)
        self.glow_radius = random.uniform(1.5, 4.0)
        self.alive = True

        color_choice = random.random()
        if color_choice < 0.5:
            self.color = (220, 240, 255)   # 蓝白
        elif color_choice < 0.8:
            self.color = (255, 255, 200)   # 黄白
        else:
            self.color = (255, 220, 255)   # 粉白

        self.trail = []

    def update(self):
        self.trail.append((self.x, self.y))
        if len(self.trail) > self.tail_length // 4:
            self.trail.pop(0)

        self.x += self.vx
        self.y += self.vy
        # 轻微重力加速
        self.vx += 0.02
        self.vy += 0.04

        if self.y > H + 100 or self.x > W + 100 or self.x < -100:
            self.alive = False

    def draw(self, surface):
        if len(self.trail) < 2:
            return

        # 光晕
        glow_surf = pygame.Surface((self.glow_radius * 16, self.glow_radius * 16), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (*self.color, 80),
                           (self.glow_radius * 8, self.glow_radius * 8), self.glow_radius * 8)
        surface.blit(glow_surf, (self.x - self.glow_radius * 8, self.y - self.glow_radius * 8),
                     special_flags=pygame.BLEND_ALPHA_SDL2)

        # 拖尾
        for i in range(1, len(self.trail)):
            progress = i / len(self.trail)
            alpha = int(255 * progress)
            thickness = max(1, int(self.glow_radius * 2.5 * progress))
            color = (
                min(255, int(self.color[0] * progress + (1 - progress) * 20)),
                min(255, int(self.color[1] * progress + (1 - progress) * 20)),
                min(255, int(self.color[2] * progress + (1 - progress) * 40)),
            )
            try:
                pygame.draw.line(surface, color,
                                 (int(self.trail[i - 1][0]), int(self.trail[i - 1][1])),
                                 (int(self.trail[i][0]), int(self.trail[i][1])),
                                 thickness)
            except Exception:
                pass

        # 头部亮点
        head_glow = pygame.Surface((self.glow_radius * 8, self.glow_radius * 8), pygame.SRCALPHA)
        pygame.draw.circle(head_glow, (*self.color, 200),
                           (self.glow_radius * 4, self.glow_radius * 4), self.glow_radius * 4)
        pygame.draw.circle(head_glow, (255, 255, 255, 255),
                           (self.glow_radius * 4, self.glow_radius * 4), self.glow_radius)
        surface.blit(head_glow, (self.x - self.glow_radius * 4, self.y - self.glow_radius * 4),
                     special_flags=pygame.BLEND_ALPHA_SDL2)


def draw_starry_background(surface, stars, frame):
    """星空背景 + 银河光带"""
    surface.fill(BLACK)

    # 银河朦胧光带
    for _ in range(200):
        gx = W // 2 + random.randint(-300, 300)
        gy = random.randint(0, H)
        dist = abs(gy - H // 2.5)
        alpha = max(0, int(15 * (1 - dist / 500)))
        if alpha > 0:
            pygame.draw.circle(surface, (100, 100, 180, alpha), (gx, gy), random.randint(1, 2))

    for star in stars:
        star.draw(surface, frame)


def main():
    stars = [Star() for _ in range(200)]
    meteors = []
    frame = 0
    meteor_spawn_timer = 0
    wave_active = False
    wave_cooldown = 0
    running = True

    font = pygame.font.SysFont("simhei", 20)

    while running:
        frame += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        # ---- 流星生成：波次模式 ----
        if wave_active:
            if meteor_spawn_timer <= 0:
                for _ in range(random.randint(3, 8)):
                    meteors.append(Meteor())
                meteor_spawn_timer = random.randint(5, 15)
            else:
                meteor_spawn_timer -= 1
            wave_cooldown -= 1
            if wave_cooldown <= 0:
                wave_active = False
        else:
            wave_cooldown -= 1
            if wave_cooldown <= 0:
                wave_active = True
                wave_cooldown = random.randint(120, 360)

        # 波次间隙偶尔散落
        if random.random() < 0.03 and not wave_active:
            meteors.append(Meteor())

        # 更新
        for m in meteors[:]:
            m.update()
            if not m.alive:
                meteors.remove(m)

        # 绘制
        draw_starry_background(screen, stars, frame)
        for m in meteors:
            m.draw(screen)

        # 信息
        info = font.render(
            f"可见流星: {len(meteors)}  帧率: {int(clock.get_fps())}",
            True, (150, 150, 150)
        )
        screen.blit(info, (10, 10))
        hint = font.render("按 ESC 退出", True, (100, 100, 100))
        screen.blit(hint, (10, H - 30))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
