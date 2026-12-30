from pathlib import Path
import json
import unittest

ROOT=Path(__file__).resolve().parents[1]

class Ownership(unittest.TestCase):
    def test_owner(self):
        plugin=ROOT/'plugins/cinematic-animation'
        entry=json.loads((ROOT/'.claude-plugin/marketplace.json').read_text())
        self.assertEqual(entry['owner']['name'],'bungsudev')
        for path in (plugin/'plugin.json',plugin/'.claude-plugin/plugin.json'):
            data=json.loads(path.read_text())
            self.assertEqual(data['author']['name'],'bungsudev')
            self.assertEqual(data['repository'],'https://github.com/bungsudev/cinematic-animation-skills')
        for path in (ROOT/'README.md',plugin/'skills/cinematic-animation/SKILL.md'):
            self.assertIn('https://github.com/bungsudev',path.read_text())
            self.assertNotIn('YOUR_GITHUB_USERNAME',path.read_text())
