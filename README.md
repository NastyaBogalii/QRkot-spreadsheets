# QRKot

[![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/sqlite-%2307405e.svg?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/index.html)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ffffff?style=for-the-badge&logo=sqlalchemy&logoColor=000000)](https://www.sqlalchemy.org/)
[![Alembic](https://img.shields.io/badge/Alembic-000000?style=for-the-badge&logo=alembic&logoColor=888888)](https://alembic.sqlalchemy.org/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-ffffff?style=for-the-badge&logo=uvicorn&logoColor=000000)](https://www.uvicorn.org/)
[![FastAPI Users](https://img.shields.io/badge/FastAPI%20Users-005571?style=for-the-badge&logo=fastapi&logoColor=white)](https://github.com/frankie567/fastapi-users)
[![Pydantic](https://img.shields.io/badge/Pydantic-0079D3?style=for-the-badge&logo=pydantic&logoColor=ffffff)](https://docs.pydantic.dev/)
[![pytest](https://img.shields.io/badge/pytest-862776?style=for-the-badge&logo=pytest&logoColor=ffffff)](https://docs.pytest.org/)



## Описание проекта

**QRKot** — это благотворительный фонд, разработанный на основе FastAPI 
и SQLAlchemy, позволяющий пользователям: 
- создавать пожертвования (donations)
- участвовать в финансировании благотворительных проектов (charity projects)

## Описание приложения

Благотворительный фонд собирает пожертвования на различные целевые проекты.
У каждого проекта есть название, описание и сумма, которую планируется собрать. 
Каждый пользователь может сделать пожертвование и сопроводить его комментарием.
Каждое полученное пожертвование автоматически добавляется в первый открытый проект, который ещё не набрал нужную сумму.
Когда проект набирает необходимую сумму, он закрывается.


### Возможности приложения:
- создание благотворительных проектов.
- создание и автоматическое распределение между проектами пожертвований пользователей.

### Спецификация приложения
- [Документация Swagger UI](http://127.0.0.1:8000/docs)
- [Документация ReDoc](http://127.0.0.1:8000/redoc)


### База данных
В проекте настроено асинхронное подключение к базе данных через SQLAlchemy ORM.<br>
Миграции базы данных настроены через библиотеку Alembic.

## Инструкция по развёртыванию:
1. Загрузите проект и перейдите в его директорию:
```
git clone git@github.com:NastyaBogalii/cat-charity-2.git
cd cat-charity-2
```
- В дальнейшем вариации Python:
   ```python
   python (Windows)
   python3 (linux, macOS)
   ```

2. Создайте и активируйте виртуальное окружение
```
python -m venv venv
source venv/bin/activate          # Linux / macOS
venv\Scripts\activate             # Windows
```

3. Установите зависимости
```
python -m pip install --upgrade pip
pip install -r requirements.txt
```

4. Создать файл .env с переменными окружения. Пример наполнения:
```
DATABASE_URL=sqlite+aiosqlite:///./db.sqlite
SECRET=secret
```
5. Создать базу данных
```
$ alembic upgrade head
```
6. Запустить приложение
```
$ uvicorn app.main:app
```

## Автор

* **ФИО:** Богалий Анастасия Валентиновна
* **Email:** [djessika1213@gmail.com](mailto:djessika1213@gmail.com)
* **GitHub:** [Анастасия Богалий](https://github.com/NastyaBogalii)
