"""사라진 쪽지 - 오리지널 도트 그래픽과 레트로 추리 UI.

메인 게임의 이동/충돌/대화/추리 판정은 건드리지 않고 화면 렌더링만 교체한다.
캐릭터 원본 이미지는 build_pixel_assets.py로 제작한 자작 픽셀 아트다.
"""
from pathlib import Path
import math
import time
import pygame

ROOT = Path(__file__).resolve().parent
INK=(33,42,58)
NIGHT=(30,40,54)
NIGHT2=(44,60,75)
IVORY=(251,245,225)
PAPER=(249,243,222)
DUST=(203,192,165)
BROWN=(131,90,67)
BROWN2=(177,125,82)
FLOOR=(204,176,132)
FLOOR2=(216,190,148)
FLOOR3=(194,163,122)
MOSS=(97,133,114)
MOSS2=(137,167,135)
COPPER=(223,170,106)
MUTE=(107,110,103)
WHITE=(255,253,238)
NAMES={'학생':'student','조교':'assistant','사서':'librarian'}

class PixelSkin:
    def __init__(self, game):
        self.g=game
        self.s=game.screen
        self.sheets={}
        self.portraits={}
        self.sprites={}
        for nm in ('player','student','assistant','librarian'):
            atlas=pygame.image.load(str(ROOT/'assets'/f'{nm}_sheet.png')).convert_alpha()
            self.portraits[nm]=pygame.image.load(str(ROOT/'assets'/f'{nm}_portrait_pixel.png')).convert_alpha()
            for d in range(4):
                for f in range(3):
                    source=pygame.Rect(f*24,d*32,24,32)
                    self.sprites[nm,d,f]=atlas.subsurface(source).copy()
        self.cache={}
        self.floor_surf=self.make_floor()

    def block(self, rect, color, stroke=None, border=3):
        r=pygame.Rect(rect)
        pygame.draw.rect(self.s,color,r)
        if stroke:
            pygame.draw.rect(self.s,stroke,r,border)

    def text(self, string, x, y, size=19, color=INK, bold=False, align='topleft'):
        return self.g.draw_text(string,x,y,size,color,bold,align)

    def line(self, start, end, color=INK, w=2):
        pygame.draw.line(self.s,color,start,end,w)

    def panel(self,rect,bg=PAPER,border=INK):
        x,y,w,h=map(int,rect)
        self.block((x+7,y+7,w,h),(13,22,34))
        self.block((x,y,w,h),bg,border,4)
        self.line((x+11,y+10),(x+w-12,y+10),WHITE,2)
        self.block((x+6,y+6,5,5),COPPER)
        self.block((x+w-11,y+6,5,5),COPPER)
        self.block((x+6,y+h-11,5,5),COPPER)
        self.block((x+w-11,y+h-11,5,5),COPPER)

    def shade(self,alpha=165):
        overlay=pygame.Surface((1080,690),pygame.SRCALPHA)
        overlay.fill((16,23,32,alpha))
        self.s.blit(overlay,(0,0))

    def tag(self, label, rect, bg=NIGHT2, fg=IVORY, size=17):
        r=pygame.Rect(rect)
        self.block(r,bg,INK,2)
        self.text(label,r.centerx,r.centery,size,fg,True,'center')

    def button(self,label,rect,callback,selected=False,primary=False,size=20):
        r=pygame.Rect(rect)
        hovered=r.collidepoint(pygame.mouse.get_pos())
        bg=MOSS if (primary or selected) else (WHITE if hovered else IVORY)
        fg=WHITE if (primary or selected) else NIGHT
        if hovered: bg=(117,152,125) if (primary or selected) else (255,250,235)
        self.block((r.x+4,r.y+5,r.w,r.h),NIGHT)
        self.block(r,bg,NIGHT,3)
        self.block((r.x+7,r.y+7,5,5),COPPER if primary else DUST)
        self.text(label,r.centerx,r.centery,size,fg,True,'center')
        self.g.buttons.append((r,callback))

    def make_floor(self):
        surf=pygame.Surface((976,474))
        surf.fill(FLOOR)
        for yy in range(0,474,30):
            pygame.draw.line(surf,FLOOR3,(0,yy),(976,yy),2)
            for xx in range(-80+(yy//30%2)*55,980,110):
                pygame.draw.line(surf,FLOOR3,(xx,yy),(xx,yy+30),2)
                pygame.draw.rect(surf,FLOOR2,(xx+9,yy+8,14,2))
                pygame.draw.rect(surf,FLOOR2,(xx+45,yy+17,11,2))
        return surf

    def shelf(self,rect):
        x,y,w,h=pygame.Rect(rect)
        self.block((x,y+7,w,h),NIGHT)
        self.block((x,y,w,h),BROWN,INK,4)
        self.block((x+5,y+4,w-10,7),BROWN2)
        for k,xx in enumerate(range(x+9,x+w-10,13)):
            palette=((92,125,128),(159,108,89),(159,141,100),(117,127,104),(174,150,135))
            color=palette[k%len(palette)]
            height=20+(k%3)*4
            self.block((xx,y+16,10,height),color,INK,1)
            self.block((xx+2,y+19,6,3),COPPER if k%4==0 else IVORY)
        self.block((x+2,y+h-10,w-4,8),(105,69,51))

    def plant(self,x,y):
        self.block((x-15,y,30,26),BROWN2,INK,3)
        self.block((x-21,y-4,42,8),BROWN,INK,2)
        for dx,dy,w,h in [(-18,-20,18,18),(-8,-33,19,23),(9,-26,18,21),(-9,-18,25,18)]:
            self.block((x+dx,y+dy,w,h),MOSS,INK,2)
            self.block((x+dx+4,y+dy+4,7,6),MOSS2)

    def sprite(self,name,x,y,direction=0,frame=1,scale=3):
        key=(name,direction,frame,scale)
        if key not in self.cache:
            img=self.sprites[name,direction,frame]
            self.cache[key]=pygame.transform.scale(img,(24*scale,32*scale))
        pic=self.cache[key]
        self.s.blit(pic,pic.get_rect(midbottom=(round(x),round(y)+42)))

    def portrait(self,name,centerx,centery,scale=3):
        key=('portrait',name,scale)
        if key not in self.cache:
            img=self.portraits[name]
            self.cache[key]=pygame.transform.scale(img,(72*scale,76*scale))
        pic=self.cache[key]
        self.s.blit(pic,pic.get_rect(center=(centerx,centery)))

    def npc(self,name,pos,near=False):
        x,y=pos
        self.block((x-23,y+28,46,8),(134,107,83))
        self.sprite(NAMES[name],x,y,0,1)
        w=max(56,self.g.fonts.get(16,True).size(name)[0]+26)
        self.tag(name,(x-w//2,y+40,w,27),NIGHT2,IVORY,16)
        if near:
            self.tag('E',(x-15,y-84,30,29),MOSS,WHITE,17)

    def player(self):
        g=self.g;x,y=g.player
        keys=pygame.key.get_pressed()
        dx=int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT]))-int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        dy=int(bool(keys[pygame.K_s] or keys[pygame.K_DOWN]))-int(bool(keys[pygame.K_w] or keys[pygame.K_UP]))
        if dx or dy:
            if abs(dx)>abs(dy):g.facing=3 if dx>0 else 2
            else:g.facing=0 if dy>0 else 1
            frame=[0,1,2,1][(pygame.time.get_ticks()//165)%4]
        else:frame=1
        direction=getattr(g,'facing',0)
        self.block((x-23,y+28,46,8),(135,105,76))
        self.sprite('player',x,y,direction,frame)
        self.tag('나',(x-23,y+40,46,24),MOSS,WHITE,14)

    def pin(self,pos,label,found,near=False):
        x,y=pos
        # 조사 포인트는 캐릭터보다 작게 표시하여 타일맵을 가리지 않는다.
        color=MOSS if found else COPPER
        self.block((x-12,y-13,24,24),NIGHT)
        self.block((x-9,y-10,18,18),color)
        self.text('V' if found else '!',x,y-1,16,NIGHT,True,'center')
        if near:
            w=max(84,self.g.fonts.get(17).size(label)[0]+32)
            self.tag(label,(x-w//2,y+15,w,27),NIGHT2,IVORY,16)

    def world(self):
        g=self.g;s=self.s
        s.fill(NIGHT)
        self.block((0,0,1080,112),NIGHT)
        self.block((30,25,12,55),COPPER)
        self.text('도서관 사건 기록  /  01',58,14,15,(198,196,171),True)
        self.text('사라진 쪽지',58,43,36,WHITE,True)
        cnt,total=g.case.progress()
        self.tag(f'단서  {cnt}/{total}',(756,40,130,39),NIGHT2,IVORY,18)
        self.tag(f'진술  {len(g.case.spoken)}/3',(898,40,150,39),NIGHT2,IVORY,18)
        self.block((34,112,1012,508),NIGHT2)
        self.block((44,117,992,494),(225,202,165),INK,5)
        s.blit(self.floor_surf,(52,126))
        # 창문과 채광/벽면
        self.block((53,125,975,28),(166,177,156))
        for px in (110,594):
            self.block((px,125,132,29),(137,171,175),INK,3)
            self.block((px+6,131,120,14),(191,215,207))
            self.block((px+65,126,4,25),INK)
        for px in (140,620):
            fog=pygame.Surface((174,135),pygame.SRCALPHA)
            fog.fill((255,246,213,28))
            s.blit(fog,(px,154))
        self.shelf((145,164,170,50)); self.shelf((358,164,202,50))
        # 책상과 종이
        self.block((443,349,163,81),(97,68,52),INK,4)
        self.block((443,340,163,81),BROWN2,INK,4)
        for px,py in ((467,355),(516,367),(549,349)):
            self.block((px,py,28,20),IVORY,INK,2)
            self.line((px+5,py+8),(px+23,py+8),DUST,2)
        self.block((481,407,82,5),BROWN)
        # 안내 게시판
        self.block((308,243,106,54),BROWN,INK,4)
        self.block((315,250,92,39),IVORY,DUST,3)
        self.text('15:30',360,253,15,BROWN,True,'center')
        for yy in (273,280):self.line((331,yy),(393,yy),DUST,2)
        # 안내 데스크
        self.block((742,170,194,74),(76,109,99),INK,4)
        self.block((742,162,194,67),MOSS2,INK,4)
        self.block((754,189,71,29),IVORY,INK,2)
        self.line((763,199),(816,199),DUST,2)
        self.block((848,186,55,31),NIGHT,INK,3)
        self.block((854,192,42,17),(142,173,156))
        self.text('안내 데스크',834,169,14,NIGHT,True,'center')
        # B-2 보관함
        self.block((814,347,145,58),(100,118,113),INK,4)
        for i in range(2):
            xx=821+69*i
            self.block((xx,353,61,44),(188,205,191),INK,2)
            self.block((xx+47,369,5,9),BROWN)
            self.text(f'B-{i+1}',xx+30,361,15,NIGHT,True,'center')
        # 휴지통
        self.block((117,407,75,63),(92,119,111),INK,4)
        self.block((130,417,49,34),NIGHT)
        for xx in (140,151,162):self.block((xx,421,3,27),(130,157,148))
        self.plant(96,228)
        # 입구
        self.block((464,595,126,9),NIGHT)
        self.text('출입구',527,585,13,IVORY,True,'center')
        # 세계 내부의 인물과 물건
        near=g.nearest()
        for key,pos,label in g.ITEMS:
            self.pin(pos,label,key in g.case.clues,bool(near and near[0]=='clue' and near[1]==key))
        for nm,pos in g.NPCS:self.npc(nm,pos,bool(near and near[0]=='npc' and near[1]==nm))
        self.player()
        # 하단 조작바
        self.block((0,621,1080,69),NIGHT)
        self.block((0,622,1080,4),COPPER)
        if near:
            self.tag('E',(43,644,39,33),MOSS,WHITE)
            self.text(f'{near[3]}  {"대화" if near[0]=="npc" else "조사"}',93,648,18,WHITE,True)
        else:self.text('WASD / 방향키  이동',45,649,18,WHITE,True)
        self.text('E 조사    N 수사노트    Q 추리    H 도움말    ESC',1033,651,17,(205,206,194),align='topright')
        if time.monotonic()<g.feedback_until and g.mode=='play':
            self.panel((213,107,658,61))
            g.paragraph(g.feedback,234,123,609,17,INK,1.4,max_lines=2)

    def title(self):
        g=self.g
        self.shade(200)
        self.panel((85,83,911,529))
        self.block((113,115,560,6),COPPER)
        self.text('L I B R A R Y   M Y S T E R Y',121,144,18,MOSS,True)
        self.text('사라진 쪽지',118,195,56,NIGHT,True)
        self.text('도서관에서 시작되는 작은 추리',123,276,23,MUTE)
        self.line((120,321),(585,321),DUST,3)
        g.paragraph('책상에 두었던 쪽지가 사라졌다.\n세 사람의 진술과 다섯 단서를 조사하여\n쪽지의 행방을 밝혀보자.',120,353,510,20,INK,1.5)
        g.button('조사 시작  [ENTER]',(120,506,308,59),lambda:g.reset(),primary=True,size=22)
        g.button('조작 방법 [H]',(444,506,185,59),lambda:setattr(g,'mode','help'),size=19)
        self.block((664,131,285,428),(226,214,185),INK,3)
        self.block((671,139,271,414),(240,226,195))
        self.portrait('student',786,324,3)
        self.portrait('librarian',856,382,3)
        self.portrait('player',741,407,3)
        self.tag('CASE 001',(715,515,175,31),NIGHT2,IVORY,16)

    def dialogue(self):
        g=self.g
        self.shade(127)
        who=g.dialogue_from
        self.panel((252,422,772,233))
        self.block((272,438,735,4),COPPER)
        name=who if who in NAMES else '조사 기록'
        self.tag(name,(287,399,194,44),MOSS if who in NAMES else BROWN,IVORY,20)
        if who in NAMES:
            self.panel((61,365,186,285),(227,212,177))
            self.portrait(NAMES[who],155,505,3)
        else:
            self.panel((61,441,188,208),(227,212,177))
            self.tag('!',(125,486,63,61),COPPER,NIGHT,28)
            self.text('EVIDENCE',156,578,16,NIGHT,True,'center')
        g.paragraph(g.dialogue[g.dialogue_at],285,480,697,21,INK,1.65,max_lines=4)
        self.text(f'{g.dialogue_at+1} / {len(g.dialogue)}',286,619,16,MUTE)
        self.text('E / ENTER  다음',980,620,16,MOSS,True,'topright')

    def notebook(self):
        g=self.g
        self.shade(185)
        self.panel((106,75,867,552))
        self.block((111,79,857,83),NIGHT2)
        self.text('수사 노트',145,100,31,WHITE,True)
        self.text(f'발견한 단서  {len(g.case.clues)} / 5',931,109,17,COPPER,True,'topright')
        self.block((145,182,281,368),(227,217,189),INK,2)
        ids=[c for c in g.CLUES if c in g.case.clues]
        if not ids:self.text('아직 발견한 단서가 없다.',162,237,20,MUTE)
        else:
            g.selected_clue=min(g.selected_clue,len(ids)-1)
            for i,key in enumerate(ids):
                y=228+i*59
                chosen=i==g.selected_clue
                self.block((170,y,255,49),MOSS if chosen else IVORY,INK,2)
                self.text(g.CLUES[key]['title'],190,y+12,18,WHITE if chosen else INK,True)
            clue=g.CLUES[ids[g.selected_clue]]
            self.text(clue['title'],469,216,24,NIGHT,True)
            self.line((467,260),(915,260),DUST,3)
            g.paragraph(clue['detail'],469,283,442,19,INK,1.7,max_lines=6)
        self.block((459,460,464,81),(223,224,202),INK,2)
        self.text('대화한 인물',471,473,16,MOSS,True)
        self.text(' / '.join(p for p in g.PEOPLE if p in g.case.spoken) or '아직 없음',471,507,18,INK)
        g.button('수사 노트 닫기 [N]',(673,571,248,38),lambda:setattr(g,'mode','play'),size=17)

    def deduction(self):
        g=self.g
        self.shade(190)
        self.panel((111,75,858,552))
        self.text('사건의 결론',148,106,34,NIGHT,True)
        self.text('누가 쪽지를 옮겼으며, 어디에 보관되어 있을까?',149,158,18,MUTE)
        self.line((148,195),(935,195),DUST,3)
        self.text('01  의심되는 인물',169,207,19,MOSS,True)
        self.text('02  쪽지의 위치',565,207,19,MOSS,True)
        for i,person in enumerate(g.PEOPLE):
            g.button(f'{i+1}   {person}',(170,246+i*66,345,51),lambda i=i:setattr(g,'person_choice',i),selected=i==g.person_choice,size=20)
            self.sprite(NAMES[person],210,244+i*66,0,1,1)
        for i,place in enumerate(g.PLACES):
            g.button(f'{i+4}   {place}',(565,246+i*66,345,51),lambda i=i:setattr(g,'place_choice',i),selected=i==g.place_choice,size=20)
        g.button('추리 제출 [ENTER]',(169,500,542,65),g.submit_deduction,primary=True,size=22)
        g.button('조사로 돌아가기',(727,500,183,65),lambda:setattr(g,'mode','play'),size=17)

    def result(self):
        g=self.g
        self.shade(195)
        self.panel((163,91,754,501))
        self.tag('CASE CLOSED' if g.success else 'RETRY',(204,126,175,39),MOSS if g.success else (150,100,87),WHITE,17)
        self.text('사건 해결!' if g.success else '다시 추리해 보자',205,193,40,NIGHT,True)
        if g.success:
            self.text('쪽지를 옮긴 사람 : 사서',205,268,23,MOSS,True)
            self.text('쪽지의 위치 : 분실물 보관함 B-2',205,303,23,MOSS,True)
            g.paragraph(g.case_explanation(),205,358,656,18,INK,1.6,max_lines=4)
            g.button('다시 플레이 [ENTER]',(205,518,661,56),lambda:(g.reset(),setattr(g,'mode','title')),primary=True,size=21)
        else:
            self.text(f'선택 : {g.PEOPLE[g.person_choice]} / {g.PLACES[g.place_choice]}',205,274,23,(152,91,80),True)
            g.paragraph('분실물 접수 대장에 남은 이름과 보관 위치를 다시 비교해 보자. 추리 결과를 바꾸어 재도전할 수 있다.',205,348,656,20,INK,1.7,max_lines=4)
            g.button('조사 계속하기 [ENTER]',(205,518,661,56),lambda:setattr(g,'mode','play'),primary=True,size=21)

    def pause(self):
        g=self.g
        self.shade(195)
        self.panel((269,149,544,391))
        self.text('잠시 멈춤',309,208,37,NIGHT,True)
        self.text('조사 중이던 위치와 단서는 그대로 유지된다.',312,277,19,MUTE)
        g.button('조사 계속하기 [ENTER]',(311,334,457,65),lambda:setattr(g,'mode','play'),primary=True)
        g.button('처음부터 시작 [R]',(311,416,457,61),g.reset)

    def help(self):
        g=self.g
        self.shade(195)
        self.panel((211,78,657,547))
        self.text('조작 방법',248,113,33,NIGHT,True)
        rows=[('WASD / 방향키','이동'),('E','인물 대화 / 단서 조사'),('N','수사 노트'),('Q','추리 화면'),('1~6','정답 선택'),('ENTER','대사 넘기기 / 확인'),('ESC','메뉴 뒤로 / 일시정지'),('M','효과음 켜기 / 끄기')]
        for i,(key,val) in enumerate(rows):
            y=180+i*44
            self.tag(key,(249,y,198,34),(229,222,199),NIGHT,16)
            self.text(val,472,y+6,19,INK)
        g.button('게임으로 돌아가기',(248,565,569,42),lambda:setattr(g,'mode','play'),size=18)


def install_skin(Game):
    """기존 Game의 로직은 유지한 채 렌더링 함수만 교체한다."""
    def sk(g):
        if not hasattr(g,'_pixel_skin'): g._pixel_skin=PixelSkin(g)
        return g._pixel_skin
    def b(g,label,rect,callback,selected=False,primary=False,size=20):
        sk(g).button(label,rect,callback,selected,primary,size)
    Game.button=b
    for meth,target in [('draw_world','world'),('draw_title','title'),('draw_dialogue','dialogue'),('draw_notebook','notebook'),('draw_deduction','deduction'),('draw_result','result'),('draw_pause','pause'),('draw_help','help')]:
        setattr(Game,meth,lambda g,target=target:getattr(sk(g),target)())
