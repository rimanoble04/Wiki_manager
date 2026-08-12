from utils.helpers import format_name
from models.user import User


def main() -> None:
    user = User(name="Ada")
    print(format_name(user))
