BEGIN;
CREATE TABLE roles (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE districts (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE work_types (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE departments (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL,
    work_id INTEGER UNIQUE NOT NULL REFERENCES work_types
);
CREATE TABLE employees (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL,
    role_id INTEGER NOT NULL REFERENCES roles,
    department_id INTEGER REFERENCES departments,
    district_id INTEGER REFERENCES districts
);
CREATE TABLE statuses (name TEXT PRIMARY KEY NOT NULL);
CREATE TABLE requests (
    id INTEGER PRIMARY KEY, address TEXT NOT NULL, description TEXT NOT NULL,
    work_id INTEGER NOT NULL REFERENCES work_types,
    district_id INTEGER NOT NULL REFERENCES districts,
    status TEXT NOT NULL REFERENCES statuses
);
CREATE TABLE actions (
    id INTEGER PRIMARY KEY, label TEXT UNIQUE NOT NULL,
    operation TEXT NOT NULL CHECK (operation IN ('read','update')),
    target TEXT REFERENCES statuses,
    CHECK ((operation = 'read') = (target IS NULL))
);
CREATE TABLE policies (
    id INTEGER PRIMARY KEY,
    role_id INTEGER NOT NULL REFERENCES roles,
    action_id INTEGER NOT NULL REFERENCES actions,
    criteria TEXT NOT NULL CHECK (json_valid(criteria) AND json_type(criteria) = 'object'),
    enabled INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0,1))
);

INSERT INTO roles VALUES (1,'Руководитель'),(2,'Исполнитель'),(3,'Проверяющий');
INSERT INTO districts VALUES (1,'Северный'),(2,'Южный');
INSERT INTO work_types VALUES (1,'Освещение'),(2,'Озеленение');
INSERT INTO departments VALUES (1,'Служба освещения',1),(2,'Служба озеленения',2);
INSERT INTO employees VALUES
    (1,'Ольга Морозова',1,1,NULL),
    (2,'Иван Петров',2,1,1),
    (3,'Вера Соколова',3,NULL,1),
    (4,'Денис Волков',2,2,2);
INSERT INTO statuses VALUES ('Создана'),('В работе'),('Выполнена'),('Подтверждена');
INSERT INTO requests VALUES
    (101,'ул. Мира, 12','Заменить лампу у подъезда',1,1,'Создана'),
    (102,'ул. Лесная, 3','Восстановить освещение аллеи',1,1,'В работе'),
    (103,'ул. Садовая, 7','Починить фонарь во дворе',1,1,'Выполнена'),
    (104,'пр. Победы, 15','Установить светильник',1,2,'Выполнена'),
    (105,'ул. Полевая, 2','Заменить уличный фонарь',1,2,'Подтверждена'),
    (106,'сквер Маяк','Подрезать ветви у дорожки',2,1,'Создана'),
    (107,'ул. Лесная, 9','Восстановить газон',2,1,'Выполнена'),
    (108,'ул. Мира, 8','Высадить липы вдоль дома',2,1,'В работе'),
    (109,'парк Южный','Разбить клумбу',2,2,'Создана'),
    (110,'ул. Парковая, 6','Убрать сухие ветви',2,2,'Выполнена');
INSERT INTO actions VALUES
    (1,'Просмотр','read',NULL),
    (2,'Взять в работу','update','В работе'),
    (3,'Завершить работу','update','Выполнена'),
    (4,'Подтвердить','update','Подтверждена');

-- Ключ — атрибут заявки. Значение с $ ссылается на атрибут сотрудника.
INSERT INTO policies (role_id,action_id,criteria) VALUES
    (1,1,'{"work_id":"$work_id"}'),
    (2,1,'{"work_id":"$work_id","district_id":"$district_id"}'),
    (2,2,'{"work_id":"$work_id","district_id":"$district_id","status":"Создана"}'),
    (2,3,'{"work_id":"$work_id","district_id":"$district_id","status":"В работе"}'),
    (3,1,'{"district_id":"$district_id","status":"Выполнена"}'),
    (3,4,'{"district_id":"$district_id","status":"Выполнена"}');
COMMIT;
