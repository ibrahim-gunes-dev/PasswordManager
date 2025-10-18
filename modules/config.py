"""
Configuration module for session management
"""
_current_user = None
_current_password = None

def set_current_user(username, encrypted_password):
    global _current_user, _current_password
    _current_user = username
    _current_password = encrypted_password

def get_current_user():
    return _current_user, _current_password