# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at https://mozilla.org/MPL/2.0/.

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# See test_acquire_shutdown.py: the hardware libraries are not installed here.
for _name in ("bme280", "pms5003", "enviroplus", "enviroplus.gas", "enviroplus.noise", "ltr559"):
    sys.modules.setdefault(_name, MagicMock())

from enviroplus_homeassistant import __main__ as main_module


class PasswordTests(unittest.TestCase):
    def _run(self, *argv, env=None):
        """Run main() up to the MQTT connection; return its arguments and the log."""
        with patch.object(sys, "argv", ["prog", "-h", "broker", "-U", "user", *argv]), \
                patch.dict(os.environ, env or {}), \
                patch.object(main_module, "MqttPublisher", side_effect=SystemExit) as publisher, \
                self.assertLogs(level="INFO") as logs, \
                self.assertRaises(SystemExit):
            main_module.main()
        return publisher.call_args.kwargs, "\n".join(logs.output)

    def test_password_argument_is_used_but_not_logged(self):
        kwargs, log = self._run("-P", "fake-secret")
        self.assertEqual(kwargs["password"], "fake-secret")
        self.assertIn("'username': 'user'", log)
        self.assertNotIn("fake-secret", log)

    def test_password_from_the_environment_is_used_but_not_logged(self):
        kwargs, log = self._run(env={"ENVIROPLUS_MQTT_PASSWORD": "fake-secret"})
        self.assertEqual(kwargs["password"], "fake-secret")
        self.assertNotIn("fake-secret", log)

    def test_password_argument_overrides_the_environment(self):
        kwargs, _ = self._run("-P", "argument", env={"ENVIROPLUS_MQTT_PASSWORD": "environment"})
        self.assertEqual(kwargs["password"], "argument")

    def test_ca_certs_reaches_the_publisher(self):
        kwargs, _ = self._run("--ca-certs", "/ca.pem")
        self.assertEqual(kwargs["ca_certs"], "/ca.pem")


if __name__ == "__main__":
    unittest.main()
