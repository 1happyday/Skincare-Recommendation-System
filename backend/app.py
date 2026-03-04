from flask import Flask, jsonify, request
from flask_cors import CORS
from sqlalchemy import create_engine, Column, Integer, String, DECIMAL, Text, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy.orm import relationship
import hashlib
import os
import json
from datetime import datetime

app = Flask(__name__)
CORS(app, origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173", "http://127.0.0.1:5174"], supports_credentials=True)


# --- Database setup (SQLite for local dev; can switch to MySQL later) ---
DB_URL = os.environ.get("DB_URL", f"sqlite:///{os.path.join(os.path.dirname(__file__), 'app.db')}")
engine = create_engine(DB_URL, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = 'user'
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(256), nullable=False)
    email = Column(String(100), unique=True)
    skin_type = Column(String(20))
    skin_sensitive = Column(String(10))
    skin_problem = Column(String(255))  # stored as JSON string
    care_style = Column(String(20))
    price_level = Column(String(20))
    brand_preference = Column(String(255))  # stored as JSON string
    is_admin = Column(Integer, default=0)


class Product(Base):
    __tablename__ = 'product'
    product_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    brand = Column(String(50))
    category = Column(String(50))
    price = Column(DECIMAL(10, 2))
    ingredients = Column(Text)
    function = Column(String(100))
    skin_match = Column(String(50))
    image = Column(String(255))

class CartItem(Base):
    __tablename__ = 'cart_item'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    product_id = Column(Integer, ForeignKey('product.product_id'), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)

    product = relationship('Product')


class Address(Base):
    __tablename__ = 'address'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    receiver = Column(String(50), nullable=False)
    phone = Column(String(20), nullable=False)
    detail = Column(Text, nullable=False)


class Order(Base):
    __tablename__ = 'order'
    order_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    total_price = Column(DECIMAL(10, 2), nullable=False)
    status = Column(String(20), nullable=False, default='pending')  # pending, paid, shipped, done, cancel
    address_id = Column(Integer, ForeignKey('address.id'))
    payment_method = Column(String(20))  # wechat, alipay, card


class OrderItem(Base):
    __tablename__ = 'order_item'
    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey('order.order_id'), nullable=False)
    product_id = Column(Integer, ForeignKey('product.product_id'), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    price = Column(DECIMAL(10, 2), nullable=False)
    product = relationship('Product')

class UserAction(Base):
    __tablename__ = 'user_action'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    product_id = Column(Integer, ForeignKey('product.product_id'), nullable=False)
    action_type = Column(String(20), nullable=False)
    timestamp = Column(String(30), nullable=False)


class Comment(Base):
    __tablename__ = 'comment'
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('user.user_id'), nullable=False)
    product_id = Column(Integer, ForeignKey('product.product_id'), nullable=False)
    order_id = Column(Integer, ForeignKey('order.order_id'), nullable=False)
    content = Column(Text, nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5 stars
    timestamp = Column(String(30), nullable=False)
    
    user = relationship('User')
    product = relationship('Product')
    order = relationship('Order')

def init_db():
    Base.metadata.create_all(engine)
    
    # Simple migration for new columns if they don't exist
    with engine.connect() as conn:
        from sqlalchemy import text
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN skin_sensitive VARCHAR(10)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN skin_problem VARCHAR(255)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN care_style VARCHAR(20)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN price_level VARCHAR(20)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN brand_preference VARCHAR(255)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE product ADD COLUMN category VARCHAR(50)"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE user ADD COLUMN is_admin INTEGER DEFAULT 0"))
        except:
            pass
        try:
            conn.execute(text("ALTER TABLE product ADD COLUMN image VARCHAR(255)"))
        except:
            pass
        conn.commit()

    # Seed basic products if empty
    with SessionLocal() as s:
        count = s.query(Product).count()
        if count == 0:
            demo = [
                Product(name='氨基酸洁面', brand='清源', price=59.9, ingredients='氨基酸', function='清洁', skin_match='中性/油皮', image='/images/氨基酸洁面.png'),
                Product(name='玻尿酸精华', brand='润肌', price=129.0, ingredients='玻尿酸', function='补水', skin_match='干皮/混干', image='/images/玻尿酸精华.png'),
                Product(name='烟酰胺面霜', brand='亮研', price=199.0, ingredients='烟酰胺', function='提亮', skin_match='所有肤质', image='/images/烟酰胺面霜.jpg'),
            ]
            s.add_all(demo)
            s.commit()
        
        # Ensure demo products have images (for existing databases)
        demo_updates = [
            ("氨基酸洁面", "/images/氨基酸洁面.png"),
            ("玻尿酸精华", "/images/玻尿酸精华.png"),
            ("烟酰胺面霜", "/images/烟酰胺面霜.jpg")
        ]
        for name, img in demo_updates:
            p = s.query(Product).filter(Product.name == name).first()
            if p and not p.image:
                p.image = img
        s.commit()
    
    seed_products_dataset()
    seed_demo_users_and_actions()


