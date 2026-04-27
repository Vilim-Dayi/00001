package com.example.grade.model;

public class Grade {
    private String studentId;
    private Double chinese;
    private Double math;
    private Double english;
    private Double computer;

    public Grade() {
    }

    public Grade(String studentId) {
        this.studentId = studentId;
    }

    public Grade(String studentId, Double chinese, Double math, Double english, Double computer) {
        this.studentId = studentId;
        this.chinese = chinese;
        this.math = math;
        this.english = english;
        this.computer = computer;
    }

    public String getStudentId() {
        return studentId;
    }

    public void setStudentId(String studentId) {
        this.studentId = studentId;
    }

    public Double getChinese() {
        return chinese;
    }

    public void setChinese(Double chinese) {
        this.chinese = chinese;
    }

    public Double getMath() {
        return math;
    }

    public void setMath(Double math) {
        this.math = math;
    }

    public Double getEnglish() {
        return english;
    }

    public void setEnglish(Double english) {
        this.english = english;
    }

    public Double getComputer() {
        return computer;
    }

    public void setComputer(Double computer) {
        this.computer = computer;
    }

    public Double getTotalScore() {
        double total = 0.0;
        if (chinese != null) total += chinese;
        if (math != null) total += math;
        if (english != null) total += english;
        if (computer != null) total += computer;
        return total;
    }

    public Double getAverageScore() {
        int count = 0;
        double total = 0.0;
        if (chinese != null) {
            total += chinese;
            count++;
        }
        if (math != null) {
            total += math;
            count++;
        }
        if (english != null) {
            total += english;
            count++;
        }
        if (computer != null) {
            total += computer;
            count++;
        }
        return count > 0 ? total / count : 0.0;
    }

    public boolean hasFailedSubject(double passScore) {
        if (chinese != null && chinese < passScore) return true;
        if (math != null && math < passScore) return true;
        if (english != null && english < passScore) return true;
        if (computer != null && computer < passScore) return true;
        return false;
    }
}
