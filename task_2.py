import sqlite3

class ILoveDrinkDB:
    def __init__(self, db_name="ilove_drink.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS drinks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                alcohol_content REAL NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stock (
                id INTEGER PRIMARY KEY,
                name TEXT,
                quantity INTEGER,
                FOREIGN KEY(id) REFERENCES drinks(id)
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cocktails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cocktail_compositions (
                cocktail_id INTEGER,
                drink_id INTEGER,
                amount INTEGER,
                FOREIGN KEY(cocktail_id) REFERENCES cocktails(id),
                FOREIGN KEY(drink_id) REFERENCES drinks(id)
            )
        ''')
        self.conn.commit()

    def add_drink(self, name, type, alcohol_content):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO drinks (name, type, alcohol_content) VALUES (?, ?, ?)",
                       (name, type, alcohol_content))
        self.conn.commit()

    def replenish_stock(self, drink_id, quantity):
        cursor = self.conn.cursor()
        cursor.execute("SELECT quantity FROM stock WHERE id=?", (drink_id,))
        result = cursor.fetchone()
        if result:
            new_quantity = result[0] + quantity
            cursor.execute("UPDATE stock SET quantity=? WHERE id=?", (new_quantity, drink_id))
        else:
            cursor.execute("INSERT INTO stock (id, name, quantity) VALUES (?, ?, ?)",
                           (drink_id, '', quantity))
        self.conn.commit()

    def create_cocktail(self, name, composition):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO cocktails (name) VALUES (?)", (name,))
        cocktail_id = cursor.lastrowid
        for drink_id, amount in composition.items():
            cursor.execute("INSERT INTO cocktail_compositions (cocktail_id, drink_id, amount) VALUES (?, ?, ?)",
                           (cocktail_id, drink_id, amount))
        self.conn.commit()

    def sell_cocktail(self, cocktail_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM cocktail_compositions WHERE cocktail_id=?", (cocktail_id,))
        composition = cursor.fetchall()
        for _, drink_id, amount in composition:
            cursor.execute("SELECT quantity FROM stock WHERE id=?", (drink_id,))
            result = cursor.fetchone()
            if result and result[0] >= amount:
                cursor.execute("UPDATE stock SET quantity=quantity-? WHERE id=?", (amount, drink_id))
            else:
                print(f"Недостаточно запаса для напитка с id {drink_id}")
        self.conn.commit()

    def sell_drink(self, drink_id, quantity):
        cursor = self.conn.cursor()
        cursor.execute("SELECT quantity FROM stock WHERE id=?", (drink_id,))
        result = cursor.fetchone()
        if result and result[0] >= quantity:
            cursor.execute("UPDATE stock SET quantity=quantity-? WHERE id=?", (quantity, drink_id))
            self.conn.commit()
        else:
            print("Недостаточно запаса или напиток не найден.")

    def list_drinks(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM drinks")
        return cursor.fetchall()

    def list_stock(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM stock")
        return cursor.fetchall()

    def list_cocktails(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM cocktails")
        return cursor.fetchall()

    def close(self):
        self.conn.close()

def main():
    db = ILoveDrinkDB()

    while True:
        print("\nМеню:")
        print("1. Добавить напиток")
        print("2. Пополнить запасы напитка")
        print("3. Создать коктейль")
        print("4. Продать коктейль")
        print("5. Продать напиток")
        print("6. Показать все напитки")
        print("7. Показать запасы")
        print("8. Показать коктейли")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == '1':
            name = input("Название напитка: ")
            type = input("Тип напитка: ")
            alcohol_content = float(input("Крепость: "))
            db.add_drink(name, type, alcohol_content)
        elif choice == '2':
            drink_id = int(input("ID напитка: "))
            quantity = int(input("Количество: "))
            db.replenish_stock(drink_id, quantity)
        elif choice == '3':
            name = input("Имя коктейля: ")
            composition = {}
            while True:
                drink_id = int(input("ID напитка для коктейля (0 для завершения): "))
                if drink_id == 0:
                    break
                amount = int(input("Количество: "))
                composition[drink_id] = amount
            db.create_cocktail(name, composition)
        elif choice == '4':
            cocktail_id = int(input("ID коктейля: "))
            db.sell_cocktail(cocktail_id)
        elif choice == '5':
            drink_id = int(input("ID напитка: "))
            quantity = int(input("Количество: "))
            db.sell_drink(drink_id, quantity)
        elif choice == '6':
            drinks = db.list_drinks()
            print("Все напитки:")
            for d in drinks:
                print(d)
        elif choice == '7':
            stock = db.list_stock()
            print("Запасы:")
            for s in stock:
                print(s)
        elif choice == '8':
            cocktails = db.list_cocktails()
            print("Коктейли:")
            for c in cocktails:
                print(c)
        elif choice == '0':
            break
        else:
            print("Некорректный выбор, попробуйте снова.")

    db.close()

if __name__ == "__main__":
    main()