def seed_products_dataset():
    items = [
        {"name": "氨基酸温和洁面乳", "brand": "芙丽芳丝", "category": "洁面", "price": 120, "skin_match": "干性/中性/敏感肌", "tags": "温和清洁/保湿", "sensitive": "是", "price_level": "中价", "image": "/images/氨基酸温和洁面乳.jpg"},
        {"name": "控油净透洁面泡沫", "brand": "理肤泉", "category": "洁面", "price": 150, "skin_match": "油性/混合性", "tags": "控油/清洁毛孔", "sensitive": "否", "price_level": "中价", "image": "/images/控油净透洁面泡沫.jpg"},
        {"name": "玻尿酸补水爽肤水", "brand": "颐莲", "category": "爽肤水", "price": 89, "skin_match": "干性/中性", "tags": "补水/保湿", "sensitive": "是", "price_level": "低价", "image": "/images/玻尿酸补水爽肤水.jpg"},
        {"name": "积雪草舒缓修护水", "brand": "珂润", "category": "爽肤水", "price": 160, "skin_match": "敏感肌/干性", "tags": "舒缓/修护", "sensitive": "是", "price_level": "中价", "image": "/images/积雪草舒缓修护水.jpg"},
        {"name": "烟酰胺美白精华", "brand": "Olay", "category": "精华", "price": 229, "skin_match": "中性/油性", "tags": "美白/提亮肤色", "sensitive": "否", "price_level": "中价", "image": "/images/烟酰胺美白精华.jpg"},
        {"name": "维C亮肤精华液", "brand": "修丽可", "category": "精华", "price": 680, "skin_match": "中性/混合性", "tags": "抗氧化/提亮", "sensitive": "否", "price_level": "高价", "image": "/images/维C亮肤精华液.jpg"},
        {"name": "祛痘控油精华", "brand": "理肤泉", "category": "精华", "price": 260, "skin_match": "油性/痘痘肌", "tags": "祛痘/控油", "sensitive": "否", "price_level": "中价", "image": "/images/祛痘控油精华.jpg"},
        {"name": "神经酰胺保湿面霜", "brand": "珂润", "category": "面霜", "price": 180, "skin_match": "干性/敏感肌", "tags": "修护屏障/保湿", "sensitive": "是", "price_level": "中价", "image": "/images/神经酰胺保湿面霜.jpg"},
        {"name": "清爽控油面霜", "brand": "科颜氏", "category": "面霜", "price": 315, "skin_match": "油性/混合性", "tags": "控油/保湿", "sensitive": "否", "price_level": "中高价", "image": "/images/清爽控油面霜.jpg"},
        {"name": "高倍清爽防晒霜", "brand": "安热沙", "category": "防晒", "price": 210, "skin_match": "油性/混合性", "tags": "防晒/防水", "sensitive": "否", "price_level": "中价", "image": "/images/高倍清爽防晒霜.jpg"},
        {"name": "物理防晒敏感肌款", "brand": "EltaMD", "category": "防晒", "price": 280, "skin_match": "敏感肌/干性", "tags": "防晒/温和", "sensitive": "是", "price_level": "中高价", "image": "/images/物理防晒敏感肌款.jpg"},
        {"name": "基础补水乳液", "brand": "HFP", "category": "乳液", "price": 99, "skin_match": "中性/干性", "tags": "补水/锁水", "sensitive": "是", "price_level": "低价", "image": "/images/基础补水乳液.jpg"},
        {"name": "抗初老修护精华", "brand": "兰蔻", "category": "精华", "price": 820, "skin_match": "中性/干性", "tags": "抗老/修护", "sensitive": "否", "price_level": "高价", "image": "/images/抗初老修护精华.jpg"},
    ]
    with SessionLocal() as s:
        for it in items:
            exists = s.query(Product).filter(Product.name == it["name"], Product.brand == it["brand"]).first()
            ingredients_text = f"品类:{it['category']}; 敏感肌可用:{it['sensitive']}; 价格层级:{it['price_level']}"
            if exists:
                # update missing fields if previously inserted
                if not getattr(exists, 'category', None):
                    exists.category = it["category"]
                if not getattr(exists, 'function', None):
                    exists.function = it["tags"]
                if not getattr(exists, 'ingredients', None):
                    exists.ingredients = ingredients_text
                if not getattr(exists, 'skin_match', None):
                    exists.skin_match = it["skin_match"]
                if not getattr(exists, 'price', None):
                    exists.price = it["price"]
                # Always update image to ensure we replace placeholders with real local images
                exists.image = it["image"]
            else:
                s.add(Product(
                    name=it["name"],
                    brand=it["brand"],
                    category=it["category"],
                    price=it["price"],
                    ingredients=ingredients_text,
                    function=it["tags"],
                    skin_match=it["skin_match"],
                    image=it["image"]
                ))
        s.commit()

