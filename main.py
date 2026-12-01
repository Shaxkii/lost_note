"""사라진 쪽지 - Python + Pygame 2D 추리 게임.

실행: python main.py
조작: 방향키/WASD 이동, E 조사, N 수사 노트, Q 최종 추리, H 도움말, ESC 일시정지.

이미지/사운드/인터넷 없이 실행되도록 모든 도형을 Pygame에서 직접 그린다.
"""
from __future__ import annotations

import array
import math
import os
import sys
import time
from pathlib import Path

import pygame

from case_engine import CaseState, CLUES, PEOPLE, PLACES, ANSWER, case_explanation

WIDTH, HEIGHT = 1080, 690
FPS = 60
WORLD = pygame.Rect(44, 117, 992, 494)
SPEED = 215.0
INTERACT_DISTANCE = 86

# 같은 맵에서 화면의 도형과 충돌 범위를 일치시킨다.
OBSTACLES = [
    pygame.Rect(145, 164, 170, 50),  # 상단 서가
    pygame.Rect(358, 164, 202, 50),
    pygame.Rect(742, 162, 194, 80),  # 안내 데스크
    pygame.Rect(443, 340, 163, 82),  # 가운데 책상
    pygame.Rect(814, 347, 145, 58),  # 보관함
    pygame.Rect(117, 407, 75, 63),   # 휴지통
    pygame.Rect(308, 243, 106, 54),  # 안내 게시판
]

ITEMS = [
    ('desk', (519, 430), '책상'),
    ('notice', (367, 310), '안내문'),
    ('log', (788, 258), '접수 대장'),
    ('cabinet', (903, 416), '보관함'),
    ('bin', (151, 484), '휴지통'),
]
NPCS = [
    ('학생', (250, 495)),
    ('조교', (655, 505)),
    ('사서', (943, 292)),
]

INK = (29, 40, 56)
MUTED = (106, 118, 126)
CREAM = (245, 244, 237)
PANEL = (255, 255, 250)
FLOOR = (229, 225, 210)
WALL = (196, 206, 202)
BLUE = (69, 115, 137)
GOLD = (201, 155, 80)
GREEN = (74, 133, 107)
RED = (153, 79, 81)
BORDER = (206, 207, 194)


def rounded(surface, color, rect, radius=14, border=0, bordercolor=None):
    r = pygame.Rect(rect)
    pygame.draw.rect(surface, color, r, border_radius=radius)
    if border and bordercolor:
        pygame.draw.rect(surface, bordercolor, r, border, border_radius=radius)


