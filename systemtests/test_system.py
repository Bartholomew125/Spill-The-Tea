import time
import requests

from utils import IMAGE1, Account, URL

def test_frontend_up():
    response = requests.get(URL)
    assert response.status_code == 200

def test_register():
    response = requests.post(URL+"/register", data={
        "email": "test@test.com",
        "password": "012345678910"
    })
    assert response.status_code == 200

def test_login():
    response = requests.post(URL+"/login", data={
        "email": "test@test.com",
        "password": "012345678910",
        "remember_me": True
    })
    assert response.status_code == 200

def test_login_speed():
    times = []
    for _ in range(10):
        t0 = time.time()
        test_login()
        t1 = time.time()
        time_taken = t1-t0
        assert time_taken <= 5
        times.append(time_taken)
    print("Average login time:", sum(times)/len(times))
    print("Longest wait:", max(times))


def test_post_available_for_other_users():
    creator = Account.new_account()
    assert creator.login().status_code == 200
    visitor = Account.new_account()
    assert visitor.login().status_code == 200
    
    times = []
    for i in range(10):
        response = creator.upload(f"Earl Grey{i}", "Very good tea", IMAGE1)
        assert response.status_code == 200
        t0 = time.time()
        feed = visitor.get_feed()
        while not f"Earl Grey{i}" in feed.text and time.time()-t0 < 5:
            feed = visitor.get_feed()
        t1 = time.time()
        time_taken = t1-t0
        assert time_taken < 5
        times.append(time_taken)

    print("test_post_available_for_other_users")
    print("\tSlowest time:", max(times))
    print("\tAverage time:", sum(times)/len(times))

def test_session_is_kept_with_remember_me():
    user = Account.new_account()
    user.login()

    codes = []
    for i in range(100):
        response = user.get(URL+"/post")
        if len(response.history) > 0:
            codes.append(302)
        else:
            codes.append(200)
    
    assert codes.count(302) <= 1

def test_session_is_kept_without_remember_me():
    user = Account.new_account()
    user.login(remember_me=False)

    codes = []
    for i in range(100):
        response = user.get(URL+"/post")
        if len(response.history) > 0:
            codes.append(302)
        else:
            codes.append(200)
    
    assert codes.count(302) <= 1

def test_session_is_kept_multiple_with_remember_me():
    user = Account.new_account()
    user.login()

    codes = []
    for i in range(100):
        user.cookies.clear_session_cookies()
        response = user.get(URL+"/post")
        if len(response.history) > 0:
            codes.append(302)
        else:
            codes.append(200)
    
    assert codes.count(302) <= 1

def test_session_is_kept_multiple_without_remember_me():
    user = Account.new_account()
    user.login(remember_me=False)

    codes = []
    for i in range(100):
        user.cookies.clear_session_cookies()
        response = user.get(URL+"/post")
        if len(response.history) > 0:
            codes.append(302)
        else:
            codes.append(200)
    
    assert codes.count(200) == 0

def test_user_upvote_once():
    user = Account.new_account()
    user.login()
    user.upload("My Post", "", IMAGE1)

    response = user.get(URL+"/post/1")
    upvotes = int(response.text.split("id=\"upvote_number\">")[1].split("<")[0])
    assert f">{upvotes}<" in response.text
    response = user.post(URL+"/post/1/upvote")
    assert f">{upvotes+1}<" in response.text
    response = user.post(URL+"/post/1/upvote")
    assert f">{upvotes+2}<" not in response.text
    assert f">{upvotes+1}<" in response.text
