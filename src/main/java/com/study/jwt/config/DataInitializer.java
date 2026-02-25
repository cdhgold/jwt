package com.study.jwt.config;

import com.study.jwt.domain.Role;
import com.study.jwt.service.UserService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
public class DataInitializer implements ApplicationRunner {

    private final UserService userService;

    @Override
    public void run(ApplicationArguments args) {
        try {
            userService.createUser("admin", "admin123!", "admin@study.com", Role.ROLE_ADMIN);
            userService.createUser("user", "user123!", "user@study.com", Role.ROLE_USER);
            log.info("초기 사용자 데이터 생성 완료 (admin / user)");
        } catch (IllegalArgumentException e) {
            log.info("초기 사용자 이미 존재: {}", e.getMessage());
        }
    }
}
