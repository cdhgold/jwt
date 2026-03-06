# JWT + Spring Security 인증 전체 흐름 학습 정리

> 이 프로젝트는 **화면(Form Login) = 세션/쿠키**, **API = JWT** 두 가지 인증 방식을 함께 사용한다.

---

## 목차

1. [전체 구조 요약](#1-전체-구조-요약)
2. [화면 로그인 (Form Login) → 세션/쿠키 생성 흐름](#2-화면-로그인-form-login--세션쿠키-생성-흐름)
3. [API 로그인 → JWT 토큰 발급 흐름](#3-api-로그인--jwt-토큰-발급-흐름)
4. [JWT 인증 필터 흐름 (API 요청마다 실행)](#4-jwt-인증-필터-흐름-api-요청마다-실행)
5. [Refresh Token 발급/사용 흐름](#5-refresh-token-발급사용-흐름)
6. [두 인증 방식 비교](#6-두-인증-방식-비교)
7. [세션 정책 설정 (SecurityConfig)](#7-세션-정책-설정-securityconfig)
8. [필터 실행 순서](#8-필터-실행-순서)
9. [JSESSIONID로 서버 세션을 찾는 방식](#9-jsessionid로-서버-세션을-찾는-방식)
10. [JSESSIONID 응답 → 저장 → 요청 전체 사이클](#10-jsessionid-응답--저장--요청-전체-사이클)
11. [세션/쿠키 vs JWT 비교](#11-세션쿠키-vs-jwt-비교)
12. [DataInitializer — 초기 데이터 삽입](#12-datainitializer--초기-데이터-삽입)
13. [핵심 클래스 역할 요약](#13-핵심-클래스-역할-요약)

---

## 1. 전체 구조 요약

```
클라이언트
  │
  ├─ 브라우저 (화면)  → POST /login       → 세션/쿠키 인증
  └─ API 클라이언트   → POST /api/auth/token → JWT 인증
```

---

## 2. 화면 로그인 (Form Login) → 세션/쿠키 생성 흐름

### 흐름도
```
브라우저: POST /login (username, password)
  │
  ▼
[SecurityFilterChain] — SecurityConfig.filterChain()
  │   .formLogin() 설정에 의해 UsernamePasswordAuthenticationFilter가 가로챔
  │
  ▼
[UsernamePasswordAuthenticationFilter.attemptAuthentication()]
  │   request에서 username, password 추출
  │   → new UsernamePasswordAuthenticationToken(username, password) 생성
  │
  ▼
[ProviderManager.authenticate()]  ← AuthenticationManager 구현체
  │
  ▼
[DaoAuthenticationProvider.authenticate()]
  │   → CustomUserDetailsService.loadUserByUsername(username) 호출
  │       └─ UserRepository.findByUsername(username)  (DB 조회)
  │           └─ CustomUserDetails 객체 반환
  │   → BCryptPasswordEncoder.matches(입력PW, DB해시PW)  (비밀번호 검증)
  │
  ▼
  ├─ [인증 성공] → CustomLoginSuccessHandler.onAuthenticationSuccess()
  │     │   authentication.getName()  으로 username 추출
  │     │   getRedirectStrategy().sendRedirect(request, response, "/sample")
  │     │
  │     │   ※ 이 시점에 Spring Security가 자동으로:
  │     │      1. SecurityContext에 Authentication 저장
  │     │      2. HttpSession 생성  (request.getSession(true))
  │     │      3. 응답 헤더에 Set-Cookie: JSESSIONID=xxx 추가
  │     │      → 브라우저가 JSESSIONID 쿠키 저장
  │     │
  │     └─ 브라우저: /sample 로 리다이렉트 (쿠키 포함)
  │
  └─ [인증 실패] → CustomLoginFailureHandler.onAuthenticationFailure()
        username, ip 로그 남기기
        getRedirectStrategy().sendRedirect(..., "/login?error=true&message=...")
```

### JSESSIONID 쿠키가 Set되는 정확한 시점
```
DaoAuthenticationProvider 인증 성공
  → AbstractAuthenticationProcessingFilter.successfulAuthentication()
      → SecurityContextRepository.saveContext()   ← 세션에 SecurityContext 저장
          → HttpSession 최초 생성  ← 이 순간 JSESSIONID 발급
              → 응답: Set-Cookie: JSESSIONID=ABC123; Path=/; HttpOnly
```

### 이후 요청 (세션 유지)
```
브라우저: GET /sample  (Cookie: JSESSIONID=ABC123)
  │
  ▼
[SessionManagementFilter]
  → HttpSession에서 SecurityContext 복원
  → SecurityContextHolder에 Authentication 설정
  → 인증된 상태로 컨트롤러 진입
```

### 로그아웃 흐름
```
브라우저: POST /logout
  │
  ▼
[LogoutFilter]  ← SecurityConfig의 .logout() 설정
  → SecurityContextHolder 초기화
  → HttpSession.invalidate()        ← 세션 삭제
  → 응답: Set-Cookie: JSESSIONID=; Max-Age=0  ← 쿠키 삭제
  → 리다이렉트: /login?logout=true
```

---

## 3. API 로그인 → JWT 토큰 발급 흐름

### 흐름도
```
API 클라이언트: POST /api/auth/token
  Body: { "username": "user1", "password": "1234" }
  │
  ▼
[AuthApiController.issueToken()]
  │   @Valid @RequestBody LoginRequest 검증
  │   → jwtService.issueTokens(username, password) 호출
  │
  ▼
[JwtService.issueTokens()]
  │
  │   1. authenticationManager.authenticate(
  │          new UsernamePasswordAuthenticationToken(username, password)
  │      )
  │      → ProviderManager → DaoAuthenticationProvider
  │          → CustomUserDetailsService.loadUserByUsername()
  │              → UserRepository.findByUsername()  (DB 조회)
  │          → BCryptPasswordEncoder.matches()  (비밀번호 검증)
  │
  │   2. CustomUserDetails userDetails = (CustomUserDetails) auth.getPrincipal()
  │      String role = userDetails.getUser().getRole().name()   // "ROLE_USER"
  │
  │   3. Access Token 생성
  │      jwtUtil.generateAccessToken(username, role)
  │        → Jwts.builder()
  │            .subject(username)
  │            .claim("role", role)
  │            .claim("type", "access")
  │            .expiration(now + 30분)
  │            .signWith(secretKey)        ← HMAC-SHA 서명
  │            .compact()                  ← "xxxxx.yyyyy.zzzzz" 문자열 반환
  │
  │   4. Refresh Token 생성
  │      jwtUtil.generateRefreshToken(username)
  │        → Jwts.builder()
  │            .subject(username)
  │            .claim("type", "refresh")
  │            .expiration(now + 7일)
  │            .signWith(secretKey)
  │            .compact()
  │
  │   ※ 운영 시: redisService.saveRefreshToken(username, refreshToken, 7일)
  │              (현재 Redis 비활성화로 주석 처리)
  │
  ▼
응답: 200 OK
{
  "accessToken":  "eyJhbGci...",   // 30분 유효
  "refreshToken": "eyJhbGci...",   // 7일 유효
  "tokenType":    "Bearer",
  "expiresIn":    1800             // 초 단위
}
```

### Access Token 구조 (JWT)
```
Header.Payload.Signature

Payload 예시:
{
  "sub":  "user1",          ← subject (username)
  "role": "ROLE_USER",
  "type": "access",
  "iat":  1700000000,       ← 발급시각 (issuedAt)
  "exp":  1700001800        ← 만료시각 (30분 후)
}
```

---

## 4. JWT 인증 필터 흐름 (API 요청마다 실행)

```
API 클라이언트: GET /api/sample
  Header: Authorization: Bearer eyJhbGci...
  │
  ▼
[JwtAuthenticationFilter.doFilterInternal()]   ← OncePerRequestFilter
  │
  │   1. resolveToken(request)
  │      → request.getHeader("Authorization")
  │      → "Bearer " 제거 → 순수 토큰 문자열 추출
  │
  │   2. jwtUtil.validateToken(token)
  │      → Jwts.parser().verifyWith(secretKey).build()
  │          .parseSignedClaims(token)   ← 서명 검증 + 만료 확인
  │      → 실패 시: ExpiredJwtException, MalformedJwtException 등 → false
  │
  │   3. jwtUtil.isAccessToken(token)
  │      → claims.get("type") == "access"  확인
  │
  │   4. 인증 성공 시
  │      String username = jwtUtil.getUsername(token)   ← claims.getSubject()
  │      String role     = jwtUtil.getRole(token)       ← claims.get("role")
  │
  │      new UsernamePasswordAuthenticationToken(username, null, [role권한])
  │      SecurityContextHolder.getContext().setAuthentication(auth)
  │
  │   ※ 세션 없음: SecurityContext는 요청이 끝나면 사라짐
  │
  ▼
[UsernamePasswordAuthenticationFilter]  ← JWT 필터가 먼저 실행되어 이미 인증됨
  │
  ▼
컨트롤러 진입 (인증된 상태)
```

---

## 5. Refresh Token 발급/사용 흐름

### Refresh Token이 발급되는 시점
```
POST /api/auth/token  (로그인)
  → JwtService.issueTokens()
      → jwtUtil.generateRefreshToken(username)  ← 이 시점에 발급
```
> Access Token 과 **동시에** 발급된다. 로그인 1회 = Access Token 1개 + Refresh Token 1개.

### Refresh Token 사용 시점 (Access Token 만료 시)
```
Access Token 만료 (30분 후)
  │
  ▼
API 클라이언트: POST /api/auth/refresh
  Header: Refresh-Token: eyJhbGci...  (기존 Refresh Token)
  │
  ▼
[AuthApiController.refreshToken()]
  │   → jwtService.refreshAccessToken(refreshToken)
  │
  ▼
[JwtService.refreshAccessToken()]
  │
  │   1. jwtUtil.validateToken(refreshToken)   ← 유효성 검증
  │   2. jwtUtil.isRefreshToken(refreshToken)  ← type == "refresh" 확인
  │   3. jwtUtil.getUsername(refreshToken)     ← username 추출
  │
  │   ※ 운영 시: Redis에 저장된 Refresh Token과 일치하는지 비교
  │              (현재 비활성화)
  │
  │   4. 새 Access Token 발급
  │      jwtUtil.generateAccessToken(username, role)
  │      (Refresh Token은 그대로 재사용)
  │
  ▼
응답: 200 OK
{
  "accessToken":  "eyJhbGci...",   ← 새로운 Access Token (30분)
  "refreshToken": "eyJhbGci...",   ← 기존 Refresh Token 그대로
  "tokenType":    "Bearer",
  "expiresIn":    1800
}
```

---

## 6. 두 인증 방식 비교

| 항목 | 화면 (Form Login) | API (JWT) |
|------|------------------|-----------|
| 로그인 URL | `POST /login` | `POST /api/auth/token` |
| 인증 저장소 | 서버 HttpSession | 없음 (Stateless) |
| 클라이언트 저장 | 쿠키 (JSESSIONID) | 로컬스토리지 / 메모리 |
| 요청 시 전달 | Cookie 헤더 (자동) | Authorization: Bearer 헤더 |
| 만료 관리 | 세션 타임아웃 | exp 클레임 |
| 갱신 방법 | 자동 (세션 연장) | Refresh Token으로 재발급 |
| 로그아웃 | 세션 무효화 | 블랙리스트 등록 (Redis) |
| 설정 위치 | `SecurityConfig.formLogin()` | `JwtAuthenticationFilter` |

---

## 7. 세션 정책 설정 (SecurityConfig)

```java
.sessionManagement(session -> session
    .sessionCreationPolicy(SessionCreationPolicy.IF_REQUIRED)  // 필요 시 세션 생성
    .maximumSessions(1)             // 동시 로그인 1개 제한
    .maxSessionsPreventsLogin(false) // 초과 시 기존 세션 만료 (신규 허용)
)
```

| 정책 | 의미 |
|------|------|
| `ALWAYS` | 항상 세션 생성 |
| `IF_REQUIRED` | 필요할 때만 생성 (기본값) |
| `NEVER` | 직접 생성 안 하지만 기존 세션은 사용 |
| `STATELESS` | 세션 완전 비사용 (순수 JWT용) |

> 이 프로젝트는 화면 로그인도 지원하므로 `IF_REQUIRED` 사용

---

## 8. 필터 실행 순서

```
요청
  │
  ├─ [IpBlockFilter]              ← 현재 주석 처리 (Redis 비활성화)
  ├─ [JwtAuthenticationFilter]    ← JWT 토큰 검증 (API용)
  ├─ [UsernamePasswordAuthenticationFilter]  ← Form Login 처리 (화면용)
  ├─ [SessionManagementFilter]    ← 세션 동시 접속 관리
  └─ ...
  │
  ▼
컨트롤러
```

> `http.addFilterBefore(jwtAuthenticationFilter(), UsernamePasswordAuthenticationFilter.class)`
> → JWT 필터가 Form Login 필터보다 **먼저** 실행됨

---

## 9. JSESSIONID로 서버 세션을 찾는 방식

### 구조

```
클라이언트 메모리              서버 메모리 (JVM Heap - Tomcat)
┌──────────────────┐          ┌─────────────────────────────────────────┐
│ Cookie:           │          │  ConcurrentHashMap<String, HttpSession> │
│ JSESSIONID=ABC   │─────────▶│                                         │
└──────────────────┘  Key조회  │  "ABC" → HttpSession { user=홍길동 }   │
                               │  "XYZ" → HttpSession { user=이순신 }   │
                               │  "QWE" → HttpSession { user=김철수 }   │
                               └─────────────────────────────────────────┘
```

JSESSIONID 값 자체가 Map의 Key. 그 Key로 서버 메모리에서 O(1)로 꺼내오는 구조.

### 요청마다 세션을 찾는 흐름

```
브라우저: GET /sample
  Cookie: JSESSIONID=ABC123
        │
        ▼
[Tomcat - StandardManager]
  request.getCookies()로 쿠키 파싱
  "JSESSIONID" 이름의 값 추출 → "ABC123"
        │
        ▼
  sessions.get("ABC123")   ← ConcurrentHashMap 조회
  │   있으면 → 기존 HttpSession 반환
  │   없으면 → null (세션 만료 또는 위조된 ID)
        │
        ▼
[SecurityContextPersistenceFilter]
  session.getAttribute("SPRING_SECURITY_CONTEXT")
  → SecurityContext 꺼냄
  → SecurityContextHolder.setContext(...)
        │
        ▼
컨트롤러 (인증된 상태)
```

### JSESSIONID 값 생성 방식

```
SecureRandom.nextBytes(16)  →  128bit 랜덤 바이트
  → HEX 인코딩
  → "A3F9B2C1D4E5F6A7B8C9D0E1F2A3B4C5"
```

`SecureRandom` 사용으로 추측/위조가 사실상 불가능.

### 세션이 사라지는 경우

| 상황 | 결과 |
|------|------|
| 서버 재시작 | 메모리 소멸 → 모든 세션 삭제 |
| 세션 타임아웃 (기본 30분) | `sessions.remove(id)` 자동 호출 |
| `session.invalidate()` | 로그아웃 시 명시적 삭제 |
| 쿠키만 삭제 (`Max-Age=0`) | 서버 세션은 남지만 클라이언트가 ID를 잃어 사실상 접근 불가 |

이 프로젝트의 로그아웃 설정:
```java
.logout(logout -> logout
    .invalidateHttpSession(true)  // 서버 세션 삭제
    .deleteCookies("JSESSIONID")  // 클라이언트 쿠키 삭제
)
```
두 가지를 모두 지워야 완전한 로그아웃.

---

## 10. JSESSIONID 응답 → 저장 → 요청 전체 사이클

### 1단계: 서버가 응답 헤더에 포함해서 전달

로그인 성공 직후 응답:
```
HTTP/1.1 302 Found
Location: /sample
Set-Cookie: JSESSIONID=ABC123XYZ; Path=/; HttpOnly
                 ↑           ↑        ↑
              랜덤 ID값    쿠키 적용  JS로 읽기 불가
                           경로      (보안)
```
`Set-Cookie` 헤더가 브라우저에게 **"이 값을 쿠키로 저장해라"** 라고 명령하는 것.

### 2단계: 브라우저가 자동으로 저장

```
브라우저 쿠키 저장소
┌────────────────────────────────────────────┐
│ Domain: localhost                           │
│ Path:   /                                  │
├──────────────┬─────────────────────────────┤
│ JSESSIONID   │ ABC123XYZ                   │
└──────────────┴─────────────────────────────┘
```
`Set-Cookie`를 받은 브라우저는 **자동으로** 쿠키 저장소에 저장. 개발자가 코드를 작성할 필요 없음.

### 3단계: 이후 모든 요청에 자동으로 포함

```
브라우저: GET /sample
          GET /api/xxx
          POST /logout
          → 도메인/경로 조건이 맞으면 모든 요청 헤더에 자동 첨부

Cookie: JSESSIONID=ABC123XYZ
```

### 전체 사이클

```
① 로그인 요청
브라우저 ──POST /login──────────────────▶ 서버
         username=user&password=1234

② 로그인 성공 응답
브라우저 ◀──302 Redirect──────────────── 서버
             Set-Cookie: JSESSIONID=ABC    (세션 생성 + ID 발급)

③ 브라우저가 쿠키 저장
브라우저 [쿠키저장소: JSESSIONID=ABC]

④ 이후 요청마다 자동 첨부
브라우저 ──GET /sample──────────────────▶ 서버
             Cookie: JSESSIONID=ABC        sessions.get("ABC") → 세션 복원
                                           → 인증된 상태로 처리
⑤ 응답
브라우저 ◀──200 OK──────────────────────  서버
             (Set-Cookie 없음, 이미 발급됨)
```

---

## 11. 세션/쿠키 vs JWT 비교

### 흐름 비교

| | 세션 (JSESSIONID) | JWT |
|---|---|---|
| 서버 → 클라이언트 | `Set-Cookie: JSESSIONID=...` 응답 헤더 | 응답 Body의 `accessToken` |
| 클라이언트 저장 | 브라우저 쿠키 저장소 (자동) | 로컬스토리지 / 메모리 (코드 필요) |
| 서버로 전송 | `Cookie:` 헤더 (브라우저 자동 첨부) | `Authorization: Bearer ...` (코드로 직접 설정) |
| 서버 처리 | Map에서 세션 조회 (`sessions.get(id)`) | 토큰 자체를 파싱/검증 (`Jwts.parser()`) |

쿠키는 브라우저가 **자동으로** 저장하고 **자동으로** 보내주는 반면,
JWT는 개발자가 **직접** 저장하고 **직접** 헤더에 붙여야 한다.

### 특성 비교

| | 세션/쿠키 | JWT |
|---|---|---|
| 상태 저장 위치 | 서버 메모리 (Stateful) | 없음 (Stateless) |
| 서버 확장 (Scale-out) | 세션 공유 필요 (Redis 등) | 토큰만 있으면 어느 서버든 검증 가능 |
| 로그아웃 처리 | 서버에서 세션 즉시 삭제 가능 | 토큰 만료까지 기다리거나 블랙리스트 필요 |
| 보안 (XSS) | HttpOnly 쿠키로 JS 접근 차단 | 로컬스토리지 저장 시 XSS 취약 |
| 보안 (CSRF) | 쿠키 자동 전송으로 CSRF 위험 | 헤더 직접 설정이므로 CSRF 없음 |
| 토큰 만료 | 서버가 세션 타임아웃 관리 | exp 클레임으로 자체 관리 |
| 적합한 환경 | 브라우저 기반 웹 서비스 | 모바일 앱, SPA, 외부 API |

### 이 프로젝트의 선택

```
브라우저 화면 요청  →  세션/쿠키  (CSRF 방어 활성화, HttpOnly 쿠키)
API 요청           →  JWT        (CSRF 비활성화, Authorization 헤더)
```

```java
// SecurityConfig.java
.csrf(csrf -> csrf
    .ignoringRequestMatchers("/api/**")  // API는 CSRF 비활성화
)
.sessionManagement(session -> session
    .sessionCreationPolicy(SessionCreationPolicy.IF_REQUIRED)  // 화면용 세션 유지
)
```

---

## 12. DataInitializer — 초기 데이터 삽입

### 실행 시점

`ApplicationRunner` 인터페이스를 구현한 클래스는 **Spring Boot가 완전히 뜬 직후** 딱 한 번 실행된다.

```
Spring Boot 시작
  │
  ├─ 1. Bean 등록 (컴포넌트 스캔, 의존성 주입)
  ├─ 2. SecurityFilterChain 구성
  ├─ 3. DB 연결 + JPA ddl-auto: create-drop  ← 테이블 생성
  ├─ 4. 내장 Tomcat 시작 (요청 받을 준비 완료)
  │
  └─ 5. ApplicationRunner.run() 실행  ← DataInitializer 여기서 실행
           → userService.createUser("admin", "admin123!", "admin@study.com", ROLE_ADMIN)
           → userService.createUser("user",  "user123!",  "user@study.com",  ROLE_USER)
```

### 왜 이 시점인가

`ApplicationRunner.run()`은 모든 Bean과 DB가 준비된 뒤 실행되도록 Spring Boot가 보장한다.
`@PostConstruct`는 해당 Bean 생성 직후(서버 뜨기 전)이라 DB가 아직 준비 안 됐을 수 있지만,
`ApplicationRunner`는 서버가 완전히 뜬 후이므로 안전하게 DB에 데이터를 넣을 수 있다.

### 중복 방지 처리

```java
try {
    userService.createUser(...);
} catch (IllegalArgumentException e) {
    log.info("초기 사용자 이미 존재: {}", e.getMessage());
}
```

`ddl-auto: create-drop`이므로 앱 재시작마다 테이블이 새로 만들어져 중복 문제가 없지만,
운영 환경(`validate`, `none`)에서는 이미 데이터가 있을 수 있으므로 예외를 잡아 무시한다.

### 유사한 인터페이스 비교

| 인터페이스 | 실행 시점 | 파라미터 |
|------------|----------|---------|
| `ApplicationRunner` | 서버 완전히 뜬 후 | `ApplicationArguments` |
| `CommandLineRunner` | 서버 완전히 뜬 후 | `String[] args` |
| `@PostConstruct` | 해당 Bean 생성 직후 (서버 뜨기 전) | 없음 |

---

## 13. 핵심 클래스 역할 요약

| 클래스 | 역할 |
|--------|------|
| `SecurityConfig` | 필터 체인 전체 설정 |
| `CustomUserDetailsService` | DB에서 사용자 조회 (`loadUserByUsername`) |
| `CustomUserDetails` | UserDetails 구현체, User 엔티티 래핑 |
| `CustomLoginSuccessHandler` | Form 로그인 성공 후 리다이렉트 |
| `CustomLoginFailureHandler` | Form 로그인 실패 후 에러 페이지 이동 |
| `JwtAuthenticationFilter` | 매 요청마다 JWT 토큰 검증 |
| `JwtUtil` | JWT 생성/파싱/검증 유틸리티 |
| `JwtService` | 토큰 발급/재발급/로그아웃 비즈니스 로직 |
| `AuthApiController` | JWT 관련 API 엔드포인트 |
