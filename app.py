import re
import os
from datetime import datetime, timezone
from bson import ObjectId
from bson.errors import InvalidId
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "bookreview-secret-key"

# MongoDB connection
client = MongoClient(os.getenv("MONGO_URI"))
db = client["bookreview"]
books = db["books"]


def serialize_book(book):
    """Convert MongoDB book document into JSON-compatible data."""

    return {
        "id": str(book["_id"]),
        "title": book.get("title", ""),
        "author": book.get("author", ""),
        "genre": book.get("genre", ""),
        "year": book.get("year"),
        "createdAt": (
            book["createdAt"].isoformat()
            if book.get("createdAt") else None
        ),
        "reviews": [
            {
                "name": review.get("name", ""),
                "rating": review.get("rating"),
                "comment": review.get("comment", ""),
                "date": (
                    review["date"].isoformat()
                    if review.get("date") else None
                )
            }
            for review in book.get("reviews", [])
        ]
    }

# Create ascending index on book title
books.create_index([("title", 1)])
print("Title index created successfully!")


# Test MongoDB connection
try:
    client.admin.command("ping")
    print("MongoDB Atlas connected successfully!")
except Exception as e:
    print("MongoDB connection error:", e)


# Add Book Route
@app.route("/books/new", methods=["GET", "POST"])
def add_book():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        genre = request.form.get("genre", "").strip()
        year = request.form.get("year", "").strip()

        # Validation
        if not title or not author:
            flash("Title and Author are required!")
            return redirect(url_for("add_book"))

        try:
            year = int(year) if year else None

            book = {
                "title": title,
                "author": author,
                "genre": genre,
                "year": year,
                "createdAt": datetime.now(timezone.utc),
                "reviews": []
            }

            # Insert into MongoDB
            books.insert_one(book)

            flash("Book added successfully!")
            return redirect(url_for("add_book"))

        except ValueError:
            flash("Please enter a valid publication year.")
            return redirect(url_for("add_book"))

        except Exception as e:
            print("Error:", e)
            flash("Something went wrong!")

    return render_template("add_book.html")





@app.route("/")
def home():

    search_query = request.args.get("q", "").strip()

    # Search books by title or author
    if search_query:
        search_filter = {
            "$or": [
                {"title": {"$regex": re.escape(search_query), "$options": "i"}},
                {"author": {"$regex": re.escape(search_query), "$options": "i"}}
            ]
        }
    else:
        search_filter = {}

    # Fetch books, newest first
    all_books = list(
        books.find(search_filter).sort("createdAt", -1)
    )

    # Calculate average ratings
    for book in all_books:
        reviews = book.get("reviews", [])

        if reviews:
            book["average_rating"] = round(
                sum(review["rating"] for review in reviews) / len(reviews), 1
            )
        else:
            book["average_rating"] = 0

    return render_template(
        "home.html",
        books=all_books,
        search_query=search_query
    )

# Book Details and Review Route
@app.route("/books/<book_id>", methods=["GET", "POST"])
def book_details(book_id):

    # Validate MongoDB ObjectId
    try:
        object_id = ObjectId(book_id)
    except (InvalidId, TypeError):
        flash("Invalid book ID.")
        return redirect(url_for("home"))

    # Find book in MongoDB
    book = books.find_one({"_id": object_id})

    if book is None:
        flash("Book not found.")
        return redirect(url_for("home"))

    # Submit review
    if request.method == "POST":

        name = request.form.get("name", "").strip()
        rating = request.form.get("rating", "").strip()
        comment = request.form.get("comment", "").strip()

        # Validate fields
        if not name or not rating or not comment:
            flash("Please fill in all review fields.")
            return redirect(url_for("book_details", book_id=book_id))

        # Validate rating
        try:
            rating = int(rating)
        except ValueError:
            flash("Rating must be a whole number between 1 and 5.")
            return redirect(url_for("book_details", book_id=book_id))

        if rating < 1 or rating > 5:
            flash("Rating must be between 1 and 5.")
            return redirect(url_for("book_details", book_id=book_id))

        # Create review document
        new_review = {
            "name": name,
            "rating": rating,
            "comment": comment,
            "date": datetime.now(timezone.utc)
        }

        # Add review using MongoDB $push
        books.update_one(
            {"_id": object_id},
            {"$push": {"reviews": new_review}}
        )

        flash("Your review was submitted successfully!")

        return redirect(url_for("book_details", book_id=book_id))

    # Get reviews
    reviews = book.get("reviews", [])

    # Calculate average rating
    if reviews:
        average_rating = round(
            sum(review["rating"] for review in reviews) / len(reviews), 1
        )
    else:
        average_rating = 0

    return render_template(
        "book_details.html",
        book=book,
        reviews=reviews,
        average_rating=average_rating,
        review_count=len(reviews)
    )



