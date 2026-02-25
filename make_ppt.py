from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── 색상 팔레트 ──────────────────────────────────────────
DARK_NAVY   = RGBColor(0x1A, 0x1A, 0x2E)   # 배경
NAVY        = RGBColor(0x16, 0x21, 0x3E)   # 카드 배경
BLUE        = RGBColor(0x0F, 0x3A, 0x6E)   # 강조 박스
CYAN        = RGBColor(0x00, 0xB4, 0xD8)   # 포인트 색
LIGHT_CYAN  = RGBColor(0x90, 0xE0, 0xEF)   # 서브 포인트
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY  = RGBColor(0xCC, 0xCC, 0xCC)
GREEN       = RGBColor(0x2D, 0xD4, 0x91)
YELLOW      = RGBColor(0xFF, 0xD1, 0x66)
RED         = RGBColor(0xFF, 0x6B, 0x6B)
ORANGE      = RGBColor(0xFF, 0x99, 0x44)

W = Inches(13.33)
H = Inches(7.5)


def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs


def blank_slide(prs):
    blank_layout = prs.slide_layouts[6]
    return prs.slides.add_slide(blank_layout)


def bg(slide, color=DARK_NAVY):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def box(slide, x, y, w, h, fill_color=NAVY, line_color=None, line_width=Pt(1)):
    from pptx.util import Pt
    shape = slide.shapes.add_shape(1, x, y, w, h)  # MSO_SHAPE_TYPE.RECTANGLE
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape


