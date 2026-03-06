package com.study.jwt.handler;

//import com.study.jwt.service.RedisService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.authentication.SimpleUrlAuthenticationFailureHandler;
import org.springframework.stereotype.Component;

import java.io.IOException;

@Slf4j
@Component
@RequiredArgsConstructor
public class CustomLoginFailureHandler extends SimpleUrlAuthenticationFailureHandler {

    //private static final int MAX_FAIL_COUNT = 5;
    //private static final long IP_BLOCK_MINUTES = 30;

    //private final RedisService redisService;

    @Override
    public void onAuthenticationFailure(HttpServletRequest request,
                                        HttpServletResponse response,
                                        AuthenticationException exception) throws IOException {

        String username = request.getParameter("username");
        String ip = getClientIp(request);

        // Redis 비활성화로 주석 처리 (실패 횟수 추적 / IP 차단 비활성화)
//        redisService.incrementLoginFailure(username);
//        redisService.incrementLoginFailure(ip);
//        int userFailCount = redisService.getLoginFailureCount(username);
//        int ipFailCount = redisService.getLoginFailureCount(ip);
//        if (ipFailCount >= MAX_FAIL_COUNT) {
//            redisService.blockIp(ip, IP_BLOCK_MINUTES);
//            log.warn("IP 차단: ip={}, {}분 동안 차단", ip, IP_BLOCK_MINUTES);
//        }

        log.warn("로그인 실패: username={}, ip={}", username, ip);

        String errorMsg = "아이디 또는 비밀번호가 올바르지 않습니다.";

        getRedirectStrategy().sendRedirect(request, response,
                "/login?error=true&message=" + java.net.URLEncoder.encode(errorMsg, "UTF-8"));
    }

    private String getClientIp(HttpServletRequest request) {
        String ip = request.getHeader("X-Forwarded-For");
        if (ip == null || ip.isEmpty()) ip = request.getRemoteAddr();
        return ip.contains(",") ? ip.split(",")[0].trim() : ip;
    }
}
