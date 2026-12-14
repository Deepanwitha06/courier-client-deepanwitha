"""Explore HTTP status codes,headers and JSON using requests"""

import requests


def main():
    """Demonstrate basic HTTP get and POST requests"""

    # Excercise 1: check http status
    response = requests.get("https://httpbin.org/status/404", timeout=5)
    print("Exercise 1:HTTP status")
    print(response.status_code, response.ok)

    # Exercise 2: send a custom header
    response = requests.get(
        "https://httpbin.org/headers",
        headers={"X-Client": "courier-sdk/0.1"},
        timeout=5,
    )

    print("\nExercise 2:Custom header")
    print(response.json()["headers"]["X-Client"])

    # Exercise 3: Send json data using post
    response = requests.post(
        "https://httpbin.org/post", json={"awb": "AWB1"}, timeout=5
    )
    print("\nExercise 3:JSON POST")
    print(response.json()["json"])


if __name__ == "__main__":
    main()
