import socket
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_socketio import SocketIO, send, join_room, leave_room
from functools import wraps
from config import SECRET_KEY
from models import (
    create_admin, get_admin_by_email, create_chat_room,
    get_rooms_by_admin, get_chat_room, add_member,
    get_members_by_room, end_chat_room
)


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip


LOCAL_IP = get_local_ip()

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY
app.config['LOCAL_IP'] = LOCAL_IP
socketio = SocketIO(app, cors_allowed_origins='*')


def admin_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please log in first.')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


@app.route('/')
def index():
    if 'admin_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        flash('All fields are required.')
        return redirect(url_for('index'))

    if get_admin_by_email(email):
        flash('Email already registered.')
        return redirect(url_for('index'))

    admin_id = create_admin(name, email)
    session['admin_id'] = admin_id
    return redirect(url_for('dashboard'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'admin_id' in session:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        if not email:
            flash('Email is required.')
            return redirect(url_for('login'))

        admin = get_admin_by_email(email)
        if not admin:
            flash('No account found with this email.')
            return redirect(url_for('login'))

        session['admin_id'] = admin['admin_id']
        return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/dashboard')
@admin_login_required
def dashboard():
    admin_id = session['admin_id']
    rooms = get_rooms_by_admin(admin_id)
    room_data = []
    for room in rooms:
        room_members = get_members_by_room(room['chat_id'])
        room_data.append({**room, 'member_count': len(room_members), 'members': room_members})
    return render_template('admin_dashboard.html', rooms=room_data, local_ip=LOCAL_IP)


@app.route('/room/create', methods=['POST'])
@admin_login_required
def create_room():
    title = request.form.get('title', '').strip()
    if not title:
        flash('Room title is required.')
        return redirect(url_for('dashboard'))

    admin_id = session['admin_id']
    create_chat_room(admin_id, title)
    flash('Chat room created!')
    return redirect(url_for('dashboard'))


@app.route('/join/<chat_id>', methods=['GET', 'POST'])
def join(chat_id):
    room = get_chat_room(chat_id)
    if not room or not room['is_active']:
        flash('This chat room does not exist or has been closed.')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        dept_id = request.form.get('dept_id', '').strip()
        roll_number = request.form.get('roll_number', '').strip()

        if not name or not dept_id or not roll_number:
            flash('All fields are required.')
            return render_template('join.html', chat_id=chat_id, room=room)

        member_id = add_member(chat_id, name, dept_id, roll_number)
        session['member_id'] = member_id
        session['member_info'] = {
            'name': name,
            'dept_id': dept_id,
            'roll_number': roll_number,
        }
        session['chat_id'] = chat_id
        return redirect(url_for('chat', chat_id=chat_id))

    return render_template('join.html', chat_id=chat_id, room=room)


@app.route('/chat/<chat_id>')
def chat(chat_id):
    room = get_chat_room(chat_id)
    if not room:
        flash('Chat room not found.')
        return redirect(url_for('index'))

    admin_id = session.get('admin_id')
    member_info = session.get('member_info')
    member_chat_id = session.get('chat_id')

    is_admin = admin_id and room['admin_id'] == admin_id
    is_member = member_info and member_chat_id == chat_id

    if not is_admin and not is_member:
        flash('You must join this room first.')
        return redirect(url_for('join', chat_id=chat_id))

    if is_admin:
        role = 'admin'
        sender_label = 'Admin'
    else:
        role = 'member'
        sender_label = member_info['dept_id']

    members = get_members_by_room(chat_id) if is_admin else None

    return render_template(
        'chat.html',
        chat_id=chat_id,
        room=room,
        role=role,
        sender_label=sender_label,
        members=members,
        is_admin=is_admin,
    )


@socketio.on('join')
def on_join(data):
    chat_id = data['chat_id']
    join_room(chat_id)
    print(f"[{chat_id}] {data.get('sender_label', 'Unknown')} joined")


@socketio.on('message')
def handle_message(data):
    chat_id = data['chat_id']
    msg = data['message']
    sender_label = data['sender_label']
    send({'message': msg, 'sender_label': sender_label}, to=chat_id)


@socketio.on('end_chat')
def on_end_chat(data):
    chat_id = data['chat_id']
    end_chat_room(chat_id)
    send({'type': 'end_chat', 'message': 'This chat has been ended by the admin.'}, to=chat_id)
    print(f"[{chat_id}] Chat ended by admin")


if __name__ == '__main__':
    print(f"\n  Server running at: http://{LOCAL_IP}:5000")
    print(f"  Admin panel:       http://{LOCAL_IP}:5000/dashboard\n")
    socketio.run(app, host='0.0.0.0', debug=True)
