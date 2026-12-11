import pg8000

from crack import PgA_host, PgA_user, PgA_password, PgA_database, PgA_port


# ПОДКЛЮЧЕНИЕ К БД

def bd_on():
    global conn
    conn = None
    try:
        conn = pg8000.connect(
            host=PgA_host,
            user=PgA_user,
            password=PgA_password,
            database=PgA_database,
            port=PgA_port
        )
        print(f'✅ Успешное подключение к БД')
    except pg8000.Error as e:
        conn = None
        print(f'❌ Неудалось подключиться к БД: {e}')


# СОЗДАНИЕ ТАБЛИЦЫ КЛИЕНТЫ
def clients():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        try:
            cur = conn.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS Clients(
                            client_id SERIAL PRIMARY KEY,
                            first_name VARCHAR (20) NOT NULL,
                            last_name VARCHAR (20) NOT NULL,
                            email VARCHAR (50) NOT NULL UNIQUE
                            )"""
                        )
            print(f'✅ Таблица "Клиенты" успешно создана')
            conn.commit()
            cur.close()
        except pg8000.Error as e:
            conn.rollback()
            print(f'❌ Ошибка при создании таблицы "Клиенты": {e}')


# СОЗДАНИЕ ТАБЛИЦЫ ТЕЛЕФОНЫ
def phone_number():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        try:
            cur = conn.cursor()
            cur.execute("""CREATE TABLE IF NOT EXISTS Phone_number(
                                phone_number_id SERIAL PRIMARY KEY,
                                phone VARCHAR NOT NULL UNIQUE,
                                client_id INT REFERENCES Clients (client_id)
                            )"""
                        )
            print(f'✅ Таблица "Телефонные номера" успешно создана')
            conn.commit()
            cur.close()
        except pg8000.Error as e:
            conn.rollback()
            print(f'❌ Ошибка при создании таблицы "Телефонные номера": {e}')


# ВНЕСЕНИЕ ДАННЫХ В ТАБЛИЦУ КЛИЕНТЫ
def add_clients():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        try:
            while True:
                user_input = input('Желаете просмотреть всю таблицу? (ДА/НЕТ): ').strip().upper()
                if user_input == 'ДА':
                    cur = conn.cursor()
                    cur.execute("""SELECT * FROM Clients""")
                    result = cur.fetchall()
                    if len(result) == 0:
                        print(f'❗ Список клиентов пуст')
                    else:
                        print(f'🌍 СПИСОК КЛИЕНТОВ:')
                        for i in result:
                            print(i)
                    cur.close()
                first_name = input('Введите имя клиента: ').strip()
                if not first_name:
                    print(f'❗ Поле не может быть пустым')
                    continue
                last_name = input('Введите фамилию клиента: ').strip()
                if not last_name:
                    print(f'❗ Поле не может быть пустым')
                    continue
                email = input('Введите E-mail клиента: ').strip()
                if not email:
                    print(f'❗ Поле не может быть пустым')
                    continue
                try:
                    cur = conn.cursor()
                    cur.execute("""INSERT INTO Clients (first_name, last_name, email)
                                    VALUES (%s, %s, %s)""",
                                (first_name, last_name, email)
                                )
                    print(f'✅ Данные успешно добавлены')
                    conn.commit()
                    cur.execute("""SELECT * FROM Clients""")
                    result = cur.fetchall()
                    for i in result:
                        print(i)
                    cur.close()
                except pg8000.IntegrityError as e:
                    conn.rollback()
                    print(f'❗ Такой E-mail уже существует в БД: {e}')
                except pg8000.Error as e:
                    conn.rollback()
                    print(f'❌ Ошибка при внесении данных: {e}')
                user_input = input('Добавить еще клиента? (ДА/НЕТ): ').strip().upper()
                if user_input != 'ДА':
                    break
        except pg8000.Error as e:
            conn.rollback()
            print(f'❌ Ошибка при добавлении данных в таблицу "Клиенты": {e}')


# ВНЕСЕНИЕ ДАННЫХ В ТАБЛИЦУ ТЕЛЕФОНЫ
def add_phone():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        try:
            while True:
                user_input = input('Желаете просмотреть всю таблицу? (ДА/НЕТ): ').strip().upper()
                if user_input == 'ДА':
                    cur = conn.cursor()
                    cur.execute("""SELECT * FROM Phone_number""")
                    result = cur.fetchall()
                    print(f'🌍 СПИСОК КЛИЕНТОВ:')
                    for i in result:
                        print(i)
                    cur.close()
                client_id_str = input('Введите ID клинета которому хотите добавить номер телефона: ').strip()
                if not client_id_str:
                    print('❗ Введён некорректный ID')
                    continue
                try:
                    client_id = int(client_id_str)
                except ValueError as e:
                    print(f'❗Поле должно быть числовым: {e}')
                    continue
                cur = conn.cursor()
                cur.execute("SELECT 1 FROM Clients WHERE client_id = %s", (client_id,))
                if cur.fetchone() is None:
                    print(f'🔍 Клиент {client_id} не найден')
                    cur.close()
                    continue
                else:
                    phone = input('Введите номер телефона клиента: ').strip()
                    if not phone:
                        print(f'❗ Поле не может быть пустым')
                        continue
                    try:
                        cur = conn.cursor()
                        cur.execute("""INSERT INTO Phone_number (phone, client_id) VALUES (%s, %s)""",
                                    (phone, client_id)
                                    )
                        print(f'✅ Данные успешно добавлены')
                        conn.commit()
                        cur.execute("""SELECT * FROM Phone_number""")
                        result = cur.fetchall()
                        for i in result:
                            print(i)
                        cur.close()
                    except pg8000.IntegrityError as e:
                        conn.rollback()
                        print(f'❗ Такой номер телефона уже существует в БД: {e}')
                    except pg8000.Error as e:
                        conn.rollback()
                        print(f'❌ Ошибка при внесении данных: {e}')
                    user_input = input('Добавить еще номер телефона? (ДА/НЕТ): ').strip().upper()
                    if user_input != 'ДА':
                        break
        except pg8000.Error as e:
            conn.rollback()
            print(f'❌ Ошибка при добавлении данных в таблицу "Телефоны": {e}')


# ИЗМЕНЕНИЕ ИНФОРМАЦИИ О КЛИЕНТЕ
def client_change():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        try:
            while True:
                user_input = input('Вывести всю информацию о клиентах? (ДА/НЕТ): ').strip().upper()
                if user_input == 'ДА':
                    cur = conn.cursor()
                    cur.execute(
                        """SELECT * FROM Clients JOIN Phone_number ON Clients.client_id=Phone_number.client_id""")
                    result = cur.fetchall()
                    if len(result) == 0:
                        print(f'❗ Список клиентов пуст')
                    else:
                        print(f'🌍 СПИСОК КЛИЕНТОВ:')
                        for i in result:
                            print(i)
                    cur.close()
                user_input2_str = input('Введите ID клиента,которого хотите изменить: ').strip()
                if not user_input2_str:
                    print('❗ Введён некорректный ID')
                    continue
                try:
                    user_input2 = int(user_input2_str)
                except ValueError as e:
                    print(f'❗ Поле должно быть числовым: {e}')
                    continue
                user_input3_str = input(f'Выберите,что именно хотите изменить?\n'
                                        f'👉 1. Имя\n'
                                        f'👉 2. Фамилие\n'
                                        f'👉 3. E-mail\n'
                                        f'👉 4.Телефон\n'
                                        f'ВАШ ВЫБОР: ')
                if not user_input3_str:
                    print(f'❗ Поле не может быть пустым')
                    continue
                try:
                    user_input3 = int(user_input3_str)
                except ValueError as e:
                    print(f'❗ Поле должно быть числовым: {e}')
                    continue
                if user_input3 == 1:
                    while True:
                        new_first_name = input('Введите новое имя клиента: ').strip()
                        if not new_first_name:
                            print(f'❗ Поле не может быть пустым')
                            continue
                        cur = conn.cursor()
                        cur.execute("""UPDATE Clients SET first_name=%s WHERE client_id=%s""",
                                    (new_first_name, user_input2))
                        print(f'✅ Имя успешно обновлено на {new_first_name}')
                        conn.commit()
                        cur.execute("""SELECT client_id, first_name FROM Clients WHERE first_name=%s""",
                                    (new_first_name,))
                        result = cur.fetchall()
                        for i in result:
                            print(i)
                        cur.close()
                        break
                elif user_input3 == 2:
                    while True:
                        new_last_name = input('Введите новую фамилию клиента: ').strip()
                        if not new_last_name:
                            print(f'❗ Поле не может быть пустым')
                            continue
                        cur = conn.cursor()
                        cur.execute("""UPDATE Clients SET last_name=%s WHERE client_id=%s""",
                                    (new_last_name, user_input2))
                        print(f'✅ Фамилия успешно обновлена на {new_last_name}')
                        conn.commit()
                        cur.execute("""SELECT client_id, last_name FROM Clients WHERE last_name=%s""",
                                    (new_last_name,))
                        result = cur.fetchall()
                        for i in result:
                            print(i)
                        cur.close()
                        break
                elif user_input3 == 3:
                    while True:
                        new_email = input('Введите новый E-mail клиента: ').strip()
                        if not new_email:
                            print(f'❗ Поле не может быть пустым')
                            continue
                        cur = conn.cursor()
                        cur.execute("""UPDATE Clients SET email=%s WHERE client_id=%s""",
                                    (new_email, user_input2))
                        print(f'✅ E-mail успешно обновлен на {new_email}')
                        conn.commit()
                        cur.execute("""SELECT client_id, email FROM Clients WHERE email=%s""",
                                    (new_email,))
                        result = cur.fetchall()
                        for i in result:
                            print(i)
                        cur.close()
                        break
                elif user_input3 == 4:
                    while True:
                        new_phone = input('Введите новый номер телефона клиента: ').strip()
                        if not new_phone:
                            print(f'❗ Поле не может быть пустым')
                            continue
                        cur = conn.cursor()
                        cur.execute("""UPDATE Phone_number SET phone=%s WHERE client_id=%s""",
                                    (new_phone, user_input2))
                        print(f'✅ Номер телефона успешно обновлен на {new_phone}')
                        conn.commit()
                        cur.execute("""SELECT client_id, phone FROM Phone_number WHERE phone=%s""",
                                    (new_phone,))
                        result = cur.fetchall()
                        for i in result:
                            print(i)
                        cur.close()
                        break
                else:
                    print(f'❌ Неверный выбор')
                    continue
                rename = input('Изменить следующего клиента? (ДА/НЕТ): ').strip().upper()
                if rename != 'ДА':
                    break
        except pg8000.Error as e:
            conn.rollback()
            print(f'❌ Ошибка при изменении данных: {e}')


# УДАЛИТЬ ТЕЛЕФОН
def remove_phone():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        while True:
            user_input = input('Вывести телефонные номера клиентов? (ДА/НЕТ): ').strip().upper()
            if user_input == 'ДА':
                cur = conn.cursor()
                cur.execute("""SELECT Clients.client_id,Clients.first_name,Clients.last_name,Phone_number.phone
                                FROM Clients
                                INNER JOIN Phone_number ON Clients.client_id=Phone_number.client_id"""
                            )
                result = cur.fetchall()
                for i in result:
                    print(f'{i[0]} | {i[1]} {i[2]} | {i[3]}')
                cur.close()
            user_phone = input('Введите номер телефона, который хотите удалить: ').strip()
            if not user_phone:
                print(f'❗ Поле не может быть пустым')
                continue
            try:
                cur = conn.cursor()
                cur.execute("""DELETE FROM Phone_number WHERE phone=%s""",
                            (user_phone,))
                result = cur.rowcount
                if result == 0:
                    print(f'🔍 Телефон {user_phone} не найден')
                else:
                    print(f'❌ Телефон {user_phone} удален')
                    conn.commit()
                cur.close()
            except pg8000.Error as e:
                conn.rollback()
                print(f'❗ Ошибка при удалении телефона: {e}')
            user_input = input('Выбрать следующий номер телефона для удаления? (ДА/НЕТ): ').strip().upper()
            if user_input != 'ДА':
                break


# УДАЛИТЬ КЛИЕНТА
def remove_client():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        while True:
            user_input = input('Вывести всех клиентов? (ДА/НЕТ): ').strip().upper()
            if user_input == 'ДА':
                cur = conn.cursor()
                cur.execute("""SELECT Clients.client_id,Clients.first_name,Clients.last_name,Clients.email,Phone_number.phone
                                FROM Clients
                                LEFT JOIN Phone_number ON Clients.client_id=Phone_number.client_id"""
                            )
                result = cur.fetchall()
                for i in result:
                    print(i)
                cur.close()
            user_id_str = input('Введите ID клиента, которого хотите удалить: ').strip()
            if not user_id_str:
                print(f'❗ Поле не может быть пустым')
                continue
            try:
                user_id = int(user_id_str)
            except ValueError as r:
                print(f'❗ Поле должно быть числовым: {r}')
                continue
            try:
                cur = conn.cursor()
                cur.execute("""DELETE FROM Phone_number WHERE client_id=%s""", (user_id,))
                result1 = cur.rowcount
                cur.execute("""DELETE FROM Clients WHERE client_id=%s""", (user_id,))
                result2 = cur.rowcount
                oll_result = result1 + result2
                if oll_result == 0:
                    print(f'🔍 Клиент с ID {user_id} не найден')
                else:
                    print(f'❌ Клиент с ID {user_id} удален')
                    conn.commit()
                cur.close()
            except pg8000.Error as e:
                conn.rollback()
                print(f'❗ Ошибка при удалении клиента: {e}')
            user_input = input('Выбрать следующий клиента для удаления? (ДА/НЕТ): ').strip().upper()
            if user_input != 'ДА':
                break


# НАЙТИ КЛИЕНТА ПО ИМЕНИ ИЛИ ФАМИЛИИ, E-mail, ТЕЛЕФОНУ
def find_client():
    if not conn:
        print(f'❌ Неудалось подключиться к БД')
    else:
        print(f'🔍 ПОИСК КЛИЕНТА')
        while True:
            user_input_str = input(f'Как хотите найти клиента:\n'
                                   f'👉 1. По имени или фамилии\n'
                                   f'👉 2. По E-mail\n'
                                   f'👉 3. По номеру телефона\n'
                                   f' ВАШ ВЫБОР: ').strip()
            if not user_input_str:
                print(f'❗ Поле не может быть пустым')
                continue
            try:
                user_input = int(user_input_str)
            except ValueError as r:
                print(f'❗ Поле должно быть числовым: {r}')
                continue

            if user_input == 1:
                search_value = input('Введите имя или фамилию клиента: ').strip()
                try:
                    cur = conn.cursor()
                    cur.execute("""SELECT Clients.client_id, Clients.first_name, Clients.last_name, Clients.email, Phone_number.phone
                                    FROM Clients
                                    LEFT JOIN Phone_number ON Clients.client_id = Phone_number.client_id
                                    WHERE first_name ILIKE %s OR last_name ILIKE %s""",
                                ('%' + search_value + '%', '%' + search_value + '%'))
                    result = cur.fetchall()
                    if len(result) == 0:
                        print(f'🔍 Поиск не дал результатов')
                    else:
                        print(f'🌍 Результаты поиска:')
                        for i in result:
                            print(i)
                    cur.close()
                except pg8000.Error as e:
                    conn.rollback()
                    print(f'❌ Ошибка при поиске клиента: {e}')
            elif user_input == 2:
                user_email = input('Введите E-mail клиента: ').strip()
                try:
                    cur = conn.cursor()
                    cur.execute("""SELECT Clients.client_id, Clients.first_name, Clients.last_name, Clients.email, Phone_number.phone
                                    FROM Clients
                                    LEFT JOIN Phone_number ON Clients.client_id = Phone_number.client_id
                                    WHERE email ILIKE %s""",
                                ('%' + user_email + '%',))
                    result = cur.fetchall()
                    if len(result) == 0:
                        print(f'🔍 Поиск не дал результатов по E-mail')
                    else:
                        print(f'🌍 Клиент по E-mail {user_email} найден')
                        for i in result:
                            print(i)
                    cur.close()
                except pg8000.Error as e:
                    conn.rollback()
                    print(f'❌ Ошибка при поиске клиента по E-mail: {e}')
            elif user_input == 3:
                user_phone = input('Введите телефон клиента: ').strip()
                try:
                    cur = conn.cursor()
                    cur.execute("""SELECT Clients.client_id, Clients.first_name, Clients.last_name, Clients.email, Phone_number.phone
                                    FROM Clients
                                    LEFT JOIN Phone_number ON Clients.client_id = Phone_number.client_id
                                    WHERE phone ILIKE %s""",
                                ('%' + user_phone + '%',))
                    result = cur.fetchall()
                    if len(result) == 0:
                        print(f'🔍 Поиск не дал результатов по телефону')
                    else:
                        print(f'🌍 Клиент по телефону {user_phone} найден')
                        for i in result:
                            print(i)
                    cur.close()
                except pg8000.Error as e:
                    conn.rollback()
                    print(f'❌ Ошибка при поиске клиента по телефону: {e}')
            else:
                print(f'❌ Неверный выбор')
                continue
            user_input = input('Выбрать следующий клиента для поиска? (ДА/НЕТ): ').strip().upper()
            if user_input != 'ДА':
                break


print('ДОБРО ПОЖАЛОВАТЬ')
while True:
    user_input_str = input(f'➡️ 1. Подключиться к БД\n'
                           f'➡️ 2. Создать таблицу "Клиенты"\n'
                           f'➡️ 3. Создать таблицу "Телефоны"\n'
                           f'➡️ 4. Внесение данных в таблицу "Клиенты"\n'
                           f'➡️ 5. Внесение данных в таблицу "Телефоны"\n'
                           f'➡️ 6. Изменить информацию о клиенте\n'
                           f'➡️ 7. Удалить телефон\n'
                           f'➡️ 8. Удалить клиента\n'
                           f'➡️ 9. Найти клиента\n'
                           f'➡️ 10. Выход\n'
                           f'ВЫБЕРИТЕ ОПЕРАЦИЮ: ').strip()
    if not user_input_str:
        print(f'❗  Поле не может быть пустым')
        continue
    else:
        try:
            user_input = int(user_input_str)
        except ValueError as r:
            print(f'❗ Поле должно быть числовым: {r}')
            continue
    if user_input == 1:
        bd_on()
    elif user_input == 2:
        clients()
    elif user_input == 3:
        phone_number()
    elif user_input == 4:
        add_clients()
    elif user_input == 5:
        add_phone()
    elif user_input == 6:
        client_change()
    elif user_input == 7:
        remove_phone()
    elif user_input == 8:
        remove_client()
    elif user_input == 9:
        find_client()
    elif user_input == 10:
        if conn:
            conn.close()
        print('ВЫХОД ИЗ ПРОГРАММЫ')
        break
    else:
        print(f'❗ Неверная операция')
        continue
