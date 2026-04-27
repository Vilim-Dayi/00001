package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.dto.CourseStatisticsDTO;
import com.example.grade.dto.StudentGradeDTO;
import com.example.grade.model.Grade;
import com.example.grade.model.Student;
import com.example.grade.repository.GradeRepository;
import com.example.grade.repository.StudentRepository;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class GradeService {

    private final GradeRepository gradeRepository;
    private final StudentRepository studentRepository;

    private static final double PASS_SCORE = 60.0;

    public GradeService(GradeRepository gradeRepository, StudentRepository studentRepository) {
        this.gradeRepository = gradeRepository;
        this.studentRepository = studentRepository;
    }

    public ApiResponse<Grade> getGradeByStudentId(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        Optional<Grade> grade = gradeRepository.findByStudentId(studentId.trim());
        return grade.map(value -> ApiResponse.success(value))
                .orElseGet(() -> ApiResponse.error("成绩不存在"));
    }

    public ApiResponse<List<StudentGradeDTO>> getAllStudentGrades() {
        List<Student> students = studentRepository.findAll();
        List<Grade> grades = gradeRepository.findAll();
        
        Map<String, Grade> gradeMap = grades.stream()
                .collect(Collectors.toMap(Grade::getStudentId, g -> g));
        
        List<StudentGradeDTO> result = students.stream()
                .map(student -> convertToDTO(student, gradeMap.get(student.getStudentId())))
                .sorted(Comparator.comparingDouble(StudentGradeDTO::getTotalScore).reversed())
                .collect(Collectors.toList());
        
        for (int i = 0; i < result.size(); i++) {
            result.get(i).setRank(i + 1);
        }
        
        return ApiResponse.success(result);
    }

    public ApiResponse<StudentGradeDTO> getStudentGrade(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        Optional<Student> studentOpt = studentRepository.findById(studentId.trim());
        if (studentOpt.isEmpty()) {
            return ApiResponse.error("学生不存在");
        }
        
        Student student = studentOpt.get();
        Grade grade = gradeRepository.findByStudentId(studentId.trim()).orElse(null);
        
        return ApiResponse.success(convertToDTO(student, grade));
    }

    public ApiResponse<Grade> saveGrade(Grade grade) {
        if (grade == null) {
            return ApiResponse.error("成绩信息不能为空");
        }
        
        if (grade.getStudentId() == null || grade.getStudentId().trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        if (!studentRepository.existsById(grade.getStudentId().trim())) {
            return ApiResponse.error("学生不存在");
        }
        
        if (!validateScore(grade.getChinese())) {
            return ApiResponse.error("语文成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getMath())) {
            return ApiResponse.error("数学成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getEnglish())) {
            return ApiResponse.error("英语成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getComputer())) {
            return ApiResponse.error("计算机成绩格式不正确（应为0-100之间的数字）");
        }
        
        grade.setStudentId(grade.getStudentId().trim());
        Grade saved = gradeRepository.save(grade);
        return ApiResponse.success("保存成功", saved);
    }

    public ApiResponse<Grade> updateCourseGrade(String studentId, String course, Double score) {
        if (studentId == null || studentId.trim().isEmpty()) {
            return ApiResponse.error("学号不能为空");
        }
        
        if (course == null || course.trim().isEmpty()) {
            return ApiResponse.error("课程名称不能为空");
        }
        
        if (!validateScore(score)) {
            return ApiResponse.error("成绩格式不正确（应为0-100之间的数字）");
        }
        
        Optional<Student> studentOpt = studentRepository.findById(studentId.trim());
        if (studentOpt.isEmpty()) {
            return ApiResponse.error("学生不存在");
        }
        
        Grade grade = gradeRepository.findByStudentId(studentId.trim())
                .orElse(new Grade(studentId.trim()));
        
        switch (course.toLowerCase()) {
            case "chinese":
            case "语文":
                grade.setChinese(score);
                break;
            case "math":
            case "数学":
                grade.setMath(score);
                break;
            case "english":
            case "英语":
                grade.setEnglish(score);
                break;
            case "computer":
            case "计算机":
                grade.setComputer(score);
                break;
            default:
                return ApiResponse.error("不支持的课程：" + course);
        }
        
        Grade saved = gradeRepository.save(grade);
        return ApiResponse.success("修改成功", saved);
    }

    public ApiResponse<List<StudentGradeDTO>> getFailedStudents() {
        List<Student> students = studentRepository.findAll();
        List<Grade> grades = gradeRepository.findAll();
        
        Map<String, Grade> gradeMap = grades.stream()
                .collect(Collectors.toMap(Grade::getStudentId, g -> g));
        
        List<StudentGradeDTO> result = students.stream()
                .map(student -> {
                    Grade grade = gradeMap.get(student.getStudentId());
                    return convertToDTO(student, grade);
                })
                .filter(dto -> dto.getHasFailed() != null && dto.getHasFailed())
                .collect(Collectors.toList());
        
        return ApiResponse.success(result);
    }

    public ApiResponse<List<CourseStatisticsDTO>> getCourseStatistics() {
        List<Grade> grades = gradeRepository.findAll();
        
        List<CourseStatisticsDTO> stats = new ArrayList<>();
        stats.add(calculateStats("语文", grades, Grade::getChinese));
        stats.add(calculateStats("数学", grades, Grade::getMath));
        stats.add(calculateStats("英语", grades, Grade::getEnglish));
        stats.add(calculateStats("计算机", grades, Grade::getComputer));
        
        return ApiResponse.success(stats);
    }

    private CourseStatisticsDTO calculateStats(String courseName, List<Grade> grades, ScoreExtractor extractor) {
        CourseStatisticsDTO dto = new CourseStatisticsDTO(courseName);
        
        List<Double> scores = grades.stream()
                .map(extractor::getScore)
                .filter(Objects::nonNull)
                .collect(Collectors.toList());
        
        if (scores.isEmpty()) {
            dto.setStudentCount(0);
            dto.setPassCount(0);
            dto.setFailCount(0);
            return dto;
        }
        
        dto.setStudentCount(scores.size());
        dto.setMaxScore(Collections.max(scores));
        dto.setMinScore(Collections.min(scores));
        
        double avg = scores.stream().mapToDouble(Double::doubleValue).average().orElse(0.0);
        dto.setAverageScore(Math.round(avg * 100.0) / 100.0);
        
        long passCount = scores.stream().filter(s -> s >= PASS_SCORE).count();
        dto.setPassCount((int) passCount);
        dto.setFailCount(scores.size() - (int) passCount);
        
        return dto;
    }

    private StudentGradeDTO convertToDTO(Student student, Grade grade) {
        StudentGradeDTO dto = new StudentGradeDTO();
        dto.setStudentId(student.getStudentId());
        dto.setName(student.getName());
        dto.setClassName(student.getClassName());
        dto.setPhone(student.getPhone());
        
        if (grade != null) {
            dto.setChinese(grade.getChinese());
            dto.setMath(grade.getMath());
            dto.setEnglish(grade.getEnglish());
            dto.setComputer(grade.getComputer());
            dto.setTotalScore(grade.getTotalScore());
            dto.setAverageScore(Math.round(grade.getAverageScore() * 100.0) / 100.0);
            dto.setHasFailed(grade.hasFailedSubject(PASS_SCORE));
        } else {
            dto.setTotalScore(0.0);
            dto.setAverageScore(0.0);
            dto.setHasFailed(false);
        }
        
        return dto;
    }

    private boolean validateScore(Double score) {
        return score == null || (score >= 0 && score <= 100);
    }

    @FunctionalInterface
    private interface ScoreExtractor {
        Double getScore(Grade grade);
    }
}