def seed_demo_users_and_actions():
    with SessionLocal() as s:
        has = s.query(UserAction).count()
        if has > 0:
            return
        u1 = s.query(User).filter(User.username == 'user1').first()
        if not u1:
            u1 = User(username='user1', password=sha256('pass1'))
            s.add(u1)
            s.flush()
        u2 = s.query(User).filter(User.username == 'user2').first()
        if not u2:
            u2 = User(username='user2', password=sha256('pass2'))
            s.add(u2)
            s.flush()
        u3 = s.query(User).filter(User.username == 'user3').first()
        if not u3:
            u3 = User(username='user3', password=sha256('pass3'))
            s.add(u3)
            s.flush()
        ps = s.query(Product).all()
        ids = [p.product_id for p in ps]
        now = datetime.utcnow().isoformat()
        def add(u, pid, t):
            s.add(UserAction(user_id=u.user_id, product_id=pid, action_type=t, timestamp=now))
        if ids:
            for pid in ids[:5]:
                add(u1, pid, 'view')
            for pid in ids[1:4]:
                add(u1, pid, 'collect')
            if len(ids) > 2:
                add(u1, ids[2], 'buy')
            for pid in ids[2:7]:
                add(u2, pid, 'view')
            for pid in ids[3:6]:
                add(u2, pid, 'collect')
            if len(ids) > 4:
                add(u2, ids[4], 'buy')
            for pid in ids[:3]:
                add(u3, pid, 'view')
            if ids:
                add(u3, ids[0], 'collect')
        s.commit()

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


