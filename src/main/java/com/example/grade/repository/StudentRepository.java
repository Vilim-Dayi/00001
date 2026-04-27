package com.example.grade.repository;

import com.example.grade.model.Student;
import org.springframework.stereotype.Repository;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

@Repository
public class StudentRepository {

    private static final String FILE_NAME = "students.json";

    private final DataStorage dataStorage;

    public StudentRepository(DataStorage dataStorage) {
        this.dataStorage = dataStorage;
    }

    private List<Student> loadAll() {
        StudentListWrapper wrapper = dataStorage.load(FILE_NAME, StudentListWrapper.class);
        return wrapper != null && wrapper.getStudents() != null ? wrapper.getStudents() : new ArrayList<>();
    }

    private void saveAll(List<Student> students) {
        StudentListWrapper wrapper = new StudentListWrapper();
        wrapper.setStudents(students);
        dataStorage.save(FILE_NAME, wrapper);
    }

    public List<Student> findAll() {
        return new ArrayList<>(loadAll());
    }

    public Optional<Student> findById(String studentId) {
        return loadAll().stream()
                .filter(s -> s.getStudentId().equals(studentId))
                .findFirst();
    }

    public List<Student> search(String keyword) {
        if (keyword == null || keyword.trim().isEmpty()) {
            return findAll();
        }
        String lowerKeyword = keyword.toLowerCase();
        return loadAll().stream()
                .filter(s -> s.getStudentId().toLowerCase().contains(lowerKeyword)
                        || s.getName().toLowerCase().contains(lowerKeyword))
                .collect(Collectors.toList());
    }

    public Student save(Student student) {
        List<Student> students = loadAll();
        Optional<Student> existing = students.stream()
                .filter(s -> s.getStudentId().equals(student.getStudentId()))
                .findFirst();
        
        if (existing.isPresent()) {
            int index = students.indexOf(existing.get());
            students.set(index, student);
        } else {
            students.add(student);
        }
        
        saveAll(students);
        return student;
    }

    public boolean deleteById(String studentId) {
        List<Student> students = loadAll();
        boolean removed = students.removeIf(s -> s.getStudentId().equals(studentId));
        if (removed) {
            saveAll(students);
        }
        return removed;
    }

    public boolean existsById(String studentId) {
        return loadAll().stream()
                .anyMatch(s -> s.getStudentId().equals(studentId));
    }

    private static class StudentListWrapper {
        private List<Student> students;

        public List<Student> getStudents() {
            return students;
        }

        public void setStudents(List<Student> students) {
            this.students = students;
        }
    }
}
