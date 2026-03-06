# 빌드된 jar 파일 실행
FROM eclipse-temurin:17-jre

# 작업 디렉토리
WORKDIR /app

# Gradle 빌드 결과물 복사 (jar 파일명은 프로젝트마다 다를 수 있음)
COPY build/libs/*.jar app.jar

# 포트 오픈 (Spring Boot 기본 포트)
EXPOSE 8080

# 실행
ENTRYPOINT ["java", "-jar", "app.jar"]