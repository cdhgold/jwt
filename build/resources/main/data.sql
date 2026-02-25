-- sample_board 테이블 생성 (MyBatis용 업무 테이블)
CREATE TABLE IF NOT EXISTS sample_board (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    author VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 샘플 데이터 입력
INSERT INTO sample_board (title, content, author) VALUES
('Spring Security + JWT 학습', 'Spring Security와 JWT를 함께 사용하는 방법을 학습합니다.', 'admin'),
('JPA vs MyBatis 비교', '인증은 JPA, 업무는 MyBatis를 사용하는 혼합 전략을 학습합니다.', 'admin'),
('Redis Refresh Token 관리', 'Redis를 활용한 JWT Refresh Token 저장 및 관리 방법입니다.', 'user'),
('토큰 블랙리스트 처리', '로그아웃 시 Access Token을 Redis 블랙리스트에 등록하는 방법입니다.', 'user'),
('로그인 보안 강화', 'IP 차단, 로그인 실패 횟수 제한으로 보안을 강화합니다.', 'admin');
