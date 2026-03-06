package com.study.jwt.service;

import com.study.jwt.dto.TokenResponse;
import com.study.jwt.security.CustomUserDetails;
import com.study.jwt.util.JwtUtil;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.stereotype.Service;

@Slf4j
@Service
@RequiredArgsConstructor
public class JwtService {

    private final JwtUtil jwtUtil;
    //private final RedisService redisService;
    private final AuthenticationManager authenticationManager;

    /**
     * 로그인 후 JWT 토큰 발급 (AJAX API용)
     */
    public TokenResponse issueTokens(String username, String password) {
        Authentication auth = authenticationManager.authenticate(
                new UsernamePasswordAuthenticationToken(username, password)
        );

        CustomUserDetails userDetails = (CustomUserDetails) auth.getPrincipal();
        String role = userDetails.getUser().getRole().name();

        String accessToken = jwtUtil.generateAccessToken(username, role);
        String refreshToken = jwtUtil.generateRefreshToken(username);

        // Refresh Token Redis 저장 - Redis 비활성화로 주석 처리
//        redisService.saveRefreshToken(username, refreshToken, jwtUtil.getRefreshTokenExpiration());

        log.info("JWT 토큰 발급: username={}", username);

        return TokenResponse.builder()
                .accessToken(accessToken)
                .refreshToken(refreshToken)
                .tokenType("Bearer")
                .expiresIn(jwtUtil.getAccessTokenExpiration() / 1000)
                .build();
    }

    /**
     * Access Token 재발급 (Refresh Token으로)
     */
    public TokenResponse refreshAccessToken(String refreshToken) {
        if (!jwtUtil.validateToken(refreshToken) || !jwtUtil.isRefreshToken(refreshToken)) {
            throw new IllegalArgumentException("유효하지 않은 Refresh Token입니다.");
        }

        String username = jwtUtil.getUsername(refreshToken);

        // Redis에 저장된 Refresh Token과 비교 - Redis 비활성화로 주석 처리
//        String storedToken = redisService.getRefreshToken(username);
//        if (!refreshToken.equals(storedToken)) {
//            throw new IllegalArgumentException("Refresh Token이 일치하지 않습니다.");
//        }

        // 새 Access Token 발급 (Refresh Token은 그대로 사용)
        // 역할 정보는 기존 토큰에서 가져올 수 없으므로 DB 재조회 없이 재발급
        // 실제 운영에서는 사용자 정보 재조회 권장
        String role = "ROLE_USER"; // 기본값; 실제로는 DB 조회
        String newAccessToken = jwtUtil.generateAccessToken(username, role);

        log.info("Access Token 재발급: username={}", username);

        return TokenResponse.builder()
                .accessToken(newAccessToken)
                .refreshToken(refreshToken)
                .tokenType("Bearer")
                .expiresIn(jwtUtil.getAccessTokenExpiration() / 1000)
                .build();
    }

    /**
     * 로그아웃 (Access Token 블랙리스트 + Refresh Token 삭제)
     */
    public void logout(String accessToken, String username) {
        // Access Token 블랙리스트 등록 - Redis 비활성화로 주석 처리
//        if (jwtUtil.validateToken(accessToken)) {
//            long remainingTime = jwtUtil.getRemainingTime(accessToken);
//            redisService.addToBlacklist(accessToken, remainingTime);
//        }

        // Refresh Token 삭제 - Redis 비활성화로 주석 처리
//        redisService.deleteRefreshToken(username);

        log.info("JWT 로그아웃: username={}", username);
    }
}
