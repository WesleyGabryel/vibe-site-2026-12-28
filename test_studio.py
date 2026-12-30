import unittest
from unittest.mock import patch
from datetime import date
from pathlib import Path
import studio as s

class Test(unittest.TestCase):
    def setUp(self):
        self.history=[dict(topic=n,stats={},post=str(i)) for i,n in enumerate(s.NICHES)]
        self.targets={p:dict(id=p,profileId='one') for p in s.NETWORKS}

    def test_ten(self):
        for i,n in enumerate(s.NICHES):
            self.assertEqual(s.choose(self.history[:i])[0],n)

    def test_winner(self):
        for e in self.history: e['stats']['instagram']=1
        self.history[4]['stats']['instagram']=9
        self.assertEqual(s.choose(self.history)[0],s.NICHES[4])

    def test_rotation(self):
        self.assertEqual(s.choose(self.history)[0],s.NICHES[0])

    @patch('studio.api')
    def test_window(self,api):
        api.return_value={'data':[dict(postId=str(i),platform='instagram',accountId='instagram',
            publishedAt=f'2026-12-{d}T12:00:00Z',metrics=dict(views=100)) for i,d in enumerate([20,26,28])]}
        s.sync(self.history,self.targets,date(2026,12,29))
        self.assertEqual([bool(e['stats']) for e in self.history[:3]],[False,True,False])

    @patch('studio.api')
    def test_ambiguous(self,api):
        api.return_value={'data':[dict(platform=p,id=p,profileId='one',username='girosoltooficial') for p in (*s.NETWORKS,'instagram')]}
        with self.assertRaises(ValueError): s.accounts()

    @patch('studio.api')
    def test_instagram_only(self,api):
        api.return_value={'data':[dict(platform='instagram',id='ig',profileId='one',username='GiroSoltoOficial'),
                                 dict(platform='tiktok',id='personal',profileId='one',username='outraconta')]}
        self.assertEqual(list(s.accounts()),['instagram'])

    @patch('studio.urlopen')
    @patch('studio.api')
    def test_delivery(self,api,url):
        for mode in ['revisao','publicar']:
            api.side_effect=[dict(id='u',uploadUrl='https://example.org/u'),
                             dict(status='completed',url='https://example.org/v'),dict(id='ok')]
            s.deliver(Path(__file__),self.targets,'Teste',mode,'2026-12-29')
            body=api.call_args.args[1]
            self.assertEqual([d['platform'] for d in body['platforms']],['instagram','tiktok'])
            self.assertTrue(body['platforms'][1]['platformOptions']['draft'])
            self.assertEqual('publishNow' in body,mode=='publicar')
            self.assertEqual('isDraft' in body,mode=='revisao')
