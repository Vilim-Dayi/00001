package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.model.Student;
import com.example.grade.repository.GradeRepository;
import com.example.grade.repository.StudentRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;
import java.util.regex.Pattern;

@Service
public class StudentService {

    private static final Logger logger = LoggerFactory.getLogger(StudentService.class);

    private final StudentRepository studentRepository;
    private final GradeRepository gradeRepository;
    
    private static final Pattern PHONE_PATTERN = Pattern.compile("^1[3-9]\\d{9}$");
    private static final Pattern STUDENT_ID_PATTERN = Pattern.compile("^[a-zA-Z0-9]+$");
    private static final int MAX_STUDENT_ID_LENGTH = 20;
    private static final int MAX_NAME_LENGTH = 50;
    private static final int MAX_CLASS_NAME_LENGTH = 50;

    public StudentService(StudentRepository studentRepository, GradeRepository gradeRepository) {
        this.studentRepository = studentRepository;
        this.gradeRepository = gradeRepository;
    }

    public ApiResponse<List<Student>> getAllStudents() {
        logger.debug("获取所有学生列表");
        List<Student> students = studentRepository.findAll();
        logger.debug("获取到 {} 个学生", students.size());
        return ApiResponse.success(students);
    }

    public ApiResponse<Student> getStudentById(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            logger.warn("获取学生信息失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = studentId.trim();
        logger.debug("获取学生信息，学号: {}", trimmedId);
        
        Optional<Student> student = studentRepository.findById(trimmedId);
        if (student.isPresent()) {
            logger.debug("找到学生: {}", trimmedId);
            return ApiResponse.success(student.get());
        } else {
            logger.warn("学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
    }

    public ApiResponse<List<Student>> searchStudents(String keyword) {
        logger.debug("搜索学生，关键词: {}", keyword);
        List<Student> students = studentRepository.search(keyword);
        logger.debug("搜索结果: {} 个学生", students.size());
        return ApiResponse.success(students);
    }

    public ApiResponse<Student> addStudent(Student student) {
        if (student == null) {
            logger.warn("添加学生失败：学生信息不能为空");
            return ApiResponse.error("学生信息不能为空");
        }
        
        ApiResponse<Student> validationResult = validateStudent(student, true);
        if (!validationResult.isSuccess()) {
            logger.warn("添加学生验证失败: {}", validationResult.getMessage());
            return validationResult;
        }
        
        String trimmedId = student.getStudentId().trim();
        student.setStudentId(trimmedId);
        student.setName(student.getName().trim());
        student.setClassName(student.getClassName().trim());
        student.setPhone(student.getPhone().trim());
        
        if (studentRepository.existsById(trimmedId)) {
            logger.warn("添加学生失败：学号已存在: {}", trimmedId);
            return ApiResponse.error("学号已存在");
        }
        
        Student saved = studentRepository.save(student);
        logger.info("学生添加成功: {} - {}", saved.getStudentId(), saved.getName());
        return ApiResponse.success("添加成功", saved);
    }

    public ApiResponse<Student> updateStudent(Student student) {
        if (student == null) {
            logger.warn("修改学生失败：学生信息不能为空");
            return ApiResponse.error("学生信息不能为空");
        }
        
        if (student.getStudentId() == null || student.getStudentId().trim().isEmpty()) {
            logger.warn("修改学生失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = student.getStudentId().trim();
        
        if (!studentRepository.existsById(trimmedId)) {
            logger.warn("修改学生失败：学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
        
        if (student.getName() != null && student.getName().trim().isEmpty()) {
            logger.warn("修改学生失败：姓名不能为空");
            return ApiResponse.error("姓名不能为空");
        }
        
        if (student.getClassName() != null && student.getClassName().trim().isEmpty()) {
            logger.warn("修改学生失败：班级不能为空");
            return ApiResponse.error("班级不能为空");
        }
        
        if (student.getPhone() != null && student.getPhone().trim().isEmpty()) {
            logger.warn("修改学生失败：手机号不能为空");
            return ApiResponse.error("手机号不能为空");
        }
        
        if (student.getPhone() != null && !PHONE_PATTERN.matcher(student.getPhone().trim()).matches()) {
            logger.warn("修改学生失败：手机号格式不正确");
            return ApiResponse.error("手机号格式不正确（应为11位数字）");
        }
        
        Optional<Student> existingOpt = studentRepository.findById(trimmedId);
        if (existingOpt.isPresent()) {
            Student existing = existingOpt.get();
            
            if (student.getName() != null) {
                existing.setName(student.getName().trim());
            }
            if (student.getClassName() != null) {
                existing.setClassName(student.getClassName().trim());
            }
            if (student.getPhone() != null) {
                existing.setPhone(student.getPhone().trim());
            }
            
            Student saved = studentRepository.save(existing);
            logger.info("学生信息修改成功: {} - {}", saved.getStudentId(), saved.getName());
            return ApiResponse.success("修改成功", saved);
        }
        
        logger.error("更新学生失败，学生不存在: {}", trimmedId);
        return ApiResponse.error("更新失败");
    }

    public ApiResponse<Boolean> deleteStudent(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            logger.warn("删除学生失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = studentId.trim();
        
        if (!studentRepository.existsById(trimmedId)) {
            logger.warn("删除学生失败：学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
        
        gradeRepository.deleteByStudentId(trimmedId);
        logger.debug("已删除学生 {} 的成绩数据", trimmedId);
        
        boolean deleted = studentRepository.deleteById(trimmedId);
        if (deleted) {
            logger.info("学生删除成功: {}", trimmedId);
            return ApiResponse.success("删除成功", true);
        } else {
            logger.error("删除学生失败: {}", trimmedId);
            return ApiResponse.error("删除失败");
        }
    }

    private ApiResponse<Student> validateStudent(Student student, boolean isCreate) {
        if (isCreate) {
            if (student.getStudentId() == null || student.getStudentId().trim().isEmpty()) {
                return ApiResponse.error("学号不能为空");
            }
            
            String trimmedId = student.getStudentId().trim();
            if (trimmedId.length() > MAX_STUDENT_ID_LENGTH) {
                return ApiResponse.error("学号长度不能超过 " + MAX_STUDENT_ID_LENGTH + " 个字符");
            }
            if (!STUDENT_ID_PATTERN.matcher(trimmedId).matches()) {
                return ApiResponse.error("学号只能包含字母和数字");
            }
        }
        
        if (student.getName() == null || student.getName().trim().isEmpty()) {
            return ApiResponse.error("姓名不能为空");
        }
        if (student.getName().trim().length() > MAX_NAME_LENGTH) {
            return ApiResponse.error("姓名长度不能超过 " + MAX_NAME_LENGTH + " 个字符");
        }
        
        if (student.getClassName() == null || student.getClassName().trim().isEmpty()) {
            return ApiResponse.error("班级不能为空");
        }
        if (student.getClassName().trim().length() > MAX_CLASS_NAME_LENGTH) {
            return ApiResponse.error("班级长度不能超过 " + MAX_CLASS_NAME_LENGTH + " 个字符");
        }
        
        if (student.getPhone() == null || student.getPhone().trim().isEmpty()) {
            return ApiResponse.error("手机号不能为空");
        }
        if (!PHONE_PATTERN.matcher(student.getPhone().trim()).matches()) {
            return ApiResponse.error("手机号格式不正确（应为11位数字，以1开头）");
        }
        
        return ApiResponse.success(null);
    }
}
