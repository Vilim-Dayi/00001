package com.example.grade.repository;

import com.example.grade.model.User;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class UserRepository {

    private static final Logger logger = LoggerFactory.getLogger(UserRepository.class);
    private static final String FILE_NAME = "users.json";
    private static final String DEFAULT_USERNAME = "admin";
    private static final String DEFAULT_PASSWORD = "123456";

    private final DataStorage dataStorage;
    private final PasswordEncoder passwordEncoder;

    public UserRepository(DataStorage dataStorage, PasswordEncoder passwordEncoder) {
        this.dataStorage = dataStorage;
        this.passwordEncoder = passwordEncoder;
    }

    @PostConstruct
    public void initDefaultUser() {
        if (!dataStorage.exists(FILE_NAME)) {
            List<User> users = new ArrayList<>();
            String encodedPassword = passwordEncoder.encode(DEFAULT_PASSWORD);
            users.add(new User(DEFAULT_USERNAME, encodedPassword));
            UserListWrapper wrapper = new UserListWrapper();
            wrapper.setUsers(users);
            dataStorage.save(FILE_NAME, wrapper);
            logger.info("已创建默认用户: admin / 密码已加密存储");
        }
    }

    private List<User> loadAll() {
        UserListWrapper wrapper = dataStorage.load(FILE_NAME, UserListWrapper.class);
        return wrapper != null && wrapper.getUsers() != null ? wrapper.getUsers() : new ArrayList<>();
    }

    public Optional<User> findByUsername(String username) {
        return loadAll().stream()
                .filter(u -> u.getUsername().equals(username))
                .findFirst();
    }

    public boolean validateLogin(String username, String rawPassword) {
        Optional<User> user = findByUsername(username);
        if (user.isEmpty()) {
            logger.warn("用户不存在: {}", username);
            return false;
        }
        
        String storedPassword = user.get().getPassword();
        
        if (isEncodedPassword(storedPassword)) {
            boolean matches = passwordEncoder.matches(rawPassword, storedPassword);
            if (!matches) {
                logger.warn("密码验证失败: {}", username);
            }
            return matches;
        } else {
            boolean matches = storedPassword.equals(rawPassword);
            if (matches) {
                migratePassword(username, rawPassword);
                logger.info("密码已自动迁移为加密格式: {}", username);
            }
            return matches;
        }
    }

    private boolean isEncodedPassword(String password) {
        return password != null && (password.startsWith("$2a$") || 
                                      password.startsWith("$2b$") || 
                                      password.startsWith("$2y$"));
    }

    private void migratePassword(String username, String rawPassword) {
        List<User> users = loadAll();
        for (User user : users) {
            if (user.getUsername().equals(username)) {
                user.setPassword(passwordEncoder.encode(rawPassword));
                break;
            }
        }
        UserListWrapper wrapper = new UserListWrapper();
        wrapper.setUsers(users);
        dataStorage.save(FILE_NAME, wrapper);
    }

    private static class UserListWrapper {
        private List<User> users;

        public List<User> getUsers() {
            return users;
        }

        public void setUsers(List<User> users) {
            this.users = users;
        }
    }
}
