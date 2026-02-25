package com.study.jwt.repository.mapper;

import com.study.jwt.dto.SampleDto;
import org.apache.ibatis.annotations.Mapper;

import java.util.List;

@Mapper
public interface SampleMapper {
    List<SampleDto> findAll();
    SampleDto findById(Long id);
    int insert(SampleDto sample);
    int update(SampleDto sample);
    int delete(Long id);
}
