class UserEntity:
    def __init__(
        self,
        name: str,
        phone_number: str,
        password: str,
        role: str = "EMPL",
        id: int = None,
        username: str = None,
        email: str = None,
        must_change_password: bool = False,
    ):
        self.id = id
        self.username = username
        self.email = email
        self.name = name
        self.phone_number = phone_number
        self.password = password
        self.role = role
        self.must_change_password = must_change_password
