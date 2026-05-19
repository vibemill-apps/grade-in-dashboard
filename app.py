import os
from flask import Flask, render_template, request, redirect, url_for, session
from datetime import datetime
import random

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')

# In-memory database
users = {
    'alice': {
        'name': 'Alice Johnson',
        'major': 'Computer Science',
        'gpa': 3.8,
        'courses': [
            {'code': 'CS101', 'title': 'Intro to Programming', 'grade': 'A'},
            {'code': 'CS201', 'title': 'Data Structures', 'grade': 'A-'},
            {'code': 'MATH101', 'title': 'Calculus I', 'grade': 'B+'}
        ],
        'connections': ['bob', 'charlie']
    },
    'bob': {
        'name': 'Bob Smith',
        'major': 'Electrical Engineering',
        'gpa': 3.5,
        'courses': [
            {'code': 'EE101', 'title': 'Circuits', 'grade': 'B'},
            {'code': 'MATH101', 'title': 'Calculus I', 'grade': 'A-'},
            {'code': 'PHYS101', 'title': 'Physics I', 'grade': 'B+'}
        ],
        'connections': ['alice']
    },
    'charlie': {
        'name': 'Charlie Brown',
        'major': 'Biology',
        'gpa': 3.9,
        'courses': [
            {'code': 'BIO101', 'title': 'Intro to Biology', 'grade': 'A'},
            {'code': 'CHEM101', 'title': 'General Chemistry', 'grade': 'A'},
            {'code': 'MATH101', 'title': 'Calculus I', 'grade': 'A-'}
        ],
        'connections': ['alice']
    }
}

posts = [
    {'id': 1, 'author': 'alice', 'text': 'Just got an A in CS201! #datastructures', 'likes': 5, 'timestamp': datetime(2023, 12, 15, 10, 30)},
    {'id': 2, 'author': 'bob', 'text': 'Survived Circuits final. That was brutal.', 'likes': 3, 'timestamp': datetime(2023, 12, 14, 14, 0)},
    {'id': 3, 'author': 'charlie', 'text': 'A in Organic Chem! Nailed it.', 'likes': 8, 'timestamp': datetime(2023, 12, 13, 9, 15)}
]
next_post_id = 4

@app.route('/')
def index():
    # Recommend courses based on connections
    username = session.get('username')
    recommended = []
    if username and username in users:
        user = users[username]
        # Gather courses from connections
        conn_courses = []
        for conn in user['connections']:
            if conn in users:
                for c in users[conn]['courses']:
                    if c not in user['courses']:
                        conn_courses.append(c)
        # Simple recommendation: pick random ones
        recommended = random.sample(conn_courses, min(3, len(conn_courses))) if conn_courses else []
    return render_template('index.html', users=users, posts=posts, username=username, recommended=recommended)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        if username and username in users:
            session['username'] = username
            return redirect(url_for('index'))
        elif username:
            # Auto-create new user
            users[username] = {
                'name': username.capitalize(),
                'major': 'Undeclared',
                'gpa': 0.0,
                'courses': [],
                'connections': []
            }
            session['username'] = username
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('index'))

@app.route('/profile/<username>')
def profile(username):
    user = users.get(username)
    if not user:
        return 'User not found', 404
    # Compute skills from course titles
    skills = [c['title'] for c in user['courses']]
    return render_template('profile.html', user=user, username=username, skills=skills)

@app.route('/post', methods=['POST'])
def create_post():
    global next_post_id
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))
    text = request.form.get('text')
    if text:
        posts.insert(0, {
            'id': next_post_id,
            'author': username,
            'text': text,
            'likes': 0,
            'timestamp': datetime.now()
        })
        next_post_id += 1
    return redirect(url_for('index'))

@app.route('/like/<int:post_id>')
def like_post(post_id):
    for post in posts:
        if post['id'] == post_id:
            post['likes'] += 1
            break
    return redirect(url_for('index'))

@app.route('/connect/<username>')
def connect(username):
    current = session.get('username')
    if current and username in users and current != username:
        if username not in users[current]['connections']:
            users[current]['connections'].append(username)
        if current not in users[username]['connections']:
            users[username]['connections'].append(current)
    return redirect(url_for('profile', username=username))

if __name__ == '__main__':
    app.run(debug=True)
# idk