def txt(slide, text, x, y, w, h, font_size=Pt(14), color=WHITE,
        bold=False, align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(x, y, w, h)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = font_size
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    return txBox


def badge(slide, text, x, y, color=CYAN):
    b = box(slide, x, y, Inches(1.8), Inches(0.35), fill_color=color)
    b.line.fill.background()
    txt(slide, text, x, y, Inches(1.8), Inches(0.35),
        font_size=Pt(11), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)


def divider(slide, y, color=CYAN):
    line = slide.shapes.add_shape(1, Inches(0.4), y, Inches(12.5), Pt(2))
    line.fill.solid()
    line.fill.fore_color.rgb = color
    line.line.fill.background()


# ══════════════════════════════════════════════════════════
# 슬라이드 1 — 표지
# ══════════════════════════════════════════════════════════
def slide_01_cover(prs):
    sl = blank_slide(prs)
    bg(sl, DARK_NAVY)

    # 배경 장식 — 큰 원
    c1 = box(sl, Inches(9), Inches(-1), Inches(5), Inches(5), fill_color=BLUE)
    c1.line.fill.background()

    # 태그라인
    txt(sl, "Spring Boot 학습 프로젝트", Inches(1.2), Inches(1.6), Inches(8), Inches(0.5),
        font_size=Pt(16), color=CYAN, bold=False)

    # 메인 타이틀
    txt(sl, "JWT + Spring Security", Inches(1.2), Inches(2.1), Inches(10), Inches(1.1),
        font_size=Pt(48), color=WHITE, bold=True)
    txt(sl, "프로젝트 구조 설명", Inches(1.2), Inches(3.1), Inches(10), Inches(0.8),
        font_size=Pt(32), color=LIGHT_CYAN, bold=False)

    divider(sl, Inches(4.0), CYAN)

    # 기술 뱃지
    badges = [("Spring Boot 3.2", CYAN), ("Spring Security", GREEN),
              ("JWT", YELLOW), ("JPA", ORANGE), ("MyBatis", LIGHT_CYAN),
              ("Redis", RED)]
    for i, (label, c) in enumerate(badges):
        badge(sl, label, Inches(1.2 + i * 2.0), Inches(4.3), c)

    txt(sl, "화면은 세션(Session)  ·  API는 JWT(Token) 로 인증을 분리한 하이브리드 설계",
        Inches(1.2), Inches(5.2), Inches(11), Inches(0.5),
        font_size=Pt(14), color=LIGHT_GRAY, italic=True, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════
# 슬라이드 2 — 목차
# ══════════════════════════════════════════════════════════
def slide_02_toc(prs):
    sl = blank_slide(prs)
    bg(sl)

    txt(sl, "목  차", Inches(0.6), Inches(0.3), Inches(5), Inches(0.6),
        font_size=Pt(28), color=WHITE, bold=True)
    divider(sl, Inches(1.0), CYAN)

    items = [
        ("01", "프로젝트 개요",        "무엇을 만든 프로젝트인가?",          CYAN),
        ("02", "기술 스택",             "사용 기술과 역할 정리",               GREEN),
        ("03", "인증 전략",             "세션 vs JWT — 왜 나눴는가?",          YELLOW),
        ("04", "패키지 구조",           "폴더 / 클래스 구성 한눈에 보기",      ORANGE),
        ("05", "요청 흐름 (Flow)",      "화면 요청 · API 요청 처리 단계",      LIGHT_CYAN),
        ("06", "보안 기능",             "Redis 활용 4가지 보안 장치",          RED),
        ("07", "API 목록",              "엔드포인트 전체 정리",                CYAN),
        ("08", "실행 방법",             "Redis → Spring Boot 순서",            GREEN),
    ]

    cols = 2
    for i, (num, title, sub, c) in enumerate(items):
        col = i % cols
        row = i // cols
        cx = Inches(0.7 + col * 6.3)
        cy = Inches(1.3 + row * 1.4)

        box(sl, cx, cy, Inches(5.8), Inches(1.15), fill_color=NAVY,
            line_color=c, line_width=Pt(1.5))

        txt(sl, num, cx + Inches(0.15), cy + Inches(0.1), Inches(0.7), Inches(0.5),
            font_size=Pt(22), color=c, bold=True)
        txt(sl, title, cx + Inches(0.8), cy + Inches(0.1), Inches(4.8), Inches(0.45),
            font_size=Pt(16), color=WHITE, bold=True)
        txt(sl, sub, cx + Inches(0.8), cy + Inches(0.6), Inches(4.8), Inches(0.4),
            font_size=Pt(12), color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════
# 슬라이드 3 — 프로젝트 개요
# ══════════════════════════════════════════════════════════
def slide_03_overview(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "01", Inches(0.6), Inches(0.3), CYAN)
    txt(sl, "프로젝트 개요", Inches(2.6), Inches(0.28), Inches(8), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), CYAN)

    # 목적 카드
    box(sl, Inches(0.6), Inches(1.1), Inches(12.1), Inches(1.1), NAVY, CYAN, Pt(1))
    txt(sl, "학습 목적",
        Inches(0.8), Inches(1.15), Inches(2), Inches(0.45),
        font_size=Pt(13), color=CYAN, bold=True)
    txt(sl, "Spring Boot + Spring Security + JWT + JPA + MyBatis + Redis 를 한 프로젝트에서 종합적으로 학습",
        Inches(0.8), Inches(1.55), Inches(11.7), Inches(0.45),
        font_size=Pt(13), color=WHITE)

    # 3 카드
    cards = [
        ("화면 인증", "세션(Session)", "브라우저 화면 이동은\n전통적인 세션 방식 사용\n→ formLogin", GREEN),
        ("API 인증", "JWT Token", "AJAX / REST API 호출 시\nBearer 토큰으로 인증\n→ JwtAuthenticationFilter", YELLOW),
        ("보안 강화", "Redis", "토큰 블랙리스트\nRefresh Token 관리\nIP 차단 / 실패 횟수 제한", RED),
    ]
    for i, (title, sub, body, c) in enumerate(cards):
        cx = Inches(0.6 + i * 4.15)
        box(sl, cx, Inches(2.4), Inches(3.9), Inches(4.6), NAVY, c, Pt(2))
        txt(sl, title, cx + Inches(0.2), Inches(2.55), Inches(3.5), Inches(0.45),
            font_size=Pt(17), color=c, bold=True)
        txt(sl, sub, cx + Inches(0.2), Inches(3.0), Inches(3.5), Inches(0.4),
            font_size=Pt(13), color=WHITE, bold=True)
        txt(sl, body, cx + Inches(0.2), Inches(3.45), Inches(3.5), Inches(1.5),
            font_size=Pt(12), color=LIGHT_GRAY)

    txt(sl, '핵심 설계 원칙:  "인증(JPA) 과 업무(MyBatis) 를 분리하여 각 기술의 장점을 함께 활용"',
        Inches(0.6), Inches(7.1), Inches(12.1), Inches(0.35),
        font_size=Pt(12), color=LIGHT_CYAN, italic=True, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════
# 슬라이드 4 — 기술 스택
# ══════════════════════════════════════════════════════════
def slide_04_stack(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "02", Inches(0.6), Inches(0.3), GREEN)
    txt(sl, "기술 스택", Inches(2.6), Inches(0.28), Inches(8), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), GREEN)

    rows = [
        ("Spring Boot 3.2.3",  "프레임워크",   "애플리케이션 전체 기반. 자동 설정, 내장 Tomcat",         CYAN),
        ("Spring Security",    "보안 프레임워크","인증·인가 처리. 세션 / JWT 필터 체인 구성",             GREEN),
        ("JWT (jjwt 0.12)",    "API 인증 토큰", "Access Token 30분 / Refresh Token 7일",                 YELLOW),
        ("JPA (Hibernate)",    "ORM (인증용)",  "User 엔티티 관리, H2 DB 자동 DDL",                      ORANGE),
        ("MyBatis",            "SQL Mapper",    "sample_board 테이블 CRUD. XML로 SQL 분리",               LIGHT_CYAN),
        ("Redis",              "인메모리 DB",   "토큰 블랙리스트 · Refresh 관리 · IP 차단",               RED),
        ("H2 Database",        "개발용 DB",     "인메모리 DB. 재시작 시 초기화. /h2-console 제공",        LIGHT_GRAY),
        ("Thymeleaf",          "템플릿 엔진",   "서버사이드 HTML 렌더링 (로그인 화면, 샘플 화면)",        ORANGE),
    ]

    hdr_y = Inches(1.05)
    box(sl, Inches(0.5), hdr_y, Inches(2.5), Inches(0.38), BLUE)
    box(sl, Inches(3.1), hdr_y, Inches(1.8), Inches(0.38), BLUE)
    box(sl, Inches(5.0), hdr_y, Inches(3.3), Inches(0.38), BLUE)
    box(sl, Inches(8.4), hdr_y, Inches(4.4), Inches(0.38), BLUE)
    for lbl, xp in [("기술명", 0.5), ("구분", 3.1), ("역할", 5.0), ("설명", 8.4)]:
        txt(sl, lbl, Inches(xp + 0.1), hdr_y + Pt(4), Inches(2), Inches(0.35),
            font_size=Pt(12), color=CYAN, bold=True)

    for i, (tech, cat, desc, c) in enumerate(rows):
        ry = Inches(1.5 + i * 0.7)
        fill = NAVY if i % 2 == 0 else RGBColor(0x1E, 0x2A, 0x45)
        box(sl, Inches(0.5), ry, Inches(12.3), Inches(0.65), fill)
        # 왼쪽 색 바
        box(sl, Inches(0.5), ry, Inches(0.08), Inches(0.65), c)

        txt(sl, tech, Inches(0.7), ry + Pt(8), Inches(2.3), Inches(0.45),
            font_size=Pt(12), color=c, bold=True)
        txt(sl, cat,  Inches(3.1), ry + Pt(8), Inches(1.8), Inches(0.45),
            font_size=Pt(11), color=LIGHT_GRAY)
        txt(sl, desc, Inches(5.0), ry + Pt(8), Inches(7.7), Inches(0.45),
            font_size=Pt(11), color=WHITE)


# ══════════════════════════════════════════════════════════
# 슬라이드 5 — 인증 전략
# ══════════════════════════════════════════════════════════
def slide_05_auth_strategy(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "03", Inches(0.6), Inches(0.3), YELLOW)
    txt(sl, "인증 전략 — 세션 vs JWT", Inches(2.6), Inches(0.28), Inches(9), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), YELLOW)

    # 세션 흐름
    box(sl, Inches(0.5), Inches(1.1), Inches(5.8), Inches(5.9), NAVY, GREEN, Pt(2))
    txt(sl, "화면 인증 — Session", Inches(0.7), Inches(1.2), Inches(5.4), Inches(0.45),
        font_size=Pt(16), color=GREEN, bold=True)

    session_steps = [
        ("1", "브라우저에서 ID/PW 입력 후 /login POST"),
        ("2", "Spring Security formLogin 처리"),
        ("3", "인증 성공 → SecurityContext 에 저장"),
        ("4", "JSESSIONID 쿠키 발급"),
        ("5", "이후 화면 요청마다 쿠키로 인증 확인"),
        ("6", "/logout → 세션 무효화"),
    ]
    for i, (n, step) in enumerate(session_steps):
        sy = Inches(1.75 + i * 0.75)
        box(sl, Inches(0.75), sy, Inches(0.42), Inches(0.42),
            fill_color=GREEN)
        txt(sl, n, Inches(0.75), sy, Inches(0.42), Inches(0.42),
            font_size=Pt(12), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)
        txt(sl, step, Inches(1.25), sy + Pt(3), Inches(4.8), Inches(0.38),
            font_size=Pt(11), color=WHITE)

    # JWT 흐름
    box(sl, Inches(6.9), Inches(1.1), Inches(5.9), Inches(5.9), NAVY, YELLOW, Pt(2))
    txt(sl, "API 인증 — JWT", Inches(7.1), Inches(1.2), Inches(5.5), Inches(0.45),
        font_size=Pt(16), color=YELLOW, bold=True)

    jwt_steps = [
        ("1", "POST /api/auth/token  →  ID/PW 전송"),
        ("2", "JwtService 에서 Access + Refresh 토큰 생성"),
        ("3", "Access Token (30분) 응답으로 반환"),
        ("4", "AJAX 요청 헤더에  Authorization: Bearer <token>"),
        ("5", "JwtAuthenticationFilter 에서 토큰 검증"),
        ("6", "만료 시 Refresh Token 으로 재발급"),
    ]
    for i, (n, step) in enumerate(jwt_steps):
        sy = Inches(1.75 + i * 0.75)
        box(sl, Inches(7.1), sy, Inches(0.42), Inches(0.42),
            fill_color=YELLOW)
        txt(sl, n, Inches(7.1), sy, Inches(0.42), Inches(0.42),
            font_size=Pt(12), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)
        txt(sl, step, Inches(7.6), sy + Pt(3), Inches(4.9), Inches(0.38),
            font_size=Pt(11), color=WHITE)

    # 중앙 VS
    txt(sl, "VS", Inches(6.0), Inches(3.6), Inches(0.9), Inches(0.7),
        font_size=Pt(28), color=CYAN, bold=True, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════
# 슬라이드 6 — 패키지 구조
# ══════════════════════════════════════════════════════════
def slide_06_package(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "04", Inches(0.6), Inches(0.3), ORANGE)
    txt(sl, "패키지 구조", Inches(2.6), Inches(0.28), Inches(8), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), ORANGE)

    packages = [
        ("config/",      CYAN,       ["SecurityConfig  — 세션 + JWT 혼합 보안 설정, CORS",
                                       "RedisConfig     — Redis 연결 설정",
                                       "DataInitializer — 앱 시작 시 admin / user 계정 자동 생성"]),
        ("controller/",  GREEN,      ["ViewController          — /login, /sample (화면 렌더링)",
                                       "api/AuthApiController   — /api/auth/** (토큰 발급·갱신·로그아웃)",
                                       "api/SampleApiController — /api/samples/** (CRUD API)"]),
        ("domain/",      YELLOW,     ["User   — JPA 엔티티 (id, username, password, role)",
                                       "Role   — enum (ROLE_ADMIN, ROLE_USER)"]),
        ("dto/",         ORANGE,     ["LoginRequest, TokenResponse, ApiResponse, SampleDto"]),
        ("security/",    RED,        ["JwtAuthenticationFilter  — API 요청 JWT 검증 필터",
                                       "IpBlockFilter            — IP 차단 필터",
                                       "CustomUserDetails(Service) — Spring Security 사용자 어댑터"]),
        ("service/",     LIGHT_CYAN, ["JwtService   — 토큰 생성·검증·갱신",
                                       "RedisService — BL / RT / LF / IB 키 관리",
                                       "UserService  — 회원 관리",
                                       "SampleService — MyBatis sample_board CRUD"]),
        ("repository/",  CYAN,       ["UserRepository  — JPA (Spring Data)",
                                       "SampleMapper    — MyBatis XML Mapper"]),
        ("util/",        GREEN,      ["JwtUtil — JWT 생성 / 파싱 / 검증 유틸리티"]),
    ]

    col_w = Inches(6.3)
    for i, (pkg, c, items) in enumerate(packages):
        col = i % 2
        row = i // 2
        cx = Inches(0.5 + col * 6.55)
        cy = Inches(1.1 + row * 1.55)
        h = Inches(0.5 + len(items) * 0.38)
        box(sl, cx, cy, col_w, h, NAVY, c, Pt(1.5))
        txt(sl, pkg, cx + Inches(0.15), cy + Inches(0.05),
            Inches(3), Inches(0.4), font_size=Pt(13), color=c, bold=True)
        body = "\n".join(f"  · {it}" for it in items)
        txt(sl, body, cx + Inches(0.15), cy + Inches(0.45),
            col_w - Inches(0.3), Inches(h - Inches(0.5)),
            font_size=Pt(10), color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════
# 슬라이드 7 — 요청 흐름
# ══════════════════════════════════════════════════════════
def slide_07_flow(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "05", Inches(0.6), Inches(0.3), LIGHT_CYAN)
    txt(sl, "요청 흐름 (Request Flow)", Inches(2.6), Inches(0.28), Inches(9), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), LIGHT_CYAN)

    # ── 화면 요청 흐름 (상단) ──────────────────────────────
    txt(sl, "화면 요청 (세션)", Inches(0.5), Inches(1.05), Inches(5), Inches(0.38),
        font_size=Pt(14), color=GREEN, bold=True)

    session_flow = [
        ("Browser", GREEN), ("IpBlockFilter", RED), ("SecurityConfig\n(세션 체크)", GREEN),
        ("ViewController", CYAN), ("Thymeleaf\nHTML", GREEN)
    ]
    arrow_y = Inches(1.55)
    for i, (label, c) in enumerate(session_flow):
        bx = Inches(0.5 + i * 2.55)
        bw = Inches(2.2)
        bh = Inches(0.75)
        box(sl, bx, arrow_y, bw, bh, NAVY, c, Pt(1.5))
        txt(sl, label, bx, arrow_y, bw, bh,
            font_size=Pt(10), color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        if i < len(session_flow) - 1:
            txt(sl, "→", bx + bw - Inches(0.02), arrow_y + Inches(0.2),
                Inches(0.35), Inches(0.4), font_size=Pt(16), color=CYAN, bold=True)

    # ── API 요청 흐름 (하단) ──────────────────────────────
    txt(sl, "API 요청 (JWT)", Inches(0.5), Inches(2.55), Inches(5), Inches(0.38),
        font_size=Pt(14), color=YELLOW, bold=True)

    api_flow = [
        ("Browser\n(AJAX)", YELLOW), ("IpBlockFilter", RED), ("JwtAuthentication\nFilter", YELLOW),
        ("ApiController", CYAN), ("Service\n(JwtService 등)", ORANGE), ("Redis / DB", RED)
    ]
    arrow_y2 = Inches(3.05)
    for i, (label, c) in enumerate(api_flow):
        bx = Inches(0.5 + i * 2.15)
        bw = Inches(2.0)
        bh = Inches(0.75)
        box(sl, bx, arrow_y2, bw, bh, NAVY, c, Pt(1.5))
        txt(sl, label, bx, arrow_y2, bw, bh,
            font_size=Pt(9), color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        if i < len(api_flow) - 1:
            txt(sl, "→", bx + bw - Inches(0.02), arrow_y2 + Inches(0.2),
                Inches(0.22), Inches(0.4), font_size=Pt(14), color=CYAN, bold=True)

    divider(sl, Inches(4.0), BLUE)

    # ── JWT 검증 상세 ──────────────────────────────────────
    txt(sl, "JwtAuthenticationFilter 내부 처리 순서", Inches(0.5), Inches(4.1),
        Inches(9), Inches(0.4), font_size=Pt(14), color=LIGHT_CYAN, bold=True)

    steps = [
        ("1", "Authorization 헤더에서 Bearer 토큰 추출", CYAN),
        ("2", "Redis 블랙리스트(BL:) 에 등록된 토큰인지 확인 → 있으면 401 반환", RED),
        ("3", "JwtUtil 로 서명 검증 + 만료 시간 확인", YELLOW),
        ("4", "토큰에서 username 추출 → CustomUserDetailsService 로 사용자 로드", GREEN),
        ("5", "SecurityContext 에 Authentication 저장 → 이후 컨트롤러에서 인증된 사용자로 처리", ORANGE),
    ]
    for i, (n, desc, c) in enumerate(steps):
        sy = Inches(4.6 + i * 0.55)
        box(sl, Inches(0.5), sy, Inches(0.38), Inches(0.38), c)
        txt(sl, n, Inches(0.5), sy, Inches(0.38), Inches(0.38),
            font_size=Pt(12), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)
        txt(sl, desc, Inches(1.0), sy + Pt(3), Inches(12.0), Inches(0.38),
            font_size=Pt(11), color=WHITE)


# ══════════════════════════════════════════════════════════
# 슬라이드 8 — 보안 기능
# ══════════════════════════════════════════════════════════
def slide_08_security(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "06", Inches(0.6), Inches(0.3), RED)
    txt(sl, "보안 기능 — Redis 활용", Inches(2.6), Inches(0.28), Inches(9), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), RED)

    features = [
        ("BL:", "토큰 블랙리스트", RED,
         "로그아웃 시 해당 Access Token 을 Redis 에 등록\n"
         "JwtAuthenticationFilter 에서 매 요청마다 블랙리스트 확인\n"
         "토큰이 만료될 때까지 자동으로 Redis 에서 유지 (TTL 설정)"),
        ("RT:", "Refresh Token 관리", YELLOW,
         "로그인 성공 시 Refresh Token 을 Redis 에 저장 (7일 TTL)\n"
         "POST /api/auth/refresh 요청 시 Redis 에서 검증\n"
         "로그아웃 시 Redis 에서 삭제하여 재발급 차단"),
        ("LF:", "로그인 실패 횟수 제한", ORANGE,
         "로그인 실패 시 Redis 에 IP별 실패 횟수 증가\n"
         "5회 초과 시 해당 IP 를 차단 목록(IB:)에 등록\n"
         "성공 로그인 시 실패 횟수 초기화"),
        ("IB:", "IP 기반 차단", LIGHT_CYAN,
         "차단된 IP 는 Redis IB: 키로 관리 (30분 TTL)\n"
         "IpBlockFilter 가 모든 요청 최우선 처리\n"
         "차단 IP 요청 시 즉시 429 Too Many Requests 반환"),
    ]

    for i, (key, title, c, desc) in enumerate(features):
        col = i % 2
        row = i // 2
        cx = Inches(0.5 + col * 6.5)
        cy = Inches(1.1 + row * 3.0)

        box(sl, cx, cy, Inches(6.1), Inches(2.8), NAVY, c, Pt(2))

        # Redis 키 뱃지
        box(sl, cx + Inches(0.15), cy + Inches(0.15), Inches(0.7), Inches(0.55), c)
        txt(sl, key, cx + Inches(0.15), cy + Inches(0.15), Inches(0.7), Inches(0.55),
            font_size=Pt(16), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)

        txt(sl, title, cx + Inches(1.0), cy + Inches(0.2), Inches(4.8), Inches(0.45),
            font_size=Pt(16), color=c, bold=True)
        txt(sl, desc, cx + Inches(0.2), cy + Inches(0.8), Inches(5.7), Inches(1.8),
            font_size=Pt(11), color=LIGHT_GRAY)


# ══════════════════════════════════════════════════════════
# 슬라이드 9 — API 목록
# ══════════════════════════════════════════════════════════
def slide_09_api(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "07", Inches(0.6), Inches(0.3), CYAN)
    txt(sl, "API 엔드포인트 목록", Inches(2.6), Inches(0.28), Inches(9), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), CYAN)

    # 헤더
    hdr_y = Inches(1.05)
    cols_def = [(0.5, 1.2, "Method"), (1.8, 3.0, "URL"), (4.9, 3.0, "설명"),
                (8.0, 2.2, "인증"), (10.3, 2.4, "관련 클래스")]
    for x, w, label in cols_def:
        box(sl, Inches(x), hdr_y, Inches(w), Inches(0.4), BLUE)
        txt(sl, label, Inches(x + 0.08), hdr_y + Pt(4), Inches(w), Inches(0.35),
            font_size=Pt(12), color=CYAN, bold=True)

    apis = [
        # (method, url, desc, auth, class, method_color)
        ("POST", "/api/auth/token",     "JWT 토큰 발급 (로그인)",       "불필요",        "AuthApiController",       GREEN),
        ("POST", "/api/auth/refresh",   "Access Token 갱신",            "Refresh-Token", "AuthApiController",       YELLOW),
        ("POST", "/api/auth/logout",    "JWT 로그아웃 (블랙리스트)",    "Bearer Token",  "AuthApiController",       RED),
        ("GET",  "/api/samples",        "샘플 목록 조회",               "Bearer Token",  "SampleApiController",     CYAN),
        ("POST", "/api/samples",        "샘플 등록",                    "Bearer Token",  "SampleApiController",     GREEN),
        ("PUT",  "/api/samples/{id}",   "샘플 수정",                    "Bearer Token",  "SampleApiController",     ORANGE),
        ("DELETE","/api/samples/{id}",  "샘플 삭제",                    "Bearer Token",  "SampleApiController",     RED),
        ("GET",  "/login",              "로그인 화면",                  "불필요",        "ViewController",          LIGHT_GRAY),
        ("GET",  "/sample",             "샘플 화면 (세션 필요)",         "Session",       "ViewController",          LIGHT_CYAN),
        ("GET",  "/h2-console",         "H2 DB 관리 콘솔",              "불필요(개발)",  "H2 내장",                 LIGHT_GRAY),
    ]

    method_colors = {"POST": GREEN, "GET": CYAN, "PUT": ORANGE, "DELETE": RED}
    for i, (method, url, desc, auth, cls, mc) in enumerate(apis):
        ry = Inches(1.52 + i * 0.58)
        fill = NAVY if i % 2 == 0 else RGBColor(0x1E, 0x2A, 0x45)
        box(sl, Inches(0.5), ry, Inches(12.2), Inches(0.52), fill)

        mc = method_colors.get(method, LIGHT_GRAY)
        txt(sl, method, Inches(0.6), ry + Pt(6), Inches(1.1), Inches(0.38),
            font_size=Pt(10), color=mc, bold=True)
        txt(sl, url,    Inches(1.8), ry + Pt(6), Inches(2.9), Inches(0.38),
            font_size=Pt(10), color=WHITE)
        txt(sl, desc,   Inches(4.9), ry + Pt(6), Inches(2.9), Inches(0.38),
            font_size=Pt(10), color=LIGHT_GRAY)
        txt(sl, auth,   Inches(8.0), ry + Pt(6), Inches(2.1), Inches(0.38),
            font_size=Pt(10), color=YELLOW if "Bearer" in auth else (RED if "Refresh" in auth else LIGHT_GRAY))
        txt(sl, cls,    Inches(10.3), ry + Pt(6), Inches(2.3), Inches(0.38),
            font_size=Pt(10), color=CYAN)


# ══════════════════════════════════════════════════════════
# 슬라이드 10 — 실행 방법
# ══════════════════════════════════════════════════════════
def slide_10_howto(prs):
    sl = blank_slide(prs)
    bg(sl)

    badge(sl, "08", Inches(0.6), Inches(0.3), GREEN)
    txt(sl, "실행 방법", Inches(2.6), Inches(0.28), Inches(8), Inches(0.5),
        font_size=Pt(26), color=WHITE, bold=True)
    divider(sl, Inches(0.95), GREEN)

    steps = [
        ("STEP 1", "Docker Desktop 설치", GREEN,
         "https://www.docker.com/products/docker-desktop/ 에서 다운로드 후 설치\n"
         "설치 완료 후 PC 재시작 (WSL2 자동 설치)"),
        ("STEP 2", "Redis 컨테이너 시작", CYAN,
         "docker run -d -p 6379:6379 --name redis redis:latest\n"
         "docker ps  →  redis 컨테이너 Up 상태 확인"),
        ("STEP 3", "Spring Boot 실행", YELLOW,
         "IntelliJ  →  File > Open > build.gradle (Gradle 프로젝트로 임포트)\n"
         "JwtApplication.java 실행 (main 메서드)"),
        ("STEP 4", "브라우저 접속", ORANGE,
         "http://localhost:8080/login\n"
         "admin / admin123!  또는  user / user123!  로 로그인"),
    ]

    for i, (step, title, c, desc) in enumerate(steps):
        col = i % 2
        row = i // 2
        cx = Inches(0.5 + col * 6.5)
        cy = Inches(1.1 + row * 2.9)

        box(sl, cx, cy, Inches(6.1), Inches(2.65), NAVY, c, Pt(2))

        # 스텝 넘버
        box(sl, cx + Inches(0.15), cy + Inches(0.15), Inches(1.0), Inches(0.45), c)
        txt(sl, step, cx + Inches(0.15), cy + Inches(0.15), Inches(1.0), Inches(0.45),
            font_size=Pt(12), color=DARK_NAVY, bold=True, align=PP_ALIGN.CENTER)

        txt(sl, title, cx + Inches(1.3), cy + Inches(0.2), Inches(4.5), Inches(0.45),
            font_size=Pt(15), color=c, bold=True)

        # 코드 박스 스타일 배경
        box(sl, cx + Inches(0.15), cy + Inches(0.75), Inches(5.8), Inches(1.7),
            fill_color=RGBColor(0x0A, 0x0A, 0x1A))
        txt(sl, desc, cx + Inches(0.3), cy + Inches(0.82), Inches(5.5), Inches(1.55),
            font_size=Pt(11), color=LIGHT_CYAN)

    # 테스트 계정 표
    txt(sl, "테스트 계정",
        Inches(0.5), Inches(7.1), Inches(3), Inches(0.3),
        font_size=Pt(12), color=LIGHT_GRAY, bold=True)
    txt(sl, "admin / admin123!  →  ROLE_ADMIN     |     user / user123!  →  ROLE_USER",
        Inches(0.5), Inches(7.1), Inches(12.4), Inches(0.3),
        font_size=Pt(12), color=LIGHT_CYAN, align=PP_ALIGN.CENTER)


# ══════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════
def main():
    prs = new_prs()

    slide_01_cover(prs)
    slide_02_toc(prs)
    slide_03_overview(prs)
    slide_04_stack(prs)
    slide_05_auth_strategy(prs)
    slide_06_package(prs)
    slide_07_flow(prs)
    slide_08_security(prs)
    slide_09_api(prs)
    slide_10_howto(prs)

    out = "JWT_Project_Presentation.pptx"
    prs.save(out)
    print(f"✅  저장 완료: {out}  ({len(prs.slides)} 슬라이드)")


if __name__ == "__main__":
    main()
