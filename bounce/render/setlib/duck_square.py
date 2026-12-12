"""Duck Square: a colorful daytime town plaza for the I'm Fine! story."""
import math

import sets as S
import sets_school as K


def build(rng, lk):
    ground = S.mat('ds_ground', '#447F56', 0.9)
    plaza = S.mat('ds_plaza', '#E6B989', 0.8)
    road = S.mat('ds_road', '#34475F', 0.9)
    trim = S.mat('ds_trim', '#FFF1D2', 0.55)
    dark = S.mat('ds_dark', '#253553', 0.65)
    pink = S.mat('ds_pink', '#ED789F', 0.65)
    purple = S.mat('ds_purple', '#7668CB', 0.65)
    blue = S.mat('ds_blue', '#5EC8DA', 0.65)
    yellow = S.mat('ds_yellow', '#F7C444', 0.65)
    glass = S.mat('ds_glass', '#A6E8ED', 0.3)
    S.plane('ds_ground', -140, -140, 140, 140, 0, ground)
    B = S.Batch('ds_square')
    B.box((0, 0, 0.035), (32, 28, 0.07), plaza)
    for x in range(-14, 15, 2):
        B.box((x, 0, 0.08), (0.045, 25, 0.025), trim)
    for y in range(-12, 13, 2):
        B.box((0, y, 0.08), (28, 0.045, 0.025), trim)
    B.box((0, -13, 0.09), (75, 6.2, 0.10), road)
    for x in range(-30, 31, 5):
        B.box((x, -13, 0.16), (2.6, 0.18, 0.035), yellow)
    for x in (-5, -3, -1, 1, 3, 5):
        B.box((x, -9.0, 0.17), (1.15, 3.0, 0.045), trim)
    for x, col in ((-13, pink), (-6, purple), (6, blue), (13, yellow)):
        B.box((x, -22, 4.0), (6.0, 5.0, 8.0), col)
        B.box((x, -19.35, 7.1), (6.4, 0.75, 0.55), trim)
        B.box((x, -19.28, 5.3), (4.4, 0.15, 2.2), glass)
        B.box((x, -19.12, 5.3), (0.15, 0.10, 2.2), trim)
        B.box((x, -19.1, 2.1), (1.3, 0.2, 3.0), dark)
        B.box((x, -18.9, 3.7), (5.6, 1.0, 0.25), trim)
        B.box((x, -18.7, 3.43), (5.5, 0.65, 0.20), col)
        B.box((x, -18.36, 3.2), (5.5, 0.35, 0.18), trim)
    for x in (-17, 17):
        B.box((x, -6.4, 0.5), (0.55, 0.55, 1.0), dark)
        B.box((x, -6.4, 3.2), (0.18, 0.18, 5.4), dark)
        B.box((x, -6.4, 5.9), (1.15, 1.15, 0.22), yellow)
        B.box((x, -6.4, 6.35), (0.70, 0.70, 0.75), trim)
        B.box((x, -6.4, 6.74), (0.90, 0.90, 0.16), dark)
        B.box((x, 4.5, 0.45), (3.5, 0.7, 0.20), yellow)
        B.box((x, 4.5, 0.23), (0.25, 0.55, 0.45), dark)
        B.box((x-1.2, 4.5, 0.23), (0.25, 0.55, 0.45), dark)
        B.box((x+1.2, 4.5, 0.23), (0.25, 0.55, 0.45), dark)
        B.box((x, 4.87, 1.0), (3.5, 0.22, 0.65), pink)
    for x in (-24, 24):
        B.box((x, -10, 2.0), (0.7, 0.7, 4.0), S.mat(f'ds_tree_trunk_{x}', '#8C553B', 0.9))
        B.cone((x, -10, 4.8), 3.0, 0.4, 4.2, S.mat(f'ds_tree_{x}', '#55AA70', 0.8), 7)
    B.box((-8, -6.0, 0.4), (3.4, 0.28, 0.8), dark)
    B.box((-8, -6.05, 2.6), (5.0, 0.32, 2.7), pink)
    B.box((-8, -5.82, 2.6), (4.62, 0.08, 2.3), dark)
    B.build(shadows=True)
    K.text('DUCK', (-8, -5.73, 3.15), 0.70, '#FFF2BF', emit=0.05)
    K.text('SQUARE', (-8, -5.73, 2.43), 0.48, '#72EFF4', emit=0.05)
    K.text('I AM FINE', (-8, -5.72, 1.85), 0.23, '#FFD1E2', emit=0.05)
    S.point((-7, 8, 9), '#FFF3D6', 280, 6)
    S.point((7, 8, 9), '#DFFBFF', 260, 6)
