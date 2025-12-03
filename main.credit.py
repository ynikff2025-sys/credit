import streamlit as st
import csv
import matplotlib.pyplot as plt
from typing import List



# Опис класів (ООП)


class Person:


    def __init__(self, surname: str, name: str, patronymic: str):
        self.surname = surname
        self.name = name
        self.patronymic = patronymic

    def get_full_name(self) -> str:
        return f"{self.surname} {self.name} {self.patronymic}"


class Student(Person):

    def __init__(self, surname: str, name: str, patronymic: str,
                 birth_year: int, gender: str, avg_grade: float):
        super().__init__(surname, name, patronymic)
        self.birth_year = birth_year
        self.gender = gender
        self.avg_grade = avg_grade


class SchoolClass:

    def __init__(self, parallel: int, vertical: str):
        self.parallel = parallel
        self.vertical = vertical
        self.students: List[Student] = []

    def add_student(self, student: Student):
        self.students.append(student)

    def get_name(self) -> str:
        return f"{self.parallel}-{self.vertical}"

    def promote_class(self):
        self.parallel += 1


class Employee(Person):

    def __init__(self, surname: str, name: str, patronymic: str, base_salary: float):
        super().__init__(surname, name, patronymic)
        self.base_salary = base_salary

    def calculate_salary(self) -> float:
        return self.base_salary


class Director(Employee):
    def __init__(self, surname: str, name: str, patronymic: str, base_salary: float,
                 pedagogical_exp: int, management_exp: int):
        super().__init__(surname, name, patronymic, base_salary)
        self.pedagogical_exp = pedagogical_exp
        self.management_exp = management_exp

    def calculate_salary(self) -> float:
        return self.base_salary * self.pedagogical_exp / 50 + self.management_exp * 500


class Teacher(Employee):
    def __init__(self, surname: str, name: str, patronymic: str, base_salary: float,
                 pedagogical_exp: int):
        super().__init__(surname, name, patronymic, base_salary)
        self.pedagogical_exp = pedagogical_exp

    def calculate_salary(self) -> float:
        return self.base_salary * self.pedagogical_exp / 30


class Guard(Employee):
    def __init__(self, surname: str, name: str, patronymic: str, base_salary: float,
                 general_exp: int):
        super().__init__(surname, name, patronymic, base_salary)
        self.general_exp = general_exp

    def calculate_salary(self) -> float:
        return self.base_salary + (self.general_exp * 250)


class School:

    def __init__(self):
        self.classes: List[SchoolClass] = []
        self.employees: List[Employee] = []

    def add_class_if_not_exists(self, parallel: int, vertical: str) -> SchoolClass:
        for school_class in self.classes:
            if school_class.parallel == parallel and school_class.vertical == vertical:
                return school_class
        new_class = SchoolClass(parallel, vertical)
        self.classes.append(new_class)
        return new_class

    def remove_graduated_classes(self):
        self.classes = [c for c in self.classes if c.parallel <= 11]


# Функція для читання даних з CSV (список рядків)
def read_csv_data(school_obj, lines):
    try:
        reader = csv.DictReader(lines)
        school_obj.classes = []  # Очищення перед завантаженням

        for row in reader:
            s_class = school_obj.add_class_if_not_exists(int(row['parallel']), row['vertical'])
            student = Student(
                surname=row['surname'],
                name=row['name'],
                patronymic=row['patronymic'],
                birth_year=int(row['birth_year']),
                gender=row['gender'],
                avg_grade=float(row['avg_grade'])
            )
            s_class.add_student(student)
        return True
    except Exception:
        return False



# ЧАСТИНА 2: Інтерфейс Streamlit


st.set_page_config(page_title="Система керування школою", layout="wide")
st.title("Шкільна інформаційна система")

# Збереження стану школи між перезавантаженнями
if 'school' not in st.session_state:
    st.session_state['school'] = School()

school = st.session_state['school']

#  БОКОВА ПАНЕЛЬ: ЗАВАНТАЖЕННЯ
with st.sidebar:
    st.header("Завантаження даних")
    st.info("Завантажте CSV файл для початку роботи.")

    uploaded_file = st.file_uploader("Оберіть файл (CSV)", type="csv")

    if uploaded_file is not None:
        if st.button("Опрацювати файл"):
            try:
                # Читаємо файл, декодуємо в текст і розбиваємо на рядки
                content = uploaded_file.getvalue().decode("utf-8")
                lines = content.splitlines()

                if read_csv_data(school, lines):
                    st.success("Файл успішно завантажено!")
                else:
                    st.error("Помилка структури CSV файлу.")
            except Exception as e:
                st.error(f"Помилка читання: {e}")

#  ОСНОВНА ЧАСТИНА (ВКЛАДКИ)

tab1, tab2 = st.tabs(["Сценарій 1: Статистика", "Сценарій 2: Зарплати"])

