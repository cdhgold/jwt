Spring Security + JPA + JWT + Gradle + MyBatis
study용프로젝으로 로그인화면과 샘플화면을 구성해줘.
👉 인증은 표준화 (JPA + Security)
👉 업무는 SQL 중심 (MyBatis)

화면은 세션 / API는 JWT
[Browser]
↓
로그인 (ID/PW)
↓
세션 생성 (SecurityContext)
↓
화면 요청 (JSP/Thymeleaf)
↓
AJAX API 호출 시 JWT 사용


토큰 만료 전략
Refresh 관리 방식
Role 설계
예외 처리


🔐 토큰 블랙리스트 (로그아웃 처리)
🔐 Redis(메모리 기반 초고속 Key-Value 데이터 저장소) 활용한 Refresh 관리
🔐 로그인 실패 횟수 제한
🔐 IP 기반 차단
🔐 CORS 설정


jwt/
├── build.gradle           ← Spring Boot 3.2.3, JPA, MyBatis, JWT, Redis
├── settings.gradle
└── src/main/java/com/study/jwt/
├── JwtApplication.java
├── config/
│   ├── SecurityConfig.java     ← 핵심: 세션+JWT 혼합 설정, CORS
│   ├── RedisConfig.java
│   └── DataInitializer.java    ← 앱 시작 시 admin/user 계정 자동 생성
├── controller/
│   ├── ViewController.java     ← /login, /sample (세션 기반 화면)
│   └── api/
│       ├── AuthApiController.java  ← /api/auth/** (JWT 발급/갱신/로그아웃)
│       └── SampleApiController.java ← /api/samples/** (CRUD)
├── domain/             User(JPA), Role(enum)
├── dto/                LoginRequest, TokenResponse, ApiResponse, SampleDto
├── handler/            로그인 성공/실패 핸들러 (Redis 실패횟수/IP차단)
├── repository/         UserRepository(JPA), SampleMapper(MyBatis)
├── security/           JwtAuthenticationFilter, IpBlockFilter, UserDetails
├── service/            JwtService, RedisService, UserService, SampleService
└── util/               JwtUtil

JWT.MD 요구사항 구현 현황

┌────────────────────┬────────────────────────────────┐
│        항목        │              구현              │
├────────────────────┼────────────────────────────────┤
│ 화면 인증 = 세션   │ formLogin + SecurityContext    │
├────────────────────┼────────────────────────────────┤
│ API 인증 = JWT     │ JwtAuthenticationFilter        │
├────────────────────┼────────────────────────────────┤
│ JPA (인증)         │ User 엔티티, UserRepository    │
├────────────────────┼────────────────────────────────┤
│ MyBatis (업무)     │ SampleMapper, SampleMapper.xml │
├────────────────────┼────────────────────────────────┤
│ 토큰 블랙리스트    │ Redis BL: 키, 로그아웃 시 등록 │
├────────────────────┼────────────────────────────────┤
│ Redis Refresh 관리 │ Redis RT: 키, 7일 저장         │
├────────────────────┼────────────────────────────────┤
│ 로그인 실패 제한   │ 5회 초과 → IP 30분 차단        │
├────────────────────┼────────────────────────────────┤
│ IP 기반 차단       │ IpBlockFilter + Redis IB: 키   │
├────────────────────┼────────────────────────────────┤
│ CORS               │ /api/** 경로 설정              │
└────────────────────┴────────────────────────────────┘

실행 방법

1. Redis 서버 실행 (필수): redis-server
2. IntelliJ에서 Gradle 프로젝트로 Import: File > Open > build.gradle
3. 실행: JwtApplication.main()
4. 접속: http://localhost:8080/login
   - admin / admin123! 또는 user / user123!

  ---                                                                                                                                                                                        
1단계: Docker Desktop 다운로드 및 설치

1. 브라우저에서 아래 주소로 이동                                                                                                                                                           
   https://www.docker.com/products/docker-desktop/
2. "Download for Windows" 클릭 → Docker Desktop Installer.exe 다운로드
3. 설치 파일 실행
   - "Use WSL 2 instead of Hyper-V" 체크 유지 (기본값)
   - Install 클릭
4. 설치 완료 후 PC 재시작 (필수)

  ---
2단계: WSL2 설치 (Docker가 내부적으로 필요)

재시작 후, PowerShell을 관리자 권한으로 실행하고:

wsl --install

설치 완료 후 다시 재시작

  ---
3단계: Docker Desktop 실행 후 Redis 시작

Docker Desktop이 실행 중인 상태에서 CMD 또는 PowerShell에서:

docker run -d -p 6379:6379 --name redis redis:latest

동작 확인:
docker ps
redis 컨테이너가 Up 상태이면 성공

  ---
4단계: Spring Boot 앱 실행

Redis가 올라간 후 IntelliJ에서 JwtApplication 실행

