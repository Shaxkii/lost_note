"""사라진 쪽지 - 게임의 사건 데이터와 추리 판정 로직.

Pygame 의존성이 없는 순수 Python 모듈로, 사건의 정답과 진행 조건을 테스트하기 쉽다.
"""
from dataclasses import dataclass, field

CASE_TITLE = '사라진 쪽지'
PEOPLE = ('학생', '조교', '사서')
PLACES = ('쓰레기통', '책 반납함', '분실물 보관함')
ANSWER = ('사서', '분실물 보관함')

CLUES = {
    'desk': {
        'title': '빈 책상',
        'short': '쪽지가 놓여 있던 자리',
        'detail': '책상 위에는 쪽지를 눌러 두었던 클립만 남아 있다. 접힌 쪽지의 모서리 자국이 보이지만, 누가 가져갔는지는 알 수 없다.',
    },
    'notice': {
        'title': '도서관 정리 안내',
        'short': '15:30 열람실 정리 공지',
        'detail': '안내문에는 오후 3시 30분부터 책상 위에 놓인 주인 없는 물건을 직원이 수거해 분실물 보관함으로 옮긴다고 적혀 있다.',
    },
    'bin': {
        'title': '비어 있는 휴지통',
        'short': '쪽지와 비슷한 종이는 없음',
        'detail': '휴지통 안에는 영수증과 빈 컵만 있다. 접힌 쪽지나 찢어진 종이 조각은 발견되지 않는다.',
    },
    'log': {
        'title': '분실물 접수 대장',
        'short': '15:38 접힌 종이 1장 접수',
        'detail': '접수 대장에는 "15:38 / 열람실 책상 / 접힌 종이 1장 / 접수자: 사서 / 보관 위치: B-2"라고 적혀 있다.',
    },
    'cabinet': {
        'title': '보관함 B-2',
        'short': '안에 접힌 쪽지가 보임',
        'detail': '분실물 보관함 B-2에 접힌 쪽지가 있다. 표지에는 사건 당일 작성한 동아리 모임 시간과 장소가 적혀 있다.',
    },
}

# 인물의 두 번째 대사는 'notice' 혹은 'log' 발견 후에 바뀐다.
DIALOGUE = {
    '학생': {
        'first': [
            '여기서 쪽지를 잃어버렸다고? 내가 아까 책상 위에 종이가 있는 건 봤어.',
            '그런데 정리 방송이 나오기 전에 열람실을 나갔으니, 그 뒤에 무슨 일이 있었는지는 몰라.',
        ],
        'later': [
            '정리 안내문을 찾았구나. 그때 안내 방송이 나온 건 기억나.',
            '나도 종이를 가져갔을 거라고 생각했지만, 그건 확인한 사실이 아니야.',
        ],
    },
    '조교': {
        'first': [
            '나는 3시 30분 무렵 복도에서 책을 정리했어. 책상 위 쪽지는 만지지 않았어.',
            '분실물에 관한 건 사서 선생님께 물어보는 게 좋겠다.',
        ],
        'later': [
            '접수 대장에 시간과 보관 위치가 남아 있다면 그 기록이 가장 확실하겠네.',
            '추측보다는 기록에 적힌 접수자와 장소를 확인해 봐.',
        ],
    },
    '사서': {
        'first': [
            '열람실 정리 시간에 주인이 없는 물건은 규정에 따라 분실물로 접수해요.',
            '실제 접수 여부와 보관 장소는 안내 데스크의 접수 대장을 확인해 주세요.',
        ],
        'later': [
            '접수 대장에서 B-2를 확인했군요. 분실물 보관함은 안내 데스크 오른편에 있어요.',
            '쪽지를 가져간 이유를 정확히 알고 싶다면 기록과 안내문을 함께 살펴보세요.',
        ],
    },
}

@dataclass
class CaseState:
    clues: set[str] = field(default_factory=set)
    spoken: set[str] = field(default_factory=set)
    attempts: int = 0
    solved: bool = False

    def discover(self, clue_id: str) -> bool:
        """처음 발견했다면 True; 이미 수집한 기록이면 False."""
        if clue_id not in CLUES:
            raise ValueError(f'존재하지 않는 단서: {clue_id}')
        already = clue_id in self.clues
        self.clues.add(clue_id)
        return not already

    def speak(self, person: str) -> list[str]:
        if person not in DIALOGUE:
            raise ValueError(f'존재하지 않는 인물: {person}')
        self.spoken.add(person)
        advanced = ('notice' in self.clues or 'log' in self.clues)
        return DIALOGUE[person]['later' if advanced else 'first'][:]

    @property
    def ready(self) -> bool:
        # 필수적인 4개 단서를 읽고 최소 2명 이상 진술을 들어야 추리할 수 있음
        required = {'desk', 'notice', 'log', 'cabinet'}
        return required.issubset(self.clues) and len(self.spoken) >= 2

    def ready_reason(self) -> str:
        if self.ready:
            return '필요한 진술과 기록이 준비됐다. 이제 추리할 수 있다.'
        missing = []
        names = {'desk': '책상', 'notice': '정리 안내문', 'log': '접수 대장', 'cabinet': '분실물 보관함'}
        for c in ('desk', 'notice', 'log', 'cabinet'):
            if c not in self.clues:
                missing.append(names[c])
        if len(self.spoken) < 2:
            missing.append(f'인물 대화 {2-len(self.spoken)}명')
        return '아직 조사할 것이 남았다: ' + ', '.join(missing)

    def deduce(self, person: str, place: str) -> bool:
        if person not in PEOPLE or place not in PLACES:
            raise ValueError('선택지가 올바르지 않습니다.')
        if not self.ready:
            raise RuntimeError(self.ready_reason())
        self.attempts += 1
        self.solved = (person, place) == ANSWER
        return self.solved

    def progress(self) -> tuple[int, int]:
        return len(self.clues), len(CLUES)


def case_explanation() -> str:
    return ('열람실 정리 안내에 따라 사서가 주인 없는 쪽지를 수거했다. '
            '15:38 분실물 접수 대장에는 접수자가 사서, 보관 위치가 B-2로 적혀 있다. '
            '쪽지는 분실물 보관함에 있으며 도난 사건은 아니었다.')
