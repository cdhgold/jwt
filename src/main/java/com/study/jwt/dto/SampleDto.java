package com.study.jwt.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class SampleDto {
    private Long id;
    private String title;
    private String content;
    private String author;
    private String createdAt;
}
