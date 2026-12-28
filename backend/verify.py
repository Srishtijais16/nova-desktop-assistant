"""Repeatable local checks; --groq additionally exercises three live planner requests."""
import argparse
import getpass
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from datetime import date
from pathlib import Path
from uuid import uuid4
from unittest.mock import patch

from . import main
from .agents import execute, groq_plan, local_plan
from .library import DOCUMENTS, ROOT

DAY = date(2026, 12, 28)
EXAMPLES = ("Schedule a project review tomorrow at 3 PM", "Find the IEEE paper", "Brief me for tomorrow")

class WorkspaceChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        db_path = patch.object(main, "DB", Path(self.temp.name)/"test.sqlite3")
        db_path.start()
        self.addCleanup(db_path.stop)
        with closing(main.connect()) as db:
            db.executescript(main.SCHEMA)

    def test_schedule_replay_and_briefing(self):
        body = main.Command(command=EXAMPLES[0],request_id=uuid4())
        first = main.run(body)
        self.assertEqual(main.run(body), first)
        self.assertEqual(first["events"][0]["time"], "15:00")
        main.run(main.Command(command=EXAMPLES[0],request_id=uuid4()))
        self.assertEqual(len(main.workspace()["events"]),1)
        brief = main.run(main.Command(command=EXAMPLES[2],request_id=uuid4()))
        self.assertEqual(brief["events"],first["events"])
        self.assertEqual(brief["documents"],["ieee-manuscript.pdf"])
        self.assertEqual([s["agent"] for s in brief["trace"]],["Coordinator","Calendar","Research"])

    def test_validation_and_lookup(self):
        with closing(main.connect()) as db:
            for text in ("Schedule a meeting", "Book a review tomorrow at 25:90", "Schedule a review 2027-02-30 at 15:00"):
                self.assertEqual(execute(db,local_plan(text,DAY),DAY)["events"],[])
            event=execute(db,local_plan(EXAMPLES[0],DAY),DAY)["events"][0]
            self.assertEqual((event["day"],event["time"]),("2026-12-29","15:00"))
        for doc in DOCUMENTS:
            self.assertTrue((ROOT/"research"/doc["path"]).is_file(),doc["id"])

def live_checks():
    if not os.getenv("GROQ_API_KEY"):
        os.environ["GROQ_API_KEY"]=getpass.getpass("Groq key (hidden, this process only): ")
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory=sqlite3.Row
        db.executescript(main.SCHEMA)
        for text,action in zip(EXAMPLES,("schedule","research","brief")):
            result=execute(db,groq_plan(text,DAY),DAY)
            assert result["action"]==action
            if action in ("schedule","brief"):
                assert [(e["day"],e["time"]) for e in result["events"]]==[("2026-12-29","15:00")]
            if action in ("research","brief"):
                assert "ieee-manuscript.pdf" in result["documents"]
            print("PASS Groq",action,flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--groq",action="store_true",help="Make three live requests after local checks")
    args=parser.parse_args()
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(WorkspaceChecks)
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
        raise SystemExit(1)
    if args.groq:
        live_checks()
