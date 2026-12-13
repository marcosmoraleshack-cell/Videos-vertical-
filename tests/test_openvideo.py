import unittest
from openvideo import timestamp, validate, captions

class TestProject(unittest.TestCase):
    def test_timestamp(self):
        self.assertEqual(timestamp(3661.125), '01:01:01,125')
    def test_default(self):
        self.assertEqual(validate({'scenes':[{'image':'x','duration':2}]}),(1080,1350,30))
    def test_bad_dimension(self):
        with self.assertRaises(ValueError):
            validate({'width':101,'scenes':[{'image':'x','duration':2}]})
    def test_bad_duration(self):
        with self.assertRaises(ValueError):
            validate({'scenes':[{'image':'x','duration':-2}]})
    def test_timing(self):
        result=captions([{'duration':2,'caption':'Hola'},{'duration':3,'caption':'Adiós'}],30)
        self.assertIn('00:00:02,000 --> 00:00:05,000',result)
    def test_bad_motion(self):
        with self.assertRaises(ValueError):
            validate({'scenes':[{'image':'x','duration':2,'motion':'bad'}]})

if __name__=='__main__': unittest.main()