@app.post('/api/survey')
def submit_survey():
    data = request.json
    user_id = data.get('user_id')
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
    
    with SessionLocal() as s:
        user = s.query(User).filter(User.user_id == user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        user.skin_type = data.get('skin_type')
        user.skin_sensitive = data.get('skin_sensitive')
        user.skin_problem = json.dumps(data.get('skin_problem', []))
        user.care_style = data.get('care_style')
        user.price_level = data.get('price_level')
        user.brand_preference = json.dumps(data.get('brand_preference', []))
        
        s.commit()
        return jsonify({'message': 'Survey saved successfully'})

@app.get('/api/recommend')
def recommend():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'error': 'User ID required'}), 400
        
    with SessionLocal() as s:
        user = s.query(User).filter(User.user_id == user_id).first()
        if not user:
            return jsonify({'error': 'User not found'}), 404
            
        products = s.query(Product).all()
        actions = s.query(UserAction).all()
        w_map = {'view': 1.0, 'collect': 3.0, 'buy': 5.0}
        user_actions = {}
        for a in actions:
            u = int(a.user_id)
            p = int(a.product_id)
            w = w_map.get(a.action_type, 0.0)
            user_actions.setdefault(u, {})
            user_actions[u][p] = user_actions[u].get(p, 0.0) + w
        product_vectors = {}
        for u, items in user_actions.items():
            for p, w in items.items():
                product_vectors.setdefault(p, {})
                product_vectors[p][u] = product_vectors[p].get(u, 0.0) + w
        def cosine_sim(pa, pb):
            ua = product_vectors.get(pa, {})
            ub = product_vectors.get(pb, {})
            users = set(ua.keys()) | set(ub.keys())
            if not users:
                return 0.0
            va = []
            vb = []
            for uid in users:
                va.append(ua.get(uid, 0.0))
                vb.append(ub.get(uid, 0.0))
            import math
            dot = sum(x*y for x, y in zip(va, vb))
            na = math.sqrt(sum(x*x for x in va))
            nb = math.sqrt(sum(y*y for y in vb))
            if na == 0.0 or nb == 0.0:
                return 0.0
            return dot / (na * nb)
        current_user_items = user_actions.get(int(user_id), {}) if user_actions else {}
        
        # Parse user tags
        skin_problems = json.loads(user.skin_problem or '[]')
        is_sensitive = user.skin_sensitive == '高'
        
        scored_products = []
        for p in products:
            score = 0
            
            # 1. Filter: Sensitive skin check
            # If user is sensitive and product ingredients imply harshness (simple check)
            if is_sensitive:
                # Mock check: assuming 'alcohol' or 'acid' might be harsh
                if '酒精' in (p.ingredients or '') or '酸' in (p.ingredients or ''):
                    continue # Skip this product
                    
            # 2. Score: Skin Type Match
            if user.skin_type and p.skin_match:
                if user.skin_type in p.skin_match or '所有' in p.skin_match:
                    score += 10
            
            # 3. Score: Problem Solving
            # Map problems to functions
            problem_map = {
                '干燥缺水': ['补水', '保湿'],
                '油脂分泌旺盛': ['控油', '清洁'],
                '痘痘/闭口': ['祛痘'],
                '色斑/暗沉': ['美白', '提亮'],
                '毛孔粗大': ['收缩毛孔'],
                '细纹/初老': ['抗老', '紧致']
            }
            
            for prob in skin_problems:
                target_funcs = problem_map.get(prob, [])
                for func in target_funcs:
                    if func in (p.function or ''):
                        score += 15
                        break
            
            # 4. Score: Price Level Match (Simple heuristics)
            price = float(p.price or 0)
            if user.price_level == '低' and price < 100: score += 5
            elif user.price_level == '中' and 100 <= price <= 300: score += 5
            elif user.price_level == '中高' and 300 <= price <= 500: score += 5
            elif user.price_level == '高' and price > 500: score += 5
            cf_score = 0.0
            if current_user_items:
                for pid, wt in current_user_items.items():
                    if pid == p.product_id:
                        continue
                    cf_score += cosine_sim(p.product_id, pid) * wt
            score += cf_score
            scored_products.append({
                 'product': {
                     'product_id': p.product_id,
                     'name': p.name,
                     'brand': p.brand,
                     'category': p.category,
                     'price': float(p.price),
                     'function': p.function,
                     'skin_match': p.skin_match,
                     'ingredients': p.ingredients,
                     'image': p.image
                 },
                'score': score
            })
            
        # Sort by score desc
        scored_products.sort(key=lambda x: x['score'], reverse=True)
        
        # Return top results
        return jsonify([item['product'] for item in scored_products])

@app.get('/health')
def health():
    # expose routes for debugging
    rules = [str(r) for r in app.url_map.iter_rules()]
    return jsonify({"status": "ok", "routes": rules})


# --- Auth: Register & Login ---
@app.post('/api/register')
def register():
    data = request.get_json() or {}
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    with SessionLocal() as s:
        if s.query(User).filter(User.username == username).first():
            return jsonify({"error": "username exists"}), 409
        hashed = sha256(password)
        admin_flag = 1 if username == 'admin' else 0
        user = User(username=username, email=email, password=hashed, is_admin=admin_flag)
        s.add(user)
        s.commit()
        return jsonify({"user_id": user.user_id, "username": user.username, "is_admin": int(user.is_admin or 0)})


