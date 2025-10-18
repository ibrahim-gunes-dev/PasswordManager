"""
Main application GUI - Password manager main screen
"""
import customtkinter as ctk
from modules import database
from modules.encryption import generate_password

class PasswordManagerApp:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.geometry("500x400")
        self.app.title("Password Manager")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.added_passwords = []
        self.create_widgets()
        self.app.mainloop()

    def open_add_password_window(self):
        """Open window for adding new passwords"""
        if hasattr(self, 'add_window') and self.add_window.winfo_exists():
            self.add_window.lift()
            self.add_window.focus_force()
            return

        self.add_window = ctk.CTkToplevel(self.app)
        self.add_window.geometry("300x300")
        self.add_window.title("Add New Password")
        self.add_window.configure(fg_color="#2b2b2b")

        self.add_window.transient(self.app)
        self.add_window.grab_set()
        self.add_window.resizable(False, False)

        # Center the window
        self.app.update_idletasks()
        x = self.app.winfo_x() + (self.app.winfo_width() - 300) // 2
        y = self.app.winfo_y() + (self.app.winfo_height() - 300) // 2
        self.add_window.geometry(f"+{x}+{y}")

        self.add_window.protocol("WM_DELETE_WINDOW", self.on_toplevel_close)

        # Create widgets for add password window
        self.title_label = ctk.CTkLabel(
            self.add_window,
            text="➕ ADD NEW PASSWORD",
            font=("Arial", 14, "bold"),
            text_color="#4FC3F7"
        )
        self.title_label.pack(pady=15)

        self.site_entry = ctk.CTkEntry(self.add_window, placeholder_text="Site name...", width=200)
        self.site_entry.pack(pady=8)
        self.site_entry.focus()
        
        self.username_entry = ctk.CTkEntry(self.add_window, placeholder_text="Username...", width=200)
        self.username_entry.pack(pady=8)

        self.password_entry = ctk.CTkEntry(self.add_window, placeholder_text="Password...", width=200)
        self.password_entry.pack(pady=8)

        self.regenerate_button = ctk.CTkButton(
            self.add_window, 
            text="Generate Password", 
            command=self.generate_random_password
        )
        self.regenerate_button.pack(padx=10, pady=2)

        save_button = ctk.CTkButton(
            self.add_window,
            text="Save",
            command=lambda: self.add_new_password(
                self.site_entry.get(), 
                self.username_entry.get(), 
                self.password_entry.get()
            ),
            fg_color="#4CAF50"
        )
        save_button.pack(pady=15)

    def on_toplevel_close(self):
        """Handle top-level window close event"""
        if hasattr(self, 'add_window') and self.add_window.winfo_exists():
            self.add_window.grab_release()
            self.add_window.destroy()
        self.app.focus_force()

    def add_new_password(self, site, username, password):
        """Add new password entry to database"""
        if site and username and password:
            if database.add_password(site, username, password):
                print("Password added successfully!")

                if hasattr(self, 'add_window') and self.add_window.winfo_exists():
                    self.add_window.destroy()

                self.refresh_main_window()
                return True
        return False

    def delete_site_record(self, site_name):
        """Delete site record from database"""
        if database.delete_site(site_name):
            if hasattr(self, 'details_window') and self.details_window.winfo_exists():
                self.details_window.destroy()

            self.refresh_main_window()
            return True
        return False

    def generate_random_password(self):
        """Generate random strong password"""
        new_password = generate_password()
        self.password_entry.delete(0, 'end')
        self.password_entry.insert(0, new_password)
        return new_password

    def refresh_main_window(self):
        """Refresh the main application window"""
        # Clear existing site list
        for widget in self.sites_list_frame.winfo_children():
            widget.destroy()

        # Reload sites from database
        sites = database.get_all_sites()
        for index, site_name in enumerate(sites):
            self.create_site_list_item(site_name, index)

    def show_site_details(self, site_name):
        """Display detailed information for a specific site"""
        if not site_name:
            return

        self.details_window = ctk.CTkToplevel(self.app)
        self.details_window.title(f"{site_name} - Details")
        self.details_window.geometry("400x400")
        self.details_window.configure(fg_color="#2b2b2b")
        self.details_window.transient(self.app)
        self.details_window.grab_set()

        # Get site records from database
        self.records = database.show_site_details(site_name)

        self.title_label = ctk.CTkLabel(
            self.details_window,
            text=f"🌐 {site_name} - Details",
            font=("Arial", 16, "bold"),
            text_color="#4FC3F7"
        )
        self.title_label.pack(pady=15)

        # Create scrollable frame for records
        scroll_frame = ctk.CTkScrollableFrame(self.details_window, fg_color="#1e1e1e")
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Display each record
        for i, (site, username, password) in enumerate(self.records):
            record_frame = ctk.CTkFrame(scroll_frame, fg_color="#1e1e1e")
            record_frame.pack(fill="x", pady=5)

            username_label = ctk.CTkLabel(
                record_frame,
                text=f"Username: {username}",
                font=("Arial", 12)
            )
            username_label.pack(anchor="w", padx=10, pady=2)

            password_label = ctk.CTkLabel(
                record_frame,
                text=f"Password: {password}",
                font=("Arial", 12)
            )
            password_label.pack(anchor="w", padx=10, pady=2)

        # Delete button
        delete_button_frame = ctk.CTkFrame(self.details_window, fg_color="#2b2b2b")
        delete_button_frame.pack(fill="x", padx=20, pady=10)

        delete_button = ctk.CTkButton(
            delete_button_frame,
            text="🗑️ Delete Site",
            command=lambda: self.delete_site_record(site_name),
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        )
        delete_button.pack(pady=10)

    def create_site_list_item(self, site_name, index):
        """Create site list item in the main interface"""
        item_frame = ctk.CTkFrame(
            self.sites_list_frame,
            height=50,
            fg_color="#1e1e1e",
            border_width=1,
            border_color="#404040"
        )
        item_frame.pack(fill="x", pady=2, padx=5)

        site_btn = ctk.CTkButton(
            item_frame,
            text=f" {site_name}",
            cursor="hand2",
            width=140,
            height=35,
            fg_color="transparent",
            hover_color="#2b2b2b",
            text_color="#4FC3F7",
            font=("Arial", 11, "bold"),
            command=lambda s=site_name: self.show_site_details(s)
        )
        site_btn.pack(side="left", padx=8, pady=7)

    def create_widgets(self):
        """Create main application widgets"""
        # Main title
        self.main_title = ctk.CTkLabel(
            self.app,
            text="🔐 PASSWORD MANAGER",
            font=("Arial", 18, "bold"),
            text_color="#4FC3F7"
        )
        self.main_title.pack(pady=15)

        # Main container
        self.main_container = ctk.CTkFrame(self.app, fg_color="#2b2b2b")
        self.main_container.pack(fill="both", expand=True, padx=15, pady=10)

        # Display area for sites
        self.display_area = ctk.CTkFrame(
            self.main_container,
            fg_color="#1e1e1e",
            corner_radius=10
        )
        self.display_area.pack(side="left", fill="both", expand=True, padx=(0, 8))

        # Scrollable sites list
        self.sites_list_frame = ctk.CTkScrollableFrame(
            self.display_area,
            fg_color="#1e1e1e"
        )
        self.sites_list_frame.pack(fill="both", expand=True, padx=12, pady=12)

        # Buttons panel
        self.buttons_panel = ctk.CTkFrame(
            self.main_container,
            fg_color="#1e1e1e",
            width=140,
            corner_radius=10
        )
        self.buttons_panel.pack(side="right", fill="y", padx=(8, 0))

        # Add password button
        self.add_password_button = ctk.CTkButton(
            self.buttons_panel,
            text="➕ Add New Password",
            command=self.open_add_password_window,
            fg_color="#4CAF50",
            hover_color="#45a049",
            text_color="white",
            font=("Arial", 12, "bold")
        )
        self.add_password_button.pack(pady=20, padx=10)

        # Load existing sites
        sites = database.get_all_sites()
        for index, site_name in enumerate(sites):
            self.create_site_list_item(site_name, index)