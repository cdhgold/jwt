package com.study.jwt.controller.api;

import com.study.jwt.dto.ApiResponse;
import com.study.jwt.dto.LoginRequest;
import com.study.jwt.dto.TokenResponse;
import com.study.jwt.service.JwtService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;

@Slf4j
@RestController
@RequestMapping("/api/auth")
@RequiredArgsConstructor
public class AuthApiController {

    private final JwtService jwtService;

    /**
     * JWT 토큰 발급 (API 로그인)
     */
    @PostMapping("/token")
    public ResponseEntity<ApiResponse<TokenResponse>> issueToken(
            @Valid @RequestBody LoginRequest request) {
        try {
            TokenResponse token = jwtService.issueTokens(request.getUsername(), request.getPassword());
            return ResponseEntity.ok(ApiResponse.ok("토큰이 발급되었습니다.", token));
        } catch (Exception e) {
            log.warn("API 로그인 실패: {}", e.getMessage());
            return ResponseEntity.status(401).body(ApiResponse.fail("아이디 또는 비밀번호가 올바르지 않습니다."));
        }
    }

    /**
     * Access Token 재발급
     */
    @PostMapping("/refresh")
    public ResponseEntity<ApiResponse<TokenResponse>> refreshToken(
            @RequestHeader("Refresh-Token") String refreshToken) {
        try {
            TokenResponse token = jwtService.refreshAccessToken(refreshToken);
            return ResponseEntity.ok(ApiResponse.ok("토큰이 갱신되었습니다.", token));
        } catch (Exception e) {
            return ResponseEntity.status(401).body(ApiResponse.fail(e.getMessage()));
        }
    }

    /**
     * JWT 로그아웃 (토큰 블랙리스트)
     */
    @PostMapping("/logout")
    public ResponseEntity<ApiResponse<Void>> logout(
            HttpServletRequest request,
            @AuthenticationPrincipal String username) {

        String bearerToken = request.getHeader("Authorization");
        if (bearerToken != null && bearerToken.startsWith("Bearer ")) {
            String token = bearerToken.substring(7);
            jwtService.logout(token, username);
        }
        return ResponseEntity.ok(ApiResponse.ok(null));
    }
}
