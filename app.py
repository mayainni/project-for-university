import os
 
from flask import Flask, jsonify, request, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
 
app = Flask(__name__, static_folder="static", static_url_path="")
CORS(app)
 
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "makar")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "library")
 
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
)
app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
 
db = SQLAlchemy(app)
 
 
class Author(db.Model):
    __tablename__ = "authors"
 
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    birth_year = db.Column(db.Integer, nullable=True)
 
    books = db.relationship("Book", backref="author", cascade="all, delete-orphan", lazy=True)
 
    def to_dict(self, with_books=False):
        data = {
            "id": self.id,
            "name": self.name,
            "birth_year": self.birth_year,
            "books_count": len(self.books),
        }
        if with_books:
            data["books"] = [b.to_dict() for b in self.books]
        return data
 
 
class Book(db.Model):
    __tablename__ = "books"
 
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(100), nullable=True)
    year = db.Column(db.Integer, nullable=True)
    is_available = db.Column(db.Boolean, default=True)
    author_id = db.Column(db.Integer, db.ForeignKey("authors.id"), nullable=False)
 
    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "genre": self.genre,
            "year": self.year,
            "is_available": self.is_available,
            "author_id": self.author_id,
            "author_name": self.author.name if self.author else None,
        }
 
 
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")
 
 
@app.route("/api/authors", methods=["GET"])
def get_authors():
    authors = Author.query.order_by(Author.id).all()
    return jsonify([a.to_dict() for a in authors])
 
 
@app.route("/api/authors/<int:author_id>", methods=["GET"])
def get_author(author_id):
    author = Author.query.get_or_404(author_id)
    return jsonify(author.to_dict(with_books=True))
 
 
@app.route("/api/authors", methods=["POST"])
def create_author():
    data = request.get_json(force=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "Поле 'name' обязательно"}), 400
 
    author = Author(name=name, birth_year=data.get("birth_year"))
    db.session.add(author)
    db.session.commit()
    return jsonify(author.to_dict()), 201
 
 
@app.route("/api/authors/<int:author_id>", methods=["PUT"])
def update_author(author_id):
    author = Author.query.get_or_404(author_id)
    data = request.get_json(force=True) or {}
 
    if "name" in data:
        name = (data.get("name") or "").strip()
        if not name:
            return jsonify({"error": "Поле 'name' не может быть пустым"}), 400
        author.name = name
    if "birth_year" in data:
        author.birth_year = data.get("birth_year")
 
    db.session.commit()
    return jsonify(author.to_dict())
 
 
@app.route("/api/authors/<int:author_id>", methods=["DELETE"])
def delete_author(author_id):
    author = Author.query.get_or_404(author_id)
    db.session.delete(author)
    db.session.commit()
    return jsonify({"message": "Автор удалён"}), 200
 
 
@app.route("/api/books", methods=["GET"])
def get_books():
    query = Book.query
    author_id = request.args.get("author_id")
    if author_id:
        query = query.filter_by(author_id=author_id)
    books = query.order_by(Book.id).all()
    return jsonify([b.to_dict() for b in books])
 
 
@app.route("/api/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = Book.query.get_or_404(book_id)
    return jsonify(book.to_dict())
 
 
@app.route("/api/books", methods=["POST"])
def create_book():
    data = request.get_json(force=True) or {}
    title = (data.get("title") or "").strip()
    author_id = data.get("author_id")
 
    if not title:
        return jsonify({"error": "Поле 'title' обязательно"}), 400
    if not author_id or not Author.query.get(author_id):
        return jsonify({"error": "Указан несуществующий author_id"}), 400
 
    book = Book(
        title=title,
        genre=data.get("genre"),
        year=data.get("year"),
        is_available=data.get("is_available", True),
        author_id=author_id,
    )
    db.session.add(book)
    db.session.commit()
    return jsonify(book.to_dict()), 201
 
 
@app.route("/api/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = Book.query.get_or_404(book_id)
    data = request.get_json(force=True) or {}
 
    if "title" in data:
        title = (data.get("title") or "").strip()
        if not title:
            return jsonify({"error": "Поле 'title' не может быть пустым"}), 400
        book.title = title
    if "genre" in data:
        book.genre = data.get("genre")
    if "year" in data:
        book.year = data.get("year")
    if "is_available" in data:
        book.is_available = bool(data.get("is_available"))
    if "author_id" in data:
        if not Author.query.get(data.get("author_id")):
            return jsonify({"error": "Указан несуществующий author_id"}), 400
        book.author_id = data.get("author_id")
 
    db.session.commit()
    return jsonify(book.to_dict())
 
 
@app.route("/api/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    db.session.delete(book)
    db.session.commit()
    return jsonify({"message": "Книга удалена"}), 200
 
 
def init_db_with_seed():
    with app.app_context():
        db.create_all()
        if Author.query.count() == 0:
            a1 = Author(name="Фёдор Достоевский", birth_year=1821)
            a2 = Author(name="Джордж Оруэлл", birth_year=1903)
            db.session.add_all([a1, a2])
            db.session.commit()
 
            db.session.add_all([
                Book(title="Преступление и наказание", genre="Роман", year=1866, author_id=a1.id),
                Book(title="Идиот", genre="Роман", year=1869, author_id=a1.id),
                Book(title="1984", genre="Антиутопия", year=1949, author_id=a2.id),
                Book(title="Скотный двор", genre="Сатира", year=1945, author_id=a2.id),
            ])
            db.session.commit()
 
 
if __name__ == "__main__":
    init_db_with_seed()
    app.run(debug=True, port=5000)