@app.post('/api/login')
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    with SessionLocal() as s:
        user = s.query(User).filter(User.username == username).first()
        if not user or user.password != sha256(password):
            return jsonify({"error": "invalid credentials"}), 401
        if username == 'admin' and int(user.is_admin or 0) != 1:
            user.is_admin = 1
            s.commit()
        return jsonify({"user_id": user.user_id, "username": user.username, "is_admin": int(user.is_admin or 0)})

@app.get('/api/user/profile')
def user_profile():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with SessionLocal() as s:
        user = s.query(User).filter(User.user_id == int(user_id)).first()
        if not user:
            return jsonify({"error": "user not found"}), 404
        return jsonify({
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "skin_type": user.skin_type,
            "skin_sensitive": user.skin_sensitive,
            "skin_problem": json.loads(user.skin_problem or '[]'),
            "care_style": user.care_style,
            "price_level": user.price_level,
            "brand_preference": json.loads(user.brand_preference or '[]')
        })

# --- Products ---
@app.get('/api/products')
def list_products():
    q = request.args.get('q')
    category = request.args.get('category')
    with SessionLocal() as s:
        query = s.query(Product)
        if q:
            like = f"%{q}%"
            query = query.filter(Product.name.like(like))
        if category and category != '全部':
            query = query.filter(Product.category == category)
        items = [
            {
                "product_id": p.product_id,
                "name": p.name,
                "brand": p.brand,
                "category": p.category,
                "price": float(p.price) if p.price is not None else 0.0,
                "function": p.function,
                "skin_match": p.skin_match,
                "image": p.image,
            }
            for p in query.all()
        ]
        return jsonify(items)


@app.get('/api/products/<int:pid>')
def product_detail(pid: int):
    with SessionLocal() as s:
        p = s.query(Product).filter(Product.product_id == pid).first()
        if not p:
            return jsonify({"error": "not found"}), 404
        return jsonify({
            "product_id": p.product_id,
            "name": p.name,
            "brand": p.brand,
            "category": p.category,
            "price": float(p.price) if p.price is not None else 0.0,
            "ingredients": p.ingredients,
            "function": p.function,
            "skin_match": p.skin_match,
            "image": p.image,
        })

# --- Address APIs ---
@app.post('/api/address')
def create_address():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    receiver = data.get('receiver')
    phone = data.get('phone')
    detail = data.get('detail')
    if not all([user_id, receiver, phone, detail]):
        return jsonify({"error": "user_id, receiver, phone, detail required"}), 400
    with SessionLocal() as s:
        addr = Address(user_id=user_id, receiver=receiver, phone=phone, detail=detail)
        s.add(addr)
        s.commit()
        return jsonify({"id": addr.id})


@app.get('/api/addresses')
def list_addresses():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with SessionLocal() as s:
        addrs = s.query(Address).filter(Address.user_id == int(user_id)).all()
        return jsonify([
            {"id": a.id, "receiver": a.receiver, "phone": a.phone, "detail": a.detail}
            for a in addrs
        ])


# --- Order APIs ---
@app.post('/api/order/create')
def order_create():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    address_id = data.get('address_id')
    payment_method = data.get('payment_method')
    item_ids = data.get('item_ids')

    if not all([user_id, address_id]):
        return jsonify({"error": "user_id and address_id required"}), 400
    with SessionLocal() as s:
        # load cart
        q = s.query(CartItem).filter(CartItem.user_id == int(user_id))
        if item_ids:
            q = q.filter(CartItem.id.in_(item_ids))
        items = q.all()

        if not items:
            return jsonify({"error": "cart empty or no items selected"}), 400
        total = 0.0
        for it in items:
            price = float(it.product.price) if it.product.price is not None else 0.0
            total += price * it.quantity
        order = Order(
            user_id=user_id,
            total_price=round(total, 2),
            status='paid',
            address_id=address_id,
            payment_method=payment_method or 'auto'
        )
        s.add(order)
        s.flush()  # get order_id
        for it in items:
            price = float(it.product.price) if it.product.price is not None else 0.0
            s.add(OrderItem(order_id=order.order_id, product_id=it.product_id, quantity=it.quantity, price=price))
            s.add(UserAction(user_id=int(user_id), product_id=it.product_id, action_type='buy', timestamp=datetime.utcnow().isoformat()))
        # clear cart
        if item_ids:
            s.query(CartItem).filter(CartItem.user_id == int(user_id), CartItem.id.in_(item_ids)).delete(synchronize_session=False)
        else:
            s.query(CartItem).filter(CartItem.user_id == int(user_id)).delete()
        s.commit()
        return jsonify({"order_id": order.order_id, "status": order.status, "total_price": float(order.total_price)})


