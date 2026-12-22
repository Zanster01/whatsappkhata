import unittest
from whatsappkhata.parser import parse_chat,summarise,classify
class TestClassify(unittest.TestCase):
    def test_credit_item(self): self.assertEqual(classify("200 ka atta likh lena"),("credit",200.0,"atta"))
    def test_payment(self): self.assertEqual(classify("500 de diye")[:2],("payment",500.0))
    def test_promise_not_payment(self): self.assertEqual(classify("kal 500 de dunga")[0],"promise")
    def test_rupee_sign(self): self.assertEqual(classify("₹350 jama kar diye")[:2],("payment",350.0))
    def test_no_amount_unknown(self): self.assertEqual(classify("namaste bhaiya")[0],"unknown")
    def test_item_only_credit(self): self.assertEqual(classify("180 ka doodh"),("credit",180.0,"doodh"))
class TestChat(unittest.TestCase):
    def setUp(self):
        self.entries,self.unparsed=parse_chat(
          "20/12/26, 9:02 am - Ramesh Kumar: 200 ka atta likh lena\n"
          "21/12/26, 8:15 am - Ramesh Kumar: 500 de diye\n"
          "[22/12/26, 10:15:00 AM] Sunita Devi: 300 ka chawal likh lo\n"
          "22/12/26, 11:00 am - Amit Verma: dukaan kab khulegi?\n")
    def test_entries(self): self.assertEqual(len(self.entries),3)
    def test_unparsed_kept(self): self.assertEqual(len(self.unparsed),1)
    def test_balance(self):
        s={x["customer"]:x for x in summarise(self.entries)}
        self.assertEqual(s["Ramesh Kumar"]["balance"],-300.0)
        self.assertEqual(s["Sunita Devi"]["balance"],300.0)
    def test_promise_no_balance_effect(self):
        e,_=parse_chat("Ramesh: 100 ka dal likh lena\nRamesh: kal 100 de dunga")
        self.assertEqual(summarise(e)[0]["balance"],100.0)
        self.assertEqual(summarise(e)[0]["promises"],1)
    def test_multi_item(self):
            e,_=parse_chat("Amit: 120 ki cheeni aur 80 ka dal likh lena")
            self.assertEqual([x.amount for x in e],[120.0,80.0])
    if __name__=="__main__": unittest.main()
