# 📚 Book Review System

A web-based Book Review System built using **Python Flask and MongoDB** that allows users to manage books, explore book details, and share reviews with ratings. The application provides a simple, responsive interface for organizing books and managing reviews.

## 🚀 Features

- **Add Books:** Add new books with title, author, description, and other details.
- **View Books:** Browse the available books in the collection.
- **Book Details:** View individual book information and associated reviews.
- **Edit Books:** Update existing book information.
- **Delete Books:** Remove books from the collection.
- **Add Reviews:** Submit reviews with ratings for books.
- **Search Functionality:** Search books by title or author.
- **Average Rating:** Calculate and display average ratings based on submitted reviews.
- **Data Validation:** Validate user inputs to maintain data consistency.
- **Responsive UI:** Clean interface designed for different screen sizes.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MongoDB Atlas | NoSQL database |
| PyMongo | MongoDB integration |
| HTML5 | Page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend interactions |
| Jinja2 | Dynamic HTML rendering |

## 📂 Project Structure

```text
BookReviewSystem/
│
├── app.py
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── add_book.html
│   ├── book_detail.html
│   └── edit_book.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Pravesh0710/Book-Review-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Book-Review-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MongoDB Atlas

- Create a MongoDB Atlas account.
- Create a database named `bookreviews`.
- Configure your database user and network access.
- Copy your MongoDB connection string.

Create a `.env` file in the project root and configure your connection string:

```env
MONGO_URI=your_mongodb_connection_string
```

Make sure `.env` is included in `.gitignore`.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🗄️ Database Structure

**Database:** `bookreviews`

**Collection:** `BookReview` (use the actual collection name configured in your application).

The application uses MongoDB documents with embedded reviews.

Example document:

```json
{
  "title": "The Alchemist",
  "author": "Paulo Coelho",
  "description": "A story about following your dreams.",
  "reviews": [
    {
      "reviewer": "John",
      "rating": 5,
      "comment": "An inspiring book."
    }
  ]
}
```

## 🔄 Application Routes

| Route | Method | Description |
|---|---|---|
| `/` | GET | Display all books |
| `/books/new` | GET, POST | Add a new book |
| `/books/<id>` | GET | View book details |
| `/books/<id>/edit` | GET, POST | Edit book details |
| `/books/<id>/delete` | POST | Delete a book |

## 🎯 Learning Outcomes

Through this project, I explored:

- Building web applications using Flask.
- Implementing CRUD operations.
- Integrating Python applications with MongoDB Atlas.
- Working with NoSQL document-based databases.
- Managing embedded documents and collections.
- Implementing search and data validation.
- Designing responsive web interfaces.
- Managing project dependencies and GitHub version control.

## 🔮 Future Improvements

- User authentication and authorization.
- User profiles and personalized book collections.
- Book categories and genre filtering.
- Pagination for large book collections.
- Review editing and deletion.
- Sorting books by ratings and popularity.

## 👨‍💻 Developer

**Pravesh Pacholi**

B.Tech CSE | Python Developer | Aspiring Software & Data Engineer

- GitHub: [Pravesh0710](https://github.com/Pravesh0710)
- LinkedIn: [Pravesh Pacholi](https://www.linkedin.com/in/pravesh-pacholi-327a6b339/)

---

⭐ If you find this project useful, consider giving it a star!
