# -*- coding: utf-8 -*-
import pygame
import random
import sys

WIDTH = 640
HEIGHT = 480

BG_TOP = (235, 235, 255)     # 上：うすいラベンダー
BG_BOTTOM = (255, 230, 240)  # 下：うすいピンク
PANEL_COLOR = (255, 255, 255)
PANEL_BORDER = (230, 220, 240)
TEXT_COLOR = (60, 60, 100)

FPS = 60

WORD_LIST = [
    "りんご",
    "みかん",
    "いちご",
    "ぶどう",
    "もも",
]

HIRAGANA_POOL = list("あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわん")


class FallingLetter:
    def __init__(self, char, font_letter):
        self.char = char
        self.font = font_letter
        self.surface = self.font.render(self.char, True, TEXT_COLOR)
        self.rect = self.surface.get_rect()
        self.rect.x = random.randint(25, WIDTH - 25)
        self.rect.y = -50
        self.speed = random.uniform(3.5, 6.5)

    def update(self):
        self.rect.y += self.speed

    def off_screen(self):
        return self.rect.y > HEIGHT

    def draw(self, screen):
        screen.blit(self.surface, self.rect)


def create_new_word():
    return random.choice(WORD_LIST)


def progress_text(word, index):
    result = []
    for i, ch in enumerate(word):
        if i < index:
            result.append(ch)
        else:
            result.append("_")
    return " ".join(result)


def create_gradient_background():
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t)
        g = int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t)
        b = int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t)
        pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))
    # ぼんやりした丸を少し足して豪華感
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for _ in range(6):
        x = random.randint(0, WIDTH)
        y = random.randint(120, HEIGHT)
        radius = random.randint(40, 90)
        color = (255, 255, 255, 35)
        pygame.draw.circle(glow, color, (x, y), radius)
    bg.blit(glow, (0, 0))
    return bg


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("ことばクリック")

    clock = pygame.time.Clock()

    # 文字サイズ小さめに調整
    font_title = pygame.font.SysFont("meiryo", 26)            # お題や進捗
    font_small = pygame.font.SysFont("meiryo", 18)            # 説明など
    font_message = pygame.font.SysFont("meiryo", 28)          # 中央メッセージ
    font_letter = pygame.font.SysFont("meiryo", 32, bold=True)  # 落ちてくる文字

    bg_surface = create_gradient_background()

    state = "PLAY"            # PLAY / GAMEOVER / ALL_CLEAR
    stage = 1                 # 1〜3問目
    max_stage = 3

    target = create_new_word()
    index = 0
    lives = 3

    letters = []
    spawn_timer = 0
    spawn_interval = 300
    must_timer = 0
    must_interval = 900

    message = ""
    msg_timer = 0
    msg_duration = 1000

    running = True
    while running:
        dt = clock.tick(FPS)
        spawn_timer += dt
        must_timer += dt

        if msg_timer > 0:
            msg_timer -= dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if state in ("GAMEOVER", "ALL_CLEAR") and event.key == pygame.K_r:
                    state = "PLAY"
                    stage = 1
                    target = create_new_word()
                    index = 0
                    lives = 3
                    letters = []
                    spawn_timer = 0
                    must_timer = 0
                    message = ""
                    msg_timer = 0

            if state == "PLAY" and event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                clicked = None
                for lt in letters:
                    if lt.rect.collidepoint(mx, my):
                        clicked = lt
                        break

                if clicked:
                    letters.remove(clicked)
                    # 正解文字を順番どおり押したか
                    if index < len(target) and clicked.char == target[index]:
                        index += 1
                        message = "ナイス！"
                        msg_timer = msg_duration

                        # そのお題を全部そろえた
                        if index >= len(target):
                            if stage < max_stage:
                                # 次のステージへ
                                stage += 1
                                target = create_new_word()
                                index = 0
                                letters = []
                                spawn_timer = 0
                                must_timer = 0
                                message = f"{stage - 1}もんめクリア！"
                                msg_timer = msg_duration
                            else:
                                # 3問全部クリア
                                state = "ALL_CLEAR"
                                message = "3もんクリア！"
                                msg_timer = 0
                    else:
                        lives -= 1
                        message = "まちがい…"
                        msg_timer = msg_duration
                        if lives <= 0:
                            state = "GAMEOVER"
                            message = "ゲームオーバー"
                            msg_timer = 0

        if state == "PLAY":
            # 間違い文字は少なめに出す
            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                wrong_count = random.randint(1, 2)
                for _ in range(wrong_count):
                    letters.append(FallingLetter(random.choice(HIRAGANA_POOL), font_letter))

            # 必ず時々「次の正解文字」も落とす
            if index < len(target) and must_timer >= must_interval:
                must_timer = 0
                letters.append(FallingLetter(target[index], font_letter))

            for lt in letters:
                lt.update()

            letters = [l for l in letters if not lt.off_screen()]

        # ---------------- 描画 ----------------
        screen.blit(bg_surface, (0, 0))

        # 上部パネル
        panel_rect = pygame.Rect(10, 10, WIDTH - 20, 100)
        pygame.draw.rect(screen, PANEL_COLOR, panel_rect, border_radius=18)
        pygame.draw.rect(screen, PANEL_BORDER, panel_rect, 2, border_radius=18)

        # ステージ表示
        stage_text = font_small.render(f"{stage} / {max_stage} もんめ", True, TEXT_COLOR)
        screen.blit(stage_text, (panel_rect.x + 16, panel_rect.y + 8))

        # お題
        t = font_title.render(f"おだい：{target}", True, TEXT_COLOR)
        screen.blit(t, (panel_rect.x + 16, panel_rect.y + 34))

        # 進捗
        p = progress_text(target, index)
        p_surf = font_title.render(p, True, TEXT_COLOR)
        screen.blit(p_surf, (panel_rect.x + 16, panel_rect.y + 64))

        # つぎの文字
        if index < len(target):
            n = font_small.render(f"つぎ：{target[index]}", True, TEXT_COLOR)
        else:
            n = font_small.render("つぎ：ー", True, TEXT_COLOR)
        screen.blit(n, (panel_rect.right - 150, panel_rect.y + 20))

        # ライフ
        life_t = font_small.render(f"ミスできる回数：{lives}", True, TEXT_COLOR)
        screen.blit(life_t, (panel_rect.right - 210, panel_rect.y + 55))

        # 中央メッセージ
        if msg_timer > 0 and message:
            msg_surf = font_message.render(message, True, (200, 80, 140))
            screen.blit(msg_surf, msg_surf.get_rect(center=(WIDTH // 2, 150)))

        # 文字たち
        for lt in letters:
            lt.draw(screen)

        # 結果表示
        if state == "ALL_CLEAR":
            txt = font_message.render("3もんクリア！ Rキーでもういちど", True, (80, 160, 120))
            screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
        elif state == "GAMEOVER":
            txt = font_message.render("ゲームオーバー Rキーでもういちど", True, (200, 80, 80))
            screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
