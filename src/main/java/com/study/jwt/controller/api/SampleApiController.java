package com.study.jwt.controller.api;

import com.study.jwt.dto.ApiResponse;
import com.study.jwt.dto.SampleDto;
import com.study.jwt.service.SampleService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/samples")
@RequiredArgsConstructor
public class SampleApiController {

    private final SampleService sampleService;

    @GetMapping
    public ResponseEntity<ApiResponse<List<SampleDto>>> getAll() {
        return ResponseEntity.ok(ApiResponse.ok(sampleService.getAll()));
    }

    @GetMapping("/{id}")
    public ResponseEntity<ApiResponse<SampleDto>> getById(@PathVariable Long id) {
        SampleDto sample = sampleService.getById(id);
        if (sample == null) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(ApiResponse.ok(sample));
    }

    @PostMapping
    public ResponseEntity<ApiResponse<Void>> create(@RequestBody SampleDto sample) {
        sampleService.create(sample);
        return ResponseEntity.ok(ApiResponse.ok("등록되었습니다.", null));
    }

    @PutMapping("/{id}")
    public ResponseEntity<ApiResponse<Void>> update(
            @PathVariable Long id, @RequestBody SampleDto sample) {
        SampleDto updated = SampleDto.builder()
                .id(id)
                .title(sample.getTitle())
                .content(sample.getContent())
                .author(sample.getAuthor())
                .build();
        sampleService.update(updated);
        return ResponseEntity.ok(ApiResponse.ok("수정되었습니다.", null));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<ApiResponse<Void>> delete(@PathVariable Long id) {
        sampleService.delete(id);
        return ResponseEntity.ok(ApiResponse.ok("삭제되었습니다.", null));
    }
}
