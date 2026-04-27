package com.example.grade.model;

public class Student {
    private String studentId;
    private String name;
    private String className;
    private String phone;

    public Student() {
    }

    public Student(String studentId, String name, String className, String phone) {
        this.studentId = studentId;
        this.name = name;
        this.className = className;
        this.phone = phone;
    }

    public String getStudentId() {
        return studentId;
    }

    public void setStudentId(String studentId) {
        this.studentId = studentId;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getClassName() {
        return className;
    }

    public void setClassName(String className) {
        this.className = className;
    }

    public String getPhone() {
        return phone;
    }

    public void setPhone(String phone) {
        this.phone = phone;
    }
}
