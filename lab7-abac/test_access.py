import unittest

from access import connect, perform, visible


class AccessTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)

    def rows(self, person):
        return visible(self.db, person)[1]

    def test_manager_all_districts_read_only(self):
        self.assertEqual(set(self.rows(1)), {101,102,103,104,105})
        self.assertFalse(any(actions for _, actions in self.rows(1).values()))
        with self.assertRaises(PermissionError):
            perform(self.db, 1, 101, 2)

    def test_workflow(self):
        self.assertEqual(set(self.rows(2)), {101,102,103})
        self.assertEqual(set(self.rows(3)), {103,107})
        self.assertEqual(perform(self.db, 2, 101, 2), "В работе")
        self.assertEqual(perform(self.db, 2, 101, 3), "Выполнена")
        self.assertIn(101, self.rows(3))
        self.assertEqual(perform(self.db, 3, 101, 4), "Подтверждена")
        self.assertNotIn(101, self.rows(3))
        self.assertEqual(self.rows(2)[101][1], {})

    def test_forbidden_direct_calls(self):
        for args in [(2,106,2), (2,104,4), (2,101,3), (2,103,4), (3,101,4),
                     (3,104,4), (3,107,2), (2,101,1), (2,999,2), (99,101,2)]:
            with self.subTest(args=args), self.assertRaises(PermissionError):
                perform(self.db, *args)

    def test_department_change_revokes_stale_action(self):
        self.assertIn(2, self.rows(2)[101][1])
        with self.db:
            self.db.execute("UPDATE employees SET department_id=2 WHERE id=2")
        with self.assertRaises(PermissionError):
            perform(self.db, 2, 101, 2)
        self.assertEqual(set(self.rows(2)), {106,107,108})
        with self.db:
            self.db.execute("UPDATE employees SET district_id=2 WHERE id=2")
        self.assertEqual(set(self.rows(2)), {109,110})

    def test_missing_attribute_denies(self):
        with self.db:
            self.db.execute("UPDATE employees SET district_id=NULL WHERE id=2")
        self.assertEqual(self.rows(2), {})

    def test_configurable_rules_and_new_role(self):
        with self.db:
            self.db.execute("UPDATE policies SET enabled=0 WHERE action_id=2")
        self.assertEqual(self.rows(2)[101][1], {})
        with self.assertRaises(PermissionError):
            perform(self.db, 2, 101, 2)
        with self.db:
            self.db.execute("INSERT INTO roles VALUES (4,'Наблюдатель')")
            self.db.execute("UPDATE employees SET role_id=4 WHERE id=2")
        self.assertEqual(self.rows(2), {})
        with self.db:
            self.db.execute("INSERT INTO policies (role_id,action_id,criteria) VALUES (4,1,?)",
                            ('{"status":"Подтверждена"}',))
        self.assertEqual(set(self.rows(2)), {105})


if __name__ == "__main__":
    unittest.main()
