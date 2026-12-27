# mock-vs-real-api-check

Is the fake in your tests kinder than the real thing? Ask both the same questions and compare the answers.

## The problem

Tests use a stand-in for the database, the payment service, the API. The stand-in answers as its author imagines the real one. When the real one is in trouble it often behaves in another way: it may give back an empty list, write a line into its own log, and raise nothing. All tests are green, and the program takes "the server is down" for "there is nothing".

I found this in a program of mine. The stand-in knew only one kind of trouble, a timeout. The real library answered an error with an empty list.

## See it happen

A small shop server runs on your computer for a moment, with its real client, a typical fake, and a program that orders new stock.

```
$ python3 demo.py
THE FIRST FAKE
CASE            THE REAL CLIENT                      THE FAKE                             
tea is there    gives [{'name': 'tea', 'left': 12}]  gives [{'name': 'tea', 'left': 12}]  same
unknown name    gives []                             gives []                             same
server broken   gives []                             raises ConnectionError               DIFFERENT
server slow     raises TimeoutError                  raises ConnectionError               DIFFERENT
answer garbled  raises JSONDecodeError               raises ConnectionError               DIFFERENT

THE FAKE AFTER THE COMPARISON
CASE            THE REAL CLIENT                      THE FAKE                             
tea is there    gives [{'name': 'tea', 'left': 12}]  gives [{'name': 'tea', 'left': 12}]  same
unknown name    gives []                             gives []                             same
server broken   gives []                             gives []                             same
server slow     raises TimeoutError                  raises TimeoutError                  same
answer garbled  raises JSONDecodeError               raises JSONDecodeError               same

WHY IT MATTERS: 12 packs of tea are on the shelf, the server is broken for a moment
  with the real client the program orders 10 more, and raises nothing
  the only trace is in the log of the library: ['server error 500']
```

## Use it for your own fake

```python
from same_answers import compare, table

CASES = [("normal", lambda c: c.stock("tea")), ("unknown name", lambda c: c.stock("milk")), ...]
rows = compare(real=make_real_client, fake=make_fake, cases=CASES)
print(table(rows))
assert all(equal for *_, equal in rows)
```

`real` and `fake` are functions that get the name of the case and give back a fresh client. For the real side use a test system, a local server as in `shop.py`, or recorded answers. Ask at least these five questions: a normal answer, nothing found, an error of the server, no answer in time, an answer that is cut off.

Keep the comparison as a test. It fails on the day on which the real library changes.

## Files

| File | What it is |
|---|---|
| `same_answers.py` | The comparison, less than 50 lines |
| `shop.py` | The server, its client and the program that uses it |
| `fakes.py` | The fake that people write first, and the one after the comparison |
| `demo.py`, `test_same_answers.py` | The table above, and the test to copy |

Python 3.10 or newer, no other packages. The server listens on `127.0.0.1` only. Tests: `python3 -m unittest`

## Limits

- It compares what comes back: the value, or the class of the exception. It does not compare speed, or what is written into a log.
- It finds a difference only in the cases that you ask for.

## Who wrote it

Thomas Lee, United Kingdom, with the help of AI tools. I build software with AI coding agents and write down what goes wrong on the way. Videos: YouTube, [@tomforce](https://www.youtube.com/@tomforce). More small tools from the same work: [github.com/tforcepower](https://github.com/tforcepower?tab=repositories).

MIT licence.
