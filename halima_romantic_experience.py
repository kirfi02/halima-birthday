"""A quiet, interactive birthday experience for Halimat Musa Adam."""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import pygame


APP_DIR = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1180, 760
FPS = 60
SCENES = ("The invitation", "A personal welcome", "A letter from the heart",
          "Little things that matter", "The memory of today", "A final wish")

BG = (25, 16, 29)
PLUM = (53, 32, 49)
BURGUNDY = (100, 44, 62)
BLUSH = (211, 143, 151)
GOLD = (221, 190, 139)
IVORY = (250, 241, 229)
MUTED = (190, 170, 175)
DIM = (126, 106, 116)


def find_asset(*relative_paths: str) -> Path | None:
    for relative in relative_paths:
        candidate = APP_DIR / relative
        if candidate.is_file():
            return candidate
    return None


def wrap_text(value: str, font: pygame.font.Font, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in value.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = words[0]
        for word in words[1:]:
            candidate = f"{line} {word}"
            if font.size(candidate)[0] <= max_width:
                line = candidate
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


class Experience:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("A Little Something for Halima")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.fonts: dict[tuple[int, bool], pygame.font.Font] = {}
        self.background_cache: tuple[tuple[int, int], pygame.Surface] | None = None
        self.scene = -1
        self.scene_started = 0.0
        self.transition_started = 0.0
        self.transitioning = False
        self.running = True
        self.fullscreen = False
        self.exit_screen = False
        self.effects_on = True
        self.music_on = False
        self.status_message = ""
        self.status_until = 0.0
        self.letter_reveal = 0.0
        self.letter_scroll = 0
        self.typing_last_index = -1
        self.typing_last_played = -10.0
        self.selected_card = -1
        self.card_reveal = 0.0
        self.hitboxes: dict[str, pygame.Rect] = {}
        self.time = 0.0

        self.messages = [
            "I hope you know how much your presence is appreciated. There is a quiet kindness in the way you carry yourself, and it deserves to be celebrated—not just today, but every day.",
            "I am grateful for you, Halima. I hope the year ahead brings you the happiness you deserve, the strength for every challenge, and many peaceful moments that feel entirely your own.",
            "May Allah bless your life with goodness, protect you wherever you go, grant your heart peace, accept your prayers, and guide you toward what is best. May you always be surrounded by care, dignity, and people who value you.",
        ]
        self.cards = [
            ("A Little Appreciation",
             "Your presence matters more than you may realise. Thank you for being exactly who you are."),
            ("A Prayer for You",
             "May Allah protect you, bring peace to your heart, and fill the days ahead with goodness."),
            ("Something I Want You to Know",
             "You are valued, admired, and cared for. I hope you never have to wonder about that."),
            ("A Wish for Your Future",
             "May your next chapter bring meaningful joy, answered prayers, and room to become all you hope to be."),
        ]

        self.portrait: pygame.Surface | None = None
        portrait_path = find_asset(
            "halima_photo.webp", "halima_photo.png",
            "assets\\images\\halima_photo.webp", "assets\\images\\halima_photo.png",
        )
        if portrait_path:
            try:
                self.portrait = pygame.image.load(str(portrait_path)).convert()
            except (pygame.error, OSError) as error:
                print(f"Could not load portrait {portrait_path.name}: {error}", file=sys.stderr)
        else:
            print("Portrait not found. A graceful image placeholder will be shown.", file=sys.stderr)

        self.music_path = find_asset(
            "assets\\ambient.wav", "assets\\ambient.ogg",
            "assets\\music.wav", "assets\\music.ogg", "halima_music.ogg",
        )
        self.click_sound: pygame.mixer.Sound | None = None
        self.typing_sound: pygame.mixer.Sound | None = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.click_sound = self._make_click_sound()
            self.typing_sound = self._make_typing_sound()
        except pygame.error as error:
            print(f"Audio is unavailable; continuing silently: {error}", file=sys.stderr)
        if self.music_path:
            try:
                pygame.mixer.music.load(str(self.music_path))
                pygame.mixer.music.play(-1)
                self.music_on = True
            except pygame.error as error:
                self.music_on = False
                print(f"Music could not be started: {error}", file=sys.stderr)
        self.go_to_scene(0, immediate=True)

    def font(self, size: int, serif: bool = False) -> pygame.font.Font:
        key = (size, serif)
        if key not in self.fonts:
            names = (
                ("georgia", "liberationserif", "dejavuserif")
                if serif else ("segoeui", "liberationsans", "dejavusans")
            )
            chosen = None
            for name in names:
                candidate = pygame.font.SysFont(name, size)
                if candidate:
                    chosen = candidate
                    break
            self.fonts[key] = chosen or pygame.font.Font(None, size)
        return self.fonts[key]

    @staticmethod
    def _make_click_sound() -> pygame.mixer.Sound:
        sample_rate = 22050
        samples = bytearray()
        for index in range(int(sample_rate * 0.045)):
            envelope = 1.0 - index / (sample_rate * 0.045)
            value = int(1500 * envelope * math.sin(2 * math.pi * 660 * index / sample_rate))
            samples.extend(value.to_bytes(2, byteorder=sys.byteorder, signed=True))
        return pygame.mixer.Sound(buffer=bytes(samples))

    @staticmethod
    def _make_typing_sound() -> pygame.mixer.Sound:
        sample_rate = 22050
        duration = 0.075
        samples = bytearray()
        previous_noise = 0.0
        for index in range(int(sample_rate * duration)):
            time = index / sample_rate
            envelope = min(1.0, time / 0.002) * math.exp(-time * 38)
            white = random.uniform(-1.0, 1.0)
            brown = previous_noise * 0.68 + white * 0.32
            previous_noise = brown
            impact = math.sin(2 * math.pi * random.randint(260, 340) * time)
            metal = math.sin(2 * math.pi * 1320 * time) * 0.12
            value = int(4200 * envelope * (brown * 0.48 + impact * 0.34 + metal))
            samples.extend(value.to_bytes(2, byteorder=sys.byteorder, signed=True))
        return pygame.mixer.Sound(buffer=bytes(samples))

    def play_click(self) -> None:
        if self.effects_on and self.click_sound:
            self.click_sound.play()

    def play_typing(self, character_index: int) -> None:
        if (
            not self.effects_on
            or self.typing_sound is None
            or character_index == self.typing_last_index
            or self.time - self.typing_last_played < 0.055
        ):
            return
        self.typing_last_index = character_index
        self.typing_last_played = self.time
        self.typing_sound.play()

    def notify(self, message: str) -> None:
        self.status_message = message
        self.status_until = self.time + 3.5

    def go_to_scene(self, scene: int, immediate: bool = False) -> None:
        self.scene = max(0, min(scene, len(SCENES) - 1))
        self.scene_started = self.time
        self.transition_started = self.time
        self.transitioning = not immediate
        if self.scene == 2:
            self.letter_reveal = 0.0
            self.letter_scroll = 0
            self.typing_last_index = -1
            self.typing_last_played = -10.0
        if self.scene == 3 and self.selected_card >= 0:
            self.card_reveal = 0.0

    def replay(self) -> None:
        self.selected_card = -1
        self.letter_reveal = 0.0
        self.typing_last_index = -1
        self.typing_last_played = -10.0
        self.go_to_scene(0)

    def toggle_fullscreen(self) -> None:
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        self.background_cache = None

    def draw_text(
        self, value: str, x: int, y: int, size: int, color: tuple[int, int, int],
        *, serif: bool = False, center: bool = False,
    ) -> pygame.Rect:
        rendered = self.font(size, serif).render(value, True, color)
        rect = rendered.get_rect()
        if center:
            rect.midtop = (x, y)
        else:
            rect.topleft = (x, y)
        self.screen.blit(rendered, rect)
        return rect

    def draw_wrapped(
        self, value: str, rect: pygame.Rect, size: int, color: tuple[int, int, int],
        *, serif: bool = False, leading: float = 1.55, center: bool = False,
        max_lines: int | None = None,
    ) -> int:
        font = self.font(size, serif)
        lines = wrap_text(value, font, max(20, rect.width))
        line_height = max(size + 3, int(size * leading))
        if max_lines is not None:
            lines = lines[:max_lines]
        y = rect.y
        for line in lines:
            image = font.render(line, True, color)
            target = image.get_rect()
            target.midtop = (rect.centerx, y) if center else (rect.x + image.get_width() // 2, y)
            if not center:
                target.x = rect.x
            self.screen.blit(image, target)
            y += line_height
        return y

    def rounded(
        self, rect: pygame.Rect, color: tuple[int, ...], radius: int = 18,
        border: tuple[int, int, int] | None = None, border_width: int = 1,
    ) -> None:
        pygame.draw.rect(self.screen, color, rect, border_radius=radius)
        if border:
            pygame.draw.rect(self.screen, border, rect, border_width, border_radius=radius)

    def button(
        self, key: str, label: str, rect: pygame.Rect, *, primary: bool = False,
        disabled: bool = False,
    ) -> None:
        self.hitboxes[key] = rect
        hover = rect.collidepoint(pygame.mouse.get_pos()) and not disabled
        fill = (125, 59, 76) if primary and hover else (
            (103, 50, 67) if primary else ((66, 43, 57) if hover else (48, 35, 49))
        )
        border = GOLD if primary or hover else (105, 78, 88)
        if disabled:
            fill, border = (39, 31, 40), (76, 62, 70)
        self.rounded(rect, (*fill, 255), 14, border, 1)
        size = 15
        rendered = self.font(size).render(label, True, DIM if disabled else IVORY)
        while rendered.get_width() > rect.width - 12 and size > 9:
            size -= 1
            rendered = self.font(size).render(label, True, DIM if disabled else IVORY)
        self.screen.blit(rendered, rendered.get_rect(center=rect.center))

    def _make_background(self, size: tuple[int, int]) -> pygame.Surface:
        surface = pygame.Surface(size)
        width, height = size
        for y in range(height):
            ratio = y / max(1, height - 1)
            color = tuple(int(BG[i] * (1 - ratio) + PLUM[i] * ratio) for i in range(3))
            pygame.draw.line(surface, color, (0, y), (width, y))
        wash = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.ellipse(
            wash, (119, 49, 69, 27),
            (int(width * 0.35), -int(height * 0.54), int(width * 0.86), int(height * 1.1)),
        )
        surface.blit(wash, (0, 0))
        return surface

    def background(self) -> None:
        size = self.screen.get_size()
        if self.background_cache is None or self.background_cache[0] != size:
            self.background_cache = (size, self._make_background(size))
        self.screen.blit(self.background_cache[1], (0, 0))
        width, height = size
        for index in range(24):
            phase = self.time * 0.32 + index * 2.399
            x = int((index * 97 + math.sin(phase) * 26) % max(width, 1))
            y = int((index * 137 - self.time * (7 + index % 4)) % max(height, 1))
            radius = 1 if index % 3 else 2
            alpha = int(55 + 38 * (0.5 + 0.5 * math.sin(phase * 1.7)))
            color = tuple(int(channel * alpha / 255) for channel in GOLD)
            pygame.draw.circle(self.screen, color, (x, y), radius)
        # A few quiet, petal-like silhouettes drift through the outer margins.
        for index in range(7):
            phase = self.time * 0.19 + index * 3.7
            x = int((index * 181 + math.sin(phase) * 34) % max(width, 1))
            y = int((index * 151 + self.time * (8 + index % 3)) % max(height, 1))
            petal = [(x, y - 5), (x + 4, y - 1), (x + 2, y + 5),
                     (x - 3, y + 2), (x - 4, y - 2)]
            pygame.draw.polygon(self.screen, (87, 48, 63), petal)

    def draw_photo(self, rect: pygame.Rect, *, contain: bool = False,
                   zoom: float = 1.0) -> None:
        shadow = pygame.Surface((rect.w + 28, rect.h + 28), pygame.SRCALPHA)
        pygame.draw.rect(shadow, (0, 0, 0, 110), (12, 14, rect.w + 4, rect.h + 4),
                         border_radius=22)
        self.screen.blit(shadow, (rect.x - 12, rect.y - 12))
        outer = pygame.Rect(rect.x - 4, rect.y - 4, rect.w + 8, rect.h + 8)
        pygame.draw.rect(self.screen, (94, 67, 72), outer, border_radius=19)
        pygame.draw.rect(self.screen, GOLD, outer, 1, border_radius=19)
        self.rounded(rect, (38, 27, 37), 15)
        if self.portrait is None:
            self.draw_text("A portrait belongs here", rect.centerx, rect.centery - 22,
                           18, MUTED, serif=True, center=True)
            self.draw_text("Keep halima_photo.webp beside this file", rect.centerx,
                           rect.centery + 10, 12, DIM, center=True)
            return
        image_w, image_h = self.portrait.get_size()
        if contain:
            scale = min(rect.w / image_w, rect.h / image_h)
        else:
            scale = max(rect.w / image_w, rect.h / image_h)
        fitted = pygame.transform.smoothscale(
            self.portrait, (max(1, int(image_w * scale * zoom)),
                            max(1, int(image_h * scale * zoom)))
        )
        image_rect = fitted.get_rect(center=rect.center)
        clip = self.screen.get_clip()
        self.screen.set_clip(rect)
        self.screen.blit(fitted, image_rect)
        self.screen.set_clip(clip)

    def toggle_music(self) -> None:
        if self.music_path is None:
            self.notify("Optional music: add assets\\ambient.wav to this folder.")
            return
        try:
            if self.music_on:
                pygame.mixer.music.stop()
                self.music_on = False
            else:
                pygame.mixer.music.load(str(self.music_path))
                pygame.mixer.music.play(-1)
                self.music_on = True
        except pygame.error as error:
            self.music_on = False
            self.notify(f"Music could not be played: {error}")

    def scroll_letter(self, direction: int) -> None:
        width, height = self.screen.get_size()
        area = pygame.Rect(32, 104, max(80, width - 64), max(120, height - 202))
        panel = pygame.Rect(area.x + area.w // 12, area.y + 18,
                            area.w * 5 // 6, area.h - 34)
        compact = panel.h < 430
        text_width = panel.w - (56 if compact else 84)
        text_height = max(32, panel.h - 135) if compact else max(100, panel.h - 278)
        size = 14 if compact else 17
        complete_text = "\n\n".join(self.messages)
        visible = complete_text[:int(self.letter_reveal)]
        lines = wrap_text(visible, self.font(size, True), text_width)
        visible_lines = max(1, text_height // max(1, int(size * 1.48)))
        maximum = max(0, len(lines) - visible_lines)
        self.letter_scroll = max(0, min(maximum, self.letter_scroll + direction * 2))

    def content_area(self) -> pygame.Rect:
        width, height = self.screen.get_size()
        return pygame.Rect(32, 104, max(80, width - 64), max(120, height - 202))

    def draw_header(self) -> None:
        width, _ = self.screen.get_size()
        heading = "HALIMA  /  A LITTLE SOMETHING FOR YOU" if width >= 620 else "HALIMA"
        self.draw_text(heading, 36, 25, 12, GOLD)
        self.draw_text("A birthday experience, made with love", 36, 47, 12, MUTED, serif=True)
        right = width - 34
        label = self.font(11).render("F  FULLSCREEN", True, MUTED)
        self.screen.blit(label, label.get_rect(topright=(right, 28)))
        self.hitboxes["fullscreen"] = pygame.Rect(right - 145, 18, 145, 30)
        pygame.draw.line(self.screen, (83, 61, 72), (32, 82), (width - 32, 82), 1)

    def draw_navigation(self) -> None:
        width, height = self.screen.get_size()
        bar_y = height - 76
        pygame.draw.line(self.screen, (83, 61, 72), (32, bar_y), (width - 32, bar_y), 1)
        count = len(SCENES)
        compact = width < 760
        very_compact = width < 520
        nav_w = 55 if very_compact else (78 if compact else 112)
        spacing = 4 if very_compact else (6 if compact else 9)
        right = width - 32
        replay_w = 55 if very_compact else (72 if compact else 108)
        sound_w = 58 if very_compact else (78 if compact else 116)
        music_w = 58 if very_compact else (78 if compact else 120)
        group_width = nav_w * 2 + replay_w + sound_w + music_w + spacing * 4
        progress_x, progress_y = 36, bar_y + 22
        progress_width = min(235, max(35, width - group_width - 120))
        pygame.draw.line(self.screen, (72, 53, 64), (progress_x, progress_y),
                         (progress_x + progress_width, progress_y), 2)
        if self.scene >= 0:
            step_x = progress_width / max(1, count - 1)
            for index, _ in enumerate(SCENES):
                x = int(progress_x + index * step_x)
                color = GOLD if index <= self.scene else (88, 72, 81)
                pygame.draw.circle(self.screen, color, (x, progress_y), 4)
                if not very_compact:
                    self.hitboxes[f"step_{index}"] = pygame.Rect(x - 8, progress_y - 12, 16, 24)
        if not very_compact:
            self.draw_text(f"{self.scene + 1:02d}  /  {count:02d}", 36, bar_y + 34, 10, DIM)

        next_x = right - nav_w
        replay_x = next_x - spacing - replay_w
        sound_x = replay_x - spacing - sound_w
        music_x = sound_x - spacing - music_w
        previous_x = music_x - spacing - nav_w
        button_y = bar_y + 13
        self.button("previous", "Back", pygame.Rect(previous_x, button_y, nav_w, 35),
                    disabled=self.scene == 0)
        self.button("music", "Music: On" if self.music_on else "Music: Off",
                    pygame.Rect(music_x, button_y, music_w, 35))
        self.button("effects", "Sound: On" if self.effects_on else "Sound: Off",
                    pygame.Rect(sound_x, button_y, sound_w, 35))
        self.button("replay", "Replay", pygame.Rect(replay_x, button_y, replay_w, 35))
        self.button("next", "Next  >" if self.scene < count - 1 else "Finish",
                    pygame.Rect(next_x, button_y, nav_w, 35))
        if self.status_message and self.time < self.status_until:
            self.draw_text(self.status_message, width // 2, bar_y - 25, 12, GOLD, center=True)

    def invitation(self, area: pygame.Rect) -> None:
        center_x, center_y = area.center
        compact = area.h < 420
        label_y = 20 if compact else 55
        name_y = 53 if compact else 105
        name_size = 40 if compact else 58
        subtitle_y = 101 if compact else 174
        rule_y = 132 if compact else 219
        copy_y = 150 if compact else 249
        copy_size = 18 if compact else 23
        prompt_y = 219 if compact else 353
        button_y = max(237, area.h - 64) if compact else 405
        self.draw_text("A SMALL PAUSE, JUST FOR YOU", center_x, area.y + label_y,
                       12, GOLD, center=True)
        self.draw_text("For Halima Musa", center_x, area.y + name_y, name_size,
                       IVORY, serif=True, center=True)
        self.draw_text("", center_x, area.y + subtitle_y, 20 if compact else 22,
                       BLUSH, serif=True, center=True)
        pygame.draw.line(self.screen, GOLD, (center_x - 30, area.y + rule_y),
                         (center_x + 30, area.y + rule_y), 1)
        text = "Some people make ordinary days feel special. Today, I have something special for you."
        self.draw_wrapped(text, pygame.Rect(area.x + 40, area.y + copy_y, area.w - 80, 70),
                          copy_size, IVORY, serif=True, leading=1.4, center=True)
        if not compact:
            self.draw_text("Take your time. This moment is yours.", center_x, area.y + prompt_y,
                           15, MUTED, center=True)
        button_rect = pygame.Rect(center_x - 119, area.y + button_y, 238, 44 if compact else 48)
        self.button("open", "Open something special", button_rect, primary=True)
        if not compact:
            self.draw_text("MADE WITH CARE  /  FOR YOUR BIRTHDAY", center_x,
                           area.bottom - 17, 10, DIM, center=True)

    def welcome(self, area: pygame.Rect) -> None:
        width, height = self.screen.get_size()
        if width >= 820:
            photo = pygame.Rect(area.x + 35, area.y + 5, min(330, area.w // 3),
                                min(area.h - 8, 485))
            self.draw_photo(photo)
            text_x = photo.right + 72
            text_w = area.right - text_x - 36
            self.draw_text("A DAY TO CELEBRATE YOU", text_x, area.y + 38, 12, GOLD)
            self.draw_text("Happy Birthday,", text_x, area.y + 105, 39, IVORY, serif=True)
            self.draw_text("Halima Musa.", text_x, area.y + 153, 46, BLUSH, serif=True)
            self.draw_text("", text_x, area.y + 211, 18, GOLD, serif=True)
            copy = ("I hope today gives a little of the warmth you give to the people around you. "
                    "You are someone worth celebrating, and I am glad this day is yours.")
            self.draw_wrapped(copy, pygame.Rect(text_x, area.y + 265, text_w, 125),
                              19, IVORY, serif=True, leading=1.65)
            self.draw_text("May this new year of your life be gentle and bright.", text_x,
                           area.y + 414, 14, MUTED, serif=True)
        else:
            photo_h = min(int(area.h * 0.56), 330)
            photo_w = min(int(photo_h * 0.7), area.w // 2)
            photo = pygame.Rect(area.centerx - photo_w // 2, area.y + 2, photo_w, photo_h)
            self.draw_photo(photo)
            self.draw_text("Happy Birthday, Halima Musa.", area.centerx, photo.bottom + 25,
                           28, IVORY, serif=True, center=True)
            self.draw_wrapped("I am glad this day is yours. May the year ahead be gentle and bright.",
                              pygame.Rect(area.x + 30, photo.bottom + 68, area.w - 60, 55),
                              15, MUTED, serif=True, leading=1.45, center=True)

    def letter(self, area: pygame.Rect) -> None:
        panel = pygame.Rect(area.x + area.w // 12, area.y + 18,
                            area.w * 5 // 6, area.h - 34)
        self.rounded(panel, (44, 32, 44), 20, (117, 83, 91), 1)
        compact = panel.h < 430
        self.draw_text("A LETTER, WRITTEN FOR YOU", panel.centerx,
                       panel.y + (16 if compact else 24),
                       11, GOLD, center=True)
        self.draw_text("Dear Halima,", panel.x + 28 if compact else panel.x + 42,
                       panel.y + (42 if compact else 65), 23 if compact else 30, IVORY,
                       serif=True)
        rule_y = panel.y + (80 if compact else 109)
        pygame.draw.line(self.screen, (105, 76, 84), (panel.x + 28 if compact else panel.x + 42, rule_y),
                         (panel.right - 28 if compact else panel.right - 42, rule_y), 1)
        opened = min(1.0, (self.time - self.scene_started) / 0.85)
        if compact:
            copy_y = panel.y + 94
            letter_size = 14
            text_rect = pygame.Rect(panel.x + 28, copy_y, panel.w - 56,
                                    max(32, panel.h - 135))
            footer_y = panel.bottom - 21
        else:
            envelope = pygame.Rect(panel.centerx - 38, panel.y + 126, 76, 45)
            self.rounded(envelope, (117, 64, 77), 7, GOLD, 1)
            flap_y = envelope.y + int((1 - opened) * 23)
            pygame.draw.polygon(self.screen, (176, 113, 116),
                                [(envelope.x, envelope.y), (envelope.centerx, flap_y),
                                 (envelope.right, envelope.y)])
            pygame.draw.line(self.screen, GOLD, (envelope.x, envelope.y),
                             (envelope.centerx, flap_y), 1)
            pygame.draw.line(self.screen, GOLD, (envelope.right, envelope.y),
                             (envelope.centerx, flap_y), 1)
            copy_y = panel.y + 190
            letter_size = 17
            text_rect = pygame.Rect(panel.x + 42, copy_y, panel.w - 84,
                                    max(100, panel.h - 278))
            footer_y = panel.bottom - 43
        if opened >= 1:
            full_text = "\n\n".join(self.messages)
            self.letter_reveal = min(len(full_text), self.letter_reveal + 68 * self.clock.get_time() / 1000)
            revealed_index = int(self.letter_reveal)
            if revealed_index > 0 and revealed_index < len(full_text):
                character = full_text[revealed_index - 1]
                if not character.isspace():
                    self.play_typing(revealed_index)
            visible = full_text[:int(self.letter_reveal)]
            text_font = self.font(letter_size, True)
            lines = wrap_text(visible, text_font, text_rect.width)
            max_lines = max(1, text_rect.height // max(1, int(letter_size * 1.48)))
            shown = "\n".join(lines[self.letter_scroll:self.letter_scroll + max_lines])
            clip = self.screen.get_clip()
            self.screen.set_clip(text_rect)
            self.draw_wrapped(shown, text_rect, letter_size, IVORY,
                              serif=True, leading=1.48)
            self.screen.set_clip(clip)
        self.draw_text(
            "Scroll to continue" if compact else
            "With affection and a prayer for all the good ahead.",
            panel.x + (28 if compact else 42), footer_y, 11 if compact else 12,
            GOLD, serif=True,
        )

    def cards_scene(self, area: pygame.Rect) -> None:
        compact = area.h < 390
        self.draw_text("Small words, with a lot of meaning", area.centerx, area.y + 10,
                       22 if compact else 28, IVORY, serif=True, center=True)
        self.draw_text("Choose a card. Let it open at your own pace.", area.centerx,
                       area.y + (38 if compact else 52), 11 if compact else 13,
                       MUTED, center=True)
        gap = 16
        card_gap = 8 if compact else gap
        card_w = min(340, (area.w - card_gap - 42) // 2)
        card_h = 46 if compact else min(120, (area.h - 110 - gap) // 2)
        grid_w = card_w * 2 + card_gap
        start_x = area.centerx - grid_w // 2
        start_y = area.y + (63 if compact else 90)
        for index, (title, message) in enumerate(self.cards):
            col, row = index % 2, index // 2
            rect = pygame.Rect(start_x + col * (card_w + card_gap),
                               start_y + row * (card_h + card_gap), card_w, card_h)
            selected = self.selected_card == index
            hover = rect.collidepoint(pygame.mouse.get_pos())
            fill = (76, 47, 60) if selected or hover else (45, 34, 46)
            self.rounded(rect, fill, 16, GOLD if selected else (104, 78, 87), 1)
            if not compact:
                self.draw_text(f"0{index + 1}", rect.x + 18, rect.y + 16, 11, GOLD)
            if compact:
                self.draw_wrapped(title, pygame.Rect(rect.x + 6, rect.y + 7,
                                   rect.w - 12, rect.h - 8), 10, IVORY,
                                  serif=True, leading=1.15, center=True, max_lines=2)
            else:
                self.draw_text(title, rect.centerx, rect.y + 36, 17, IVORY,
                               serif=True, center=True)
            if selected and not compact:
                progress = min(1.0, self.card_reveal + self.clock.get_time() / 520)
                self.card_reveal = progress
                content_height = max(25, int((card_h - 61) * progress))
                clip = self.screen.get_clip()
                self.screen.set_clip(pygame.Rect(rect.x + 5, rect.y + 61, rect.w - 10,
                                                 max(0, card_h - 63)))
                self.draw_wrapped(message, pygame.Rect(rect.x + 17, rect.y + 62,
                                   rect.w - 34, content_height), 12, MUTED,
                                  leading=1.3, center=True, max_lines=3)
                self.screen.set_clip(clip)
            elif not compact:
                self.draw_text("SELECT TO REVEAL", rect.centerx, rect.bottom - 23,
                               9, DIM, center=True)
            self.hitboxes[f"card_{index}"] = rect
        if compact:
            detail = pygame.Rect(area.x + 24, start_y + 2 * (card_h + card_gap) + 14,
                                 area.w - 48, max(40, area.bottom - start_y - 2 * (card_h + card_gap) - 24))
            self.rounded(detail, (45, 34, 46), 12, (100, 75, 84), 1)
            if self.selected_card >= 0:
                self.card_reveal = min(1.0, self.card_reveal + self.clock.get_time() / 520)
                clip = self.screen.get_clip()
                self.screen.set_clip(detail.inflate(-14, -8))
                self.draw_wrapped(self.cards[self.selected_card][1],
                                  detail.inflate(-24, -12), 11, MUTED,
                                  leading=1.3, center=True, max_lines=3)
                self.screen.set_clip(clip)
            else:
                self.draw_text("Choose a card to reveal its message.", detail.centerx,
                               detail.centery - 7, 11, DIM, center=True)

    def memory(self, area: pygame.Rect) -> None:
        width, _ = self.screen.get_size()
        if width >= 780:
            photo_w = min(365, area.w // 3)
            photo_h = min(area.h - 24, int(photo_w * 1.25))
            photo = pygame.Rect(area.x + area.w // 2 - photo_w - 34,
                                area.centery - photo_h // 2, photo_w, photo_h)
            zoom = 1.0 + 0.012 * (0.5 + 0.5 * math.sin(
                (self.time - self.scene_started) * 0.55
            ))
            self.draw_photo(photo, contain=True, zoom=zoom)
            copy_x = photo.right + 75
            self.draw_text("THE MEMORY OF TODAY", copy_x, area.y + 79, 12, GOLD)
            self.draw_text("A portrait, a birthday,", copy_x, area.y + 137,
                           30, IVORY, serif=True)
            self.draw_text("and a moment worth celebrating.", copy_x, area.y + 180,
                           26, BLUSH, serif=True)
            pygame.draw.line(self.screen, GOLD, (copy_x, area.y + 232),
                             (copy_x + 54, area.y + 232), 1)
            self.draw_wrapped("No grand story needs to be added. Today is already special because it belongs to you.",
                              pygame.Rect(copy_x, area.y + 258,
                                         area.right - copy_x - 25, 100),
                              17, MUTED, serif=True, leading=1.6)
        else:
            photo_w = min(area.w - 32, int((area.h - 135) * 0.72))
            photo_h = min(area.h - 135, int(photo_w * 1.28))
            photo = pygame.Rect(area.centerx - photo_w // 2, area.y + 4, photo_w, photo_h)
            zoom = 1.0 + 0.012 * (0.5 + 0.5 * math.sin(
                (self.time - self.scene_started) * 0.55
            ))
            self.draw_photo(photo, contain=True, zoom=zoom)
            self.draw_wrapped("A portrait, a birthday, and a moment worth celebrating.",
                              pygame.Rect(area.x + 12, photo.bottom + 24,
                                          area.w - 24, 48), 15, IVORY,
                              serif=True, leading=1.35, center=True, max_lines=2)

    def finale(self, area: pygame.Rect) -> None:
        elapsed = self.time - self.scene_started
        compact = area.h < 400 or area.w < 560
        glow = min(1.0, elapsed / 2.0)
        radius = int(35 + 130 * glow)
        glow_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for ring in range(6, 0, -1):
            alpha = int(4 + glow * 4)
            pygame.draw.circle(glow_surface, (*GOLD, alpha),
                               (radius, radius), radius * ring // 6)
        self.screen.blit(glow_surface, glow_surface.get_rect(
            center=(area.centerx, area.centery - 30)))
        wish = "Of all the beautiful things this world has to offer, I hope life gives you countless reasons to smile."
        if compact:
            short = area.h < 230
            wish_y = area.y + (36 if short else 68)
            wish_size = 13 if short else (15 if area.w < 400 else 18)
            wish_rect = pygame.Rect(area.x + 20, wish_y, area.w - 40,
                                    max(88, area.h // 2))
            love_y = area.y + int(area.h * (0.72 if short else 0.68))
            signature_y = area.y + int(area.h * (0.88 if short else 0.85))
            label_y = area.y + (10 if short else 24)
        else:
            wish_y = area.y + 148
            wish_size = 25
            wish_rect = pygame.Rect(area.x + 70, wish_y, area.w - 140, 100)
            love_y = area.y + 300
            signature_y = area.y + 369
            label_y = area.y + 97
        self.draw_text("ONE LAST WISH", area.centerx, label_y, 12,
                       GOLD, center=True)
        self.draw_wrapped(wish, wish_rect, wish_size, IVORY, serif=True,
                          leading=1.4 if compact else 1.5, center=True)
        if elapsed > 1.9:
            fade = min(1.0, (elapsed - 1.9) / 1.0)
            color = tuple(int(DIM[i] * (1 - fade) + IVORY[i] * fade) for i in range(3))
            self.draw_text("I LOVE YOU, HALIMA.", area.centerx, love_y,
                           30 if compact else 45, color, serif=True, center=True)
        if elapsed > 2.8:
            self.draw_text("With love, Ukasha Kirfi", area.centerx, signature_y,
                           14 if compact else 17, GOLD, serif=True, center=True)

    def draw(self) -> None:
        self.background()
        width, height = self.screen.get_size()
        pygame.draw.rect(self.screen, (85, 61, 72),
                         pygame.Rect(16, 14, width - 32, height - 28), 1,
                         border_radius=20)
        self.hitboxes = {}
        self.draw_header()
        area = self.content_area()
        if self.scene == 0:
            self.invitation(area)
        elif self.scene == 1:
            self.welcome(area)
        elif self.scene == 2:
            self.letter(area)
        elif self.scene == 3:
            self.cards_scene(area)
        elif self.scene == 4:
            self.memory(area)
        else:
            self.finale(area)
        self.draw_navigation()
        if self.transitioning:
            elapsed = self.time - self.transition_started
            if elapsed >= 0.42:
                self.transitioning = False
            else:
                veil = pygame.Surface((width, height), pygame.SRCALPHA)
                veil.fill((16, 10, 19, int(150 * (1 - elapsed / 0.42))))
                self.screen.blit(veil, (0, 0))
        if self.exit_screen:
            self.draw_exit_screen()
        pygame.display.flip()

    def draw_exit_screen(self) -> None:
        width, height = self.screen.get_size()
        veil = pygame.Surface((width, height), pygame.SRCALPHA)
        veil.fill((15, 9, 18, 224))
        self.screen.blit(veil, (0, 0))
        panel = pygame.Rect(width // 2 - min(280, width // 2 - 22), height // 2 - 145,
                            min(560, width - 44), 290)
        self.rounded(panel, (43, 31, 43), 20, (132, 97, 102), 1)
        self.draw_text("A gentle goodbye", panel.centerx, panel.y + 37, 32,
                       IVORY, serif=True, center=True)
        self.draw_text("Thank you for sharing this little moment.", panel.centerx,
                       panel.y + 94, 15, MUTED, center=True)
        self.draw_text("May your birthday be full of warmth.", panel.centerx,
                       panel.y + 123, 15, MUTED, center=True)
        button_y = panel.bottom - 66
        button_width = (panel.w - 48) // 3
        spacing = 10
        first_x = panel.x + 14
        self.button("exit_return", "Keep going", pygame.Rect(first_x, button_y,
                    button_width, 42))
        self.button("exit_replay", "Replay", pygame.Rect(first_x + button_width + spacing,
                    button_y, button_width, 42), primary=True)
        self.button("exit_close", "Close", pygame.Rect(first_x + 2 * (button_width + spacing),
                    button_y, button_width, 42))

    def handle_click(self, position: tuple[int, int]) -> None:
        if self.exit_screen:
            for key in ("exit_return", "exit_replay", "exit_close"):
                rect = self.hitboxes.get(key)
                if rect and rect.collidepoint(position):
                    if key == "exit_return":
                        self.exit_screen = False
                    elif key == "exit_replay":
                        self.exit_screen = False
                        self.replay()
                    else:
                        self.running = False
                    return
            return
        for index in range(len(self.cards)):
            key = f"card_{index}"
            if key in self.hitboxes and self.hitboxes[key].collidepoint(position):
                self.selected_card = index
                self.card_reveal = 0.0
                self.play_click()
                return
        for key, rect in self.hitboxes.items():
            if not rect.collidepoint(position):
                continue
            if key in ("open", "next"):
                self.play_click()
                if self.scene < len(SCENES) - 1:
                    self.go_to_scene(self.scene + 1)
                else:
                    self.exit_screen = True
            elif key == "previous":
                self.play_click()
                if self.scene > 0:
                    self.go_to_scene(self.scene - 1)
            elif key == "replay":
                self.play_click()
                self.replay()
            elif key == "fullscreen":
                self.toggle_fullscreen()
            elif key == "effects":
                self.effects_on = not self.effects_on
                self.play_click()
            elif key == "music":
                self.toggle_music()
            elif key == "exit_return":
                self.exit_screen = False
            elif key == "exit_replay":
                self.exit_screen = False
                self.replay()
            elif key == "exit_close":
                self.running = False
            elif key.startswith("step_"):
                target = int(key.removeprefix("step_"))
                if target != self.scene:
                    self.play_click()
                    self.go_to_scene(target)
            return

    def handle_key(self, key: int) -> None:
        if self.exit_screen and key != pygame.K_ESCAPE:
            return
        if key == pygame.K_ESCAPE:
            self.exit_screen = not self.exit_screen
        elif key == pygame.K_f:
            self.toggle_fullscreen()
        elif key == pygame.K_m:
            self.toggle_music()
        elif key == pygame.K_s:
            self.effects_on = not self.effects_on
        elif key in (pygame.K_RIGHT, pygame.K_SPACE, pygame.K_RETURN):
            if self.scene < len(SCENES) - 1:
                self.go_to_scene(self.scene + 1)
        elif key == pygame.K_LEFT and self.scene > 0:
            self.go_to_scene(self.scene - 1)

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.time += dt
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_key(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
                elif event.type == pygame.MOUSEWHEEL and self.scene == 2:
                    self.scroll_letter(-event.y)
            self.draw()
        if self.music_on and pygame.mixer.get_init():
            pygame.mixer.music.stop()
        pygame.quit()


def main() -> None:
    Experience().run()


if __name__ == "__main__":
    main()
