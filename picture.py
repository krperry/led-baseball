"""Draws the game as a 1978-style handheld: cream case, ballpark, red LEDs."""
import pygame

WIDTH, HEIGHT = 800, 1280
ROOM, CASE, SHADE = (44, 26, 20), (236, 224, 200), (196, 180, 152)
EDGE, BLUE, GREEN = (150, 134, 108), (24, 74, 150), (30, 104, 40)
BLACK, WHITE = (12, 8, 10), (244, 244, 240)
YELLOW, ORANGE, TEAL = (255, 214, 64), (244, 142, 26), (22, 104, 128)
LED, LED_OFF = (255, 44, 56), (52, 14, 18)

# Where each light is. The unit is the width between two lights of a base
# path, seen on photographs of the game and in the drawing of the patent.
UNIT = 51
HOME = (400, 652)


def _path(steps_right, steps_up):
    return HOME[0] + steps_right * UNIT, HOME[1] - steps_up * UNIT


SPOTS = {
    "home": _path(0, 0), "A1": _path(1, 1), "B1": _path(2, 2),
    "first": _path(3, 3), "A2": _path(2, 4), "B2": _path(1, 5),
    "second": _path(0, 6), "A3": _path(-1, 5), "B3": _path(-2, 4),
    "third": _path(-3, 3), "A4": _path(-2, 2), "B4": _path(-1, 1),
    "mound": (400, 452), "p2": (400, 486), "p3": (400, 520),
    "p4": (400, 554), "p5": (400, 588), "front": (400, 622),
    "c2": (421, 486), "c3": (427, 520), "c4": (421, 554),
    "back": (400, 680), "catcher": (400, 706),
    "deep third": (228, 430), "deep first": (572, 430),
    "left": (238, 306), "center": (400, 262), "right": (562, 306)}

SCORE = pygame.Rect(200, 122, 400, 66)       # four windows of digits
KEYS = {                                     # key: rectangle, label, colour
    "score": (pygame.Rect(116, 690, 92, 58), "SCORE", TEAL),
    "pitch": (pygame.Rect(116, 790, 92, 58), "PITCH", TEAL),
    "run": (pygame.Rect(592, 690, 92, 58), "RUN", ORANGE),
    "hit": (pygame.Rect(592, 790, 92, 58), "HIT", ORANGE)}
SWITCH = pygame.Rect(330, 800, 140, 30)
CARD = pygame.Rect(40, 40, 720, 1040)        # menus and help
ROW, ROWS = 52, 18                           # menu line height, lines shown
TIP = pygame.Rect(76, 560, 648, 500)         # what to do now
SEGMENTS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
            "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg",
            "9": "abcdfg"}
BRIGHTNESS = {"dim": 0.55, "regular": 0.8, "bright": 1.0}


