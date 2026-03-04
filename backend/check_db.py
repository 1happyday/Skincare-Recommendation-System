from app import engine, Base, Comment

# 检查数据库表结构
print("Checking database tables...")

# 打印所有表名
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f"Existing tables: {tables}")

# 检查Comment表结构
if 'comment' in tables:
    print("\nComment table exists. Checking columns...")
    columns = inspector.get_columns('comment')
    for column in columns:
        print(f"  {column['name']}: {column['type']}")
else:
    print("\nComment table does not exist!")
    # 尝试创建所有表
    print("Creating all tables...")
    Base.metadata.create_all(engine)
    print("Tables created. Checking again...")
    tables = inspector.get_table_names()
    print(f"Existing tables: {tables}")
    if 'comment' in tables:
        print("Comment table created successfully!")
    else:
        print("Failed to create comment table!")
