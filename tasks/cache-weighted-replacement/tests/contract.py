import unittest
from cachetools import FIFOCache, LRUCache, LFUCache, RRCache, TTLCache, TLRUCache, Cache
class Contract(unittest.TestCase):
 def test_net_weight(self):
  for cls in [FIFOCache,LRUCache,LFUCache,RRCache,Cache]:
   with self.subTest(cls=cls):
    c=cls(10,getsizeof=len); c['a']='aaa'; c['b']='bbbb'; c['a']='aaaaaa'; self.assertEqual(dict(c),{'a':'aaaaaa','b':'bbbb'}); self.assertEqual(c.currsize,10)
 def test_target_evicted(self):
  c=FIFOCache(10,getsizeof=len); c['a']='aaa'; c['b']='bbbbbbb'; c['a']='aaaaaa'; self.assertEqual(dict(c),{'a':'aaaaaa'}); self.assertEqual(c.currsize,6)
 def test_policy(self):
  c=LRUCache(12,getsizeof=len); c['a']='aaaa'; c['b']='bbbb'; c['c']='cccc'; c['a']; c['a']='aaaaaa'; self.assertEqual(set(c),{'a','c'}); self.assertEqual(c.currsize,10)
 def test_timed(self):
  for c in [TTLCache(10,5,timer=lambda:0,getsizeof=len),TLRUCache(10,lambda k,v,t:t+5,timer=lambda:0,getsizeof=len)]:
   c['a']='aaa'; c['b']='bbbb'; c['a']='aaaaaa'; self.assertEqual(set(c),{'a','b'}); self.assertEqual(c.currsize,10); self.assertEqual(dict(c.expire(5)),{'a':'aaaaaa','b':'bbbb'}); self.assertEqual(c.currsize,0)
 def test_oversized(self):
  c=LRUCache(5,getsizeof=len); c['a']='aa'; c['b']='bb'; self.assertRaises(ValueError,c.__setitem__,'a','xxxxxx'); self.assertEqual(dict(c),{'a':'aa','b':'bb'})
 def test_regression(self):
  c=FIFOCache(5,getsizeof=len); c['a']='aaa'; c['b']='bb'; c['a']='a'; c['c']='cc'; self.assertEqual(c.currsize,5); c['d']='d'; self.assertEqual(set(c),{'a','c','d'})
