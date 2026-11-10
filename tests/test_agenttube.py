# -*- coding: utf-8 -*-
"""
Tests unitaires pour AgentTube Studio & Authentification Payload
"""
import unittest
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from auth_engine import AuthEngine

class TestAgentTubeCore(unittest.TestCase):
    def setUp(self):
        self.test_db = os.path.join(BASE_DIR, "test_accounts.db")
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.auth = AuthEngine(self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_environment_initialization(self):
        self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "server.py")))
        self.assertTrue(os.path.exists(os.path.join(BASE_DIR, "index.html")))

    def test_creator_account_and_quota_payload(self):
        # 1. Register creator
        ok, res = self.auth.register("creator@shorts.ai", "CreatorPass2026", "ShortsMaster")
        self.assertTrue(ok)
        self.assertIn("token", res)
        self.assertEqual(res["user"]["email"], "creator@shorts.ai")

        # 2. Verify token payload
        ok_v, payload = self.auth.verify_token(res["token"])
        self.assertTrue(ok_v)
        self.assertEqual(payload["email"], "creator@shorts.ai")

        # 3. Deduct render credit
        ok_d, remaining = self.auth.deduct_credits(payload["sub"], amount=2)
        self.assertTrue(ok_d)
        self.assertEqual(remaining, 18)

if __name__ == '__main__':
    unittest.main()
