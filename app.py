from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_mysqldb import MySQL
from flask_bcrypt import Bcrypt
import MySQLdb
import os
from werkzeug.utils import secure_filename
from datetime import datetime

app = Flask(__name__)

# Secret key for session management
app.secret_key = 'your_secret_key'

# MySQL configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'facebook2'

# File upload configuration
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
UPLOAD_FOLDER = 'static/uploads'  # Folder to save uploaded images
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Max 16 MB file size

# Initialize MySQL and Bcrypt
mysql = MySQL(app)
bcrypt = Bcrypt(app)

# Ensure upload folder exists
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# Helper function to check allowed file types
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/signin', methods=['POST'])
def signin():
    email = request.form.get('email')
    password = request.form.get('password')

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    cursor.close()

    if user and bcrypt.check_password_hash(user[4], password):
        session['user_id'] = user[0]  # Store user ID in session
        session['first_name'] = user[1]
        session['last_name'] = user[2]
        flash("Login successful!", "success")
        return redirect(url_for('index'))  # Redirect to the index page
    else:
        flash("Invalid email or password", "danger")
        return redirect(url_for('login'))

@app.route('/signup', methods=['POST'])
def signup():
    first_name = request.form.get('first_name')
    last_name = request.form.get('last_name')
    email = request.form.get('email')
    password = request.form.get('password')

    # Hash the password
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

    # Default profile picture
    default_profile_picture = 'https://uxwing.com/wp-content/themes/uxwing/download/peoples-avatars/no-profile-picture-icon.png'

    cursor = mysql.connection.cursor()
    try:
        # Insert user data into the database
        cursor.execute(
            "INSERT INTO users (first_name, last_name, email, password, profile_picture) VALUES (%s, %s, %s, %s, %s)",
            (first_name, last_name, email, hashed_password, default_profile_picture)
        )
        mysql.connection.commit()
        flash("Account created successfully! Please log in.", "success")
    except MySQLdb.IntegrityError:
        flash("Email already exists. Please use a different email.", "danger")
    finally:
        cursor.close()

    return redirect(url_for('login'))

@app.route('/index')
def index():
    # Ensure the user is logged in by checking the session
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in to view the content.", "danger")
        return redirect(url_for('login'))  # Redirect to login if user is not logged in

    # Fetch user data from session
    first_name = session.get('first_name', 'Guest')
    last_name = session.get('last_name', '')

    # Fetch profile picture from the database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT profile_picture FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()

    # Use the profile picture from the database or a default if not set
    profile_picture = user[0] if user else 'https://uxwing.com/wp-content/themes/uxwing/download/peoples-avatars/no-profile-picture-icon.png'

    # Fetch posts from the user and their friends with accepted friend requests
    cursor = mysql.connection.cursor()
    cursor.execute(""" 
        SELECT posts.content, posts.created_at, users.first_name, users.profile_picture, posts.id 
        FROM posts
        JOIN users ON posts.user_id = users.id
        WHERE posts.user_id = %s 
        OR posts.user_id IN (
            SELECT CASE 
                WHEN requester_id = %s THEN receiver_id
                ELSE requester_id
            END 
            FROM friend_requests
            WHERE (requester_id = %s OR receiver_id = %s) AND status = 'accepted'
        )
        ORDER BY posts.created_at DESC
    """, (user_id, user_id, user_id, user_id))
    
    posts = cursor.fetchall()
    cursor.close()
    
    requests = get_friend_requests()
    friends = get_all_friends()
    
    # Render the index page with posts and user info
    return render_template(
        'index.html',
        first_name=first_name,
        last_name=last_name,
        profile_picture=profile_picture,
        posts=posts,
        requests=requests,
        friends=friends
    )


@app.route('/get_profile_data', methods=['GET'])
def get_profile_data():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'User not logged in'}), 401

    # Fetch profile picture and account name from the database
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT first_name, last_name, profile_picture FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()

    if user:
        profile_data = {
            'first_name': user[0],
            'last_name': user[1],
            'profile_picture': user[2]
        }
        return jsonify({'success': True, 'profile_data': profile_data})
    else:
        return jsonify({'success': False, 'message': 'User not found'}), 404

