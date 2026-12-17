"""GTK-independent regressions for lossless grouped startup settings."""

from dataclasses import replace
from pathlib import Path
import re
import os
import sys
import tempfile
import unittest

SOURCE = Path(
    os.environ.get(
        "DNSP_GUI_SOURCE", Path(__file__).resolve().parents[1] / "tools/desktop-gui"
    )
)
sys.path.insert(0, str(SOURCE))
from launcher import ResolverConfig  # noqa: E402
from monitor import display_value, parse_invocation  # noqa: E402
from settings import GROUPS, edited_config  # noqa: E402


def editor_values(config):
    texts, displayed, checks = {}, {}, {}
    for _, entries, switches in GROUPS:
        for name, _, kind in entries:
            value = str(getattr(config, name))
            if kind == "url":
                value = display_value("-s", value)
            texts[name] = displayed[name] = value
        for name, _ in switches:
            checks[name] = getattr(config, name)
    return texts, displayed, checks


class SettingsTests(unittest.TestCase):
    def test_unrelated_edit_retains_hidden_url_parts_exactly(self):
        original_url = (
            "https://user:secret@localhost/dns-query?token=private#private-fragment"
        )
        original = ResolverConfig(upstream=original_url)
        texts, displayed, checks = editor_values(original)
        self.assertNotIn("secret", texts["upstream"])
        self.assertNotIn("private", texts["upstream"])
        texts["port"] = "5301"
        changed = edited_config(original, texts, displayed, checks)
        self.assertEqual(changed.upstream, original_url)
        self.assertEqual(changed.port, "5301")
        self.assertEqual(original.port, "5300")

    def test_an_edited_url_replaces_the_complete_endpoint(self):
        original = ResolverConfig(
            upstream="https://user:secret@localhost/a?token=private"
        )
        texts, displayed, checks = editor_values(original)
        texts["upstream"] = "https://dns.google/dns-query"
        changed = edited_config(original, texts, displayed, checks)
        changed.argv()
        self.assertEqual(changed.upstream, texts["upstream"])
        self.assertEqual(
            original.upstream, "https://user:secret@localhost/a?token=private"
        )

    def test_pins_follow_provider_hosts_and_explicit_edits(self):
        config = ResolverConfig(backup_enabled=True)
        texts, displayed, checks = editor_values(config)
        texts.update(
            upstream="https://192.0.2.53/query", backup="https://provider.example/dns"
        )
        changed = edited_config(config, texts, displayed, checks)
        self.assertNotIn("--bootstrap-address", changed.argv())
        self.assertNotIn("--backup-bootstrap-address", changed.argv())
        texts["backup_bootstrap"] = "192.0.2.4"
        self.assertEqual(
            edited_config(config, texts, displayed, checks).backup_bootstrap,
            "192.0.2.4",
        )
        texts["backup_bootstrap"] = config.backup_bootstrap
        self.assertEqual(
            edited_config(
                config, texts, displayed, checks, {"backup_bootstrap"}
            ).backup_bootstrap,
            config.backup_bootstrap,
        )
        texts["upstream"] = "https://CLOUDFLARE-DNS.COM./other"
        self.assertEqual(
            edited_config(config, texts, displayed, checks).bootstrap, config.bootstrap
        )
        for url in ("https://192.0.2.53/dns", "https://[2001:db8::1]/dns"):
            with (
                self.subTest(url=url),
                self.assertRaisesRegex(ValueError, "numeric HTTPS"),
            ):
                replace(config, upstream=url).argv()
        with self.assertRaisesRegex(ValueError, "different host or port"):
            replace(config, backup="https://CLOUDFLARE-DNS.COM.:443/other").argv()

    def test_invalid_edit_does_not_mutate_the_original_configuration(self):
        original = ResolverConfig()
        texts, displayed, checks = editor_values(original)
        texts["port"] = "0"
        changed = edited_config(original, texts, displayed, checks)
        minimum = "1\\.\\.65535" if sys.platform == "win32" else "1024"
        with self.assertRaisesRegex(ValueError, minimum):
            changed.argv()
        self.assertEqual(original.port, "5300")
        self.assertEqual(original.argv()[original.argv().index("-p") + 1], "5300")

    def test_file_paths_with_spaces_are_single_native_arguments(self):
        original = ResolverConfig()
        texts, displayed, checks = editor_values(original)
        with tempfile.TemporaryDirectory(prefix="DNSProxy settings ") as directory:
            path = Path(directory) / "blocked domains.txt"
            path.write_text("blocked.example\n")
            texts["blocklist"] = str(path)
            checks["filtering"] = True
            changed = edited_config(original, texts, displayed, checks)
            arguments = changed.argv()
            self.assertEqual(arguments[arguments.index("--blocklist") + 1], str(path))
            self.assertFalse(original.filtering)

    def test_repeated_listeners_and_policy_paths_preserve_native_arguments(self):
        with tempfile.TemporaryDirectory(prefix="DNSProxy policies ") as directory:
            files = [
                Path(directory) / name
                for name in ("first list.txt", "second;literal.txt", "allow list.txt")
            ]
            for path in files:
                path.write_text("example.org\n")
            config = ResolverConfig(
                listen="127.0.0.1, ::1",
                filtering=True,
                blocklist="\n".join(map(str, files[:2])),
                allowlist=str(files[2]),
                block_response="nxdomain",
                blocklist_reload_ms="0",
            )
            parsed = parse_invocation(config.argv())
            self.assertEqual(parsed.values["-l"], ("127.0.0.1", "::1"))
            self.assertEqual(parsed.values["--blocklist"], tuple(map(str, files[:2])))
            self.assertEqual(parsed.values["--allowlist"], (str(files[2]),))
            self.assertEqual(parsed.get("--block-response"), "nxdomain")
            self.assertEqual(parsed.number("--blocklist-reload-ms"), 0)

    def test_bootstrap_list_is_validated_and_round_trips_without_spaces(self):
        config = ResolverConfig(bootstrap="192.0.2.1, 2001:db8::1")
        parsed = parse_invocation(config.argv())
        self.assertEqual(parsed.get("--bootstrap-address"), "192.0.2.1,2001:db8::1")
        for value in ("192.0.2.1,", "192.0.2.1,fe80::1%eth0", ",".join(["::1"] * 9)):
            with self.subTest(value=value), self.assertRaises(ValueError):
                ResolverConfig(bootstrap=value).argv()

    def test_all_running_cli_options_have_a_validated_editor_mapping(self):
        root = Path(__file__).resolve().parents[1]
        source = (root / "dnsp-modern.c").read_text()
        usage = source.split("static void usage(", 1)[1].split(
            "static int dnsp_run(", 1
        )[0]
        expected = set(re.findall(r'"  (--[a-z-]+|-[lpsm])\s', usage))
        with tempfile.TemporaryDirectory() as directory:
            policy = Path(directory) / "policy.txt"
            policy.write_text("example.org\n")
            ca_file = Path(directory) / "root.pem"
            ca_file.write_text(
                "fixture only; URL parsing is checked by the resolver at startup\n"
            )
            config = ResolverConfig(
                filtering=True,
                blocklist=str(policy),
                allowlist=str(policy),
                ca_file=str(ca_file),
                padding=True,
                forward_ecs=True,
                serve_stale=True,
                allow_clients="192.0.2.0/24\n2001:db8::/32",
                max_inflight_per_source="64",
                zero_doh_id=True,
                bootstrap="192.0.2.1, 2001:db8::1",
                http3=True,
                backup_enabled=True,
                failover_primary_share="75",
                hedge=True,
            )
            command = config.argv(check_blocklists=True)
            represented = {
                part.split("=", 1)[0] for part in command if part.startswith("-")
            }
            self.assertEqual(expected, represented)
            parsed = parse_invocation(config.argv())
            self.assertFalse(parsed.unknown)
            for option, value in (
                ("--max-host-connections", 8),
                ("--tcp-max-per-source", 32),
                ("--max-inflight-per-source", 64),
                ("--serve-stale", 3600),
                ("--tcp-idle-ms", 15000),
                ("--tcp-io-ms", 15000),
                ("--doh-connect-ms", 1500),
                ("--doh-timeout-ms", 3000),
                ("--failover-primary-share", 75),
                ("--udp-reply-max", 1232),
            ):
                self.assertEqual(parsed.number(option), value)
            self.assertEqual(
                parsed.values["--allow-client"], ("192.0.2.0/24", "2001:db8::/32")
            )
            self.assertEqual(parsed.values["--forward-ecs"], ("on",))

    def test_cli_bounds_and_interdependent_deadlines_reject_invalid_drafts(self):
        invalid = (
            {"listen": ""},
            {"listen": "\n".join(["::1"] * 9)},
            {"max_host_connections": "17"},
            {"tcp_max_per_source": "129"},
            {"max_inflight_per_source": "0"},
            {"max_inflight_per_source": "129"},
            {"max_inflight_per_source": "٩٦"},
            {"serve_stale": True, "serve_stale_seconds": "0"},
            {"serve_stale": True, "serve_stale_seconds": "259201"},
            {"serve_stale": True, "cache": False},
            {"allow_clients": "localhost"},
            {"allow_clients": "192.0.2.0/33"},
            {"allow_clients": "2001:db8::/129"},
            {"allow_clients": "192.0.2.0/255.255.255.0"},
            {"allow_clients": "fe80::1%eth0"},
            {"allow_clients": "192.0.2.1; echo bad"},
            {"allow_clients": "\n".join(f"10.0.{n}.0/24" for n in range(65))},
            {"tcp_idle_ms": "99"},
            {"tcp_io_ms": "600001"},
            {"doh_connect_ms": "99"},
            {"doh_timeout_ms": "60001"},
            {"doh_connect_ms": "4000", "doh_timeout_ms": "3000"},
            {"udp_reply_max": "511"},
            {"udp_reply_max": "4097"},
            {"tcp_idle_ms": "100; echo bad"},
            {"tcp_io_ms": "١٠٠"},
            {"backup_enabled": True, "hedge": True, "hedge_ms": "3000"},
            {"backup_enabled": True, "failover_primary_share": "0"},
            {"backup_enabled": True, "failover_primary_share": "100"},
            {"backup_enabled": True, "failover_primary_share": "75.5"},
            {"backup_enabled": True, "failover_primary_share": "٥٠"},
        )
        original = ResolverConfig()
        for values in invalid:
            with self.subTest(values=values), self.assertRaises(ValueError):
                replace(original, **values).argv()
        self.assertEqual(original, ResolverConfig())

    def test_client_access_and_stale_options_round_trip_through_editor(self):
        base = ResolverConfig()
        default = parse_invocation(base.argv())
        for option in ("--allow-client", "--serve-stale", "--forward-ecs"):
            self.assertNotIn(option, default.explicit)
        self.assertEqual(default.number("--max-inflight-per-source"), 96)
        toggles = default.toggles()
        self.assertFalse(toggles["Client allow-list"])
        self.assertFalse(toggles["Serve stale answers"])
        self.assertFalse(toggles["Forward client subnet (ECS)"])
        texts, displayed, checks = editor_values(base)
        texts["allow_clients"] = "127.0.0.0/8, ::1\n192.0.2.7"
        texts["serve_stale_seconds"] = "120"
        texts["max_inflight_per_source"] = "8"
        checks["serve_stale"] = checks["forward_ecs"] = True
        updated = edited_config(base, texts, displayed, checks)
        parsed = parse_invocation(updated.argv())
        self.assertFalse(parsed.unknown)
        self.assertEqual(
            parsed.values["--allow-client"], ("127.0.0.0/8", "::1", "192.0.2.7")
        )
        self.assertEqual(parsed.number("--serve-stale"), 120)
        self.assertEqual(parsed.number("--max-inflight-per-source"), 8)
        toggles = parsed.toggles()
        self.assertTrue(toggles["Client allow-list"])
        self.assertTrue(toggles["Serve stale answers"])
        self.assertTrue(toggles["Forward client subnet (ECS)"])
        # Clearing the list and the switches removes the options and keeps values.
        texts, displayed, checks = editor_values(updated)
        texts["allow_clients"] = ""
        checks["serve_stale"] = checks["forward_ecs"] = False
        cleared = edited_config(updated, texts, displayed, checks)
        command = cleared.argv()
        for option in ("--allow-client", "--serve-stale", "--forward-ecs"):
            self.assertNotIn(option, command)
        self.assertEqual(cleared.serve_stale_seconds, "120")
        # A saved window is irrelevant while the cache is off and the switch is off.
        self.assertNotIn("--serve-stale", replace(cleared, cache=False).argv())

    def test_failover_share_round_trips_through_editor_and_monitor(self):
        base = ResolverConfig(backup_enabled=True)
        option = "--failover-primary-share"
        default = parse_invocation(base.argv())
        self.assertNotIn(option, default.explicit)
        self.assertEqual(default.number(option), 50)
        for share in ("1", "75", "99"):
            with self.subTest(share=share):
                texts, displayed, checks = editor_values(base)
                texts["failover_primary_share"] = share
                updated = edited_config(base, texts, displayed, checks)
                parsed = parse_invocation(updated.argv())
                self.assertFalse(parsed.unknown)
                self.assertIn(option, parsed.explicit)
                self.assertEqual(parsed.number(option), int(share))
                texts, displayed, checks = editor_values(updated)
                checks["backup_enabled"] = False
                disabled = edited_config(updated, texts, displayed, checks)
                self.assertNotIn(option, disabled.argv())
                self.assertEqual(disabled.failover_primary_share, share)
                texts, displayed, checks = editor_values(disabled)
                checks["backup_enabled"] = True
                restored = edited_config(disabled, texts, displayed, checks)
                self.assertEqual(restored, updated)

    def test_policy_limits_match_cli_and_disabled_policy_keeps_saved_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "block.txt"
            path.write_text("example.org\n")
            base = ResolverConfig(filtering=True, blocklist=str(path))
            for values in (
                {"block_response": "anything"},
                {"blocklist_reload_ms": "1"},
                {"blocklist_reload_ms": "86400001"},
                {"allowlist": "\n".join([str(path)] * 64)},
            ):
                with self.subTest(values=values), self.assertRaises(ValueError):
                    replace(base, **values).argv()
            maximum = replace(base, allowlist="\n".join([str(path)] * 63))
            self.assertEqual(maximum.argv().count("--allowlist"), 63)
            disabled = replace(base, filtering=False, blocklist="/saved/missing/list")
            self.assertNotIn("--blocklist", disabled.argv())
            self.assertEqual(disabled.blocklist, "/saved/missing/list")
            self.assertIn("--check-blocklists", base.argv(check_blocklists=True))

    def test_all_editor_fields_apply_without_losing_advanced_values_or_secrets(self):
        original = ResolverConfig(
            upstream="https://user:secret@localhost/a?token=private",
            listen="127.0.0.1\n::1",
            max_host_connections="4",
            tcp_idle_ms="900",
            blocklist="first path.txt\nsecond path.txt",
            allowlist="exception path.txt",
        )
        texts, displayed, checks = editor_values(original)
        changed = edited_config(original, texts, displayed, checks)
        self.assertEqual(changed, original)
        self.assertEqual(set(texts) | set(checks), set(vars(original)))


if __name__ == "__main__":
    unittest.main()
