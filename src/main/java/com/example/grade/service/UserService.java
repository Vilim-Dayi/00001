package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.dto.LoginResponseDTO;
import com.example.grade.repository.UserRepository;
import com.example.grade.security.JwtUtil;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class UserService {

    private static final Logger logger = LoggerFactory.getLogger(UserService.class);
    
    private final UserRepository userRepository;
    private final JwtUtil jwtUtil;

    public UserService(UserRepository userRepository, JwtUtil jwtUtil) {
        this.userRepository = userRepository;
        this.jwtUtil = jwtUtil;
    }

    public ApiResponse<LoginResponseDTO> login(String username, String password) {
        if (username == null || username.trim().isEmpty()) {
            return ApiResponse.error("用户名不能为空");
        }
        if (password == null || password.trim().isEmpty()) {
            return ApiResponse.error("密码不能为空");
        }

        String trimmedUsername = username.trim();
        boolean success = userRepository.validateLogin(trimmedUsername, password.trim());
        
        if (success) {
            String token = jwtUtil.generateToken(trimmedUsername);
            logger.info("用户登录成功: {}", trimmedUsername);
            return ApiResponse.success("登录成功", new LoginResponseDTO(token, trimmedUsername));
        } else {
            logger.warn("登录失败，用户名或密码错误: {}", trimmedUsername);
            return ApiResponse.error("用户名或密码错误");
        }
    }
}