@app.route('/create_post', methods=['POST'])
def create_post():
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in to create a post.", "danger")
        return redirect(url_for('login'))  # Redirect to login if user is not logged in

    # Get the content of the post from the form
    post_content = request.form.get('post_content')

    if post_content:
        # Insert the post into the database
        cursor = mysql.connection.cursor()
        cursor.execute(
            "INSERT INTO posts (user_id, content, created_at) VALUES (%s, %s, NOW())",
            (user_id, post_content)
        )
        mysql.connection.commit()

        # Fetch the user's profile picture from the database
        cursor.execute("SELECT profile_picture, first_name FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        cursor.close()

        profile_picture = user[0] if user else 'https://uxwing.com/wp-content/themes/uxwing/download/peoples-avatars/no-profile-picture-icon.png'
        first_name = user[1] if user else "Guest"

        # Now we need to return the new post (including name and profile picture) to the front-end
        post = {
            "content": post_content,
            "profile_picture": profile_picture,
            "first_name": first_name
        }

        # Return a response with the new post data to be displayed on the frontend
        return jsonify({"success": True, "post": post})
    
    return jsonify({"success": False, "message": "Post content is required."}), 400

@app.route('/edit_profile', methods=['POST'])
def edit_profile():
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in to edit your profile.", "danger")
        return redirect(url_for('login'))  # Redirect to login if user is not logged in

    if 'profile_picture' not in request.files:
        return jsonify({'success': False, 'message': 'No file part'}), 400

    file = request.files['profile_picture']
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            # Save the file to the upload folder
            file.save(file_path)

            # Update the profile picture URL in the database
            cursor = mysql.connection.cursor()
            cursor.execute("UPDATE users SET profile_picture = %s WHERE id = %s", (file_path, user_id))
            mysql.connection.commit()
            cursor.close()

            # Return the new profile picture path to the frontend
            return jsonify({'success': True, 'new_profile_picture': file_path})
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'success': False, 'message': 'Error while saving the file'}), 500
    else:
        return jsonify({'success': False, 'message': 'Invalid file type.'}), 400

@app.route('/search', methods=['GET'])
def search():
    user_id = session.get('user_id')
    if not user_id:
        flash("Please log in to search for users.", "danger")
        return redirect(url_for('login'))

    # Get the search query from the request
    query = request.args.get('query', '').strip()

    if query:
        # Fetch users from the database excluding the current logged-in user
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT id, first_name, last_name, profile_picture 
            FROM users 
            WHERE (first_name LIKE %s OR last_name LIKE %s) AND id != %s
        """, (f'%{query}%', f'%{query}%', user_id))
        users = cursor.fetchall()
        cursor.close()

        # Return the search results as JSON (to be handled by the front-end)
        return jsonify({'users': users})

    return jsonify({'users': []})

@app.route('/send_friend_request/<int:receiver_id>', methods=['POST'])
def send_friend_request(receiver_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'You must be logged in to send a friend request.'}), 401

    if user_id == receiver_id:
        return jsonify({'success': False, 'message': 'You cannot send a friend request to yourself.'}), 400

    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT * FROM friend_requests WHERE requester_id = %s AND receiver_id = %s
    """, (user_id, receiver_id))
    existing_request = cursor.fetchone()

    if existing_request:
        return jsonify({'success': False, 'message': 'You have already sent a friend request to this user.'}), 400

    # Insert the new friend request into the database
    cursor.execute("""
        INSERT INTO friend_requests (requester_id, receiver_id, status) 
        VALUES (%s, %s, 'pending')
    """, (user_id, receiver_id))
    mysql.connection.commit()

    # Fetch sender's information
    cursor.execute("""
        SELECT id, first_name, last_name, profile_picture 
        FROM users WHERE id = %s
    """, (user_id,))
    sender = cursor.fetchone()
    cursor.close()

    sender_data = {
        'id': sender[0],
        'username': f"{sender[1]} {sender[2]}",
        'profile_picture': sender[3]
    }

    return jsonify({'success': True, 'message': 'Friend request sent successfully.', 'sender_data': sender_data})


