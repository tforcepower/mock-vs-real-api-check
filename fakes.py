"""Two fakes of the shop client: the one that people write first, and one that was held against the real client."""
import json

ROWS = {"tea": [{"name": "tea", "left": 12}], "coffee": [{"name": "coffee", "left": 3}]}


class FirstFake:
    """It knows good answers, and it raises an error for everything else. That is kinder than the real client."""

    def __init__(self, mode=""):
        self.mode = mode

    def stock(self, name):
        if self.mode:
            raise ConnectionError(self.mode)
        return ROWS.get(name, [])


class CheckedFake(FirstFake):
    """The same after the comparison: each kind of trouble looks as it does in the real client."""

    def stock(self, name):
        if self.mode == "broken":
            return []                                       # the real client gives an empty list
        if self.mode == "slow":
            raise TimeoutError("timed out")
        if self.mode == "garbled":
            raise json.JSONDecodeError("cut off", "", 0)
        return ROWS.get(name, [])
