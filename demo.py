"""Ask the real client and the fake the same questions. Run: python3 demo.py"""
import fakes
import shop
from same_answers import compare, table

CASES = [
    ("tea is there", lambda c: c.stock("tea")),
    ("unknown name", lambda c: c.stock("milk")),
    ("server broken", lambda c: c.stock("tea")),
    ("server slow", lambda c: c.stock("tea")),
    ("answer garbled", lambda c: c.stock("tea")),
]
MODE = {"server broken": "broken", "server slow": "slow", "answer garbled": "garbled"}


def main():
    server, address = shop.start_server()
    try:
        real = lambda case: shop.ShopClient(address + ("/" + MODE[case] if case in MODE else ""))
        print("THE FIRST FAKE")
        print(table(compare(real, lambda case: fakes.FirstFake(MODE.get(case, "")), CASES)))
        print("\nTHE FAKE AFTER THE COMPARISON")
        print(table(compare(real, lambda case: fakes.CheckedFake(MODE.get(case, "")), CASES)))
        client = real("server broken")
        print("\nWHY IT MATTERS: 12 packs of tea are on the shelf, the server is broken for a moment")
        print(f"  with the real client the program orders {shop.order_more(client, 'tea')} more, and raises nothing")
        print(f"  the only trace is in the log of the library: {client.log}")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