class Picture:
    def __init__(self):
        self.fonts = {}
        self.cases = {}
        self.glows = {}

    def font(self, size, bold=False):
        if (size, bold) not in self.fonts:
            self.fonts[size, bold] = pygame.font.SysFont(
                "arial,helvetica,freesans", size, bold=bold)
        return self.fonts[size, bold]

    def text(self, surface, text, center, size, color, bold=True):
        image = self.font(size, bold).render(text, True, color)
        surface.blit(image, image.get_rect(center=center))

    # ---- the parts that never change -------------------------------------
    def case(self, contrast):
        """The handheld without its lights. Drawn once, at double size."""
        if contrast not in self.cases:
            big = pygame.Surface((WIDTH * 2, HEIGHT * 2))
            self.draw_case(big, contrast)
            self.cases[contrast] = pygame.transform.smoothscale(
                big, (WIDTH, HEIGHT))
        return self.cases[contrast]

    def draw_case(self, s, contrast):
        case, shade, edge, green, dirt = (
            (BLACK, BLACK, WHITE, BLACK, BLACK) if contrast
            else (CASE, SHADE, EDGE, GREEN, BLACK))
        name = WHITE if contrast else BLUE

        def box(rect, color, radius=0, width=0):
            rect = pygame.Rect([n * 2 for n in rect])
            pygame.draw.rect(s, color, rect, width * 2,
                             border_radius=radius * 2)

        def shape(points, color, width=0):
            pygame.draw.polygon(s, color, [(x * 2, y * 2) for x, y in points],
                                width * 2)

        def label(text, x, y, size, color):
            self.text(s, text, (x * 2, y * 2), size * 2, color)

        s.fill(BLACK if contrast else ROOM)
        box((66, 18, 668, 1064), edge, 24)
        box((68, 20, 664, 1060), case, 22)

        # The stands: rings of seats that narrow toward home plate.
        for ring in range(6):
            d = ring * 9
            stand = ((118 + d, 90 + d), (682 - d, 90 + d), (706 - d, 130 + d),
                     (706 - d, 470), (452 - d // 3, 770 - d),
                     (348 + d // 3, 770 - d), (94 + d, 470),
                     (94 + d, 130 + d))
            shape(stand, case if ring % 2 else shade)
            shape(stand, edge, 1)
        shape(((152, 200), (648, 200), (648, 455), (430, 735), (370, 735),
               (152, 455)), green)
        shape(((152, 200), (648, 200), (648, 455), (430, 735), (370, 735),
               (152, 455)), WHITE, 1)

        # The infield: black dirt around a green diamond.
        middle = (HOME[0], HOME[1] - 3 * UNIT)
        s.set_clip((0, 0, WIDTH * 2, 516 * 2))       # not over the stands
        pygame.draw.circle(s, dirt, (middle[0] * 2, middle[1] * 2 - 24), 404)
        s.set_clip(None)
        shape(((152, 402), (400, 650), (648, 402), (648, 455), (430, 735),
               (370, 735), (152, 455)), green)
        shape([SPOTS[b] for b in ("home", "first", "second", "third")], dirt)
        inside = 2 * UNIT + 6
        shape(((middle[0], middle[1] - inside), (middle[0] + inside,
              middle[1]), (middle[0], middle[1] + inside),
              (middle[0] - inside, middle[1])), green)
        if contrast:
            shape([SPOTS[b] for b in ("home", "first", "second", "third")],
                  WHITE, 1)
        for side in (-1, 1):                         # the foul lines
            shape(((400, 668), (400 + side * 248, 420),
                   (400 + side * 248, 416), (400, 664)), WHITE)
        box((370, 430, 74, 298), dirt, 36)           # the pitcher's path
        for base in ("first", "second", "third"):
            x, y = SPOTS[base]
            shape(((x, y - 23), (x + 23, y), (x, y + 23), (x - 23, y)),
                  dirt)
            shape(((x, y - 23), (x + 23, y), (x, y + 23), (x - 23, y)),
                  WHITE, 2)
        shape(((386, 640), (414, 640), (414, 656), (400, 668), (386, 656)),
              WHITE, 2)
        for fielder in ("left", "center", "right"):
            x, y = SPOTS[fielder]
            box((x - 22, y - 20, 44, 40), dirt, 8)
            box((x - 22, y - 20, 44, 40), WHITE, 8, 1)
        for words, x, y in (("LEFT", 238, 340), ("CENTER", 400, 296),
                            ("RIGHT", 562, 340)):
            label(words, x, y, 11, WHITE)

        # Scoreboard.
        box((184, 92, 432, 126), edge, 6)
        box((187, 95, 426, 120), case, 4)
        for i in range(4):
            box((SCORE.x + i * 100 + 1, SCORE.y, 98, SCORE.h), BLACK)
            box((SCORE.x + i * 100, SCORE.y - 1, 100, SCORE.h + 2), edge, 0, 1)
        label("VISITORS", 300, 109, 14, name)
        label("HOME", 500, 109, 14, name)
        for i, words in enumerate(("INNINGS", "OUTS", "BALLS", "STRIKES")):
            label(words, SCORE.x + i * 100 + 50, 202, 13, name)

        # Keys, on a black panel cut away around home plate.
        panel = ((94, 640), (226, 640), (350, 778), (450, 778), (574, 640),
                 (706, 640), (706, 896), (94, 896))
        shape(panel, BLACK)
        shape(panel, WHITE, 2)
        for rect, words, color in KEYS.values():
            label(words, rect.centerx, rect.y - 14, 16, WHITE)
            box(rect.inflate(8, 8), (96, 90, 90), 9)
            box(rect, BLACK if contrast else color, 7)
            if contrast:
                box(rect, WHITE, 7, 3)
        label("PRO 1       PRO 2", 400, 788, 14, WHITE)
        box(SWITCH, (70, 66, 66), 4)
        label("LED ELECTRONICS", 400, 866, 26, WHITE)

        # Speaker, ball and badge.
        for i in range(7):
            box((108, 918 + i * 21, 252, 10), edge, 5)
            box((110, 920 + i * 21, 248, 6), (52, 40, 32), 3)
        pygame.draw.circle(s, edge, (1096, 1896), 62)
        pygame.draw.circle(s, WHITE, (1096, 1896), 58)
        for side in (-1, 1):                         # the ball's stitches
            pygame.draw.circle(s, (196, 40, 40), (1096 + side * 74, 1896),
                               50, 4, side < 0, side > 0, side > 0, side < 0)
        box((402, 994, 294, 72), edge, 4)
        box((406, 998, 286, 64), BLACK if contrast else BLUE, 3)
        label("BASEBALL", 549, 1031, 44, WHITE)
        label("BASEBALL", 549, 1029, 43, BLACK if contrast else BLUE)
        label("BASEBALL", 549, 1028, 42, (214, 222, 230))

    # ---- the lights ------------------------------------------------------
    def glow(self, brightness, contrast):
        """One lit LED: a hot middle that fades into a red glow."""
        if (brightness, contrast) not in self.glows:
            size, strength = 60, BRIGHTNESS[brightness]
            image = pygame.Surface((size, size))
            for radius in range(26, 8, -1):
                part = ((26 - radius) / 18) ** 2 * 0.6 * strength
                pygame.draw.circle(image, [int(c * part) for c in LED],
                                   (size // 2, size // 2), radius)
            core = YELLOW if contrast else (255, 96, 100)
            pygame.draw.circle(image, [int(c * strength) for c in core],
                               (size // 2, size // 2), 13 if contrast else 9)
            self.glows[brightness, contrast] = image
        return self.glows[brightness, contrast]

    def digits(self, surface, text, dot, brightness, contrast):
        """Seven-segment numbers. dot is the digit whose dot is lit."""
        on = [int(c * BRIGHTNESS[brightness])
              for c in (YELLOW if contrast else LED)]
        s = 23
        spots = {"a": (3, 0, s - 2, 5), "g": (3, s, s - 2, 5),
                 "d": (3, 2 * s, s - 2, 5), "f": (0, 3, 5, s - 3),
                 "e": (0, s + 3, 5, s - 3), "b": (s, 3, 5, s - 3),
                 "c": (s, s + 3, 5, s - 3)}
        for i, char in enumerate(text):
            x, y = SCORE.x + i * 100 + 36, SCORE.y + 8
            for name, (dx, dy, w, h) in spots.items():
                lit = name in SEGMENTS.get(char, "")
                pygame.draw.rect(surface, on if lit else (30, 8, 12),
                                 (x + dx, y + dy, w, h))
            pygame.draw.circle(surface, on if i == dot else (30, 8, 12),
                               (x + 40, y + 2 * s + 2), 4)

    def draw_game(self, surface, lights, display, pro, pressed=(),
                  brightness="regular", contrast=False):
        """Everything comes from the lights and digits the game reports."""
        surface.blit(self.case(contrast), (0, 0))
        self.digits(surface, *display, brightness, contrast)
        for name, place in SPOTS.items():
            if name not in lights:
                pygame.draw.circle(surface, LED_OFF, place, 5)
        for name in lights:
            glow = self.glow(brightness, contrast)
            surface.blit(glow, glow.get_rect(center=SPOTS[name]),
                         special_flags=pygame.BLEND_RGB_ADD)
        knob = pygame.Rect(SWITCH.x + (18 if pro == 1 else 74), SWITCH.y + 3,
                           48, 24)
        pygame.draw.rect(surface, WHITE, knob, border_radius=4)
        self.text(surface, str(pro), knob.center, 18, BLACK)
        for name in pressed:
            pygame.draw.rect(surface, YELLOW, KEYS[name][0].inflate(10, 10),
                             5, border_radius=10)

    # ---- words -----------------------------------------------------------
    def wrap(self, text, size, width):
        lines, line = [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if self.font(size).size(trial)[0] > width:
                lines.append(line)
                trial = word
            line = trial
        return lines + [line]

    def draw_caption(self, surface, score, text, prompt, hint,
                     contrast=False):
        """The score, the last message, what to do now, and the keys."""
        pygame.draw.rect(surface, BLACK if contrast else ROOM,
                         (0, 1092, WIDTH, HEIGHT - 1092))
        middle = WIDTH // 2
        self.text(surface, score, (middle, 1112), 24, WHITE)
        for i, line in enumerate(self.wrap(text, 22, 760)[:2]):
            self.text(surface, line, (middle, 1146 + i * 27), 22, WHITE,
                      False)
        self.text(surface, prompt, (middle, 1213), 26, YELLOW)
        self.text(surface, hint, (middle, 1254), 18, (230, 214, 190), False)

    def draw_tip(self, surface, text):
        """A box over the keys that says what to do now."""
        pygame.draw.rect(surface, BLACK, TIP, border_radius=8)
        pygame.draw.rect(surface, YELLOW, TIP, 4, border_radius=8)
        for i, line in enumerate(self.wrap(text, 28, TIP.w - 60)):
            image = self.font(28).render(line, True, WHITE)
            surface.blit(image, (TIP.x + 30, TIP.y + 28 + i * 40))

    def first_row(self, choice, count):
        """Long menus scroll. This is the first line that shows."""
        return max(0, min(choice - ROWS // 2, count - ROWS))

    def item_at(self, x, y, count, choice):
        """Which menu line is at this point, or None."""
        row = (y - CARD.y - 36) // ROW
        if not CARD.collidepoint(x, y) or not 0 <= row < ROWS:
            return None
        row += self.first_row(choice, count)
        return row if row < count else None

    def draw_list(self, surface, items, choice, whole_item, contrast=False):
        """A menu, or one page of help when whole_item is set."""
        surface.blit(self.case(contrast), (0, 0))
        shade = pygame.Surface(CARD.size)
        shade.fill(BLACK)
        shade.set_alpha(255 if contrast else 236)
        surface.blit(shade, CARD)
        if whole_item:
            for i, line in enumerate(self.wrap(items[choice], 32, 640)):
                image = self.font(32).render(line, True, WHITE)
                surface.blit(image, (CARD.x + 40, CARD.y + 60 + i * 46))
            return
        first = self.first_row(choice, len(items))
        for i, item in enumerate(items[first:first + ROWS]):
            y = CARD.y + 36 + i * ROW
            chosen = first + i == choice
            if chosen:
                bar = pygame.Rect(CARD.x + 20, y, 680, 48)
                pygame.draw.rect(surface, BLUE, bar, border_radius=6)
                pygame.draw.rect(surface, YELLOW, bar, 3, border_radius=6)
            image = self.font(26, chosen).render(item, True, WHITE)
            surface.blit(image, (CARD.x + 36, y + 9))
