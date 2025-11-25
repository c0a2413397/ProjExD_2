import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP:    (0, -5),
    pg.K_DOWN:  (0, +5),
    pg.K_LEFT:  (-5, 0),
    pg.K_RIGHT: (+5, 0)
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    rct: こうかとん or 爆弾のRect
    戻り値: 判定結果タプル(横方向, 縦方向)
    画面内: True / 画面外: False
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right:  # 横方向のはみ出しチェック
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom:  # 縦方向のはみ出しチェック
        tate = False
    return yoko, tate


def game_over(screen: pg.Surface) -> None:
    """
    引数: screen (スクリーンのSurface)
    ゲームオーバーを画面に表示する関数
    戻り値: なし(表示のみ)
    blackback: 黒い背景
    text: "Game Over"のテキスト
    kk_img: こうかとんの画像
    """
    blackback = pg.Surface((WIDTH, HEIGHT))
    blackback.fill((0, 0, 0))  # 黒色で塗りつぶし
    blackback.set_alpha(255)  # 透明度設定
    text = pg.font.Font(None, 80).render("Game Over", True, (255, 255, 255))  # 白色のテキストを作成
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    kk_img = pg.image.load("fig/8.png")  # こうかとんの画像を取得
    kk_img_rect = kk_img.get_rect(center=(WIDTH // 2 + 200, HEIGHT // 2))
    kk_img_rect2 = kk_img.get_rect(center=(WIDTH // 2 - 200, HEIGHT // 2))
    blackback.blit(text, text_rect)
    blackback.blit(kk_img, kk_img_rect)
    blackback.blit(kk_img, kk_img_rect2)
    screen.blit(blackback, (0, 0))  # 黒い背景で上書き
    pg.display.update()
    time.sleep(5)  # 5秒待機


def init_bb_imags() -> tuple[list[pg.Surface], list[int]]:
    """
    爆弾の加速度と画像リストを初期化する関数
    戻り値: 爆弾画像リスト、加速度リスト
    bb_imgs: 爆弾画像リスト
    bb_accs: 爆弾加速度リスト
    """
    bb_imgs = []
    bb_accs = []
    for i in range(1, 11):
        bb_img = pg.Surface((20 * i, 20 * i))
        bb_img.set_colorkey((0, 0, 0))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * i, 10 * i), 10 * i)  # 半径10*iの赤い円を描画
        bb_imgs.append(bb_img)
        bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


# def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
#     """
#     戻り値: こうかとん画像辞書
#     こうかとん画像辞書を作成して返す関数
#     keys: (向き, 拡大率)のタプル
#     values: こうかとん画像Surface
#     """
#     kk_imgs = {}
#     for angle in range(0, 360, 45):
#         for scale in [0.9, 1.0, 1.1]:
#             img = pg.image.load("fig/3.png")
#             img = pg.transform.rotozoom(img, angle, scale)
#             kk_imgs[(angle, scale)] = img
#     return kk_imgs


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)  # 半径10の赤い円を描画
    bb_img.set_colorkey((0, 0, 0))  # 黒色を透過させる
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)  # 爆弾座標
    vx, vy = +5, +5  # 爆弾の速度
    clock = pg.time.Clock()
    tmr = 0
    bb_imgs, bb_accs = init_bb_imags()
    while True:
        avx = vx*bb_accs[min(tmr//500, 9)]
        avy = vy*bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        
        if kk_rct.colliderect(bb_rct):  # こうかとんと爆弾が接触したら
            print("ゲームオーバー")
            game_over(screen)
            return

        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0]  # 横方向の移動量
                sum_mv[1] += mv[1]  # 縦方向の移動量
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):  # 画面外なら
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])  # 移動を無かったことにする
        screen.blit(kk_img, kk_rct)
        bb_rct.move_ip(avx, avy)
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        yoko, tate = check_bound(bb_rct)
        if not yoko:  # 横方向にはみ出したら
            vx *= -1  
        if not tate:  # 縦方向にはみ出したら
            vy *= -1  
        screen.blit(bb_img, bb_rct)
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
