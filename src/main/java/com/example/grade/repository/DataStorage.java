package com.example.grade.repository;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.concurrent.locks.ReadWriteLock;
import java.util.concurrent.locks.ReentrantReadWriteLock;

@Component
public class DataStorage {

    private static final Logger logger = LoggerFactory.getLogger(DataStorage.class);

    @Value("${data.file.path:data}")
    private String dataPath;

    private final ObjectMapper objectMapper;
    private final ReadWriteLock lock;

    public DataStorage() {
        this.objectMapper = new ObjectMapper();
        this.objectMapper.enable(SerializationFeature.INDENT_OUTPUT);
        this.lock = new ReentrantReadWriteLock();
    }

    @PostConstruct
    public void init() {
        Path path = Paths.get(dataPath);
        if (!Files.exists(path)) {
            try {
                Files.createDirectories(path);
                logger.info("数据目录已创建: {}", dataPath);
            } catch (IOException e) {
                logger.error("无法创建数据目录: {}", dataPath, e);
                throw new RuntimeException("无法创建数据目录: " + dataPath, e);
            }
        } else {
            logger.info("数据目录已存在: {}", dataPath);
        }
    }

    public <T> T load(String fileName, Class<T> clazz) {
        lock.readLock().lock();
        try {
            File file = new File(dataPath, fileName);
            if (!file.exists()) {
                logger.debug("数据文件不存在: {}", fileName);
                return null;
            }
            T data = objectMapper.readValue(file, clazz);
            logger.debug("已读取数据文件: {}", fileName);
            return data;
        } catch (IOException e) {
            logger.error("读取数据文件失败: {}", fileName, e);
            throw new RuntimeException("读取数据文件失败: " + fileName, e);
        } finally {
            lock.readLock().unlock();
        }
    }

    public void save(String fileName, Object data) {
        lock.writeLock().lock();
        try {
            File file = new File(dataPath, fileName);
            File tempFile = new File(dataPath, fileName + ".tmp");
            
            objectMapper.writeValue(tempFile, data);
            
            if (file.exists()) {
                file.delete();
            }
            tempFile.renameTo(file);
            
            logger.debug("已保存数据文件: {}", fileName);
        } catch (IOException e) {
            logger.error("保存数据文件失败: {}", fileName, e);
            throw new RuntimeException("保存数据文件失败: " + fileName, e);
        } finally {
            lock.writeLock().unlock();
        }
    }

    public boolean exists(String fileName) {
        lock.readLock().lock();
        try {
            File file = new File(dataPath, fileName);
            boolean exists = file.exists();
            logger.debug("检查文件是否存在: {} -> {}", fileName, exists);
            return exists;
        } finally {
            lock.readLock().unlock();
        }
    }
}
