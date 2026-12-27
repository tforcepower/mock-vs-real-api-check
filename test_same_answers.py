import unittest

import demo
import fakes
import shop
from same_answers import answer, compare, table


class RealAndFake(unittest.TestCase):
    """Keep a test like this one beside your own fakes: it fails on the day on which the real client changes."""

    @classmethod
    def setUpClass(cls):
        cls.server, cls.address = shop.start_server()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def rows(self, fake):
        mode = demo.MODE
        real = lambda case: shop.ShopClient(self.address + ("/" + mode[case] if case in mode else ""))
        return compare(real, lambda case: fake(mode.get(case, "")), demo.CASES)

    def test_the_first_fake_is_wrong_in_three_cases(self):
        wrong = [name for name, _, _, equal in self.rows(fakes.FirstFake) if not equal]
        self.assertEqual(wrong, ["server broken", "server slow", "answer garbled"])

    def test_the_checked_fake_answers_like_the_real_client(self):
        self.assertTrue(all(equal for *_, equal in self.rows(fakes.CheckedFake)), table(self.rows(fakes.CheckedFake)))

    def test_the_program_orders_without_need_when_the_server_is_broken(self):
        self.assertEqual(shop.order_more(shop.ShopClient(self.address), "tea"), 0)
        self.assertEqual(shop.order_more(shop.ShopClient(self.address + "/broken"), "tea"), 10)


class Answer(unittest.TestCase):
    def test_value_and_exception(self):
        self.assertEqual(answer(3, lambda c: c + 1), ("gives", 4))
        self.assertEqual(answer(0, lambda c: 1 / c), ("raises", "ZeroDivisionError"))


if __name__ == "__main__":
    unittest.main()
