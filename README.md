# Web Full-Stack Projects - CS50x 2025

This repository contains my solutions for the web development problem sets from Harvard's CS50x 2025 course (Problem Sets 8 and 9). These projects transition from static frontend to dynamic full-stack web applications using HTML, CSS, JavaScript, Python (Flask), SQLite, and Jinja templating.

## Projects Included

1. **Homepage** (Pset 8)  
   A responsive personal homepage built with pure frontend technologies.  
   - Features: Multiple pages, navigation, custom styles, responsive design, some interactivity with JavaScript.  
   - Technologies: HTML5, CSS3, JavaScript (optional Bootstrap or custom CSS).

2. **Trivia** (Pset 8)  
   An interactive trivia quiz web page.  
   - Includes at least one multiple-choice question and one free-response question.  
   - Provides real-time feedback (correct/incorrect) using JavaScript.  
   - Technologies: HTML, CSS, JavaScript (DOM manipulation, event listeners).

3. **Birthdays** (Pset 9)  
   A simple web application to manage and display friends' birthdays.  
   - Features: Add, view, edit, and delete birthday entries stored in a database.  
   - Full CRUD operations with form validation.  
   - Technologies: Python (Flask), SQLite, HTML/CSS, Jinja2 templating.

4. **Finance** (Pset 9 - C$50 Finance)  
   A stock portfolio simulation web app (the most complete project).  
   - Features: User registration/login, quote lookup (via API), buy/sell stocks, view portfolio, transaction history.  
   - Handles sessions, password hashing, real-time stock prices (IEX Cloud or similar API).  
   - Technologies: Python (Flask), SQLite, HTML/CSS (Bootstrap), Jinja2, JavaScript (optional), HTTP APIs.

## Key Skills Demonstrated

- Frontend: HTML5 semantics, CSS (Flexbox/Grid, responsive design), JavaScript (DOM, events, interactivity)  
- Backend: Python Flask framework, routing, forms handling, sessions & authentication  
- Database: SQLite with SQL queries, integration via Flask-SQLAlchemy or cs50 library  
- Templating: Jinja2 for dynamic HTML rendering  
- Security: Password hashing, CSRF protection basics, input validation  
- API integration: Fetching external data (stock quotes)  
- Full-stack development: Connecting frontend → backend → database

## How to Run Locally

1. Install dependencies (if needed):  
   ```bash
   pip install -r requirements.txt   # usually flask, cs50, etc.