@app.get('/api/orders')
def orders_list():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with SessionLocal() as s:
        orders = s.query(Order).filter(Order.user_id == int(user_id)).all()
        result = []
        for o in orders:
            items = s.query(OrderItem).filter(OrderItem.order_id == o.order_id).all()
            result.append({
                "order_id": o.order_id,
                "status": o.status,
                "total_price": float(o.total_price),
                "payment_method": o.payment_method,
                "items": [
                    {"product_id": it.product_id, "name": it.product.name, "quantity": it.quantity, "price": float(it.price), "image": it.product.image}
                    for it in items
                ]
            })
        return jsonify(result)

@app.get('/api/admin/orders')
def admin_orders_list():
    user_id = request.args.get('user_id')
    status = request.args.get('status')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    with SessionLocal() as s:
        q = s.query(Order)
        if status and status in {'pending','paid','shipped','done','cancel'}:
            q = q.filter(Order.status == status)
        orders = q.all()
        result = []
        for o in orders:
            items = s.query(OrderItem).filter(OrderItem.order_id == o.order_id).all()
            u = s.query(User).filter(User.user_id == o.user_id).first()
            result.append({
                "order_id": o.order_id,
                "user_id": o.user_id,
                "username": u.username if u else None,
                "status": o.status,
                "total_price": float(o.total_price),
                "payment_method": o.payment_method,
                "items": [
                    {"product_id": it.product_id, "name": it.product.name, "quantity": it.quantity, "price": float(it.price), "image": it.product.image}
                    for it in items
                ]
            })
        return jsonify(result)
def is_admin_user(user_id: int) -> bool:
    with SessionLocal() as s:
        u = s.query(User).filter(User.user_id == int(user_id)).first()
        return bool(u and int(u.is_admin or 0) == 1)

@app.get('/api/admin/users')
def admin_users():
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    with SessionLocal() as s:
        users = s.query(User).all()
        return jsonify([{
            "user_id": u.user_id,
            "username": u.username,
            "email": u.email,
            "is_admin": int(u.is_admin or 0)
        } for u in users])

@app.patch('/api/admin/user/<int:uid>')
def admin_user_update(uid: int):
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    data = request.get_json() or {}
    with SessionLocal() as s:
        u = s.query(User).filter(User.user_id == uid).first()
        if not u:
            return jsonify({"error": "not found"}), 404
        if 'email' in data:
            u.email = data['email']
        if 'is_admin' in data:
            u.is_admin = 1 if data['is_admin'] else 0
        s.commit()
        return jsonify({"user_id": u.user_id, "email": u.email, "is_admin": int(u.is_admin or 0)})

@app.delete('/api/admin/user/<int:uid>')
def admin_user_delete(uid: int):
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    with SessionLocal() as s:
        u = s.query(User).filter(User.user_id == uid).first()
        if not u:
            return jsonify({"error": "not found"}), 404
        s.delete(u)
        s.commit()
        return jsonify({"deleted": True})

@app.route('/api/admin/user', methods=['POST', 'OPTIONS'])
def admin_user_create():
    if request.method == 'OPTIONS':
        return jsonify({"ok": True}), 200
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    data = request.get_json() or {}
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    with SessionLocal() as s:
        if s.query(User).filter(User.username == username).first():
            return jsonify({"error": "username exists"}), 409
        u = User(username=username, email=email, password=sha256(password), is_admin=0)
        s.add(u)
        s.commit()
        return jsonify({"user_id": u.user_id, "username": u.username, "email": u.email, "is_admin": int(u.is_admin or 0)})