def get_friend_requests():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'You must be logged in to view friend requests.'}), 401

    # Fetch the friend requests where the logged-in user is the receiver
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT friend_requests.id, users.first_name, users.last_name, users.profile_picture
        FROM friend_requests 
        JOIN users ON friend_requests.requester_id = users.id
        WHERE friend_requests.receiver_id = %s AND friend_requests.status = 'pending'
    """, (user_id,))
    requests = cursor.fetchall()
    cursor.close()

    # Return the requests in the correct format for the frontend
    return requests


def get_all_friends():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'You must be logged in to view friends.'}), 401

    # Fetch friends where the logged-in user is either the requester or the receiver
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT 
            users.id, 
            users.first_name, 
            users.last_name, 
            users.profile_picture
        FROM friend_requests
        JOIN users ON (
            (friend_requests.requester_id = users.id AND friend_requests.receiver_id = %s)
            OR 
            (friend_requests.receiver_id = users.id AND friend_requests.requester_id = %s)
        )
        WHERE friend_requests.status = 'accepted'
    """, (user_id, user_id))
    
    friends = cursor.fetchall()
    cursor.close()

    # Return the friends in the correct format for the frontend
    return friends


@app.route('/accept_request/<friend_request_id>')
def accept_request(friend_request_id):
    cursor = mysql.connection.cursor()
    cursor.execute("""
            UPDATE friend_requests SET status = 'accepted' WHERE id = %s
        """, (friend_request_id,))    
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('index'))

@app.route('/decline_request/<friend_request_id>')
def decline_request(friend_request_id):
    cursor = mysql.connection.cursor()
    cursor.execute("""
            UPDATE friend_requests SET status = 'declined' WHERE id = %s
        """, (friend_request_id,))    
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('index'))


@app.route('/delete_post/<post_id>')
def delete_post(post_id):
    cursor = mysql.connection.cursor()
    cursor.execute("""
            DELETE from posts WHERE id = %s
        """, (post_id,))    
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('index'))

@app.route('/respond_friend_request/<int:request_id>', methods=['POST'])
def respond_friend_request(request_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'You must be logged in to respond to friend requests.'}), 401

    action = request.form.get('action')  # "accept" or "decline"

    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT * FROM friend_requests WHERE id = %s AND receiver_id = %s
    """, (request_id, user_id))
    request = cursor.fetchone()

    if not request:
        return jsonify({'success': False, 'message': 'Request not found or you do not have permission to respond.'}), 404

    if action == 'accept':
        cursor.execute("""
            UPDATE friend_requests SET status = 'accepted' WHERE id = %s
        """, (request_id,))
        mysql.connection.commit()
        cursor.close()
        return jsonify({'success': True, 'message': 'Friend request accepted.'})

    elif action == 'decline':
        cursor.execute("""
            UPDATE friend_requests SET status = 'declined' WHERE id = %s
        """, (request_id,))
        mysql.connection.commit()
        cursor.close()
        return jsonify({'success': True, 'message': 'Friend request declined.'})

    return jsonify({'success': False, 'message': 'Invalid action.'}), 400

@app.route('/get_messages/<int:friend_id>', methods=['GET'])
def get_messages(friend_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'User not logged in'}), 401

    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT sender_id, receiver_id, content, created_at
        FROM messages
        WHERE (sender_id = %s AND receiver_id = %s)
           OR (sender_id = %s AND receiver_id = %s)
        ORDER BY created_at ASC
    """, (user_id, friend_id, friend_id, user_id))
    messages = cursor.fetchall()
    cursor.close()
    
    messages_list = [{'sender_id': msg[0], 'receiver_id': msg[1], 'content': msg[2], 'created_at': msg[3].strftime('%Y-%m-%d %H:%M:%S')} for msg in messages]
    print(f"messagesmessages {messages}")
    return jsonify({'success': True, 'messages': messages_list})


@app.route('/send_message', methods=['POST'])
def send_message():
    sender_id = session.get('user_id')
    if not sender_id:
        return jsonify({'success': False, 'message': 'You must be logged in to send messages.'}), 401

    data = request.get_json()
    receiver_id = data.get('receiver_id')
    content = data.get('content')

    if not receiver_id or not content:
        return jsonify({'success': False, 'message': 'Receiver ID and content are required.'}), 400
    cursor = mysql.connection.cursor()
    cursor.execute("""
        INSERT INTO messages (sender_id, receiver_id, content, created_at)
        VALUES (%s, %s, %s, NOW())
    """, (sender_id, receiver_id, content))
    mysql.connection.commit()
    cursor.close()

    return jsonify({'success': True, 'message': 'Message sent successfully.'})



@app.route('/log_out_user')
def log_out_user():
    session.pop('user_id', None)
    return redirect(url_for('login'))

# Error handler
@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)
