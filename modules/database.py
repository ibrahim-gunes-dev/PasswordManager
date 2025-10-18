"""
Database operations - User and password management
"""
import sqlite3
import hashlib
from modules import config
from modules.encryption import encryptor

def create_user_account(username, password):
    """Create new user account with encrypted database"""
    conn = sqlite3.connect(f"{username}.db")
    cursor = conn.cursor()
    
    # Create table name based on password hash
    table_name = "tbl_" + hashlib.sha256(password.encode()).hexdigest()[:20]
    
    cursor.execute(f'''CREATE TABLE IF NOT EXISTS "{table_name}"
                   (site_name TEXT NOT NULL,
                    username TEXT NOT NULL,
                    password TEXT NOT NULL,
                    UNIQUE(site_name, username))''')
    conn.commit()
    conn.close()

def login_user(username, password):
    """Authenticate user login"""
    try:
        conn = sqlite3.connect(f"{username}.db")
        cursor = conn.cursor()
        
        expected_table = "tbl_" + hashlib.sha256(password.encode()).hexdigest()[:20]
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (expected_table,))
        table_exists = cursor.fetchone()
        
        conn.close()
        return table_exists is not None
    except:
        return False

def add_password(site_name, username, password):
    """Add new password entry for current user"""
    current_user, table_hash = config.get_current_user()
    
    if current_user is None or table_hash is None:
        print("Error: You must login first!")
        return False
        
    try:
        conn = sqlite3.connect(f"{current_user}.db")
        cursor = conn.cursor()
        
        # Encrypt username and password
        encrypted_username = encryptor.encrypt(username)
        encrypted_password = encryptor.encrypt(password)
        
        if encrypted_username is None or encrypted_password is None:
            print("Error: Encryption failed!")
            return False
            
        # Insert into database
        cursor.execute(f'''
            INSERT INTO "{table_hash}" (site_name, username, password)
            VALUES (?, ?, ?)
        ''', (site_name, encrypted_username, encrypted_password))
        
        conn.commit()
        conn.close()
        print("Password successfully added!")
        return True
        
    except sqlite3.IntegrityError:
        print("Error: This site and username combination already exists!")
        return False

def get_all_sites():
    """Get all site names for current user"""
    current_user, table_hash = config.get_current_user()
    
    if current_user is None or table_hash is None:
        print("Error: You must login first!")
        return []
        
    conn = sqlite3.connect(f"{current_user}.db")
    cursor = conn.cursor()
    
    cursor.execute(f'SELECT site_name FROM "{table_hash}" ORDER BY site_name')
    sites = [row[0] for row in cursor.fetchall()]
    
    conn.close()
    return sites

def show_site_details(site_name):
    """Get decrypted site details for current user"""
    current_user, table_hash = config.get_current_user()
    
    if current_user is None or table_hash is None:
        print("Error: You must login first!")
        return []
        
    try:
        conn = sqlite3.connect(f"{current_user}.db")
        cursor = conn.cursor()
        
        cursor.execute(f'''
            SELECT site_name, username, password 
            FROM "{table_hash}"
            WHERE site_name = ? 
            ORDER BY username
        ''', (site_name,))
        
        records = cursor.fetchall()
        decrypted_records = []
        
        for site, username, password in records:
            decrypted_username = encryptor.decrypt(username)
            decrypted_password = encryptor.decrypt(password)
            
            if decrypted_username and decrypted_password:
                decrypted_records.append((site, decrypted_username, decrypted_password))
            else:
                print(f"Error: Could not decrypt data for {site}!")
                
        conn.close()
        return decrypted_records
        
    except Exception as e:
        print(f"Error: {e}")
        return []

def delete_site(site_name):
    """Delete site record for current user"""
    current_user, table_hash = config.get_current_user()
    
    if current_user is None or table_hash is None:
        print("Error: You must login first!")
        return False
        
    conn = sqlite3.connect(f"{current_user}.db")
    cursor = conn.cursor()
    
    cursor.execute(f'DELETE FROM "{table_hash}" WHERE site_name = ?', (site_name,))
    conn.commit()
    conn.close()
    
    print("Record successfully deleted.")
    return True