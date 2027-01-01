# SPDX-License-Identifier: GPL-3.0-only
import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from dwds import population_evidence


class EvidenceTests(unittest.TestCase):
    def test_command_and_files(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"evidence"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(population_evidence.main([str(out), "--seed", "3"]), 0)
            evidence = json.loads((out/"evidence.json").read_text())
            self.assertEqual(json.loads(stdout.getvalue()), evidence)
            self.assertEqual(evidence["qualification"], "numerical fixture")
            self.assertEqual(set(evidence["files_sha256"]), {"histogram.json", "catalogue_sample.json", "foreground.json"})
            self.assertEqual({p.name for p in out.iterdir()},
                             set(evidence["files_sha256"]) | {"evidence.json"})
            for name, digest in evidence["files_sha256"].items():
                self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
            first = {p.name: p.read_bytes() for p in out.iterdir()}
            population_evidence.write(Path(root)/"again", 3)
            self.assertEqual(first, {p.name: p.read_bytes()
                                     for p in (Path(root)/"again").iterdir()})
            with self.assertRaises(FileExistsError):
                population_evidence.write(out, 3)

    def test_seeds(self):
        for seed in range(5):
            self.assertTrue(population_evidence.build(seed)[1]["passed"], seed)
        for seed in (-1, 1.5, True, 2**53):
            with self.assertRaises(ValueError):
                population_evidence.build(seed)

    def test_orbital_frequency_mistake_is_reported(self):
        real = population_evidence.observed_frequency_counts

        def halved(entries, edges):
            return real(((f/2, w) for f, w in entries), edges)

        with mock.patch.object(population_evidence, "observed_frequency_counts", halved):
            evidence = population_evidence.build(1)[1]
        self.assertFalse(evidence["passed"])
        self.assertFalse(
            evidence["checks"]["constant_rate_count_max_standard_errors"]["passed"])
        self.assertTrue(evidence["checks"]["histogram_weight_closure_error"]["passed"])


if __name__ == "__main__":
    unittest.main()
