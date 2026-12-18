import os
import requests


URL = "http://localhost:5000"
IMAGE1 = "systemtests/test_images/test1.png"

global n_accounts
n_accounts = 0

def get_unique_name():
    global n_accounts
    name = f"user{n_accounts}"
    n_accounts = n_accounts + 1
    return name

class Account(requests.Session):

    def __init__(self, name: str, password: str = "012345678910") -> None:
        super().__init__()
        self.email = f"{name}@gmail.com"
        self.password = password
        self.register()

    @staticmethod
    def new_account() -> Account:
        return Account(get_unique_name())

    def register(self) -> requests.Response:
        response = self.post(URL+"/register", data={
            "email": self.email,
            "password": self.password
        })
        return response

    def login(self, remember_me: bool = True) -> requests.Response:
        data = {
            "email": self.email,
            "password": self.password,
        }
        if remember_me:
            data["remember_me"] = "true"

        return self.post(URL+"/login", data=data)

    def upload(self, title: str, desc: str, image: str) -> requests.Response:
        with open(image, "rb") as data:
            return self.post(URL+"/post", data={
                "title": title,
                "description": desc
            }, files={
                "images": (os.path.basename(image), data, image),
            })

    def get_feed(self) -> requests.Response:
        return self.post(URL+"/feed")
