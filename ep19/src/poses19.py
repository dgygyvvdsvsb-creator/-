"""EP19 · poses the engine does not have, made by editing a finished 24x39 sprite (like EP18's palm()):

  point(sp)    the right arm (screen right, front view) raised up and out to the side, index finger out:
               Leo points at #3 (s22), Kai points at #3 for #17 (s24). Mirror with Image.FLIP_LEFT_RIGHT.
The sprite keeps its size (24x39), so frames18.draw_actors places it like any standing player.
Colours are read from the sprite itself (sleeve, skin or glove, outline), so it works for every player."""
from PIL import Image


def point(sp):
    out = sp.copy()
    a = out.load()
    sleeve = a[19, 19]
    hand = a[19, 24]                                      # skin, or the glove of a keeper
    edge = a[18, 26] if a[18, 26][3] else (37, 25, 26, 255)
    ol = (22, 18, 30, 255)
    for y in range(22, 29):                               # take away the hanging arm (screen right)
        for x in range(18, 24):
            if a[x, y][3] and a[x, y][:3] != a[16, y][:3]:
                a[x, y] = (0, 0, 0, 0)
    for y in range(22, 27):                               # close the torso edge where the arm was
        a[17, y] = edge if a[17, y][3] else a[17, y]
    # the arm: sleeve at the shoulder, forearm up and out, the hand with one finger
    px = {}
    for x, y in ((19, 18), (20, 18), (20, 17), (21, 17)):
        px[(x, y)] = sleeve
    for x, y in ((21, 16), (22, 16), (22, 15), (23, 15), (22, 14), (23, 14)):
        px[(x, y)] = hand
    px[(23, 13)] = hand                                   # the finger
    for x, y in ((19, 17), (20, 16), (21, 15), (21, 14), (22, 13), (23, 12), (21, 18), (22, 17), (23, 16)):
        if not a[x, y][3]:
            px[(x, y)] = ol
    for k, v in px.items():
        a[k] = v
    return out


def point_left(sp):
    return point(sp.transpose(Image.FLIP_LEFT_RIGHT)).transpose(Image.FLIP_LEFT_RIGHT)
