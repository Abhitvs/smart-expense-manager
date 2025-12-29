"""
Temporary simple models that work without MongoDB for immediate testing
"""

class TempUser:
    """Temporary user class for testing without MongoDB"""
    
    def __init__(self, username, email, password_hash="", first_name="", last_name=""):
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.first_name = first_name
        self.last_name = last_name
        self.is_active = True
        self.is_authenticated = True
        self.id = f"temp_{username}"
        
    def check_password(self, password):
        # Simple password check for testing
        return password == "test123" or password == "admin"
    
    def set_password(self, password):
        self.password_hash = f"hash_{password}"
    
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username
    
    def save(self):
        # Store in simple dict for testing
        temp_users[self.username] = self
        temp_users[self.email] = self


# Temporary storage for testing
temp_users = {
    "admin": TempUser("admin", "admin@example.com", "hash_admin", "Admin", "User"),
    "test": TempUser("test", "test@example.com", "hash_test123", "Test", "User"),
}


def get_temp_user(username_or_email):
    """Get temporary user for testing"""
    return temp_users.get(username_or_email)


def create_temp_user(username, email, password, first_name="", last_name=""):
    """Create temporary user for testing"""
    user = TempUser(username, email, first_name=first_name, last_name=last_name)
    user.set_password(password)
    user.save()
    return user