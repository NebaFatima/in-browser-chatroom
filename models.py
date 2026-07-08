from uuid import uuid4
from datetime import datetime


admins = {}
chat_rooms = {}
members = {}


def create_admin(name, email):
    admin_id = str(uuid4())
    admins[admin_id] = {
        'admin_id': admin_id,
        'name': name,
        'email': email,
        'created_at': datetime.now(),
    }
    return admin_id


def get_admin_by_email(email):
    for admin in admins.values():
        if admin['email'] == email:
            return admin
    return None


def create_chat_room(admin_id, title):
    chat_id = str(uuid4())
    chat_rooms[chat_id] = {
        'chat_id': chat_id,
        'admin_id': admin_id,
        'title': title,
        'is_active': True,
        'created_at': datetime.now(),
    }
    return chat_id


def get_rooms_by_admin(admin_id):
    return [r for r in chat_rooms.values() if r['admin_id'] == admin_id]


def get_chat_room(chat_id):
    return chat_rooms.get(chat_id)


def add_member(chat_id, name, dept_id, roll_number):
    member_id = str(uuid4())
    if chat_id not in members:
        members[chat_id] = []
    members[chat_id].append({
        'member_id': member_id,
        'name': name,
        'dept_id': dept_id,
        'roll_number': roll_number,
        'joined_at': datetime.now(),
    })
    return member_id


def get_members_by_room(chat_id):
    return members.get(chat_id, [])


def end_chat_room(chat_id):
    if chat_id in chat_rooms:
        chat_rooms[chat_id]['is_active'] = False
