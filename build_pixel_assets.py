"""사라진 쪽지의 오리지널 픽셀 캐릭터 그림을 만드는 선택적 도구.
게임 실행 시에는 필요하지 않으며, Pillow 설치 후 별도로 다시 그릴 때만 사용한다.
"""
from PIL import Image, ImageDraw
from pathlib import Path
OUT = Path(__file__).resolve().parent / 'assets'
OUT.mkdir(exist_ok=True)

D=(29,35,48)
SKIN=(242,212,190)
SKIN2=(219,177,153)
CHARACTERS={
 'player':{'hair':(39,55,76),'hairlight':(71,111,140),'shirt':(229,232,223),'accent':(81,142,163),'pants':(71,88,110),'shoe':(46,56,72),'style':'fringe','eyes':D},
 'student':{'hair':(128,76,55),'hairlight':(179,114,82),'shirt':(183,117,74),'accent':(226,177,111),'pants':(77,83,99),'shoe':(53,56,61),'style':'messy','eyes':D},
 'assistant':{'hair':(75,70,61),'hairlight':(126,108,81),'shirt':(102,135,119),'accent':(217,202,153),'pants':(69,85,81),'shoe':(54,56,58),'style':'part','eyes':D},
 'librarian':{'hair':(61,56,76),'hairlight':(111,97,116),'shirt':(139,121,150),'accent':(237,219,203),'pants':(86,83,107),'shoe':(61,57,65),'style':'bun','eyes':D},
}

def character_frame(name, direction, walk):
 p=CHARACTERS[name]; im=Image.new('RGBA',(24,32),(0,0,0,0)); a=ImageDraw.Draw(im)
 def r(box,col):a.rectangle(box,fill=col)
 hair=p['hair'];lite=p['hairlight'];shirt=p['shirt'];acc=p['accent'];pants=p['pants']
 # outline and moving shoes
 foot=walk-1
 r((6+max(0,foot),26,10+max(0,foot),30),D)
 r((13+min(0,foot),26,17+min(0,foot),30),D)
 r((7+max(0,foot),26,9+max(0,foot),29),pants)
 r((14+min(0,foot),26,16+min(0,foot),29),pants)
 r((5,17,19,27),D);r((7,18,17,25),shirt)
 r((3,18,6,25),D);r((17,18,20,25),D)
 r((4,19,5,24),SKIN);r((18,19,19,24),SKIN)
 r((8,24,16,25),acc)
 r((9,18,14,20),acc)
 if direction=='back':
  r((5,4,18,17),D);r((6,5,17,16),hair);r((7,6,10,8),lite)
  if p['style']=='bun':r((3,7,7,12),D);r((4,8,6,11),hair)
  r((8,19,15,22),acc)
 elif direction in ('left','right'):
  r((5,4,17,17),D);r((6,5,16,16),hair)
  r((8,8,18,17),D);r((9,9,17,16),SKIN)
  r((8,6,15,10),hair);r((7,5,13,7),lite)
  xx=10 if direction=='left' else 15
  r((xx,12,xx+1,12),D)
  if direction=='left':r((6,12,7,14),hair)
  else:r((17,12,18,14),hair)
 else:
  r((5,4,18,17),D);r((6,5,17,16),hair)
  r((7,8,17,17),D);r((8,8,16,16),SKIN)
  # hair fringe with different silhouettes
  if p['style']=='fringe':
   r((6,5,17,9),hair);r((6,7,10,11),hair);r((13,6,15,9),lite);r((9,5,10,6),lite)
  elif p['style']=='messy':
   r((4,5,7,8),hair);r((7,3,11,7),hair);r((12,4,18,8),hair)
   r((7,5,10,6),lite)
  elif p['style']=='part':
   r((6,5,17,8),hair);r((7,8,9,10),hair);r((15,8,17,11),hair)
   r((11,5,13,5),lite)
  else:
   r((4,7,8,12),hair);r((6,5,17,9),hair);r((3,7,6,12),D)
   r((8,5,11,6),lite)
  r((9,12,10,12),D);r((14,12,15,12),D)
  if name=='assistant':
   r((7,11,11,14),D);r((13,11,17,14),D);r((8,12,10,13),SKIN);r((14,12,16,13),SKIN);r((11,12,13,12),D)
   r((9,12,9,12),D);r((15,12,15,12),D)
  else:r((12,15,13,15),SKIN2)
  if name=='student':r((16,14,17,14),(206,126,111))
  if name=='librarian':r((5,14,7,18),hair);r((17,13,19,18),hair)
 return im

def bust(name):
 p=CHARACTERS[name]; im=Image.new('RGBA',(72,76),(0,0,0,0));a=ImageDraw.Draw(im)
 def r(box,c):a.rectangle(box,fill=c)
 hair=p['hair'];lite=p['hairlight'];shirt=p['shirt'];acc=p['accent']
 # back hair
 r((18,7,54,59),D);r((20,9,52,56),hair)
 if p['style']=='bun':
  r((12,17,24,31),D);r((13,18,22,29),hair)
 # shoulders outline
 r((9,57,63,75),D);r((13,59,59,75),shirt)
 r((25,55,47,65),D);r((27,55,45,63),SKIN2)
 r((28,56,44,60),SKIN)
 r((31,60,41,69),acc)
 r((21,25,51,53),D);r((23,26,49,52),SKIN)
 r((24,48,48,53),SKIN2)
 r((26,49,46,51),SKIN)
 if p['style']=='fringe':
  r((17,11,55,26),D);r((19,12,53,24),hair)
  r((19,20,28,34),hair);r((39,16,50,27),hair)
  r((27,14,37,16),lite);r((47,18,51,20),lite)
 elif p['style']=='messy':
  r((16,11,26,17),D);r((20,7,32,13),D);r((31,9,44,12),D)
  r((19,11,53,24),hair);r((18,19,26,31),hair)
  r((25,11,32,13),lite)
 elif p['style']=='part':
  r((18,10,55,26),D);r((20,11,53,23),hair)
  r((19,22,26,36),hair);r((46,22,53,31),hair)
  r((35,11,39,15),lite)
 else:
  r((15,16,22,30),D);r((17,10,55,27),D);r((19,12,53,24),hair)
  r((20,24,24,46),hair);r((49,23,55,49),hair)
  r((29,13,38,15),lite)
 # eyes and face marks
 r((28,34,32,35),D);r((41,34,45,35),D)
 r((30,36,31,36),(93,72,82));r((42,36,43,36),(93,72,82))
 r((35,43,38,44),SKIN2)
 r((29,46,32,46),(228,172,158));r((43,46,46,46),(228,172,158))
 if name=='assistant':
  r((24,32,34,38),D);r((39,32,49,38),D)
  r((26,34,32,36),SKIN);r((41,34,47,36),SKIN);r((34,34,39,34),D)
  r((29,34,31,35),D);r((43,34,45,35),D)
 if name=='librarian':
  r((35,16,38,18),lite)
 return im

for nm in CHARACTERS:
 atlas=Image.new('RGBA',(72,128),(0,0,0,0))
 for yi,direction in enumerate(('front','back','left','right')):
  for xi,frame in enumerate((0,1,2)):
   atlas.paste(character_frame(nm,direction,frame),(xi*24,yi*32))
 atlas.save(OUT/f'{nm}_sheet.png')
 bust(nm).save(OUT/f'{nm}_portrait_pixel.png')
print('Built',len(CHARACTERS)*2,'original pixel PNG assets')
