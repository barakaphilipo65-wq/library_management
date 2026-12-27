
import mysql.connector
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)


def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="library_management"
    )


@app.route("/")
def index():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total FROM books")
    total_books = cursor.fetchone()["total"]

    cursor.close()
    db.close()

    return render_template(
        "index.html",
        total_books=total_books
    )


@app.route("/books")
def books():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            b.book_id,
            b.title,
            b.isbn,
            a.author_name AS author,
            b.quantity,
            b.available_quantity
        FROM books b
        LEFT JOIN authors a
            ON b.author_id = a.author_id
        ORDER BY b.book_id DESC
    """)

    all_books = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("books.html", books=all_books)


@app.route("/add_book", methods=["GET", "POST"])
def add_book():

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        title = request.form["title"]
        isbn = request.form.get("isbn") or None
        author_id = request.form.get("author_id") or None
        category_id = request.form.get("category_id") or None
        publisher_id = request.form.get("publisher_id") or None
        publication_year = request.form.get("publication_year") or None
        quantity = int(request.form["quantity"])
        shelf_number = request.form.get("shelf_number") or None

        cursor.execute("""
            INSERT INTO books (
                title,
                isbn,
                author_id,
                category_id,
                publisher_id,
                publication_year,
                quantity,
                available_quantity,
                shelf_number
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            title,
            isbn,
            author_id,
            category_id,
            publisher_id,
            publication_year,
            quantity,
            quantity,
            shelf_number
        ))

        db.commit()
        cursor.close()
        db.close()

        return redirect(url_for("books"))

    cursor.execute("SELECT * FROM authors")
    authors = cursor.fetchall()

    cursor.execute("SELECT * FROM categories")
    categories = cursor.fetchall()

    cursor.execute("SELECT * FROM publishers")
    publishers = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "add_book.html",
        authors=authors,
        categories=categories,
        publishers=publishers
    )


if __name__ == "__main__":
    app.run(debug=True)
