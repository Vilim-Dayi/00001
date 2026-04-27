package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.model.Student;
import com.example.grade.repository.GradeRepository;
import com.example.grade.repository.StudentRepository;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;
import java.util.regex.Pattern;

@Service
public class StudentService {

    private final StudentRepository studentRepository;
    private final GradeRepository gradeRepository;
    
    private static final Pattern PHONE_PATTERN = Pattern.compile("^1[3-9]\\d{9}$");

    public StudentService(StudentRepository studentRepository, GradeRepository gradeRepository) {
        this.studentRepository = studentRepository;
        this.gradeRepository = gradeRepository;
    }

    public ApiResponse<List<Student>> getAllStudents() {
        List<Student> students = studentRepository.findAll();
        return ApiResponse.success(students);
    }

    public ApiResponse<Student> getStudentById(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        Optional<Student> student = studentRepository.findById(studentId.trim());
        return student.map(value -> ApiResponse.success(value))
                .orElseGet(() -> ApiResponse.error("学生不存在"));
    }

    public ApiResponse<List<Student>> searchStudents(String keyword) {
        List<Student> students = studentRepository.search(keyword);
        return ApiResponse.success(students);
    }

    public ApiResponse<Student> addStudent(Student student) {
        if (student == null) {
            return ApiResponse.error("学生信息不能为空");
        }
        
        if (student.getStudentId() == null || student.getStudentId().trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        if (student.getName() == null || student.getName().trim().isEmpty()) {
            return ApiResponse.error("姓名不能为空");
        }
        
        if (student.getClassName() == null || student.getClassName().trim().isEmpty()) {
            return ApiResponse.error("班级不能为空");
        }
        
        if (student.getPhone() == null || student.getPhone().trim().isEmpty()) {
            return ApiResponse.error("手机号不能为空");
        }
        
        if (!PHONE_PATTERN.matcher(student.getPhone().trim()).matches()) {
            return ApiResponse.error("手机号格式不正确（应为11位数字）");
        }
        
        if (studentRepository.existsById(student.getStudentId().trim())) {
            return ApiResponse.error("学号已存在");
        }
        
        student.setStudentId(student.getStudentId().trim());
        student.setName(student.getName().trim());
        student.setClassName(student.getClassName().trim());
        student.setPhone(student.getPhone().trim());
        
        Student saved = studentRepository.save(student);
        return ApiResponse.success("添加成功", saved);
    }

    public ApiResponse<Student> updateStudent(Student student) {
        if (student == null) {
            return ApiResponse.error("学生信息不能为空");
        }
        
        if (student.getStudentId() == null || student.getStudentId().trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        if (!studentRepository.existsById(student.getStudentId().trim())) {
            return ApiResponse.error("学生不存在");
        }
        
        if (student.getName() != null && student.getName().trim().isEmpty()) {
            return ApiResponse.error("姓名不能为空");
        }
        
        if (student.getClassName() != null && student.getClassName().trim().isEmpty()) {
            return ApiResponse.error("班级不能为空");
        }
        
        if (student.getPhone() != null && student.getPhone().trim().isEmpty()) {
            return ApiResponse.error("手机号不能为空");
        }
        
        if (student.getPhone() != null && !PHONE_PATTERN.matcher(student.getPhone().trim()).matches()) {
            return ApiResponse.error("手机号格式不正确（应为11位数字）");
        }
        
        Optional<Student> existingOpt = studentRepository.findById(student.getStudentId().trim());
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
            return ApiResponse.success("修改成功", saved);
        }
        
        return ApiResponse.error("更新失败");
    }

    public ApiResponse<Boolean> deleteStudent(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        if (!studentRepository.existsById(studentId.trim())) {
            return ApiResponse.error("学生不存在");
        }
        
        gradeRepository.deleteByStudentId(studentId.trim());
        
        boolean deleted = studentRepository.deleteById(studentId.trim());
        if (deleted) {
            return ApiResponse.success("删除成功", true);
        } else {
            return ApiResponse.error("删除失败");
        }
    }
}
