"""Checks independent of the learner's implementation."""
import multiprocessing as mp
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import counterexamples
import replay_mail
import io
from contextlib import redirect_stdout
import desk
import evidence
import shadow
from grade import P, B, snapshot


def submit(file, barrier, results):
    with closing(desk.connect(file)) as db:
        barrier.wait(timeout=15)
        results.put(desk.issue(db,B,P,allowed=True))


class Contract(unittest.TestCase):
    def test_replay(self):
        with redirect_stdout(io.StringIO()):
            raw,routed=replay_mail.replay()
        self.assertEqual((raw['exact'],raw['wrong_proposal'],raw['invalid']),(1,5,2))
        self.assertEqual((routed['exact'],routed['abstain'],routed['missed']),(5,2,1))
        self.assertEqual(replay_mail.route("M8 và Z4",lambda _: self.fail(),{'M8','Z4'}),{})
        self.assertEqual(replay_mail.route("M8",lambda _:dict(P,sku='Z4'),{'M8','Z4'}),{})

    def test_generator_rejects_frozen_known_price(self):
        class Frozen:
            @staticmethod
            def price(db, org, fields, day):
                bid = desk.price(db, org, fields, day)
                if bid and fields[0] == 'Z4':
                    return bid[0], 354
                return bid
        self.assertEqual(16, len(counterexamples.exercise(Frozen, 73)))

    def test_two_processes(self):
        ctx=mp.get_context('spawn')
        sync, results=ctx.Barrier(2),ctx.Queue()
        with TemporaryDirectory() as d:
            file=Path(d)/'test.db'
            with closing(desk.connect(file)) as db:
                desk.setup(db)
                workers=[ctx.Process(target=submit,args=(file,sync,results)) for _ in range(2)]
                try:
                    for worker in workers:
                        worker.start()
                    self.assertEqual(sorted(results.get(timeout=20) for _ in workers),['created','replay'])
                    for worker in workers:
                        worker.join(timeout=5)
                        self.assertEqual(worker.exitcode,0)
                    self.assertEqual(snapshot(db),([(*B,'S3',5400000)],[('sen','Q17','pending')]))
                finally:
                    for worker in workers:
                        if worker.is_alive():
                            worker.terminate()
                            worker.join()
                    results.close()

    def test_deny_even_replay(self):
        with closing(desk.connect()) as db:
            desk.setup(db)
            self.assertEqual('denied',desk.issue(db,B,P))
            self.assertEqual('created',desk.issue(db,B,P,allowed=True))
            for value in (False,None,1,'true'):
                self.assertEqual('denied',desk.issue(db,B,P,allowed=value))

    def test_sources(self):
        expected=[row[-1] for row in evidence.CASES]
        data=evidence.experiment()
        self.assertEqual(data['join'],expected)
        self.assertEqual(data['words'][0],'S1')
        self.assertIsNone(evidence.experiment({})['join'][0])
        self.assertEqual(evidence.experiment({'S3':('mai','M8')})['join'][0],None)

    def test_shadow(self):
        rows=shadow.load()
        report=shadow.score(rows)
        self.assertEqual(report['alerts'],['critical','latency','rework'])
        self.assertEqual(report['saved'],45)
        self.assertEqual(report['decision'],'HOLD')
        self.assertEqual(shadow.score(rows[:8])['decision'],'REVIEW_FOR_PILOT')
        with self.assertRaises(ValueError):
            shadow.score(rows+rows)
        self.assertIsNone(shadow.score([rows[10]])['cost_per_success'])

