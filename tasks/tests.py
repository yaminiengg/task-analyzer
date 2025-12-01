from django.test import TestCase
from .scoring import compute_scores

class ScoringTests(TestCase):
    def test_basic_scoring(self):
        tasks = [
            {'id':'1','title':'A','due_date':'2030-01-01','estimated_hours':1,'importance':8,'dependencies':[]},
            {'id':'2','title':'B','due_date':'2020-01-01','estimated_hours':5,'importance':4,'dependencies':[]},
        ]
        out = compute_scores(tasks)
        self.assertTrue(len(out['items']) == 2)
