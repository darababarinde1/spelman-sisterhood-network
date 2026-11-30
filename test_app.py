import tempfile
import unittest
from pathlib import Path
from app import create_app

class BookingTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.client=create_app(Path(self.temp.name)/"test.db").test_client()
    def tearDown(self):
        self.temp.cleanup()
    def request(self,name):
        return self.client.post("/requests",json={"student":name,"question":"Career advice?","slot_id":1}).get_json()["id"]
    def test_directory(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertEqual(len(self.client.get("/alumnae").get_json()),2)
    def test_booking_conflict(self):
        first=self.request("Sample Student A")
        second=self.request("Sample Student B")
        self.assertEqual(self.client.patch(f"/requests/{first}/accept").status_code,200)
        self.assertEqual(self.client.patch(f"/requests/{second}/accept").status_code,409)
        self.assertEqual([r["status"] for r in self.client.get("/requests").get_json()],["declined","accepted"])
    def test_empty_question(self):
        self.assertEqual(self.client.post("/requests",json={"student":"Demo","question":"","slot_id":1}).status_code,400)

if __name__=="__main__":
    unittest.main()
