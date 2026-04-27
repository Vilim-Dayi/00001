package com.example.grade.controller;

import com.example.grade.dto.ApiResponse;
import com.example.grade.model.Student;
import com.example.grade.service.StudentService;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/students")
@CrossOrigin(origins = "*")
public class StudentController {

    private final StudentService studentService;

    public StudentController(StudentService studentService) {
        this.studentService = studentService;
    }

    @GetMapping
    public ApiResponse<List<Student>> getAllStudents() {
        return studentService.getAllStudents();
    }

    @GetMapping("/{studentId}")
    public ApiResponse<Student> getStudentById(@PathVariable String studentId) {
        return studentService.getStudentById(studentId);
    }

    @GetMapping("/search")
    public ApiResponse<List<Student>> searchStudents(@RequestParam(required = false) String keyword) {
        return studentService.searchStudents(keyword);
    }

    @PostMapping
    public ApiResponse<Student> addStudent(@RequestBody Student student) {
        return studentService.addStudent(student);
    }

    @PutMapping("/{studentId}")
    public ApiResponse<Student> updateStudent(@PathVariable String studentId, @RequestBody Student student) {
        student.setStudentId(studentId);
        return studentService.updateStudent(student);
    }

    @DeleteMapping("/{studentId}")
    public ApiResponse<Boolean> deleteStudent(@PathVariable String studentId) {
        return studentService.deleteStudent(studentId);
    }
}
