import bcrypt

def hash_password(password: str) -> str:
    """
    Hashes a plain text password using bcrypt.
    
    Args:
        password (str): The plain text password.
        
    Returns:
        str: The hashed password string (decoded to utf-8).
    """
    # bcrypt.hashpw requires bytes, so encode the password
    # gensalt() generates a random salt
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifies a plain text password against a stored hash.
    
    Args:
        plain_password (str): The password to check.
        hashed_password (str): The stored hash.
        
    Returns:
        bool: True if password matches, False otherwise.
    """
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