with tab1:
    st.header("Статистична інформація")

    all_students = [s for c in school.classes for s in c.students]

    if all_students:
        col1, col2, col3 = st.columns(3)
        total_students = len(all_students)
        boys = len([s for s in all_students if s.gender == 'Ч'])
        girls = len([s for s in all_students if s.gender == 'Ж'])
        avg_in_class = total_students / len(school.classes) if school.classes else 0

        col1.metric("Кількість учнів", total_students)
        col2.metric("Хлопці / Дівчата", f"{boys} / {girls}")
        col3.metric("Середня к-сть у класі", f"{avg_in_class:.1f}")

        # Макс/Мін
        class_sizes = {c.get_name(): len(c.students) for c in school.classes}
        if class_sizes:
            max_class = max(class_sizes, key=class_sizes.get)
            min_class = min(class_sizes, key=class_sizes.get)
            st.text(f"Найбільший клас: {max_class} ({class_sizes[max_class]} учнів)")
            st.text(f"Найменший клас: {min_class} ({class_sizes[min_class]} учнів)")

        st.subheader("Графіки розподілу")

        # Підготовка даних для графіків
        parallels = {}
        verticals = {}
        years = []
        grades_scatter_x = []
        grades_scatter_y = []

        for c in school.classes:
            parallels[c.parallel] = parallels.get(c.parallel, 0) + len(c.students)
            if c.vertical not in verticals:
                verticals[c.vertical] = []
            verticals[c.vertical].append(len(c.students))
            for s in c.students:
                years.append(s.birth_year)
                grades_scatter_x.append(c.parallel)
                grades_scatter_y.append(s.avg_grade)

        # Графіки
        g_col1, g_col2 = st.columns(2)

        with g_col1:
            fig1, ax1 = plt.subplots()
            ax1.bar(sorted(parallels.keys()), [parallels[k] for k in sorted(parallels.keys())])
            ax1.set_title("Кількість учнів по паралелях")
            ax1.set_xlabel("Клас")
            st.pyplot(fig1)



            year_counts = {y: years.count(y) for y in set(years)}
            fig3, ax3 = plt.subplots()
            ax3.plot(sorted(year_counts.keys()), [year_counts[y] for y in sorted(year_counts.keys())], marker='o')
            ax3.set_title("Учні за роком народження")
            ax3.grid(True)
            st.pyplot(fig3)

        with g_col2:
            vert_labels = sorted(verticals.keys())
            vert_avg = [sum(verticals[v]) / len(verticals[v]) for v in vert_labels]
            fig2, ax2 = plt.subplots()
            ax2.bar(vert_labels, vert_avg)
            ax2.set_title("Середня кількість учнів по вертикалях")
            st.pyplot(fig2)

            fig4, ax4 = plt.subplots()
            ax4.scatter(grades_scatter_x, grades_scatter_y, alpha=0.5)
            ax4.set_title("Залежність оцінки від класу")
            ax4.set_xlabel("Клас")
            ax4.set_ylabel("Оцінка")
            st.pyplot(fig4)

        if st.button("Перевести класи на рік вперед"):
            for c in school.classes:
                c.promote_class()
            school.remove_graduated_classes()
            st.success("Класи переведено. 11-ті класи випущені.")
            st.rerun()

    else:
        st.warning("Дані відсутні. Будь ласка, завантажте CSV файл у меню зліва.")

with tab2:
    st.header("Розрахунок зарплат")

    if st.button("Виконати розрахунок"):
        school.employees = []

        # Створення працівників (за умовою задачі)
        d = Director("Петренко", "Іван", "Іванович", 15000, 20, 5)
        t1 = Teacher("Василенко", "Олена", "Петрівна", 12000, 10)
        t2 = Teacher("Сидоренко", "Андрій", "Андрійович", 12000, 5)
        g = Guard("Коваленко", "Сергій", "Вікторович", 11000, 3)

        school.employees.extend([d, t1, t2, g])

        salary_data = []
        for emp in school.employees:
            ped_exp = "-"
            man_exp = "-"
            gen_exp = "-"

            # Перевірка типу для заповнення специфічних полів
            if type(emp) == Director:
                ped_exp = emp.pedagogical_exp
                man_exp = emp.management_exp
            elif type(emp) == Teacher:
                ped_exp = emp.pedagogical_exp
            elif type(emp) == Guard:
                gen_exp = emp.general_exp

            salary_data.append({
                "Посада": type(emp).__name__,
                "ПІБ": emp.get_full_name(),
                "Базова ставка": f"{emp.base_salary:.2f}",
                "Пед. стаж": ped_exp,
                "Стаж кер.": man_exp,
                "Заг. досвід": gen_exp,
                "Зарплата": f"{emp.calculate_salary():.2f}"
            })

        st.table(salary_data)

        # Запис у CSV файл
        csv_file = "salaries.csv"
        headers = ["Посада", "ПІБ", "Базова ставка", "Пед. стаж", "Стаж кер.", "Заг. досвід", "Зарплата"]

        with open(csv_file, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(salary_data)

        with open(csv_file, "rb") as f:
            st.download_button("Завантажити CSV", f, file_name="salaries.csv")