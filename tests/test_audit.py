import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from us_ein_validation_claim_audit.audit import audit, claims, evidence, prose
from us_ein_validation_claim_audit.phrases import EINVALIDATION, NOEINVALIDATION, GENERIC_NAMES


class AuditTests(unittest.TestCase):
    def test_phrases(self):
        for items, count in ((EINVALIDATION, 50), (NOEINVALIDATION, 24), (GENERIC_NAMES, 24)):
            self.assertEqual(len(items), count)
            self.assertEqual(len(set(items)), count)
        for phrase in NOEINVALIDATION:
            self.assertTrue(any(p in phrase for p in EINVALIDATION), phrase)
            self.assertEqual(claims(phrase), (False, True))
        for phrase in EINVALIDATION:
            self.assertEqual(claims(phrase), (True, False), phrase)
        self.assertEqual(claims('Does not validate EIN; verify EIN number.'), (True, True))
        self.assertEqual(claims(prose('```\nvalidate ein\n```')), (False, False))

    def test_evidence(self):
        for source in ('import stdnum.us.ein\nstdnum.us.ein.validate(x)', 'from stdnum.us import ein as card\ncard.is_valid(x)', 'from stdnum.us.ein import validate as check\ncheck(x)', 'from custom import is_valid_ein\nis_valid_ein(x)', 'obj.check_employer_identification_number(x)'):
            self.assertTrue(evidence(source), source)
        for source in ('from stdnum.us.ein import validate\nvalidate = other\nvalidate(x)', 'from stdnum.us import ein\nein = other\nein.validate(x)', 'def validate(x): pass\nvalidate(x)', 'broken !'):
            self.assertFalse(evidence(source), source)

    def test_findings_and_cli(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'README.md').write_text('We validate EIN.\n')
            (root / 'tests').mkdir()
            (root / 'tests/test_sample.py').write_text('from stdnum.us.ein import validate\nvalidate(x)\n')
            self.assertEqual(audit(root)['findings'][0]['severity'], 'MEDIUM')
            cmd = [sys.executable, '-m', 'us_ein_validation_claim_audit', 'audit', temp]
            env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
            def run(*args):
                return subprocess.run(cmd + list(args), env=env, text=True, capture_output=True)
            finding = 'documented-us-ein-validation-claim-false'
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--fail-on', finding).returncode, 1)
            self.assertEqual(run('--ignore', finding).returncode, 0)
            self.assertEqual(json.loads(run('--json', '--verbose').stdout)['findings'][0]['id'], finding)
            (root / 'app.py').write_text('from stdnum.us.ein import is_valid\nis_valid(x)\n')
            (root / 'README.md').write_text('It does not validate EIN.\n')
            self.assertEqual(audit(root)['findings'][0]['id'], 'documented-no-us-ein-validation-claim-false')
            self.assertEqual(run().returncode, 2)
            self.assertEqual(run('--bad').returncode, 1)
            self.assertEqual(run(str(root / 'missing')).returncode, 1)

    def test_self_audit_and_text(self):
        self.assertFalse(audit(ROOT)['findings'])
        self.assertEqual(claims(prose((ROOT / 'README.md').read_text())), (False, False))
        for path in ROOT.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc' and 'dist' not in path.parts:
                text = path.read_text(errors='ignore').lower()
                for banned in ('spa' + 'in', 'span' + 'ish', 'c' + 'if', 'cod' + 'igo'):
                    self.assertIsNone(re.search(r'(?<![a-z])' + banned + r'(?![a-z])', text), str(path))

    def test_version(self):
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'src'))
        result = subprocess.run([sys.executable, '-m', 'us_ein_validation_claim_audit', '--version'], env=env, text=True, capture_output=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, '0.1.0'))


@unittest.skipUnless(importlib.util.find_spec('stdnum'), 'python-stdnum not installed')
class LiveFacts(unittest.TestCase):
    def test_ein(self):
        from stdnum.us import ein
        from stdnum.exceptions import InvalidFormat, InvalidComponent
        for name in ('validate', 'is_valid', 'compact', 'clean', 'format', 'get_campus'):
            self.assertTrue(callable(getattr(ein, name)))
        for name in ('split', 'mask', 'info', 'calc_check_digit', 'calc_check_digits', 'checksum'):
            self.assertFalse(hasattr(ein, name), name)
        for value in ('12-3456789', '123456789', '01-2345678', ' 12-3456789 ',
                      '99-9999999', '\uff11\uff12-\uff13\uff14\uff15\uff16\uff17\uff18\uff19'):
            self.assertTrue(ein.is_valid(value), value)
        cases = ((InvalidFormat, ('', '12 3456789', '12-345678', '12345678',
                                  '1234567890', 'ab-cdefghi', '12-345678a',
                                  '12/3456789', '12.3456789', '1-23456789',
                                  '123-456789')),
                 (InvalidComponent, ('00-0000000', '07-1234567', '08-1234567',
                                     '17-1234567', '28-1234567', '49-1234567',
                                     '69-1234567', '70-1234567', '79-1234567',
                                     '89-1234567', '96-1234567', '97-1234567')))
        for exception, values in cases:
            for value in values:
                with self.subTest(value=value), self.assertRaises(exception):
                    ein.validate(value)
        self.assertEqual(ein.compact(' 12-3456789 '), '123456789')
        self.assertEqual(ein.validate('12-3456789'), '123456789')
        self.assertEqual(ein.format('123456789'), '12-3456789')
        self.assertEqual(ein.clean('\uff11\uff12-\uff13\uff14\uff15\uff16\uff17\uff18\uff19'), '12-3456789')
        self.assertEqual(ein.get_campus('12-3456789'), 'Andover')
        self.assertEqual(ein.get_campus('01-2345678'), 'Brookhaven')
        self.assertEqual(ein.get_campus('99-9999999'), 'Philadelphia')


if __name__ == '__main__':
    unittest.main()
