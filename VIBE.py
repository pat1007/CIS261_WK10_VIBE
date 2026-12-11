#Patrick Theckston
#CIS261
#VIBE Coding

import csv
import math
import os
import sys


DATA_FILE = "student_grades.txt"


def get_test_scores():
    """Prompt for three test scores between 0 and 100."""
    scores = []
    for number in range(1, 4):
        while True:
            try:
                score = float(input(f"Test {number} score: "))
                if 0 <= score <= 100:
                    scores.append(score)
                    break
                print("Scores must be between 0 and 100.")
            except ValueError:
                print("Enter a valid number.")
    return scores


def calculate_average(scores):
    return sum(scores) / 3


def calculate_grade(average):
    """Return the letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test_scores):
        self.name = name
        self.id = student_id
        self.update_scores(test_scores)

    def update_scores(self, test_scores):
        scores = [float(score) for score in test_scores]
        if len(scores) != 3:
            raise ValueError("A student must have exactly three test scores.")
        if any(
            not math.isfinite(score) or not 0 <= score <= 100
            for score in scores
        ):
            raise ValueError("Test scores must be between 0 and 100.")

        self.test_scores = scores
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)


def add_student(students):
    student_id = input("Student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return
    if student_id in students:
        print("A student with that ID already exists.")
        return

    name = input("Student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    scores = get_test_scores()
    students[student_id] = Student(name, student_id, scores)
    print(f"Record added for {name}.")
    save_students(students)


def display_students(students):
    if not students:
        print("No student records found.")
        return

    print("\nStudent Records")
    print(
        f"{'Student ID':<12} | {'Name':<20} | {'Test 1':>7} | "
        f"{'Test 2':>7} | {'Test 3':>7} | {'Average':>7} | Grade"
    )
    print("-" * 88)
    for student in students.values():
        scores = student.test_scores
        print(
            f"{student.id:<12} | {student.name:<20} | "
            f"{scores[0]:>7.2f} | {scores[1]:>7.2f} | "
            f"{scores[2]:>7.2f} | {student.average:>7.2f} | "
            f"{student.grade}"
        )


def update_student(students):
    student_id = input("Student ID to update: ").strip()
    if student_id not in students:
        print("Student record not found.")
        return

    student = students[student_id]
    name = input(f"Student name [{student.name}]: ").strip()
    if name:
        student.name = name
    print("Enter the student's updated test scores.")
    scores = get_test_scores()
    student.update_scores(scores)
    print(f"Record updated for {student.name}.")
    save_students(students)


def delete_student(students):
    student_id = input("Student ID to delete: ").strip()
    student = students.pop(student_id, None)
    if student is None:
        print("Student record not found.")
    else:
        print(f"Record deleted for {student.name}.")
        save_students(students)


def display_class_statistics(students):
    if not students:
        print("No student records available for class statistics.")
        return

    highest = max(students.values(), key=lambda student: student.average)
    lowest = min(students.values(), key=lambda student: student.average)
    class_average = sum(
        student.average for student in students.values()
    ) / len(students)

    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average: {lowest.average:.2f} ({lowest.name})")
    print(f"Class average: {class_average:.2f}")


def search_student(students):
    search_name = input("Enter all or part of the student's name: ").strip()
    if not search_name:
        print("Search name cannot be empty.")
        return

    matches = {
        student_id: student
        for student_id, student in students.items()
        if search_name.casefold() in student.name.casefold()
    }
    if matches:
        display_students(matches)
    else:
        print("No matching students found.")


def save_students(students):
    try:
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file, delimiter="|", lineterminator="\n")
            for student in students.values():
                writer.writerow(
                    [
                        student.name,
                        student.id,
                        *student.test_scores,
                        student.average,
                        student.grade,
                    ]
                )
        print(f"Saved {len(students)} student record(s) to {DATA_FILE}.")
    except (OSError, UnicodeError) as error:
        print(f"Could not save student records to {DATA_FILE}: {error}")


def load_students():
    students = {}
    try:
        with open(DATA_FILE, newline="", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter="|")
            for line_number, row in enumerate(reader, start=1):
                try:
                    if len(row) != 7:
                        raise ValueError("record must contain seven pipe-delimited fields")

                    name = row[0].strip()
                    student_id = row[1].strip()
                    scores = [float(score) for score in row[2:5]]
                    saved_average = float(row[5])
                    saved_grade = row[6].strip()
                    if not student_id or not name:
                        raise ValueError("student ID and name are required")
                    if student_id in students:
                        raise ValueError(f"duplicate student ID {student_id}")

                    student = Student(name, student_id, scores)
                    if (
                        not math.isfinite(saved_average)
                        or not math.isclose(
                            saved_average, student.average, abs_tol=1e-9
                        )
                        or saved_grade != student.grade
                    ):
                        raise ValueError("saved average or grade does not match scores")
                    students[student_id] = student
                except ValueError as error:
                    print(
                        f"Skipping invalid record on line {line_number}: {error}"
                    )
    except FileNotFoundError:
        print(f"No saved records found. A new {DATA_FILE} will be created.")
    except (OSError, UnicodeError, csv.Error) as error:
        print(f"Could not load student records from {DATA_FILE}: {error}")
    else:
        print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")
    return students


def read_menu_choice():
    if not sys.stdin.isatty():
        return input("Choose an option (or type ESC to exit): ").strip()

    if os.name == "nt":
        import msvcrt

        key = msvcrt.getch()
        while key in (b"\x00", b"\xe0"):
            key = msvcrt.getch()
        choice = key.decode("utf-8", errors="ignore")
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        old_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, old_settings
            )
    print()
    return choice


def main():
    students = load_students()
    while True:
        print("\nStudent Record Manager")
        print("1. Add student")
        print("2. View all students")
        print("3. Update student")
        print("4. Delete student")
        print("5. Display class statistics")
        print("6. Search for a student by name")
        print("7. Save student records")
        print("Press ESC to save and exit")
        choice = read_menu_choice()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            update_student(students)
        elif choice == "4":
            delete_student(students)
        elif choice == "5":
            display_class_statistics(students)
        elif choice == "6":
            search_student(students)
        elif choice == "7":
            save_students(students)
        elif choice == "\x1b" or choice.casefold() == "esc":
            save_students(students)
            print("Goodbye.")
            break
        else:
            print("Invalid choice. Select a number from 1 to 7, or press ESC.")


if __name__ == "__main__":
    main()
