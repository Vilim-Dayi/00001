package com.example.grade.repository;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import jakarta.annotation.PostConstruct;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

@Component
public class DataStorage {

    @Value("${data.file.path:data}")
    private String dataPath;

    private final ObjectMapper objectMapper;

    public DataStorage() {
        this.objectMapper = new ObjectMapper();
        this.objectMapper.enable(SerializationFeature.INDENT_OUTPUT);
    }

    @PostConstruct
    public void init() {
        Path path = Paths.get(dataPath);
        if (!Files.exists(path)) {
            try {
                Files.createDirectories(path);
            } catch (IOException e) {
                throw new RuntimeException("无法创建数据目录: " + dataPath, e);
            }
        }
    }

    public <T> T load(String fileName, Class<T> clazz) {
        File file = new File(dataPath, fileName);
        if (!file.exists()) {
            return null;
        }
        try {
            return objectMapper.readValue(file, clazz);
        } catch (IOException e) {
            throw new RuntimeException("读取数据文件失败: " + fileName, e);
        }
    }

    public void save(String fileName, Object data) {
        File file = new File(dataPath, fileName);
        try {
            objectMapper.writeValue(file, data);
        } catch (IOException e) {
            throw new RuntimeException("保存数据文件失败: " + fileName, e);
        }
    }

    public boolean exists(String fileName) {
        File file = new File(dataPath, fileName);
        return file.exists();
    }
}
