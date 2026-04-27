package com.example.grade.repository;

import com.example.grade.model.Grade;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class GradeRepository {

    private static final String FILE_NAME = "grades.json";

    private final DataStorage dataStorage;

    public GradeRepository(DataStorage dataStorage) {
        this.dataStorage = dataStorage;
    }

    private List<Grade> loadAll() {
        GradeListWrapper wrapper = dataStorage.load(FILE_NAME, GradeListWrapper.class);
        return wrapper != null && wrapper.getGrades() != null ? wrapper.getGrades() : new ArrayList<>();
    }

    private void saveAll(List<Grade> grades) {
        GradeListWrapper wrapper = new GradeListWrapper();
        wrapper.setGrades(grades);
        dataStorage.save(FILE_NAME, wrapper);
    }

    public List<Grade> findAll() {
        return new ArrayList<>(loadAll());
    }

    public Optional<Grade> findByStudentId(String studentId) {
        return loadAll().stream()
                .filter(g -> g.getStudentId().equals(studentId))
                .findFirst();
    }

    public Grade save(Grade grade) {
        List<Grade> grades = loadAll();
        Optional<Grade> existing = grades.stream()
                .filter(g -> g.getStudentId().equals(grade.getStudentId()))
                .findFirst();
        
        if (existing.isPresent()) {
            int index = grades.indexOf(existing.get());
            grades.set(index, grade);
        } else {
            grades.add(grade);
        }
        
        saveAll(grades);
        return grade;
    }

    public boolean deleteByStudentId(String studentId) {
        List<Grade> grades = loadAll();
        boolean removed = grades.removeIf(g -> g.getStudentId().equals(studentId));
        if (removed) {
            saveAll(grades);
        }
        return removed;
    }

    private static class GradeListWrapper {
        private List<Grade> grades;

        public List<Grade> getGrades() {
            return grades;
        }

        public void setGrades(List<Grade> grades) {
            this.grades = grades;
        }
    }
}