def font_path() -> str | None:
    """한글을 표시할 수 있는 로컬 시스템 글꼴을 찾는다. 폰트 파일을 배포하지 않는다."""
    env = os.environ.get('LOST_NOTE_FONT')
    candidates = [env,
        'C:/Windows/Fonts/malgun.ttf',
        'C:/Windows/Fonts/malgunbd.ttf',
        '/System/Library/Fonts/AppleSDGothicNeo.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
        '/usr/share/fonts/truetype/nanum/NanumGothic.ttf',
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return str(c)
    pygame.font.init()
    for f in ('malgungothic', 'nanumgothic', 'notosanscjkkr', 'applegothic'):
        located = pygame.font.match_font(f)
        if located:
            return located
    return None


class Fonts:
    def __init__(self):
        self.path = font_path()
        self.cache = {}

    def get(self, size, bold=False):
        key = (size, bold)
        if key not in self.cache:
            f = pygame.font.Font(self.path, size) if self.path else pygame.font.Font(None, size)
            f.set_bold(bold)
            self.cache[key] = f
        return self.cache[key]


class Sfx:
    def __init__(self):
        self.enabled = True
        self.ok = False
        self.cache = {}
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.ok = True
        except pygame.error:
            pass

    def play(self, kind='tap'):
        if not self.enabled or not self.ok:
            return
        if kind not in self.cache:
            specs = {'tap': (480, .06), 'discover': (660, .17),
                     'right': (760, .30), 'wrong': (240, .24)}
            hz, duration = specs.get(kind, (460, .05))
            sample_rate = 22050
            samples = array.array('h')
            count = int(sample_rate * duration)
            for i in range(count):
                x = i / sample_rate
                envelope = (1 - i / count) ** 1.8
                value = 0.12 * envelope * math.sin(2 * math.pi * hz * x)
                samples.append(int(max(-1, min(1, value)) * 32767))
            self.cache[kind] = pygame.mixer.Sound(buffer=samples.tobytes())
        try:
            self.cache[kind].play()
        except pygame.error:
            pass


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption('사라진 쪽지 - 도트 추리 게임')
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.fonts = Fonts()
        self.sfx = Sfx()
        self.ITEMS = ITEMS
        self.NPCS = NPCS
        self.CLUES = CLUES
        self.PEOPLE = PEOPLE
        self.PLACES = PLACES
        self.case_explanation = case_explanation
        self.running = True
        self.buttons = []
        self.reset()
        self.mode = 'title'

    def reset(self):
        self.case = CaseState()
        self.player = pygame.Vector2(527, 534)
        self.mode = 'play'
        self.dialogue = []
        self.dialogue_at = 0
        self.dialogue_from = ''
        self.selected_clue = 0
        self.person_choice = 0
        self.place_choice = 0
        self.success = False
        self.feedback = '책상 위에 있던 쪽지가 사라졌다. 주변을 조사하자.'
        self.feedback_until = time.monotonic() + 7
        self.step_start = time.monotonic()

    def message(self, text, seconds=4.8):
        self.feedback = text
        self.feedback_until = time.monotonic() + seconds

    def draw_text(self, text, x, y, size=20, color=INK, bold=False, align='topleft'):
        font = self.fonts.get(size, bold)
        img = font.render(str(text), True, color)
        rect = img.get_rect()
        setattr(rect, align, (int(x), int(y)))
        self.screen.blit(img, rect)
        return rect

    def wrap_lines(self, text, font, max_width):
        lines = []
        for para in str(text).split('\n'):
            if not para:
                lines.append('')
                continue
            line = ''
            # 한글 단어와 공백이 좁은 박스에서도 끊기지 않도록 폭 기준 처리
            for word in para.split(' '):
                proposal = (line + ' ' + word).strip() if line else word
                if font.size(proposal)[0] <= max_width:
                    line = proposal
                else:
                    if line:
                        lines.append(line)
                        line = ''
                    while word and font.size(word)[0] > max_width:
                        prefix = ''
                        for ch in word:
                            if font.size(prefix + ch)[0] > max_width:
                                break
                            prefix += ch
                        if not prefix:
                            prefix, word = word[0], word[1:]
                        else:
                            word = word[len(prefix):]
                        lines.append(prefix)
                    line = word
            if line:
                lines.append(line)
        return lines

    def paragraph(self, text, x, y, width, size=21, color=INK, line_height=1.6, max_lines=None):
        font = self.fonts.get(size)
        lines = self.wrap_lines(text, font, width)
        if max_lines:
            lines = lines[:max_lines]
        for line in lines:
            self.draw_text(line, x, y, size, color)
            y += int(size * line_height)
        return y

    def button(self, label, rect, callback, selected=False, primary=False, size=20):
        rect = pygame.Rect(rect)
        hover = rect.collidepoint(pygame.mouse.get_pos())
        bg = BLUE if primary or selected else ((240, 244, 239) if hover else PANEL)
        fg = (255, 255, 255) if primary or selected else INK
        rounded(self.screen, bg, rect, 10, 1, BLUE if hover and not primary else BORDER)
        self.draw_text(label, rect.centerx, rect.centery, size, fg, True, 'center')
        self.buttons.append((rect, callback))

    def close_to(self, obj):
        return self.player.distance_to(obj) <= INTERACT_DISTANCE

    def nearest(self):
        all_targets = [(kind, key, pos, label)
                       for key, pos, label in ITEMS for kind in ('clue',)]
        all_targets += [('npc', name, pos, name) for name, pos in NPCS]
        all_targets.sort(key=lambda t: self.player.distance_to(t[2]))
        return all_targets[0] if all_targets and self.close_to(all_targets[0][2]) else None

    def interact(self):
        target = self.nearest()
        if not target:
            self.message('가까운 인물이나 물건으로 이동한 뒤 E 키를 누르세요.')
            return
        kind, key, pos, label = target
        if kind == 'npc':
            messages = self.case.speak(key)
            self.open_dialogue(key, messages)
            self.sfx.play('tap')
        else:
            if key == 'cabinet' and 'log' not in self.case.clues:
                self.open_dialogue('잠긴 보관함', ['보관함에는 여러 칸이 있다. 접수 대장을 먼저 조사해 보관 위치를 확인해야 한다.'])
                return
            first = self.case.discover(key)
            item = CLUES[key]
            self.open_dialogue(item['title'], [item['detail']])
            self.sfx.play('discover' if first else 'tap')
            if first:
                self.message('새로운 단서를 수사 노트에 기록했다!')

    def open_dialogue(self, who, lines):
        self.dialogue_from = who
        self.dialogue = list(lines)
        self.dialogue_at = 0
        self.mode = 'dialogue'

    def advance_dialogue(self):
        self.dialogue_at += 1
        if self.dialogue_at >= len(self.dialogue):
            self.mode = 'play'

    def start_deduction(self):
        if not self.case.ready:
            self.message(self.case.ready_reason(), 6)
            self.sfx.play('wrong')
            return
        self.mode = 'deduction'
        self.person_choice = 0
        self.place_choice = 0
        self.sfx.play('tap')

    def submit_deduction(self):
        person = PEOPLE[self.person_choice]
        place = PLACES[self.place_choice]
        self.success = self.case.deduce(person, place)
        self.sfx.play('right' if self.success else 'wrong')
        self.mode = 'result'

    def move(self, dt):
        keys = pygame.key.get_pressed()
        dx = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        dy = int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN])) - int(bool(keys[pygame.K_w] or keys[pygame.K_UP]))
        direction = pygame.Vector2(dx, dy)
        if direction.length_squared():
            direction = direction.normalize() * SPEED * min(dt, .05)
            # 축별 이동으로 가구에 비스듬히 부딪혔을 때 미끄러지도록 함
            self.try_axis(direction.x, 0)
            self.try_axis(0, direction.y)

    def try_axis(self, x, y):
        proposed = pygame.Vector2(self.player.x + x, self.player.y + y)
        r = 14
        if not (WORLD.left + r < proposed.x < WORLD.right-r and
                WORLD.top + r < proposed.y < WORLD.bottom-r):
            return
        player_rect = pygame.Rect(round(proposed.x-r), round(proposed.y-r), 2*r, 2*r)
        if not any(player_rect.colliderect(o.inflate(8,8)) for o in OBSTACLES):
            self.player = proposed

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, callback in reversed(self.buttons):
                if rect.collidepoint(event.pos):
                    callback()
                    return
            # 수사노트 목록 클릭
            if self.mode == 'notebook':
                collected = list(self.case.clues)
                sorted_ids = [c for c in CLUES if c in self.case.clues]
                for i, c in enumerate(sorted_ids):
                    if pygame.Rect(170, 228+i*59, 255, 49).collidepoint(event.pos):
                        self.selected_clue = i
                        self.sfx.play('tap')
                        return
        if event.type != pygame.KEYDOWN:
            return
        key = event.key
        if key == pygame.K_m:
            self.sfx.enabled = not self.sfx.enabled
            self.message('효과음 켜짐' if self.sfx.enabled else '효과음 꺼짐')
            return
        if key == pygame.K_ESCAPE:
            if self.mode == 'title':
                self.running = False
            elif self.mode == 'play':
                self.mode = 'pause'
            else:
                self.mode = 'play'
            return
        if self.mode == 'title':
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                self.reset()
                self.sfx.play('discover')
            elif key == pygame.K_h:
                self.mode = 'help'
        elif self.mode == 'play':
            if key == pygame.K_e:
                self.interact()
            elif key == pygame.K_n:
                self.mode = 'notebook'
                self.selected_clue = 0
            elif key == pygame.K_q:
                self.start_deduction()
            elif key == pygame.K_h:
                self.mode = 'help'
        elif self.mode == 'dialogue':
            if key in (pygame.K_e, pygame.K_SPACE, pygame.K_RETURN):
                self.advance_dialogue()
        elif self.mode == 'notebook':
            if key == pygame.K_n:
                self.mode = 'play'
            elif key in (pygame.K_UP, pygame.K_w):
                self.selected_clue = max(0, self.selected_clue-1)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.selected_clue = min(max(0, len(self.case.clues)-1), self.selected_clue+1)
        elif self.mode == 'deduction':
            if key in (pygame.K_1, pygame.K_2, pygame.K_3):
                self.person_choice = key - pygame.K_1
            elif key in (pygame.K_4, pygame.K_5, pygame.K_6):
                self.place_choice = key - pygame.K_4
            elif key in (pygame.K_RETURN, pygame.K_SPACE):
                self.submit_deduction()
            elif key == pygame.K_q:
                self.mode = 'play'
        elif self.mode == 'result':
            if key in (pygame.K_RETURN, pygame.K_SPACE):
                if self.success:
                    self.reset()
                    self.mode = 'title'
                else:
                    self.mode = 'play'
        elif self.mode == 'pause':
            if key == pygame.K_RETURN:
                self.mode = 'play'
            elif key == pygame.K_r:
                self.reset()
        elif self.mode == 'help':
            if key in (pygame.K_RETURN, pygame.K_h, pygame.K_SPACE):
                self.mode = 'play'

    def shelf(self, rect):
        rounded(self.screen, (130, 111, 90), rect, 8)
        rect = pygame.Rect(rect)
        for i, x in enumerate(range(rect.x+12, rect.right-12, 17)):
            shade = [(153,105,87), (102,122,130), (159,144,101), (133,130,112)][i % 4]
            pygame.draw.rect(self.screen, shade, (x, rect.y+8, 12, rect.h-18), border_radius=2)
        pygame.draw.rect(self.screen, (90,79,66), (rect.x, rect.bottom-8, rect.w, 8), border_radius=2)

    def object_pin(self, position, label, found=False):
        px, py = map(int, position)
        pygame.draw.circle(self.screen, (255,255,248), (px,py), 17)
        pygame.draw.circle(self.screen, GREEN if found else BLUE, (px,py), 15, 2)
        self.draw_text('✓' if found else '?', px, py-1, 17, GREEN if found else BLUE, True, 'center')
        labelw = max(55, self.fonts.get(15).size(label)[0] + 15)
        rounded(self.screen, PANEL, (px-labelw//2, py+20, labelw, 25), 7, 1, BORDER)
        self.draw_text(label, px, py+32, 15, INK, align='center')

    def draw_npc(self, name, pos):
        x,y = pos
        outfit = {'학생': (88,126,164), '조교': (101,145,112), '사서': (156,109,107)}[name]
        pygame.draw.ellipse(self.screen, (177,171,155), (x-21,y+17,43,12))
        pygame.draw.circle(self.screen, outfit, (x,y+9), 21)
        pygame.draw.circle(self.screen, (236,203,173), (x,y-13), 14)
        pygame.draw.arc(self.screen, (64,55,50), (x-13,y-25,26,21), 0, 3.14, 4)
        self.draw_text(name, x, y+43, 17, INK, True, 'center')

    def draw_player(self):
        x,y = int(self.player.x),int(self.player.y)
        pygame.draw.ellipse(self.screen, (167,161,145), (x-19,y+19,38,12))
        pygame.draw.circle(self.screen, (76,101,138), (x,y+9), 20)
        pygame.draw.circle(self.screen, (248,213,184), (x,y-12), 14)
        pygame.draw.arc(self.screen, (66,53,43), (x-14,y-27,28,24), 0, 3.2, 5)
        pygame.draw.circle(self.screen, INK, (x-5,y-12), 1)
        pygame.draw.circle(self.screen, INK, (x+5,y-12), 1)
        pygame.draw.circle(self.screen, (254,247,229), (x,y+9), 3)
        self.draw_text('나', x, y+48, 17, INK, True, 'center')

    def draw_world(self):
        self.screen.fill(CREAM)
        pygame.draw.rect(self.screen, (235,236,230), (0,0,WIDTH,105))
        self.draw_text('도서관 열람실', 50, 20, 18, BLUE, True)
        self.draw_text('사라진 쪽지', 50, 47, 35, INK, True)
        found, total = self.case.progress()
        self.draw_text(f'단서 {found}/{total}   대화 {len(self.case.spoken)}/3', 1010, 56, 19, INK, True, 'topright')
        rounded(self.screen, WALL, WORLD.inflate(9,9), 17)
        rounded(self.screen, FLOOR, WORLD, 12)
        # 차분한 바닥 타일
        for xx in range(WORLD.left, WORLD.right, 55):
            pygame.draw.line(self.screen,(222,217,201),(xx,WORLD.top),(xx,WORLD.bottom),1)
        for yy in range(WORLD.top, WORLD.bottom, 55):
            pygame.draw.line(self.screen,(222,217,201),(WORLD.left,yy),(WORLD.right,yy),1)
        # 입구
        pygame.draw.rect(self.screen, (207,230,223), (459,596,130,17))
        self.draw_text('출입문', 525, 585, 14, MUTED, align='center')
        # 상단 책장
        self.shelf(OBSTACLES[0])
        self.shelf(OBSTACLES[1])
        self.draw_text('열람실', 525, 235, 21, MUTED, True, 'center')
        # 중앙 책상
        rounded(self.screen,(139,105,78),OBSTACLES[3],10)
        rounded(self.screen,(189,149,109),OBSTACLES[3].inflate(-13,-12),8)
        pygame.draw.rect(self.screen, (249,239,210),(492,356,40,25),border_radius=3)
        pygame.draw.line(self.screen,(113,112,110),(498,356),(511,351),2)
        # 안내 게시판
        rounded(self.screen, (174,121,87), OBSTACLES[6],7)
        rounded(self.screen, (237,223,198), OBSTACLES[6].inflate(-12,-10),4)
        self.draw_text('정리 안내',361,258,15,INK,True,'center')
        # 안내 데스크
        rounded(self.screen, (120,139,135), OBSTACLES[2], 9)
        rounded(self.screen, (194,209,199),OBSTACLES[2].inflate(-12,-13),8)
        self.draw_text('안내 데스크',835,180,17,INK,True,'center')
        pygame.draw.rect(self.screen, (252,249,236), (767,207,48,18),border_radius=3)
        pygame.draw.line(self.screen, (173,167,151), (770,213),(810,213),2)
        # 보관함
        rounded(self.screen, (156,156,143), OBSTACLES[4], 7)
        for xx in (820,889):
            rounded(self.screen,(223,224,214),(xx,353,62,44),4)
        self.draw_text('B-1',851,371,14,MUTED,True,'center')
        self.draw_text('B-2',922,371,14,MUTED,True,'center')
        # 휴지통
        rounded(self.screen, (115,130,125),OBSTACLES[5],12)
        rounded(self.screen, (85,104,101),OBSTACLES[5].inflate(-16,-15),10)
        # 작은 실내 식물
        pygame.draw.rect(self.screen, (169,130,104),(81,212,44,34),border_radius=5)
        for dx,dy in ((-9,-9),(7,-15),(0,-27),(16,-6)):
            pygame.draw.circle(self.screen, (90,143,111), (102+dx,218+dy), 14)
        # 조사 표시
        for key, pos, label in ITEMS:
            self.object_pin(pos,label,key in self.case.clues)
        for person, pos in NPCS:
            self.draw_npc(person,pos)
        self.draw_player()
        # 시선 범위 강조
        target = self.nearest()
        if target:
            kind, key, pos, label = target
            pygame.draw.circle(self.screen, GOLD, (int(pos[0]),int(pos[1])), 41, 2)
        pygame.draw.rect(self.screen, (249,249,245),(0,627,WIDTH,63))
        pygame.draw.line(self.screen,BORDER,(0,627),(WIDTH,627),2)
        if target:
            self.draw_text(f'E  {target[3]}  {"대화" if target[0]=="npc" else "조사"}', 52, 645, 20, BLUE, True)
        else:
            self.draw_text('WASD / 방향키  이동', 52, 645, 19, MUTED)
        self.draw_text('E 조사   N 노트   Q 추리   H 도움말   ESC 일시정지',1030,645,17,MUTED,align='topright')
        if time.monotonic() < self.feedback_until and self.mode == 'play':
            font = self.fonts.get(17)
            lines = self.wrap_lines(self.feedback,font,760)
            bh=30+len(lines)*27
            rounded(self.screen,(255,255,248),(188,97,775,bh),10,1,BORDER)
            for i,line in enumerate(lines):
                self.draw_text(line,207,112+i*27,17,INK)

    def shade(self, alpha=125):
        overlay = pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA)
        overlay.fill((14,24,35,alpha))
        self.screen.blit(overlay,(0,0))

    def card(self, rect, title, subtitle=None):
        r=pygame.Rect(rect)
        rounded(self.screen, PANEL, r,18,2,BORDER)
        self.draw_text(title,r.left+34,r.top+25,30,INK,True)
        if subtitle:
            self.draw_text(subtitle,r.left+34,r.top+75,17,MUTED)

    def draw_title(self):
        self.shade(125)
        card=pygame.Rect(190,105,700,476)
        self.card(card,'사라진 쪽지','도서관 · 2D 추리 게임')
        self.paragraph('책상에 놓아둔 중요한 쪽지가 사라졌다. 도서관에 남아 있는 세 사람의 이야기를 듣고, 물건과 기록을 조사해 쪽지의 행방을 밝혀 보자.',224,224,637,21,line_height=1.55)
        rounded(self.screen,(239,244,241),(224,357,637,79),10)
        self.draw_text('게임 방법',243,368,19,INK,True)
        self.draw_text('이동 WASD / 방향키     대화·조사 E     노트 N     추리 Q',243,402,17,INK)
        self.button('조사 시작  [Enter]',(224,467,408,68),lambda:self.reset(),primary=True,size=23)
        self.button('도움말 [H]',(651,467,210,68),lambda:setattr(self,'mode','help'),size=20)

    def draw_dialogue(self):
        self.shade(75)
        box=pygame.Rect(78,430,924,225)
        rounded(self.screen, PANEL, box,18,2,BORDER)
        rounded(self.screen, BLUE, (102,449,170,42),9)
        self.draw_text(self.dialogue_from,187,469,21,(255,255,255),True,'center')
        page=self.dialogue[self.dialogue_at]
        self.paragraph(page,106,511,853,22,line_height=1.6)
        self.draw_text(f'{self.dialogue_at+1}/{len(self.dialogue)}    E / Enter : 계속',964,625,16,MUTED,align='bottomright')

    def draw_notebook(self):
        self.shade(140)
        self.card((130,89,820,523),'수사 노트','발견한 기록을 검토하고, 인물들의 진술을 비교해 보자.')
        ids = [c for c in CLUES if c in self.case.clues]
        if not ids:
            self.draw_text('아직 발견한 단서가 없습니다.',166,236,20,MUTED)
        else:
            self.selected_clue = min(self.selected_clue,len(ids)-1)
            for i, c in enumerate(ids):
                ry=228+i*59
                rounded(self.screen, BLUE if i==self.selected_clue else (240,241,234),
                        (170,ry,255,49),9)
                self.draw_text(CLUES[c]['title'],190,ry+11,19,
                               (255,255,255) if i==self.selected_clue else INK,True)
            selected=CLUES[ids[self.selected_clue]]
            self.draw_text(selected['title'],463,232,23,INK,True)
            self.paragraph(selected['detail'],463,280,441,19,line_height=1.7)
        rounded(self.screen,(239,243,240),(455,452,446,90),10)
        self.draw_text('대화한 인물',473,469,18,INK,True)
        self.draw_text(' / '.join(p for p in PEOPLE if p in self.case.spoken) or '아직 없음',473,508,19,MUTED)
        self.button('돌아가기 [N]',(680,562,230,39),lambda:setattr(self,'mode','play'),size=17)

    def draw_deduction(self):
        self.shade(140)
        self.card((135,78,810,536),'최종 추리','쪽지를 옮긴 사람과 지금 있는 장소를 선택하세요.')
        self.draw_text('누가 쪽지를 옮겼을까?',171,188,22,INK,True)
        self.draw_text('쪽지는 지금 어디에 있을까?',568,188,22,INK,True)
        for i, person in enumerate(PEOPLE):
            self.button(f'{i+1}   {person}',(171,229+i*66,347,51),
                        lambda i=i:setattr(self,'person_choice',i), selected=i==self.person_choice)
        for i, place in enumerate(PLACES):
            self.button(f'{i+4}   {place}',(568,229+i*66,330,51),
                        lambda i=i:setattr(self,'place_choice',i),selected=i==self.place_choice)
        self.button('추리 제출 [Enter]',(170,494,533,69),self.submit_deduction,primary=True,size=23)
        self.button('조사로 돌아가기',(721,494,178,69),lambda:setattr(self,'mode','play'),size=18)

    def draw_result(self):
        self.shade(150)
        self.card((165,100,750,489),'사건 해결!' if self.success else '추리를 다시 살펴보자',
                  '맞힌 결론' if self.success else '선택한 답은 기록과 일치하지 않는다.')
        if self.success:
            self.draw_text('쪽지를 옮긴 사람: 사서',209,216,25,GREEN,True)
            self.draw_text('현재 위치: 분실물 보관함 B-2',209,258,24,GREEN,True)
            self.paragraph(case_explanation(),209,319,660,20,line_height=1.7)
            self.draw_text(f'추리 시도 횟수: {self.case.attempts}',209,449,18,MUTED)
            self.button('타이틀로 돌아가기 [Enter]',(209,506,660,55),
                        lambda:(self.reset(),setattr(self,'mode','title')),primary=True)
        else:
            self.draw_text(f'선택: {PEOPLE[self.person_choice]} / {PLACES[self.place_choice]}',209,205,22,RED,True)
            self.paragraph('도서관 정리 시간과 분실물 접수 대장을 다시 비교해 보자. 누군가 가져간 것은 맞지만, 도난인지 보관인지 구분하는 것이 중요하다.',209,275,660,21,line_height=1.8)
            self.draw_text(f'추리 시도 횟수: {self.case.attempts}',209,431,18,MUTED)
            self.button('조사 계속하기 [Enter]',(209,501,660,60),lambda:setattr(self,'mode','play'),primary=True)

    def draw_pause(self):
        self.shade(145)
        self.card((268,158,544,366),'잠깐 쉬는 중','게임 진행은 현재 위치에서 멈춰 있습니다.')
        self.button('이어하기 [Enter]',(313,302,454,62),lambda:setattr(self,'mode','play'),primary=True)
        self.button('처음부터 다시 조사 [R]',(313,383,454,60),self.reset)

    def draw_help(self):
        self.shade(150)
        self.card((216,96,648,505),'조작 방법','사라진 쪽지는 마우스 없이도 플레이할 수 있습니다.')
        instructions=[
            ('WASD / 방향키', '캐릭터 이동'),
            ('E', '가까운 사람과 대화하거나 물건 조사'),
            ('N', '수사 노트 열기 / 닫기'),
            ('Q', '최종 추리 (필요 단서 확보 후)'),
            ('1~3 / 4~6', '추리 선택지 변경'),
            ('Enter', '대사 넘기기 / 추리 제출'),
            ('ESC', '뒤로 가기 / 일시정지'),
            ('M', '효과음 켜기 / 끄기'),
        ]
        for i,(key,description) in enumerate(instructions):
            y=200+i*42
            self.draw_text(key,254,y,18,BLUE,True)
            self.draw_text(description,500,y,18,INK)
        self.button('게임으로 돌아가기',(253,544,575,43),lambda:setattr(self,'mode','play'),size=18)

    def draw(self):
        self.buttons.clear()
        self.draw_world()
        if self.mode == 'title':
            self.draw_title()
        elif self.mode == 'dialogue':
            self.draw_dialogue()
        elif self.mode == 'notebook':
            self.draw_notebook()
        elif self.mode == 'deduction':
            self.draw_deduction()
        elif self.mode == 'result':
            self.draw_result()
        elif self.mode == 'pause':
            self.draw_pause()
        elif self.mode == 'help':
            self.draw_help()
        pygame.display.flip()

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                self.handle_event(event)
            if self.mode == 'play':
                self.move(dt)
            self.draw()
        pygame.quit()
        return 0


from pixel_theme import install_skin
install_skin(Game)

def main():
    return Game().run()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception:
        # --windowed로 빌드한 EXE에서는 콘솔이 없으므로 오류 원인을 파일에 남긴다.
        import traceback
        log_path = Path.home() / 'LostNote_error.log'
        try:
            log_path.write_text(traceback.format_exc(), encoding='utf-8')
        except OSError:
            pass
        if sys.platform == 'win32':
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(
                    0,
                    f'게임 실행 중 오류가 발생했습니다.\n오류 기록: {log_path}',
                    '사라진 쪽지 - 실행 오류',
                    0x10
                )
            except Exception:
                pass
        raise
