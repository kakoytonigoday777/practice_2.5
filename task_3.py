import requests
import sqlite3

URL = "https://www.cbr-xml-daily.ru/daily_json.js"

conn = sqlite3.connect('resource/currencies.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS Valutes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    CharCode TEXT UNIQUE,
    Name TEXT,
    Value REAL
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS Groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS GroupValutes (
    group_id INTEGER,
    valute_id INTEGER,
    PRIMARY KEY (group_id, valute_id),
    FOREIGN KEY (group_id) REFERENCES Groups(id),
    FOREIGN KEY (valute_id) REFERENCES Valutes(id)
)
''')

conn.commit()

def load_course():
    try:
        response = requests.get(URL)
        response.raise_for_status()
        data = response.json()
        valutes = data['Valute']
        save_valutes_to_db(valutes)
        print("Курсы успешно загружены и сохранены в базу данных.")
        return valutes
    except:
        return None

def save_valutes_to_db(valutes):
    cursor.execute('DELETE FROM Valutes')
    for key, info in valutes.items():
        cursor.execute('''
            INSERT OR REPLACE INTO Valutes (CharCode, Name, Value)
            VALUES (?, ?, ?)
        ''', (info['CharCode'], info['Name'], info['Value']))
    conn.commit()

def show_all():
    cursor.execute('SELECT CharCode, Name, Value FROM Valutes')
    valutes = cursor.fetchall()
    if not valutes:
        print("Нет данных о курсах")
        return
    print("\nВсе валюты и курсы:")
    for char_code, name, value in valutes:
        print(f"{char_code}: {name} - {value:.2f} руб.")

def get_by_code(code):
    cursor.execute('SELECT CharCode, Name, Value FROM Valutes WHERE CharCode = ?', (code,))
    return cursor.fetchone()

def load_groups():
    cursor.execute('SELECT id, name FROM Groups')
    groups = {}
    for group_id, name in cursor.fetchall():
        cursor.execute('''
            SELECT Valutes.CharCode FROM Valutes
            JOIN GroupValutes ON Valutes.id = GroupValutes.valute_id
            WHERE GroupValutes.group_id = ?
        ''', (group_id,))
        valutes = [row[0] for row in cursor.fetchall()]
        groups[name] = valutes
    return groups

def create_group(name):
    try:
        cursor.execute('INSERT INTO Groups (name) VALUES (?)', (name,))
        conn.commit()
        print(f"Группа '{name}' создана.")
    except:
        print("Группа с таким именем уже существует.")

def add_valute_to_group(group_name, valute_char_code):
    cursor.execute('SELECT id FROM Groups WHERE name = ?', (group_name,))
    group = cursor.fetchone()
    cursor.execute('SELECT id FROM Valutes WHERE CharCode = ?', (valute_char_code,))
    valute = cursor.fetchone()
    if group and valute:
        try:
            cursor.execute('''
                INSERT INTO GroupValutes (group_id, valute_id) VALUES (?, ?)
            ''', (group[0], valute[0]))
            conn.commit()
            print("Валюта добавлена в группу.")
        except:
            print("Эта валюта уже в группе.")
    else:
        print("Группа или валюта не найдены.")

def delete_valute_from_group(group_name, valute_char_code):
    cursor.execute('SELECT id FROM Groups WHERE name = ?', (group_name,))
    group = cursor.fetchone()
    cursor.execute('SELECT id FROM Valutes WHERE CharCode = ?', (valute_char_code,))
    valute = cursor.fetchone()
    if group and valute:
        cursor.execute('''
            DELETE FROM GroupValutes WHERE group_id = ? AND valute_id = ?
        ''', (group[0], valute[0]))
        conn.commit()
        print("Валюта удалена из группы.")
    else:
        print("Группа или валюта не найдены.")

def show_groups():
    groups = load_groups()
    if not groups:
        print("Нет созданных групп.")
        return
    print("\nСписок групп и валют в них:")
    for group_name, valutes in groups.items():
        print(f"'{group_name}': {', '.join(valutes) if valutes else 'пусто'}")

def main():
    print("Загружаю данные о курсах валют...")
    course = load_course()
    if not course:
        print("Не удалось загрузить курсы валют, попробуйте еще раз.")
        return
    while True:
        print("\n=== Главное меню ===")
        print("1. Просмотреть все валюты")
        print("2. Посмотреть курс валюты по коду")
        print("3. Создать группу валют")
        print("4. Добавить валюту в группу")
        print("5. Удалить валюту из группы")
        print("6. Посмотреть все группы")
        print("7. Выйти")
        choice = input("Выберите действие (1-7): ").strip()
        if choice == '1':
            show_all()
        elif choice == '2':
            code = input("Введите код валюты (например, USD): ").upper()
            val = get_by_code(code)
            if val:
                print(f"{val[1]} ({val[0]}): {val[2]:.2f} руб.")
            else:
                print("Валюта с таким кодом не найдена")
        elif choice == '3':
            name = input("Введите название группы: ").strip()
            create_group(name)
        elif choice == '4':
            group_name = input("Введите название группы: ").strip()
            code = input("Введите код валюты: ").upper()
            add_valute_to_group(group_name, code)
        elif choice == '5':
            group_name = input("Введите название группы: ").strip()
            code = input("Введите код валюты: ").upper()
            delete_valute_from_group(group_name, code)
        elif choice == '6':
            show_groups()
        elif choice == '7':
            print("До свидания!")
            break
        else:
            print("Неверный ввод")

if __name__ == "__main__":
    main()