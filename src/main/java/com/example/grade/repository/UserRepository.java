package com.example.grade.repository;

import com.example.grade.model.User;
import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class UserRepository {

    private static final String FILE_NAME = "users.json";
    private static final String DEFAULT_USERNAME = "admin";
    private static final String DEFAULT_PASSWORD = "123456";

    private final DataStorage dataStorage;

    public UserRepository(DataStorage dataStorage) {
        this.dataStorage = dataStorage;
    }

    @PostConstruct
    public void initDefaultUser() {
        if (!dataStorage.exists(FILE_NAME)) {
            List<User> users = new ArrayList<>();
            users.add(new User(DEFAULT_USERNAME, DEFAULT_PASSWORD));
            UserListWrapper wrapper = new UserListWrapper();
            wrapper.setUsers(users);
            dataStorage.save(FILE_NAME, wrapper);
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

    public boolean validateLogin(String username, String password) {
        Optional<User> user = findByUsername(username);
        return user.isPresent() && user.get().getPassword().equals(password);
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
