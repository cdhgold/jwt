package com.study.jwt.service;

import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.util.concurrent.TimeUnit;

//@Service
@RequiredArgsConstructor
public class RedisService {

    private static final String REFRESH_TOKEN_PREFIX = "RT:";
    private static final String BLACKLIST_PREFIX = "BL:";
    private static final String LOGIN_FAIL_PREFIX = "LF:";
    private static final String IP_BLOCK_PREFIX = "IB:";

    private final RedisTemplate<String, String> redisTemplate;

    // ========== Refresh Token ==========

    public void saveRefreshToken(String username, String refreshToken, long expirationMs) {
        redisTemplate.opsForValue().set(
                REFRESH_TOKEN_PREFIX + username,
                refreshToken,
                expirationMs,
                TimeUnit.MILLISECONDS
        );
    }

    public String getRefreshToken(String username) {
        return redisTemplate.opsForValue().get(REFRESH_TOKEN_PREFIX + username);
    }

    public void deleteRefreshToken(String username) {
        redisTemplate.delete(REFRESH_TOKEN_PREFIX + username);
    }

    public boolean hasRefreshToken(String username) {
        return Boolean.TRUE.equals(redisTemplate.hasKey(REFRESH_TOKEN_PREFIX + username));
    }

    // ========== 토큰 블랙리스트 (로그아웃) ==========

    public void addToBlacklist(String token, long remainingTimeMs) {
        if (remainingTimeMs > 0) {
            redisTemplate.opsForValue().set(
                    BLACKLIST_PREFIX + token,
                    "logout",
                    remainingTimeMs,
                    TimeUnit.MILLISECONDS
            );
        }
    }

    public boolean isBlacklisted(String token) {
        return Boolean.TRUE.equals(redisTemplate.hasKey(BLACKLIST_PREFIX + token));
    }

    // ========== 로그인 실패 횟수 ==========

    public void incrementLoginFailure(String key) {
        String redisKey = LOGIN_FAIL_PREFIX + key;
        redisTemplate.opsForValue().increment(redisKey);
        // 실패 횟수 30분 유지
        if (getLoginFailureCount(key) == 1) {
            redisTemplate.expire(redisKey, 30, TimeUnit.MINUTES);
        }
    }

    public int getLoginFailureCount(String key) {
        String value = redisTemplate.opsForValue().get(LOGIN_FAIL_PREFIX + key);
        return value != null ? Integer.parseInt(value) : 0;
    }

    public void resetLoginFailure(String key) {
        redisTemplate.delete(LOGIN_FAIL_PREFIX + key);
    }

    // ========== IP 차단 ==========

    public void blockIp(String ip, long durationMinutes) {
        redisTemplate.opsForValue().set(
                IP_BLOCK_PREFIX + ip,
                "blocked",
                durationMinutes,
                TimeUnit.MINUTES
        );
    }

    public boolean isIpBlocked(String ip) {
        return Boolean.TRUE.equals(redisTemplate.hasKey(IP_BLOCK_PREFIX + ip));
    }

    public void unblockIp(String ip) {
        redisTemplate.delete(IP_BLOCK_PREFIX + ip);
    }
}
