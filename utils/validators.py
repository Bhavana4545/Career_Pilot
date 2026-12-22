import re

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$')

def validate_registration(full_name: str, email: str, password: str, confirm_password: str):
    """
    Validates user registration input fields.
    Returns (is_valid, error_message).
    """
    if not full_name or len(full_name.strip()) < 2:
        return False, "Full name must be at least 2 characters long."
    
    if len(full_name.strip()) > 100:
        return False, "Full name cannot exceed 100 characters."

    if not email or not EMAIL_REGEX.match(email.strip()):
        return False, "Please enter a valid email address (e.g., student@example.com)."

    if not password or len(password) < 6:
        return False, "Password must be at least 6 characters long."

    if password != confirm_password:
        return False, "Passwords do not match. Please re-enter both."

    return True, None


def validate_profile_data(data: dict):
    """
    Validates student profile fields.
    Returns (is_valid, error_message).
    """
    grad_year = data.get('graduation_year')
    if grad_year:
        try:
            year_int = int(grad_year)
            if year_int < 1970 or year_int > 2040:
                return False, "Graduation year must be between 1970 and 2040."
        except ValueError:
            return False, "Graduation year must be a valid number."

    if data.get('education_level') and len(data.get('education_level')) > 100:
        return False, "Education level text is too long."

    return True, None


def validate_job_data(data: dict):
    """
    Validates job creation/update inputs.
    Returns (is_valid, error_message).
    """
    if not data.get('title') or len(data['title'].strip()) < 3:
        return False, "Job title is required (minimum 3 characters)."
    if not data.get('company_name') or len(data['company_name'].strip()) < 2:
        return False, "Company name is required."
    if not data.get('description') or len(data['description'].strip()) < 10:
        return False, "Job description must be at least 10 characters."
    return True, None


def validate_career_data(data: dict):
    """
    Validates career path creation/update inputs.
    Returns (is_valid, error_message).
    """
    if not data.get('title') or len(data['title'].strip()) < 3:
        return False, "Career title is required (minimum 3 characters)."
    if not data.get('description') or len(data['description'].strip()) < 10:
        return False, "Career description must be at least 10 characters."
    return True, None
