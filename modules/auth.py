"""
Authentication module - Login and registration operations
"""
import customtkinter
import hashlib
from modules import config, database

class LoginApp:
    def __init__(self):
        self.app = customtkinter.CTk()
        self.app.geometry("450x600")
        self.app.title("Password Manager - Login")
        customtkinter.set_appearance_mode("dark")
        customtkinter.set_default_color_theme("blue")
        self.create_widgets()
        self.app.mainloop()

    def perform_login(self):
        """Execute login process"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            print("Error: Username and password cannot be empty!")
            return

        if database.login_user(username, password):
            print("Login successful! Opening main application...")
            
            table_hash = "tbl_" + hashlib.sha256(password.encode()).hexdigest()[:20]
            config.set_current_user(username, table_hash)
            
            self.app.destroy()
            from modules.gui import PasswordManagerApp
            PasswordManagerApp()
        else:
            print("Error: Invalid username or password!")

    def toggle_password_visibility(self):
        """Toggle password visibility in entry field"""
        if self.password_entry.cget("show") == "*":
            self.password_entry.configure(show="")
            self.toggle_button.configure(text="Hide")
        else:
            self.password_entry.configure(show="*")
            self.toggle_button.configure(text="Show")

    def create_widgets(self):
        """Create login form widgets"""
        self.title_label = customtkinter.CTkLabel(
            self.app, 
            text="LOGIN", 
            text_color="#4FC3F7", 
            height=50, 
            width=100,
            font=("Arial", 25, "bold")
        )
        
        self.password_entry = customtkinter.CTkEntry(
            self.app,
            placeholder_text="Enter your password...",
            show="*",
            width=300,
            height=45,
            corner_radius=10
        )

        self.username_entry = customtkinter.CTkEntry(
            self.app,
            placeholder_text="Enter your username...",
            width=300,
            height=45,
            corner_radius=10
        )

        self.input_label = customtkinter.CTkLabel(
            self.app, 
            text="USERNAME / PASSWORD:", 
            text_color="#4FC3F7"
        )
        
        self.login_button = customtkinter.CTkButton(
            self.app, 
            text="Login", 
            command=self.perform_login, 
            corner_radius=10,
            height=40, 
            width=300, 
            fg_color="#4FC3F7"
        )
        
        self.toggle_button = customtkinter.CTkButton(
            self.app, 
            text="Show", 
            command=self.toggle_password_visibility, 
            width=50, 
            height=15,
            corner_radius=10, 
            fg_color="#4FC3F7"
        )

        self.register_link = customtkinter.CTkLabel(
            self.app,
            text="Don't have an account? Click here to register",
            text_color="green",
            cursor="hand2",
            font=("Arial", 15, "bold")
        )

        # Pack widgets
        self.title_label.pack(pady=(30, 10))
        self.input_label.pack(pady=(10, 10))
        self.username_entry.pack(pady=10)
        self.password_entry.pack(pady=10)
        self.toggle_button.pack(pady=5)
        self.login_button.pack(pady=(20, 10))
        self.register_link.pack(pady=10)
        self.register_link.bind("<Button-1>", lambda e: self.open_registration())

    def open_registration(self):
        """Open registration page and close login"""
        self.app.destroy()
        RegistrationApp()

class RegistrationApp:
    def __init__(self):
        self.app = customtkinter.CTk()
        self.app.geometry("450x600")
        self.app.title("Password Manager - Registration")
        customtkinter.set_appearance_mode("dark")
        customtkinter.set_default_color_theme("blue")
        self.create_widgets()
        self.app.mainloop()

    def perform_registration(self):
        """Execute registration process"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            print("Error: Username and password cannot be empty!")
            return

        if len(password) < 6:
            print("Error: Password must be at least 6 characters long!")
            return

        try:
            database.create_user_account(username, password)
            print("Registration successful! You can now login.")
            self.app.destroy()
            LoginApp()
        except Exception as e:
            print(f"Registration error: {e}")

    def toggle_password_visibility(self):
        """Toggle password visibility in entry field"""
        if self.password_entry.cget("show") == "*":
            self.password_entry.configure(show="")
            self.toggle_button.configure(text="Hide")
        else:
            self.password_entry.configure(show="*")
            self.toggle_button.configure(text="Show")

    def create_widgets(self):
        """Create registration form widgets"""
        self.title_label = customtkinter.CTkLabel(
            self.app, 
            text="REGISTER", 
            text_color="#4FC3F7", 
            font=("Arial", 25, "bold")
        )
        
        self.username_entry = customtkinter.CTkEntry(
            self.app,
            placeholder_text="Choose a username...",
            width=300,
            height=45,
            corner_radius=10
        )

        self.password_entry = customtkinter.CTkEntry(
            self.app,
            placeholder_text="Choose a password...",
            show="*",
            width=300,
            height=45,
            corner_radius=10
        )

        self.input_label = customtkinter.CTkLabel(
            self.app, 
            text="CREATE ACCOUNT:", 
            text_color="#4FC3F7"
        )
        
        self.register_button = customtkinter.CTkButton(
            self.app, 
            text="Register", 
            command=self.perform_registration, 
            corner_radius=10,
            height=40, 
            width=300, 
            fg_color="#4FC3F7"
        )
        
        self.toggle_button = customtkinter.CTkButton(
            self.app, 
            text="Show", 
            command=self.toggle_password_visibility, 
            width=50,
            corner_radius=10, 
            fg_color="#4FC3F7"
        )

        self.login_link = customtkinter.CTkLabel(
            self.app,
            text="Already have an account? Click here to login",
            text_color="green",
            cursor="hand2",
            font=("Arial", 15, "bold")
        )

        # Pack widgets
        self.title_label.pack(pady=(30, 10))
        self.input_label.pack(pady=(10, 10))
        self.username_entry.pack(pady=10)
        self.password_entry.pack(pady=10)
        self.toggle_button.pack(pady=5)
        self.register_button.pack(pady=(20, 10))
        self.login_link.pack(pady=10)
        self.login_link.bind("<Button-1>", lambda e: self.open_login())

    def open_login(self):
        """Open login page and close registration"""
        self.app.destroy()
        LoginApp()