from models.user import User


def format_name(user: User) -> str:
    return user.name.upper()
