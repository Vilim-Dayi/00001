package com.example.grade.controller;

import com.example.grade.dto.ApiResponse;
import com.example.grade.dto.CourseStatisticsDTO;
import com.example.grade.dto.StudentGradeDTO;
import com.example.grade.model.Grade;
import com.example.grade.service.GradeService;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/grades")
@CrossOrigin(origins = "*")
public class GradeController {

    private final GradeService gradeService;

    public GradeController(GradeService gradeService) {
        this.gradeService = gradeService;
    }

    @GetMapping
    public ApiResponse<List<StudentGradeDTO>> getAllStudentGrades() {
        return gradeService.getAllStudentGrades();
    }

    @GetMapping("/{studentId}")
    public ApiResponse<StudentGradeDTO> getStudentGrade(@PathVariable String studentId) {
        return gradeService.getStudentGrade(studentId);
    }

    @PostMapping
    public ApiResponse<Grade> saveGrade(@RequestBody Grade grade) {
        return gradeService.saveGrade(grade);
    }

    @PutMapping("/{studentId}/course")
    public ApiResponse<Grade> updateCourseGrade(
            @PathVariable String studentId,
            @RequestBody Map<String, Object> request) {
        String course = (String) request.get("course");
        Object scoreObj = request.get("score");
        Double score = null;
        
        if (scoreObj instanceof Number) {
            score = ((Number) scoreObj).doubleValue();
        } else if (scoreObj instanceof String) {
            try {
                score = Double.parseDouble((String) scoreObj);
            } catch (NumberFormatException e) {
                return ApiResponse.error("成绩格式不正确");
            }
        }
        
        return gradeService.updateCourseGrade(studentId, course, score);
    }

    @GetMapping("/failed")
    public ApiResponse<List<StudentGradeDTO>> getFailedStudents() {
        return gradeService.getFailedStudents();
    }

    @GetMapping("/statistics")
    public ApiResponse<List<CourseStatisticsDTO>> getCourseStatistics() {
        return gradeService.getCourseStatistics();
    }
}