@app.post('/api/admin/products')
def admin_product_create():
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    data = request.get_json() or {}
    with SessionLocal() as s:
        p = Product(
            name=data.get('name'),
            brand=data.get('brand'),
            category=data.get('category'),
            price=data.get('price'),
            ingredients=data.get('ingredients'),
            function=data.get('function'),
            skin_match=data.get('skin_match'),
            image=data.get('image'),
        )
        s.add(p)
        s.commit()

@app.patch('/api/admin/product/<int:pid>')
def admin_product_update(pid: int):
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    data = request.get_json() or {}
    with SessionLocal() as s:
        p = s.query(Product).filter(Product.product_id == pid).first()
        if not p:
            return jsonify({"error": "not found"}), 404
        for k in ['name', 'brand', 'category', 'price', 'ingredients', 'function', 'skin_match', 'image']:
            if k in data:
                setattr(p, k, data[k])
        s.commit()
        return jsonify({"ok": True})

@app.delete('/api/admin/product/<int:pid>')
def admin_product_delete(pid: int):
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    with SessionLocal() as s:
        p = s.query(Product).filter(Product.product_id == pid).first()
        if not p:
            return jsonify({"error": "not found"}), 404
        s.delete(p)
        s.commit()
        return jsonify({"deleted": True})

@app.post('/api/admin/seed-demo-users')
def admin_seed_demo_users():
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    # run seeding
    seed_demo_users_and_actions()
    # return current users count
    with SessionLocal() as s:
        count = s.query(User).count()
        return jsonify({"ok": True, "user_count": count})


@app.patch('/api/order/status')
def order_status():
    data = request.get_json() or {}
    order_id = data.get('order_id')
    status = data.get('status')
    allowed = {'pending', 'paid', 'shipped', 'done', 'cancel'}
    if not order_id or status not in allowed:
        return jsonify({"error": "order_id and valid status required"}), 400
    with SessionLocal() as s:
        o = s.query(Order).filter(Order.order_id == int(order_id)).first()
        if not o:
            return jsonify({"error": "not found"}), 404
        o.status = status
        s.commit()
        return jsonify({"order_id": o.order_id, "status": o.status})
@app.route('/api/admin/order/status', methods=['PATCH', 'OPTIONS'])
def admin_order_status():
    if request.method == 'OPTIONS':
        return jsonify({"ok": True}), 200
    user_id = request.args.get('user_id')
    if not user_id or not is_admin_user(int(user_id)):
        return jsonify({"error": "admin required"}), 403
    data = request.get_json() or {}
    order_id = data.get('order_id')
    status = data.get('status')
    allowed = {'pending', 'paid', 'shipped', 'done', 'cancel'}
    if not order_id or status not in allowed:
        return jsonify({"error": "order_id and valid status required"}), 400
    with SessionLocal() as s:
        o = s.query(Order).filter(Order.order_id == int(order_id)).first()
        if not o:
            return jsonify({"error": "not found"}), 404
        o.status = status
        s.commit()
        return jsonify({"order_id": o.order_id, "status": o.status})
# --- Cart APIs ---
@app.post('/api/cart/add')
def cart_add():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 1))
    if not user_id or not product_id:
        return jsonify({"error": "user_id and product_id required"}), 400
    with SessionLocal() as s:
        item = s.query(CartItem).filter(CartItem.user_id == user_id, CartItem.product_id == product_id).first()
        if item:
            item.quantity = max(1, item.quantity + quantity)
        else:
            item = CartItem(user_id=user_id, product_id=product_id, quantity=max(1, quantity))
            s.add(item)
        s.commit()
        return jsonify({"id": item.id, "user_id": item.user_id, "product_id": item.product_id, "quantity": item.quantity})


@app.get('/api/cart')
def cart_list():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with SessionLocal() as s:
        items = s.query(CartItem).filter(CartItem.user_id == int(user_id)).all()
        result = []
        total = 0.0
        for it in items:
            p = it.product
            price = float(p.price) if p.price is not None else 0.0
            subtotal = price * it.quantity
            total += subtotal
            result.append({
                "id": it.id,
                "product_id": p.product_id,
                "name": p.name,
                "brand": p.brand,
                "price": price,
                "quantity": it.quantity,
                "subtotal": round(subtotal, 2),
                "image": p.image
            })
        return jsonify({"items": result, "total": round(total, 2)})


