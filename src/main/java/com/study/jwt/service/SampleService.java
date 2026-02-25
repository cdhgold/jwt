package com.study.jwt.service;

import com.study.jwt.dto.SampleDto;
import com.study.jwt.repository.mapper.SampleMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
public class SampleService {

    private final SampleMapper sampleMapper;

    @Transactional(readOnly = true)
    public List<SampleDto> getAll() {
        return sampleMapper.findAll();
    }

    @Transactional(readOnly = true)
    public SampleDto getById(Long id) {
        return sampleMapper.findById(id);
    }

    @Transactional
    public void create(SampleDto sample) {
        sampleMapper.insert(sample);
    }

    @Transactional
    public void update(SampleDto sample) {
        sampleMapper.update(sample);
    }

    @Transactional
    public void delete(Long id) {
        sampleMapper.delete(id);
    }
}
