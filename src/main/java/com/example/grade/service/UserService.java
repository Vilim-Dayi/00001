package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.repository.UserRepository;
import org.springframework.stereotype.Service;

@Service
public class UserService {

    private final UserRepository userRepository;

    public UserService(UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    public ApiResponse<Boolean> login(String username, String password) {
        if (username == null || username.trim().isEmpty()) {
            return ApiResponse.error("用户名不能为空");
        }
        if (password == null || password.trim().isEmpty()) {
            return ApiResponse.error("密码不能为空");
        }

        boolean success = userRepository.validateLogin(username.trim(), password.trim());
        if (success) {
            return ApiResponse.success("登录成功", true);
        } else {
            return ApiResponse.error("用户名或密码错误");
        }
    }
}
