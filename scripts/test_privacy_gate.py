import unittest
from privacy_gate import scan
class Checks(unittest.TestCase):
 def test_public(self):
  self.assertEqual([],scan('<h1>銀行ニュース</h1><a href="https://www.boj.or.jp/about/calendar/">日銀</a><p>日経平均 60,012.33 円</p>'))
 def test_local_navigation(self):
  self.assertFalse(scan('<a href="../2026/12/09/">号</a>'))
  self.assertTrue(scan('<a href="../../unrelated/">外部</a>'))
 def test_links(self):
  for item in ['mailto:sample@example.com','https://chatgpt.com/c/example','https://www.example.com/?token=abc','http://localhost:8000', 'https://user:pw@example.com/']:
   self.assertTrue(scan('<a href="'+item+'">元資料</a>'),item)
 def test_pii(self):
  for item in ['sample&#64;example.com','電話 ０９０－１２３４－５６７８','〒123-4567','勤務先：架空銀行','社外秘：メモ','ghp_1234567890123456789012345']:
   self.assertTrue(scan('<p>'+item+'</p>'),item)
 def test_hidden_and_assets(self):
  for item in ['<!--非表示メモ-->','<img src="data:image/jpeg;base64,abcd">','<div onclick="x()">a</div>','<style>@import "a";</style>']:
   self.assertTrue(scan(item),item)
if __name__=='__main__':unittest.main()
