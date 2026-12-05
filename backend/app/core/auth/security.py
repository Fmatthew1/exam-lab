import bcrypt

def hash_password(plain_password: str) -> str:
    """
    Hash a plain password with bcrypt + salt.
    Salt is generated fresh every time and stored INSIDE the hash itself,
    so, no need a separate salt column in our DB.
    """
    # 1. Convert password string -> bytes (bcrypt only works with bytes)
    password_bytes = plain_password.encode("utf-8")

    # 2. Generate salt - cost factor 12 is the normal default
    salt = bcrypt.gensalt(rounds=12)

    # 3. Hash password + salt together
    hashed_bytes = bcrypt.hashpw(password_bytes, salt)

    # 4. Convert back to string to store in DB
    return hashed_bytes.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Check if plain password matches the stored hash.
    bcrypt extracts the salt from the hashed_password itself,
    hashes the plain password with that same salt, and compares.
    """
    try:
        password_bytes = plain_password.encode("utf-8")
        hashed_bytes = hashed_password.encode("utf-8")
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except (ValueError, TypeError):
        # If hash is corrupted / wrong format, return False, don't crash
        return False
