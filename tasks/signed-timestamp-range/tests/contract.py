import unittest
from datetime import timezone
from itsdangerous import TimestampSigner, TimedSerializer, URLSafeTimedSerializer, BadTimeSignature, SignatureExpired
class Huge(TimestampSigner):
 def get_timestamp(self): return 2**63
class Clock(TimestampSigner):
 now=100
 def get_timestamp(self): return self.now
class Contract(unittest.TestCase):
 def test_all_modes(self):
  token=Huge('key').sign(b'hello'); s=Clock('key')
  for age in [None,0,100]:
   for ret in [False,True]:
    with self.subTest(age=age,ret=ret):
     with self.assertRaises(BadTimeSignature) as e: s.unsign(token,max_age=age,return_timestamp=ret)
     self.assertNotIsInstance(e.exception,SignatureExpired); self.assertEqual(e.exception.payload,b'hello'); self.assertIsNone(e.exception.date_signed)
 def test_serializers(self):
  for cls in [TimedSerializer,URLSafeTimedSerializer]:
   token=cls('key',signer=Huge).dumps({'x':1}); s=cls('key',signer=Clock)
   with self.assertRaises(BadTimeSignature): s.loads(token)
   self.assertEqual(s.loads_unsafe(token),(False,{'x':1}))
 def test_conversion_errors(self):
  token=Clock('key').sign(b'x')
  for error in [ValueError,OSError,OverflowError]:
   class Broken(Clock):
    def timestamp_to_datetime(self,ts): raise error('conversion')
   with self.assertRaises(BadTimeSignature): Broken('key').unsign(token)
 def test_unrelated_exception(self):
  class Broken(Clock):
   def timestamp_to_datetime(self,ts): raise RuntimeError('custom')
  with self.assertRaises(RuntimeError): Broken('key').unsign(Clock('key').sign(b'x'))
 def test_regression(self):
  s=Clock(['old','new'],salt='custom'); tok=Clock('old',salt='custom').sign(b'x'); s.now=110
  payload,dt=s.unsign(tok,max_age=10,return_timestamp=True); self.assertEqual(payload,b'x'); self.assertEqual(dt.tzinfo,timezone.utc)
  with self.assertRaises(SignatureExpired): s.unsign(tok,max_age=9)
  s.now=99
  with self.assertRaises(SignatureExpired): s.unsign(tok,max_age=10)
 def test_invalid_signature(self):
  with self.assertRaises(BadTimeSignature): Clock('wrong').unsign(Huge('key').sign(b'x'))
