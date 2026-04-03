import sqlite3
import json

class Student:
    def __init__(self, first_name, last_name, middle_name, group, grades):
        self.first_name = first_name
        self.last_name = last_name
        self.middle_name = middle_name
        self.group = group
        self.grades = grades

class StudentDatabase:
    def __init__(self, db_name='students.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT,
                last_name TEXT,
                middle_name TEXT,
                group_name TEXT,
                grades TEXT
            )
        ''')
        self.conn.commit()

    def add_student(self, student):
        self.cursor.execute('''
            INSERT INTO students (first_name, last_name, middle_name, group_name, grades)
            VALUES (?, ?, ?, ?, ?)
        ''', (student.first_name, student.last_name, student.middle_name, student.group, json.dumps(student.grades)))
        self.conn.commit()

    def get_all_students(self):
        self.cursor.execute('SELECT * FROM students')
        return self.cursor.fetchall()

    def get_student_by_id(self, student_id):
        self.cursor.execute('SELECT * FROM students WHERE id=?', (student_id,))
        return self.cursor.fetchone()

    def update_student(self, student_id, student):
        self.cursor.execute('''
            UPDATE students SET first_name=?, last_name=?, middle_name=?, group_name=?, grades=?
            WHERE id=?
        ''', (student.first_name, student.last_name, student.middle_name, student.group, json.dumps(student.grades), student_id))
        self.conn.commit()

    def delete_student(self, student_id):
        self.cursor.execute('DELETE FROM students WHERE id=?', (student_id,))
        self.conn.commit()

    def get_students_avg_score_by_group(self, group_name):
        self.cursor.execute('SELECT grades FROM students WHERE group_name=?', (group_name,))
        grades_list = self.cursor.fetchall()
        total_score = 0
        count = 0
        for (grades_json,) in grades_list:
            grades = json.loads(grades_json)
            total_score += sum(grades) / len(grades)
            count += 1
        if count == 0:
            return 0
        return total_score / count

    def close(self):
        self.conn.close()

def input_student():
    first_name = input("Введите имя: ")
    last_name = input("Введите фамилию: ")
    middle_name = input("Введите отчество: ")
    group = input("Введите группу: ")
    grades = []
    for i in range(4):
        while True:
            try:
                grade = int(input(f"Введите оценку {i+1} (целое число): "))
                break
            except ValueError:
                print("Пожалуйста, введите целое число.")
        grades.append(grade)
    return Student(first_name, last_name, middle_name, group, grades)

def main():
    db = StudentDatabase()
    while True:
        print("\nВыберите действие:")
        print("1. Добавить нового студента")
        print("2. Просмотр всех студентов")
        print("3. Просмотр одного студента по ID")
        print("4. Редактировать студента по ID")
        print("5. Удалить студента по ID")
        print("6. Просмотр среднего балла студентов у конкретной группы")
        print("0. Выход")
        choice = input("Введите номер действия: ")

        if choice == '1':
            student = input_student()
            db.add_student(student)
            print("Студент добавлен.")
        elif choice == '2':
            students = db.get_all_students()
            for s in students:
                print(f"ID: {s[0]}, Имя: {s[1]}, Фамилия: {s[2]}, Отчество: {s[3]}, Группа: {s[4]}, Оценки: {json.loads(s[5])}")
        elif choice == '3':
            student_id = int(input("Введите ID студента: "))
            s = db.get_student_by_id(student_id)
            if s:
                grades = json.loads(s[5])
                avg_score = sum(grades) / len(grades)
                print(f"ID: {s[0]}, Имя: {s[1]}, Фамилия: {s[2]}, Отчество: {s[3]}, Группа: {s[4]}, Оценки: {grades}, Средний балл: {avg_score:.2f}")
            else:
                print("Студент не найден.")
        elif choice == '4':
            student_id = int(input("Введите ID студента для редактирования: "))
            s = db.get_student_by_id(student_id)
            if s:
                print("Введите новые данные (оставьте пустым, чтобы оставить без изменений):")
                first_name = input(f"Имя ({s[1]}): ") or s[1]
                last_name = input(f"Фамилия ({s[2]}): ") or s[2]
                middle_name = input(f"Отчество ({s[3]}): ") or s[3]
                group = input(f"Группа ({s[4]}): ") or s[4]
                grades_input = input("Оценки через запятую (например: 4,5,3,4): ")
                if grades_input:
                    grades = list(map(int, grades_input.split(',')))
                else:
                    grades = json.loads(s[5])
                updated_student = Student(first_name, last_name, middle_name, group, grades)
                db.update_student(student_id, updated_student)
                print("Данные обновлены.")
            else:
                print("Студент не найден.")
        elif choice == '5':
            student_id = int(input("Введите ID студента для удаления: "))
            db.delete_student(student_id)
            print("Студент удален.")
        elif choice == '6':
            group_name = input("Введите название группы: ")
            avg = db.get_students_avg_score_by_group(group_name)
            print(f"Средний балл студентов группы '{group_name}': {avg:.2f}")
        elif choice == '0':
            break
        else:
            print("Некорректный выбор.")
    db.close()

if __name__ == "__main__":
    main()