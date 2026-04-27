package com.example.grade.service;

import com.example.grade.dto.ApiResponse;
import com.example.grade.dto.CourseStatisticsDTO;
import com.example.grade.dto.StudentGradeDTO;
import com.example.grade.model.Grade;
import com.example.grade.model.Student;
import com.example.grade.repository.GradeRepository;
import com.example.grade.repository.StudentRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class GradeService {

    private static final Logger logger = LoggerFactory.getLogger(GradeService.class);

    private final GradeRepository gradeRepository;
    private final StudentRepository studentRepository;

    private static final double PASS_SCORE = 60.0;

    public GradeService(GradeRepository gradeRepository, StudentRepository studentRepository) {
        this.gradeRepository = gradeRepository;
        this.studentRepository = studentRepository;
    }

    public ApiResponse<Grade> getGradeByStudentId(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            logger.warn("获取成绩失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = studentId.trim();
        logger.debug("获取学生成绩，学号: {}", trimmedId);
        
        Optional<Grade> grade = gradeRepository.findByStudentId(trimmedId);
        return grade.map(value -> {
            logger.debug("找到成绩记录: {}", trimmedId);
            return ApiResponse.success(value);
        }).orElseGet(() -> {
            logger.warn("成绩不存在: {}", trimmedId);
            return ApiResponse.error("成绩不存在");
        });
    }

    public ApiResponse<List<StudentGradeDTO>> getAllStudentGrades() {
        logger.debug("获取所有学生成绩列表");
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
        
        logger.debug("获取到 {} 个学生的成绩", result.size());
        return ApiResponse.success(result);
    }

    public ApiResponse<StudentGradeDTO> getStudentGrade(String studentId) {
        if (studentId == null || studentId.trim().isEmpty()) {
            logger.warn("获取学生成绩失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = studentId.trim();
        logger.debug("获取学生详细成绩信息，学号: {}", trimmedId);
        
        Optional<Student> studentOpt = studentRepository.findById(trimmedId);
        if (studentOpt.isEmpty()) {
            logger.warn("获取学生成绩失败：学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
        
        Student student = studentOpt.get();
        Grade grade = gradeRepository.findByStudentId(trimmedId).orElse(null);
        
        return ApiResponse.success(convertToDTO(student, grade));
    }

    public ApiResponse<Grade> saveGrade(Grade grade) {
        if (grade == null) {
            logger.warn("保存成绩失败：成绩信息不能为空");
            return ApiResponse.error("成绩信息不能为空");
        }
        
        if (grade.getStudentId() == null || grade.getStudentId().trim().isEmpty()) {
            logger.warn("保存成绩失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = grade.getStudentId().trim();
        
        if (!studentRepository.existsById(trimmedId)) {
            logger.warn("保存成绩失败：学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
        
        if (!validateScore(grade.getChinese())) {
            logger.warn("保存成绩失败：语文成绩格式不正确");
            return ApiResponse.error("语文成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getMath())) {
            logger.warn("保存成绩失败：数学成绩格式不正确");
            return ApiResponse.error("数学成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getEnglish())) {
            logger.warn("保存成绩失败：英语成绩格式不正确");
            return ApiResponse.error("英语成绩格式不正确（应为0-100之间的数字）");
        }
        if (!validateScore(grade.getComputer())) {
            logger.warn("保存成绩失败：计算机成绩格式不正确");
            return ApiResponse.error("计算机成绩格式不正确（应为0-100之间的数字）");
        }
        
        grade.setStudentId(trimmedId);
        Grade saved = gradeRepository.save(grade);
        logger.info("成绩保存成功: {}", trimmedId);
        return ApiResponse.success("保存成功", saved);
    }

    public ApiResponse<Grade> updateCourseGrade(String studentId, String course, Double score) {
        if (studentId == null || studentId.trim().isEmpty()) {
            logger.warn("更新课程成绩失败：学号不能为空");
            return ApiResponse.error("学号不能为空");
        }
        
        String trimmedId = studentId.trim();
        
        if (course == null || course.trim().isEmpty()) {
            logger.warn("更新课程成绩失败：课程名称不能为空");
            return ApiResponse.error("课程名称不能为空");
        }
        
        if (!validateScore(score)) {
            logger.warn("更新课程成绩失败：成绩格式不正确");
            return ApiResponse.error("成绩格式不正确（应为0-100之间的数字）");
        }
        
        Optional<Student> studentOpt = studentRepository.findById(trimmedId);
        if (studentOpt.isEmpty()) {
            logger.warn("更新课程成绩失败：学生不存在: {}", trimmedId);
            return ApiResponse.error("学生不存在");
        }
        
        Grade grade = gradeRepository.findByStudentId(trimmedId)
                .orElse(new Grade(trimmedId));
        
        String courseName = course.trim();
        switch (courseName.toLowerCase()) {
            case "chinese":
            case "语文":
                grade.setChinese(score);
                logger.info("更新学生 {} 的语文成绩: {}", trimmedId, score);
                break;
            case "math":
            case "数学":
                grade.setMath(score);
                logger.info("更新学生 {} 的数学成绩: {}", trimmedId, score);
                break;
            case "english":
            case "英语":
                grade.setEnglish(score);
                logger.info("更新学生 {} 的英语成绩: {}", trimmedId, score);
                break;
            case "computer":
            case "计算机":
                grade.setComputer(score);
                logger.info("更新学生 {} 的计算机成绩: {}", trimmedId, score);
                break;
            default:
                logger.warn("更新课程成绩失败：不支持的课程: {}", courseName);
                return ApiResponse.error("不支持的课程：" + courseName);
        }
        
        Grade saved = gradeRepository.save(grade);
        return ApiResponse.success("修改成功", saved);
    }

    public ApiResponse<List<StudentGradeDTO>> getFailedStudents() {
        logger.debug("查询不及格学生");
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
        
        logger.debug("查询到 {} 个不及格学生", result.size());
        return ApiResponse.success(result);
    }

    public ApiResponse<List<CourseStatisticsDTO>> getCourseStatistics() {
        logger.debug("获取课程统计数据");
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
        
        logger.debug("{} 统计 - 人数: {}, 最高: {}, 最低: {}, 平均: {}, 及格: {}, 不及格: {}",
                courseName, scores.size(), dto.getMaxScore(), dto.getMinScore(),
                dto.getAverageScore(), dto.getPassCount(), dto.getFailCount());
        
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