@app.patch('/api/cart/item/<int:item_id>')
def cart_update(item_id: int):
    data = request.get_json() or {}
    quantity = int(data.get('quantity', 1))
    with SessionLocal() as s:
        item = s.query(CartItem).filter(CartItem.id == item_id).first()
        if not item:
            return jsonify({"error": "not found"}), 404
        if quantity <= 0:
            s.delete(item)
            s.commit()
            return jsonify({"ok": True, "deleted": True})
        item.quantity = quantity
        s.commit()
        return jsonify({"id": item.id, "quantity": item.quantity})


@app.delete('/api/cart/items')
def cart_delete_bulk():
    data = request.get_json() or {}
    ids = data.get('ids') or []
    if not isinstance(ids, list) or not ids:
        return jsonify({"error": "ids list required"}), 400
    with SessionLocal() as s:
        q = s.query(CartItem).filter(CartItem.id.in_(ids))
        deleted = q.count()
        q.delete(synchronize_session=False)
        s.commit()
        return jsonify({"deleted": deleted})

@app.post('/api/action')
def record_action():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    product_id = data.get('product_id')
    action_type = data.get('action_type')
    if not user_id or not product_id or action_type not in {'view', 'collect', 'buy'}:
        return jsonify({"error": "user_id, product_id and valid action_type required"}), 400
    with SessionLocal() as s:
        s.add(UserAction(user_id=int(user_id), product_id=int(product_id), action_type=action_type, timestamp=datetime.utcnow().isoformat()))
        s.commit()
        return jsonify({"ok": True})

@app.get('/api/user/actions')
def list_user_actions():
    user_id = request.args.get('user_id')
    limit = int(request.args.get('limit', 100))
    if not user_id:
        return jsonify({"error": "user_id required"}), 400
    with SessionLocal() as s:
        q = s.query(UserAction).filter(UserAction.user_id == int(user_id)).order_by(UserAction.id.desc())
        items = q.limit(limit).all()
        return jsonify([{"id": a.id, "product_id": a.product_id, "action_type": a.action_type, "timestamp": a.timestamp} for a in items])

# --- Comment APIs ---
@app.post('/api/comments')
def create_comment():
    try:
        data = request.get_json() or {}
        user_id = data.get('user_id')
        product_id = data.get('product_id')
        order_id = data.get('order_id')
        content = data.get('content')
        rating = data.get('rating')
        
        print(f"Received comment request: {data}")
        
        if not all([user_id, product_id, order_id, content, rating]):
            return jsonify({"error": "user_id, product_id, order_id, content, rating required"}), 400
        
        if not (1 <= rating <= 5):
            return jsonify({"error": "rating must be between 1 and 5"}), 400
        
        with SessionLocal() as s:
            # Check if user has already commented on this product from this order
            existing = s.query(Comment).filter(
                Comment.user_id == int(user_id),
                Comment.product_id == int(product_id),
                Comment.order_id == int(order_id)
            ).first()
            
            if existing:
                return jsonify({"error": "You have already commented on this product"}), 409
            
            comment = Comment(
                user_id=int(user_id),
                product_id=int(product_id),
                order_id=int(order_id),
                content=content,
                rating=int(rating),
                timestamp=datetime.utcnow().isoformat()
            )
            s.add(comment)
            s.commit()
            print(f"Comment created successfully: {comment.id}")
            return jsonify({"id": comment.id, "message": "Comment created successfully"})
    except Exception as e:
        print(f"Error creating comment: {e}")
        return jsonify({"error": str(e)}), 500

@app.get('/api/products/<int:pid>/comments')
def get_product_comments(pid: int):
    with SessionLocal() as s:
        comments = s.query(Comment).filter(Comment.product_id == pid).order_by(Comment.id.desc()).all()
        result = []
        for c in comments:
            user = s.query(User).filter(User.user_id == c.user_id).first()
            result.append({
                "id": c.id,
                "user_id": c.user_id,
                "username": user.username if user else "Unknown",
                "content": c.content,
                "rating": c.rating,
                "timestamp": c.timestamp
            })
        return jsonify(result)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5002)