@app.route("/books/<book_id>/edit", methods=["GET", "POST"])
def edit_book(book_id):
    # Step 1: Validate MongoDB ObjectId
    try:
        object_id = ObjectId(book_id)
    except (InvalidId, TypeError):
        flash("Invalid book ID.")
        return redirect(url_for("home"))

    # Step 2: Find the book
    book = books.find_one({"_id": object_id})

    if book is None:
        flash("Book not found.")
        return redirect(url_for("home"))

    # Step 3: Handle form submission
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        genre = request.form.get("genre", "").strip()
        year = request.form.get("year", "").strip()

        # Validate required fields
        if not title or not author:
            flash("Title and Author are required!")
            return redirect(url_for("edit_book", book_id=book_id))

        try:
            year = int(year) if year else None

            updated_data = {
                "title": title,
                "author": author,
                "genre": genre,
                "year": year
            }

            # Update existing book
            books.update_one(
                {"_id": object_id},
                {"$set": updated_data}
            )

            flash("Book updated successfully!")
            return redirect(
                url_for("book_details", book_id=book_id)
            )

        except ValueError:
            flash("Please enter a valid publication year.")
            return redirect(url_for("edit_book", book_id=book_id))

    # Step 4: Display edit form
    return render_template("edit_book.html", book=book)


@app.route("/books/<book_id>/delete", methods=["POST"])
def delete_book(book_id):

    # Step 1: Validate MongoDB ObjectId
    try:
        object_id = ObjectId(book_id)
    except (InvalidId, TypeError):
        flash("Invalid book ID.")
        return redirect(url_for("home"))

    # Step 2: Delete the book from MongoDB
    result = books.delete_one({"_id": object_id})

    # Step 3: Check deletion result
    if result.deleted_count == 1:
        flash("Book deleted successfully!")
    else:
        flash("Book not found.")

    # Step 4: Return to Home page
    return redirect(url_for("home"))


@app.route("/top")
def top_books():

    pipeline = [
        # Separate each review for aggregation
        {
            "$unwind": "$reviews"
        },

        # Group reviews by book and calculate average rating
        {
            "$group": {
                "_id": "$_id",
                "title": {"$first": "$title"},
                "author": {"$first": "$author"},
                "genre": {"$first": "$genre"},
                "year": {"$first": "$year"},
                "average_rating": {"$avg": "$reviews.rating"},
                "review_count": {"$sum": 1}
            }
        },

        # Sort highest-rated books first
        {
            "$sort": {
                "average_rating": -1,
                "review_count": -1
            }
        },

        # Display only the top 5 books
        {
            "$limit": 5
        }
    ]

    top_books_list = list(books.aggregate(pipeline))

    return render_template(
        "top_books.html",
        books=top_books_list
    )


@app.route("/api/books", methods=["GET"])
def api_get_books():

    all_books = list(
        books.find().sort("createdAt", -1)
    )

    result = [
        serialize_book(book)
        for book in all_books
    ]

    return jsonify({
        "success": True,
        "count": len(result),
        "books": result
    }), 200



@app.route("/api/books", methods=["POST"])
def api_add_book():

    # Read JSON request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Please send valid JSON data."
        }), 400

    # Extract and validate fields
    title = str(data.get("title") or "").strip()
    author = str(data.get("author") or "").strip()
    genre = str(data.get("genre") or "").strip()
    year = data.get("year")

    if not title or not author:
        return jsonify({
            "success": False,
            "message": "Title and author are required."
        }), 400

    # Validate publication year
    if year is not None and year != "":
        try:
            if isinstance(year, bool):
                raise ValueError

            year = int(year)

            if year < 1:
                raise ValueError

        except (ValueError, TypeError):
            return jsonify({
                "success": False,
                "message": "Year must be a valid positive integer."
            }), 400
    else:
        year = None

    # Create MongoDB document
    new_book = {
        "title": title,
        "author": author,
        "genre": genre,
        "year": year,
        "createdAt": datetime.now(timezone.utc),
        "reviews": []
    }

    # Insert book into MongoDB
    result = books.insert_one(new_book)

    # Retrieve inserted document
    saved_book = books.find_one({
        "_id": result.inserted_id
    })

    return jsonify({
        "success": True,
        "message": "Book added successfully.",
        "book": serialize_book(saved_book)
    }), 201



if __name__ == "__main__":
    app.run(debug=True)
