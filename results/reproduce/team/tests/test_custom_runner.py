"""Check extra-map evaluation and the adapter that reuses the original replay."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from http.server import ThreadingHTTPServer

from team.scripts.evaluate_custom import ROOT, read_maps, run_custom, summarize
from team.scripts.custom_web import Handler


class RightAgent:
    def reset(self, obs):
        pass

    def act(self, obs):
        return 'RIGHT'


class CustomRunnerTests(unittest.TestCase):
    def test_custom_pickup_delivery_and_capture(self):
        result = run_custom(RightAgent, 'tiny', ['SPG'], slip=0, capture=True)
        self.assertTrue(result['success'])
        self.assertEqual(result['steps'], 2)
        self.assertEqual(len(result['trajectory']), 3)
        self.assertTrue(result['trajectory'][1]['carrying'])
        self.assertTrue(result['trajectory'][-1]['success'])

    def test_slip_is_applied_and_timeout_uses_100_steps(self):
        result = run_custom(RightAgent, 'tiny', ['SPG'], slip=1)
        self.assertFalse(result['success'])
        self.assertEqual(result['steps'], 100)
        self.assertEqual(result['trajectory'], [])
        report = summarize([result])
        self.assertIsNone(report['mean_steps_successful'])
        self.assertEqual(report['success_rate'], 0)

    def test_map_reader_skips_non_map_files_and_rejects_bad_symbols(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'README.md').write_text('not a grid')
            (root / '.gitkeep').touch()
            (root / 'valid.txt').write_text('SPG\n')
            self.assertEqual(read_maps(root), {'valid': ['SPG']})
            (root / 'invalid.txt').write_text('SXPG\n')
            with self.assertRaises(ValueError):
                read_maps(root)

    def test_custom_web_config_html_run_and_validation(self):
        class TestHandler(Handler):
            maps = {'tiny': ['SPG']}
            agent_file = ROOT / 'agent.py'

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), TestHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f'http://127.0.0.1:{server.server_port}'
        try:
            with urlopen(base + '/api/config', timeout=5) as response:
                self.assertEqual(json.load(response)['maps'], TestHandler.maps)
            with urlopen(base, timeout=5) as response:
                html = response.read().decode('utf-8')
                self.assertIn("$('map').value=Object.keys(maps)[0]", html)
                self.assertIn('div.style.aspectRatio=', html)
                self.assertIn("$('map').disabled=true", html)
                self.assertIn("else{result=null;", html)
            for slip, expected in [(0.2, 200), (2, 400)]:
                request = Request(base + '/api/run',
                                  data=json.dumps({'map': 'tiny', 'slip': slip}).encode(),
                                  headers={'Content-Type': 'application/json'})
                try:
                    with urlopen(request, timeout=5) as response:
                        self.assertEqual(response.status, expected)
                        result = json.load(response)
                        self.assertEqual(result['map'], 'tiny')
                        self.assertEqual(len(result['trajectory']), result['steps'] + 1)
                except HTTPError as exc:
                    with exc:
                        self.assertEqual(exc.code, expected)
                        self.assertIn('error', json.load(exc))
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)


if __name__ == '__main__':
    unittest.main()
