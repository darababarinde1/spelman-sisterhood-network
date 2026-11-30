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

    def test_profile_and_availability(self):
        profile=self.client.post("/alumnae",json={"name":"Sample Alumna C"})
        self.assertEqual(profile.status_code,201)
        aid=profile.get_json()["id"]
        self.assertEqual(self.client.post(f"/alumnae/{aid}/slots",json={"time":"Friday 2 PM ET"}).status_code,201)
        self.assertEqual(self.client.post(f"/alumnae/{aid}/slots",json={"time":"Friday 2 PM ET"}).status_code,409)
        self.assertTrue(any(r["name"]=="Sample Alumna C" for r in self.client.get("/alumnae").get_json()))

    def test_public_demo_isolation(self):
        app=create_app(Path(self.temp.name)/"public.db",public_demo=True)
        first,second=app.test_client(),app.test_client()
        result=first.post("/requests",json={"student":"Sample Student A","question":"What skills should I build?","slot_id":1})
        self.assertEqual(result.status_code,201)
        self.assertEqual(second.get("/requests").get_json(),[])
        self.assertEqual(first.post("/requests",json={"student":"personal data","question":"What skills should I build?","slot_id":1}).status_code,400)
        self.assertEqual(first.post("/reset").status_code,200)
        self.assertEqual(first.get("/requests").get_json(),[])

    def test_original_sample_profiles_and_photos(self):
        app=create_app(Path(self.temp.name)/"public.db",public_demo=True)
        client=app.test_client()
        self.assertEqual(len(client.get("/profiles").get_json()),7)
        self.assertEqual(client.post("/alumnae",json={"name":"Sample Alumna C"}).status_code,201)
        self.assertEqual(len(client.get("/profiles").get_json()),8)
        with client.get("/photos/hero.jpg") as result:
            self.assertEqual(result.status_code,200)
            self.assertEqual(result.content_type,"image/jpeg")

    def test_demo_authentication_and_account_isolation(self):
        app=create_app(Path(self.temp.name)/"public.db",public_demo=True,require_auth=True)
        first,second=app.test_client(),app.test_client()
        self.assertEqual(first.get("/profiles").status_code,401)
        self.assertEqual(first.post("/auth/register",json={"username":"demo_test_a","password":"short"}).status_code,400)
        credentials={"username":"demo_test_a","password":"fictional-test-password"}
        self.assertEqual(first.post("/auth/register",json=credentials).status_code,201)
        self.assertEqual(first.get("/auth/status").get_json()["username"],"demo_test_a")
        self.assertEqual(first.post("/requests",json={"student":"Sample Student A","question":"What skills should I build?","slot_id":1}).status_code,201)
        self.assertEqual(first.post("/auth/logout",json={}).status_code,200)
        self.assertEqual(first.get("/requests").status_code,401)
        self.assertEqual(first.post("/auth/login",json={**credentials,"password":"wrong-password"}).status_code,401)
        self.assertEqual(first.post("/auth/login",json=credentials).status_code,200)
        self.assertEqual(len(first.get("/requests").get_json()),1)
        self.assertEqual(second.post("/auth/register",json={"username":"demo_test_b","password":"another-test-password"}).status_code,201)
        self.assertEqual(second.get("/requests").get_json(),[])
        self.assertEqual(first.post("/reset",json={}).status_code,200)
        self.assertEqual(first.get("/auth/status").get_json()["username"],"demo_test_a")
        self.assertEqual(first.get("/requests").get_json(),[])

if __name__=="__main__":
    unittest.main()
